#!/usr/bin/env python3
"""Periastra Pillar 05 — Zenith (Managing Partner, Client Desk) Bot.

Delivers:
  - Twice-weekly Tuesday & Friday 10:00 CET Client Milestones & Deliverables Check-In (zero daily spam!)
  - Persistent `ops/pillar_state/latest_zenith_brief.json` & `.md`
  - Zero-duplicate idempotency guard (`--dedup`)
Routes to `TELEGRAM_BOT_CLIENT_DESK` (@swapnil_zenith_bot) with clean fallback.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import pathlib
import sys
from typing import Any

TOOLS_DIR = pathlib.Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import periastra_notify  # noqa: E402
import periastra_scientist_bot as sb  # noqa: E402

ZENITH_INLINE_KEYBOARD = {
    "inline_keyboard": [
        [
            {"text": "Client Desk Summary", "callback_data": "zen:status"},
            {"text": "Advance Top Milestone", "callback_data": "zen:adv:0"},
        ],
        [
            {"text": "Undo Last Milestone", "callback_data": "zen:undo"},
        ],
    ]
}


def load_client_state(ops_dir: pathlib.Path) -> dict[str, Any]:
    path = ops_dir / "pillar_state" / "client_desk.json"
    if not path.exists():
        return {"milestones": [], "items": []}
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            return {"milestones": [], "items": []}
        return {
            "milestones": raw.get("milestones") if isinstance(raw.get("milestones"), list) else [],
            "items": raw.get("items") if isinstance(raw.get("items"), list) else [],
        }
    except Exception:
        return {"milestones": [], "items": []}


def compute_zenith_metrics(ops_dir: pathlib.Path, ref_date: dt.date | None = None) -> dict[str, Any]:
    today = ref_date or sb._now_cet().date()
    st = load_client_state(ops_dir)
    milestones = st["milestones"]
    active = [m for m in milestones if str(m.get("stage") or "") != "Invoiced"]
    delivered = [m for m in milestones if str(m.get("stage") or "") == "Delivered"]
    invoiced = [m for m in milestones if str(m.get("stage") or "") == "Invoiced"]
    return {
        "date": today.isoformat(),
        "total_milestones": len(milestones),
        "active_milestones": len(active),
        "delivered_milestones": len(delivered),
        "invoiced_milestones": len(invoiced),
        "top_active": active[:5],
    }


def compile_zenith_checkin(ops_dir: pathlib.Path, ref_date: dt.date | None = None) -> dict[str, Any]:
    m = compute_zenith_metrics(ops_dir, ref_date=ref_date)
    lines = [
        f"  • [{html.escape(str(x.get('stage') or 'In Progress'))}] <b>{html.escape(str(x.get('title') or ''))}</b>"
        + (f" <i>({html.escape(str(x.get('client')))})</i>" if x.get("client") else "")
        for x in m["top_active"]
    ]
    html_msg = (
        f"<b>05 · Zenith — Client Desk Check-In ({html.escape(m['date'])})</b>\n\n"
        f"• <b>Active Milestones:</b> <code>{m['active_milestones']}</code> · <b>Delivered:</b> <code>{m['delivered_milestones']}</code> · <b>Invoiced:</b> <code>{m['invoiced_milestones']}</code>\n\n"
        + ("<b>Active Client Deliverables</b>\n" + "\n".join(lines) + "\n\n" if lines else "<i>No open client milestones right now.</i>\n\n")
        + "<i>Commands: send <code>Deliverable | Client</code> · <code>/deliver ...</code> · <code>/advance 1</code> · <code>/invoice 1</code></i>"
    )
    md_msg = (
        f"# 05 · Zenith — Client Desk Check-In ({m['date']})\n\n"
        f"- **Active Milestones:** {m['active_milestones']} | **Delivered:** {m['delivered_milestones']} | **Invoiced:** {m['invoiced_milestones']}\n"
    )
    return {"mode": "checkin", "metrics": m, "html": html_msg, "markdown": md_msg, "reply_markup": ZENITH_INLINE_KEYBOARD}


def deliver_zenith_brief(
    ops_dir: pathlib.Path,
    allow_network: bool = True,
    ref_date: dt.date | None = None,
    dedup: bool = False,
) -> dict[str, Any]:
    report = compile_zenith_checkin(ops_dir, ref_date=ref_date)
    st_dir = ops_dir / "pillar_state"
    st_dir.mkdir(parents=True, exist_ok=True)
    (st_dir / "latest_zenith_brief.md").write_text(report["markdown"], encoding="utf-8")
    (st_dir / "latest_zenith_brief.json").write_text(
        json.dumps({"generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(), "metrics": report["metrics"]}, indent=2) + "\n",
        encoding="utf-8",
    )

    dedicated_tok = periastra_notify._env_or_secret(ops_dir, "TELEGRAM_BOT_CLIENT_DESK")
    relay_tok = periastra_notify._env_or_secret(ops_dir, "TELEGRAM_BOT_TOKEN")
    tok = dedicated_tok or relay_tok
    chat_id = periastra_notify._env_or_secret(ops_dir, "TELEGRAM_CHAT_ID")
    bot_mode = "dedicated_bot" if dedicated_tok else ("master_relay" if relay_tok else "unconfigured")

    slot_k = f"zenith:checkin:{report['metrics']['date']}"
    if dedup and periastra_notify.was_slot_delivered(ops_dir, slot_k):
        return {"ok": True, "delivered": False, "skipped": "already_delivered", "slot": slot_k, "bot_mode": bot_mode, "metrics": report["metrics"]}

    if not allow_network or not tok or not chat_id:
        return {"ok": True, "delivered": False, "bot_mode": bot_mode, "metrics": report["metrics"]}

    send_url = f"https://api.telegram.org/bot{tok}/sendMessage"
    try:
        sb._send_html_safely(send_url, chat_id, report["html"], reply_markup=report["reply_markup"])
        periastra_notify.mark_slot_delivered(ops_dir, slot_k)
        return {"ok": True, "delivered": True, "bot_mode": bot_mode, "metrics": report["metrics"]}
    except Exception as exc:
        return {"ok": False, "delivered": False, "bot_mode": bot_mode, "error": periastra_notify.redact_secrets(exc)[:220]}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Periastra Pillar 05 — Zenith Tue & Fri Client Desk Check-In Bot")
    ap.add_argument("--ops-dir", default="ops")
    ap.add_argument("--no-network", action="store_true")
    ap.add_argument("--dedup", action="store_true")
    args = ap.parse_args(argv)
    res = deliver_zenith_brief(pathlib.Path(args.ops_dir), allow_network=not args.no_network, dedup=args.dedup)
    print(json.dumps(res, indent=2))
    return 0 if res.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
