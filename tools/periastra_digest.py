#!/usr/bin/env python3
"""
Periastra Thrice-Daily 3-Wave Executive Dispatch & 48-Agent Report Generator.

Runs in 3 scheduled daily waves (09:00, 14:00, 19:00 Europe/Rome):
  - Wave 1 (09:00 CET): Remote Jobs, AI/RLVR Platforms & Deep-Tech Startup ATS
  - Wave 2 (14:00 CET): Freelance Marketplaces, Ask HN Founder/CTO RFPs & Gmail Alerts
  - Wave 3 (19:00 CET): Deep-Tech Labs, INSPIRE-HEP Jobs, GitHub Pain Issues & EU Grants

Produces a comprehensive, 100% clickable Markdown-to-HTML report grouped by opportunity type
(Direct Replies, Freelance & AI/RLVR Contracts, Remote & EU Technical Jobs, Deep-Tech Labs/Grants),
plus a dynamic high-signal executive subject line saved to `ops/digests/latest_subject.txt`.
"""

from __future__ import annotations

import argparse
import datetime as dt
import pathlib
import sys
from typing import Any
from zoneinfo import ZoneInfo

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

import ops_workflow
import periastra_finance
import periastra_os
import periastra_radars
import periastra_workforce


def _format_lead_bullet(o: dict[str, Any]) -> str:
    org = str(o.get("org") or "Direct").strip()
    src = str(o.get("source") or "Radar").strip()
    title = str(o.get("title") or "").strip()[:88]
    summary = " ".join(str(o.get("summary") or "").split()).strip()[:150]
    src_url = str(o.get("url") or "").strip()
    proof_url = str(o.get("proof_url") or "").strip()
    pov_url = str(o.get("pov_url") or "").strip()
    email = str(o.get("contact_email") or "").strip()
    mx = " MX✓" if o.get("mx_verified") else ""
    score = int(o.get("fit_score") or 0)
    stage = str(o.get("crm_stage") or "signal")
    eur = int(o.get("est_value_eur") or 6000)

    title_md = f"[{title}]({src_url})" if src_url.startswith(("http://", "https://")) else title
    links: list[str] = []
    if src_url.startswith(("http://", "https://")):
        links.append(f"[Open / Apply]({src_url})")
    if email:
        links.append(f"[Email: {email}{mx}](mailto:{email})")
    if proof_url.startswith(("http://", "https://")):
        links.append(f"[Matched Proof]({proof_url})")
    if pov_url:
        links.append(f"[1-Page PoV SOW](http://127.0.0.1:8787{pov_url})")

    line1 = f"- **[{score}/100 · {src} · EUR {eur:,}] {org}** — {title_md} (`{stage}`)"
    extras: list[str] = []
    if summary and summary.lower() != title.lower():
        extras.append(f"  _{summary}_")
    if links:
        extras.append("  " + " · ".join(links))
    return "\n".join([line1, *extras])


def build_dynamic_subject(
    wave_mode: str,
    wave_num: int,
    new_deals: int,
    total_live_leads: int,
    warm_replies: int,
    dec_confirmed_usd: float,
    yr1_net_eur: float,
) -> str:
    """Create a crisp, high-signal, zero-hype email subject for each thrice-daily wave."""
    if wave_mode == "all":
        return (
            f"Periastra Full 3-Wave Dispatch — {total_live_leads} Live Remote, Freelance & Lab Leads"
            f" · ${dec_confirmed_usd:,.0f} Dec"
        )
    meta = periastra_radars.WAVE_META.get(wave_num, periastra_radars.WAVE_META[1])
    slot = meta["slot"]
    short_lbl = meta["short_label"]
    if wave_num == 1:
        lead_part = f"{new_deals} New Leads" if new_deals > 0 else f"{total_live_leads} Live Leads"
        return f"Periastra {slot} Dispatch — {short_lbl} · {lead_part} · ${dec_confirmed_usd:,.0f} Dec"
    if wave_num == 2:
        warm_part = f"{warm_replies} Warm Threads" if warm_replies > 0 else f"{total_live_leads} Active Leads"
        return f"Periastra {slot} Dispatch — {short_lbl} · {warm_part} · ${dec_confirmed_usd:,.0f} Dec"
    return f"Periastra {slot} Wrap — {short_lbl} · {total_live_leads} Live Leads · EUR {yr1_net_eur / 1000.0:.1f}k Yr1 Net"


def generate_short_executive_digest(
    ops_dir: pathlib.Path,
    sync_gmail: bool = True,
    run_sweep: bool = False,
    wave: str = "auto",
    run_radar: bool = True,
) -> dict[str, Any]:
    periastra_os.bootstrap_skilltree(ops_dir, force=False)

    try:
        now_rome = dt.datetime.now(ZoneInfo("Europe/Rome"))
    except Exception:
        now_rome = dt.datetime.now()
    date_s = now_rome.strftime("%Y-%m-%d")

    wave_clean = str(wave or "auto").strip().lower()
    wave_num = periastra_radars.detect_current_wave(now_rome) if wave_clean in ("auto", "none", "all") else int(wave_clean)

    # 1. Run selected multi-website radar wave (Wave 1 / 2 / 3 / all)
    radar_res: dict[str, Any] = {"mode": "skipped", "total_scanned": 0, "total_new_deals": 0, "waves": []}
    if run_radar and wave_clean != "none":
        try:
            radar_res = periastra_radars.run_wave(ops_dir, wave=wave_clean, allow_network=True)
        except Exception as exc:
            radar_res = {"mode": "error", "error": str(exc), "total_scanned": 0, "total_new_deals": 0}

    # 2. Sync live Gmail replies & payouts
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

    # 3. Categorize all active opportunities cleanly (strictly excluding Mercor and archived/rejected)
    raw_opps = [
        o
        for o in state.get("opportunities", [])
        if o.get("crm_stage") != "archived"
        and o.get("status") != "rejected"
        and "mercor" not in f"{o.get('source', '')} {o.get('org', '')} {o.get('title', '')} {o.get('url', '')}".lower()
    ]

    buckets: dict[str, list[dict[str, Any]]] = {
        "direct_client": [],
        "freelance_ai": [],
        "remote_job": [],
        "research_lab": [],
    }
    for o in raw_opps:
        kind = ops_workflow.classify_opportunity_kind(
            str(o.get("source") or ""),
            str(o.get("title") or ""),
            str(o.get("summary") or ""),
            explicit_kind=str(o.get("opportunity_kind") or ""),
        )
        if kind == "direct_client":
            buckets["direct_client"].append(o)
        elif kind in ("freelance", "ai_rlvr_contract"):
            buckets["freelance_ai"].append(o)
        elif kind == "remote_job":
            buckets["remote_job"].append(o)
        else:
            buckets["research_lab"].append(o)

    def _sort_leads(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
        return sorted(
            items,
            key=lambda o: (
                1 if (o.get("contact_email") or "").strip() else 0,
                1 if o.get("mx_verified") else 0,
                int(o.get("fit_score") or 0),
                int(o.get("id") or 0),
            ),
            reverse=True,
        )

    direct_leads = _sort_leads(buckets["direct_client"])[:8]
    freelance_leads = _sort_leads(buckets["freelance_ai"])[:12]
    remote_leads = _sort_leads(buckets["remote_job"])[:12]
    lab_leads = _sort_leads(buckets["research_lab"])[:10]

    total_shown = len(direct_leads) + len(freelance_leads) + len(remote_leads) + len(lab_leads)
    new_deals = int(radar_res.get("total_new_deals", 0))
    dec_usd = float(fs.get("dec_confirmed_usd", 0))
    yr1_eur = float(fs.get("yr1_net_eur", 0))

    subject = build_dynamic_subject(
        wave_mode="all" if wave_clean == "all" else f"wave_{wave_num}",
        wave_num=wave_num,
        new_deals=new_deals,
        total_live_leads=len(raw_opps),
        warm_replies=len(direct_leads),
        dec_confirmed_usd=dec_usd,
        yr1_net_eur=yr1_eur,
    )

    # Wave coverage summary block
    wave_summary_lines: list[str] = []
    if wave_clean == "all" and isinstance(radar_res.get("waves"), list):
        for w in radar_res["waves"]:
            srcs = ", ".join(f"{k}={v}" for k, v in (w.get("sources") or {}).items())
            wave_summary_lines.append(
                f"- **{w.get('label', 'Wave')}:** {w.get('scanned', 0)} scanned -> {w.get('matched', 0)} qualified -> **{w.get('ingested', 0)} new ingested** ({srcs})"
            )
    elif radar_res.get("mode", "").startswith("wave_"):
        w = radar_res.get("result") or {}
        srcs = ", ".join(f"{k}={v}" for k, v in (w.get("sources") or {}).items())
        wave_summary_lines.append(
            f"- **{w.get('label', periastra_radars.WAVE_META[wave_num]['label'])}:** {w.get('scanned', 0)} scanned -> {w.get('matched', 0)} qualified -> **{w.get('ingested', 0)} new ingested** ({srcs})"
        )
    else:
        wave_summary_lines.append(
            f"- **Scheduled 3-Wave Rotation:** 09:00 CET Wave 1 (Remote & AI) · 14:00 CET Wave 2 (Freelance & CTO RFPs) · 19:00 CET Wave 3 (Deep-Tech & EU Labs)"
        )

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

    wave_heading = (
        f"Full 3-Wave Global Dispatch ({date_s})"
        if wave_clean == "all"
        else f"{periastra_radars.WAVE_META[wave_num]['slot']} CET — {periastra_radars.WAVE_META[wave_num]['label']} ({date_s})"
    )

    md_lines = [
        f"# Periastra Executive Dispatch — {wave_heading}",
        f"_Thrice-Daily Multi-Website Scout (09:00 · 14:00 · 19:00 Europe/Rome) · {len(raw_opps)} Total Live Opportunities ({total_shown} Featured Below) · Mercor Strictly Excluded_",
        "",
        "## 1. Real Earnings, Cash Flow & 5-Year Trajectory",
        f"- **Dec Confirmed Earned + Approved:** ${dec_usd:,.2f} (Dec projected net: ${float(fs.get('dec_projected_net_usd', 0)):,.0f})",
        f"- **Year-1 Net Take-Home (Italy Forfettario):** EUR {yr1_eur:,.0f} (${float(fs.get('yr1_net_usd', 0)):,.0f}) · {fs.get('forfettario_cap_pct', 0)}% of EUR 85k cap",
        f"- **5-Year Cumulative Net (P50 Monte Carlo):** ${float(fs.get('five_yr_cum_net_p50_usd', 0)):,.0f} | **NPV (10%):** ${float(fs.get('npv_p50_usd', 0)):,.0f}",
        f"- **Active CRM Pipeline:** EUR {int(sb.get('pipeline_eur', 0)):,} ({len(raw_opps)} active opportunities · {sb.get('contacts_found_count', 0)} verified emails · {sb.get('pending_signoffs', 0)} drafts waiting)",
        f"- **Weekly Visa Permit Cap:** {sb.get('hours_week', 0)}h / {sb.get('hours_week_cap', 20)}h ({sb.get('hours_week_pct', 0)}%)",
        "",
        "## 2. Live Gmail Sync, Active Projects & Wave Coverage",
        *([f"- **Inbox Triage:** {gmail_reply_summary[:240]}"] if gmail_reply_summary else []),
        *([f"- **Finance Sync:** {gmail_fin_summary}"] if gmail_fin_summary else []),
        *wave_summary_lines,
        *proj_lines,
        "",
        f"## 3A. Direct Client Replies & Warm Gmail Threads ({len(direct_leads)})",
        *([_format_lead_bullet(o) for o in direct_leads] or ["- No direct client reply threads yet."]),
        "",
        f"## 3B. Live Freelance Contracts & AI / RLVR Platforms ({len(freelance_leads)})",
        "_Sources: Ask HN Seeking Freelancer, Kolabtree, Upwork, Malt EU, CadCrowd, Toptal, Contra, Mindrift, Surge AI, Alignerr, OpenTrain AI, Prime Intellect, Scale AI._",
        *([_format_lead_bullet(o) for o in freelance_leads] or ["- Run Wave 1 or Wave 2 to scan live freelance & AI/RLVR boards."]),
        "",
        f"## 3C. Live Remote & Europe Technical Jobs ({len(remote_leads)})",
        "_Sources: RemoteOK, Jobicy, WorkingNomads, Remotive, Arbeitnow EU, Deep-Tech ATS (PhysicsX, SimScale, BeyondMath, Neural Concept, Proxima Fusion, Nebius, CoreWeave, Crusoe, Modal, Normal Computing), HN Who Is Hiring (Remote/EU)._",
        *([_format_lead_bullet(o) for o in remote_leads] or ["- Run Wave 1 to scan live Remote & EU job boards."]),
        "",
        f"## 3D. Deep-Tech Labs, INSPIRE-HEP Jobs, GitHub Issues & EU Grants ({len(lab_leads)})",
        "_Sources: INSPIRE-HEP Open Jobs, GitHub OpenFOAM/neuraloperator/GRPO Issues, EC SEDIA Horizon/EuroHPC Calls, OpenAlex EU Consortia, arXiv Preprints + MX Verifier._",
        *([_format_lead_bullet(o) for o in lab_leads] or ["- Run Wave 3 to scan INSPIRE, GitHub, arXiv, and EU research labs."]),
        "",
        f"## 4. All 48 Workflows Health ({sb.get('employees_executed', 0)}/42 Free-LLM Agents + {sb.get('knowledge_docs', 6)} Policies · {sb.get('failed_runs', 0)} Failed)",
        *dept_lines,
        "",
        "_Local Operations Console: http://127.0.0.1:8787/ (Tab 2 Daily Brief · Tab 4 Revenue CRM · Tab 5 Earnings & Finance)_",
    ]

    report_text = "\n".join(md_lines) + "\n"
    dig_dir = ops_dir / "digests"
    dig_dir.mkdir(parents=True, exist_ok=True)
    slug = "all" if wave_clean == "all" else f"wave{wave_num}"
    out_file = dig_dir / f"digest_{date_s}_{slug}.md"
    out_file.write_text(report_text, encoding="utf-8")
    (dig_dir / "latest_digest.md").write_text(report_text, encoding="utf-8")
    (dig_dir / "latest_subject.txt").write_text(subject + "\n", encoding="utf-8")

    return {
        "ok": True,
        "wave": "all" if wave_clean == "all" else wave_num,
        "slot": "All-Waves" if wave_clean == "all" else periastra_radars.WAVE_META[wave_num]["slot"],
        "date": date_s,
        "subject": subject,
        "digest_path": str(out_file),
        "latest_digest_path": str(dig_dir / "latest_digest.md"),
        "latest_subject_path": str(dig_dir / "latest_subject.txt"),
        "radar": radar_res,
        "counts": {
            "total_live": len(raw_opps),
            "direct_client": len(direct_leads),
            "freelance_ai": len(freelance_leads),
            "remote_job": len(remote_leads),
            "research_lab": len(lab_leads),
        },
        "report": report_text,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a thrice-daily 3-wave Periastra executive digest.")
    parser.add_argument("--ops-dir", type=pathlib.Path, default=ROOT / "ops")
    parser.add_argument("--wave", default="auto", choices=["auto", "1", "2", "3", "all", "none"], help="Which website wave to scan.")
    parser.add_argument("--no-radar", action="store_true", help="Skip live radar fetch and summarize existing pipeline.")
    parser.add_argument("--no-gmail", action="store_true", help="Skip live Gmail sync.")
    parser.add_argument("--full-sweep", action="store_true", help="Also execute all 42 free-LLM agents before reporting.")
    parser.add_argument("--print-subject", action="store_true", help="Print only the dynamic subject line.")
    args = parser.parse_args(argv)
    res = generate_short_executive_digest(
        args.ops_dir,
        sync_gmail=not args.no_gmail,
        run_sweep=args.full_sweep,
        wave=args.wave,
        run_radar=not args.no_radar,
    )
    if args.print_subject:
        print(res["subject"])
    else:
        print(f"SUBJECT: {res['subject']}\n")
        print(res["report"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
