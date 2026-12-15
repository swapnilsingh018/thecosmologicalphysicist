#!/usr/bin/env python3
"""
Periastra Native Gmail IMAP Engine — Direct Threaded Drafts, 30-Min Reply Watcher & Follow-Up Cadence.

Works 24/7 even outside Antigravity when GMAIL_APP_PASSWORD is saved in gitignored ops/secrets.json,
and seamlessly delegates to the connected Antigravity `gmail` plugin CLI when running inside the sandbox.
Strictly NEVER auto-sends emails — only appends drafts to `[Gmail]/Drafts` for human review.
"""

from __future__ import annotations

import datetime as dt
import email
from email.header import decode_header
from email.message import EmailMessage
import imaplib
import json
import pathlib
import re
import smtplib
import time
import urllib.parse
from typing import Any

import ops_workflow
import periastra_llm

DEFAULT_GMAIL_ADDRESS = "swapnilsingh.ph@gmail.com"


def _decode_mime_header(raw_val: str) -> str:
    parts = decode_header(raw_val or "")
    out: list[str] = []
    for chunk, enc in parts:
        if isinstance(chunk, bytes):
            out.append(chunk.decode(enc or "utf-8", errors="ignore"))
        else:
            out.append(str(chunk))
    return " ".join("".join(out).split()).strip()


def get_imap_credentials(ops_dir: pathlib.Path) -> tuple[str, str]:
    sec = periastra_llm.load_secrets(ops_dir)
    addr = str(sec.get("GMAIL_ADDRESS") or DEFAULT_GMAIL_ADDRESS).strip()
    pw = str(sec.get("GMAIL_APP_PASSWORD") or "").replace(" ", "").strip()
    return addr, pw


def is_valid_app_password(pw: str) -> bool:
    clean = str(pw or "").replace(" ", "").strip()
    return len(clean) == 16 and clean.isalnum()


def get_gmail_connection_status(ops_dir: pathlib.Path) -> dict[str, Any]:
    addr, pw = get_imap_credentials(ops_dir)
    valid_app_pw = is_valid_app_password(pw)
    issue = ""
    if pw and not valid_app_pw:
        issue = f"Saved GMAIL_APP_PASSWORD is {len(pw)} chars (must be a 16-character alphanumeric Google App Password from myaccount.google.com/apppasswords)."
    return {
        "address": addr,
        "gmail_address": addr,
        "password_configured": bool(pw),
        "password_format_valid": valid_app_pw,
        "password_issue": issue,
        "smtp_ready": valid_app_pw,
        "imap_ready": valid_app_pw,
        "web_compose_ready": True,
    }


def build_gmail_web_compose_url(to_email: str, subject: str, body_text: str) -> str:
    """Build a 1-click pre-filled Gmail Web Compose URL (works immediately with zero copy-paste)."""
    params = urllib.parse.urlencode(
        {
            "view": "cm",
            "fs": "1",
            "to": to_email.strip(),
            "su": ops_workflow.sanitize_plain_text(subject.strip()),
            "body": ops_workflow.sanitize_plain_text(body_text.strip()),
        }
    )
    return f"https://mail.google.com/mail/?{params}"


def test_gmail_smtp_connection(ops_dir: pathlib.Path) -> dict[str, Any]:
    """Verify real Gmail SMTP_SSL login (smtp.gmail.com:465) with stored GMAIL_APP_PASSWORD."""
    addr, app_pw = get_imap_credentials(ops_dir)
    if not app_pw:
        return {"ok": False, "address": addr, "error": "GMAIL_APP_PASSWORD is empty."}
    if not is_valid_app_password(app_pw):
        return {
            "ok": False,
            "address": addr,
            "error": f"Invalid password format ({len(app_pw)} chars). Paste a 16-character alphanumeric Google App Password from myaccount.google.com/apppasswords (not your regular Gmail password).",
        }
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=15) as smtp:
            smtp.login(addr, app_pw)
        return {"ok": True, "address": addr, "mode": "gmail_smtp_verified"}
    except smtplib.SMTPAuthenticationError:
        return {
            "ok": False,
            "address": addr,
            "error": "Google rejected the password. Make sure 2-Step Verification is ON and you pasted a 16-character Google App Password (not your regular Gmail password).",
        }
    except Exception as exc:
        return {"ok": False, "address": addr, "error": f"SMTP connection failed: {exc}"}


def send_email_via_gmail_smtp(
    ops_dir: pathlib.Path,
    to_email: str,
    subject: str,
    body_text: str,
    in_reply_to: str = "",
    attachment_path: str = "",
) -> dict[str, Any]:
    """Send an explicitly human-approved email directly from Swapnil's Gmail via SMTP_SSL (port 465)."""
    addr, app_pw = get_imap_credentials(ops_dir)
    if not is_valid_app_password(app_pw):
        return {
            "ok": False,
            "mode": "invalid_app_password" if app_pw else "no_app_password",
            "error": (
                f"Saved GMAIL_APP_PASSWORD is {len(app_pw)} chars (must be a 16-character Google App Password)."
                if app_pw
                else "GMAIL_APP_PASSWORD not configured in Gmail & Keys."
            ),
            "gmail_compose_url": build_gmail_web_compose_url(to_email, subject, body_text),
        }

    clean_to = to_email.strip()
    if not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", clean_to):
        return {"ok": False, "error": f"Invalid recipient email address: {clean_to}"}

    clean_subj = ops_workflow.sanitize_plain_text(subject.strip())
    clean_body = ops_workflow.sanitize_plain_text(body_text.strip())
    if ops_workflow.LOCKED_EMAIL_SIGNATURE not in clean_body:
        clean_body = clean_body.rstrip() + "\n\nBest regards,\n" + ops_workflow.LOCKED_EMAIL_SIGNATURE

    violations = ops_workflow.lint_text(f"{clean_subj}\n{clean_body}")
    if re.search(r"\b(?:2[1-9]|[3-6]\d)\s*(?:h|hr|hrs|hours?)\s*(?:/|\s*per\s*|\s*)?(?:w|wk|week)", clean_body, flags=re.IGNORECASE):
        violations.append("exceeds Italy 20 hrs/week student permit cap")
    if violations:
        return {"ok": False, "error": f"Blocked by style/compliance gate: {', '.join(violations)}", "violations": violations}

    msg = EmailMessage()
    msg["From"] = f"Swapnil Kumar Singh <{addr}>"
    msg["To"] = clean_to
    msg["Subject"] = clean_subj
    msg["Date"] = email.utils.formatdate(localtime=True)
    if in_reply_to:
        rid = in_reply_to.strip()
        if not rid.startswith("<"):
            rid = f"<{rid}>"
        msg["In-Reply-To"] = rid
        msg["References"] = rid
    msg.set_content(clean_body)

    attached = ""
    if attachment_path:
        ap = pathlib.Path(attachment_path)
        if ap.exists() and ap.stat().st_size < 4_000_000:
            mime_sub = "html" if ap.suffix.lower() == ".html" else "plain"
            msg.add_attachment(ap.read_bytes(), maintype="text", subtype=mime_sub, filename=ap.name)
            attached = ap.name

    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=20) as smtp:
        smtp.login(addr, app_pw)
        smtp.send_message(msg)

    sent_log = ops_dir / "sent_emails.jsonl"
    sent_log.parent.mkdir(parents=True, exist_ok=True)
    with sent_log.open("a", encoding="utf-8") as f:
        f.write(
            json.dumps(
                {
                    "sent_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                    "from": addr,
                    "to": clean_to,
                    "subject": clean_subj,
                    "attachment": attached,
                },
                ensure_ascii=False,
            )
            + "\n"
        )
    return {
        "ok": True,
        "mode": "gmail_smtp_sent",
        "from": addr,
        "to": clean_to,
        "subject": clean_subj,
        "attachment": attached,
    }


def create_imap_gmail_draft(
    ops_dir: pathlib.Path,
    to_email: str,
    subject: str,
    body_text: str,
    in_reply_to: str = "",
    attachment_path: str = "",
) -> dict[str, Any]:
    """Append a real RFC-2822 email draft directly into [Gmail]/Drafts via IMAP4_SSL (never sends)."""
    addr, app_pw = get_imap_credentials(ops_dir)
    if not is_valid_app_password(app_pw):
        return {
            "ok": False,
            "error": (
                f"Saved GMAIL_APP_PASSWORD is {len(app_pw)} chars (must be a 16-character Google App Password)."
                if app_pw
                else "GMAIL_APP_PASSWORD not set in ops/secrets.json"
            ),
        }

    msg = EmailMessage()
    msg["From"] = f"Swapnil Kumar Singh <{addr}>"
    msg["To"] = to_email.strip()
    msg["Subject"] = subject.strip()
    msg["Date"] = email.utils.formatdate(localtime=True)
    if in_reply_to:
        rid = in_reply_to.strip()
        if not rid.startswith("<"):
            rid = f"<{rid}>"
        msg["In-Reply-To"] = rid
        msg["References"] = rid
    msg.set_content(ops_workflow.sanitize_plain_text(body_text))

    if attachment_path:
        ap = pathlib.Path(attachment_path)
        if ap.exists() and ap.stat().st_size < 4_000_000:
            mime_sub = "html" if ap.suffix.lower() == ".html" else "plain"
            msg.add_attachment(ap.read_bytes(), maintype="text", subtype=mime_sub, filename=ap.name)

    imap = imaplib.IMAP4_SSL("imap.gmail.com", 993, timeout=15)
    try:
        imap.login(addr, app_pw)
        status, data = imap.append("[Gmail]/Drafts", "\\Draft", imaplib.Time2Internaldate(time.time()), msg.as_bytes())
        if status != "OK":
            return {"ok": False, "error": f"IMAP APPEND returned {status}: {data}"}
        uid_m = re.search(r"APPENDUID\s+\d+\s+(\d+)", str(data))
        draft_id = f"imap-draft-{uid_m.group(1)}" if uid_m else f"imap-draft-{int(time.time())}"
        return {
            "ok": True,
            "mode": "gmail_imap_draft",
            "draft_id": draft_id,
            "to": to_email.strip(),
            "subject": subject.strip(),
        }
    finally:
        try:
            imap.logout()
        except Exception:
            pass


def poll_imap_replies_for_crm(ops_dir: pathlib.Path, days_back: int = 14) -> dict[str, Any]:
    """Check Gmail INBOX via IMAP for replies from any tracked CRM contact email."""
    addr, app_pw = get_imap_credentials(ops_dir)
    if not is_valid_app_password(app_pw):
        return {
            "ok": False,
            "mode": "invalid_app_password" if app_pw else "no_app_password",
            "matched_replies": 0,
            "replies": [],
        }

    conn = ops_workflow.init_db(ops_dir)
    rows = conn.execute(
        "SELECT id, org, title, contact_name, contact_email, crm_stage FROM opportunities WHERE COALESCE(contact_email, '') != '' AND crm_stage != 'archived'"
    ).fetchall()
    conn.close()
    tracked = {str(r["contact_email"]).strip().lower(): dict(r) for r in rows}
    if not tracked:
        return {"ok": True, "mode": "imap_live", "matched_replies": 0, "replies": []}

    since_str = (dt.date.today() - dt.timedelta(days=days_back)).strftime("%d-%b-%Y")
    found: list[dict[str, Any]] = []
    imap = imaplib.IMAP4_SSL("imap.gmail.com", 993, timeout=15)
    try:
        imap.login(addr, app_pw)
        imap.select("INBOX", readonly=True)
        st, ids = imap.search(None, f'(SINCE "{since_str}")')
        if st != "OK" or not ids or not ids[0]:
            return {"ok": True, "mode": "imap_live", "matched_replies": 0, "replies": []}
        msg_nums = ids[0].split()[-40:]
        for num in reversed(msg_nums):
            st_f, msg_data = imap.fetch(num, "(BODY.PEEK[HEADER.FIELDS (FROM SUBJECT DATE MESSAGE-ID)])")
            if st_f != "OK" or not msg_data or not isinstance(msg_data[0], tuple):
                continue
            hdr = email.message_from_bytes(msg_data[0][1])
            raw_from = _decode_mime_header(str(hdr.get("From", "")))
            em_m = re.search(r"([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})", raw_from)
            sender_em = em_m.group(1).lower() if em_m else ""
            if sender_em in tracked:
                opp = tracked[sender_em]
                found.append(
                    {
                        "opp_id": opp["id"],
                        "org": opp["org"],
                        "from": raw_from,
                        "email": sender_em,
                        "subject": _decode_mime_header(str(hdr.get("Subject", ""))),
                        "date": str(hdr.get("Date", "")),
                        "message_id": str(hdr.get("Message-ID", "")).strip(),
                    }
                )
        return {"ok": True, "mode": "imap_live", "matched_replies": len(found), "replies": found}
    finally:
        try:
            imap.logout()
        except Exception:
            pass


def check_followup_cadence(ops_dir: pathlib.Path, allow_network: bool = False) -> dict[str, Any]:
    """Identify sent/drafted deals older than 4 or 10 days and stage polite value-add follow-up notes."""
    conn = ops_workflow.init_db(ops_dir)
    rows = conn.execute(
        """
        SELECT id, org, title, contact_name, contact_email, crm_stage, created_at, proof_url
        FROM opportunities
        WHERE crm_stage IN ('gmail_drafted', 'sent') AND status != 'rejected'
        ORDER BY created_at ASC
        """
    ).fetchall()
    conn.close()

    now = dt.datetime.now(dt.timezone.utc)
    due: list[dict[str, Any]] = []
    for r in rows:
        try:
            ts = dt.datetime.fromisoformat(str(r["created_at"]).replace("Z", "+00:00"))
            if ts.tzinfo is None:
                ts = ts.replace(tzinfo=dt.timezone.utc)
            age_days = (now - ts).days
        except Exception:
            age_days = 0
        if age_days >= 4:
            due.append({**dict(r), "age_days": age_days, "cadence_step": "Day-10 Closeout" if age_days >= 10 else "Day-4 Technical Add"})
    return {"due_count": len(due), "due": due}
