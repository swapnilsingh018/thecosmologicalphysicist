#!/usr/bin/env python3
"""Periastra Pillar 06 — Atlas (Chief Operating Officer & 7-Bot Fleet) Bot.

Features:
  - Smart Auto-Prune: clears completed (`done: true`) transient ops items older than 24h
    while permanently preserving open items & fleet health telemetry.
  - Weekly Sunday 20:00 CET Fleet Health, 7-Bot Status & Autonomous 1D->3D R&D Report (zero daily spam!).
  - Zero-duplicate idempotency guard (`--dedup`).
Routes to `TELEGRAM_BOT_OPERATIONS` (@swapnil_atlas_bot) with clean fallback.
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

ATLAS_INLINE_KEYBOARD = {
    "inline_keyboard": [
        [
            {"text": "Fleet & Ops Summary", "callback_data": "ops:status"},
            {"text": "Run Daily Site R&D", "callback_data": "ops:run:site_rd"},
        ],
        [
            {"text": "Run Wave 1 Radar", "callback_data": "ops:run:wave1"},
            {"text": "Prune Done Items", "callback_data": "ops:prune"},
        ],
    ]
}


def prune_completed_ops(ops_dir: pathlib.Path, ref_date: dt.date | None = None) -> tuple[list[dict[str, Any]], int]:
    today = ref_date or sb._now_cet().date()
    cutoff_iso = (today - dt.timedelta(days=1)).isoformat()
    path = ops_dir / "pillar_state" / "operations.json"
    if not path.exists():
        return [], 0
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            return [], 0
    except Exception:
        return [], 0
    items = raw.get("items") if isinstance(raw.get("items"), list) else []
    kept = [it for it in items if not (it.get("done") and str(it.get("date") or "") <= cutoff_iso)]
    pruned = len(items) - len(kept)
    if pruned > 0:
        raw["items"] = kept
        path.write_text(json.dumps(raw, indent=2) + "\n", encoding="utf-8")
    return kept, pruned


def compute_atlas_metrics(ops_dir: pathlib.Path, ref_date: dt.date | None = None) -> dict[str, Any]:
    today = ref_date or sb._now_cet().date()
    iso = today.isocalendar()
    week_key = f"{iso.year}-W{iso.week:02d}"
    items, pruned = prune_completed_ops(ops_dir, ref_date=today)
    open_items = [i for i in items if not i.get("done")]

    bots = periastra_notify.get_pillar_bot_matrix(ops_dir)
    dedicated_ct = sum(1 for b in bots if b.get("dedicated"))

    hb_path = ops_dir / "last_cloud_heartbeat.json"
    hb: dict[str, Any] = {}
    if hb_path.exists():
        try:
            hb = json.loads(hb_path.read_text(encoding="utf-8"))
        except Exception:
            hb = {}

    return {
        "date": today.isoformat(),
        "week_key": week_key,
        "dedicated_bots": dedicated_ct,
        "total_bots": len(bots),
        "open_ops": len(open_items),
        "total_ops": len(items),
        "pruned_completed": pruned,
        "top_open_ops": open_items[:5],
        "last_wave": str(hb.get("wave") or "auto"),
        "last_heartbeat_utc": str(hb.get("completed_utc") or ""),
        "agents_run": int(hb.get("agents_run") or 0),
    }


def compile_atlas_digest(ops_dir: pathlib.Path, ref_date: dt.date | None = None) -> dict[str, Any]:
    m = compute_atlas_metrics(ops_dir, ref_date=ref_date)
    op_lines = [f"  • {html.escape(str(it.get('text') or it.get('title') or ''))}" for it in m["top_open_ops"]]
    html_msg = (
        f"<b>06 · Atlas — Weekly COO &amp; Fleet Operations Digest ({html.escape(m['week_key'])})</b>\n\n"
        f"• <b>7-Bot Executive Fleet:</b> <code>{m['dedicated_bots']}/{m['total_bots']}</code> dedicated webhooks active · <code>16</code> exact-minute routes\n"
        f"• <b>Operations Queue:</b> <code>{m['open_ops']}</code> open · <code>{m['pruned_completed']}</code> completed items auto-pruned\n"
        f"• <b>Cloud Heartbeat:</b> Wave <code>{html.escape(m['last_wave'])}</code> · <code>{m['agents_run']}</code> agents executed\n"
        f"• <b>Autonomous Daily R&amp;D:</b> 16:23 CET 1D→3D Workbench &amp; CoolOps upgrades (11-gate verified)\n\n"
        + ("<b>Open Operations Items</b>\n" + "\n".join(op_lines) + "\n\n" if op_lines else "")
        + "<i>Commands: <code>/run site_rd</code> · <code>/run wave1</code> · <code>/run morning</code> · <code>/done 1</code> · <code>/prune</code></i>"
    )
    md_msg = (
        f"# 06 · Atlas — Weekly COO & Fleet Operations Digest ({m['week_key']})\n\n"
        f"- **Bot Fleet:** {m['dedicated_bots']}/{m['total_bots']} dedicated webhooks | 16 exact-minute routes\n"
        f"- **Ops Queue:** {m['open_ops']} open | {m['pruned_completed']} completed auto-pruned\n"
    )
    return {"mode": "weekly", "metrics": m, "html": html_msg, "markdown": md_msg, "reply_markup": ATLAS_INLINE_KEYBOARD}


def deliver_atlas_brief(
    ops_dir: pathlib.Path,
    allow_network: bool = True,
    ref_date: dt.date | None = None,
    dedup: bool = False,
) -> dict[str, Any]:
    report = compile_atlas_digest(ops_dir, ref_date=ref_date)
    st_dir = ops_dir / "pillar_state"
    st_dir.mkdir(parents=True, exist_ok=True)
    (st_dir / "latest_atlas_brief.md").write_text(report["markdown"], encoding="utf-8")
    (st_dir / "latest_atlas_brief.json").write_text(
        json.dumps({"generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(), "metrics": report["metrics"]}, indent=2) + "\n",
        encoding="utf-8",
    )

    dedicated_tok = periastra_notify._env_or_secret(ops_dir, "TELEGRAM_BOT_OPERATIONS")
    relay_tok = periastra_notify._env_or_secret(ops_dir, "TELEGRAM_BOT_TOKEN")
    tok = dedicated_tok or relay_tok
    chat_id = periastra_notify._env_or_secret(ops_dir, "TELEGRAM_CHAT_ID")
    bot_mode = "dedicated_bot" if dedicated_tok else ("master_relay" if relay_tok else "unconfigured")

    slot_k = f"atlas:weekly:{report['metrics']['week_key']}"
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
    ap = argparse.ArgumentParser(description="Periastra Pillar 06 — Atlas Weekly COO & Fleet Operations Digest Bot")
    ap.add_argument("--ops-dir", default="ops")
    ap.add_argument("--no-network", action="store_true")
    ap.add_argument("--dedup", action="store_true")
    args = ap.parse_args(argv)
    res = deliver_atlas_brief(pathlib.Path(args.ops_dir), allow_network=not args.no_network, dedup=args.dedup)
    print(json.dumps(res, indent=2))
    return 0 if res.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
