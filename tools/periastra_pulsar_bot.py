#!/usr/bin/env python3
"""Periastra Pillar 04 — Pulsar (Director of Communications & Scientific Authority) Bot.

Delivers:
  - Weekly Wednesday 18:00 CET Authority, Dispatches & Manuscripts Digest (zero daily spam!)
  - Persistent `ops/pillar_state/latest_pulsar_brief.json` & `.md`
  - Zero-duplicate idempotency guard (`--dedup`)
Routes to `TELEGRAM_BOT_COMMUNICATIONS` (@swapnil_pulsar_bot) with clean fallback.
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

PULSAR_INLINE_KEYBOARD = {
    "inline_keyboard": [
        [
            {"text": "Authority Summary", "callback_data": "com:status"},
            {"text": "Advance Top Draft", "callback_data": "com:adv_d:0"},
        ],
        [
            {"text": "Advance Top Paper", "callback_data": "com:adv_m:0"},
            {"text": "Undo Last", "callback_data": "com:undo"},
        ],
    ]
}


def load_comms_state(ops_dir: pathlib.Path) -> dict[str, Any]:
    path = ops_dir / "pillar_state" / "communications.json"
    if not path.exists():
        return {"dispatches": [], "manuscripts": [], "items": []}
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            return {"dispatches": [], "manuscripts": [], "items": []}
        return {
            "dispatches": raw.get("dispatches") if isinstance(raw.get("dispatches"), list) else [],
            "manuscripts": raw.get("manuscripts") if isinstance(raw.get("manuscripts"), list) else [],
            "items": raw.get("items") if isinstance(raw.get("items"), list) else [],
        }
    except Exception:
        return {"dispatches": [], "manuscripts": [], "items": []}


def compute_pulsar_metrics(ops_dir: pathlib.Path, ref_date: dt.date | None = None) -> dict[str, Any]:
    today = ref_date or sb._now_cet().date()
    iso = today.isocalendar()
    week_key = f"{iso.year}-W{iso.week:02d}"
    st = load_comms_state(ops_dir)
    dispatches = st["dispatches"]
    manuscripts = st["manuscripts"]
    queued = [d for d in dispatches if str(d.get("status") or "") != "Published"]
    published = [d for d in dispatches if str(d.get("status") or "") == "Published"]
    active_ms = [m for m in manuscripts if str(m.get("stage") or "") != "Published"]
    return {
        "date": today.isoformat(),
        "week_key": week_key,
        "staged_dispatches": len(queued),
        "published_dispatches": len(published),
        "active_manuscripts": len(active_ms),
        "total_manuscripts": len(manuscripts),
        "top_dispatches": queued[:4],
        "top_manuscripts": active_ms[:4],
    }


def compile_pulsar_digest(ops_dir: pathlib.Path, ref_date: dt.date | None = None) -> dict[str, Any]:
    m = compute_pulsar_metrics(ops_dir, ref_date=ref_date)
    d_lines = [
        f"  • [{html.escape(str(d.get('status') or 'Draft'))}] <b>{html.escape(str(d.get('title') or ''))}</b> <i>({html.escape(str(d.get('channel') or 'LinkedIn'))})</i>"
        for d in m["top_dispatches"]
    ]
    ms_lines = [
        f"  • [{html.escape(str(ms.get('stage') or 'Drafting'))}] <b>{html.escape(str(ms.get('title') or ''))}</b> <i>({html.escape(str(ms.get('venue') or 'Preprint'))})</i>"
        for ms in m["top_manuscripts"]
    ]
    html_msg = (
        f"<b>04 · Pulsar — Weekly Scientific Authority Digest ({html.escape(m['week_key'])})</b>\n\n"
        f"• <b>Dispatches:</b> <code>{m['staged_dispatches']}</code> staged · <code>{m['published_dispatches']}</code> published (archived permanently)\n"
        f"• <b>Manuscripts:</b> <code>{m['active_manuscripts']}</code> active / <code>{m['total_manuscripts']}</code> tracked\n\n"
        + ("<b>Staged Dispatches</b>\n" + "\n".join(d_lines) + "\n\n" if d_lines else "")
        + ("<b>Active Manuscripts &amp; Preprints</b>\n" + "\n".join(ms_lines) + "\n\n" if ms_lines else "")
        + "<i>Commands: <code>/draft Title | LinkedIn</code> · <code>/paper Title | Venue</code> · <code>/advance 1</code> · <code>/publish 1</code></i>"
    )
    md_msg = (
        f"# 04 · Pulsar — Weekly Scientific Authority Digest ({m['week_key']})\n\n"
        f"- **Dispatches:** {m['staged_dispatches']} staged | {m['published_dispatches']} published\n"
        f"- **Manuscripts:** {m['active_manuscripts']} active / {m['total_manuscripts']} tracked\n"
    )
    return {"mode": "weekly", "metrics": m, "html": html_msg, "markdown": md_msg, "reply_markup": PULSAR_INLINE_KEYBOARD}


def deliver_pulsar_brief(
    ops_dir: pathlib.Path,
    allow_network: bool = True,
    ref_date: dt.date | None = None,
    dedup: bool = False,
) -> dict[str, Any]:
    report = compile_pulsar_digest(ops_dir, ref_date=ref_date)
    st_dir = ops_dir / "pillar_state"
    st_dir.mkdir(parents=True, exist_ok=True)
    (st_dir / "latest_pulsar_brief.md").write_text(report["markdown"], encoding="utf-8")
    (st_dir / "latest_pulsar_brief.json").write_text(
        json.dumps({"generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(), "metrics": report["metrics"]}, indent=2) + "\n",
        encoding="utf-8",
    )

    dedicated_tok = periastra_notify._env_or_secret(ops_dir, "TELEGRAM_BOT_COMMUNICATIONS")
    relay_tok = periastra_notify._env_or_secret(ops_dir, "TELEGRAM_BOT_TOKEN")
    tok = dedicated_tok or relay_tok
    chat_id = periastra_notify._env_or_secret(ops_dir, "TELEGRAM_CHAT_ID")
    bot_mode = "dedicated_bot" if dedicated_tok else ("master_relay" if relay_tok else "unconfigured")

    slot_k = f"pulsar:weekly:{report['metrics']['week_key']}"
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
    ap = argparse.ArgumentParser(description="Periastra Pillar 04 — Pulsar Weekly Authority & Citations Digest Bot")
    ap.add_argument("--ops-dir", default="ops")
    ap.add_argument("--no-network", action="store_true")
    ap.add_argument("--dedup", action="store_true")
    args = ap.parse_args(argv)
    res = deliver_pulsar_brief(pathlib.Path(args.ops_dir), allow_network=not args.no_network, dedup=args.dedup)
    print(json.dumps(res, indent=2))
    return 0 if res.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
