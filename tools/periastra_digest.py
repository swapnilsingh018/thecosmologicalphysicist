#!/usr/bin/env python3
"""
Periastra v6 Thrice-Daily True Freelance & Startup Contract Dispatch Generator.

Runs in 3 scheduled daily waves (09:00, 14:00, 19:00 Europe/Rome):
  - Wave 1 (09:00 CET): Live Paid Freelance Projects & Contractor Gigs (Freelancer.com, Himalayas, HN Seeking Freelancer, Gmail)
  - Wave 2 (14:00 CET): 20 Live Deep-Tech & AI Startup ATS Boards (Remote/Contract/EU Only) + HN Who Is Hiring
  - Wave 3 (19:00 CET): Global Remote & European Contract Boards (WeWorkRemotely, Jobscollider, RemoteOK, Jobicy, WorkingNomads, Remotive, Arbeitnow EU)

Strictly excludes academic papers (arXiv, OpenAlex), random GitHub issues, Mercor, and generic
landing pages so every link in the report is an actual, open, apply-now paid opportunity.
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

EXCLUDED_NON_FREELANCE_PREFIXES = ("arxiv:", "eu:", "github:", "inspire:")


def _format_lead_bullet(o: dict[str, Any]) -> str:
    org = str(o.get("org") or "Direct").strip()
    src = str(o.get("source") or "Radar").strip()
    title = str(o.get("title") or "").strip()[:92]
    summary = " ".join(str(o.get("summary") or "").split()).strip()[:165]
    src_url = str(o.get("url") or "").strip()
    proof_url = str(o.get("proof_url") or "").strip()
    pov_url = str(o.get("pov_url") or "").strip()
    email = str(o.get("contact_email") or "").strip()
    mx = " MX✓" if o.get("mx_verified") else ""
    score = int(o.get("fit_score") or 0)
    eur = int(o.get("est_value_eur") or 6000)

    title_md = f"[{title}]({src_url})" if src_url.startswith(("http://", "https://")) else title
    links: list[str] = []
    if src_url.startswith(("http://", "https://")):
        links.append(f"[Apply / Open Gig]({src_url})")
    if email:
        links.append(f"[Email: {email}{mx}](mailto:{email})")
    if proof_url.startswith(("http://", "https://")):
        links.append(f"[Matched Proof]({proof_url})")
    if pov_url:
        links.append(f"[1-Page PoV SOW](http://127.0.0.1:8787{pov_url})")

    line1 = f"- **[{score}/100 · {src} · EUR {eur:,}] {org}** — {title_md}"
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
    """Create a crisp, high-signal email subject for each thrice-daily wave."""
    if wave_mode == "all":
        return (
            f"Periastra Live Freelance & Startup Dispatch — {total_live_leads} Real Open Gigs & Contracts"
            f" · ${dec_confirmed_usd:,.0f} Dec"
        )
    meta = periastra_radars.WAVE_META.get(wave_num, periastra_radars.WAVE_META[1])
    slot = meta["slot"]
    short_lbl = meta["short_label"]
    if wave_num == 1:
        lead_part = f"{new_deals} New Paid Gigs" if new_deals > 0 else f"{total_live_leads} Live Gigs"
        return f"Periastra {slot} Dispatch — {short_lbl} · {lead_part} · ${dec_confirmed_usd:,.0f} Dec"
    if wave_num == 2:
        lead_part = f"{new_deals} New Startup Roles" if new_deals > 0 else f"{total_live_leads} Live Contracts"
        return f"Periastra {slot} Dispatch — {short_lbl} · {lead_part} · ${dec_confirmed_usd:,.0f} Dec"
    return f"Periastra {slot} Wrap — {short_lbl} · {total_live_leads} Live Openings · EUR {yr1_net_eur / 1000.0:.1f}k Yr1 Net"


def generate_short_executive_digest(
    ops_dir: pathlib.Path,
    sync_gmail: bool = True,
    run_sweep: bool = False,
    wave: str = "auto",
    run_radar: bool = True,
    email_self: bool = False,
) -> dict[str, Any]:
    periastra_os.bootstrap_skilltree(ops_dir, force=False)

    try:
        now_rome = dt.datetime.now(ZoneInfo("Europe/Rome"))
    except Exception:
        now_rome = dt.datetime.now()
    date_s = now_rome.strftime("%Y-%m-%d")

    wave_clean = str(wave or "auto").strip().lower()
    wave_num = periastra_radars.detect_current_wave(now_rome) if wave_clean in ("auto", "none", "all") else int(wave_clean)

    # 1. Run Daily Refresh Protocol (prune dismissed/stale leads -> scan wave -> discover & MX-verify emails)
    radar_res: dict[str, Any] = {"mode": "skipped", "total_scanned": 0, "total_new_deals": 0, "waves": []}
    if run_radar and wave_clean != "none":
        try:
            ref = periastra_radars.run_daily_refresh_protocol(ops_dir, wave=wave_clean, allow_network=True)
            radar_res = dict(ref.get("radar") or {})
            radar_res["pruned"] = ref.get("pruned", {})
            radar_res["contact_enrichment"] = ref.get("contact_enrichment", {})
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

    # 3. Filter strictly to REAL paying freelance, contractor, client reply, and remote startup opportunities
    #    (Zero arXiv papers, zero OpenAlex articles, zero random GitHub issues, zero Mercor, zero self-digests, zero voice-actor/PM roles!)
    raw_opps = [
        o
        for o in state.get("opportunities", [])
        if o.get("crm_stage") != "archived"
        and o.get("status") != "rejected"
        and not str(o.get("source") or "").lower().startswith(EXCLUDED_NON_FREELANCE_PREFIXES)
        and str(o.get("contact_email") or "").strip().lower() != "swapnilsingh.ph@gmail.com"
        and not any(
            p in str(o.get("title") or "").lower()
            for p in ("periastra live freelance", "periastra 09:00", "periastra 14:00", "periastra 19:00", "periastra executive dispatch", "voice actor", "product manager")
        )
        and "mercor" not in f"{o.get('source', '')} {o.get('org', '')} {o.get('title', '')} {o.get('url', '')}".lower()
        and not any(
            m in str(o.get("summary") or "").lower()
            for m in ("apply for our internship", "see open roles", "careers/open-positions", "jobs.lever.co/cfsenergy", "on holiday", "out of office", "automatic reply")
        )
    ]

    buckets: dict[str, list[dict[str, Any]]] = {
        "direct_client": [],
        "freelance": [],
        "startup_contract": [],
        "remote_board": [],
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
            buckets["freelance"].append(o)
        elif kind == "startup_contract":
            buckets["startup_contract"].append(o)
        elif kind in ("remote_board", "remote_job"):
            buckets["remote_board"].append(o)

    def _sort_leads(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
        return sorted(
            items,
            key=lambda o: (
                1 if (o.get("contact_email") or "").strip() else 0,
                int(o.get("fit_score") or 0),
                int(o.get("id") or 0),
            ),
            reverse=True,
        )

    direct_leads = _sort_leads(buckets["direct_client"])[:8]
    freelance_leads = _sort_leads(buckets["freelance"])[:14]
    startup_leads = _sort_leads(buckets["startup_contract"])[:14]
    board_leads = _sort_leads(buckets["remote_board"])[:12]

    total_shown = len(direct_leads) + len(freelance_leads) + len(startup_leads) + len(board_leads)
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

    wave_summary_lines: list[str] = []
    if wave_clean == "all" and isinstance(radar_res.get("waves"), list):
        for w in radar_res["waves"]:
            srcs = ", ".join(f"{k}={v}" for k, v in (w.get("sources") or {}).items())
            wave_summary_lines.append(
                f"- **{w.get('label', 'Wave')}:** {w.get('scanned', 0)} scanned -> {w.get('matched', 0)} qualified -> **{w.get('ingested', 0)} newly queued** ({srcs})"
            )
    elif radar_res.get("mode", "").startswith("wave_"):
        w = radar_res.get("result") or {}
        srcs = ", ".join(f"{k}={v}" for k, v in (w.get("sources") or {}).items())
        wave_summary_lines.append(
            f"- **{w.get('label', periastra_radars.WAVE_META[wave_num]['label'])}:** {w.get('scanned', 0)} scanned -> {w.get('matched', 0)} qualified -> **{w.get('ingested', 0)} newly queued** ({srcs})"
        )
    else:
        wave_summary_lines.append(
            "- **3-Wave Schedule (Europe/Rome):** 09:00 Wave 1 (Freelancer.com + Himalayas Contractors + HN Freelancer) · 14:00 Wave 2 (20 Startup ATS Boards + HN Hiring) · 19:00 Wave 3 (WeWorkRemotely, Jobscollider, RemoteOK, Jobicy, WorkingNomads, Remotive, Arbeitnow EU)"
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

    net_health = radar_res.get("network_health") or {}
    net_warning = ""
    if net_health.get("network_blocked"):
        net_warning = (
            f"- **NETWORK WARNING:** Outbound wave scraping was blocked ({net_health.get('failed', 0)}/{net_health.get('attempted', 0)} requests failed: "
            f"`{net_health.get('sample_error', 'network error')}`). Showing cached opportunities — run outside sandbox or via Windows Task Scheduler for live refreshes."
        )

    llm_warning = ""
    recent_llms = ((state.get("llm") or {}).get("telemetry") or {}).get("recent") or []
    if len(recent_llms) >= 3 and all(c.get("status") == "error" for c in recent_llms[:3]):
        llm_warning = "- **LLM WARNING:** Last 3+ LLM calls failed (likely sandbox proxy `403 Forbidden` or rate limit). Run on host PowerShell for live LLM synthesis."

    gm_stat = state.get("gmail_status") or {}
    gmail_pw_warning = ""
    if gm_stat.get("password_issue"):
        gmail_pw_warning = f"- **GMAIL SMTP WARNING:** {gm_stat['password_issue']}"

    wave_heading = (
        f"Full 3-Wave Live Freelance & Startup Dispatch ({date_s})"
        if wave_clean == "all"
        else f"{periastra_radars.WAVE_META[wave_num]['slot']} CET — {periastra_radars.WAVE_META[wave_num]['label']} ({date_s})"
    )

    bk = fin.get("buckets") or {}
    real_hr = f"${bk['realized_hourly_usd']:,.0f}/hr" if bk.get("realized_hourly_usd") else "log hours in Console to measure"
    md_lines = [
        f"# Periastra Revenue-First Executive Dispatch — {wave_heading}",
        f"_Honest 4-Bucket Cash Accounting + Fast-Paying Buyer Radar ({len(raw_opps)} Active · {total_shown} Featured Below) · Zero HR Brush-Off Inflation / Zero Mercor_",
        "",
        "## 1. Honest 4-Bucket Cash Reality (Zero Fake Projections)",
        f"- **Bucket 1 — Confirmed Cash Collected:** ${float(bk.get('bucket_1_confirmed_cash_usd', dec_usd)):,.2f} (Top source: `{bk.get('top_revenue_source', 'micro1')}` = **{bk.get('single_platform_concentration_pct', 0)}%** concentration)",
        f"- **Bucket 2 — Signed Contract Backlog:** ${float(bk.get('bucket_2_signed_backlog_usd', 0)):,.2f} (active signed milestones remaining)",
        f"- **Bucket 3+4 — 90-Day Cash Range:** Bear (if micro1 pauses) **${float(bk.get('forecast_90d_bear_usd', 0)):,.0f}** | Base **${float(bk.get('forecast_90d_base_usd', 0)):,.0f}** | Bull **${float(bk.get('forecast_90d_bull_usd', 0)):,.0f}** ({bk.get('platform_duty_cycle_pct', 65)}% platform duty cycle)",
        f"- **Sent Empirical Outbound Funnel:** ${float(bk.get('bucket_4_empirical_outbound_funnel_usd', 0)):,.0f} ({bk.get('empirical_sent_count', 0)} actually sent · {bk.get('commercial_reply_count', 0)} commercial replies · unsent leads = $0 · {bk.get('hr_redirects_excluded', 0)} HR/OOO redirects excluded)",
        f"- **Realistic Year-1 Gross / Net:** ${float(fs.get('yr1_gross_usd', 0)):,.0f} gross -> EUR {yr1_eur:,.0f} net | **Realized Rate:** {real_hr} | **Hours:** {sb.get('hours_week', 0)}h / {sb.get('hours_week_cap', 20)}h",
        "",
        "## 2. Live Gmail Sync, Active Projects & Wave Coverage",
        *([net_warning] if net_warning else []),
        *([llm_warning] if llm_warning else []),
        *([gmail_pw_warning] if gmail_pw_warning else []),
        *([f"- **Inbox Triage:** {gmail_reply_summary[:240]}"] if gmail_reply_summary else []),
        *([f"- **Finance Sync:** {gmail_fin_summary}"] if gmail_fin_summary else []),
        *wave_summary_lines,
        *proj_lines,
        "",
        f"## 3A. Warm Client Replies & Direct Inbox Threads ({len(direct_leads)})",
        *([_format_lead_bullet(o) for o in direct_leads] or ["- No direct client reply threads yet."]),
        "",
        f"## 3B. Live Paid Freelance Projects & Contractor Gigs ({len(freelance_leads)})",
        "_Direct apply-now projects from Freelancer.com Active API (budget-filtered), Himalayas Contractor/AI Trainer Search, Ask HN Seeking Freelancer Buyers, and Startup Contract Roles._",
        *([_format_lead_bullet(o) for o in freelance_leads] or ["- Run Wave 1 to fetch live Freelancer.com & Himalayas contractor gigs."]),
        "",
        f"## 3C. Live Startup Remote & Contract Roles ({len(startup_leads)})",
        "_20 live Startup ATS Boards (BeyondMath, Neural Concept, Normal Computing, SimScale, Prime Intellect, Nebius, CoreWeave, Crusoe, Cohere, Baseten, Anyscale, Anthropic, Databricks, ElevenLabs, LangChain, Rigetti) + Ask HN Who Is Hiring (Remote EU/Worldwide only)._",
        *([_format_lead_bullet(o) for o in startup_leads] or ["- Run Wave 2 to scan all 20 startup ATS boards."]),
        "",
        f"## 3D. Global Remote & European Contract Job Boards ({len(board_leads)})",
        "_Direct apply postings from WeWorkRemotely, Jobscollider, RemoteOK, Jobicy, WorkingNomads, Remotive & Arbeitnow EU (Remote/Freelance only)._",
        *([_format_lead_bullet(o) for o in board_leads] or ["- Run Wave 3 to scan global & EU remote contract boards."]),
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

    email_delivery: dict[str, Any] = {"sent": False, "mode": "skipped"}
    if email_self:
        email_delivery = send_digest_to_owner(ops_dir, subject, report_text)

    try:
        pruned_n = int(((radar_res.get("pruned") or {}).get("total_pruned")) or 0)
        mx_n = int(((radar_res.get("contact_enrichment") or {}).get("mx_verified")) or 0)
        em_tag = " · emailed to inbox" if email_delivery.get("sent") else ""
        net_tag = " · NETWORK BLOCKED" if net_health.get("network_blocked") else ""
        periastra_os.append_agent_log(
            ops_dir,
            "thrice-daily-dispatch",
            "01-signal-radar",
            f"Wave {wave_num} dispatch: {len(raw_opps)} active gigs (+{new_deals} new, pruned {pruned_n}, +{mx_n} MX✓){em_tag}{net_tag}",
            status="waiting_for_you" if net_health.get("network_blocked") else "done",
        )
        periastra_os.build_dashboard(ops_dir)
    except Exception:
        pass

    return {
        "ok": True,
        "wave": "all" if wave_clean == "all" else wave_num,
        "slot": "All-Waves" if wave_clean == "all" else periastra_radars.WAVE_META[wave_num]["slot"],
        "date": date_s,
        "subject": subject,
        "digest_path": str(out_file),
        "latest_digest_path": str(dig_dir / "latest_digest.md"),
        "latest_subject_path": str(dig_dir / "latest_subject.txt"),
        "email_delivery": email_delivery,
        "radar": radar_res,
        "counts": {
            "total_live": len(raw_opps),
            "direct_client": len(direct_leads),
            "freelance": len(freelance_leads),
            "startup_contract": len(startup_leads),
            "remote_board": len(board_leads),
        },
        "report": report_text,
    }


def _markdown_to_simple_html(md_text: str) -> str:
    """Convert digest markdown bullets and [text](url) links into clean, clickable executive HTML."""
    import html as _html
    import re as _re

    def _inline(s: str) -> str:
        s = _html.escape(s)
        s = _re.sub(
            r"\[([^\]]+)\]\((https?://[^)\s]+|mailto:[^)\s]+)\)",
            r'<a href="\2" style="color:#b87e2e;text-decoration:none;font-weight:600">\1</a>',
            s,
        )
        s = _re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
        s = _re.sub(r"_([^_]+)_", r'<span style="color:#555">\1</span>', s)
        return s

    out = [
        '<div style="font-family:-apple-system,Segoe UI,Roboto,sans-serif;max-width:740px;margin:0 auto;color:#1a1c20;line-height:1.55;font-size:14px">'
    ]
    in_list = False
    for raw in md_text.splitlines():
        ln = raw.strip()
        if not ln:
            if in_list:
                out.append("</ul>")
                in_list = False
            continue
        if ln.startswith("# "):
            if in_list:
                out.append("</ul>")
                in_list = False
            out.append(f'<h2 style="margin:0 0 8px;color:#0e1015;border-bottom:2px solid #daad6b;padding-bottom:6px">{_inline(ln[2:])}</h2>')
        elif ln.startswith("## "):
            if in_list:
                out.append("</ul>")
                in_list = False
            out.append(f'<h3 style="margin:18px 0 8px;color:#144a37;font-size:15px">{_inline(ln[3:])}</h3>')
        elif ln.startswith("- "):
            if not in_list:
                out.append('<ul style="padding-left:18px;margin:4px 0 12px">')
                in_list = True
            out.append(f'<li style="margin-bottom:7px">{_inline(ln[2:])}</li>')
        else:
            if in_list:
                out.append("</ul>")
                in_list = False
            out.append(f'<p style="margin:4px 0 10px">{_inline(ln)}</p>')
    if in_list:
        out.append("</ul>")
    out.append("</div>")
    return "\n".join(out)


def send_digest_to_owner(ops_dir: pathlib.Path, subject: str, report_md: str) -> dict[str, Any]:
    """Email the executive dispatch strictly to Swapnil's own inbox via Gmail SMTP (NEVER external prospects)."""
    import smtplib
    from email.message import EmailMessage
    import periastra_gmail

    addr, app_pw = periastra_gmail.get_imap_credentials(ops_dir)
    if not periastra_gmail.is_valid_app_password(app_pw):
        return {
            "sent": False,
            "mode": "invalid_app_password" if app_pw else "no_app_password",
            "to": addr,
            "error": (
                f"Saved GMAIL_APP_PASSWORD is {len(app_pw)} chars (must be a 16-character alphanumeric Google App Password)."
                if app_pw
                else "GMAIL_APP_PASSWORD not set."
            ),
        }
    msg = EmailMessage()
    msg["From"] = f"Periastra Operations <{addr}>"
    msg["To"] = addr
    msg["Subject"] = subject.strip()
    msg.set_content(report_md)
    msg.add_alternative(_markdown_to_simple_html(report_md), subtype="html")
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=20) as smtp:
            smtp.login(addr, app_pw)
            smtp.send_message(msg)
        return {"sent": True, "mode": "gmail_smtp_self", "to": addr, "subject": subject.strip()}
    except Exception as exc:
        import periastra_notify

        return {"sent": False, "mode": "smtp_error", "to": addr, "error": periastra_notify.redact_secrets(exc)[:200]}


def _is_cloud_pipeline_active(ops_dir: pathlib.Path) -> bool:
    """Detect whether the 24/7 Cloud 6-Agent Pipeline is active so legacy local Windows waves do not triple-fire."""
    import json
    import urllib.request

    hb = ops_dir / "periastra-cloud-ops" / "ops" / "last_cloud_heartbeat.json"
    if hb.exists():
        try:
            data = json.loads(hb.read_text(encoding="utf-8"))
            if data.get("agents_ok") and data.get("completed_utc"):
                return True
        except Exception:
            pass
    sec_path = ops_dir / "secrets.json"
    if sec_path.exists():
        try:
            sec = json.loads(sec_path.read_text(encoding="utf-8"))
            wurl = str(sec.get("CLOUDFLARE_WORKER_URL") or "").strip().rstrip("/")
            if wurl.startswith("https://"):
                req = urllib.request.Request(f"{wurl}/health", headers={"User-Agent": "Periastra-DigestGuard/1.0"})
                with urllib.request.urlopen(req, timeout=6) as r:
                    if r.status == 200 and json.loads(r.read().decode("utf-8")).get("ok"):
                        return True
        except Exception:
            pass
    return False


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a thrice-daily 3-wave Periastra freelance & startup dispatch.")
    parser.add_argument("--ops-dir", type=pathlib.Path, default=ROOT / "ops")
    parser.add_argument("--wave", default="auto", choices=["auto", "1", "2", "3", "all", "none"], help="Which website wave to scan.")
    parser.add_argument("--no-radar", action="store_true", help="Skip live radar fetch and summarize existing pipeline.")
    parser.add_argument("--no-gmail", action="store_true", help="Skip live Gmail sync.")
    parser.add_argument("--full-sweep", action="store_true", help="Also execute all 42 free-LLM agents before reporting.")
    parser.add_argument("--email-self", action="store_true", help="Email this dispatch directly to Swapnil's own Gmail via SMTP.")
    parser.add_argument("--force", action="store_true", help="Run locally even when the 24/7 cloud 6-agent pipeline is active.")
    parser.add_argument("--print-subject", action="store_true", help="Print only the dynamic subject line.")
    args = parser.parse_args(argv)
    if args.email_self and not args.force and _is_cloud_pipeline_active(args.ops_dir):
        print("24/7 Cloud 6-Agent Pipeline is active — skipping duplicate local Windows wave (pass --force to run locally).")
        return 0
    res = generate_short_executive_digest(
        args.ops_dir,
        sync_gmail=not args.no_gmail,
        run_sweep=args.full_sweep,
        wave=args.wave,
        run_radar=not args.no_radar,
        email_self=args.email_self,
    )
    if args.print_subject:
        print(res["subject"])
    else:
        print(f"SUBJECT: {res['subject']}\n")
        if args.email_self:
            print(f"EMAIL_DELIVERY: {res.get('email_delivery')}\n")
        print(res["report"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
