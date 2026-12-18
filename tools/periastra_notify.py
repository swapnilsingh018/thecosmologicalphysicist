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


_SECRET_REDACT_PATS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"bot\d{6,}:[A-Za-z0-9_-]{20,}"), "bot[REDACTED]"),
    (re.compile(r"([?&](?:key|api_key|token|access_token|secret)=)[^&\s'\"<>]+", re.I), r"\1[REDACTED]"),
    (re.compile(r"(Bearer\s+)[A-Za-z0-9._\-+/=]{12,}", re.I), r"\1[REDACTED]"),
    (re.compile(r"\b(?:ghp_|github_pat_|AIzaSy|gsk_|sk-or-v1-|re_)[A-Za-z0-9._\-]{12,}"), "[REDACTED_KEY]"),
)


def redact_secrets(text: Any) -> str:
    """Scrub bot tokens, Bearer headers, and API keys from exception/error strings before logging."""
    s = str(text or "")
    for pat, repl in _SECRET_REDACT_PATS:
        s = pat.sub(repl, s)
    return s


def _is_authorized_owner_chat(chat: dict[str, Any], sender: dict[str, Any], owner_chat_id: str) -> bool:
    """Require strict 1:1 private chat + matching owner chat_id and sender id."""
    if not owner_chat_id:
        return False
    cid = str((chat or {}).get("id") or "")
    if cid != str(owner_chat_id):
        return False
    ctype = str((chat or {}).get("type") or "").lower()
    if ctype and ctype != "private":
        return False
    fid = str((sender or {}).get("id") or "")
    if fid and fid != str(owner_chat_id):
        return False
    return True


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


PILLAR_BOTS: list[dict[str, str]] = [
    {
        "id": "scientist",
        "code": "00",
        "name": "Ephemeris",
        "role": "Chief of Staff",
        "handle": "@swapnil_ephemeris_bot",
        "avatar": "assets/avatars/ephemeris.jpg",
        "env": "TELEGRAM_BOT_SCIENTIST",
        "purpose": "Chief of Staff — weekly timetable, 07:00 Run-of-Show, meetings & daily output pulse.",
    },
    {
        "id": "treasury",
        "code": "01",
        "name": "Aurum",
        "role": "Chief Financial Officer",
        "handle": "@swapnil_aurum_bot",
        "avatar": "assets/avatars/aurum.jpg",
        "env": "TELEGRAM_BOT_TREASURY",
        "purpose": "Chief Financial Officer — daily cash flow, payouts, expenses, tax reserve & 90d forecast.",
    },
    {
        "id": "laboratory",
        "code": "02",
        "name": "Aether",
        "role": "Principal R&D Director",
        "handle": "@swapnil_aether_bot",
        "avatar": "assets/avatars/aether.jpg",
        "env": "TELEGRAM_BOT_LABORATORY",
        "purpose": f"Principal R&D Director — {(len(list((pathlib.Path(__file__).resolve().parents[1] / 'workbench').glob('*.html'))) + 4) if ((pathlib.Path(__file__).resolve().parents[1] / 'workbench').exists() and list((pathlib.Path(__file__).resolve().parents[1] / 'workbench').glob('*.html'))) else 44} numerical solvers, daily R&D upgrades, arXiv briefs & IP.",
    },
    {
        "id": "mandates",
        "code": "03",
        "name": "Parallax",
        "role": "Head of Deal Intelligence",
        "handle": "@swapnil_parallax_bot",
        "avatar": "assets/avatars/parallax.jpg",
        "env": "TELEGRAM_BOT_MANDATES",
        "purpose": "Head of Deal Intelligence — 3-wave contract radar, grants & deep-tech mandate scoring.",
    },
    {
        "id": "communications",
        "code": "04",
        "name": "Pulsar",
        "role": "Director of Communications",
        "handle": "@swapnil_pulsar_bot",
        "avatar": "assets/avatars/pulsar.jpg",
        "env": "TELEGRAM_BOT_COMMUNICATIONS",
        "purpose": "Director of Communications — technical dispatches, citations & scientific authority.",
    },
    {
        "id": "client_desk",
        "code": "05",
        "name": "Zenith",
        "role": "Managing Partner, Client Desk",
        "handle": "@swapnil_zenith_bot",
        "avatar": "assets/avatars/zenith.jpg",
        "env": "TELEGRAM_BOT_CLIENT_DESK",
        "purpose": "Client Desk Partner — 1-page PoV briefs, verified contacts & Day-4/9 follow-ups.",
    },
    {
        "id": "operations",
        "code": "06",
        "name": "Atlas",
        "role": "Chief Operating Officer",
        "handle": "@periastra_swapnil_bot",
        "avatar": "assets/avatars/atlas.jpg",
        "env": "TELEGRAM_BOT_OPERATIONS",
        "purpose": "Chief Operating Officer — 48-agent cloud fleet, model failover & 24/7 heartbeats.",
    },
]

DEFAULT_SCIENTIST_PLANNER: dict[str, Any] = {
    "meetings": [],
    "time_blocks": [],
    "study_tracks": [],
    "notes": "",
}


def _cet_today_iso() -> str:
    """Return today's date in Europe/Rome (exact EU DST rule)."""
    now_utc = dt.datetime.now(dt.timezone.utc)
    y = now_utc.year
    # Last Sunday of March 01:00 UTC -> Last Sunday of October 01:00 UTC
    mar31 = dt.datetime(y, 3, 31, 1, 0, tzinfo=dt.timezone.utc)
    dst_start = mar31 - dt.timedelta(days=(mar31.weekday() + 1) % 7)
    oct31 = dt.datetime(y, 10, 31, 1, 0, tzinfo=dt.timezone.utc)
    dst_end = oct31 - dt.timedelta(days=(oct31.weekday() + 1) % 7)
    offset = 2 if dst_start <= now_utc < dst_end else 1
    return (now_utc + dt.timedelta(hours=offset)).date().isoformat()


def load_scientist_planner(ops_dir: pathlib.Path) -> dict[str, Any]:
    """Load Pillar 00 (The Scientist) planner while preserving ALL Ephemeris keys."""
    p = ops_dir / "scientist_planner.json"
    if p.exists():
        try:
            raw = json.loads(p.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                merged = dict(raw)
                merged["meetings"] = list(raw.get("meetings") or [])
                merged["time_blocks"] = list(raw.get("time_blocks") or [])
                merged["study_tracks"] = list(raw.get("study_tracks") or [])
                merged["notes"] = str(raw.get("notes") or "")
                merged["updated_at"] = str(raw.get("updated_at") or "")
                return merged
        except Exception:
            pass
    today = _cet_today_iso()
    base = json.loads(json.dumps(DEFAULT_SCIENTIST_PLANNER))
    for m in base["meetings"]:
        if not m.get("date"):
            m["date"] = today
    base["updated_at"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    return base


def save_scientist_planner(ops_dir: pathlib.Path, data: dict[str, Any]) -> dict[str, Any]:
    """Persist Pillar 00 planner state without dropping weekly_timetable, priorities, or token_completions."""
    cur = load_scientist_planner(ops_dir)
    out = dict(cur)
    if isinstance(data, dict):
        for k, v in data.items():
            if k not in ("meetings", "time_blocks", "study_tracks", "notes", "updated_at"):
                out[k] = v
    out["meetings"] = list(data["meetings"]) if isinstance(data.get("meetings"), list) else cur["meetings"]
    out["time_blocks"] = list(data["time_blocks"]) if isinstance(data.get("time_blocks"), list) else cur["time_blocks"]
    out["study_tracks"] = list(data["study_tracks"]) if isinstance(data.get("study_tracks"), list) else cur["study_tracks"]
    out["notes"] = str(data["notes"]) if "notes" in data else cur["notes"]
    out["updated_at"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    ops_dir.mkdir(parents=True, exist_ok=True)
    (ops_dir / "scientist_planner.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return out


def _delivery_ledger_path(ops_dir: pathlib.Path) -> pathlib.Path:
    return ops_dir / "pillar_state" / "delivery_ledger.json"


def was_slot_delivered(ops_dir: pathlib.Path, slot_key: str) -> bool:
    """Return True if a scheduled dispatch slot was already delivered (prevents Cloudflare+GitHub duplicates)."""
    p = _delivery_ledger_path(ops_dir)
    if not p.exists():
        return False
    try:
        raw = json.loads(p.read_text(encoding="utf-8"))
        slots = raw.get("slots") if isinstance(raw, dict) else {}
        return isinstance(slots, dict) and slot_key in slots
    except Exception:
        return False


def mark_slot_delivered(ops_dir: pathlib.Path, slot_key: str) -> None:
    """Record a delivered schedule slot in ops/pillar_state/delivery_ledger.json (keeps last 120 slots)."""
    p = _delivery_ledger_path(ops_dir)
    p.parent.mkdir(parents=True, exist_ok=True)
    slots: dict[str, str] = {}
    if p.exists():
        try:
            raw = json.loads(p.read_text(encoding="utf-8"))
            if isinstance(raw, dict) and isinstance(raw.get("slots"), dict):
                slots = dict(raw["slots"])
        except Exception:
            slots = {}
    slots[slot_key] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    if len(slots) > 120:
        for old_k in sorted(slots, key=lambda k: slots[k])[:-120]:
            slots.pop(old_k, None)
    p.write_text(json.dumps({"slots": slots}, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def get_pillar_bot_matrix(ops_dir: pathlib.Path) -> list[dict[str, Any]]:
    """Return routing status for all 7 pillar Telegram bots (never exposes secrets)."""
    master_ok = bool(_env_or_secret(ops_dir, "TELEGRAM_BOT_TOKEN"))
    chat_ok = bool(_env_or_secret(ops_dir, "TELEGRAM_CHAT_ID"))
    rows: list[dict[str, Any]] = []
    for spec in PILLAR_BOTS:
        dedicated = bool(_env_or_secret(ops_dir, spec["env"]))
        if not chat_ok:
            mode = "unconfigured"
        elif dedicated:
            mode = "dedicated_bot"
        elif master_ok:
            mode = "master_relay"
        else:
            mode = "unconfigured"
        rows.append(
            {
                "id": spec["id"],
                "code": spec["code"],
                "name": spec["name"],
                "role": spec.get("role", ""),
                "handle": spec.get("handle", ""),
                "avatar": spec.get("avatar", ""),
                "env": spec["env"],
                "purpose": spec["purpose"],
                "dedicated": dedicated,
                "active": mode != "unconfigured",
                "mode": mode,
            }
        )
    return rows


def send_telegram_dispatch(
    ops_dir: pathlib.Path,
    subject: str,
    body_md: str,
    *,
    token_override: str = "",
    reply_markup: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Push clickable executive dispatch to your phone via Telegram Bot API (100% free)."""
    token = token_override.strip() or _env_or_secret(ops_dir, "TELEGRAM_BOT_TOKEN")
    chat_id = _env_or_secret(ops_dir, "TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        return {"ok": False, "channel": "telegram", "mode": "unconfigured"}

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    full_md = f"**{subject}**\n\n{body_md}"
    chunks = _split_chunks(full_md, max_len=2600)[:6]
    sent_ids: list[int] = []
    for idx, chunk in enumerate(chunks):
        tg_html = _markdown_to_telegram_html(chunk)
        if len(tg_html) > 4000:
            tg_html = tg_html[:3980].rsplit("\n", 1)[0]
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "text": tg_html,
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
        }
        if reply_markup and idx == len(chunks) - 1:
            payload["reply_markup"] = reply_markup
        try:
            code, data = _post_json(url, payload)
            if code == 200 and data.get("ok"):
                sent_ids.append(int((data.get("result") or {}).get("message_id") or 0))
        except Exception as exc:
            try:
                fb: dict[str, Any] = {
                    "chat_id": chat_id,
                    "text": chunk[:3980],
                    "disable_web_page_preview": True,
                }
                if reply_markup and idx == len(chunks) - 1:
                    fb["reply_markup"] = reply_markup
                code2, data2 = _post_json(url, fb)
                if code2 == 200 and data2.get("ok"):
                    sent_ids.append(int((data2.get("result") or {}).get("message_id") or 0))
                    continue
            except Exception:
                pass
            return {"ok": False, "channel": "telegram", "error": redact_secrets(exc)[:200], "sent_chunks": len(sent_ids)}
    return {"ok": len(sent_ids) > 0, "channel": "telegram", "mode": "sent", "chunks": len(sent_ids), "message_ids": sent_ids}


def send_pillar_telegram(
    ops_dir: pathlib.Path,
    pillar_id: str,
    subject: str,
    body_md: str,
    *,
    reply_markup: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Route a Telegram alert through a pillar's dedicated bot (or master relay with clean pillar tag)."""
    spec = next((b for b in PILLAR_BOTS if b["id"] == pillar_id), None)
    if not spec:
        return send_telegram_dispatch(ops_dir, subject, body_md, reply_markup=reply_markup)
    dedicated_tok = _env_or_secret(ops_dir, spec["env"])
    if dedicated_tok:
        res = send_telegram_dispatch(ops_dir, subject, body_md, token_override=dedicated_tok, reply_markup=reply_markup)
        res["pillar"] = pillar_id
        res["bot_mode"] = "dedicated_bot"
        return res
    tagged_subject = f"[{spec['code']} · {spec['name']}] {subject}"
    res = send_telegram_dispatch(ops_dir, tagged_subject, body_md, reply_markup=reply_markup)
    res["pillar"] = pillar_id
    res["bot_mode"] = "master_relay"
    return res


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
        return {"ok": False, "channel": "resend", "to": to_email, "error": redact_secrets(exc)[:200]}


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
        return {"ok": False, "channel": "webhook", "error": redact_secrets(exc)[:200]}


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
        return {"ok": False, "mode": "oauth2_error", "error": redact_secrets(exc)[:180]}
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
        return {"ok": False, "channel": "gmail_oauth2_draft", "error": redact_secrets(exc)[:180]}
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
        return {"ok": False, "channel": "gmail_oauth2_draft", "error": redact_secrets(exc)[:200]}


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
                "<b>Periastra 7-Pillar Command Center</b>\n"
                "<b>00 · Ephemeris — Chief of Staff</b>\n"
                "• <code>/agenda</code> — Today's meetings, time-blocks &amp; study tracks\n"
                "• <code>/meet 15:30 Scoping call</code> — Add meeting\n"
                "• <code>/block 09:00-11:30 Derivation</code> — Add daily time-block\n"
                "• <code>/study Cosmology 80</code> — Update study syllabus %\n"
                "<b>01 · Treasury</b>\n"
                "• <code>/cash</code> or <code>/status</code> — Live daily cash delta, MTD, 90d range &amp; blended task rate\n"
                "• <code>/paid 12 Mercor bonus</code> — Log real cash payout\n"
                "• <code>/task medium 2</code> — Log Easy/Medium/Hard tiered tasks\n"
                "• <code>/expense 45 Cloud GPU</code> — Log expense\n"
                "<b>05 · Client Desk &amp; 06 · Operations</b>\n"
                "• <code>/sent 139</code> — Mark sent &amp; schedule Day-4 / Day-9 follow-ups\n"
                "• <code>/skip 139</code> — Permanently tombstone lead #139\n"
                "• <code>/hours 4.5 DeepWork</code> — Log focused hours"
            ),
        )

    if cmd in ("/today", "/agenda", "/weekly", "/timetable", "/tt", "/done", "/token", "/log", "/priority", "/exam", "/vanguard", "/s"):
        import periastra_scientist_bot

        return periastra_scientist_bot.handle_scientist_message(ops_dir, txt)

    if cmd == "/meet" and len(parts) >= 3:
        import periastra_scientist_bot

        time_str = parts[1].strip()
        title = " ".join(parts[2:]).strip()
        pl = load_scientist_planner(ops_dir)
        pl["meetings"].append(
            {
                "id": f"m-{int(dt.datetime.now(dt.timezone.utc).timestamp())}",
                "date": periastra_scientist_bot._now_cet().date().isoformat(),
                "time": time_str,
                "title": title,
                "participant": "",
                "location": "Online",
                "done": False,
            }
        )
        save_scientist_planner(ops_dir, pl)
        return "meet", f"<b>Meeting Scheduled</b> · <code>{html.escape(time_str)}</code> — {html.escape(title)}"

    if cmd == "/block" and len(parts) >= 3:
        span = parts[1].strip()
        start_t, end_t = (span.split("-", 1) + [""])[:2] if "-" in span else (span, "")
        task = " ".join(parts[2:]).strip()
        pl = load_scientist_planner(ops_dir)
        pl["time_blocks"].append(
            {
                "id": f"b-{int(dt.datetime.now(dt.timezone.utc).timestamp())}",
                "start": start_t,
                "end": end_t or start_t,
                "task": task,
                "category": "Deep Work",
                "done": False,
            }
        )
        save_scientist_planner(ops_dir, pl)
        return "block", f"<b>Time-Block Added</b> · <code>{html.escape(start_t)}-{html.escape(end_t or start_t)}</code> — {html.escape(task)}"

    if cmd == "/study" and len(parts) >= 3 and parts[-1].rstrip("%").isdigit():
        pct = max(0, min(100, int(parts[-1].rstrip("%"))))
        topic = " ".join(parts[1:-1]).strip()
        pl = load_scientist_planner(ops_dir)
        matched = False
        for s in pl["study_tracks"]:
            if topic.lower() in str(s.get("topic") or "").lower():
                s["progress"] = pct
                matched = True
                break
        if not matched:
            pl["study_tracks"].append(
                {
                    "id": f"s-{int(dt.datetime.now(dt.timezone.utc).timestamp())}",
                    "topic": topic,
                    "progress": pct,
                    "target": "Research syllabus",
                }
            )
        save_scientist_planner(ops_dir, pl)
        return "study", f"<b>Study Track Updated</b> · {html.escape(topic)}: <code>{pct}%</code>"

    if cmd == "/paid" and len(parts) >= 2:
        try:
            amt = float(parts[1].lstrip("$€"))
        except ValueError:
            return "invalid", "Usage: <code>/paid 12 Mercor adjustment</code>"
        if amt <= 0:
            return "invalid", "Amount must be greater than 0."
        src = parts[2] if len(parts) >= 3 else "Direct"
        note = " ".join(parts[3:]).strip() or f"{src} payout via Telegram"
        res = periastra_finance.log_payout(
            ops_dir,
            {"project_id": src.lower(), "source": src, "gross_usd": amt, "net_usd": amt, "notes": note},
        )
        fin = periastra_finance.build_finance_snapshot(ops_dir)
        dp = fin.get("daily_pulse") or {}
        return (
            "paid",
            (
                f"<b>Treasury Payout Logged</b> · <code>+${amt:,.2f}</code> ({html.escape(src)})\n"
                f"• Today's Delta: <code>${float(dp.get('today_delta_usd', 0)):,.2f}</code> · MTD: <code>${float(dp.get('mtd_usd', 0)):,.2f}</code>\n"
                f"• Month Key: <code>{html.escape(str(res.get('month_key') or ''))}</code>"
            ),
        )

    if cmd == "/task" and len(parts) >= 2:
        tier = parts[1].strip().lower()
        cnt = int(parts[2]) if len(parts) >= 3 and parts[2].isdigit() else 1
        fin = periastra_finance.build_finance_snapshot(ops_dir)
        s = fin.get("settings") or {}
        rate_map = {
            "easy": float(s.get("tier_easy_usd") or 440.0),
            "medium": float(s.get("tier_medium_usd") or 750.0),
            "med": float(s.get("tier_medium_usd") or 750.0),
            "hard": float(s.get("tier_hard_usd") or 1150.0),
        }
        if tier not in rate_map:
            return "invalid", "Usage: <code>/task easy|medium|hard [count]</code>"
        amt = round(rate_map[tier] * max(1, cnt), 2)
        periastra_finance.log_payout(
            ops_dir,
            {
                "project_id": "ai-tasks",
                "source": f"Tiered Task ({tier.title()})",
                "gross_usd": amt,
                "net_usd": amt,
                "notes": f"{cnt}x {tier} task logged via Telegram",
            },
        )
        return "task", f"<b>Logged {cnt}× {tier.title()} Task</b> · <code>+${amt:,.2f}</code> added to Treasury."

    if cmd == "/expense" and len(parts) >= 2:
        try:
            amt = float(parts[1].lstrip("$€"))
        except ValueError:
            return "invalid", "Usage: <code>/expense 45 Cloud GPU</code>"
        if amt <= 0:
            return "invalid", "Expense amount must be greater than 0."
        cat = parts[2] if len(parts) >= 3 else "Operations"
        note = " ".join(parts[3:]).strip() or cat
        periastra_finance.log_expense(ops_dir, {"amount_usd": amt, "category": cat, "notes": note})
        return "expense", f"<b>Expense Logged</b> · <code>-${amt:,.2f}</code> ({html.escape(cat)})"

    if cmd in ("/status", "/cash"):
        import periastra_os

        fin = periastra_finance.build_finance_snapshot(ops_dir)
        bk = fin.get("buckets") or {}
        dp = fin.get("daily_pulse") or {}
        hsum = periastra_os.compute_hours_summary(periastra_os.load_hours(ops_dir))
        hrs = float(hsum.get("week_hours") or 0.0)
        conn = ops_workflow.init_db(ops_dir)
        live_cnt = int(conn.execute("SELECT COUNT(*) FROM opportunities WHERE crm_stage != 'archived' AND status != 'rejected'").fetchone()[0])
        sent_cnt = int(conn.execute("SELECT COUNT(*) FROM opportunities WHERE crm_stage = 'sent'").fetchone()[0])
        conn.close()
        return (
            "status",
            (
                f"<b>Periastra Treasury Pulse ({dt.date.today().isoformat()})</b>\n"
                f"• Today's Delta: <code>${float(dp.get('today_delta_usd', 0)):,.2f}</code> · 7-Day: <code>${float(dp.get('last_7d_usd', 0)):,.2f}</code> · MTD: <code>${float(dp.get('mtd_usd', 0)):,.2f}</code>\n"
                f"• Confirmed Cash: <code>${float(bk.get('bucket_1_confirmed_cash_usd', 0)):,.2f}</code> · Backlog: <code>${float(bk.get('bucket_2_signed_backlog_usd', 0)):,.2f}</code>\n"
                f"• Dynamic Blended Task Rate: <code>${float(dp.get('dynamic_blended_task_usd', 0)):,.0f}</code> · Tax Reserve: <code>€{float(dp.get('italy_tax_vault_eur', 0)):,.0f}</code>\n"
                f"• 90d Range: Bear <code>${float(bk.get('forecast_90d_bear_usd', 0)):,.0f}</code> · Base <b>${float(bk.get('forecast_90d_base_usd', 0)):,.0f}</b> · Bull <code>${float(bk.get('forecast_90d_bull_usd', 0)):,.0f}</code>\n"
                f"• Mandates: <code>{live_cnt}</code> live · <code>{sent_cnt}</code> sent · Logged: <code>{hrs:.1f}h</code>"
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
            return "invalid", "Usage: <code>/hours 3.5 DeepWork</code>"
        if hrs_val <= 0 or hrs_val > 24:
            return "invalid", "Hours must be between 0.1 and 24.0."
        client = " ".join(parts[2:]).strip() or "deep-work"
        summary = periastra_os.log_hours(ops_dir, hrs_val, client, "Logged via Telegram Command Center")
        wk_tot = float(summary.get("this_week_hours") or summary.get("week_hours") or hrs_val)
        return "hours", f"<b>Logged {hrs_val:.2f}h</b> ({html.escape(client)}) · Week total: <code>{wk_tot:.2f}h</code>"

    return "unknown", "Unrecognized command. Send <code>/help</code> for available commands."


def process_telegram_commands(ops_dir: pathlib.Path, allow_network: bool = True) -> dict[str, Any]:
    """Two-way 7-Pillar Telegram Command Center: poll master + any dedicated pillar bots and reply live."""
    owner_chat_id = _env_or_secret(ops_dir, "TELEGRAM_CHAT_ID")
    if not allow_network or not owner_chat_id:
        return {"ok": False, "mode": "skipped", "processed": 0, "actions": []}

    # Collect unique (bot_key, token) pairs so master + any dedicated pillar bots are all polled cleanly
    bot_tokens: list[tuple[str, str]] = []
    seen_toks: set[str] = set()
    master_tok = _env_or_secret(ops_dir, "TELEGRAM_BOT_TOKEN")
    if master_tok:
        bot_tokens.append(("master", master_tok))
        seen_toks.add(master_tok)
    for spec in PILLAR_BOTS:
        tok = _env_or_secret(ops_dir, spec["env"])
        if tok and tok not in seen_toks:
            bot_tokens.append((spec["id"], tok))
            seen_toks.add(tok)

    if not bot_tokens:
        return {"ok": False, "mode": "skipped", "processed": 0, "actions": []}

    state_p = ops_dir / "telegram_state.json"
    st = json.loads(state_p.read_text("utf-8")) if state_p.exists() else {}
    per_bot_offsets: dict[str, int] = dict(st.get("per_bot_offsets") or {})
    if "master" not in per_bot_offsets and int(st.get("last_update_id") or 0) > 0:
        per_bot_offsets["master"] = int(st.get("last_update_id") or 0)

    actions: list[dict[str, Any]] = []
    errors: list[str] = []
    changed = False

    for bot_key, token in bot_tokens:
        last_uid = int(per_bot_offsets.get(bot_key) or 0)
        url = f"https://api.telegram.org/bot{token}/getUpdates?timeout=0&limit=25"
        if last_uid > 0:
            url += f"&offset={last_uid + 1}"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "PeriastraCloud/8.0"})
            with urllib.request.urlopen(req, timeout=12) as resp:
                data = json.loads(resp.read().decode("utf-8", errors="replace"))
        except urllib.error.HTTPError as exc:
            if exc.code == 409:
                continue  # Live Cloudflare Edge webhook active for this bot
            errors.append(f"{bot_key}: {redact_secrets(exc)[:120]}")
            continue
        except Exception as exc:
            errors.append(f"{bot_key}: {redact_secrets(exc)[:120]}")
            continue

        updates = data.get("result") or []
        max_uid = last_uid
        send_url = f"https://api.telegram.org/bot{token}/sendMessage"
        ans_url = f"https://api.telegram.org/bot{token}/answerCallbackQuery"
        for upd in updates:
            uid = int(upd.get("update_id") or 0)
            if uid > max_uid:
                max_uid = uid
            cb = upd.get("callback_query") or {}
            if cb:
                cb_chat = (cb.get("message") or {}).get("chat") or {}
                cb_from = cb.get("from") or {}
                cb_data = str(cb.get("data") or "").strip()
                if _is_authorized_owner_chat(cb_chat, cb_from, str(owner_chat_id)) and cb_data:
                    import periastra_scientist_bot

                    act, reply_html = periastra_scientist_bot.handle_scientist_callback(ops_dir, cb_data)
                    actions.append({"bot": bot_key, "update_id": uid, "command": cb_data[:64], "action": act})
                    try:
                        _post_json(ans_url, {"callback_query_id": str(cb.get("id") or ""), "text": "Logged"})
                    except Exception:
                        pass
                    if reply_html:
                        periastra_scientist_bot._send_html_safely(send_url, str(owner_chat_id), reply_html)
                continue
            msg = upd.get("message") or upd.get("edited_message") or {}
            if not _is_authorized_owner_chat(msg.get("chat") or {}, msg.get("from") or {}, str(owner_chat_id)):
                continue
            txt = str(msg.get("text") or "").strip()
            if not txt:
                continue
            if bot_key == "scientist":
                import periastra_scientist_bot

                act, reply_html = periastra_scientist_bot.handle_scientist_message(ops_dir, txt)
            else:
                if not txt.startswith("/"):
                    continue
                act, reply_html = _execute_single_telegram_command(ops_dir, txt)
            actions.append({"bot": bot_key, "update_id": uid, "command": txt[:64], "action": act})
            if reply_html:
                try:
                    _post_json(
                        send_url,
                        {"chat_id": owner_chat_id, "text": reply_html, "parse_mode": "HTML", "disable_web_page_preview": True},
                    )
                except Exception:
                    pass
        if max_uid > last_uid:
            per_bot_offsets[bot_key] = max_uid
            changed = True

    if changed or not state_p.exists():
        state_p.write_text(
            json.dumps(
                {
                    "last_update_id": int(per_bot_offsets.get("master") or 0),
                    "per_bot_offsets": per_bot_offsets,
                    "bots_polled": [k for k, _ in bot_tokens],
                    "checked_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                    "processed_last": len(actions),
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
    return {
        "ok": len(errors) < len(bot_tokens),
        "mode": "polled",
        "bots_polled": [k for k, _ in bot_tokens],
        "processed": len(actions),
        "last_update_id": int(per_bot_offsets.get("master") or 0),
        "actions": actions,
        "errors": errors,
    }
