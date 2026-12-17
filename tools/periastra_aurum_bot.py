#!/usr/bin/env python3
"""Periastra Pillar 01 — Aurum (Chief Financial Officer) Daily-Live Treasury Engine.

Pure free-form variable earnings & expenses ledger:
  - Zero fixed company names, zero fixed categories, zero forced tiers.
  - Merges `ops/finance/live_ledger.json` (synced two-way from `os.html` & `@swapnil_aurum_bot`)
    with baseline `ops/finance.db` snapshot.
  - Dynamically computes Today, This Week, This Month (MTD), Projected Month-End, 90-Day,
    Year-1 Net, Italy Forfettario EUR 85k Cap %, and 22% Tax Vault.
"""

from __future__ import annotations

import argparse
import calendar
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
            {"text": "Weekly & Monthly Summary", "callback_data": "fin:cash"},
            {"text": "Undo Last", "callback_data": "fin:undo"},
        ]
    ]
}


def load_live_ledger(ops_dir: pathlib.Path) -> dict[str, Any]:
    path = ops_dir / "finance" / "live_ledger.json"
    if not path.exists():
        return {"entries": [], "forecast_cfg": {}}
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            return {"entries": [], "forecast_cfg": {}}
        entries = raw.get("entries") if isinstance(raw.get("entries"), list) else []
        forecast_cfg = raw.get("forecast_cfg") if isinstance(raw.get("forecast_cfg"), dict) else {}
        return {"entries": entries, "forecast_cfg": forecast_cfg}
    except Exception:
        return {"entries": [], "forecast_cfg": {}}


def compute_live_treasury_pulse(ops_dir: pathlib.Path, ref_date: dt.date | None = None) -> dict[str, Any]:
    today = ref_date or sb._now_cet().date()
    today_iso = today.isoformat()
    week_start_iso = (today - dt.timedelta(days=today.weekday())).isoformat()
    seven_ago_iso = (today - dt.timedelta(days=6)).isoformat()
    month_prefix = today_iso[:7]
    days_in_month = calendar.monthrange(today.year, today.month)[1]
    day_of_month = max(1, today.day)

    snap = periastra_finance.build_finance_snapshot(ops_dir)
    s = snap.get("summary") or {}
    bk = snap.get("buckets") or {}
    dp = snap.get("daily_pulse") or {}

    ledger = load_live_ledger(ops_dir)
    entries = ledger["entries"]
    fcfg = ledger["forecast_cfg"]

    live_today_in = sum(float(e.get("amount_usd") or 0) for e in entries if e.get("date") == today_iso and e.get("kind") != "expense")
    live_today_out = sum(float(e.get("amount_usd") or 0) for e in entries if e.get("date") == today_iso and e.get("kind") == "expense")
    live_week_in = sum(float(e.get("amount_usd") or 0) for e in entries if str(e.get("date") or "") >= week_start_iso and e.get("kind") != "expense")
    live_week_out = sum(float(e.get("amount_usd") or 0) for e in entries if str(e.get("date") or "") >= week_start_iso and e.get("kind") == "expense")
    live_7d_in = sum(float(e.get("amount_usd") or 0) for e in entries if str(e.get("date") or "") >= seven_ago_iso and e.get("kind") != "expense")
    live_7d_out = sum(float(e.get("amount_usd") or 0) for e in entries if str(e.get("date") or "") >= seven_ago_iso and e.get("kind") == "expense")
    live_mtd_in = sum(float(e.get("amount_usd") or 0) for e in entries if str(e.get("date") or "").startswith(month_prefix) and e.get("kind") != "expense")
    live_mtd_out = sum(float(e.get("amount_usd") or 0) for e in entries if str(e.get("date") or "").startswith(month_prefix) and e.get("kind") == "expense")
    live_all_in = sum(float(e.get("amount_usd") or 0) for e in entries if e.get("kind") != "expense")

    today_in = round(float(dp.get("today_delta_usd") or 0.0) + live_today_in, 2)
    today_out = round(live_today_out, 2)
    week_in = round(live_week_in, 2)
    week_out = round(live_week_out, 2)
    rolling_7d_in = round(float(dp.get("last_7d_usd") or 0.0) + live_7d_in, 2)
    rolling_7d_out = round(live_7d_out, 2)
    mtd_in = round(float(dp.get("mtd_usd") or bk.get("bucket_1_confirmed_cash_usd") or 0.0) + live_mtd_in, 2)
    mtd_exp = round(float(dp.get("expenses_mtd_usd") or 0.0) + live_mtd_out, 2)
    confirmed_cash = round(float(bk.get("bucket_1_confirmed_cash_usd") or s.get("dec_confirmed_usd") or 0.0) + live_all_in, 2)

    custom_weekly = float(fcfg.get("weekly_target_usd") or 0.0)
    observed_weekly = max(rolling_7d_in, round((mtd_in / day_of_month) * 7.0, 2))
    weekly_runrate = round(max(observed_weekly, custom_weekly), 2)
    month_proj = round(max(mtd_in, (mtd_in / day_of_month) * days_in_month, weekly_runrate * 4.33), 2)
    forecast_90d = round(max(float(bk.get("forecast_90d_base_usd") or 0.0), weekly_runrate * 13.0), 2)
    projected_yr1_usd = round(weekly_runrate * 52.0, 2)

    confirmed_eur = round(confirmed_cash * EUR_PER_USD, 2)
    forfettario_pct = round(min(100.0, (confirmed_eur / FORFETTARIO_CAP_EUR) * 100.0), 1) if FORFETTARIO_CAP_EUR > 0 else 0.0
    tax_vault_eur = round(confirmed_eur * ITALY_TAX_RESERVE_RATE, 2)
    weekly_tax_transfer_eur = round(max(0.0, (rolling_7d_in - rolling_7d_out) * EUR_PER_USD * ITALY_TAX_RESERVE_RATE), 2)

    return {
        "date": today_iso,
        "today_in_usd": today_in,
        "today_out_usd": today_out,
        "today_net_usd": round(today_in - today_out, 2),
        "week_in_usd": week_in,
        "week_out_usd": week_out,
        "rolling_7d_in_usd": rolling_7d_in,
        "rolling_7d_out_usd": rolling_7d_out,
        "mtd_in_usd": mtd_in,
        "mtd_exp_usd": mtd_exp,
        "confirmed_cash_usd": confirmed_cash,
        "signed_backlog_usd": round(float(bk.get("bucket_2_signed_backlog_usd") or s.get("signed_backlog_usd") or 0.0), 2),
        "weekly_runrate_usd": weekly_runrate,
        "month_projected_usd": month_proj,
        "forecast_90d_usd": forecast_90d,
        "projected_yr1_usd": projected_yr1_usd,
        "forfettario_confirmed_eur": confirmed_eur,
        "forfettario_cap_eur": FORFETTARIO_CAP_EUR,
        "forfettario_cap_pct": forfettario_pct,
        "tax_vault_eur": tax_vault_eur,
        "weekly_tax_transfer_eur": weekly_tax_transfer_eur,
        "live_entries_count": len(entries),
        "recent_entries": entries[-5:][::-1],
    }


def compile_daily_pulse(ops_dir: pathlib.Path, ref_date: dt.date | None = None) -> dict[str, Any]:
    p = compute_live_treasury_pulse(ops_dir, ref_date=ref_date)
    today_label = dt.date.fromisoformat(p["date"]).strftime("%a, %d %b %Y")
    recent_lines = []
    for e in p["recent_entries"][:4]:
        sign = "-" if e.get("kind") == "expense" else "+"
        recent_lines.append(
            f"  • <code>{html.escape(str(e.get('date') or ''))}</code> {sign}<code>${float(e.get('amount_usd') or 0):,.2f}</code> — {html.escape(str(e.get('note') or 'entry'))}"
        )
    recent_block = ("\n<b>Recent Entries</b>\n" + "\n".join(recent_lines)) if recent_lines else ""

    html_msg = (
        f"<b>01 · Aurum — Evening Treasury Pulse ({html.escape(today_label)})</b>\n\n"
        f"• <b>Today:</b> <code>+${p['today_in_usd']:,.2f}</code> in · <code>-${p['today_out_usd']:,.2f}</code> out\n"
        f"• <b>7-Day Total:</b> <code>${p['rolling_7d_in_usd']:,.2f}</code> · <b>This Month (MTD):</b> <code>${p['mtd_in_usd']:,.2f}</code>\n"
        f"• <b>Confirmed Cash:</b> <code>${p['confirmed_cash_usd']:,.2f}</code>\n"
        f"• <b>Live Projections:</b> <code>${p['weekly_runrate_usd']:,.0f}/wk</code> · <code>${p['month_projected_usd']:,.0f}/mo</code> · 90d <code>${p['forecast_90d_usd']:,.0f}</code>\n"
        f"• <b>Italy Cap:</b> <code>€{p['forfettario_confirmed_eur']:,.0f}</code> / €85,000 (<code>{p['forfettario_cap_pct']}%</code>) · <b>Tax Vault (22%):</b> <code>€{p['tax_vault_eur']:,.0f}</code>"
        f"{recent_block}\n\n"
        f"<i>Send any amount + note (e.g. <code>440 physics work</code>, <code>12 bonus</code>, <code>/edit 1500</code>, <code>/expense 25 server</code>).</i>"
    )
    md_msg = (
        f"# 01 · Aurum — Evening Treasury Pulse ({today_label})\n\n"
        f"- **Today:** +${p['today_in_usd']:,.2f} / -${p['today_out_usd']:,.2f}\n"
        f"- **7-Day Total:** ${p['rolling_7d_in_usd']:,.2f} | **MTD:** ${p['mtd_in_usd']:,.2f}\n"
        f"- **Confirmed Cash:** ${p['confirmed_cash_usd']:,.2f}\n"
        f"- **Projections:** ${p['weekly_runrate_usd']:,.0f}/wk | ${p['month_projected_usd']:,.0f}/mo | 90d ${p['forecast_90d_usd']:,.0f}\n"
        f"- **Italy Cap:** EUR {p['forfettario_confirmed_eur']:,.0f} / EUR 85,000 ({p['forfettario_cap_pct']}%) | **Tax Vault (22%):** EUR {p['tax_vault_eur']:,.0f}\n"
    )
    return {"mode": "daily", "pulse": p, "html": html_msg, "markdown": md_msg, "reply_markup": AURUM_INLINE_KEYBOARD}


def compile_weekly_cfo_statement(ops_dir: pathlib.Path, ref_date: dt.date | None = None) -> dict[str, Any]:
    p = compute_live_treasury_pulse(ops_dir, ref_date=ref_date)
    html_msg = (
        f"<b>01 · Aurum — Weekly CFO Statement (Ending {html.escape(p['date'])})</b>\n\n"
        f"<b>1. Weekly &amp; Monthly Earnings</b>\n"
        f"• 7-Day Receipts: <code>+${p['rolling_7d_in_usd']:,.2f}</code> · Expenses: <code>-${p['rolling_7d_out_usd']:,.2f}</code>\n"
        f"• Month-to-Date (MTD): <code>${p['mtd_in_usd']:,.2f}</code> (Expenses: <code>-${p['mtd_exp_usd']:,.2f}</code>)\n\n"
        f"<b>2. Dynamic Projections</b>\n"
        f"• Weekly Pace: <code>${p['weekly_runrate_usd']:,.0f}/wk</code> · Month-End Est: <code>${p['month_projected_usd']:,.0f}</code>\n"
        f"• 90-Day Projection: <code>${p['forecast_90d_usd']:,.0f}</code> · Annualized: <code>${p['projected_yr1_usd']:,.0f}</code>\n\n"
        f"<b>3. Italy Forfettario &amp; Tax Reserve</b>\n"
        f"• Cap Used: <code>€{p['forfettario_confirmed_eur']:,.0f}</code> / €85,000 (<code>{p['forfettario_cap_pct']}%</code>)\n"
        f"• Recommended Weekly Tax Transfer (22%): <code>€{p['weekly_tax_transfer_eur']:,.2f}</code> (Vault: <code>€{p['tax_vault_eur']:,.0f}</code>)"
    )
    md_msg = (
        f"# 01 · Aurum — Weekly CFO Statement ({p['date']})\n\n"
        f"- **7-Day Receipts:** +${p['rolling_7d_in_usd']:,.2f} | **Expenses:** -${p['rolling_7d_out_usd']:,.2f}\n"
        f"- **MTD:** ${p['mtd_in_usd']:,.2f} | **Month-End Projection:** ${p['month_projected_usd']:,.0f}\n"
        f"- **90-Day Projection:** ${p['forecast_90d_usd']:,.0f}\n"
        f"- **Weekly Tax Vault Transfer (22%):** EUR {p['weekly_tax_transfer_eur']:,.2f} (Vault: EUR {p['tax_vault_eur']:,.0f})\n"
        f"- **Forfettario Cap:** EUR {p['forfettario_confirmed_eur']:,.0f} / EUR 85,000 ({p['forfettario_cap_pct']}%)\n"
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
