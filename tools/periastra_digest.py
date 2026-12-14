#!/usr/bin/env python3
"""
Periastra Twice-Daily Short Executive Report Generator (All 48 Workflows: 42 Free-LLM Agents + 6 Policies).

Runs in seconds, syncs live Gmail replies & PayPal/Wise/Stripe payouts when the Gmail CLI is available,
optionally refreshes the 42-agent Free LLM telemetry, and prints a concise 1-screen executive report
while archiving a copy to `ops/digests/`.
"""

from __future__ import annotations

import argparse
import datetime as dt
import pathlib
import sys
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

import periastra_finance
import periastra_os
import periastra_workforce


def generate_short_executive_digest(
    ops_dir: pathlib.Path,
    sync_gmail: bool = True,
    run_sweep: bool = False,
) -> dict[str, Any]:
    periastra_os.bootstrap_skilltree(ops_dir, force=False)

    gmail_reply_summary = ""
    gmail_fin_summary = ""
    if sync_gmail:
        try:
            r_rep = periastra_workforce.run_employee(ops_dir, "reply-classifier", allow_network=True, rebuild_dash=False)
            r_tri = periastra_workforce.run_employee(ops_dir, "morning-inbox-triage", allow_network=True, rebuild_dash=False)
            gmail_reply_summary = f"{r_rep['summary']} | {r_tri['summary']}"
        except Exception as exc:
            gmail_reply_summary = f"Gmail triage skipped: {exc}"
        try:
            fin_sync = periastra_finance.sync_finance_from_gmail(ops_dir, allow_network=True)
            gmail_fin_summary = f"{fin_sync.get('mode', 'cached')} ({fin_sync.get('new_payouts', 0)} new payouts)"
        except Exception as exc:
            gmail_fin_summary = f"Finance sync skipped: {exc}"

    if run_sweep:
        periastra_workforce.run_workforce(ops_dir, wave=None, allow_network=True)

    state = periastra_os.collect_os_state(ops_dir)
    sb = state["scoreboard"]
    fin = state.get("finance") or {}
    fs = fin.get("summary") or {}
    now_local = dt.datetime.now()
    slot = "Morning" if now_local.hour < 14 else "Evening"
    date_s = now_local.strftime("%Y-%m-%d")

    dept_lines: list[str] = []
    for c in state["clusters"]:
        ag = c["agents"]
        done_n = sum(1 for a in ag if a.get("last_status") == "done")
        wait_n = sum(1 for a in ag if a.get("last_status") == "waiting_for_you")
        fail_n = sum(1 for a in ag if a.get("last_status") == "failed")
        llms = sorted({(a.get("llm_engine") or "").split(":")[0] for a in ag if a.get("llm_engine")})
        llm_lbl = "/".join(llms) if llms else "ready"
        dept_lines.append(
            f"- **{c['code']} {c['short']} ({len(ag)} agents):** {done_n} done, {wait_n} waiting, {fail_n} failed (`{llm_lbl}`)"
        )

    top_opps = sorted(
        [
            o for o in state.get("opportunities", [])
            if o.get("crm_stage") != "archived" and o.get("status") != "rejected"
        ],
        key=lambda o: (
            1 if (o.get("contact_email") or "").strip() else 0,
            1 if o.get("source") in ("Gmail:Reply", "Gmail:Alert") else 0,
            int(o.get("fit_score") or 0),
        ),
        reverse=True,
    )[:10]

    opp_lines: list[str] = []
    for o in top_opps:
        org = o.get("org") or "Direct"
        title = str(o.get("title") or "").strip()[:76]
        src_url = str(o.get("url") or "").strip()
        proof_url = str(o.get("proof_url") or "").strip()
        pov_url = str(o.get("pov_url") or "").strip()
        email = str(o.get("contact_email") or "").strip()
        mx = " MX✓" if o.get("mx_verified") else ""
        eur = int(o.get("est_value_eur") or 6000)

        title_md = f"[{title}]({src_url})" if src_url.startswith(("http://", "https://")) else title
        links: list[str] = []
        if email:
            links.append(f"[{email}{mx}](mailto:{email})")
        if src_url.startswith(("http://", "https://")):
            links.append(f"[Source / Thread]({src_url})")
        if proof_url.startswith(("http://", "https://")):
            links.append(f"[Matched Proof]({proof_url})")
        if pov_url:
            links.append(f"[1-Page PoV SOW](http://127.0.0.1:8787{pov_url})")
        link_str = " · ".join(links)
        opp_lines.append(
            f"- **[{o.get('fit_score', 0)}/100 · {o.get('crm_stage', 'signal')} · EUR {eur:,}] {org}** — {title_md}"
            + (f"\n  {link_str}" if link_str else "")
        )

    active_projs = [p for p in fin.get("projects", []) if p.get("status") in ("active", "pending")]
    proj_lines: list[str] = []
    for p in active_projs[:6]:
        gref = str(p.get("gmail_ref") or "").strip()
        glink = f" · [Gmail Thread](https://mail.google.com/mail/u/0/#inbox/{gref})" if len(gref) >= 10 else ""
        amt_str = (
            f"paid ${float(p.get('paid_usd', 0)):,.0f} / contract ${float(p.get('total_contract_usd', 0)):,.0f}"
            if float(p.get("total_contract_usd", 0)) > 0
            else f"paid ${float(p.get('paid_usd', 0)):,.0f} · ${float(p.get('weekly_runrate_usd', 0)):,.0f}/wk"
        )
        proj_lines.append(f"- **{p['name']}** [{p['status']}]: {amt_str}{glink}")

    md_lines = [
        f"# Periastra 48-Agent {slot} Brief ({date_s})",
        "",
        "## 1. Real Earnings & Pipeline Pulse",
        f"- **Dec Confirmed Earned + Approved:** ${float(fs.get('dec_confirmed_usd', 0)):,.2f} (Dec projected net: ${float(fs.get('dec_projected_net_usd', 0)):,.0f})",
        f"- **Year-1 Net Take-Home (Italy Forfettario):** EUR {float(fs.get('yr1_net_eur', 0)):,.0f} (${float(fs.get('yr1_net_usd', 0)):,.0f}) · {fs.get('forfettario_cap_pct', 0)}% of EUR 85k cap",
        f"- **5-Year Cumulative Net (P50 Monte Carlo):** ${float(fs.get('five_yr_cum_net_p50_usd', 0)):,.0f} | **NPV (10%):** ${float(fs.get('npv_p50_usd', 0)):,.0f}",
        f"- **Active CRM Pipeline:** EUR {int(sb.get('pipeline_eur', 0)):,} ({sb.get('opportunities_scored', 0)} deals · {sb.get('contacts_found_count', 0)} verified emails · {sb.get('pending_signoffs', 0)} drafts waiting)",
        f"- **Weekly Visa Permit Cap:** {sb.get('hours_week', 0)}h / {sb.get('hours_week_cap', 20)}h ({sb.get('hours_week_pct', 0)}%)",
        "",
        "## 2. Live Gmail & Active Projects",
        *( [f"- **Inbox Triage:** {gmail_reply_summary[:220]}"] if gmail_reply_summary else [] ),
        *( [f"- **Finance Sync:** {gmail_fin_summary}"] if gmail_fin_summary else [] ),
        *proj_lines,
        "",
        f"## 3. All 48 Workflows Status ({sb.get('employees_executed', 0)}/42 Agents + {sb.get('knowledge_docs', 6)} Policies · {sb.get('failed_runs', 0)} Failed)",
        *dept_lines,
        "",
        "## 4. Top Priority Leads & Next Moves",
        *(opp_lines or ["- No active high-fit leads yet."]),
        "",
        "_Console: http://127.0.0.1:8787/ (Tab 2 Daily Brief · Tab 5 Earnings & Finance)_",
    ]

    report_text = "\n".join(md_lines) + "\n"
    dig_dir = ops_dir / "digests"
    dig_dir.mkdir(parents=True, exist_ok=True)
    out_file = dig_dir / f"digest_{date_s}_{slot.lower()}.md"
    out_file.write_text(report_text, encoding="utf-8")
    return {"ok": True, "slot": slot, "date": date_s, "digest_path": str(out_file), "report": report_text}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a short Periastra 48-agent executive digest.")
    parser.add_argument("--ops-dir", type=pathlib.Path, default=ROOT / "ops")
    parser.add_argument("--no-gmail", action="store_true", help="Skip live Gmail sync.")
    parser.add_argument("--full-sweep", action="store_true", help="Also execute all 42 free-LLM agents before reporting.")
    args = parser.parse_args(argv)
    res = generate_short_executive_digest(args.ops_dir, sync_gmail=not args.no_gmail, run_sweep=args.full_sweep)
    print(res["report"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
