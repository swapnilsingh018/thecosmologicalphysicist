#!/usr/bin/env python3
"""Periastra Pillar 01 — Aurum (Chief Financial Officer) Daily-Live Treasury Engine.

Merges:
  1. `ops/finance/live_ledger.json` (real-time payouts, Easy/Medium/Hard task tiers, expenses,
     and tier-mix sliders synced two-way from `os.html` & Telegram `/tg/finance`).
  2. `ops/finance.db` / `periastra_finance.build_finance_snapshot(ops_dir)` (projects, Gmail sync,
     Italy Forfettario tax engine, and 90-day / 5-year forecasts).

Delivers:
  - Daily 20:00 CET Treasury Pulse (with 1-tap inline quick-log buttons)
  - Sunday 19:00 CET Weekly CFO Statement (7-day receipts, tier mix, tax vault transfer & cap guard)

Routes to `TELEGRAM_BOT_TREASURY` (@swapnil_aurum_bot) when configured, falling back cleanly
to `TELEGRAM_BOT_TOKEN` (@periastra_swapnil_bot relay) so zero dispatches are ever missed.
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

import periastra_finance  # noqa: E402
import periastra_notify  # noqa: E402
import periastra_scientist_bot as sb  # noqa: E402

EUR_PER_USD = 0.92
FORFETTARIO_CAP_EUR = 85000.0
ITALY_TAX_RESERVE_RATE = 0.22

AURUM_INLINE_KEYBOARD = {
    "inline_keyboard": [
        [
            {"text": "+ Easy ($440)", "callback_data": "fin:task:easy:1"},
            {"text": "+ Med ($750)", "callback_data": "fin:task:medium:1"},
        ],
        [
            {"text": "+ Hard ($1,150)", "callback_data": "fin:task:hard:1"},
            {"text": "+ Frontier ($1,500)", "callback_data": "fin:task:frontier:1"},
        ],
        [
            {"text": "Upgrade Last → Frontier", "callback_data": "fin:reclassify:frontier"},
            {"text": "Earnings Summary", "callback_data": "fin:cash"},
        ],
    ]
}


def load_live_ledger(ops_dir: pathlib.Path) -> dict[str, Any]:
    path = ops_dir / "finance" / "live_ledger.json"
    if not path.exists():
        return {"entries": [], "tier_cfg": {}}
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            return {"entries": [], "tier_cfg": {}}
        entries = raw.get("entries") if isinstance(raw.get("entries"), list) else []
        tier_cfg = raw.get("tier_cfg") if isinstance(raw.get("tier_cfg"), dict) else {}
        return {"entries": entries, "tier_cfg": tier_cfg}
    except Exception:
        return {"entries": [], "tier_cfg": {}}


def compute_live_treasury_pulse(ops_dir: pathlib.Path, ref_date: dt.date | None = None) -> dict[str, Any]:
    today = ref_date or sb._now_cet().date()
    today_iso = today.isoformat()
    seven_ago_iso = (today - dt.timedelta(days=6)).isoformat()
    month_prefix = today_iso[:7]
    year_prefix = today_iso[:4]

    snap = periastra_finance.build_finance_snapshot(ops_dir)
    s = snap.get("summary") or {}
    bk = snap.get("buckets") or {}
    dp = snap.get("daily_pulse") or {}
    cfg = snap.get("settings") or {}

    ledger = load_live_ledger(ops_dir)
    entries = ledger["entries"]
    tcfg = ledger["tier_cfg"]

    tier_easy = float(tcfg.get("easy") or cfg.get("tier_easy_usd") or 440.0)
    tier_med = float(tcfg.get("med") or cfg.get("tier_medium_usd") or 750.0)
    tier_hard = float(tcfg.get("hard") or cfg.get("tier_hard_usd") or 1150.0)
    tier_frontier = float(tcfg.get("frontier") or cfg.get("tier_frontier_usd") or 1500.0)
    tpw = float(tcfg.get("tpw") or cfg.get("micro1_tasks_per_week") or 2.0)
    w_med = float(tcfg.get("wMed") if tcfg.get("wMed") is not None else round(float(cfg.get("tier_mix_medium") or 0.30) * 100))
    w_hard = float(tcfg.get("wHard") if tcfg.get("wHard") is not None else round(float(cfg.get("tier_mix_hard") or 0.20) * 100))
    w_front = float(tcfg.get("wFront") if tcfg.get("wFront") is not None else 15.0)
    w_easy = max(0.0, 100.0 - w_med - w_hard - w_front)
    blended_rate = round(
        (w_easy / 100.0) * tier_easy + (w_med / 100.0) * tier_med + (w_hard / 100.0) * tier_hard + (w_front / 100.0) * tier_frontier,
        2,
    )
    weekly_runrate = round(blended_rate * tpw, 2)
    forecast_90d_live = round(weekly_runrate * 13.0 * 0.78, 2)

    live_today_in = sum(float(e.get("amount_usd") or 0) for e in entries if e.get("date") == today_iso and e.get("kind") != "expense")
    live_today_out = sum(float(e.get("amount_usd") or 0) for e in entries if e.get("date") == today_iso and e.get("kind") == "expense")
    live_7d_in = sum(float(e.get("amount_usd") or 0) for e in entries if str(e.get("date") or "") >= seven_ago_iso and e.get("kind") != "expense")
    live_7d_out = sum(float(e.get("amount_usd") or 0) for e in entries if str(e.get("date") or "") >= seven_ago_iso and e.get("kind") == "expense")
    live_mtd_in = sum(float(e.get("amount_usd") or 0) for e in entries if str(e.get("date") or "").startswith(month_prefix) and e.get("kind") != "expense")
    live_mtd_out = sum(float(e.get("amount_usd") or 0) for e in entries if str(e.get("date") or "").startswith(month_prefix) and e.get("kind") == "expense")
    live_ytd_in = sum(float(e.get("amount_usd") or 0) for e in entries if str(e.get("date") or "").startswith(year_prefix) and e.get("kind") != "expense")
    live_all_in = sum(float(e.get("amount_usd") or 0) for e in entries if e.get("kind") != "expense")

    today_in = round(float(dp.get("today_delta_usd") or 0.0) + live_today_in, 2)
    today_out = round(live_today_out, 2)
    rolling_7d_in = round(float(dp.get("last_7d_usd") or 0.0) + live_7d_in, 2)
    rolling_7d_out = round(live_7d_out, 2)
    mtd_in = round(float(dp.get("mtd_usd") or bk.get("bucket_1_confirmed_cash_usd") or 0.0) + live_mtd_in, 2)
    mtd_exp = round(float(dp.get("expenses_mtd_usd") or 0.0) + live_mtd_out, 2)
    confirmed_cash = round(float(bk.get("bucket_1_confirmed_cash_usd") or s.get("dec_confirmed_usd") or 0.0) + live_all_in, 2)

    base_ytd_eur = float(s.get("yr1_gross_usd") or confirmed_cash) * EUR_PER_USD
    live_eur_delta = live_ytd_in * EUR_PER_USD
    effective_ytd_eur = round(max(confirmed_cash * EUR_PER_USD, base_ytd_eur) if confirmed_cash > 0 else live_eur_delta, 2)
    confirmed_eur = round(confirmed_cash * EUR_PER_USD, 2)
    forfettario_pct = round(min(100.0, (confirmed_eur / FORFETTARIO_CAP_EUR) * 100.0), 1) if FORFETTARIO_CAP_EUR > 0 else 0.0
    tax_vault_eur = round(confirmed_eur * ITALY_TAX_RESERVE_RATE, 2)
    weekly_tax_transfer_eur = round(max(0.0, (rolling_7d_in - rolling_7d_out) * EUR_PER_USD * ITALY_TAX_RESERVE_RATE), 2)

    tier_counts = {"easy": 0, "medium": 0, "hard": 0, "frontier": 0}
    for e in entries:
        if e.get("kind") == "task" and str(e.get("date") or "") >= seven_ago_iso:
            tk = str(e.get("tier") or "").lower()
            if tk in tier_counts:
                tier_counts[tk] += int(e.get("count") or 1)

    return {
        "date": today_iso,
        "today_in_usd": today_in,
        "today_out_usd": today_out,
        "today_net_usd": round(today_in - today_out, 2),
        "rolling_7d_in_usd": rolling_7d_in,
        "rolling_7d_out_usd": rolling_7d_out,
        "mtd_in_usd": mtd_in,
        "mtd_exp_usd": mtd_exp,
        "confirmed_cash_usd": confirmed_cash,
        "signed_backlog_usd": round(float(bk.get("bucket_2_signed_backlog_usd") or s.get("signed_backlog_usd") or 0.0), 2),
        "blended_task_rate_usd": blended_rate,
        "tasks_per_week": tpw,
        "weekly_runrate_usd": weekly_runrate,
        "forecast_90d_usd": round(max(float(bk.get("forecast_90d_base_usd") or 0.0), forecast_90d_live), 2),
        "forfettario_confirmed_eur": confirmed_eur,
        "forfettario_cap_eur": FORFETTARIO_CAP_EUR,
        "forfettario_cap_pct": forfettario_pct,
        "tax_vault_eur": tax_vault_eur,
        "weekly_tax_transfer_eur": weekly_tax_transfer_eur,
        "concentration_pct": round(float(bk.get("single_platform_concentration_pct") or 0.0), 1),
        "tier_counts_7d": tier_counts,
        "live_entries_count": len(entries),
        "recent_entries": entries[-5:][::-1],
        "projected_yr1_eur": effective_ytd_eur,
    }


def compile_daily_pulse(ops_dir: pathlib.Path, ref_date: dt.date | None = None) -> dict[str, Any]:
    p = compute_live_treasury_pulse(ops_dir, ref_date=ref_date)
    today_label = dt.date.fromisoformat(p["date"]).strftime("%a, %d %b %Y")
    recent_lines = []
    for e in p["recent_entries"][:3]:
        sign = "-" if e.get("kind") == "expense" else "+"
        recent_lines.append(
            f"  • <code>{html.escape(str(e.get('date') or ''))}</code> {sign}<code>${float(e.get('amount_usd') or 0):,.2f}</code> — {html.escape(str(e.get('note') or e.get('kind') or 'entry'))}"
        )
    recent_block = ("\n<b>Recent Live Entries</b>\n" + "\n".join(recent_lines)) if recent_lines else ""

    html_msg = (
        f"<b>01 · Aurum — Evening Treasury Pulse ({html.escape(today_label)})</b>\n\n"
        f"• <b>Today's Net:</b> <code>{p['today_net_usd']:+,.2f} USD</code> (<code>+${p['today_in_usd']:,.2f}</code> in · <code>-${p['today_out_usd']:,.2f}</code> out)\n"
        f"• <b>7-Day Velocity:</b> <code>${p['rolling_7d_in_usd']:,.2f}</code> · <b>MTD:</b> <code>${p['mtd_in_usd']:,.2f}</code>\n"
        f"• <b>Confirmed Cash:</b> <code>${p['confirmed_cash_usd']:,.2f}</code> · <b>Backlog:</b> <code>${p['signed_backlog_usd']:,.0f}</code>\n"
        f"• <b>Dynamic Run-Rate:</b> <code>${p['blended_task_rate_usd']:,.0f}/task</code> × {p['tasks_per_week']:g}/wk → <code>${p['weekly_runrate_usd']:,.0f}/wk</code> (90d <code>${p['forecast_90d_usd']:,.0f}</code>)\n"
        f"• <b>Italy Guard:</b> <code>€{p['forfettario_confirmed_eur']:,.0f}</code> / €85,000 (<code>{p['forfettario_cap_pct']}%</code>) · <b>Tax Vault (22%):</b> <code>€{p['tax_vault_eur']:,.0f}</code>"
        f"{recent_block}\n\n"
        f"<i>Reply <code>/paid 12 Mercor</code>, <code>Mercor paid $12</code>, <code>/task medium 1</code>, or tap below:</i>"
    )
    md_msg = (
        f"# 01 · Aurum — Evening Treasury Pulse ({today_label})\n\n"
        f"- **Today's Net:** ${p['today_net_usd']:+,.2f} (+${p['today_in_usd']:,.2f} / -${p['today_out_usd']:,.2f})\n"
        f"- **7-Day Velocity:** ${p['rolling_7d_in_usd']:,.2f} | **MTD Realized:** ${p['mtd_in_usd']:,.2f}\n"
        f"- **Confirmed Cash:** ${p['confirmed_cash_usd']:,.2f} | **Signed Backlog:** ${p['signed_backlog_usd']:,.0f}\n"
        f"- **Dynamic Task Run-Rate:** ${p['blended_task_rate_usd']:,.0f}/task x {p['tasks_per_week']:g}/wk = ${p['weekly_runrate_usd']:,.0f}/wk\n"
        f"- **Italy Forfettario:** EUR {p['forfettario_confirmed_eur']:,.0f} / EUR 85,000 ({p['forfettario_cap_pct']}%) | **Tax Vault (22%):** EUR {p['tax_vault_eur']:,.0f}\n"
    )
    return {"mode": "daily", "pulse": p, "html": html_msg, "markdown": md_msg, "reply_markup": AURUM_INLINE_KEYBOARD}


def compile_weekly_cfo_statement(ops_dir: pathlib.Path, ref_date: dt.date | None = None) -> dict[str, Any]:
    p = compute_live_treasury_pulse(ops_dir, ref_date=ref_date)
    tc = p["tier_counts_7d"]
    risk_note = (
        f"Single-source concentration is <code>{p['concentration_pct']}%</code> — keep scaling direct retainers &amp; second-platform mandates."
        if p["concentration_pct"] >= 60.0
        else f"Source concentration healthy at <code>{p['concentration_pct']}%</code>."
    )
    html_msg = (
        f"<b>01 · Aurum — Weekly CFO Statement (Ending {html.escape(p['date'])})</b>\n\n"
        f"<b>1. 7-Day Realized Cash Flow</b>\n"
        f"• Receipts: <code>+${p['rolling_7d_in_usd']:,.2f}</code> · Expenses: <code>-${p['rolling_7d_out_usd']:,.2f}</code>\n"
        f"• Task Mix Logged (7d): <code>{tc['easy']}</code> Easy · <code>{tc['medium']}</code> Med · <code>{tc['hard']}</code> Hard · <code>{tc['frontier']}</code> Frontier\n\n"
        f"<b>2. Italy Forfettario &amp; Tax Reserve Action</b>\n"
        f"• Confirmed Cap Used: <code>€{p['forfettario_confirmed_eur']:,.0f}</code> / €85,000 (<code>{p['forfettario_cap_pct']}%</code>)\n"
        f"• Recommended Tax Vault Transfer This Week: <code>€{p['weekly_tax_transfer_eur']:,.2f}</code> (Cumulative Vault: <code>€{p['tax_vault_eur']:,.0f}</code>)\n\n"
        f"<b>3. Forward Runway &amp; Risk</b>\n"
        f"• Blended Rate: <code>${p['blended_task_rate_usd']:,.0f}/task</code> → <code>${p['weekly_runrate_usd']:,.0f}/wk</code> · 90-Day Base: <code>${p['forecast_90d_usd']:,.0f}</code>\n"
        f"• {risk_note}"
    )
    md_msg = (
        f"# 01 · Aurum — Weekly CFO Statement ({p['date']})\n\n"
        f"- **7-Day Receipts:** +${p['rolling_7d_in_usd']:,.2f} | **Expenses:** -${p['rolling_7d_out_usd']:,.2f}\n"
        f"- **Task Mix (7d):** {tc['easy']} Easy / {tc['medium']} Med / {tc['hard']} Hard / {tc['frontier']} Frontier\n"
        f"- **Weekly Tax Vault Transfer (22%):** EUR {p['weekly_tax_transfer_eur']:,.2f} (Cumulative: EUR {p['tax_vault_eur']:,.0f})\n"
        f"- **Forfettario Cap:** EUR {p['forfettario_confirmed_eur']:,.0f} / EUR 85,000 ({p['forfettario_cap_pct']}%)\n"
        f"- **90-Day Base Forecast:** ${p['forecast_90d_usd']:,.0f}\n"
    )
    return {"mode": "weekly", "pulse": p, "html": html_msg, "markdown": md_msg, "reply_markup": AURUM_INLINE_KEYBOARD}


def deliver_aurum_brief(
    ops_dir: pathlib.Path,
    mode: str = "daily",
    allow_network: bool = True,
    ref_date: dt.date | None = None,
) -> dict[str, Any]:
    report = compile_weekly_cfo_statement(ops_dir, ref_date=ref_date) if mode == "weekly" else compile_daily_pulse(ops_dir, ref_date=ref_date)
    fin_dir = ops_dir / "finance"
    fin_dir.mkdir(parents=True, exist_ok=True)
    (fin_dir / "latest_aurum_brief.md").write_text(report["markdown"], encoding="utf-8")
    (fin_dir / "latest_aurum_brief.json").write_text(
        json.dumps({"mode": mode, "generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(), "pulse": report["pulse"]}, indent=2) + "\n",
        encoding="utf-8",
    )

    dedicated_tok = periastra_notify._env_or_secret(ops_dir, "TELEGRAM_BOT_TREASURY")
    relay_tok = periastra_notify._env_or_secret(ops_dir, "TELEGRAM_BOT_TOKEN")
    tok = dedicated_tok or relay_tok
    chat_id = periastra_notify._env_or_secret(ops_dir, "TELEGRAM_CHAT_ID")
    bot_mode = "dedicated_bot" if dedicated_tok else ("master_relay" if relay_tok else "unconfigured")

    if not allow_network or not tok or not chat_id:
        return {"ok": True, "delivered": False, "bot_mode": bot_mode, "mode": mode, "pulse": report["pulse"]}

    send_url = f"https://api.telegram.org/bot{tok}/sendMessage"
    try:
        sb._send_html_safely(send_url, chat_id, report["html"], reply_markup=report["reply_markup"])
        return {"ok": True, "delivered": True, "bot_mode": bot_mode, "mode": mode, "pulse": report["pulse"]}
    except Exception as exc:
        return {
            "ok": False,
            "delivered": False,
            "bot_mode": bot_mode,
            "mode": mode,
            "error": periastra_notify.redact_secrets(exc)[:220],
        }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Periastra Pillar 01 — Aurum Daily-Live Treasury Bot")
    ap.add_argument("--ops-dir", default="ops")
    ap.add_argument("--mode", choices=["daily", "weekly"], default="daily")
    ap.add_argument("--no-network", action="store_true")
    args = ap.parse_args(argv)
    res = deliver_aurum_brief(pathlib.Path(args.ops_dir), mode=args.mode, allow_network=not args.no_network)
    print(json.dumps(res, indent=2))
    return 0 if res.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
