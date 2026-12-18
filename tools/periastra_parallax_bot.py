#!/usr/bin/env python3
"""Periastra Pillar 03 — Parallax (Head of Deal Intelligence) Mandates & Radar Engine.

Merges:
  1. `ops/pillar_state/mandates.json` (real-time custom mandates, grants, fellowships &
     stage updates synced two-way from `os.html` & `@swapnil_parallax_bot`).
  2. Live scored opportunities & verified MX contacts from `ops/pipeline.db` (if present).

Delivers:
  - Twice-weekly Mon & Thu 09:30 CET Executive Deal & Mandate Digest (high-signal, zero daily spam!)
  - Persistent `ops/pillar_state/latest_parallax_brief.json` & `.md`
Routes to `TELEGRAM_BOT_MANDATES` (@swapnil_parallax_bot) when configured, falling back
cleanly to `TELEGRAM_BOT_TOKEN` (@periastra_swapnil_bot relay).
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import pathlib
import sqlite3
import sys
from typing import Any

TOOLS_DIR = pathlib.Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import periastra_notify  # noqa: E402
import periastra_scientist_bot as sb  # noqa: E402

PARALLAX_INLINE_KEYBOARD = {
    "inline_keyboard": [
        [
            {"text": "Mandates & Grants", "callback_data": "man:status"},
            {"text": "Advance Top", "callback_data": "man:adv:0"},
        ],
        [
            {"text": "Run Wave 1 Radar", "callback_data": "man:wave1"},
            {"text": "Undo Last", "callback_data": "man:undo"},
        ],
    ]
}


def load_mandates_state(ops_dir: pathlib.Path) -> dict[str, Any]:
    path = ops_dir / "pillar_state" / "mandates.json"
    if not path.exists():
        return {"grants": [], "items": []}
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            return {"grants": [], "items": []}
        return {
            "grants": raw.get("grants") if isinstance(raw.get("grants"), list) else [],
            "items": raw.get("items") if isinstance(raw.get("items"), list) else [],
        }
    except Exception:
        return {"grants": [], "items": []}


def _read_pipeline_snapshot(ops_dir: pathlib.Path) -> dict[str, Any]:
    db_path = ops_dir / "pipeline.db"
    if not db_path.exists():
        return {"total_opps": 0, "high_fit": 0, "verified_contacts": 0, "top_opps": []}
    try:
        conn = sqlite3.connect(str(db_path))
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        rows = cur.execute(
            "SELECT id, title, org, source, fit_score, est_value_eur, crm_stage, contact_email "
            "FROM opportunities WHERE COALESCE(crm_stage,'') != 'archived' AND COALESCE(status,'') != 'rejected' "
            "ORDER BY fit_score DESC LIMIT 200"
        ).fetchall()
        conn.close()
        total = len(rows)
        high_fit = sum(1 for r in rows if int(r["fit_score"] or 0) >= 80)
        verified = sum(1 for r in rows if str(r["contact_email"] or "").strip())
        top_opps = [
            {
                "id": r["id"],
                "title": str(r["title"] or "")[:90],
                "org": str(r["org"] or r["source"] or "Direct")[:40],
                "fit_score": int(r["fit_score"] or 0),
                "est_value_eur": int(r["est_value_eur"] or 0),
                "crm_stage": str(r["crm_stage"] or "signal"),
            }
            for r in rows[:4]
        ]
        return {
            "total_opps": total,
            "high_fit": high_fit,
            "verified_contacts": verified,
            "top_opps": top_opps,
        }
    except Exception:
        return {"total_opps": 0, "high_fit": 0, "verified_contacts": 0, "top_opps": []}


def compute_parallax_metrics(ops_dir: pathlib.Path, ref_date: dt.date | None = None) -> dict[str, Any]:
    today = ref_date or sb._now_cet().date()
    today_iso = today.isoformat()
    iso = today.isocalendar()
    week_key = f"{iso.year}-W{iso.week:02d}"

    st = load_mandates_state(ops_dir)
    grants = st["grants"]
    stage_counts = {"Watching": 0, "Drafting": 0, "Submitted": 0, "Shortlisted": 0, "Won": 0}
    for g in grants:
        stage = str(g.get("stage") or "Watching")
        stage_counts[stage] = stage_counts.get(stage, 0) + 1

    active_grants = [g for g in grants if str(g.get("stage") or "") != "Won"]
    won_grants = [g for g in grants if str(g.get("stage") or "") == "Won"]
    pipe = _read_pipeline_snapshot(ops_dir)

    return {
        "date": today_iso,
        "week_key": week_key,
        "total_mandates": len(grants),
        "active_mandates": len(active_grants),
        "won_mandates": len(won_grants),
        "stage_counts": stage_counts,
        "top_mandates": active_grants[:5],
        "radar_total": pipe["total_opps"],
        "radar_high_fit": pipe["high_fit"],
        "radar_verified_contacts": pipe["verified_contacts"],
        "top_radar_opps": pipe["top_opps"],
    }


def compile_parallax_digest(ops_dir: pathlib.Path, ref_date: dt.date | None = None) -> dict[str, Any]:
    m = compute_parallax_metrics(ops_dir, ref_date=ref_date)
    man_lines = [
        f"  • [{html.escape(str(g.get('stage') or 'Watching'))}] <b>{html.escape(str(g.get('title') or ''))}</b>"
        + (f" · <code>{html.escape(str(g.get('deadline')))}</code>" if g.get("deadline") else "")
        + (f" · {html.escape(str(g.get('funding')))}" if g.get("funding") else "")
        for g in m["top_mandates"]
    ]
    radar_lines = [
        f"  • <code>{o['fit_score']}</code> fit — <b>{html.escape(o['title'])}</b> <i>({html.escape(o['org'])})</i>"
        for o in m["top_radar_opps"][:3]
    ]

    html_msg = (
        f"<b>03 · Parallax — Deal &amp; Mandate Executive Digest ({html.escape(m['date'])})</b>\n\n"
        f"• <b>Custom Mandates &amp; Grants:</b> <code>{m['active_mandates']}</code> active · <code>{m['won_mandates']}</code> won\n"
        f"• <b>3-Wave Cloud Radar:</b> <code>{m['radar_high_fit']}</code> high-fit (&ge;80) / <code>{m['radar_total']}</code> scored · <code>{m['radar_verified_contacts']}</code> verified contacts\n\n"
        + ("<b>Active Mandates &amp; Grants</b>\n" + "\n".join(man_lines) + "\n\n" if man_lines else "")
        + ("<b>Top Scored Radar Leads</b>\n" + "\n".join(radar_lines) + "\n\n" if radar_lines else "")
        + "<i>Commands: send <code>Title | Deadline | Value</code> · <code>/advance 1</code> · <code>/won 1</code> · <code>/edit 1 ...</code> · <code>/run wave1</code></i>"
    )
    md_msg = (
        f"# 03 · Parallax — Deal & Mandate Executive Digest ({m['date']})\n\n"
        f"- **Custom Mandates:** {m['active_mandates']} active | {m['won_mandates']} won\n"
        f"- **Cloud Radar:** {m['radar_high_fit']} high-fit / {m['radar_total']} scored | {m['radar_verified_contacts']} verified contacts\n"
    )
    return {"mode": "digest", "metrics": m, "html": html_msg, "markdown": md_msg, "reply_markup": PARALLAX_INLINE_KEYBOARD}


def deliver_parallax_brief(
    ops_dir: pathlib.Path,
    allow_network: bool = True,
    ref_date: dt.date | None = None,
    dedup: bool = False,
) -> dict[str, Any]:
    report = compile_parallax_digest(ops_dir, ref_date=ref_date)
    st_dir = ops_dir / "pillar_state"
    st_dir.mkdir(parents=True, exist_ok=True)
    (st_dir / "latest_parallax_brief.md").write_text(report["markdown"], encoding="utf-8")
    (st_dir / "latest_parallax_brief.json").write_text(
        json.dumps({"generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(), "metrics": report["metrics"]}, indent=2) + "\n",
        encoding="utf-8",
    )

    dedicated_tok = periastra_notify._env_or_secret(ops_dir, "TELEGRAM_BOT_MANDATES")
    relay_tok = periastra_notify._env_or_secret(ops_dir, "TELEGRAM_BOT_TOKEN")
    tok = dedicated_tok or relay_tok
    chat_id = periastra_notify._env_or_secret(ops_dir, "TELEGRAM_CHAT_ID")
    bot_mode = "dedicated_bot" if dedicated_tok else ("master_relay" if relay_tok else "unconfigured")

    slot_k = f"parallax:digest:{report['metrics']['date']}"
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
    ap = argparse.ArgumentParser(description="Periastra Pillar 03 — Parallax Mon & Thu Deal & Mandate Executive Digest Bot")
    ap.add_argument("--ops-dir", default="ops")
    ap.add_argument("--no-network", action="store_true")
    ap.add_argument("--dedup", action="store_true")
    args = ap.parse_args(argv)
    res = deliver_parallax_brief(pathlib.Path(args.ops_dir), allow_network=not args.no_network, dedup=args.dedup)
    print(json.dumps(res, indent=2))
    return 0 if res.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
