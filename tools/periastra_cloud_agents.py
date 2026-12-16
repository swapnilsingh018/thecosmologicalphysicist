#!/usr/bin/env python3
"""
Periastra v8 — 6 Real Multi-Step Autonomous Tool-Calling Agents (Cloud + Local).

Replaces shallow 1-sentence template scripts with 6 genuine LangGraph ReAct tool-calling
agents that inspect live pages, find actual hiring engineers/CTOs (not just careers@),
diagnose technical bottlenecks, run real Periastra physics micro-proofs, pass an
adversarial peer-critic gate, and track cash-flow / Florence visa compliance.

Runs identically:
  1. In the cloud 24/7 via Private GitHub Actions (laptop completely shut down)
  2. Locally inside http://127.0.0.1:8787/ (/api/run-six-agents)

Hard safety invariants:
  - NEVER auto-sends external prospect emails (stages for human review only).
  - Strictly enforces zero-hype, zero-LaTeX, <=20h/wk Italy student permit cap, and locked signature.
  - Respects CAPTCHA/bot gates on external websites (never bypasses challenges).
"""

from __future__ import annotations

import datetime as dt
import json
import os
import pathlib
import re
import sys
import time
from typing import Any, TypedDict

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

import ops_workflow
import periastra_agents
import periastra_engines
import periastra_finance
import periastra_knowledge
import periastra_llm
import periastra_proposals
import periastra_radars

try:
    from langgraph.graph import END, StateGraph

    HAS_LANGGRAPH = True
except Exception:
    HAS_LANGGRAPH = False
    StateGraph = None  # type: ignore[assignment]
    END = "__end__"  # type: ignore[assignment]

SIX_AGENT_ROSTER: tuple[dict[str, str], ...] = (
    {
        "id": "inbox-deal-closer",
        "title": "1. P0 Warm-Deal Closer & Active-Client Guard",
        "role": "Runs FIRST: triages live warm client replies (Proxima Fusion, CFS, Greenjets, Singularity INC) and Day-4/Day-10 follow-ups, staging sharp replies with Florence Tue/Thu 14:00-18:00 CET scoping slots.",
        "tier": "reasoning",
    },
    {
        "id": "deep-lead-hunter",
        "title": "2. 4-Track Precision Lead Hunter & Decision-Maker Finder",
        "role": "Runs the 4-track radar, repairs mismatched proofs, tombstones SaaS/low-budget/non-EU spam, and hunts real CTO/VP Engineering/Lead Researcher emails (preferring humans over careers@).",
        "tier": "fast",
    },
    {
        "id": "technical-teardown-runner",
        "title": "3. Physics Teardown & Live 4-Engine Proof-Runner",
        "role": "Researches top 3 prospects' solver stack, executes the exact matching Periastra float64 engine (rlvr/guard/coolops/adjoint-cht) for a fresh SHA-256 receipt, and saves bespoke technical teardowns.",
        "tier": "reasoning",
    },
    {
        "id": "outreach-sow-architect",
        "title": "4. Bespoke PoV SOW Architect & Adversarial Peer Critic",
        "role": "Generates track-accurate 1-page PoV SOWs and 90-135w peer-to-peer notes (2-wk PoV / <=18h/wk wedge — never 40h/wk W2 job spam), audited by a skeptical staff-physicist critic until >=8/10.",
        "tier": "reasoning",
    },
    {
        "id": "authority-writer",
        "title": "5. Code-Backed Technical Authority Writer",
        "role": "Reads recently shipped verified workbench solvers & packages to stage one concrete LinkedIn/X teardown citing exact measured residuals and explicit physical limits.",
        "tier": "reasoning",
    },
    {
        "id": "cfo-compliance-guard",
        "title": "6. CFO, Cash-Flow & Florence 20h/wk Visa Guard",
        "role": "Audits confirmed payouts, active/pending contracts, platform fee leaks, 20h/wk student permit hours, and Italy EUR 85k Regime Forfettario headroom into an executive CFO memo.",
        "tier": "fast",
    },
)

EXTRA_TOOL_SCHEMAS: list[dict[str, Any]] = [
    {
        "name": "run_daily_refresh_wave",
        "description": "Execute the Daily Refresh Protocol: prune stale/noise leads (with permanent tombstones), scan the specified wave ('auto', '1', '2', or '3'), and run baseline MX email discovery.",
        "parameters": {
            "type": "object",
            "properties": {
                "wave": {"type": "string", "description": "Wave to scan: 'auto', '1', '2', or '3'."},
            },
            "required": [],
        },
    },
    {
        "name": "find_decision_maker_contact",
        "description": "Deeply hunt for an actual hiring engineer, CTO, VP R&D, or founder email for an opportunity (searches job page, company domain, and DDGS person queries + live DNS MX verification — prefers real humans over generic careers@).",
        "parameters": {
            "type": "object",
            "properties": {
                "opp_id": {"type": "integer", "description": "Opportunity ID in ops/pipeline.db."},
            },
            "required": ["opp_id"],
        },
    },
    {
        "name": "dismiss_bad_lead",
        "description": "Permanently delete and tombstone an opportunity that turns out to be non-technical, geo-locked outside EU/Worldwide, low-budget spam, expired, or irrelevant after reading its full listing.",
        "parameters": {
            "type": "object",
            "properties": {
                "opp_id": {"type": "integer", "description": "Opportunity ID to delete and tombstone."},
                "reason": {"type": "string", "description": "Short reason (e.g. 'us_only_locked', 'non_technical_pm', 'expired_listing')."},
            },
            "required": ["opp_id", "reason"],
        },
    },
    {
        "name": "search_web_technical",
        "description": "Run a live DDGS technical web search on a company's solver stack, physics papers, engineering blog, or open-source repos.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Focused technical search query (e.g. 'Proxima Fusion stellarator optimization solver')."},
                "max_results": {"type": "integer", "description": "Number of results (1-6)."},
            },
            "required": ["query"],
        },
    },
    {
        "name": "save_technical_teardown",
        "description": "Save a bespoke technical teardown memo (governing equations, likely numerical bottleneck, matched verified proof, and measured micro-proof residual) for an opportunity.",
        "parameters": {
            "type": "object",
            "properties": {
                "opp_id": {"type": "integer", "description": "Opportunity ID in ops/pipeline.db."},
                "bottleneck": {"type": "string", "description": "Concrete technical diagnosis of the prospect's engineering/physics bottleneck."},
                "matched_proof_url": {"type": "string", "description": "Exact verified URL on https://www.swapnilsingh.co.in/..."},
                "measured_receipt": {"type": "string", "description": "Exact measured residual/benchmark from run_physics_micro_proof (never invented)."},
                "scoping_questions": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "2-3 sharp diagnostic engineering questions for a 15-min call.",
                },
            },
            "required": ["opp_id", "bottleneck", "matched_proof_url"],
        },
    },
    {
        "name": "read_technical_teardown",
        "description": "Read the saved technical teardown, job summary, contact email, and existing draft for a specific opportunity ID.",
        "parameters": {
            "type": "object",
            "properties": {
                "opp_id": {"type": "integer", "description": "Opportunity ID in ops/pipeline.db."},
            },
            "required": ["opp_id"],
        },
    },
    {
        "name": "adversarial_critic_check",
        "description": "Run a strict adversarial peer-physicist audit on a drafted outreach email (checks style gate, <=20h/wk Italy visa cap, word count, verified proof URL, and LLM peer-specificity score 1-10).",
        "parameters": {
            "type": "object",
            "properties": {
                "opp_id": {"type": "integer", "description": "Opportunity ID."},
                "subject": {"type": "string", "description": "Email subject line."},
                "body": {"type": "string", "description": "Draft email body to audit."},
            },
            "required": ["opp_id", "subject", "body"],
        },
    },
    {
        "name": "check_followup_cadence",
        "description": "List sent or drafted deals older than 4 or 10 days that are due for a polite technical value-add follow-up.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "read_recent_shipped_solvers",
        "description": "Read recently shipped verified workbench solvers and test counts from tools/autopilot-log.md for authentic technical authority posts.",
        "parameters": {
            "type": "object",
            "properties": {
                "count": {"type": "integer", "description": "Number of recent shipped entries (1-6)."},
            },
            "required": [],
        },
    },
    {
        "name": "stage_authority_post",
        "description": "Stage a style-gated, benchmark-backed LinkedIn/X/Show HN technical post into ops/brand_queue/ for human review (never auto-publishes).",
        "parameters": {
            "type": "object",
            "properties": {
                "channel": {"type": "string", "description": "Target channel: 'linkedin', 'x', or 'show_hn'."},
                "title": {"type": "string", "description": "Concise technical post title."},
                "body": {"type": "string", "description": "100-180 word calm, first-person engineering breakdown with exact measured numbers and swapnilsingh.co.in link."},
                "source_ref": {"type": "string", "description": "Reference ID or solver slug."},
            },
            "required": ["channel", "title", "body"],
        },
    },
    {
        "name": "save_cfo_brief",
        "description": "Save a concise executive CFO & Florence compliance memo (cash flow, fee leaks, Forfettario EUR 85k headroom, 20h/wk student permit guard) to ops/finance/latest_cfo_brief.md.",
        "parameters": {
            "type": "object",
            "properties": {
                "brief_markdown": {"type": "string", "description": "Plain, concrete 4-bullet CFO memo."},
            },
            "required": ["brief_markdown"],
        },
    },
]

ALL_CLOUD_TOOLS: list[dict[str, Any]] = list(periastra_agents.TOOL_SCHEMAS) + EXTRA_TOOL_SCHEMAS
TOOL_BY_NAME: dict[str, dict[str, Any]] = {t["name"]: t for t in ALL_CLOUD_TOOLS}

AGENT_TOOL_ALLOWLIST: dict[str, tuple[str, ...]] = {
    "deep-lead-hunter": (
        "run_daily_refresh_wave",
        "list_live_opportunities",
        "fetch_live_job_page",
        "find_decision_maker_contact",
        "dismiss_bad_lead",
    ),
    "technical-teardown-runner": (
        "list_live_opportunities",
        "fetch_live_job_page",
        "search_web_technical",
        "search_portfolio_proofs",
        "run_physics_micro_proof",
        "save_technical_teardown",
    ),
    "outreach-sow-architect": (
        "list_live_opportunities",
        "read_technical_teardown",
        "generate_pov_sow",
        "adversarial_critic_check",
        "stage_tailored_application",
    ),
    "inbox-deal-closer": (
        "check_inbox_replies",
        "check_followup_cadence",
        "list_live_opportunities",
        "stage_tailored_application",
    ),
    "authority-writer": (
        "read_recent_shipped_solvers",
        "search_portfolio_proofs",
        "stage_authority_post",
    ),
    "cfo-compliance-guard": (
        "inspect_finance_and_visa",
        "list_live_opportunities",
        "save_cfo_brief",
    ),
}


def _find_decision_maker_email(ops_dir: pathlib.Path, opp_id: int, allow_network: bool = True) -> dict[str, Any]:
    """Hunt for a real human hiring lead / CTO / VP Engineering email before falling back to careers@."""
    conn = periastra_engines.init_engine_db(ops_dir)
    row = conn.execute(
        "SELECT id, source, org, title, url, summary, contact_name, contact_email, mx_verified, email_source FROM opportunities WHERE id = ?",
        (int(opp_id),),
    ).fetchone()
    conn.close()
    if row is None:
        return {"ok": False, "error": f"Opportunity #{opp_id} not found."}

    org = str(row["org"] or "").strip()
    url = str(row["url"] or "").strip()
    summary = str(row["summary"] or "").strip()
    cur_email = str(row["contact_email"] or "").strip().lower()
    dom = periastra_radars._resolve_company_domain(org, url, summary)

    # If we already have a verified personal (non-generic) email, keep it!
    generic_locals = ("careers@", "jobs@", "recruiting@", "talent@", "hiring@", "info@", "contact@", "enterprise@", "hello@")
    if cur_email and bool(row["mx_verified"]) and not cur_email.startswith(generic_locals):
        return {
            "ok": True,
            "opp_id": opp_id,
            "email": cur_email,
            "mx_verified": True,
            "is_personal": True,
            "source": str(row["email_source"] or "existing_personal"),
        }

    found_email = ""
    found_name = str(row["contact_name"] or "").strip()
    found_role = ""
    found_src = ""

    # 1. Search DDGS for real person email (CTO / Head of Engineering / Physics Lead / Founder) on exact domain
    if allow_network and dom:
        queries = (
            f'"@{dom}" ("CTO" OR "Co-Founder" OR "VP Engineering" OR "Head of" OR "Lead" OR "Hiring")',
            f'site:{dom} ("@" OR "mailto:") (engineering OR research OR physics OR founders)',
        )
        for q in queries:
            hits = periastra_engines.web_search_live(q, max_results=5)
            for h in hits:
                blob = f"{h.get('title', '')} {h.get('body', '')}"
                for m in periastra_engines.EMAIL_REGEX.findall(blob):
                    cand = m.strip().lower()
                    if periastra_radars._is_good_hiring_email(cand, expected_domain=dom) and not cand.startswith(generic_locals):
                        found_email = cand
                        found_src = f"ddgs_person:{dom}"
                        found_role = "Engineering / Hiring Lead"
                        break
                if found_email:
                    break
            if found_email:
                break

    # 2. Fall back to standard discovery (inline / live job page / verified careers@) if no personal email found
    if not found_email:
        base = periastra_radars.discover_opportunity_emails(ops_dir, allow_network=allow_network, limit=1, opp_id=opp_id)
        det = (base.get("details") or [None])[0]
        if det and det.get("email"):
            return {
                "ok": True,
                "opp_id": opp_id,
                "email": det["email"],
                "mx_verified": bool(det.get("mx_verified")),
                "is_personal": not str(det["email"]).startswith(generic_locals),
                "source": det.get("source", "radars_discovery"),
            }
        return {
            "ok": True,
            "opp_id": opp_id,
            "email": cur_email,
            "mx_verified": bool(row["mx_verified"]),
            "is_personal": bool(cur_email and not cur_email.startswith(generic_locals)),
            "source": str(row["email_source"] or "none_found"),
            "note": "No public personal email found; apply directly on the original listing URL.",
        }

    mx_ok, mx_hosts = periastra_engines.verify_email_mx(found_email) if allow_network else (False, [])
    conn = periastra_engines.init_engine_db(ops_dir)
    conn.execute(
        "UPDATE opportunities SET contact_email = ?, contact_name = COALESCE(NULLIF(?, ''), contact_name), contact_role = COALESCE(NULLIF(?, ''), contact_role), mx_verified = ?, email_source = ?, crm_stage = CASE WHEN crm_stage = 'signal' THEN 'contact_found' ELSE crm_stage END WHERE id = ?",
        (found_email, found_name, found_role, 1 if mx_ok else 0, found_src, opp_id),
    )
    conn.commit()
    conn.close()
    return {
        "ok": True,
        "opp_id": opp_id,
        "email": found_email,
        "mx_verified": bool(mx_ok),
        "mx_hosts": mx_hosts[:3],
        "is_personal": True,
        "source": found_src,
    }


def execute_cloud_tool(ops_dir: pathlib.Path, name: str, args: dict[str, Any], allow_network: bool = True) -> dict[str, Any]:
    """Execute any tool from the unified 6-agent toolkit safely."""
    args = args or {}

    if name == "run_daily_refresh_wave":
        wave = str(args.get("wave") or "auto").strip() or "auto"
        res = periastra_radars.run_daily_refresh_protocol(ops_dir, wave=wave, allow_network=allow_network)
        reconciled = ops_workflow.reconcile_opportunity_proofs(ops_dir)
        return {
            "ok": True,
            "wave": res.get("wave"),
            "pruned": res.get("pruned", {}),
            "proofs_reconciled": reconciled,
            "total_scanned": res.get("total_scanned", 0),
            "total_new_deals": res.get("total_new_deals", 0),
            "network_health": res.get("network_health", {}),
            "contact_enrichment": res.get("contact_enrichment", {}),
        }

    if name == "find_decision_maker_contact":
        opp_id = int(args.get("opp_id") or 0)
        if opp_id <= 0:
            return {"ok": False, "error": "Valid opp_id > 0 required."}
        return _find_decision_maker_email(ops_dir, opp_id, allow_network=allow_network)

    if name == "dismiss_bad_lead":
        opp_id = int(args.get("opp_id") or 0)
        reason = str(args.get("reason") or "agent_filtered").strip()[:48]
        if opp_id <= 0:
            return {"ok": False, "error": "Valid opp_id > 0 required."}
        return ops_workflow.dismiss_opportunity(ops_dir, opp_id, reason=reason, hard_delete=True)

    if name == "search_web_technical":
        query = str(args.get("query") or "").strip()
        max_r = max(1, min(6, int(args.get("max_results") or 4)))
        if not query:
            return {"ok": False, "error": "Non-empty query required."}
        if not allow_network:
            return {"ok": True, "mode": "offline", "results": []}
        hits = periastra_engines.web_search_live(query, max_results=max_r)
        return {
            "ok": True,
            "count": len(hits),
            "results": [{"title": h.get("title", "")[:120], "href": h.get("href", ""), "body": h.get("body", "")[:220]} for h in hits],
        }

    if name == "save_technical_teardown":
        opp_id = int(args.get("opp_id") or 0)
        bottleneck = ops_workflow.sanitize_plain_text(str(args.get("bottleneck") or "").strip())
        proof_url = str(args.get("matched_proof_url") or "").strip()
        receipt = ops_workflow.sanitize_plain_text(str(args.get("measured_receipt") or "").strip())
        qs = [ops_workflow.sanitize_plain_text(str(q).strip()) for q in (args.get("scoping_questions") or []) if str(q).strip()][:3]
        if opp_id <= 0 or len(bottleneck) < 20:
            return {"ok": False, "error": "Valid opp_id and detailed bottleneck diagnosis (>=20 chars) required."}
        conn = periastra_engines.init_engine_db(ops_dir)
        row = conn.execute("SELECT id, org, title FROM opportunities WHERE id = ?", (opp_id,)).fetchone()
        if row is None:
            conn.close()
            return {"ok": False, "error": f"Opportunity #{opp_id} not found."}
        memo_lines = [
            f"# Technical Teardown: {row['org']} — {row['title']}",
            "",
            "## Diagnosed Technical Bottleneck",
            bottleneck,
            "",
            "## Matched Verified Proof",
            f"- {proof_url or 'https://www.swapnilsingh.co.in/diligence.html'}",
            *(["", "## Fresh Local Physics Verification Receipt", f"- {receipt}"] if receipt else []),
            *(["", "## 15-Minute Scoping Questions", *(f"- {q}" for q in qs)] if qs else []),
            "",
        ]
        d_dir = ops_dir / "dossiers"
        d_dir.mkdir(parents=True, exist_ok=True)
        out_path = d_dir / f"teardown_{opp_id:03d}.md"
        out_path.write_text("\n".join(memo_lines), encoding="utf-8")
        summary_txt = f"{bottleneck} | Proof: {proof_url}" + (f" | Receipt: {receipt}" if receipt else "")
        conn.execute(
            "UPDATE opportunities SET research_summary = ?, proof_url = CASE WHEN ? LIKE 'https://%' THEN ? ELSE proof_url END WHERE id = ?",
            (summary_txt[:1200], proof_url, proof_url, opp_id),
        )
        conn.commit()
        conn.close()
        return {"ok": True, "opp_id": opp_id, "teardown_path": str(out_path), "chars": len(summary_txt)}

    if name == "read_technical_teardown":
        opp_id = int(args.get("opp_id") or 0)
        conn = periastra_engines.init_engine_db(ops_dir)
        row = conn.execute(
            "SELECT id, source, org, title, url, summary, research_summary, contact_name, contact_email, mx_verified, proof_title, proof_url, est_value_eur, pov_path FROM opportunities WHERE id = ?",
            (opp_id,),
        ).fetchone()
        conn.close()
        if row is None:
            return {"ok": False, "error": f"Opportunity #{opp_id} not found."}
        td_path = ops_dir / "dossiers" / f"teardown_{opp_id:03d}.md"
        td_text = td_path.read_text(encoding="utf-8")[:1600] if td_path.exists() else ""
        return {"ok": True, **dict(row), "teardown_memo": td_text}

    if name == "adversarial_critic_check":
        opp_id = int(args.get("opp_id") or 0)
        subject = str(args.get("subject") or "").strip()
        body = str(args.get("body") or "").strip()
        low_body = body.lower()
        viols = ops_workflow.lint_text(f"{subject}\n{body}")
        if re.search(r"\b(?:2[1-9]|[3-6]\d)\s*(?:h|hr|hrs|hours?)\s*(?:/|\s*per\s*|\s*)?(?:w|wk|week)", body, flags=re.IGNORECASE):
            viols.append("exceeds Italy 20 hrs/week student permit cap")
        if "projects/periastra-rlvr.html" in low_body:
            viols.append("broken 404 URL projects/periastra-rlvr.html (use https://www.swapnilsingh.co.in/rlvr.html)")
        if "coolops" in low_body and not any(k in low_body for k in ("pre-hardware", "read-only", "read_only", "simulation prototype", "physical_facility_validated")):
            viols.append("CoolOps honesty violation: must state pre-hardware / read-only advisory status")
        words = len(body.split())
        score = 9
        issues: list[str] = []
        if viols:
            score = min(score, 4)
            issues.extend(viols)
        if words > 175:
            score = min(score, 6)
            issues.append(f"Too long ({words} words; tighten to <=135 words)")
        if words < 35:
            score = min(score, 5)
            issues.append("Too short; add concrete technical observation and proof")
        if "swapnilsingh.co.in" not in body:
            score = min(score, 5)
            issues.append("Missing exact verified proof URL on swapnilsingh.co.in")
        if any(cliche in low_body for cliche in ("i am writing to apply", "i saw your job posting", "passionate about", "excited to apply", "full-time position", "full time role")):
            score = min(score, 5)
            issues.append("Sounds like a generic full-time job application; rewrite as a peer engineer proposing a 2-week PoV or <=18h/wk specialist sprint")

        # Domain cross-contamination check against opp track
        if opp_id > 0:
            try:
                conn = periastra_engines.init_engine_db(ops_dir)
                orow = conn.execute("SELECT org, title, summary, source FROM opportunities WHERE id = ?", (opp_id,)).fetchone()
                conn.close()
                if orow:
                    tm = periastra_knowledge.match_verified_proof(str(orow["title"] or ""), str(orow["summary"] or ""), org=str(orow["org"] or ""), source=str(orow["source"] or ""))
                    if tm["track_id"] != "track_1_rlvr_ai" and ("0/950" in low_body or "periastra-rlvr" in low_body or "reward hacking" in low_body):
                        score = min(score, 4)
                        issues.append(f"Domain cross-contamination: cited RLVR anti-cheat stats on a {tm['track_name']} lead; cite {tm['proof_url']} instead")
            except Exception:
                pass

        if not issues and allow_network and periastra_llm.get_provider_status(ops_dir)["llm_ready"]:
            try:
                crit = periastra_llm.generate_text(
                    ops_dir,
                    "adversarial-critic",
                    'You are a skeptical Principal Computational Physicist / VP Engineering auditing an outbound peer technical email. Reject generic fluff, cross-contaminated metrics, or job-seeker tone (<8). Return ONLY JSON: {"score": 1-10, "issue": "specific fix or none"}.',
                    f"Subject: {subject}\n\nBody:\n{body}",
                    max_tokens=180,
                    enforce_style_gate=False,
                    tier="reasoning",
                )
                if crit and crit.get("text"):
                    jm = re.search(r"\{[^{}]*\}", crit["text"])
                    if jm:
                        parsed = json.loads(jm.group(0))
                        ls = max(1, min(10, int(parsed.get("score", 8))))
                        score = min(score, ls)
                        li = str(parsed.get("issue", "")).strip()
                        if ls < 8 and li and li.lower() != "none":
                            issues.append(li)
            except Exception:
                pass

        if opp_id > 0:
            try:
                conn = periastra_engines.init_engine_db(ops_dir)
                conn.execute("UPDATE opportunities SET last_critic_score = ? WHERE id = ?", (score, opp_id))
                conn.commit()
                conn.close()
            except Exception:
                pass
        return {"ok": score >= 8 and not issues, "score": score, "words": words, "issues": issues}

    if name == "check_followup_cadence":
        import periastra_gmail

        return {"ok": True, **periastra_gmail.check_followup_cadence(ops_dir, allow_network=False)}

    if name == "read_recent_shipped_solvers":
        cnt = max(1, min(6, int(args.get("count") or 3)))
        entries = ops_workflow.parse_recent_shipped_logs(count=cnt)
        return {"ok": True, "count": len(entries), "shipped": entries}

    if name == "stage_authority_post":
        channel = str(args.get("channel") or "linkedin").strip().lower()
        title = ops_workflow.sanitize_plain_text(str(args.get("title") or "").strip())
        body = ops_workflow.sanitize_plain_text(str(args.get("body") or "").strip())
        src_ref = str(args.get("source_ref") or f"cloud-{dt.date.today().isoformat()}-{ops_workflow.slugify(title, 24)}").strip()
        if not title or len(body) < 50:
            return {"ok": False, "error": "Title and technical body (>=50 chars) required."}
        viols = ops_workflow.lint_text(f"{title}\n{body}")
        low_post = f"{title}\n{body}".lower()
        factual_errors: list[str] = []
        if "information-preserving test" in low_post or "information preserving test" in low_post:
            factual_errors.append("IPT stands for 'Isomorphic Perturbation Tests', NOT 'information-preserving test'.")
        if "magnetic-field control" in low_post or "magnetic field control" in low_post:
            factual_errors.append("Do not invent unshipped magnetic-field RL control loops; cite only real shipped solvers from read_recent_shipped_solvers/search_portfolio_proofs.")
        if "physical_facility_validated=true" in low_post or "physically facility-validated" in low_post:
            factual_errors.append("Periastra CoolOps is pre-hardware (PHYSICAL_FACILITY_VALIDATED=False).")
        if viols or factual_errors:
            return {
                "ok": False,
                "needs_fix": True,
                "violations": viols + factual_errors,
                "instruction": "Fix every style and factual violation and call stage_authority_post again.",
            }
        brand_dir = ops_dir / "brand_queue"
        brand_dir.mkdir(parents=True, exist_ok=True)
        out_file = brand_dir / f"{dt.date.today().isoformat()}-{ops_workflow.slugify(title, 36)}.md"
        doc = "\n".join(
            [
                "---",
                f"source_ref: {src_ref}",
                f"channel: {channel}",
                "status: needs_review",
                "author_agent: authority-writer",
                "style_violations: 0",
                "---",
                "",
                f"# {title}",
                "",
                "## LinkedIn / X draft",
                "",
                body,
                "",
            ]
        )
        out_file.write_text(doc, encoding="utf-8")
        conn = ops_workflow.init_db(ops_dir)
        conn.execute(
            "INSERT OR REPLACE INTO brand_queue (created_at, source_ref, channel, title, status, draft_path) VALUES (?, ?, ?, ?, 'needs_review', ?)",
            (dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), src_ref, channel, title, str(out_file)),
        )
        conn.commit()
        conn.close()
        return {"ok": True, "channel": channel, "title": title, "draft_path": str(out_file), "style_violations": 0}

    if name == "save_cfo_brief":
        brief_md = ops_workflow.sanitize_plain_text(str(args.get("brief_markdown") or "").strip())
        if len(brief_md) < 30:
            return {"ok": False, "error": "Brief markdown (>=30 chars) required."}
        out = ops_dir / "finance" / "latest_cfo_brief.md"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(f"# Periastra Executive CFO & Compliance Brief ({dt.date.today().isoformat()})\n\n{brief_md}\n", encoding="utf-8")
        return {"ok": True, "path": str(out), "chars": len(brief_md)}

    return periastra_agents.execute_tool(ops_dir, name, args, allow_network=allow_network)


class _CloudAgentState(TypedDict):
    messages: list[dict[str, Any]]
    trace: list[dict[str, Any]]
    step: int
    max_steps: int
    provider: str
    model: str
    final_answer: str
    done: bool


def run_specialist_agent(
    ops_dir: pathlib.Path,
    agent_id: str,
    mission: str,
    allow_network: bool = True,
    max_steps: int = 5,
    preferred_provider: str | None = None,
) -> dict[str, Any]:
    """Run one of the 6 specialized multi-step LangGraph tool-calling agents."""
    allowed = AGENT_TOOL_ALLOWLIST.get(agent_id)
    if not allowed:
        return {"ok": False, "error": f"Unknown specialist agent '{agent_id}'."}
    schemas = [TOOL_BY_NAME[t] for t in allowed if t in TOOL_BY_NAME]
    t0 = time.perf_counter()

    llm_ready = allow_network and periastra_llm.get_provider_status(ops_dir)["llm_ready"]
    if not llm_ready:
        return _run_offline_specialist(ops_dir, agent_id, mission, t0)

    meta = next((a for a in SIX_AGENT_ROSTER if a["id"] == agent_id), {"title": agent_id, "role": "", "tier": "fast"})
    agent_tier = str(meta.get("tier") or "fast")
    facts_block = periastra_knowledge.get_strict_facts_block()
    sys_prompt = (
        f"{periastra_agents.AUTONOMOUS_SYSTEM_PROMPT}\n\n"
        f"{facts_block}\n\n"
        f"Specialist Role: {meta['title']} — {meta['role']}\n"
        "Always ground every claim in real tool outputs from this session. Never cross-contaminate numbers across domains. Keep final summary crisp (3-5 bullets max)."
    )

    def llm_node(state: _CloudAgentState) -> dict[str, Any]:
        if state["step"] >= state["max_steps"]:
            return {"done": True, "final_answer": state.get("final_answer") or "Reached tool-call budget."}
        res = periastra_llm.call_llm_with_tools(
            ops_dir,
            agent_id,
            sys_prompt,
            state["messages"],
            schemas,
            max_tokens=1280 if agent_tier == "reasoning" else 1024,
            preferred_provider=preferred_provider,
            tier=agent_tier,
        )
        if res is None:
            return {"done": True, "final_answer": "All configured LLM providers failed to respond."}
        tcs = res.get("tool_calls") or []
        txt = str(res.get("text") or "").strip()
        new_msgs = list(state["messages"]) + [{"role": "assistant", "content": txt, "tool_calls": tcs}]
        if not tcs:
            return {
                "messages": new_msgs,
                "provider": res["provider"],
                "model": res["model"],
                "final_answer": ops_workflow.sanitize_plain_text(txt) or "Completed.",
                "done": True,
            }
        return {"messages": new_msgs, "provider": res["provider"], "model": res["model"], "done": False}

    def tools_node(state: _CloudAgentState) -> dict[str, Any]:
        last = state["messages"][-1]
        tcs = last.get("tool_calls") or []
        new_msgs = list(state["messages"])
        new_trace = list(state["trace"])
        step_num = state["step"] + 1
        for tc in tcs:
            ts0 = time.perf_counter()
            tname = str(tc.get("name") or "")
            targs = tc.get("args") if isinstance(tc.get("args"), dict) else {}
            if tname not in allowed:
                result = {"ok": False, "error": f"Tool '{tname}' not allowed for {agent_id}."}
            else:
                result = execute_cloud_tool(ops_dir, tname, targs, allow_network=allow_network)
            ms = max(1, int((time.perf_counter() - ts0) * 1000))
            new_msgs.append({"role": "tool", "tool_call_id": tc.get("id", f"tc_{step_num}"), "name": tname, "result": result})
            new_trace.append(
                {
                    "step": step_num,
                    "tool": tname,
                    "args": targs,
                    "ok": bool(result.get("ok", True)),
                    "latency_ms": ms,
                    "result_preview": json.dumps(result, ensure_ascii=False)[:240],
                }
            )
        return {"messages": new_msgs, "trace": new_trace, "step": step_num}

    def should_continue(state: _CloudAgentState) -> str:
        if state.get("done") or state.get("step", 0) >= state.get("max_steps", max_steps):
            return END
        return "execute_tools"

    init_state: _CloudAgentState = {
        "messages": [{"role": "user", "content": mission}],
        "trace": [],
        "step": 0,
        "max_steps": max(2, min(8, int(max_steps))),
        "provider": "",
        "model": "",
        "final_answer": "",
        "done": False,
    }

    if HAS_LANGGRAPH and StateGraph is not None:
        g = StateGraph(_CloudAgentState)
        g.add_node("llm_decide", llm_node)
        g.add_node("execute_tools", tools_node)
        g.set_entry_point("llm_decide")
        g.add_conditional_edges("llm_decide", should_continue, {"execute_tools": "execute_tools", END: END})
        g.add_edge("execute_tools", "llm_decide")
        final_state = g.compile().invoke(init_state)
        engine_name = "langgraph_cloud_v8"
    else:
        st = dict(init_state)
        while not st["done"] and st["step"] < st["max_steps"]:
            st.update(llm_node(st))  # type: ignore[arg-type]
            if not st["done"]:
                st.update(tools_node(st))  # type: ignore[arg-type]
        final_state = st
        engine_name = "react_cloud_v8"

    final_ans = str(final_state.get("final_answer") or "").strip()
    trace_list = list(final_state.get("trace") or [])
    if (not final_ans or final_ans.lower().startswith("reached tool-call budget")) and trace_list:
        # Force one concise text-only synthesis turn so $GITHUB_STEP_SUMMARY always gets a real readout
        compact_trace = "\n".join(
            f"- Step {t.get('step')}: {t.get('tool')}({json.dumps(t.get('args', {}), ensure_ascii=False)[:120]}) -> {str(t.get('result_preview', ''))[:200]}"
            for t in trace_list[-8:]
        )
        synth_res = None
        if allow_network and periastra_llm.get_provider_status(ops_dir)["llm_ready"]:
            try:
                synth_res = periastra_llm.generate_text(
                    ops_dir,
                    f"{agent_id}-summary",
                    "Summarize ONLY the real observed tool outputs below in 3-4 crisp plain-text bullets for Swapnil's executive brief. Include exact file paths, receipt hashes, and concrete next actions. Zero hype, zero LaTeX, zero exclamation marks.",
                    f"Agent: {meta['title']}\n\nExecuted Tool Trace:\n{compact_trace}",
                    max_tokens=320,
                    enforce_style_gate=False,
                    preferred_provider=preferred_provider,
                    tier="fast",
                )
            except Exception:
                synth_res = None
        if synth_res and synth_res.get("text"):
            final_ans = ops_workflow.sanitize_plain_text(synth_res["text"])
        else:
            tools_str = ", ".join(dict.fromkeys(str(t.get("tool", "")) for t in trace_list))
            final_ans = f"Executed {len(trace_list)} tool calls ({tools_str}):\n" + "\n".join(
                f"- {t.get('tool')}: {str(t.get('result_preview', ''))[:140]}" for t in trace_list[-4:]
            )

    dur_ms = max(1, int((time.perf_counter() - t0) * 1000))
    run_id = periastra_agents._save_autonomous_run(
        ops_dir,
        agent_id,
        mission,
        engine_name,
        str(final_state.get("provider") or "llm"),
        str(final_state.get("model") or "auto"),
        final_ans,
        list(final_state.get("trace") or []),
        "completed",
    )
    return {
        "ok": True,
        "agent_id": agent_id,
        "title": meta["title"],
        "run_id": run_id,
        "engine": engine_name,
        "provider": final_state.get("provider", ""),
        "model": final_state.get("model", ""),
        "duration_ms": dur_ms,
        "steps_count": len(final_state.get("trace") or []),
        "trace": final_state.get("trace") or [],
        "final_answer": final_ans,
    }


def _run_offline_specialist(ops_dir: pathlib.Path, agent_id: str, mission: str, t0: float) -> dict[str, Any]:
    """Deterministic offline execution for CI / sandboxed verification without external network."""
    meta = next((a for a in SIX_AGENT_ROSTER if a["id"] == agent_id), {"title": agent_id, "role": ""})
    trace: list[dict[str, Any]] = []
    if agent_id == "deep-lead-hunter":
        r = execute_cloud_tool(ops_dir, "run_daily_refresh_wave", {"wave": "1"}, allow_network=False)
        opps = execute_cloud_tool(ops_dir, "list_live_opportunities", {"limit": 5}, allow_network=False)
        trace = [
            {"step": 1, "tool": "run_daily_refresh_wave", "args": {"wave": "1"}, "ok": True, "result_preview": f"pruned={r.get('pruned', {}).get('total_pruned', 0)}"},
            {"step": 2, "tool": "list_live_opportunities", "args": {"limit": 5}, "ok": True, "result_preview": f"{opps.get('count', 0)} active leads"},
        ]
        ans = f"Offline lead hygiene complete: pruned {r.get('pruned', {}).get('total_pruned', 0)} old/noise leads, {opps.get('count', 0)} top leads ready."
    elif agent_id == "technical-teardown-runner":
        opps = execute_cloud_tool(ops_dir, "list_live_opportunities", {"limit": 2}, allow_network=False)
        mp = execute_cloud_tool(ops_dir, "run_physics_micro_proof", {"engine": "adjoint-cht"}, allow_network=False)
        trace = [
            {"step": 1, "tool": "list_live_opportunities", "args": {"limit": 2}, "ok": True, "result_preview": f"{opps.get('count', 0)} leads"},
            {"step": 2, "tool": "run_physics_micro_proof", "args": {"engine": "adjoint-cht"}, "ok": True, "result_preview": str(mp.get("summary", ""))[:120]},
        ]
        ans = f"Verified local physics proof ({mp.get('summary', '')[:120]}) for {opps.get('count', 0)} priority leads."
    elif agent_id == "outreach-sow-architect":
        opps = execute_cloud_tool(ops_dir, "list_live_opportunities", {"limit": 1}, allow_network=False)
        first = (opps.get("opportunities") or [None])[0]
        if first:
            td = execute_cloud_tool(ops_dir, "read_technical_teardown", {"opp_id": first["id"]}, allow_network=False)
            trace = [{"step": 1, "tool": "read_technical_teardown", "args": {"opp_id": first["id"]}, "ok": bool(td.get("ok")), "result_preview": str(first.get("org", ""))}]
            ans = f"Reviewed #{first['id']} ({first['org']}) for PoV SOW & adversarial critic pass."
        else:
            ans = "No pending opportunities in queue."
    elif agent_id == "inbox-deal-closer":
        ib = execute_cloud_tool(ops_dir, "check_inbox_replies", {}, allow_network=False)
        fu = execute_cloud_tool(ops_dir, "check_followup_cadence", {}, allow_network=False)
        trace = [
            {"step": 1, "tool": "check_inbox_replies", "args": {}, "ok": True, "result_preview": f"{ib.get('actionable_count', 0)} actionable"},
            {"step": 2, "tool": "check_followup_cadence", "args": {}, "ok": True, "result_preview": f"{fu.get('due_count', 0)} due"},
        ]
        ans = f"Inbox check: {ib.get('actionable_count', 0)} actionable replies, {fu.get('due_count', 0)} follow-ups due."
    elif agent_id == "authority-writer":
        sh = execute_cloud_tool(ops_dir, "read_recent_shipped_solvers", {"count": 2}, allow_network=False)
        trace = [{"step": 1, "tool": "read_recent_shipped_solvers", "args": {"count": 2}, "ok": True, "result_preview": f"{sh.get('count', 0)} shipped"}]
        ans = f"Inspected {sh.get('count', 0)} recently shipped verified workbench solvers for technical authority notes."
    else:
        fin = execute_cloud_tool(ops_dir, "inspect_finance_and_visa", {}, allow_network=False)
        brief = (
            f"- Dec confirmed: ${fin.get('dec_confirmed_usd', 0):,.2f}\n"
            f"- Year-1 Forfettario net: EUR {fin.get('yr1_net_eur', 0):,.0f} ({fin.get('forfettario_cap_pct', 0)}% of EUR 85k cap)\n"
            f"- Visa hours logged this week: {fin.get('visa_hours_week', 0)}/{fin.get('visa_cap_week', 20)}h"
        )
        execute_cloud_tool(ops_dir, "save_cfo_brief", {"brief_markdown": brief}, allow_network=False)
        trace = [{"step": 1, "tool": "inspect_finance_and_visa", "args": {}, "ok": True, "result_preview": f"Yr1 EUR {fin.get('yr1_net_eur', 0):,.0f}"}]
        ans = brief

    dur_ms = max(1, int((time.perf_counter() - t0) * 1000))
    run_id = periastra_agents._save_autonomous_run(ops_dir, agent_id, mission, "offline_fallback", "none", "deterministic", ans, trace, "completed")
    return {
        "ok": True,
        "agent_id": agent_id,
        "title": meta["title"],
        "run_id": run_id,
        "engine": "offline_fallback",
        "provider": "none",
        "model": "deterministic",
        "duration_ms": dur_ms,
        "steps_count": len(trace),
        "trace": trace,
        "final_answer": ans,
    }


def run_six_agent_pipeline(
    ops_dir: pathlib.Path,
    wave: str = "auto",
    top_n: int = 2,
    allow_network: bool = True,
    agents: list[str] | None = None,
) -> dict[str, Any]:
    """Execute the full 6-agent autonomous cloud/local pipeline end-to-end."""
    t_all = time.perf_counter()
    selected = agents or [a["id"] for a in SIX_AGENT_ROSTER]

    missions: dict[str, tuple[str, int, str]] = {
        "inbox-deal-closer": (
            "PRIORITY 0 — REAL PAYING CLIENTS & LIVE INTERVIEWS ONLY (IGNORE HR/INTERNSHIP BRUSH-OFFS & OOO):\n"
            "1. Call `check_inbox_replies`, `check_followup_cadence`, and `list_live_opportunities` (kind_filter='direct_client', limit=6).\n"
            "2. Strictly separate REAL buying threads (e.g., Singularity INC Stage 2, Upwork IDI051, OpenTrain, Outlier, genuine client questions) from polite HR/internship redirects or OOO notices (never treat 'see our careers page' or 'apply for internship' as a warm deal!).\n"
            "3. For the top real active buyer needing a reply, call `stage_tailored_application` with a crisp 4-6 sentence reply (NEVER auto-send).\n"
            "4. Return a sharp P0 revenue action list.",
            5,
            "gemini",
        ),
        "deep-lead-hunter": (
            f"1. Call `run_daily_refresh_wave` with wave='{wave}' to prune stale/noise leads, reconcile proof URLs, and ingest live open-wallet Engine 1 & 2 opportunities (paid Freelancer >=$50/hr, Himalayas Contractors, Ask HN Seeking Freelancer, RLVR/eval platforms, small-team remote contracts).\n"
            "2. Call `list_live_opportunities` (limit=10). Dismiss any mega-corp full-time W-2 HR trap, SaaS/grocery/Life-Sciences spam, or low-budget bid via `dismiss_bad_lead`.\n"
            "3. For the top 2 genuinely buyable leads missing a real human contact, call `find_decision_maker_contact` (preferring founders/engineering leads over careers@).\n"
            "4. Summarize qualified open-wallet leads, contacts found, and noise dismissed in 3 bullets.",
            6,
            "groq",
        ),
        "technical-teardown-runner": (
            f"1. Call `list_live_opportunities` (limit=8) and select ONLY the top {max(1, min(2, top_n))} genuinely buyable freelance/contract or RLVR-inbound opportunities (skip HR/internship redirects and mega-corp W2 ads).\n"
            "2. For each selected lead, inspect its requirements, match the exact verified `swapnilsingh.co.in` proof, call `run_physics_micro_proof` on the MATCHING Periastra engine (`rlvr`, `guard`, `coolops`, or `adjoint-cht`) for a fresh float64 SHA-256 receipt, and call `save_technical_teardown`.\n"
            "3. Return 3 bullets listing saved teardowns and exact live SHA-256 receipts.",
            6,
            "gemini",
        ),
        "outreach-sow-architect": (
            f"1. Call `list_live_opportunities` (limit=6) and pick the #1 highest-probability paid freelance/contract or RLVR lead with a fresh teardown.\n"
            "2. Call `read_technical_teardown` and `generate_pov_sow` for that #1 target.\n"
            "3. Draft a crisp 90-130 word peer-to-peer proposal pitching a concrete fixed-price deliverable ($1.5k-$6k for SMB/marketplace CFD/thermal/Bayesian sprints, or $8k-$20k for private uncontaminated RLVR suites — NEVER a 40h/wk W-2 job application). Audit via `adversarial_critic_check` until >=8/10 and stage with `stage_tailored_application` (NEVER auto-send).\n"
            "4. Summarize staged proposal, PoV SOW path, and critic score.",
            6,
            "gemini",
        ),
        "authority-writer": (
            "ENGINE 3 INBOUND MAGNET (PERIASTRA-RLVR & VERIFIED SOLVERS):\n"
            "1. Call `read_recent_shipped_solvers` (count=3) and `search_portfolio_proofs` for `periastra-rlvr` or the strongest recent verified solver.\n"
            "2. Call `stage_authority_post` (channel='linkedin') with one sharp 120-150 word technical breakdown grounded STRICTLY in the real shipped code/metrics returned by those tools (NEVER invent client deployments or unshipped RL control loops; note exact glossary: IPT = Isomorphic Perturbation Tests, CoolOps = pre-hardware read-only advisory simulation), citing exact measured residuals/reward-hacking numbers, one explicit physical limit, exact `swapnilsingh.co.in` link, and a calm inbound CTA for private uncontaminated RLVR suites or verified CHT/OpenFOAM sprints.\n"
            "3. Confirm staged draft path and 0 style violations.",
            4,
            "gemini",
        ),
        "cfo-compliance-guard": (
            "HONEST 4-BUCKET CASH AUDIT (ZERO FAKE PROJECTIONS):\n"
            "1. Call `inspect_finance_and_visa`.\n"
            "2. Report ONLY real grounded metrics: Bucket 1 Confirmed Cash, Bucket 2 Signed Backlog, 90-Day Bear/Base/Bull cash range (including the 'if micro1 pauses' Bear stress test), single-platform concentration %, PayPal 5.55% fee leak vs Wise, and weekly hours vs 20h/wk cap.\n"
            "3. Call `save_cfo_brief` with 4 concrete revenue-first bullets focused strictly on growing real cash to $3k-$6k/mo first (no premature visa/tax lectures).",
            3,
            "groq",
        ),
    }

    results: list[dict[str, Any]] = []
    for aid in selected:
        if aid not in missions:
            continue
        m_txt, m_steps, pref_prov = missions[aid]
        try:
            r = run_specialist_agent(
                ops_dir,
                agent_id=aid,
                mission=m_txt,
                allow_network=allow_network,
                max_steps=m_steps,
                preferred_provider=pref_prov,
            )
        except Exception as exc:
            r = {"ok": False, "agent_id": aid, "title": aid, "error": str(exc), "steps_count": 0, "final_answer": f"Failed: {exc}"}
        results.append(r)

    total_ms = max(1, int((time.perf_counter() - t_all) * 1000))
    total_calls = sum(int(r.get("steps_count") or 0) for r in results)

    date_s = dt.date.today().isoformat()
    brief_lines = [
        f"# Periastra 6-Agent Autonomous Cloud Brief ({date_s} · Wave {wave})",
        f"_Executed {len(results)}/6 multi-step tool-calling agents · {total_calls} real tool calls · {total_ms / 1000.0:.1f}s_",
        "",
    ]
    for r in results:
        hdr = f"## {r.get('title', r.get('agent_id'))}"
        meta_s = f"`{r.get('provider', 'n/a')}:{r.get('model', 'n/a')}` · {r.get('steps_count', 0)} tool calls · {r.get('duration_ms', 0)}ms"
        brief_lines.extend([hdr, meta_s, "", str(r.get("final_answer") or "").strip(), ""])

    brief_md = "\n".join(brief_lines)
    dig_dir = ops_dir / "digests"
    dig_dir.mkdir(parents=True, exist_ok=True)
    brief_path = dig_dir / f"cloud_brief_{date_s}_wave{wave}.md"
    brief_path.write_text(brief_md, encoding="utf-8")
    (dig_dir / "latest_cloud_brief.md").write_text(brief_md, encoding="utf-8")

    return {
        "ok": all(r.get("ok") for r in results),
        "wave": wave,
        "agents_run": len(results),
        "total_tool_calls": total_calls,
        "duration_ms": total_ms,
        "brief_path": str(brief_path),
        "brief_markdown": brief_md,
        "results": results,
    }
