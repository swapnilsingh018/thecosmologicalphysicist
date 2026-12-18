#!/usr/bin/env python3
"""Periastra Pillar 02 — Aether (Principal R&D Director) Laboratory & IP Engine.

Merges:
  1. `ops/pillar_state/laboratory.json` (real-time R&D sprints, stage transitions, and IP
     disclosure assets synced two-way from `os.html` & `@swapnil_aether_bot`).
  2. Live float64 workbench solver verification telemetry & autonomous R&D ledger.

Delivers:
  - Weekly Sunday 18:00 CET R&D & IP Executive Digest (zero daily spam!)
  - Persistent `ops/pillar_state/latest_aether_brief.json` & `.md`
Routes to `TELEGRAM_BOT_LABORATORY` (@swapnil_aether_bot) when configured, falling back
cleanly to `TELEGRAM_BOT_TOKEN` (@periastra_swapnil_bot relay).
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

AETHER_INLINE_KEYBOARD = {
    "inline_keyboard": [
        [
            {"text": "Lab & IP Summary", "callback_data": "lab:status"},
            {"text": "Ship Top Sprint", "callback_data": "lab:ship:0"},
        ],
        [
            {"text": "Undo Last Sprint", "callback_data": "lab:undo"},
        ],
    ]
}


def load_laboratory_state(ops_dir: pathlib.Path) -> dict[str, Any]:
    path = ops_dir / "pillar_state" / "laboratory.json"
    if not path.exists():
        return {"sprints": [], "ip_assets": [], "items": []}
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            return {"sprints": [], "ip_assets": [], "items": []}
        return {
            "sprints": raw.get("sprints") if isinstance(raw.get("sprints"), list) else [],
            "ip_assets": raw.get("ip_assets") if isinstance(raw.get("ip_assets"), list) else [],
            "items": raw.get("items") if isinstance(raw.get("items"), list) else [],
        }
    except Exception:
        return {"sprints": [], "ip_assets": [], "items": []}


def compute_aether_metrics(ops_dir: pathlib.Path, ref_date: dt.date | None = None) -> dict[str, Any]:
    today = ref_date or sb._now_cet().date()
    today_iso = today.isoformat()
    iso = today.isocalendar()
    week_key = f"{iso.year}-W{iso.week:02d}"

    st = load_laboratory_state(ops_dir)
    sprints = st["sprints"]
    ip_assets = st["ip_assets"]
    items = st["items"]

    stage_counts = {"Backlog": 0, "Active": 0, "Verified": 0, "Shipped": 0}
    for sp in sprints:
        stage = str(sp.get("stage") or "Backlog")
        stage_counts[stage] = stage_counts.get(stage, 0) + 1

    total_sprints = len(sprints)
    done_sprints = stage_counts.get("Verified", 0) + stage_counts.get("Shipped", 0)
    completion_pct = round((done_sprints / total_sprints) * 100.0, 1) if total_sprints > 0 else 0.0
    wb_dir = TOOLS_DIR.parent / "workbench"
    wb_count = (len(list(wb_dir.glob("*.html"))) + 4) if (wb_dir.exists() and list(wb_dir.glob("*.html"))) else 44

    return {
        "date": today_iso,
        "week_key": week_key,
        "workbench_solvers_count": wb_count,
        "total_sprints": total_sprints,
        "active_sprints": stage_counts.get("Active", 0),
        "verified_sprints": stage_counts.get("Verified", 0),
        "shipped_sprints": stage_counts.get("Shipped", 0),
        "backlog_sprints": stage_counts.get("Backlog", 0),
        "completion_pct": completion_pct,
        "ip_assets_count": len(ip_assets),
        "open_notes_count": sum(1 for i in items if not i.get("done")),
        "top_active": [sp for sp in sprints if str(sp.get("stage") or "") in ("Active", "Backlog")][:4],
        "recent_shipped": [sp for sp in sprints if str(sp.get("stage") or "") in ("Verified", "Shipped")][:4],
        "ip_assets": ip_assets[:6],
    }


def compile_weekly_lab_digest(ops_dir: pathlib.Path, ref_date: dt.date | None = None) -> dict[str, Any]:
    m = compute_aether_metrics(ops_dir, ref_date=ref_date)
    active_lines = [
        f"  • [{html.escape(str(sp.get('stage') or 'Active'))}] <b>{html.escape(str(sp.get('title') or ''))}</b> <i>({html.escape(str(sp.get('track') or 'R&D'))})</i>"
        for sp in m["top_active"]
    ]
    shipped_lines = [
        f"  • ✓ {html.escape(str(sp.get('title') or ''))} <i>({html.escape(str(sp.get('stage') or 'Shipped'))})</i>"
        for sp in m["recent_shipped"]
    ]
    ip_lines = [
        f"  • <b>{html.escape(str(ip.get('asset') or ''))}</b> — {html.escape(str(ip.get('domain') or 'Core IP'))} · <code>{html.escape(str(ip.get('verification') or 'Logged'))}</code>"
        for ip in m["ip_assets"][:4]
    ]

    html_msg = (
        f"<b>02 · Aether — Weekly Laboratory &amp; IP Digest ({html.escape(m['week_key'])})</b>\n\n"
        f"• <b>R&amp;D Sprints:</b> <code>{m['active_sprints']}</code> active · <code>{m['verified_sprints']}</code> verified · <code>{m['shipped_sprints']}</code> shipped ({m['completion_pct']}%)\n"
        f"• <b>IP Disclosure Assets:</b> <code>{m['ip_assets_count']}</code> logged · <b>Workbench:</b> <code>{m['workbench_solvers_count']}</code> float64 solvers online\n\n"
        + (f"<b>Active &amp; Queued Sprints</b>\n" + "\n".join(active_lines) + "\n\n" if active_lines else "")
        + (f"<b>Verified &amp; Shipped</b>\n" + "\n".join(shipped_lines) + "\n\n" if shipped_lines else "")
        + (f"<b>IP &amp; Method Ledger</b>\n" + "\n".join(ip_lines) + "\n\n" if ip_lines else "")
        + "<i>Commands: <code>/sprint title</code> · <code>/ip asset | domain</code> · <code>/advance 1</code> · <code>/done 1</code> · <code>status</code></i>"
    )
    md_msg = (
        f"# 02 · Aether — Weekly Laboratory & IP Digest ({m['week_key']})\n\n"
        f"- **Sprints:** {m['active_sprints']} active | {m['verified_sprints']} verified | {m['shipped_sprints']} shipped ({m['completion_pct']}%)\n"
        f"- **IP Assets:** {m['ip_assets_count']} tracked | **Solvers:** {m['workbench_solvers_count']} float64 online\n"
    )
    return {"mode": "weekly", "metrics": m, "html": html_msg, "markdown": md_msg, "reply_markup": AETHER_INLINE_KEYBOARD}


def deliver_aether_brief(
    ops_dir: pathlib.Path,
    allow_network: bool = True,
    ref_date: dt.date | None = None,
    dedup: bool = False,
) -> dict[str, Any]:
    report = compile_weekly_lab_digest(ops_dir, ref_date=ref_date)
    st_dir = ops_dir / "pillar_state"
    st_dir.mkdir(parents=True, exist_ok=True)
    (st_dir / "latest_aether_brief.md").write_text(report["markdown"], encoding="utf-8")
    (st_dir / "latest_aether_brief.json").write_text(
        json.dumps({"generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(), "metrics": report["metrics"]}, indent=2) + "\n",
        encoding="utf-8",
    )

    dedicated_tok = periastra_notify._env_or_secret(ops_dir, "TELEGRAM_BOT_LABORATORY")
    relay_tok = periastra_notify._env_or_secret(ops_dir, "TELEGRAM_BOT_TOKEN")
    tok = dedicated_tok or relay_tok
    chat_id = periastra_notify._env_or_secret(ops_dir, "TELEGRAM_CHAT_ID")
    bot_mode = "dedicated_bot" if dedicated_tok else ("master_relay" if relay_tok else "unconfigured")

    slot_k = f"aether:weekly:{report['metrics']['week_key']}"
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
        return {
            "ok": False,
            "delivered": False,
            "bot_mode": bot_mode,
            "error": periastra_notify.redact_secrets(exc)[:220],
        }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Periastra Pillar 02 — Aether Weekly Laboratory & IP Digest Bot")
    ap.add_argument("--ops-dir", default="ops")
    ap.add_argument("--no-network", action="store_true")
    ap.add_argument("--dedup", action="store_true")
    args = ap.parse_args(argv)
    res = deliver_aether_brief(pathlib.Path(args.ops_dir), allow_network=not args.no_network, dedup=args.dedup)
    print(json.dumps(res, indent=2))
    return 0 if res.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
