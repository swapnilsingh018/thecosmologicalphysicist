#!/usr/bin/env python3
"""
Periastra Cloud Notification & Zero-App-Password Delivery Layer (Path A).

Delivers 24/7 autonomous executive dispatches from Private GitHub Actions (while your laptop
is completely shut down) with ZERO Google App Password required:
  1. Telegram Bot API (`TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`) — free instant phone alerts
  2. Resend REST Email API (`RESEND_API_KEY`, `NOTIFY_TO_EMAIL`) — free 3,000 emails/mo HTML inbox delivery
  3. Gmail OAuth2 REST API (`GMAIL_CLIENT_ID`, `GMAIL_CLIENT_SECRET`, `GMAIL_REFRESH_TOKEN`) — live inbox sync + Gmail Draft creation
  4. Discord / Generic Webhook (`DISCORD_WEBHOOK_URL` / `NOTIFY_WEBHOOK_URL`)

Zero external dependencies (Python 3.10+ stdlib only). NEVER sends emails to external prospects.
"""

from __future__ import annotations

import base64
import datetime as dt
from email.message import EmailMessage
import html
import json
import os
import pathlib
import re
import urllib.parse
import urllib.request
from typing import Any


def _env_or_secret(ops_dir: pathlib.Path, key: str, default: str = "") -> str:
    val = os.environ.get(key, "").strip()
    if val:
        return val
    sec_p = ops_dir / "secrets.json"
    if sec_p.exists():
        try:
            raw = json.loads(sec_p.read_text(encoding="utf-8"))
            if isinstance(raw, dict) and str(raw.get(key) or "").strip():
                return str(raw[key]).strip()
        except Exception:
            pass
    return default


def _post_json(url: str, payload: dict[str, Any], headers: dict[str, str] | None = None, timeout: int = 20) -> tuple[int, dict[str, Any]]:
    hdrs = {"Content-Type": "application/json", "User-Agent": "PeriastraCloud/8.0", **(headers or {})}
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=hdrs, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8", errors="replace")
        try:
            return int(resp.status), json.loads(raw)
        except Exception:
            return int(resp.status), {"raw": raw[:300]}


def _split_chunks(text: str, max_len: int = 3800) -> list[str]:
    if len(text) <= max_len:
        return [text]
    chunks: list[str] = []
    cur: list[str] = []
    cur_len = 0
    for line in text.splitlines(keepends=True):
        if cur_len + len(line) > max_len and cur:
            chunks.append("".join(cur).strip())
            cur = [line]
            cur_len = len(line)
        else:
            cur.append(line)
            cur_len += len(line)
    if cur:
        chunks.append("".join(cur).strip())
    return chunks


def _markdown_to_telegram_html(md: str) -> str:
    """Convert dispatch markdown into crisp Telegram HTML (1-tap copyable <pre> blocks, <code>, <i>, clickable links)."""
    out_lines: list[str] = []
    in_code = False
    code_buf: list[str] = []
    for raw in md.splitlines():
        stripped = raw.strip()
        if stripped.startswith("```"):
            if not in_code:
                in_code = True
                code_buf = []
            else:
                in_code = False
                out_lines.append("<pre>" + html.escape("\n".join(code_buf)) + "</pre>")
                code_buf = []
            continue
        if in_code:
            code_buf.append(raw)
            continue

        s = html.escape(raw)
        s = re.sub(
            r"\[([^\]]+)\]\((https?://[^)\s]+|mailto:[^)\s]+)\)",
            r'<a href="\2">\1</a>',
            s,
        )
        s = re.sub(r"`([^`\n]+)`", r"<code>\1</code>", s)
        s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
        if s.startswith("_") and s.endswith("_") and len(s) > 2:
            s = f"<i>{s[1:-1]}</i>"
        if s.startswith("### "):
            s = f"\n<b>{s[4:]}</b>"
        elif s.startswith("## "):
            s = f"\n<b>{s[3:]}</b>"
        elif s.startswith("# "):
            s = f"<b>{s[2:]}</b>"
        elif s.startswith("- "):
            s = f"• {s[2:]}"
        out_lines.append(s)
    if in_code and code_buf:
        out_lines.append("<pre>" + html.escape("\n".join(code_buf)) + "</pre>")
    return "\n".join(out_lines).strip()


def send_telegram_dispatch(ops_dir: pathlib.Path, subject: str, body_md: str) -> dict[str, Any]:
    """Push clickable executive dispatch to your phone via Telegram Bot API (100% free)."""
    token = _env_or_secret(ops_dir, "TELEGRAM_BOT_TOKEN")
    chat_id = _env_or_secret(ops_dir, "TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        return {"ok": False, "channel": "telegram", "mode": "unconfigured"}

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    # Keep mobile message concise and safely under Telegram's strict 4096-char HTML limit
    full_md = f"**{subject}**\n\n{body_md}"
    chunks = _split_chunks(full_md, max_len=2600)[:4]
    sent_ids: list[int] = []
    for chunk in chunks:
        tg_html = _markdown_to_telegram_html(chunk)
        if len(tg_html) > 4000:
            tg_html = tg_html[:3980].rsplit("\n", 1)[0]
        try:
            code, data = _post_json(
                url,
                {
                    "chat_id": chat_id,
                    "text": tg_html,
                    "parse_mode": "HTML",
                    "disable_web_page_preview": True,
                },
            )
            if code == 200 and data.get("ok"):
                sent_ids.append(int((data.get("result") or {}).get("message_id") or 0))
        except Exception as exc:
            # Fallback to plain text if Telegram rejects any HTML entity/tag
            try:
                code2, data2 = _post_json(
                    url,
                    {
                        "chat_id": chat_id,
                        "text": chunk[:3980],
                        "disable_web_page_preview": True,
                    },
                )
                if code2 == 200 and data2.get("ok"):
                    sent_ids.append(int((data2.get("result") or {}).get("message_id") or 0))
                    continue
            except Exception:
                pass
            return {"ok": False, "channel": "telegram", "error": str(exc)[:200], "sent_chunks": len(sent_ids)}
    return {"ok": len(sent_ids) > 0, "channel": "telegram", "mode": "sent", "chunks": len(sent_ids), "message_ids": sent_ids}


def send_resend_email(ops_dir: pathlib.Path, subject: str, body_md: str) -> dict[str, Any]:
    """Deliver clickable HTML executive dispatch straight to your own email via Resend free API (zero App Password)."""
    api_key = _env_or_secret(ops_dir, "RESEND_API_KEY")
    to_email = _env_or_secret(ops_dir, "NOTIFY_TO_EMAIL", "swapnilsingh.ph@gmail.com")
    from_email = _env_or_secret(ops_dir, "RESEND_FROM_EMAIL", "Periastra Cloud <onboarding@resend.dev>")
    if not api_key:
        return {"ok": False, "channel": "resend", "mode": "unconfigured"}

    import periastra_digest

    html_body = periastra_digest._markdown_to_simple_html(body_md)
    try:
        code, data = _post_json(
            "https://api.resend.com/emails",
            {
                "from": from_email,
                "to": [to_email],
                "subject": subject.strip(),
                "text": body_md,
                "html": html_body,
            },
            headers={"Authorization": f"Bearer {api_key}"},
        )
        return {"ok": code in (200, 201), "channel": "resend", "mode": "sent", "to": to_email, "id": data.get("id", "")}
    except Exception as exc:
        return {"ok": False, "channel": "resend", "to": to_email, "error": str(exc)[:200]}


def send_webhook_notification(ops_dir: pathlib.Path, subject: str, summary_md: str) -> dict[str, Any]:
    """Send compact executive update to Discord or generic webhook."""
    url = _env_or_secret(ops_dir, "DISCORD_WEBHOOK_URL") or _env_or_secret(ops_dir, "NOTIFY_WEBHOOK_URL")
    if not url:
        return {"ok": False, "channel": "webhook", "mode": "unconfigured"}
    payload = {"content": f"**{subject}**\n{summary_md[:1850]}"} if "discord.com" in url else {"subject": subject, "markdown": summary_md[:6000]}
    try:
        code, _data = _post_json(url, payload)
        return {"ok": 200 <= code < 300, "channel": "webhook", "mode": "sent", "status_code": code}
    except Exception as exc:
        return {"ok": False, "channel": "webhook", "error": str(exc)[:200]}


def _get_gmail_oauth2_access_token(ops_dir: pathlib.Path) -> str:
    cid = _env_or_secret(ops_dir, "GMAIL_CLIENT_ID")
    csec = _env_or_secret(ops_dir, "GMAIL_CLIENT_SECRET")
    rtok = _env_or_secret(ops_dir, "GMAIL_REFRESH_TOKEN")
    if not (cid and csec and rtok):
        return ""
    form = urllib.parse.urlencode(
        {
            "client_id": cid,
            "client_secret": csec,
            "refresh_token": rtok,
            "grant_type": "refresh_token",
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        "https://oauth2.googleapis.com/token",
        data=form,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8", errors="replace"))
    return str(data.get("access_token") or "").strip()


def sync_gmail_via_oauth2(ops_dir: pathlib.Path, max_results: int = 15) -> dict[str, Any]:
    """Sync live Gmail inbox in the cloud using OAuth2 refresh token (zero App Password)."""
    try:
        token = _get_gmail_oauth2_access_token(ops_dir)
    except Exception as exc:
        return {"ok": False, "mode": "oauth2_error", "error": str(exc)[:180]}
    if not token:
        return {"ok": False, "mode": "unconfigured"}

    import periastra_workforce

    hdrs = {"Authorization": f"Bearer {token}", "User-Agent": "PeriastraCloud/8.0"}
    q = urllib.parse.quote("in:inbox newer_than:14d")
    req = urllib.request.Request(
        f"https://gmail.googleapis.com/gmail/v1/users/me/messages?q={q}&maxResults={int(max_results)}",
        headers=hdrs,
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        listing = json.loads(resp.read().decode("utf-8", errors="replace"))

    enriched: list[dict[str, str]] = []
    for item in (listing.get("messages") or [])[:max_results]:
        mid = str(item.get("id") or "")
        if not mid:
            continue
        m_req = urllib.request.Request(
            f"https://gmail.googleapis.com/gmail/v1/users/me/messages/{mid}?format=metadata&metadataHeaders=From&metadataHeaders=Subject&metadataHeaders=Date",
            headers=hdrs,
        )
        try:
            with urllib.request.urlopen(m_req, timeout=12) as mr:
                mobj = json.loads(mr.read().decode("utf-8", errors="replace"))
        except Exception:
            continue
        headers = (mobj.get("payload") or {}).get("headers") or []
        hmap = {str(h.get("name", "")).lower(): str(h.get("value", "")) for h in headers if isinstance(h, dict)}
        entry = {
            "id": mid,
            "thread_id": str(mobj.get("threadId") or mid),
            "from": hmap.get("from", "").strip(),
            "subject": hmap.get("subject", "").strip(),
            "date": hmap.get("date", "").strip(),
            "snippet": html.unescape(str(mobj.get("snippet") or "")).strip(),
        }
        entry["category"] = periastra_workforce._classify_email(entry)
        enriched.append(entry)

    snap_path = ops_dir / "inbox" / "gmail_snapshot.json"
    snap_path.parent.mkdir(parents=True, exist_ok=True)
    snap_path.write_text(
        json.dumps(
            {
                "synced_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                "source": "gmail_oauth2_cloud",
                "query": "in:inbox newer_than:14d",
                "count": len(enriched),
                "messages": enriched,
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    return {"ok": True, "mode": "gmail_oauth2_cloud", "count": len(enriched)}


def create_gmail_draft_via_oauth2(ops_dir: pathlib.Path, subject: str, body_md: str) -> dict[str, Any]:
    """Create a real Gmail Draft addressed to yourself via Gmail OAuth2 REST API (zero App Password, never auto-sends)."""
    try:
        token = _get_gmail_oauth2_access_token(ops_dir)
    except Exception as exc:
        return {"ok": False, "channel": "gmail_oauth2_draft", "error": str(exc)[:180]}
    if not token:
        return {"ok": False, "channel": "gmail_oauth2_draft", "mode": "unconfigured"}

    import periastra_digest

    to_email = _env_or_secret(ops_dir, "NOTIFY_TO_EMAIL", "swapnilsingh.ph@gmail.com")
    msg = EmailMessage()
    msg["To"] = to_email
    msg["Subject"] = subject.strip()
    msg.set_content(body_md)
    msg.add_alternative(periastra_digest._markdown_to_simple_html(body_md), subtype="html")
    raw_b64 = base64.urlsafe_b64encode(msg.as_bytes()).decode("ascii")
    try:
        code, data = _post_json(
            "https://gmail.googleapis.com/gmail/v1/users/me/drafts",
            {"message": {"raw": raw_b64}},
            headers={"Authorization": f"Bearer {token}"},
        )
        return {"ok": code in (200, 201), "channel": "gmail_oauth2_draft", "mode": "drafted", "draft_id": data.get("id", "")}
    except Exception as exc:
        return {"ok": False, "channel": "gmail_oauth2_draft", "error": str(exc)[:200]}


def deliver_cloud_dispatch(
    ops_dir: pathlib.Path,
    subject: str,
    dispatch_md: str,
    cloud_brief_md: str = "",
) -> dict[str, Any]:
    """Deliver executive dispatch to every configured cloud channel (Telegram / Resend / Gmail OAuth2 Draft / Webhook)."""
    combined_md = f"{cloud_brief_md.strip()}\n\n---\n\n{dispatch_md.strip()}" if cloud_brief_md.strip() else dispatch_md
    results: dict[str, Any] = {
        "telegram": send_telegram_dispatch(ops_dir, subject, cloud_brief_md.strip() or dispatch_md),
        "resend": send_resend_email(ops_dir, subject, combined_md),
        "gmail_oauth2_draft": create_gmail_draft_via_oauth2(ops_dir, subject, combined_md),
        "webhook": send_webhook_notification(ops_dir, subject, cloud_brief_md.strip() or dispatch_md),
    }
    delivered = [k for k, v in results.items() if v.get("ok")]
    return {
        "ok": len(delivered) > 0,
        "delivered_channels": delivered,
        "results": results,
    }


def _execute_single_telegram_command(ops_dir: pathlib.Path, raw_text: str) -> tuple[str, str]:
    """Execute one owner-authorized Telegram command against ops/pipeline.db & ops/hours.json.

    Returns (action_key, html_reply). Strictly safe: NEVER auto-sends external emails.
    """
    import ops_workflow
    import periastra_finance

    txt = (raw_text or "").strip()
    if not txt.startswith("/"):
        return "ignored", ""
    parts = txt.split()
    cmd = parts[0].split("@", 1)[0].lower()

    if cmd in ("/help", "/start"):
        return (
            "help",
            (
                "<b>Periastra Cloud Command Center</b>\n"
                "• <code>/status</code> or <code>/cash</code> — Live 4-bucket cash &amp; 20h/wk visa cap\n"
                "• <code>/sent 139</code> — Mark deal #139 sent &amp; schedule Day-4 / Day-9 follow-ups\n"
                "• <code>/skip 139</code> — Permanently tombstone lead #139\n"
                "• <code>/hours 4.5 micro1</code> — Log hours against Italy 20h/wk cap"
            ),
        )

    if cmd in ("/status", "/cash"):
        import periastra_os

        fin = periastra_finance.build_finance_snapshot(ops_dir)
        bk = fin.get("buckets") or {}
        hsum = periastra_os.compute_hours_summary(periastra_os.load_hours(ops_dir))
        hrs = float(hsum.get("week_hours") or 0.0)
        conn = ops_workflow.init_db(ops_dir)
        live_cnt = int(conn.execute("SELECT COUNT(*) FROM opportunities WHERE crm_stage != 'archived' AND status != 'rejected'").fetchone()[0])
        sent_cnt = int(conn.execute("SELECT COUNT(*) FROM opportunities WHERE crm_stage = 'sent'").fetchone()[0])
        conn.close()
        return (
            "status",
            (
                f"<b>Periastra Live Scoreboard ({dt.date.today().isoformat()})</b>\n"
                f"• Confirmed Cash: <code>${float(bk.get('bucket_1_confirmed_cash_usd', 0)):,.2f}</code>\n"
                f"• Signed Backlog: <code>${float(bk.get('bucket_2_signed_backlog_usd', 0)):,.2f}</code>\n"
                f"• 90d Range: Bear <code>${float(bk.get('forecast_90d_bear_usd', 0)):,.0f}</code> · Base <b>${float(bk.get('forecast_90d_base_usd', 0)):,.0f}</b> · Bull <code>${float(bk.get('forecast_90d_bull_usd', 0)):,.0f}</code>\n"
                f"• Pipeline: <code>{live_cnt}</code> live · <code>{sent_cnt}</code> sent · Hours logged: <code>{hrs:.1f}h / 20.0h</code>"
            ),
        )

    if cmd == "/sent" and len(parts) >= 2 and parts[1].lstrip("#").isdigit():
        opp_id = int(parts[1].lstrip("#"))
        conn = ops_workflow.init_db(ops_dir)
        row = conn.execute("SELECT id, org, title FROM opportunities WHERE id = ?", (opp_id,)).fetchone()
        if not row:
            conn.close()
            return "not_found", f"Opportunity <code>#{opp_id}</code> not found."
        now_iso = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
        conn.execute("UPDATE opportunities SET crm_stage = 'sent', status = 'approved' WHERE id = ?", (opp_id,))
        conn.commit()
        conn.close()
        meta_p = ops_dir / "contact_meta.json"
        meta = json.loads(meta_p.read_text("utf-8")) if meta_p.exists() else {}
        rec = meta.setdefault(str(opp_id), {})
        rec["sent_at"] = now_iso
        rec["followup_day4_due"] = (dt.date.today() + dt.timedelta(days=4)).isoformat()
        rec["followup_day9_due"] = (dt.date.today() + dt.timedelta(days=9)).isoformat()
        meta_p.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
        return (
            "sent",
            f"<b>Marked Sent (#{opp_id})</b>: {html.escape(str(row['org'] or ''))} — {html.escape(str(row['title'] or '')[:70])}\n• Day-4 bump scheduled for <code>{rec['followup_day4_due']}</code>",
        )

    if cmd in ("/skip", "/dismiss") and len(parts) >= 2 and parts[1].lstrip("#").isdigit():
        opp_id = int(parts[1].lstrip("#"))
        res = ops_workflow.dismiss_opportunity(ops_dir, opp_id, reason="telegram_skip", hard_delete=True)
        if res.get("ok"):
            return "skip", f"<b>Permanently Tombstoned (#{opp_id})</b> — will not reappear in future waves."
        return "not_found", f"Opportunity <code>#{opp_id}</code> not found or already pruned."

    if cmd == "/hours" and len(parts) >= 2:
        import periastra_os

        try:
            hrs_val = float(parts[1])
        except ValueError:
            return "invalid", "Usage: <code>/hours 3.5 micro1</code>"
        if hrs_val <= 0 or hrs_val > 20:
            return "invalid", "Hours must be between 0.1 and 20.0 (Italy student permit cap)."
        client = " ".join(parts[2:]).strip() or "consulting"
        summary = periastra_os.log_hours(ops_dir, hrs_val, client, "Logged via Telegram Command Center")
        wk_tot = float(summary.get("week_hours") or hrs_val)
        warn = " <b>(NEAR 20h CAP!)</b>" if wk_tot >= 18.0 else ""
        return "hours", f"<b>Logged {hrs_val:.2f}h</b> ({html.escape(client)}) · ISO-week total: <code>{wk_tot:.2f}h / 20.0h</code>{warn}"

    return "unknown", "Unrecognized command. Send <code>/help</code> for available commands."


def process_telegram_commands(ops_dir: pathlib.Path, allow_network: bool = True) -> dict[str, Any]:
    """Two-way Telegram Command Center: poll authorized owner commands (/status, /sent, /skip, /hours) and reply live."""
    token = _env_or_secret(ops_dir, "TELEGRAM_BOT_TOKEN")
    owner_chat_id = _env_or_secret(ops_dir, "TELEGRAM_CHAT_ID")
    if not allow_network or not token or not owner_chat_id:
        return {"ok": False, "mode": "skipped", "processed": 0, "actions": []}

    state_p = ops_dir / "telegram_state.json"
    st = json.loads(state_p.read_text("utf-8")) if state_p.exists() else {}
    last_uid = int(st.get("last_update_id") or 0)
    url = f"https://api.telegram.org/bot{token}/getUpdates?timeout=0&limit=25"
    if last_uid > 0:
        url += f"&offset={last_uid + 1}"

    try:
        req = urllib.request.Request(url, headers={"User-Agent": "PeriastraCloud/8.0"})
        with urllib.request.urlopen(req, timeout=12) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
    except Exception as exc:
        return {"ok": False, "mode": "error", "error": str(exc)[:180], "processed": 0, "actions": []}

    updates = data.get("result") or []
    max_uid = last_uid
    actions: list[dict[str, Any]] = []
    send_url = f"https://api.telegram.org/bot{token}/sendMessage"
    for upd in updates:
        uid = int(upd.get("update_id") or 0)
        if uid > max_uid:
            max_uid = uid
        msg = upd.get("message") or upd.get("edited_message") or {}
        cid = str((msg.get("chat") or {}).get("id") or "")
        # Hard security gate: ignore ANY sender other than Swapnil's exact TELEGRAM_CHAT_ID
        if cid != str(owner_chat_id):
            continue
        txt = str(msg.get("text") or "").strip()
        if not txt.startswith("/"):
            continue
        act, reply_html = _execute_single_telegram_command(ops_dir, txt)
        actions.append({"update_id": uid, "command": txt[:64], "action": act})
        if reply_html:
            try:
                _post_json(
                    send_url,
                    {"chat_id": owner_chat_id, "text": reply_html, "parse_mode": "HTML", "disable_web_page_preview": True},
                )
            except Exception:
                pass

    if max_uid > last_uid or not state_p.exists():
        state_p.write_text(
            json.dumps(
                {
                    "last_update_id": max_uid,
                    "checked_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                    "processed_last": len(actions),
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
    return {"ok": True, "mode": "polled", "processed": len(actions), "last_update_id": max_uid, "actions": actions}
