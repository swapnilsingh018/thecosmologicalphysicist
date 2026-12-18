#!/usr/bin/env python3
"""Periastra Pillar 01 — Aurum (Chief Financial Officer & Economist Engine).

Pure free-form variable earnings & expenses engine with:
  - Weekly window auto-refresh (Mon–Sun ISO week) + Saturday 19:00 CET Weekly CFO Statement
  - Monthly window auto-refresh (calendar YYYY-MM) + 1st-of-Month 08:00 CET Monthly Close
  - Persistent Annual Financial Ledger (`ops/finance/annual_ledger_<YYYY>.json`) archiving
    closed weeks, closed months, and rolling Economist KPIs:
      * EWMA Weekly Run-Rate (alpha = 0.45)
      * Income Volatility (Coefficient of Variation sigma / mu)
      * Operating Margin & After-Tax Spendable Cash (Italy Forfettario 5% + INPS 22% vault)
      * Annualized Conservative / Base / Upside Cash-Flow Band
      * Safe Monthly Runway under Italy's EUR 85,000 Forfettario Ceiling

Zero daily spam — delivers ONLY on Saturday evening (weekly) and the 1st of each month (monthly close),
plus instant <1s on-demand replies whenever you message @swapnil_aurum_bot.
"""

from __future__ import annotations

import argparse
import calendar
import datetime as dt
import html
import json
import math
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
            {"text": "Weekly / Monthly / Annual", "callback_data": "fin:cash"},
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
        base_overrides = raw.get("base_overrides") if isinstance(raw.get("base_overrides"), dict) else {}
        return {"entries": entries, "forecast_cfg": forecast_cfg, "base_overrides": base_overrides}
    except Exception:
        return {"entries": [], "forecast_cfg": {}, "base_overrides": {}}


def _iso_week_key(d: dt.date) -> str:
    iso = d.isocalendar()
    return f"{iso.year}-W{iso.week:02d}"


def _parse_iso_date(s: str) -> dt.date | None:
    try:
        return dt.date.fromisoformat(str(s or "")[:10])
    except Exception:
        return None


def _ewma(values: list[float], alpha: float = 0.45) -> float:
    if not values:
        return 0.0
    acc = values[0]
    for v in values[1:]:
        acc = alpha * v + (1.0 - alpha) * acc
    return acc


def compute_economist_metrics(ops_dir: pathlib.Path, ref_date: dt.date | None = None) -> dict[str, Any]:
    today = ref_date or sb._now_cet().date()
    today_iso = today.isoformat()
    week_key = _iso_week_key(today)
    week_start_iso = (today - dt.timedelta(days=today.weekday())).isoformat()
    month_key = today_iso[:7]
    year_str = today_iso[:4]
    days_in_month = calendar.monthrange(today.year, today.month)[1]
    day_of_month = max(1, today.day)
    months_remaining = max(1, 12 - today.month + 1)

    snap = periastra_finance.build_finance_snapshot(ops_dir)
    bk = snap.get("buckets") or {}
    s = snap.get("summary") or {}

    ledger = load_live_ledger(ops_dir)
    entries = ledger["entries"]
    fcfg = ledger["forecast_cfg"]
    base_overrides = ledger.get("base_overrides") or {}

    # Bucket live entries cleanly by ISO week and calendar month
    by_week: dict[str, dict[str, float]] = {}
    by_month: dict[str, dict[str, float]] = {}
    ytd_in = 0.0
    ytd_out = 0.0
    all_in = 0.0
    all_out = 0.0
    week_in = 0.0
    week_out = 0.0
    month_in = 0.0
    month_out = 0.0

    for e in entries:
        amt = max(0.0, float(e.get("amount_usd") or 0.0))
        is_exp = e.get("kind") == "expense"
        d_str = str(e.get("date") or today_iso)[:10]
        d_obj = _parse_iso_date(d_str) or today
        wk = _iso_week_key(d_obj)
        mk = d_str[:7]

        w_rec = by_week.setdefault(wk, {"gross_usd": 0.0, "expenses_usd": 0.0, "count": 0.0})
        m_rec = by_month.setdefault(mk, {"gross_usd": 0.0, "expenses_usd": 0.0, "count": 0.0})
        if is_exp:
            w_rec["expenses_usd"] += amt
            m_rec["expenses_usd"] += amt
            all_out += amt
            if d_str.startswith(year_str):
                ytd_out += amt
            if d_str >= week_start_iso:
                week_out += amt
            if mk == month_key:
                month_out += amt
        else:
            w_rec["gross_usd"] += amt
            m_rec["gross_usd"] += amt
            w_rec["count"] += 1
            m_rec["count"] += 1
            all_in += amt
            if d_str.startswith(year_str):
                ytd_in += amt
            if d_str >= week_start_iso:
                week_in += amt
            if mk == month_key:
                month_in += amt

    # Apply baseline entry edits/deletes (`base_overrides`) consistently everywhere
    for ov in base_overrides.values():
        if not isinstance(ov, dict):
            continue
        orig = float(ov.get("orig_amount_usd") or 0.0)
        new_amt = 0.0 if ov.get("deleted") else float(ov.get("amount_usd") if ov.get("amount_usd") is not None else orig)
        delta = new_amt - orig
        if abs(delta) < 1e-9:
            continue
        d_str = str(ov.get("date") or today_iso)[:10]
        d_obj = _parse_iso_date(d_str) or today
        wk = _iso_week_key(d_obj)
        mk = d_str[:7]
        w_rec = by_week.setdefault(wk, {"gross_usd": 0.0, "expenses_usd": 0.0, "count": 0.0})
        m_rec = by_month.setdefault(mk, {"gross_usd": 0.0, "expenses_usd": 0.0, "count": 0.0})
        w_rec["gross_usd"] = max(0.0, w_rec["gross_usd"] + delta)
        m_rec["gross_usd"] = max(0.0, m_rec["gross_usd"] + delta)
        all_in += delta
        if d_str.startswith(year_str):
            ytd_in += delta
        if d_str >= week_start_iso:
            week_in += delta
        if mk == month_key:
            month_in += delta

    # Ordered weekly gross series for EWMA & volatility (sigma / mu)
    ordered_weeks = [by_week[k]["gross_usd"] for k in sorted(by_week.keys())]
    ewma_weekly = round(_ewma(ordered_weeks, alpha=0.45), 2) if ordered_weeks else 0.0
    mean_weekly = round(sum(ordered_weeks) / len(ordered_weeks), 2) if ordered_weeks else 0.0
    if len(ordered_weeks) >= 2 and mean_weekly > 0:
        var = sum((x - mean_weekly) ** 2 for x in ordered_weeks) / len(ordered_weeks)
        std_weekly = math.sqrt(var)
        cv_pct = round((std_weekly / mean_weekly) * 100.0, 1)
    else:
        std_weekly = 0.0
        cv_pct = 0.0

    custom_floor = float(fcfg.get("weekly_target_usd") or 0.0)
    mtd_pace_weekly = round((month_in / day_of_month) * 7.0, 2) if month_in > 0 else 0.0
    base_weekly = round(max(ewma_weekly, mtd_pace_weekly, custom_floor), 2)
    cons_weekly = round(max(0.0, base_weekly - 0.6 * std_weekly) if std_weekly > 0 else base_weekly * 0.78, 2)
    upside_weekly = round(base_weekly + 0.8 * std_weekly if std_weekly > 0 else base_weekly * 1.25, 2)

    month_proj_usd = round(max(month_in, (month_in / day_of_month) * days_in_month, base_weekly * 4.33), 2)
    qtr_proj_usd = round(base_weekly * 13.0, 2)
    annual_base_usd = round(max(ytd_in, base_weekly * 52.0), 2)
    annual_cons_usd = round(max(ytd_in, cons_weekly * 52.0), 2)
    annual_upside_usd = round(max(annual_base_usd, upside_weekly * 52.0), 2)

    base_confirmed_usd = float(bk.get("bucket_1_confirmed_cash_usd") or s.get("dec_confirmed_usd") or 0.0)
    confirmed_cash_usd = round(base_confirmed_usd + all_in, 2)
    ytd_net_usd = round(ytd_in - ytd_out, 2)
    operating_margin_pct = round(((ytd_in - ytd_out) / ytd_in) * 100.0, 1) if ytd_in > 0 else 100.0

    confirmed_eur = round(confirmed_cash_usd * EUR_PER_USD, 2)
    forfettario_pct = round(min(100.0, (confirmed_eur / FORFETTARIO_CAP_EUR) * 100.0), 1)
    forfettario_remaining_eur = round(max(0.0, FORFETTARIO_CAP_EUR - confirmed_eur), 2)
    safe_monthly_eur = round(forfettario_remaining_eur / months_remaining, 2)
    tax_vault_eur = round(confirmed_eur * ITALY_TAX_RESERVE_RATE, 2)
    spendable_after_tax_eur = round(max(0.0, confirmed_eur - tax_vault_eur - all_out * EUR_PER_USD), 2)
    weekly_tax_transfer_eur = round(max(0.0, (week_in - week_out) * EUR_PER_USD * ITALY_TAX_RESERVE_RATE), 2)

    return {
        "date": today_iso,
        "week_key": week_key,
        "month_key": month_key,
        "year": year_str,
        "week_in_usd": round(week_in, 2),
        "week_out_usd": round(week_out, 2),
        "week_net_usd": round(week_in - week_out, 2),
        "month_in_usd": round(month_in, 2),
        "month_out_usd": round(month_out, 2),
        "month_net_usd": round(month_in - month_out, 2),
        "ytd_in_usd": round(ytd_in, 2),
        "ytd_out_usd": round(ytd_out, 2),
        "ytd_net_usd": ytd_net_usd,
        "confirmed_cash_usd": confirmed_cash_usd,
        "operating_margin_pct": operating_margin_pct,
        "ewma_weekly_usd": ewma_weekly,
        "volatility_cv_pct": cv_pct,
        "weekly_runrate_usd": base_weekly,
        "month_projected_usd": month_proj_usd,
        "forecast_90d_usd": qtr_proj_usd,
        "annual_conservative_usd": annual_cons_usd,
        "annual_base_usd": annual_base_usd,
        "annual_upside_usd": annual_upside_usd,
        "forfettario_confirmed_eur": confirmed_eur,
        "forfettario_cap_eur": FORFETTARIO_CAP_EUR,
        "forfettario_cap_pct": forfettario_pct,
        "forfettario_remaining_eur": forfettario_remaining_eur,
        "safe_monthly_cap_eur": safe_monthly_eur,
        "tax_vault_eur": tax_vault_eur,
        "spendable_after_tax_eur": spendable_after_tax_eur,
        "weekly_tax_transfer_eur": weekly_tax_transfer_eur,
        "weekly_buckets": {k: {kk: round(vv, 2) for kk, vv in v.items()} for k, v in sorted(by_week.items())},
        "monthly_buckets": {k: {kk: round(vv, 2) for kk, vv in v.items()} for k, v in sorted(by_month.items())},
        "live_entries_count": len(entries),
        "recent_entries": entries[-5:][::-1],
    }


def persist_annual_ledger(ops_dir: pathlib.Path, metrics: dict[str, Any], mode: str) -> pathlib.Path:
    """Persist closed weekly/monthly snapshots & rolling annual budget metrics for long-horizon tracking."""
    fin_dir = ops_dir / "finance"
    fin_dir.mkdir(parents=True, exist_ok=True)
    annual_path = fin_dir / f"annual_ledger_{metrics['year']}.json"
    if annual_path.exists():
        try:
            annual = json.loads(annual_path.read_text(encoding="utf-8"))
        except Exception:
            annual = {}
    else:
        annual = {}

    annual.setdefault("year", metrics["year"])
    annual.setdefault("weekly_snapshots", {})
    annual.setdefault("monthly_snapshots", {})

    wk = metrics["week_key"]
    annual["weekly_snapshots"][wk] = {
        "closed_date": metrics["date"],
        "gross_usd": metrics["week_in_usd"],
        "expenses_usd": metrics["week_out_usd"],
        "net_usd": metrics["week_net_usd"],
        "ewma_runrate_usd": metrics["ewma_weekly_usd"],
        "projected_annual_base_usd": metrics["annual_base_usd"],
    }
    mk = metrics["month_key"]
    annual["monthly_snapshots"][mk] = {
        "updated_date": metrics["date"],
        "gross_usd": metrics["month_in_usd"],
        "expenses_usd": metrics["month_out_usd"],
        "net_usd": metrics["month_net_usd"],
        "projected_month_end_usd": metrics["month_projected_usd"],
        "tax_vault_eur": metrics["tax_vault_eur"],
    }
    annual["annual_budget_metrics"] = {
        "updated_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "last_mode": mode,
        "ytd_gross_usd": metrics["ytd_in_usd"],
        "ytd_expenses_usd": metrics["ytd_out_usd"],
        "ytd_net_usd": metrics["ytd_net_usd"],
        "operating_margin_pct": metrics["operating_margin_pct"],
        "ewma_weekly_usd": metrics["ewma_weekly_usd"],
        "volatility_cv_pct": metrics["volatility_cv_pct"],
        "annual_band_usd": {
            "conservative": metrics["annual_conservative_usd"],
            "base": metrics["annual_base_usd"],
            "upside": metrics["annual_upside_usd"],
        },
        "forfettario_cap_pct": metrics["forfettario_cap_pct"],
        "safe_monthly_cap_eur": metrics["safe_monthly_cap_eur"],
        "tax_vault_eur": metrics["tax_vault_eur"],
        "spendable_after_tax_eur": metrics["spendable_after_tax_eur"],
    }
    annual_path.write_text(json.dumps(annual, indent=2) + "\n", encoding="utf-8")
    return annual_path


def compile_weekly_cfo_statement(ops_dir: pathlib.Path, ref_date: dt.date | None = None) -> dict[str, Any]:
    m = compute_economist_metrics(ops_dir, ref_date=ref_date)
    recent_lines = []
    for e in m["recent_entries"][:4]:
        sign = "-" if e.get("kind") == "expense" else "+"
        recent_lines.append(
            f"  • <code>{html.escape(str(e.get('date') or ''))}</code> {sign}<code>${float(e.get('amount_usd') or 0):,.2f}</code> — {html.escape(str(e.get('note') or 'entry'))}"
        )
    recent_block = ("\n<b>Entries Logged</b>\n" + "\n".join(recent_lines) + "\n") if recent_lines else ""

    html_msg = (
        f"<b>01 · Aurum — Saturday Weekly CFO &amp; Economist Brief ({html.escape(m['week_key'])})</b>\n\n"
        f"<b>1. Weekly &amp; Monthly Realized Cash</b>\n"
        f"• <b>This Week ({html.escape(m['week_key'])}):</b> <code>+${m['week_in_usd']:,.2f}</code> in · <code>-${m['week_out_usd']:,.2f}</code> out (Net <code>${m['week_net_usd']:,.2f}</code>)\n"
        f"• <b>This Month ({html.escape(m['month_key'])}):</b> <code>${m['month_in_usd']:,.2f}</code> · Margin: <code>{m['operating_margin_pct']}%</code>\n"
        f"• <b>Confirmed Cash:</b> <code>${m['confirmed_cash_usd']:,.2f}</code>\n"
        f"{recent_block}\n"
        f"<b>2. Economist Projections &amp; Annual Budget ({html.escape(m['year'])})</b>\n"
        f"• <b>EWMA Weekly Pace:</b> <code>${m['weekly_runrate_usd']:,.0f}/wk</code> (Volatility σ/μ: <code>{m['volatility_cv_pct']}%</code>)\n"
        f"• <b>Month-End Est:</b> <code>${m['month_projected_usd']:,.0f}</code> · <b>90-Day:</b> <code>${m['forecast_90d_usd']:,.0f}</code>\n"
        f"• <b>Annual Band:</b> <code>${m['annual_conservative_usd']:,.0f}</code> .. <b><code>${m['annual_base_usd']:,.0f}</code></b> .. <code>${m['annual_upside_usd']:,.0f}</code>\n\n"
        f"<b>3. Italy Forfettario &amp; Tax Vault</b>\n"
        f"• Cap Used: <code>€{m['forfettario_confirmed_eur']:,.0f}</code> / €85,000 (<code>{m['forfettario_cap_pct']}%</code>) · Safe Runway: <code>€{m['safe_monthly_cap_eur']:,.0f}/mo</code>\n"
        f"• Weekly Tax Reserve Transfer (22%): <code>€{m['weekly_tax_transfer_eur']:,.2f}</code> · Total Vault: <code>€{m['tax_vault_eur']:,.0f}</code>\n\n"
        f"<i>Next week resets cleanly to $0 Monday · Saved to annual ledger {html.escape(m['year'])}.</i>"
    )
    md_msg = (
        f"# 01 · Aurum — Weekly CFO & Economist Brief ({m['week_key']})\n\n"
        f"- **This Week ({m['week_key']}):** +${m['week_in_usd']:,.2f} / -${m['week_out_usd']:,.2f} (Net ${m['week_net_usd']:,.2f})\n"
        f"- **This Month ({m['month_key']}):** ${m['month_in_usd']:,.2f} | **Operating Margin:** {m['operating_margin_pct']}%\n"
        f"- **EWMA Weekly Pace:** ${m['weekly_runrate_usd']:,.0f}/wk (CV {m['volatility_cv_pct']}%) | **Month-End Est:** ${m['month_projected_usd']:,.0f}\n"
        f"- **Annual Budget Band ({m['year']}):** ${m['annual_conservative_usd']:,.0f} / ${m['annual_base_usd']:,.0f} / ${m['annual_upside_usd']:,.0f}\n"
        f"- **Italy Cap:** EUR {m['forfettario_confirmed_eur']:,.0f} / EUR 85,000 ({m['forfettario_cap_pct']}%) | **Safe Runway:** EUR {m['safe_monthly_cap_eur']:,.0f}/mo\n"
        f"- **Tax Vault (22%):** EUR {m['tax_vault_eur']:,.0f} | **Weekly Transfer:** EUR {m['weekly_tax_transfer_eur']:,.2f}\n"
    )
    return {"mode": "weekly", "pulse": m, "html": html_msg, "markdown": md_msg, "reply_markup": AURUM_INLINE_KEYBOARD}


def compile_monthly_annual_close(ops_dir: pathlib.Path, ref_date: dt.date | None = None) -> dict[str, Any]:
    m = compute_economist_metrics(ops_dir, ref_date=ref_date)
    html_msg = (
        f"<b>01 · Aurum — Monthly Close &amp; Annual Financial Report ({html.escape(m['month_key'])})</b>\n\n"
        f"• <b>YTD Gross ({html.escape(m['year'])}):</b> <code>${m['ytd_in_usd']:,.2f}</code> · <b>Expenses:</b> <code>-${m['ytd_out_usd']:,.2f}</code> · <b>Margin:</b> <code>{m['operating_margin_pct']}%</code>\n"
        f"• <b>Annualized Budget Band:</b> <code>${m['annual_conservative_usd']:,.0f}</code> .. <b><code>${m['annual_base_usd']:,.0f}</code></b> .. <code>${m['annual_upside_usd']:,.0f}</code>\n"
        f"• <b>Income Volatility (σ/μ):</b> <code>{m['volatility_cv_pct']}%</code> · <b>EWMA Weekly Pace:</b> <code>${m['weekly_runrate_usd']:,.0f}/wk</code>\n"
        f"• <b>Italy Forfettario Cap:</b> <code>€{m['forfettario_confirmed_eur']:,.0f}</code> / €85,000 (<code>{m['forfettario_cap_pct']}%</code>) · Safe Pace: <code>€{m['safe_monthly_cap_eur']:,.0f}/mo</code>\n"
        f"• <b>After-Tax Spendable Cash:</b> <code>€{m['spendable_after_tax_eur']:,.0f}</code> · <b>Tax Vault (22%):</b> <code>€{m['tax_vault_eur']:,.0f}</code>\n\n"
        f"<i>Monthly counter refreshed to $0 for the new month · Snapshot archived in annual ledger {html.escape(m['year'])}.</i>"
    )
    md_msg = (
        f"# 01 · Aurum — Monthly Close & Annual Report ({m['month_key']})\n\n"
        f"- **YTD Gross:** ${m['ytd_in_usd']:,.2f} | **Expenses:** -${m['ytd_out_usd']:,.2f} | **Margin:** {m['operating_margin_pct']}%\n"
        f"- **Annual Band:** ${m['annual_conservative_usd']:,.0f} / ${m['annual_base_usd']:,.0f} / ${m['annual_upside_usd']:,.0f}\n"
        f"- **Italy Cap:** EUR {m['forfettario_confirmed_eur']:,.0f} / EUR 85,000 ({m['forfettario_cap_pct']}%) | **Safe Pace:** EUR {m['safe_monthly_cap_eur']:,.0f}/mo\n"
        f"- **Tax Vault (22%):** EUR {m['tax_vault_eur']:,.0f} | **After-Tax Spendable:** EUR {m['spendable_after_tax_eur']:,.0f}\n"
    )
    return {"mode": "monthly", "pulse": m, "html": html_msg, "markdown": md_msg, "reply_markup": AURUM_INLINE_KEYBOARD}


def deliver_aurum_brief(
    ops_dir: pathlib.Path,
    mode: str = "weekly",
    allow_network: bool = True,
    ref_date: dt.date | None = None,
    dedup: bool = False,
) -> dict[str, Any]:
    report = compile_monthly_annual_close(ops_dir, ref_date=ref_date) if mode == "monthly" else compile_weekly_cfo_statement(ops_dir, ref_date=ref_date)
    fin_dir = ops_dir / "finance"
    fin_dir.mkdir(parents=True, exist_ok=True)
    annual_path = persist_annual_ledger(ops_dir, report["pulse"], mode=mode)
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

    slot_k = f"aurum:{mode}:{report['pulse']['month_key'] if mode == 'monthly' else report['pulse']['week_key']}"
    if dedup and periastra_notify.was_slot_delivered(ops_dir, slot_k):
        return {"ok": True, "delivered": False, "skipped": "already_delivered", "slot": slot_k, "bot_mode": bot_mode, "mode": mode, "annual_ledger": str(annual_path), "pulse": report["pulse"]}

    if not allow_network or not tok or not chat_id:
        return {"ok": True, "delivered": False, "bot_mode": bot_mode, "mode": mode, "annual_ledger": str(annual_path), "pulse": report["pulse"]}

    send_url = f"https://api.telegram.org/bot{tok}/sendMessage"
    try:
        sb._send_html_safely(send_url, chat_id, report["html"], reply_markup=report["reply_markup"])
        periastra_notify.mark_slot_delivered(ops_dir, slot_k)
        return {"ok": True, "delivered": True, "bot_mode": bot_mode, "mode": mode, "annual_ledger": str(annual_path), "pulse": report["pulse"]}
    except Exception as exc:
        return {
            "ok": False,
            "delivered": False,
            "bot_mode": bot_mode,
            "mode": mode,
            "error": periastra_notify.redact_secrets(exc)[:220],
        }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Periastra Pillar 01 — Aurum Weekly/Monthly/Annual Economist Bot")
    ap.add_argument("--ops-dir", default="ops")
    ap.add_argument("--mode", choices=["weekly", "monthly"], default="weekly")
    ap.add_argument("--no-network", action="store_true")
    ap.add_argument("--dedup", action="store_true")
    args = ap.parse_args(argv)
    res = deliver_aurum_brief(pathlib.Path(args.ops_dir), mode=args.mode, allow_network=not args.no_network, dedup=args.dedup)
    print(json.dumps(res, indent=2))
    return 0 if res.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
