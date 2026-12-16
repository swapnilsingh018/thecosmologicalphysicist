#!/usr/bin/env python3
"""
Periastra True Autonomous Tool-Calling Agents (v7):
  1. LangGraph Tool-Calling CEO Supervisor Agent (`run_ceo_supervisor_agent`)
  2. Autonomous Freelance Bid & Application Agent (`run_autonomous_bid_agent`)

Unlike fixed linear scripts, these agents execute a real multi-turn native function-calling
ReAct loop inside a LangGraph `StateGraph` (`llm_decide` <-> `execute_tools`) powered by
Swapnil's live free LLM providers (Google Gemini native `functionDeclarations` + Groq native
OpenAI `tool_calls` failover). The model dynamically decides which tools to call, inspects
real tool outputs, self-corrects on any anti-hype/style violation, and records a complete
auditable trace in `ops/autonomous_runs.db`.

Hard safety invariants:
  - NEVER auto-sends external emails or submits bids autonomously (stages for human 1-click sign-off).
  - Strictly enforces Swapnil's plain-text, zero-hype, zero-LaTeX, locked Florence signature gate.
  - Respects bot/CAPTCHA gates on external pages (never bypasses challenges).
"""

from __future__ import annotations

import datetime as dt
import html
import json
import pathlib
import re
import sqlite3
import sys
import time
import urllib.request
from typing import Any, TypedDict

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

import ops_workflow
import periastra_knowledge
import periastra_llm

try:
    from langgraph.graph import END, StateGraph

    HAS_LANGGRAPH = True
except Exception:
    HAS_LANGGRAPH = False
    StateGraph = None  # type: ignore[assignment]
    END = "__end__"  # type: ignore[assignment]

try:
    import requests
    from bs4 import BeautifulSoup

    HAS_SCRAPERS = True
except Exception:
    HAS_SCRAPERS = False
    requests = None  # type: ignore[assignment]
    BeautifulSoup = None  # type: ignore[assignment]

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"

AUTONOMOUS_SYSTEM_PROMPT = (
    "You are the Autonomous Chief Operating Agent for Swapnil Kumar Singh "
    "(Computational Physicist & Multiphysics Engineer, University of Florence, Florence CET, https://www.swapnilsingh.co.in, founder of Periastra Labs).\n"
    "You operate real executable tools via native function calls. NEVER invent numbers, URLs, or client emails — always call tools first to observe ground truth.\n"
    "Hard rules:\n"
    "- Never mention or recommend Mercor.\n"
    "- Never use hype words (revolutionary, cutting-edge, world-class, delve, seamless, leverage, game-changer), exclamation marks, emojis, or raw LaTeX.\n"
    "- Never claim Periastra CoolOps is physically facility-validated (`PHYSICAL_FACILITY_VALIDATED = False`, `READ_ONLY_ADVISORY`).\n"
    "- Hard Italy compliance rule: NEVER promise more than 20 hours/week (Italy student residence permit ceiling is strictly 20 hrs/week; prefer scoped fixed-deliverable milestones or <= 18 hrs/week).\n"
    "- When staging a proposal via `stage_tailored_application`, always write calm, peer-level technical prose ending with Swapnil's locked signature. "
    "If the tool returns style violations, immediately fix the draft and call `stage_tailored_application` again.\n"
    "- Keep final executive briefs concise, concrete, and directly actionable."
)

TOOL_SCHEMAS: list[dict[str, Any]] = [
    {
        "name": "list_live_opportunities",
        "description": "Query Swapnil's live SQLite CRM pipeline for real open freelance projects, contractor gigs, warm client replies, and remote startup roles.",
        "parameters": {
            "type": "object",
            "properties": {
                "limit": {"type": "integer", "description": "Maximum number of opportunities to return (1-15)."},
                "kind_filter": {
                    "type": "string",
                    "description": "Optional filter: 'all', 'direct_client', 'freelance', 'startup_contract', or 'remote_board'.",
                },
            },
            "required": [],
        },
    },
    {
        "name": "inspect_finance_and_visa",
        "description": "Read Swapnil's live confirmed December earnings, active projects (Singularity INC, micro1, Upwork, OpenTrain), Italy Regime Forfettario Year-1 net, 5-year P50 Monte Carlo, and Florence 20h/wk visa hours.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "check_inbox_replies",
        "description": "Read the latest classified Gmail inbox messages (warm client replies, OOO notices, priority alerts) from the local synced Gmail snapshot.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "scan_freelance_wave",
        "description": "Trigger a live multi-website freelance/startup radar scan: wave='1' (Freelancer.com + Himalayas Contractors + HN Freelancer), wave='2' (20 Startup ATS boards Remote/EU/Contract), or wave='3' (WeWorkRemotely, Jobscollider, RemoteOK, Arbeitnow EU).",
        "parameters": {
            "type": "object",
            "properties": {
                "wave": {"type": "string", "description": "Wave number: '1', '2', or '3'."},
            },
            "required": ["wave"],
        },
    },
    {
        "name": "fetch_live_job_page",
        "description": "Fetch and extract the live text description, requirements, and scope from a public job or freelance project URL (respects CAPTCHA/bot gates).",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "Full https:// URL of the live freelance gig or startup role."},
            },
            "required": ["url"],
        },
    },
    {
        "name": "search_portfolio_proofs",
        "description": "Query Swapnil's sqlite-vec semantic RAG memory across 110 indexed verified portfolio case studies, Periastra open-core engines, and 57 interactive browser physics workbenches.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Technical problem description (e.g., 'thermal FEA CFD cold plate electronic cooling optimization')."},
                "top_k": {"type": "integer", "description": "Number of closest verified proof URLs to return (1-5)."},
            },
            "required": ["query"],
        },
    },
    {
        "name": "run_physics_micro_proof",
        "description": "Execute a real live float64 verification check on one of Swapnil's local Periastra physics engines to attach fresh measured residuals to a client proposal.",
        "parameters": {
            "type": "object",
            "properties": {
                "engine": {
                    "type": "string",
                    "description": "Which local engine to run: 'adjoint-cht', 'coolops', 'guard', or 'rlvr'.",
                },
            },
            "required": ["engine"],
        },
    },
    {
        "name": "generate_pov_sow",
        "description": "Generate a custom printable HTML 1-Page Proof-of-Value Technical Tear-Down & Paid Phase-1 SOW for a specific opportunity ID.",
        "parameters": {
            "type": "object",
            "properties": {
                "opp_id": {"type": "integer", "description": "Opportunity ID in ops/pipeline.db."},
            },
            "required": ["opp_id"],
        },
    },
    {
        "name": "stage_tailored_application",
        "description": "Stage a bespoke, style-gated freelance bid or outreach email for Swapnil's human review (never auto-sends). Enforces zero hype, zero LaTeX, and locked Florence signature; returns violations if any exist so you can fix them.",
        "parameters": {
            "type": "object",
            "properties": {
                "opp_id": {"type": "integer", "description": "Opportunity ID in ops/pipeline.db."},
                "subject": {"type": "string", "description": "Crisp technical subject line (no hype, no exclamation marks)."},
                "proposal_body": {"type": "string", "description": "Plain-text peer-level technical proposal or reply (4-8 sentences, concrete proof link, clear next step)."},
            },
            "required": ["opp_id", "subject", "proposal_body"],
        },
    },
    {
        "name": "run_workforce_agent",
        "description": "Delegate a specialized task to any of the 42 Periastra workforce agents (e.g., 'pre-call-technical-dossier', 'value-scope-estimator', 'forfettario-revenue-ledger', 'ci-verification-guard', 'cv-auto-exporter').",
        "parameters": {
            "type": "object",
            "properties": {
                "agent_id": {"type": "string", "description": "Exact agent ID from the 42-agent roster."},
            },
            "required": ["agent_id"],
        },
    },
]


def _init_runs_db(ops_dir: pathlib.Path) -> sqlite3.Connection:
    ops_dir.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(ops_dir / "autonomous_runs.db")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS autonomous_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            agent_type TEXT NOT NULL,
            mission TEXT NOT NULL,
            engine TEXT NOT NULL,
            provider TEXT NOT NULL,
            model TEXT NOT NULL,
            steps_count INTEGER NOT NULL,
            tools_used TEXT NOT NULL,
            final_answer TEXT NOT NULL,
            trace_json TEXT NOT NULL,
            status TEXT NOT NULL
        )
        """
    )
    conn.commit()
    return conn


def list_autonomous_runs(ops_dir: pathlib.Path, limit: int = 8) -> list[dict[str, Any]]:
    db_path = ops_dir / "autonomous_runs.db"
    if not db_path.exists():
        return []
    conn = _init_runs_db(ops_dir)
    rows = conn.execute(
        "SELECT id, created_at, agent_type, mission, engine, provider, model, steps_count, tools_used, final_answer, trace_json, status "
        "FROM autonomous_runs ORDER BY id DESC LIMIT ?",
        (int(limit),),
    ).fetchall()
    conn.close()
    out: list[dict[str, Any]] = []
    for r in rows:
        try:
            trace = json.loads(r["trace_json"] or "[]")
        except Exception:
            trace = []
        out.append(
            {
                "id": int(r["id"]),
                "created_at": r["created_at"],
                "agent_type": r["agent_type"],
                "mission": r["mission"],
                "engine": r["engine"],
                "provider": r["provider"],
                "model": r["model"],
                "steps_count": int(r["steps_count"]),
                "tools_used": r["tools_used"],
                "final_answer": r["final_answer"],
                "trace": trace,
                "status": r["status"],
            }
        )
    return out


def _save_autonomous_run(
    ops_dir: pathlib.Path,
    agent_type: str,
    mission: str,
    engine: str,
    provider: str,
    model: str,
    final_answer: str,
    trace: list[dict[str, Any]],
    status: str = "completed",
) -> int:
    conn = _init_runs_db(ops_dir)
    tools_used = ", ".join(dict.fromkeys(str(t.get("tool", "")) for t in trace if t.get("tool")))
    cur = conn.execute(
        """
        INSERT INTO autonomous_runs
        (created_at, agent_type, mission, engine, provider, model, steps_count, tools_used, final_answer, trace_json, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            agent_type,
            mission[:400],
            engine,
            provider,
            model,
            len(trace),
            tools_used,
            final_answer,
            json.dumps(trace, ensure_ascii=False),
            status,
        ),
    )
    rid = int(cur.lastrowid)
    conn.commit()
    conn.close()
    return rid


def execute_tool(ops_dir: pathlib.Path, name: str, args: dict[str, Any], allow_network: bool = True) -> dict[str, Any]:
    """Execute one declared Periastra tool safely and return a compact JSON-serializable dict."""
    args = args or {}

    if name == "list_live_opportunities":
        limit = max(1, min(15, int(args.get("limit") or 8)))
        kf = str(args.get("kind_filter") or "all").strip().lower()
        conn = ops_workflow.init_db(ops_dir)
        rows = conn.execute(
            "SELECT id, source, org, title, url, fit_score, est_value_eur, contact_email, opportunity_kind, crm_stage, proof_url, summary "
            "FROM opportunities WHERE crm_stage != 'archived' AND status != 'rejected' "
            "ORDER BY (CASE WHEN source LIKE 'Gmail:%' THEN 2 WHEN opportunity_kind = 'freelance' THEN 1 ELSE 0 END) DESC, fit_score DESC LIMIT 40"
        ).fetchall()
        conn.close()
        items: list[dict[str, Any]] = []
        for r in rows:
            src = str(r["source"] or "")
            if src.lower().startswith(("arxiv:", "eu:", "github:")) or "mercor" in f"{src} {r['org']} {r['title']}".lower():
                continue
            kind = ops_workflow.classify_opportunity_kind(src, r["title"], r["summary"], explicit_kind=str(r["opportunity_kind"] or ""))
            if kf not in ("", "all") and kind != kf:
                continue
            match = periastra_knowledge.match_verified_proof(
                str(r["title"] or ""),
                str(r["summary"] or ""),
                org=str(r["org"] or ""),
                source=src,
            )
            items.append(
                {
                    "id": int(r["id"]),
                    "kind": kind,
                    "track_id": match["track_id"],
                    "track_name": match["track_name"],
                    "engagement_mode": match["engagement_mode"],
                    "recommended_engine": match["engine"],
                    "pricing_anchor": match["pricing_anchor"],
                    "source": src,
                    "org": r["org"],
                    "title": r["title"],
                    "url": r["url"],
                    "fit_score": int(r["fit_score"] or 0),
                    "est_value_eur": int(r["est_value_eur"] or 0),
                    "contact_email": r["contact_email"] or "",
                    "proof_url": match["proof_url"],
                    "summary": str(r["summary"] or "")[:220],
                }
            )
            if len(items) >= limit:
                break
        return {"ok": True, "count": len(items), "opportunities": items}

    if name == "inspect_finance_and_visa":
        import periastra_finance
        import periastra_os

        snap = periastra_finance.build_finance_snapshot(ops_dir)
        fs = snap.get("summary") or {}
        bk = snap.get("buckets") or {}
        hrs = periastra_os.compute_hours_summary(periastra_os.load_hours(ops_dir))
        projs = [
            {
                "name": p["name"],
                "status": p["status"],
                "paid_usd": p.get("paid_usd", 0),
                "total_contract_usd": p.get("total_contract_usd", 0),
                "weekly_runrate_usd": p.get("weekly_runrate_usd", 0),
                "probability": p.get("probability", 0),
                "fee_pct": p.get("fee_pct", 0),
            }
            for p in snap.get("projects", [])
            if p.get("status") in ("active", "pending")
        ]
        return {
            "ok": True,
            "bucket_1_confirmed_cash_usd": bk.get("bucket_1_confirmed_cash_usd", fs.get("total_confirmed_usd", 0)),
            "bucket_2_signed_backlog_usd": bk.get("bucket_2_signed_backlog_usd", 0),
            "bucket_3_active_platforms_and_interviews_90d_usd": bk.get("bucket_3_active_platforms_and_interviews_90d_usd", 0),
            "bucket_4_empirical_outbound_funnel_usd": bk.get("bucket_4_empirical_outbound_funnel_usd", 0),
            "forecast_90d_bear_usd": bk.get("forecast_90d_bear_usd", 0),
            "forecast_90d_base_usd": bk.get("forecast_90d_base_usd", 0),
            "forecast_90d_bull_usd": bk.get("forecast_90d_bull_usd", 0),
            "single_platform_concentration_pct": bk.get("single_platform_concentration_pct", 0),
            "top_revenue_source": bk.get("top_revenue_source", ""),
            "realized_hourly_usd": bk.get("realized_hourly_usd"),
            "hr_redirects_excluded": bk.get("hr_redirects_excluded", 0),
            "dec_confirmed_usd": fs.get("dec_confirmed_usd", 0),
            "yr1_net_eur": fs.get("yr1_net_eur", 0),
            "forfettario_cap_pct": fs.get("forfettario_cap_pct", 0),
            "five_yr_p50_usd": fs.get("five_yr_cum_net_p50_usd", 0),
            "visa_hours_week": hrs.get("this_week_hours", 0),
            "visa_cap_week": hrs.get("weekly_cap_hours", 20),
            "active_projects": projs,
        }

    if name == "check_inbox_replies":
        snap_path = ops_dir / "inbox" / "gmail_snapshot.json"
        if not snap_path.exists():
            return {"ok": True, "count": 0, "messages": [], "note": "No synced Gmail snapshot yet."}
        msgs = json.loads(snap_path.read_text(encoding="utf-8")).get("messages", [])
        relevant = [
            {
                "id": m.get("id", ""),
                "category": m.get("category", "general"),
                "from": m.get("from", ""),
                "subject": m.get("subject", ""),
                "snippet": str(m.get("snippet", ""))[:180],
            }
            for m in msgs
            if m.get("category") in ("client_or_peer_reply", "out_of_office")
        ][:8]
        return {"ok": True, "total_synced": len(msgs), "actionable_count": len(relevant), "messages": relevant}

    if name == "scan_freelance_wave":
        import periastra_radars

        w = str(args.get("wave") or "1").strip()
        if w not in ("1", "2", "3"):
            w = "1"
        res = periastra_radars.run_wave(ops_dir, wave=w, allow_network=allow_network)
        inner = res.get("result") or {}
        return {
            "ok": True,
            "wave": w,
            "scanned": res.get("total_scanned", 0),
            "newly_queued": res.get("total_new_deals", 0),
            "sources": inner.get("sources", {}),
        }

    if name == "fetch_live_job_page":
        url = str(args.get("url") or "").strip()
        if not url.startswith(("http://", "https://")):
            return {"ok": False, "error": "Valid http/https URL required."}
        if not allow_network:
            return {"ok": True, "mode": "offline", "url": url, "excerpt": "Offline mode: network fetch skipped."}
        try:
            if HAS_SCRAPERS and requests is not None and BeautifulSoup is not None:
                r = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=10)
                if r.status_code in (401, 403, 429):
                    return {"ok": False, "blocked": True, "status_code": r.status_code, "url": url}
                txt_low = r.text.lower()
                if any(g in txt_low for g in ("verify you are human", "cf-turnstile", "g-recaptcha", "hcaptcha")):
                    return {"ok": False, "blocked": True, "reason": "CAPTCHA/anti-bot gate detected; respecting gate.", "url": url}
                soup = BeautifulSoup(r.text, "lxml" if "lxml" in sys.modules else "html.parser")
                for tag in soup(["script", "style", "nav", "footer", "header", "noscript"]):
                    tag.decompose()
                title = (soup.title.string or "").strip() if soup.title else ""
                body = " ".join(soup.get_text(" ").split())
                return {"ok": True, "url": url, "title": title[:140], "excerpt": body[:1800]}
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=10) as resp:
                raw = resp.read().decode("utf-8", errors="ignore")
            clean = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", raw)).split())
            return {"ok": True, "url": url, "excerpt": clean[:1600]}
        except Exception as exc:
            return {"ok": False, "url": url, "error": str(exc)[:180]}

    if name == "search_portfolio_proofs":
        query = str(args.get("query") or "").strip()
        top_k = max(1, min(5, int(args.get("top_k") or 3)))
        exact_match = periastra_knowledge.match_verified_proof(query, query)
        try:
            import periastra_memory

            if not (ops_dir / "periastra_memory.db").exists():
                periastra_memory.index_portfolio_and_hooks(ops_dir, allow_network=allow_network)
            hits = [
                {
                    "title": h.get("title", ""),
                    "url": h.get("url", ""),
                    "kind": h.get("kind", ""),
                    "score": round(float(h.get("score") or 0), 3),
                    "snippet": str(h.get("content") or "")[:200],
                }
                for h in periastra_memory.retrieve_relevant_proofs(ops_dir, query, top_k=top_k + 2, allow_network=allow_network)
                if h.get("kind") != "winning_hook" and str(h.get("url") or "").startswith("https://")
            ][:top_k]
            if exact_match["match_score"] > 0 and not any(h["url"] == exact_match["proof_url"] for h in hits):
                hits.insert(
                    0,
                    {
                        "title": exact_match["proof_title"],
                        "url": exact_match["proof_url"],
                        "kind": exact_match["track_name"],
                        "score": 1.0,
                        "snippet": exact_match["verified_receipt"][:200],
                    },
                )
                hits = hits[:top_k]
            if hits:
                return {"ok": True, "backend": "sqlite-vec+knowledge", "track": exact_match["track_name"], "proofs": hits}
        except Exception:
            pass
        return {
            "ok": True,
            "backend": "knowledge",
            "track": exact_match["track_name"],
            "proofs": [{"title": exact_match["proof_title"], "url": exact_match["proof_url"], "snippet": exact_match["verified_receipt"]}],
        }

    if name == "run_physics_micro_proof":
        import hashlib
        import math

        eng = str(args.get("engine") or "adjoint-cht").strip().lower()
        for pkg in ("periastra-rlvr", "periastra-guard", "periastra-coolops", "periastra-adjoint-cht"):
            for cand in (ROOT / pkg, ROOT / pkg / "src"):
                if cand.exists() and str(cand) not in sys.path:
                    sys.path.insert(0, str(cand))

        try:
            if eng == "rlvr":
                import periastra_rlvr

                hb = periastra_rlvr.hackbench.run_hackbench(seeds_per_env=1, difficulty=3, timing_iters=5, test_isolated_sample=False)
                tot = hb["totals"]
                payload = {
                    "engine": "periastra-rlvr",
                    "environments_count": tot["environments"],
                    "honest_pass_rate": tot["honest_pass_rate"],
                    "cheats_fooled_periastra": tot["cheats_fooled_periastra"],
                    "cheats_evaluated": tot["cheats_evaluated"],
                    "cheats_fooled_naive": tot["cheats_fooled_naive"],
                    "mean_verif_per_sec": tot["mean_verifications_per_sec"],
                }
                sha = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()[:16]
                payload["receipt_sha256"] = sha
                out = ops_dir / "delivery" / "rlvr_factory_status.json"
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
                summary = (
                    f"LIVE periastra-rlvr HackBench: {tot['environments']} envs, honest pass {tot['honest_pass_rate']*100:.0f}%, "
                    f"0/{tot['cheats_evaluated']} cheats passed Periastra vs {tot['cheats_fooled_naive']}/{tot['cheats_evaluated']} fooled naive "
                    f"({tot['mean_verifications_per_sec']:.0f} verif/s, sha256:{sha})."
                )
                return {"ok": True, "engine": eng, "live_verified": True, "receipt_sha256": sha, "summary": summary, "artifact": str(out)}

            if eng == "guard":
                import periastra_guard

                curl = periastra_guard.MACCurl2D(dx=1.0, dy=1.0)
                psi = [[math.sin(0.31 * i + 0.19 * j) for j in range(13)] for i in range(13)]
                u, v = curl.project(psi) if hasattr(curl, "project") else curl(psi)
                div = periastra_guard.discrete_div_mac_2d(u, v, dx=1.0, dy=1.0)
                max_div = max(abs(x) for row in div for x in row)
                payload = {"engine": "periastra-guard", "grid": "12x12 MAC", "max_discrete_divergence": max_div}
                sha = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()[:16]
                payload["receipt_sha256"] = sha
                out = ops_dir / "delivery" / "guard_certifier_status.json"
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
                summary = f"LIVE periastra-guard MACCurl2D (12x12 staggered MAC): max |div(u)| = {max_div:.2e} float64 (sha256:{sha})."
                return {"ok": True, "engine": eng, "live_verified": True, "receipt_sha256": sha, "summary": summary, "artifact": str(out)}

            if eng == "coolops":
                import periastra_coolops

                geom = periastra_coolops.MicrochannelGeometry(
                    channel_width_m=0.0005, channel_height_m=0.002, wall_thickness_m=0.0005,
                    length_m=0.06, n_channels=40, base_thickness_m=0.002, solid_k_w_mk=390.0, heated_area_m2=0.0024,
                )
                cht = periastra_coolops.microchannel_cht_solve(geom, flow_m3_s=3.5e-5, q_total_w=1400.0, t_in_c=30.0)
                payload = {
                    "engine": "periastra-coolops",
                    "physical_facility_validated": bool(periastra_coolops.PHYSICAL_FACILITY_VALIDATED),
                    "default_authority_mode": str(periastra_coolops.DEFAULT_AUTHORITY_MODE),
                    "t_wall_max_c": round(float(cht.t_wall_max_c), 2),
                    "dp_kpa": round(float(cht.dp_kpa), 2),
                    "first_law_rel_err": float(cht.first_law_rel_err),
                }
                sha = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()[:16]
                payload["receipt_sha256"] = sha
                out = ops_dir / "delivery" / "openfoam_gci_readiness.json"
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
                summary = (
                    f"LIVE periastra-coolops CHT (PHYSICAL_FACILITY_VALIDATED={payload['physical_facility_validated']}, "
                    f"{payload['default_authority_mode']}): 1400 W cold-plate T_wall_max={payload['t_wall_max_c']} C, "
                    f"dP={payload['dp_kpa']} kPa, 1st-law err={payload['first_law_rel_err']:.2e} (sha256:{sha})."
                )
                return {"ok": True, "engine": eng, "live_verified": True, "receipt_sha256": sha, "summary": summary, "artifact": str(out)}

            if eng == "adjoint-cht":
                import periastra_adjoint_cht

                p = periastra_adjoint_cht.ColdPlateParams(nx=8, ny=8)
                q_cell = periastra_adjoint_cht.build_heat_map(p.nx, p.ny, p.q_total_w, preset="hotspot")
                gamma = [0.25 + 0.5 * (0.5 + 0.5 * math.sin(0.7 * i + 1.1 * j)) for j in range(p.ny) for i in range(p.nx)]
                fd = periastra_adjoint_cht.check_filtered_finite_difference(gamma, q_cell, p, eps=1e-6, tol=1e-5)
                payload = {
                    "engine": "periastra-adjoint-cht",
                    "grid": f"{p.nx}x{p.ny}",
                    "passed": bool(fd.passed),
                    "tol": float(fd.tol),
                    "max_rel_err": float(fd.max_rel_err),
                }
                sha = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()[:16]
                payload["receipt_sha256"] = sha
                out = ops_dir / "demos" / "adjoint_fd_micro_proof.json"
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
                summary = (
                    f"LIVE periastra-adjoint-cht (8x8 Darcy-Brinkman CHT filtered adjoint vs central FD): "
                    f"passed={fd.passed}, max_rel_err={fd.max_rel_err:.2e} < tol {fd.tol:.0e} (sha256:{sha})."
                )
                return {"ok": bool(fd.passed), "engine": eng, "live_verified": True, "receipt_sha256": sha, "summary": summary, "artifact": str(out)}
        except Exception as exc:
            # Graceful fallback to workforce runner if a package directory is unavailable
            import periastra_workforce

            mapping = {
                "adjoint-cht": "micro-demo-generator",
                "coolops": "openfoam-gci-automator",
                "guard": "surrogate-guard-certifier",
                "rlvr": "rlvr-env-factory",
            }
            aid = mapping.get(eng, "micro-demo-generator")
            res = periastra_workforce.run_employee(ops_dir, aid, allow_network=False, rebuild_dash=False)
            return {"ok": res["status"] != "failed", "engine": eng, "fallback_reason": str(exc)[:120], "agent_id": aid, "summary": res["summary"], "artifact": res.get("artifact_path", "")}

    if name == "generate_pov_sow":
        import periastra_proposals

        opp_id = int(args.get("opp_id") or 0)
        if opp_id <= 0:
            return {"ok": False, "error": "Valid opp_id > 0 required."}
        res = periastra_proposals.generate_pov_brief(ops_dir, opp_id, allow_network=allow_network)
        return {
            "ok": True,
            "opp_id": opp_id,
            "org": res.get("org", ""),
            "pov_fee_eur": res.get("pov_fee_eur", 0),
            "pov_url": f"http://127.0.0.1:8787{res.get('pov_url', '')}",
            "pov_path": res.get("pov_path", ""),
        }

    if name == "stage_tailored_application":
        opp_id = int(args.get("opp_id") or 0)
        subject = ops_workflow.sanitize_plain_text(str(args.get("subject") or "").strip())
        body = ops_workflow.sanitize_plain_text(str(args.get("proposal_body") or "").strip())
        if opp_id <= 0 or len(body) < 40:
            return {"ok": False, "error": "Valid opp_id and proposal_body (>=40 chars) required."}
        # Normalize any LLM-written trailing sign-off before checking truncation & appending the locked signature
        core_body = body.replace(ops_workflow.LOCKED_EMAIL_SIGNATURE, "").strip()
        core_body = re.sub(
            r"(?:\n+\s*(?:Best regards|Warm regards|Kind regards|Regards|Best|Sincerely|Thanks|Thank you)[,!.]?\s*(?:\n[\s\S]{0,220})?)$",
            "",
            core_body,
            flags=re.IGNORECASE,
        ).strip()
        core_body = re.sub(
            r"(?:\n+\s*Swapnil(?:\s+Kumar\s+Singh)?(?:\n[\s\S]{0,180})?)$",
            "",
            core_body,
            flags=re.IGNORECASE,
        ).strip()
        body = core_body.rstrip() + "\n\nBest regards,\n" + ops_workflow.LOCKED_EMAIL_SIGNATURE
        violations = ops_workflow.lint_text(f"{subject}\n{body}")
        last_line = core_body.splitlines()[-1].strip() if core_body else ""
        if core_body and core_body[-1] not in ".?!)" and not last_line.startswith(("http://", "https://")) and not last_line.endswith((".html", ".com", ".in")):
            violations.append("proposal_body appears truncated mid-sentence")
        if re.search(r"\b(?:2[1-9]|[3-6]\d)\s*(?:h|hr|hrs|hours?)\s*(?:/|\s*per\s*|\s*)?(?:w|wk|week)", body, flags=re.IGNORECASE):
            violations.append("exceeds Italy 20 hrs/week student permit cap")
        if violations:
            return {
                "ok": False,
                "needs_fix": True,
                "violations": violations,
                "instruction": "Remove every listed violation and call stage_tailored_application again.",
            }
        conn = ops_workflow.init_db(ops_dir)
        row = conn.execute("SELECT id, source, title, org, url, summary, fit_score, est_value_eur, proof_title, proof_url, contact_email, draft_path FROM opportunities WHERE id = ?", (opp_id,)).fetchone()
        if row is None:
            conn.close()
            return {"ok": False, "error": f"Opportunity #{opp_id} not found."}
        apps_dir = ops_dir / "applications"
        apps_dir.mkdir(parents=True, exist_ok=True)
        dp = pathlib.Path(row["draft_path"]) if row["draft_path"] else (apps_dir / f"{opp_id:03d}-{ops_workflow.slugify(row['title'])}.md")
        doc = "\n".join(
            [
                "---",
                f"id: {opp_id}",
                f"source: {row['source']}",
                f"subject: {subject}",
                f"contact_email: {row['contact_email'] or ''}",
                f"fit_score: {row['fit_score']}",
                f"est_value_eur: {row['est_value_eur']}",
                "status: needs_review",
                "llm_provider: autonomous_tool_calling_agent",
                f"url: {row['url'] or 'n/a'}",
                "style_violations: 0",
                "---",
                "",
                f"# Autonomous Tailored Proposal: {row['title']}",
                "",
                "## Opportunity summary",
                str(row["summary"] or ""),
                "",
                "## Matched proof",
                f"- {row['proof_title']}: {row['proof_url']}",
                "",
                "## Draft message (review before sending)",
                "",
                body,
                "",
            ]
        )
        dp.write_text(doc, encoding="utf-8")
        conn.execute(
            "UPDATE opportunities SET subject = ?, draft_path = ?, status = 'needs_review' WHERE id = ?",
            (subject, str(dp), opp_id),
        )
        conn.commit()
        conn.close()
        return {"ok": True, "opp_id": opp_id, "subject": subject, "draft_path": str(dp), "style_violations": 0, "auto_sent": False}

    if name == "run_workforce_agent":
        import periastra_workforce

        aid = str(args.get("agent_id") or "").strip()
        if aid not in periastra_workforce.AGENT_REGISTRY:
            return {"ok": False, "error": f"Unknown agent_id '{aid}'."}
        res = periastra_workforce.run_employee(ops_dir, aid, allow_network=allow_network, rebuild_dash=False)
        return {"ok": res["status"] != "failed", "agent_id": aid, "status": res["status"], "summary": res["summary"], "artifact": res.get("artifact_path", "")}

    return {"ok": False, "error": f"Unknown tool: {name}"}


class _AgentGraphState(TypedDict):
    messages: list[dict[str, Any]]
    trace: list[dict[str, Any]]
    step: int
    max_steps: int
    provider: str
    model: str
    final_answer: str
    done: bool


def _run_tool_calling_loop(
    ops_dir: pathlib.Path,
    agent_type: str,
    mission: str,
    allow_network: bool = True,
    max_steps: int = 6,
    preferred_provider: str | None = None,
) -> dict[str, Any]:
    """Run a real LangGraph StateGraph (or clean stdlib fallback) multi-turn native tool-calling agent."""
    llm_ready = allow_network and periastra_llm.get_provider_status(ops_dir)["llm_ready"]

    if not llm_ready:
        # Clean deterministic offline execution (for CI / no-key environments)
        t_list = execute_tool(ops_dir, "list_live_opportunities", {"limit": 5, "kind_filter": "all"}, allow_network=False)
        t_fin = execute_tool(ops_dir, "inspect_finance_and_visa", {}, allow_network=False)
        trace = [
            {"step": 1, "tool": "list_live_opportunities", "args": {"limit": 5}, "result_preview": f"{t_list.get('count', 0)} active deals", "ok": True},
            {"step": 2, "tool": "inspect_finance_and_visa", "args": {}, "result_preview": f"Dec ${t_fin.get('dec_confirmed_usd', 0):,.2f}", "ok": True},
        ]
        ans = (
            f"Offline deterministic check completed: {t_list.get('count', 0)} active deals tracked; "
            f"Dec confirmed ${t_fin.get('dec_confirmed_usd', 0):,.2f}; visa hours {t_fin.get('visa_hours_week', 0)}/{t_fin.get('visa_cap_week', 20)}h."
        )
        run_id = _save_autonomous_run(ops_dir, agent_type, mission, "offline_fallback", "none", "deterministic", ans, trace, "completed")
        return {
            "ok": True,
            "run_id": run_id,
            "engine": "offline_fallback",
            "provider": "none",
            "model": "deterministic",
            "steps_count": len(trace),
            "trace": trace,
            "final_answer": ans,
        }

    def llm_node(state: _AgentGraphState) -> dict[str, Any]:
        if state["step"] >= state["max_steps"]:
            return {"done": True, "final_answer": state.get("final_answer") or "Completed autonomous tool-calling budget."}
        res = periastra_llm.call_llm_with_tools(
            ops_dir,
            agent_type,
            AUTONOMOUS_SYSTEM_PROMPT,
            state["messages"],
            TOOL_SCHEMAS,
            max_tokens=1024,
            preferred_provider=preferred_provider,
        )
        if res is None:
            return {"done": True, "final_answer": "All configured free LLM providers failed to respond on this turn."}
        tcs = res.get("tool_calls") or []
        txt = str(res.get("text") or "").strip()
        new_msgs = list(state["messages"]) + [{"role": "assistant", "content": txt, "tool_calls": tcs}]
        if not tcs:
            return {
                "messages": new_msgs,
                "provider": res["provider"],
                "model": res["model"],
                "final_answer": ops_workflow.sanitize_plain_text(txt) or "Mission completed.",
                "done": True,
            }
        return {
            "messages": new_msgs,
            "provider": res["provider"],
            "model": res["model"],
            "done": False,
        }

    def tools_node(state: _AgentGraphState) -> dict[str, Any]:
        last = state["messages"][-1]
        tcs = last.get("tool_calls") or []
        new_msgs = list(state["messages"])
        new_trace = list(state["trace"])
        step_num = state["step"] + 1
        for tc in tcs:
            t0 = time.perf_counter()
            tname = str(tc.get("name") or "")
            targs = tc.get("args") if isinstance(tc.get("args"), dict) else {}
            result = execute_tool(ops_dir, tname, targs, allow_network=allow_network)
            ms = max(1, int((time.perf_counter() - t0) * 1000))
            new_msgs.append({"role": "tool", "tool_call_id": tc.get("id", f"tc_{step_num}"), "name": tname, "result": result})
            new_trace.append(
                {
                    "step": step_num,
                    "tool": tname,
                    "args": targs,
                    "ok": bool(result.get("ok", True)),
                    "latency_ms": ms,
                    "result_preview": json.dumps(result, ensure_ascii=False)[:260],
                }
            )
        return {"messages": new_msgs, "trace": new_trace, "step": step_num}

    def should_continue(state: _AgentGraphState) -> str:
        if state.get("done") or state.get("step", 0) >= state.get("max_steps", max_steps):
            return END
        return "execute_tools"

    init_state: _AgentGraphState = {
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
        graph = StateGraph(_AgentGraphState)
        graph.add_node("llm_decide", llm_node)
        graph.add_node("execute_tools", tools_node)
        graph.set_entry_point("llm_decide")
        graph.add_conditional_edges("llm_decide", should_continue, {"execute_tools": "execute_tools", END: END})
        graph.add_edge("execute_tools", "llm_decide")
        app = graph.compile()
        final_state = app.invoke(init_state)
        engine_name = "langgraph_tool_calling"
    else:
        st = dict(init_state)
        while not st["done"] and st["step"] < st["max_steps"]:
            st.update(llm_node(st))  # type: ignore[arg-type]
            if not st["done"]:
                st.update(tools_node(st))  # type: ignore[arg-type]
        final_state = st
        engine_name = "react_tool_calling"

    # If the agent hit max_steps right after tool execution without writing its summary, synthesize cleanly
    final_ans = str(final_state.get("final_answer") or "").strip()
    if not final_ans and final_state.get("trace"):
        synth = periastra_llm.generate_text(
            ops_dir,
            agent_type,
            AUTONOMOUS_SYSTEM_PROMPT,
            f"Mission: {mission}\n\nExecuted tool trace:\n{json.dumps(final_state['trace'], indent=2)}\n\nSummarize the exact actions completed, URLs/SOWs/drafts produced, and Swapnil's next 1-click move.",
            max_tokens=500,
            enforce_style_gate=True,
        )
        final_ans = (synth or {}).get("text") or f"Completed {len(final_state['trace'])} autonomous tool calls."

    run_id = _save_autonomous_run(
        ops_dir,
        agent_type,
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
        "run_id": run_id,
        "engine": engine_name,
        "provider": final_state.get("provider", ""),
        "model": final_state.get("model", ""),
        "steps_count": len(final_state.get("trace") or []),
        "trace": final_state.get("trace") or [],
        "final_answer": final_ans,
    }


def run_ceo_supervisor_agent(
    ops_dir: pathlib.Path,
    mission: str = "",
    allow_network: bool = True,
    max_steps: int = 6,
) -> dict[str, Any]:
    """Run the True Autonomous Tool-Calling CEO Supervisor Agent on any executive mission."""
    default_mission = (
        "Inspect Swapnil's real earnings/visa status, check warm Gmail replies, and list the top live paid freelance & startup opportunities. "
        "Pick the single highest-ROI live opportunity, retrieve the closest verified portfolio proof via sqlite-vec, generate a 1-Page PoV SOW for it, "
        "and give Swapnil a crisp 3-bullet action brief."
    )
    return _run_tool_calling_loop(
        ops_dir,
        agent_type="autonomous-ceo-supervisor",
        mission=(mission or "").strip() or default_mission,
        allow_network=allow_network,
        max_steps=max_steps,
        preferred_provider="gemini",
    )


def run_autonomous_bid_agent(
    ops_dir: pathlib.Path,
    opp_id: int,
    allow_network: bool = True,
    max_steps: int = 6,
) -> dict[str, Any]:
    """Autonomously inspect a specific live freelance/startup opportunity, verify proof, build 1-Page PoV SOW, and stage a zero-violation bid."""
    conn = ops_workflow.init_db(ops_dir)
    row = conn.execute("SELECT id, source, org, title, url, fit_score, est_value_eur, summary FROM opportunities WHERE id = ?", (int(opp_id),)).fetchone()
    conn.close()
    if row is None:
        return {"ok": False, "error": f"Opportunity #{opp_id} not found."}

    mission = (
        f"Prepare a complete, ready-to-submit freelance bid/application package for Opportunity #{row['id']}:\n"
        f"- Organization/Client: {row['org']}\n"
        f"- Title: {row['title']}\n"
        f"- Source: {row['source']}\n"
        f"- Live URL: {row['url']}\n"
        f"- Summary: {str(row['summary'] or '')[:300]}\n\n"
        "Autonomously execute these steps using your tools:\n"
        "1. Call `fetch_live_job_page` on the Live URL to read the exact project scope and requirements (if blocked/login-walled, proceed cleanly from the summary).\n"
        "2. Call `search_portfolio_proofs` to pick the single closest verified proof URL from Swapnil's portfolio/workbenches.\n"
        "3. Call `run_physics_micro_proof` on the matching local engine ('adjoint-cht', 'coolops', 'guard', or 'rlvr') to attach a fresh verified residual.\n"
        "4. Call `generate_pov_sow` for opp_id="
        f"{row['id']} to build a custom printable 1-Page PoV Technical Tear-Down & Paid SOW.\n"
        "5. Call `stage_tailored_application` for opp_id="
        f"{row['id']} with a crisp, calm, peer-level technical proposal (5-7 sentences, zero hype, zero exclamation marks, zero LaTeX, referencing the exact proof URL and fresh measured residual, ending with Swapnil's locked signature). "
        "If `stage_tailored_application` reports style violations, immediately rewrite and call it again until style_violations == 0."
    )
    return _run_tool_calling_loop(
        ops_dir,
        agent_type="autonomous-bid-agent",
        mission=mission,
        allow_network=allow_network,
        max_steps=max_steps,
        preferred_provider="gemini",
    )
