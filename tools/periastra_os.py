#!/usr/bin/env python3
"""Periastra SkillTree OS — modular 8-cluster, 48-file personal operating system.

Zero external dependencies (Python 3.10+ stdlib + SQLite).
All private state, workflows, logs, and the interactive dashboard live inside
`.gitignore`-d `ops/` so `thecosmologicalphysicist` stays completely clean for
the hourly Website Autopilot.
"""
from __future__ import annotations

import argparse
import datetime as dt
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import pathlib
import re
import sys
from typing import Any
import webbrowser

ROOT = pathlib.Path(__file__).resolve().parents[1]
TOOLS_DIR = ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import ops_sync  # noqa: E402
import ops_workflow  # noqa: E402


def get_workbench_tool_count() -> int:
    """Single source of truth for interactive browser workbench solvers (workbench/*.html + 4 flagship workbenches)."""
    wb_dir = ROOT / "workbench"
    if wb_dir.exists():
        wb_n = len(list(wb_dir.glob("*.html")))
        if wb_n > 0:
            return wb_n + 4
    try:
        from site_pkg import common as _site_common

        return int(_site_common.workbench_tool_count())
    except Exception:
        return 44


_WB_TOOL_COUNT = get_workbench_tool_count()

CLUSTERS: list[dict[str, Any]] = [
    {
        "code": "01",
        "id": "01-signal-radar",
        "name": "SIGNAL RADAR",
        "short": "Signal Radar",
        "color": "#ebb568",
        "description": "True freelance & startup contract discovery across 30+ live marketplaces, 20 startup ATS boards, and global remote contract feeds (zero academic papers, zero Mercor).",
        "agents": [
            ("ai-rlvr-contract-scout", "AI & Physics Contractor Scout", 1, "active", "Thrice Daily (Wave 1)", ["Free LLM", "Himalayas API", "micro1"], False,
             "Monitor Himalayas Contractors, micro1, OpenTrain AI, Mindrift, Alignerr, Surge AI, and Prime Intellect for Worldwide/EU scientific physics & ML contractor roles ($60-$250/hr; Mercor excluded)."),
            ("cfd-thermal-rfp-scout", "Paid Freelance CFD & Thermal Scout", 1, "active", "Thrice Daily (Wave 1)", ["Free LLM", "Freelancer API", "Gmail"], False,
             "Scan Freelancer.com Active Paid Projects API (CFD, ANSYS, FEA, COMSOL, OpenFOAM, Thermal, Simulation, PyTorch) and Gmail marketplace alerts (Kolabtree, Malt EU, Upwork). Reject sub-$120 micro-tasks."),
            ("github-pain-scout", "Global Remote & EU Contract Boards", 2, "active", "Thrice Daily (Wave 3)", ["Free LLM", "WWR/RemoteOK", "Arbeitnow"], False,
             "Scan WeWorkRemotely RSS, Jobscollider, RemoteOK, Jobicy, WorkingNomads, Remotive, and Arbeitnow EU for Worldwide/European remote and freelance engineering roles."),
            ("eu-hpc-coolops-scout", "20-Startup ATS & EU Deep-Tech Scout", 2, "active", "Thrice Daily (Wave 2)", ["Free LLM", "Ashby/GH/Lever", "HN"], False,
             "Scan 20 live deep-tech & AI startup ATS boards (BeyondMath, Neural Concept, Normal Computing, SimScale, Nebius, CoreWeave, Crusoe, Cohere, Baseten, Anyscale, Anthropic, Databricks, Scale AI, Rigetti) strictly for Remote/EU/Contract roles."),
            ("industry-paper-scout", "HN Founder Freelance Buyer Scout", 2, "active", "Thrice Daily (Wave 1)", ["Free LLM", "HN Algolia", "MX"], False,
             "Scan live Ask HN Seeking-Freelancer threads strictly for hiring founders and CTOs seeking computational, ML, or simulation contractors (zero arXiv papers)."),
            ("fit-and-tier-scorer", "Fit, Geo & Anti-Noise Scorer", 1, "active", "Per opportunity", ["Free LLM", "SQLite"], False,
             "Score every incoming opportunity 0-100, normalize into 4 freelance/startup buckets, and automatically prune Mercor, country-locked non-EU ads, and non-freelance noise."),
        ],
    },
    {
        "code": "02",
        "id": "02-peer-outreach",
        "name": "PEER OUTREACH",
        "short": "Peer Outreach",
        "color": "#e06d5b",
        "description": "High-status, zero-desperation peer technical notes anchored by verified proofs and strict human approval.",
        "agents": [
            ("proof-matcher", "Proof Matcher", 1, "active", "Per shortlisted lead", ["Free LLM", "sqlite-vec"], False,
             f"Select the single closest verified URL from knowledge/proof-matrix.md (one of 4 Periastra engines, {_WB_TOOL_COUNT} browser tools, or 25 case studies) matching the prospect's exact physics."),
            ("micro-demo-generator", "Micro-Demo Runner", 2, "active", "Top leads (>=85)", ["Free LLM", "Adjoint-CHT"], False,
             "Run a fast 30-second domain check (e.g., periastra-rlvr HackBench audit or cold-plate thermal margin note) to attach concrete numerical evidence."),
            ("peer-note-drafter", "Peer Note Drafter", 1, "active", "Per shortlisted lead", ["LangGraph", "Free LLM", "Gmail Drafts"], True,
             "Draft a calm 4-6 sentence engineer-to-engineer note passing tools/style_banned.txt. Never quote bargain rates upfront; propose a 15-minute technical scoping call."),
            ("loom-walkthrough-scripter", "Loom Script Writer", 2, "active", "Deals > $5k", ["Free LLM", "sqlite-vec"], True,
             "Write a concise 60-second visual screen-recording script walking through the prospect's governing equations and verification method."),
            ("polite-followup-cadence", "Polite Follow-Up Agent", 2, "active", "Day 7 after send", ["Free LLM", "Gmail IMAP"], True,
             "Draft one concise Day-7 follow-up adding a relevant verification note or browser tool link; stop cleanly if unanswered."),
            ("reply-classifier", "Reply Classifier", 2, "active", "Hourly inbox poll", ["Free LLM", "Gmail CLI"], False,
             "Classify incoming replies into Technical Call Ready, Technical Question, Academic Collaboration, or Closed; route hot replies to 03-scoping-deals."),
        ],
    },
    {
        "code": "03",
        "id": "03-scoping-deals",
        "name": "SCOPING & DEALS",
        "short": "Scoping & Deals",
        "color": "#d69745",
        "description": "Inbound brief triage, Florence CET scheduling, pre-call technical dossiers, private value estimation, and custom SOW/NDAs.",
        "agents": [
            ("intake-webhook-triage", "Intake Webhook Router", 2, "active", "On contact.html POST", ["Free LLM", "SQLite", "Gmail"], False,
             "Receive validated JSON briefs from tools/ops_intake_worker.js, log to pipeline.db / Notion, and trigger pre-call dossier generation."),
            ("cet-meeting-booker", "CET Calendar Booker", 2, "active", "On qualified lead", ["Free LLM", "Cal.com", "GCalendar"], True,
             "Check Florence CET availability respecting knowledge/florence-calendar-rules.md (14:00-18:00 CET EU/US-East overlap) and draft a concise scheduling reply."),
            ("pre-call-technical-dossier", "Pre-Call Tech Dossier", 1, "active", "Before every call", ["LangGraph", "DDGS", "Playwright"], False,
             "Compile a 1-page technical brief on the prospect's company, papers, solver stack, likely numerical failure modes, and 3 diagnostic scoping questions."),
            ("value-scope-estimator", "Private Value Estimator", 1, "active", "After scoping call", ["Free LLM", "KB"], True,
             "Privately estimate engineering hours, cloud HPC compute pass-through, and client ROI (e.g., displaced ANSYS/COMSOL fees) using knowledge/value-pricing-playbook.md."),
            ("sow-and-nda-generator", "SOW & NDA Builder", 1, "active", "After scoping call", ["Free LLM", "1-Page PoV SOW"], True,
             "Generate a bespoke Scope of Work with explicit verification acceptance criteria (GCI, conservation residuals, R-hat), 50/50 milestones, 100% client IP transfer, and Mutual NDA."),
            ("pipeline-hygiene", "Pipeline & Rate Auditor", 2, "active", "Weekly Fri", ["Free LLM", "SQLite"], False,
             "Audit stalled leads, win rate by channel (Kolabtree, Malt, AI labs, LinkedIn), and realized effective hourly rate."),
        ],
    },
    {
        "code": "04",
        "id": "04-technical-authority",
        "name": "TECHNICAL AUTHORITY",
        "short": "Authority",
        "color": "#c9a272",
        "description": "Quiet, physicist-grade public distribution turning verified code and papers into inbound technical respect.",
        "agents": [
            ("autopilot-to-note-miner", "Autopilot Benchmark Miner", 1, "active", "Tue/Fri 09:00 CET", ["Free LLM", "autopilot-log.md"], False,
             "Extract the latest shipped solvers, verified benchmark errors, and reference test counts from tools/autopilot-log.md."),
            ("visual-demo-director", "Visual Demo Director", 2, "active", "Tue/Fri 09:05 CET", ["Free LLM", "Playwright"], False,
             "Specify the exact 1280px plot capture, parameter preset, and 20-second screen recording needed for each drafted technical note."),
            ("linkedin-x-drafter", "LinkedIn & X Drafter", 1, "active", "Tue/Fri 09:10 CET", ["Free LLM", "Style Gate"], True,
             "Draft calm first-person engineering breakdowns gated by tools/style_banned.txt (0 hype words, 0 exclamation marks, 0 emojis, explicit assumptions and limits)."),
            ("show-hn-reddit-adapter", "Show HN & r/CFD Adapter", 2, "active", "Per major release", ["Free LLM", "Style Gate"], True,
             f"Adapt major open-source milestones ({_WB_TOOL_COUNT} offline float64 tools, periastra-adjoint-cht, periastra-rlvr) for Hacker News Show HN, r/CFD, r/OpenFOAM, and r/MachineLearning."),
            ("paper-to-industry-bridge", "Paper-to-Industry Translator", 2, "active", "Per new arXiv paper", ["Free LLM", "arXiv"], True,
             "Translate cosmology/MCMC inference papers into accessible industrial uncertainty-quantification and covariance calibration notes."),
            ("publishing-scheduler", "Publishing Queue Agent", 2, "active", "On Human Approval", ["Free LLM", "APScheduler"], True,
             "Schedule approved technical notes into a steady 2x/week LinkedIn and X publishing cadence without manual copy-pasting."),
        ],
    },
    {
        "code": "05",
        "id": "05-delivery-ops",
        "name": "DELIVERY & COMPUTE",
        "short": "Delivery Ops",
        "color": "#54ba91",
        "description": "Service-as-Software delivery: repeatable OpenFOAM/GCI checks, Guard certification, RLVR factories, and clean IP handover.",
        "agents": [
            ("client-kickoff-vault", "Client Kickoff Vault", 3, "active", "On signed SOW", ["Free LLM", "Vault"], True,
             "Provision an isolated private client workspace, store countersigned Mutual NDA, and confirm cloud HPC compute billing responsibility."),
            ("openfoam-gci-automator", "OpenFOAM & GCI Automator", 3, "active", "On CFD sprint", ["Free LLM", "Periastra CoolOps"], False,
             "Generate parameterized chtMultiRegionFoam cases via openfoam_casegen.py, monitor residuals, and compute ASME V&V 20 3-grid Roache GCI."),
            ("surrogate-guard-certifier", "Surrogate Guard Certifier", 3, "active", "On SciML sprint", ["Free LLM", "Periastra Guard"], False,
             "Wrap trained surrogates with Periastra Guard conservation projectors, split-conformal OOD gates, and signed SHA-256 verification receipts."),
            ("rlvr-env-factory", "RLVR Environment Factory", 3, "active", "On AI Lab sprint", ["Free LLM", "Periastra RLVR"], False,
             "Build parametric PDE/ODE environments and run automated 50-exploit HackBench red-teaming until cheat pass rate is 0.0% and valid solver pass rate is 100%."),
            ("friday-status-memo", "Friday Status Memo", 3, "active", "Fridays 16:00 CET", ["Free LLM", "SQLite"], True,
             "Compile a concise 5-bullet client progress update attaching convergence curves, open assumptions, and next week's deliverables."),
            ("ip-handover-packager", "IP Handover Packager", 3, "active", "On final milestone", ["Free LLM", "GitHub"], True,
             "Assemble clean reproducible Git/Docker repository, input meshes, verification report, and formal 100% client IP transfer bundle."),
            ("case-study-and-referral", "Testimonial & Case Extractor", 3, "active", "7 days post-handover", ["Free LLM", "Style Gate"], True,
             "Draft a polite testimonial request and prepare an anonymized public engineering case study for swapnilsingh.co.in (only after client approval)."),
        ],
    },
    {
        "code": "06",
        "id": "06-proof-engine",
        "name": "PROOF ENGINE",
        "short": "Proof Engine",
        "color": "#8ab899",
        "description": "Always-on scientific credibility engine: hourly solver autopilot, weekly INSPIRE/PyPI sync, auto-CV, and 211-test CI guard.",
        "agents": [
            ("hourly-website-autopilot", "Hourly Website Autopilot", 1, "active", "Hourly (Live)", ["Free LLM", "GitHub", "build.py"], False,
             "Active Antigravity Autopilot implementing Wave 2 workbench solvers (#55-#66) with independent Python reference tests and 0 style violations."),
            ("weekly-inspire-arxiv-sync", "Weekly INSPIRE & arXiv Sync", 1, "active", "Sundays 06:00 CET (Live)", ["Free LLM", "INSPIRE API"], False,
             "Runs .github/workflows/weekly-sync.yml to sync INSPIRE-HEP citations/publications (author 2052015), rebuild static pages, and open a clean PR."),
            ("pypi-drift-sentinel", "PyPI Drift Sentinel", 1, "active", "Daily / Weekly", ["Free LLM", "PyPI API"], False,
             "Audits local pyproject.toml versions against live PyPI for periastra-coolops, periastra-rlvr, periastra-guard, and periastra-adjoint-cht."),
            ("cv-auto-exporter", "Auto-Synced Capabilities CV", 1, "active", "On Morning Run", ["Free LLM", "content/*.json"], False,
             "Generates ops/cv/swapnil_kumar_singh_cv.md directly from content/*.json so your CV never goes stale."),
            ("ci-verification-guard", "211-Test CI Guard", 1, "active", "Every push (Live)", ["Free LLM", "GitHub Actions"], False,
             f"Blocks any broken link, style violation, or failed physics invariant across Guard, RLVR, CoolOps, Adjoint-CHT, Ops, and {_WB_TOOL_COUNT} Workbench suites."),
        ],
    },
    {
        "code": "07",
        "id": "07-back-office-compliance",
        "name": "BACK-OFFICE & EU OPS",
        "short": "Back-Office",
        "color": "#c97b84",
        "description": "Built specifically for Florence, Italy: student-permit 20h/wk guard, cross-border billing, HPC compute tracking, and Forfettario ledger.",
        "agents": [
            ("visa-hour-cap-guard", "Visa 20h/wk Cap Guard", 1, "active", "Every run / log-hours", ["Free LLM", "SQLite"], False,
             "Track weekly and annual consulting hours against Italy's 20 hr/wk (1,040 hr/yr) student residence permit limit; alert at 75% and 90%."),
            ("invoice-and-vies-builder", "Invoice & VIES Builder", 3, "active", "On milestone sign-off", ["Free LLM", "SEPA / Wise"], True,
             "Prepare compliant EUR/USD B2B milestone invoices with EU VIES / outside-EU VAT wording verified by your Florence commercialista."),
            ("compute-expense-splitter", "HPC Compute Cost Splitter", 2, "active", "Per simulation sprint", ["Free LLM", "SQLite"], False,
             "Separate client-reimbursed AWS/cloud HPC compute costs from personal software overhead so net project margin stays exact."),
            ("polite-collections-agent", "Collections Reminder Agent", 3, "active", "7/14/30 days overdue", ["Free LLM", "Gmail IMAP"], True,
             "Draft calm, professional overdue invoice reminders for your approval before sending."),
            ("morning-inbox-triage", "Morning Inbox Triage", 2, "active", "Daily 08:15 CET", ["Free LLM", "Gmail CLI"], False,
             "Sort overnight Gmail messages into Paying Client, New Lead, Academic/Journal, and Noise so you protect deep-work mornings."),
            ("forfettario-revenue-ledger", "Forfettario & Tax Ledger", 2, "active", "Monthly", ["Free LLM", "SQLite"], False,
             "Track annual gross revenue against Italy's €85,000 Regime Forfettario threshold (5% flat tax post-graduation conversion) and organize receipts."),
        ],
    },
]

KNOWLEDGE_DOCS: list[tuple[str, str, str]] = [
    (
        "brand-voice.md",
        "Brand Voice & Style Gate",
        """# Brand Voice & Strict Honesty Policy (Read by All Agents)

## Core tone
- Write like a computational physicist speaking to senior engineers, CTOs, or research directors.
- Short, declarative sentences. Concrete equations, verified residuals, and explicit limits over adjectives.
- Never sound desperate for work. Never publish bargain hourly rates or discount banners on public pages.

## Hard rules (enforced via `tools/style_banned.txt`)
- Zero banned hype words (`delve`, `revolutionary`, `cutting-edge`, `world-class`, `seamless`, `leverage`, `billion-dollar`, `frontier`, `60 fps`, etc.).
- Zero exclamation marks. Zero emojis. Zero ALL-CAPS status words except real acronyms (`CFD`, `OpenFOAM`, `MCMC`, `RLVR`, `GCI`, `NDA`, `CET`).
- Never claim `"exact"` unless closed-form; never claim `"verified"` without a measured number and stated threshold.
- **Periastra CoolOps honesty rule:** Always state `PHYSICAL_FACILITY_VALIDATED = False` and `READ_ONLY_ADVISORY` default until Stage 3 physical rig / telemetry validation completes.
""",
    ),
    (
        "proof-matrix.md",
        "Verified Proof Matrix",
        """# Verified Proof Matrix (Public URLs & Measured Numbers)

Use **at most one** matching proof URL per outreach note.

| Buyer Problem | Best URL | Verified Proof Point |
| :--- | :--- | :--- |
| AI Post-Training / RLVR / Physics Evals | `https://www.swapnilsingh.co.in/rlvr.html` | `periastra-rlvr` on PyPI: 9 parametric physics environments, 5-gate IPT, 0/950 red-team cheats vs. 614/950 naive graders. |
| Liquid Cold-Plate / Thermal CHT / OpenFOAM | `https://www.swapnilsingh.co.in/projects/thermal-digital-twin.html` | Coupled FVM CHT + 5-member conservation-projected surrogate (0.057% energy balance error, <0.65 C Tj vs. OpenFOAM, 91.7% 95% Bayesian fault coverage). |
| Neural PDE / PINN Conservation & OOD Safety | `https://www.swapnilsingh.co.in/lawbench.html` | `periastra-guard`: 646 FVM runs, 2.7e-17 MAC curl divergence, 0/200 unsafe false clearances vs. 43/200 Soft-PINN. |
| Topology Optimisation & Discrete Adjoints | `https://www.swapnilsingh.co.in/workbench/adjoint-coldplate-topo.html` | `periastra-adjoint-cht`: 2D Darcy-Brinkman CHT reverse-mode adjoint verified against central FD (<1e-5). |
| Data-Center Direct Liquid Cooling (Stage 3 Partner) | `https://www.swapnilsingh.co.in/coolops.html` | `periastra-coolops` v0.9.0 (`PHYSICAL_FACILITY_VALIDATED = False`): read-only Modbus-TCP/Redfish shadow daemon, 0/10 faults rated healthy, 34/34 tests. |
| EV Battery Thermal & Phase-Change Cooling | `https://www.swapnilsingh.co.in/projects/battery-thermal-management.html` | 1 kW/cell liquid + PCM conjugate heat-transfer design holding 291.1 K steady state. |
| Structural FEA, Fatigue & CAD Optimisation | `https://www.swapnilsingh.co.in/projects/orthotic-systems.html` | Dassault Systemes Product Innovation Lab project: 5.5% mass reduction, >10^6 ASME S-N fatigue endurance. |
| Bayesian MCMC & Full-Covariance Inference | `https://www.swapnilsingh.co.in/projects/running-hubble.html` | Full-covariance MCMC across 3,714 supernovae with R-hat <= 1.002 and 2,000 covariance mock calibrations. |
| Technical Diligence Overview | `https://www.swapnilsingh.co.in/diligence.html` | Single executive page uniting all engines, test ledgers, and browser WebCrypto SHA-256 receipt verification. |
""",
    ),
    (
        "value-pricing-playbook.md",
        "Private Value-Pricing Playbook",
        """# Private Value-Pricing Playbook (Internal Only — Never Publish)

Pricing is always scoped privately after reviewing the client's governing equations, geometry, solver stack, and compute requirements.

## 2026 Market Reference Bands (Internal Anchors)
- **Async Scientific AI / Physics Task Evaluation:** $60 - $150 / hr (micro1 $440/task, OpenTrain AI, Mindrift, Alignerr, Surge AI — Mercor strictly excluded).
- **Programmatic RLVR Verifier & Multiphysics Architecture:** $150 - $250 / hr (custom GRPO/PDE verifiers, custom C++ OpenFOAM solvers, neural surrogates).
- **Fixed-Scope Technical Diagnostics (1-2 wks):** $2,500 - $8,000 (mesh-independence GCI proof, solver debugging, Bayesian calibration pipeline).
- **Fixed-Scope Surrogate / Multiphysics Build (3-6 wks):** $10,000 - $25,000+ (custom OpenFOAM/ANSYS pipeline + conservation-enforced surrogate + Docker handover).
- **Avoid:** Commodity <$75/hr CAD/CFD bidding wars.

## Compute & Payment Rules
- Heavy cloud HPC / GPU compute (AWS, Rescale, H100 clusters) is billed on client infrastructure or passed through explicitly — never silently absorbed into your fee.
- Standard milestone split: 50% kickoff deposit, 50% upon delivery of code, models, and technical walkthrough.
""",
    ),
    (
        "contracts-nda-ip.md",
        "Contracts, NDA & Open-Core IP",
        """# Contracts, Mutual NDA & Open-Core IP Policy

- **Confidentiality:** Offer a clean Mutual NDA before receiving proprietary CAD, meshes, sensor CSVs, or model checkpoints.
- **Client IP:** Clients receive 100% ownership of custom simulation cases, bespoke scripts, trained client surrogates, and written reports upon final payment.
- **Background / Open-Core IP:** Pre-existing open-source Periastra libraries (`periastra-coolops`, `periastra-rlvr`, `periastra-guard`, `periastra-adjoint-cht`) remain owned by Swapnil / Periastra Labs; clients receive full license to run and extend them on-premise.
- **Export Control:** Commercial and European R&D engagements only; no ITAR-controlled defense work.
""",
    ),
    (
        "florence-calendar-rules.md",
        "Florence CET Schedule & Compliance Rules",
        """# Florence (CET) Operating Schedule & Student-Permit Boundaries

- **Location & Timezone:** Florence, Italy (`Europe/Rome`, CET/CEST).
- **Protected Academic Blocks:** Keep University of Florence MS coursework, exams, and research seminars strictly protected.
- **Client Call Windows:** Tuesday & Thursday, `14:00 - 18:00 CET` (`08:00 - 12:00 EST` — clean overlap for both Europe and US East Coast).
- **Weekly Freelance Hour Guard:** Track consulting hours strictly against the Italian student residence permit boundary (`20 hrs/week`, `1,040 hrs/year`). Alert at `15 hrs/week` (75%) and hard-stop at `18 hrs/week` (90%).
- **Legal/Tax Action Item:** Confirm exact invoicing entity and *Partita IVA* / *Regime Forfettario* (5% flat tax up to €85k post-graduation conversion) with an English-speaking Florence *commercialista* before issuing domestic EU B2B invoices.
""",
    ),
    (
        "evolution-playbook.md",
        "Freelance-to-Company Evolution Rules",
        """# Evolution Playbook: Freelance Practice -> Studio -> Periastra Labs

1. **Stage 1 (Establish Credibility & Cash Flow):** Run Wave 1 + Wave 2 agents (15 min/day sign-off). Close high-rate AI physics verifier contracts and verified CFD/thermal sprints. Build public respect via twice-weekly verified engineering notes.
2. **Stage 2 (Productize Repeated Delivery):** Whenever two clients pay for the same workflow (e.g., OpenFOAM GCI automation, conserved surrogate training, or custom RLVR environments), codify it into Cluster `05-delivery-ops` and license it annually.
3. **Stage 3 (Hardware Proof & Scale):** Flip `PHYSICAL_FACILITY_VALIDATED = True` on `periastra-coolops` via a Stage 3 European HPC/rig partner, or scale `periastra-rlvr` into an enterprise scientific-AI platform. Expand this same SkillTree from 48 to 100+ agents as teammates join.
""",
    ),
]


def _default_hours_state() -> dict[str, Any]:
    return {
        "weekly_cap_hours": 20.0,
        "annual_cap_hours": 1040.0,
        "entries": [],
    }


NODE_ASSIGNMENTS: dict[str, str] = {
    "01-signal-radar": "Command Node",
    "02-peer-outreach": "Command Node",
    "03-scoping-deals": "Command Node",
    "04-technical-authority": "Command Node",
    "05-delivery-ops": "Compute Node",
    "06-proof-engine": "Compute Node + Cloud CI",
    "07-back-office-compliance": "Command Node",
    "knowledge": "Shared KB",
}

AGENT_NODE_OVERRIDES: dict[str, str] = {
    "micro-demo-generator": "Compute Node",
    "intake-webhook-triage": "Cloud Edge -> Command Node",
    "publishing-scheduler": "Cloud Workflow",
    "friday-status-memo": "Command + Compute",
    "case-study-and-referral": "Command Node",
    "hourly-website-autopilot": "Compute Node",
    "weekly-inspire-arxiv-sync": "Cloud CI",
    "pypi-drift-sentinel": "Cloud CI / Command Node",
    "cv-auto-exporter": "Command Node",
    "ci-verification-guard": "Cloud CI",
    "compute-expense-splitter": "Command + Compute",
}


def resolve_agent_node(cluster_id: str, agent_id: str) -> str:
    return AGENT_NODE_OVERRIDES.get(agent_id, NODE_ASSIGNMENTS.get(cluster_id, "Command Node"))


def _default_connections(ops_dir: pathlib.Path | None = None) -> list[dict[str, Any]]:
    gmail_ready = bool(ops_dir and (ops_dir / "inbox" / "gmail_snapshot.json").exists())
    gcal_ready = bool(ops_dir and (ops_dir / "dossiers" / "gcalendar_snapshot.json").exists())
    return [
        {"id": "laptop_a", "name": "Command Node", "category": "Primary", "status": "connected", "detail": "Client intake, scoping, publishing, billing & sign-off"},
        {"id": "laptop_b", "name": "Compute Node", "category": "Solvers", "status": "connected", "detail": "CoolOps, Guard, RLVR, Adjoint-CHT & hourly site builds"},
        {"id": "github", "name": "GitHub & ATS APIs", "category": "Free Live Radar", "status": "connected", "detail": "Ashby, Greenhouse, HN Algolia, GitHub Issues & CI"},
        {"id": "pypi", "name": "PyPI Registry", "category": "Packages", "status": "connected", "detail": "periastra-rlvr & periastra-coolops live"},
        {"id": "inspire", "name": "INSPIRE & arXiv", "category": "Research APIs", "status": "connected", "detail": "Author 2052015 sync + live arXiv Atom radar"},
        {"id": "sqlite", "name": "Local Ops Vault", "category": "Core State", "status": "connected", "detail": "Private SQLite pipeline + SHA-256 receipts"},
        {"id": "gmail", "name": "Gmail", "category": "Inbox", "status": "connected" if gmail_ready else "plugin_ready", "detail": "Live inbox triage, reply classification & alert ingest"},
        {"id": "gcalendar", "name": "Google Calendar", "category": "Scheduling", "status": "connected" if gcal_ready else "plugin_ready", "detail": "Florence CET availability & scoping calls"},
        {"id": "notion", "name": "Free Local KB", "category": "Playbooks", "status": "connected", "detail": "48 Markdown workflows + zero-cost publishing queue"},
        {"id": "zapier", "name": "Publishing Queue", "category": "Distribution", "status": "connected", "detail": "Zero-cost Tue/Thu 10:00 CET copy-ready schedule"},
        {"id": "stripe", "name": "SEPA / Wise Kit", "category": "Zero-Fee Billing", "status": "connected", "detail": "EU VIES & Non-EU B2B Markdown + HTML invoice kit"},
        {"id": "cloudflare", "name": "Cloudflare Worker", "category": "Intake Edge", "status": "plugin_ready", "detail": "Optional zero-cost contact.html webhook"},
    ]


def detect_node_id() -> str:
    return "laptop_b_macos" if sys.platform == "darwin" else "laptop_a_win"


def append_agent_log(
    ops_dir: pathlib.Path,
    agent_id: str,
    cluster: str,
    summary: str,
    status: str = "done",
    artifact_path: str = "",
    node_id: str | None = None,
) -> dict[str, Any]:
    ops_dir.mkdir(parents=True, exist_ok=True)
    nid = node_id or detect_node_id()
    log_file = ops_dir / f"agent_log_{nid}.jsonl"
    entry = {
        "timestamp": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "node": nid,
        "agent_id": agent_id,
        "cluster": cluster,
        "summary": summary,
        "status": status,
        "artifact_path": artifact_path,
    }
    with log_file.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def read_agent_log(ops_dir: pathlib.Path, limit: int = 40) -> list[dict[str, Any]]:
    files = sorted(ops_dir.glob("agent_log*.jsonl"))
    rows: list[dict[str, Any]] = []
    for log_file in files:
        if not log_file.exists():
            continue
        for line in log_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    rows.sort(key=lambda r: r.get("timestamp", ""))
    return list(reversed(rows[-limit:]))


def load_hours(ops_dir: pathlib.Path) -> dict[str, Any]:
    path = ops_dir / "hours.json"
    if not path.exists():
        return _default_hours_state()
    return json.loads(path.read_text(encoding="utf-8"))


def log_hours(ops_dir: pathlib.Path, hours: float, client: str, note: str, date_str: str | None = None) -> dict[str, Any]:
    ops_dir.mkdir(parents=True, exist_ok=True)
    data = load_hours(ops_dir)
    d = date_str or dt.date.today().isoformat()
    data["entries"].append(
        {
            "date": d,
            "hours": round(float(hours), 2),
            "client": client,
            "note": note,
        }
    )
    (ops_dir / "hours.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    summary = compute_hours_summary(data)
    status = "waiting_for_you" if summary["weekly_pct"] >= 75.0 else "done"
    append_agent_log(
        ops_dir,
        "visa-hour-cap-guard",
        "07-back-office-compliance",
        f"Logged {hours:.1f}h ({client}); week total {summary['this_week_hours']:.1f}/{summary['weekly_cap_hours']:.0f}h ({summary['weekly_pct']:.0f}%)",
        status=status,
    )
    return summary


def compute_hours_summary(data: dict[str, Any], today: dt.date | None = None) -> dict[str, Any]:
    ref = today or dt.date.today()
    iso_year, iso_week, _ = ref.isocalendar()
    week_sum = 0.0
    year_sum = 0.0
    for e in data.get("entries", []):
        try:
            ed = dt.date.fromisoformat(e["date"])
        except Exception:
            continue
        h = float(e.get("hours", 0.0))
        if ed.year == ref.year:
            year_sum += h
        ey, ew, _ = ed.isocalendar()
        if ey == iso_year and ew == iso_week:
            week_sum += h
    wcap = float(data.get("weekly_cap_hours", 20.0))
    ycap = float(data.get("annual_cap_hours", 1040.0))
    return {
        "this_week_hours": round(week_sum, 2),
        "weekly_cap_hours": wcap,
        "weekly_pct": round((week_sum / wcap) * 100.0, 1) if wcap > 0 else 0.0,
        "this_year_hours": round(year_sum, 2),
        "annual_cap_hours": ycap,
        "annual_pct": round((year_sum / ycap) * 100.0, 1) if ycap > 0 else 0.0,
    }


def _render_agent_markdown(cluster: dict[str, Any], agent: tuple[Any, ...]) -> str:
    aid, title, wave, status, trigger, tools, needs_yes, mission = agent
    tools_yaml = ", ".join(tools)
    node = resolve_agent_node(cluster["id"], aid)
    return "\n".join(
        [
            "---",
            f"id: {aid}",
            f"title: {title}",
            f"cluster: {cluster['id']}",
            f"runs_on: {node}",
            f"wave: {wave}",
            f"status: {status}",
            f"trigger: {trigger}",
            f"tools: [{tools_yaml}]",
            f"approval_required: {'true' if needs_yes else 'false'}",
            "reads: [knowledge/brand-voice.md, knowledge/proof-matrix.md, knowledge/florence-calendar-rules.md]",
            "---",
            "",
            f"# {title}",
            "",
            f"**Assigned Node:** `{node}`",
            "",
            "## Mission",
            mission,
            "",
            "## Operating constraints",
            "- Read `ops/skilltree/knowledge/brand-voice.md` before producing any external text.",
            "- Pass all outward-facing drafts through `tools/style_banned.txt` (zero violations required).",
            "- Never modify tracked files inside `thecosmologicalphysicist` during routine ops; write state only inside `ops/`.",
            f"- Human sign-off required before external action: **{'Yes (queues into Needs Your Yes)' if needs_yes else 'No (logs directly to Agent Log)'}**.",
            "",
            "## Outputs",
            "- Appends structured run receipt to per-node `ops/agent_log_<node>.jsonl` (conflict-free across Laptop A and Laptop B).",
            "- Updates `ops/pipeline.db` and refreshes `ops/dashboard.html`.",
            "",
        ]
    )


def bootstrap_skilltree(ops_dir: pathlib.Path, force: bool = False) -> dict[str, Any]:
    ops_dir.mkdir(parents=True, exist_ok=True)
    ops_workflow.init_db(ops_dir).close()

    skill_root = ops_dir / "skilltree"
    kb_dir = skill_root / "knowledge"
    kb_dir.mkdir(parents=True, exist_ok=True)

    created_files = 0
    total_files = 0

    for filename, _title, body in KNOWLEDGE_DOCS:
        total_files += 1
        target = kb_dir / filename
        if force or not target.exists():
            target.write_text(body.strip() + "\n", encoding="utf-8")
            created_files += 1

    for cluster in CLUSTERS:
        cdir = skill_root / cluster["id"]
        cdir.mkdir(parents=True, exist_ok=True)
        for agent in cluster["agents"]:
            total_files += 1
            target = cdir / f"{agent[0]}.md"
            if force or not target.exists():
                target.write_text(_render_agent_markdown(cluster, agent), encoding="utf-8")
                created_files += 1

    hours_path = ops_dir / "hours.json"
    if not hours_path.exists():
        hours_path.write_text(json.dumps(_default_hours_state(), indent=2) + "\n", encoding="utf-8")

    append_agent_log(
        ops_dir,
        "skilltree-bootstrap",
        "knowledge",
        f"Synchronized 8 clusters and {total_files} documented SkillTree workflows ({created_files} newly written)",
        status="done",
        artifact_path=str(skill_root),
    )

    state_path, dash_path = build_dashboard(ops_dir)
    return {
        "clusters": len(CLUSTERS) + 1,
        "total_workflows": total_files,
        "created_files": created_files,
        "state_path": str(state_path),
        "dashboard_path": str(dash_path),
    }


def approve_or_reject(ops_dir: pathlib.Path, table: str, item_id: int, decision: str) -> dict[str, Any]:
    if table not in {"opportunities", "brand_queue", "leads"}:
        raise ValueError(f"Unsupported table: {table}")
    if decision not in {"approved", "rejected"}:
        raise ValueError(f"Unsupported decision: {decision}")

    conn = ops_workflow.init_db(ops_dir)
    opp_row = None
    if table == "opportunities":
        opp_row = conn.execute("SELECT url, org, title FROM opportunities WHERE id = ?", (item_id,)).fetchone()
        if decision == "rejected":
            cur = conn.execute("UPDATE opportunities SET status = ?, crm_stage = 'archived' WHERE id = ?", (decision, item_id))
        else:
            cur = conn.execute("UPDATE opportunities SET status = ? WHERE id = ?", (decision, item_id))
    else:
        cur = conn.execute(f"UPDATE {table} SET status = ? WHERE id = ?", (decision, item_id))
    conn.commit()
    changed = cur.rowcount
    conn.close()
    if changed == 0:
        raise ValueError(f"Row id={item_id} not found in {table}")
    if table == "opportunities" and opp_row is not None and decision in {"rejected", "approved"}:
        ops_workflow.record_dismissed_opportunity(
            ops_dir,
            url=str(opp_row["url"] or ""),
            org=str(opp_row["org"] or ""),
            title=str(opp_row["title"] or ""),
            reason="reviewed" if decision == "approved" else "rejected",
        )

    append_agent_log(
        ops_dir,
        "human-signoff",
        "03-scoping-deals" if table != "brand_queue" else "04-technical-authority",
        f"Marked {table} #{item_id} as {decision}",
        status="done",
    )
    build_dashboard(ops_dir)
    return {"table": table, "id": item_id, "status": decision}


def run_morning_page(ops_dir: pathlib.Path, check_network_pypi: bool = False) -> dict[str, Any]:
    import periastra_workforce  # local module in tools/

    bootstrap_skilltree(ops_dir, force=False)

    r_cv = periastra_workforce.run_employee(ops_dir, "cv-auto-exporter", allow_network=False, rebuild_dash=False)
    r_brand = periastra_workforce.run_employee(ops_dir, "linkedin-x-drafter", allow_network=False, rebuild_dash=False)
    r_pypi = periastra_workforce.run_employee(ops_dir, "pypi-drift-sentinel", allow_network=check_network_pypi, rebuild_dash=False)
    r_visa = periastra_workforce.run_employee(ops_dir, "visa-hour-cap-guard", allow_network=False, rebuild_dash=False)
    r_pipe = periastra_workforce.run_employee(ops_dir, "pipeline-hygiene", allow_network=False, rebuild_dash=False)
    r_auto = periastra_workforce.run_employee(ops_dir, "hourly-website-autopilot", allow_network=False, rebuild_dash=False)
    extra_results: list[dict[str, Any]] = []
    if check_network_pypi:
        for aid in ("ai-rlvr-contract-scout", "cfd-thermal-rfp-scout", "morning-inbox-triage", "reply-classifier"):
            extra_results.append(periastra_workforce.run_employee(ops_dir, aid, allow_network=True, rebuild_dash=False))

    conn = ops_workflow.init_db(ops_dir)
    brand_drafts = conn.execute("SELECT COUNT(*) FROM brand_queue WHERE status = 'needs_review'").fetchone()[0]
    conn.close()

    hours_summary = compute_hours_summary(load_hours(ops_dir))
    state_path, dash_path = build_dashboard(ops_dir)
    return {
        "cv_exported": r_cv["artifact_path"],
        "brand_drafts": int(brand_drafts),
        "hours": hours_summary,
        "employee_results": [r_cv, r_brand, r_pypi, r_visa, r_pipe, r_auto, *extra_results],
        "state_path": str(state_path),
        "dashboard_path": str(dash_path),
    }


def _extract_clean_body(md_text: str) -> str:
    clean = re.sub(r"^---[\s\S]*?---\s*", "", md_text or "").strip()
    m = re.search(r"##\s*(?:Draft message[^\n]*|LinkedIn / X draft)\s*\n+([\s\S]*?)(?:\n+##\s|$)", clean, re.IGNORECASE)
    return (m.group(1) if m else clean).strip()


def _replace_draft_body_in_file(path: pathlib.Path, new_body: str) -> None:
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(new_body + "\n", encoding="utf-8")
        return
    txt = path.read_text(encoding="utf-8")
    m = re.search(r"(##\s*(?:Draft message[^\n]*|LinkedIn / X draft)\s*\n+)([\s\S]*?)(\n+##\s|$)", txt, re.IGNORECASE)
    if m:
        updated = txt[: m.start(2)] + new_body.strip() + "\n" + txt[m.end(2) :]
        path.write_text(updated, encoding="utf-8")
    else:
        path.write_text(new_body.strip() + "\n", encoding="utf-8")


def collect_os_state(ops_dir: pathlib.Path) -> dict[str, Any]:
    import periastra_engines  # local module in tools/
    import periastra_llm  # local module in tools/
    import periastra_proposals  # local module in tools/
    import periastra_workforce  # local module in tools/

    periastra_proposals._ensure_pov_column(ops_dir)
    conn = periastra_engines.init_engine_db(ops_dir)
    opps = [dict(r) for r in conn.execute("SELECT * FROM opportunities ORDER BY id DESC").fetchall()]
    for o in opps:
        pp = str(o.get("pov_path") or "")
        o["pov_url"] = f"/sows/{pathlib.Path(pp).name}" if (pp and pathlib.Path(pp).exists()) else ""
    leads = [dict(r) for r in conn.execute("SELECT * FROM leads ORDER BY id DESC").fetchall()]
    brands = [dict(r) for r in conn.execute("SELECT * FROM brand_queue ORDER BY id DESC").fetchall()]
    conn.close()

    telemetry = periastra_workforce.get_employee_telemetry(ops_dir)
    logs = read_agent_log(ops_dir, limit=60)
    hours_summary = compute_hours_summary(load_hours(ops_dir))
    skill_root = ops_dir / "skilltree"

    workflows_payload: list[dict[str, Any]] = []
    kb_items: list[dict[str, Any]] = []
    for filename, title, default_body in KNOWLEDGE_DOCS:
        fpath = skill_root / "knowledge" / filename
        text = fpath.read_text(encoding="utf-8") if fpath.exists() else default_body
        kb_items.append(
            {
                "id": filename.replace(".md", ""),
                "file": f"knowledge/{filename}",
                "title": title,
                "cluster": "knowledge",
                "status": "active",
                "wave": 1,
                "trigger": "Read by all agents",
                "approval_required": False,
                "executable": False,
                "content": text,
            }
        )
    workflows_payload.extend(kb_items)

    clusters_payload: list[dict[str, Any]] = []
    active_count = 0
    total_agents = 0
    employees_executed = 0
    total_employee_runs = 0
    failed_runs = 0
    needs_plugin_count = 0
    for c in CLUSTERS:
        agent_list = []
        for agent in c["agents"]:
            aid, title, wave, status, trigger, tools, needs_yes, mission = agent
            total_agents += 1
            if status == "active":
                active_count += 1
            tel = telemetry.get(aid, {})
            run_count = int(tel.get("run_count", 0))
            last_status = str(tel.get("last_status", "never"))
            if run_count > 0:
                employees_executed += 1
                total_employee_runs += run_count
            if last_status == "failed":
                failed_runs += 1
            elif last_status == "needs_plugin":
                needs_plugin_count += 1
            fpath = skill_root / c["id"] / f"{aid}.md"
            text = fpath.read_text(encoding="utf-8") if fpath.exists() else _render_agent_markdown(c, agent)
            item = {
                "id": aid,
                "file": f"{c['id']}/{aid}.md",
                "title": title,
                "cluster": c["id"],
                "runs_on": resolve_agent_node(c["id"], aid),
                "wave": wave,
                "status": status,
                "trigger": trigger,
                "tools": tools,
                "approval_required": needs_yes,
                "mission": mission,
                "executable": aid in periastra_workforce.AGENT_REGISTRY,
                "run_count": run_count,
                "last_run": tel.get("last_run", ""),
                "last_status": last_status,
                "last_duration_ms": int(tel.get("last_duration_ms", 0)),
                "last_summary": tel.get("last_summary", ""),
                "last_artifact": tel.get("last_artifact", ""),
                "last_receipt": tel.get("last_receipt", ""),
                "llm_engine": tel.get("llm_engine", ""),
                "content": text,
            }
            agent_list.append(item)
            workflows_payload.append(item)
        clusters_payload.append(
            {
                "code": c["code"],
                "id": c["id"],
                "name": c["name"],
                "short": c["short"],
                "color": c["color"],
                "description": c["description"],
                "agent_count": len(agent_list),
                "active_count": sum(1 for a in agent_list if a["status"] == "active"),
                "executed_count": sum(1 for a in agent_list if a["run_count"] > 0),
                "agents": agent_list,
            }
        )

    pending_approvals: list[dict[str, Any]] = []
    for o in opps:
        em_low = str(o.get("contact_email") or "").strip().lower()
        t_low = str(o.get("title") or "").lower()
        if (
            o["status"] == "needs_review"
            and o.get("crm_stage") != "archived"
            and em_low != "swapnilsingh.ph@gmail.com"
            and not any(p in t_low for p in ("periastra 09:00", "periastra 14:00", "periastra 19:00", "periastra live freelance", "periastra executive dispatch"))
        ):
            preview = ""
            if o.get("draft_path") and pathlib.Path(o["draft_path"]).exists():
                preview = pathlib.Path(o["draft_path"]).read_text(encoding="utf-8")
            clean_body = ops_workflow.sanitize_plain_text(_extract_clean_body(preview))
            pending_approvals.append(
                {
                    "table": "opportunities",
                    "id": o["id"],
                    "kind": "Outreach Draft",
                    "title": o["title"],
                    "org": o.get("org") or "",
                    "url": o.get("url") or "",
                    "proof_url": o.get("proof_url") or "",
                    "proof_title": o.get("proof_title") or "",
                    "fit_score": int(o.get("fit_score") or 0),
                    "contact_name": o.get("contact_name") or "",
                    "contact_email": o.get("contact_email") or "",
                    "contact_role": o.get("contact_role") or "",
                    "subject": o.get("subject") or o["title"][:64],
                    "crm_stage": o.get("crm_stage") or "signal",
                    "est_value_eur": int(o.get("est_value_eur") or 6000),
                    "gmail_draft_id": o.get("gmail_draft_id") or "",
                    "gmail_message_id": o.get("gmail_message_id") or "",
                    "opportunity_kind": o.get("opportunity_kind") or "consulting",
                    "draft_path": o.get("draft_path") or "",
                    "meta": f"{o['source']} · {o.get('org') or 'Direct'} · Fit {o['fit_score']}/100 · €{int(o.get('est_value_eur') or 6000):,}",
                    "cmd_approve": f'& "{sys.executable}" tools/periastra_os.py approve --table opportunities --id {o["id"]}',
                    "draft_body": clean_body,
                    "style_violations": ops_workflow.lint_text(clean_body),
                    "mx_verified": bool(o.get("mx_verified")),
                    "email_source": o.get("email_source") or "",
                    "last_critic_score": int(o.get("last_critic_score") or 0),
                    "pov_url": o.get("pov_url") or "",
                    "latest_trace": periastra_engines.get_latest_trace(ops_dir, int(o["id"])),
                    "preview": preview,
                }
            )
    for b in brands:
        if b["status"] == "needs_review":
            preview = ""
            if b.get("draft_path") and pathlib.Path(b["draft_path"]).exists():
                preview = pathlib.Path(b["draft_path"]).read_text(encoding="utf-8")
            clean_body = ops_workflow.sanitize_plain_text(_extract_clean_body(preview))
            pending_approvals.append(
                {
                    "table": "brand_queue",
                    "id": b["id"],
                    "kind": "Authority Post",
                    "title": b["title"],
                    "org": b.get("channel") or "linkedin",
                    "url": "",
                    "proof_url": "",
                    "proof_title": "",
                    "fit_score": 0,
                    "contact_name": "",
                    "contact_email": "",
                    "contact_role": "",
                    "subject": b["title"],
                    "crm_stage": "signal",
                    "est_value_eur": 0,
                    "gmail_draft_id": "",
                    "gmail_message_id": "",
                    "opportunity_kind": "authority",
                    "draft_path": b.get("draft_path") or "",
                    "meta": f"{b['channel']} · {b['source_ref']}",
                    "cmd_approve": f'& "{sys.executable}" tools/periastra_os.py approve --table brand_queue --id {b["id"]}',
                    "draft_body": clean_body,
                    "style_violations": ops_workflow.lint_text(clean_body),
                    "mx_verified": False,
                    "email_source": "",
                    "last_critic_score": 0,
                    "latest_trace": None,
                    "preview": preview,
                }
            )
    for l in leads:
        if l["status"] in {"new", "qualified", "sow_drafted"}:
            target = l.get("sow_path") or l.get("dossier_path") or ""
            preview = pathlib.Path(target).read_text(encoding="utf-8") if target and pathlib.Path(target).exists() else l["summary"]
            pending_approvals.append(
                {
                    "table": "leads",
                    "id": l["id"],
                    "kind": "Client Lead / SOW",
                    "title": f"{l['name']} ({l['org'] or l['domain']})",
                    "org": l.get("org") or "",
                    "url": "",
                    "proof_url": "",
                    "proof_title": "",
                    "fit_score": 0,
                    "contact_name": l["name"],
                    "contact_email": l["email"],
                    "contact_role": l["domain"],
                    "subject": f"Scope & Technical Brief — {l['org'] or l['name']}",
                    "crm_stage": "proposal_sow",
                    "est_value_eur": 12000,
                    "gmail_draft_id": "",
                    "gmail_message_id": "",
                    "opportunity_kind": "lead",
                    "draft_path": target,
                    "meta": f"{l['status']} · {l['domain']}",
                    "cmd_approve": f'& "{sys.executable}" tools/periastra_os.py approve --table leads --id {l["id"]}',
                    "draft_body": preview,
                    "style_violations": [],
                    "preview": preview,
                }
            )

    llm_status = periastra_llm.get_provider_status(ops_dir)
    fin_snap = _safe_finance_snapshot(ops_dir)
    fin_s = fin_snap.get("summary") or {}
    fin_b = fin_snap.get("buckets") or {}
    fx = float((fin_snap.get("settings") or {}).get("usd_to_eur") or 0.92)
    confirmed_fin_eur = int(round(float(fin_s.get("total_confirmed_eur") or 0.0)))
    signed_backlog_eur = int(round(float(fin_b.get("bucket_2_signed_backlog_usd") or 0.0) * fx))
    weighted_pipe_eur = int(round(float(fin_s.get("weighted_pipeline_usd") or 0.0) * fx))
    active_opps = [
        o
        for o in opps
        if o.get("crm_stage") != "archived"
        and o.get("status") not in ("rejected", "hr_redirect", "megacorp_w2_skip")
        and str(o.get("contact_email") or "").strip().lower() != "swapnilsingh.ph@gmail.com"
        and not any(
            p in str(o.get("title") or "").lower()
            for p in ("periastra 09:00", "periastra 14:00", "periastra 19:00", "periastra live freelance", "periastra executive dispatch")
        )
    ]
    # Honest pipeline EUR: signed backlog + probability-weighted real interviews & SENT outbound only (NEVER sum unsent cold scraped ads!)
    pipeline_eur = signed_backlog_eur + weighted_pipe_eur
    won_eur = confirmed_fin_eur + sum(int(o.get("est_value_eur") or 0) for o in active_opps if o.get("crm_stage") == "won")
    gmail_drafts_count = sum(1 for o in active_opps if (o.get("gmail_draft_id") or "").strip())
    contacts_found_count = sum(1 for o in active_opps if (o.get("contact_email") or "").strip())
    ceo_desk_payload: dict[str, Any] = {}
    try:
        import periastra_ceo_desk

        ceo_desk_payload = periastra_ceo_desk.compile_ceo_morning_desk(ops_dir, max_moves=4, allow_network=False)
    except Exception:
        ceo_desk_payload = {}

    return {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "owner": "Swapnil Kumar Singh",
        "brand": "Periastra SkillTree OS",
        "location": "Florence, Italy (CET)",
        "ceo_desk": ceo_desk_payload,
        "scoreboard": {
            "total_agents": total_agents,
            "active_agents": active_count,
            "knowledge_docs": len(kb_items),
            "opportunities_scored": len(active_opps),
            "active_leads": len(leads),
            "pipeline_eur": pipeline_eur,
            "signed_backlog_eur": signed_backlog_eur,
            "forecast_90d_base_usd": int(round(float(fin_b.get("forecast_90d_base_usd") or 0.0))),
            "forecast_90d_bear_usd": int(round(float(fin_b.get("forecast_90d_bear_usd") or 0.0))),
            "confirmed_cash_usd": round(float(fin_b.get("bucket_1_confirmed_cash_usd") or 0.0), 2),
            "single_platform_concentration_pct": float(fin_b.get("single_platform_concentration_pct") or 0.0),
            "won_eur": won_eur,
            "gmail_drafts_count": gmail_drafts_count,
            "contacts_found_count": contacts_found_count,
            "posts_queued": sum(1 for b in brands if b["status"] == "needs_review"),
            "posts_approved": sum(1 for b in brands if b["status"] == "approved"),
            "pending_signoffs": len(pending_approvals),
            "agent_runs": max(len(logs), total_employee_runs),
            "employees_executed": employees_executed,
            "total_employee_runs": total_employee_runs,
            "failed_runs": failed_runs,
            "needs_plugin_count": needs_plugin_count,
            "llm_ready": llm_status["llm_ready"],
            "llm_calls": llm_status["telemetry"]["total_calls"],
            "hours_week": hours_summary["this_week_hours"],
            "hours_week_cap": hours_summary["weekly_cap_hours"],
            "hours_week_pct": hours_summary["weekly_pct"],
            "hours_year": hours_summary["this_year_hours"],
            "hours_year_cap": hours_summary["annual_cap_hours"],
            "workbench_tools": get_workbench_tool_count(),
        },
        "workbench_tool_count": get_workbench_tool_count(),
        "connections": _default_connections(ops_dir),
        "clusters": clusters_payload,
        "knowledge": kb_items,
        "opportunities": opps[:80],
        "leads": leads[:40],
        "source_health": periastra_workforce.read_source_health(ops_dir),
        "physics_receipts": periastra_workforce.collect_physics_receipts(ops_dir),
        "live_runtime": periastra_workforce.get_live_runtime_status(),
        "llm": llm_status,
        "engines": periastra_engines.get_engine_status(ops_dir),
        "gmail_status": _safe_gmail_status(ops_dir),
        "autonomous_runs": _safe_autonomous_runs(ops_dir),
        "finance": fin_snap,
        "scientist_planner": _safe_scientist_planner(ops_dir),
        "vanguard_daily": _safe_vanguard_daily(ops_dir),
        "pillar_bots": _safe_pillar_bots(ops_dir),
        "cloud_heartbeat": _safe_cloud_heartbeat(ops_dir),
        "pending_approvals": pending_approvals,
        "agent_log": logs,
        "workflows": workflows_payload,
    }


def _safe_vanguard_daily(ops_dir: pathlib.Path) -> dict[str, Any]:
    try:
        import periastra_vanguard

        return periastra_vanguard.load_vanguard_state(ops_dir)
    except Exception:
        return {}


_LAST_CLOUD_PULL_AT: dict[str, float] = {}


def _maybe_pull_cloud_ephemeris(ops_dir: pathlib.Path, *, force: bool = False, min_interval_sec: float = 20.0) -> dict[str, Any]:
    """Pull latest cloud Ephemeris hours/outputs into local ops_dir (throttled & fail-safe offline)."""
    try:
        import time
        import periastra_scientist_bot

        key = str(ops_dir.resolve())
        now_t = time.monotonic()
        if not force and (now_t - _LAST_CLOUD_PULL_AT.get(key, 0.0)) < min_interval_sec:
            return {"ok": True, "cached": True}
        url, tok = periastra_scientist_bot.get_cloud_sync_config(ops_dir)
        if not url or not tok:
            return {"ok": False, "skipped": True}
        _LAST_CLOUD_PULL_AT[key] = now_t
        return periastra_scientist_bot.sync_scientist_with_cloud(ops_dir, mode="pull", timeout=4.5)
    except Exception as exc:
        return {"ok": False, "error": str(exc)[:160]}


def _safe_scientist_planner(ops_dir: pathlib.Path) -> dict[str, Any]:
    try:
        import periastra_scientist_bot

        return periastra_scientist_bot.load_scientist_state(ops_dir)
    except Exception:
        return {"meetings": [], "time_blocks": [], "study_tracks": [], "weekly_timetable": {}, "productivity_log": [], "notes": ""}


def _safe_pillar_bots(ops_dir: pathlib.Path) -> list[dict[str, Any]]:
    try:
        import periastra_notify

        return periastra_notify.get_pillar_bot_matrix(ops_dir)
    except Exception:
        return []


def _safe_cloud_heartbeat(ops_dir: pathlib.Path) -> dict[str, Any]:
    hb_p = ops_dir / "last_cloud_heartbeat.json"
    if hb_p.exists():
        try:
            raw = json.loads(hb_p.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                return raw
        except Exception:
            pass
    return {}


def _safe_gmail_status(ops_dir: pathlib.Path) -> dict[str, Any]:
    try:
        import periastra_gmail

        return periastra_gmail.get_gmail_connection_status(ops_dir)
    except Exception:
        return {"gmail_address": "swapnilsingh.ph@gmail.com", "smtp_ready": False, "imap_ready": False, "web_compose_ready": True}


def _safe_autonomous_runs(ops_dir: pathlib.Path) -> list[dict[str, Any]]:
    try:
        import periastra_agents

        return periastra_agents.list_autonomous_runs(ops_dir, limit=6)
    except Exception:
        return []


def _safe_finance_snapshot(ops_dir: pathlib.Path) -> dict[str, Any]:
    try:
        import periastra_finance
        return periastra_finance.build_finance_snapshot(ops_dir)
    except Exception:
        return {"summary": {}, "projects": [], "payouts": [], "monthly_projection": [], "five_year_projection": []}


def build_dashboard(ops_dir: pathlib.Path) -> tuple[pathlib.Path, pathlib.Path]:
    import periastra_dashboard  # local module in tools/

    ops_dir.mkdir(parents=True, exist_ok=True)
    state = collect_os_state(ops_dir)
    state_path = ops_dir / "os_state.json"
    state_path.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    dash_path = ops_dir / "dashboard.html"
    dash_path.write_text(periastra_dashboard.render_dashboard_html(state), encoding="utf-8")
    return state_path, dash_path


def dispatch_api_post(ops_dir: pathlib.Path, path: str, body: dict[str, Any]) -> tuple[int, dict[str, Any]]:
    import periastra_workforce  # local module in tools/

    try:
        if path == "/api/morning":
            res = run_morning_page(ops_dir, check_network_pypi=bool(body.get("check_pypi")))
            return 200, {"ok": True, "result": res, "state": collect_os_state(ops_dir)}
        if path == "/api/run-agent":
            agent_id = str(body.get("agent_id", "")).strip()
            allow_net = bool(body.get("allow_network", False))
            if not agent_id:
                return 400, {"error": "agent_id is required"}
            res = periastra_workforce.run_employee(ops_dir, agent_id, allow_network=allow_net, rebuild_dash=True)
            return 200, {"ok": True, "result": res, "state": collect_os_state(ops_dir)}
        if path == "/api/run-department":
            cluster_id = str(body.get("cluster_id", "")).strip()
            allow_net = bool(body.get("allow_network", False))
            if not cluster_id:
                return 400, {"error": "cluster_id is required"}
            res = periastra_workforce.run_department(ops_dir, cluster_id, allow_network=allow_net)
            return 200, {"ok": True, "result": res, "state": collect_os_state(ops_dir)}
        if path == "/api/run-workforce":
            wave_raw = body.get("wave", None)
            wave = int(wave_raw) if wave_raw is not None and str(wave_raw).strip() != "" else None
            allow_net = bool(body.get("allow_network", False))
            res = periastra_workforce.run_workforce(ops_dir, wave=wave, allow_network=allow_net)
            return 200, {"ok": True, "result": res, "state": collect_os_state(ops_dir)}
        if path == "/api/decision":
            res = approve_or_reject(
                ops_dir,
                str(body.get("table", "")),
                int(body.get("id", 0)),
                str(body.get("decision", "")),
            )
            return 200, {"ok": True, "result": res, "state": collect_os_state(ops_dir)}
        if path == "/api/opportunity":
            title = str(body.get("title", "")).strip()
            summary = str(body.get("summary", "")).strip()
            source = str(body.get("source", "Direct")).strip() or "Direct"
            org = str(body.get("org", "")).strip()
            url = str(body.get("url", "")).strip()
            if not title or not summary:
                return 400, {"error": "Title and summary are required"}
            res = ops_workflow.add_opportunity(ops_dir, source, title, summary, org=org, url=url)
            append_agent_log(
                ops_dir,
                "peer-note-drafter",
                "02-peer-outreach",
                f"Scored '{title}' ({res['fit_score']}/100) and drafted peer note",
                status="waiting_for_you" if res["fit_score"] >= 60 else "done",
                artifact_path=res["draft_path"],
            )
            build_dashboard(ops_dir)
            return 200, {"ok": True, "result": res, "state": collect_os_state(ops_dir)}
        if path == "/api/hours":
            hrs = float(body.get("hours", 0))
            client = str(body.get("client", "")).strip()
            note = str(body.get("note", "")).strip()
            if hrs <= 0 or not client:
                return 400, {"error": "Positive hours and client name are required"}
            res = log_hours(ops_dir, hrs, client, note)
            build_dashboard(ops_dir)
            return 200, {"ok": True, "result": res, "state": collect_os_state(ops_dir)}
        if path == "/api/edit-draft":
            table = str(body.get("table", "")).strip()
            item_id = int(body.get("id", 0))
            content = ops_workflow.sanitize_plain_text(str(body.get("content", "")))
            if table not in {"opportunities", "brand_queue", "leads"} or item_id <= 0:
                return 400, {"error": "Valid table and id are required"}
            conn = ops_workflow.init_db(ops_dir)
            col = "sow_path" if table == "leads" else "draft_path"
            row = conn.execute(f"SELECT {col} AS p FROM {table} WHERE id = ?", (item_id,)).fetchone()
            if table == "opportunities":
                if "contact_email" in body:
                    conn.execute("UPDATE opportunities SET contact_email = ? WHERE id = ?", (str(body["contact_email"]).strip(), item_id))
                if "subject" in body:
                    conn.execute("UPDATE opportunities SET subject = ? WHERE id = ?", (str(body["subject"]).strip(), item_id))
                conn.commit()
            conn.close()
            if not row or not row["p"]:
                return 404, {"error": "Draft file not found"}
            target = pathlib.Path(row["p"]).resolve()
            ops_root = ops_dir.resolve()
            if ops_root not in target.parents:
                return 403, {"error": "Draft path outside ops vault"}
            if bool(body.get("body_only", False)):
                _replace_draft_body_in_file(target, content)
            else:
                target.write_text(content, encoding="utf-8")
            violations = ops_workflow.lint_text(content)
            append_agent_log(
                ops_dir,
                "human-editor",
                "02-peer-outreach" if table == "opportunities" else "04-technical-authority",
                f"Saved {table} #{item_id} draft ({len(violations)} style warnings)",
                status="done",
                artifact_path=str(target),
            )
            build_dashboard(ops_dir)
            return 200, {"ok": True, "result": {"style_violations": violations}, "state": collect_os_state(ops_dir)}
        if path == "/api/crm-update":
            opp_id = int(body.get("id", 0))
            if opp_id <= 0:
                return 400, {"error": "Valid opportunity id is required"}
            conn = ops_workflow.init_db(ops_dir)
            fields: list[str] = []
            vals: list[Any] = []
            if "crm_stage" in body:
                stage = str(body["crm_stage"]).strip()
                if stage not in ops_workflow.CRM_STAGES:
                    conn.close()
                    return 400, {"error": f"Invalid crm_stage: {stage}"}
                fields.append("crm_stage = ?")
                vals.append(stage)
                if stage == "archived":
                    fields.append("status = ?")
                    vals.append("rejected")
                elif stage in {"sent", "call_booked", "proposal_sow", "won"}:
                    fields.append("status = ?")
                    vals.append("approved")
            for k in ("contact_name", "contact_email", "contact_role", "subject"):
                if k in body:
                    fields.append(f"{k} = ?")
                    vals.append(str(body[k] or "").strip())
            if "est_value_eur" in body:
                fields.append("est_value_eur = ?")
                vals.append(max(0, int(float(body["est_value_eur"] or 0))))
            if fields:
                vals.append(opp_id)
                conn.execute(f"UPDATE opportunities SET {', '.join(fields)} WHERE id = ?", vals)
                conn.commit()
            conn.close()
            build_dashboard(ops_dir)
            return 200, {"ok": True, "result": {"id": opp_id}, "state": collect_os_state(ops_dir)}
        if path == "/api/gmail-draft":
            import periastra_llm

            opp_id = int(body.get("id", 0))
            to_email = str(body.get("to_email", "")).strip()
            subject = str(body.get("subject", "")).strip()
            body_text = str(body.get("body", "")).strip()
            reply_msg_id = str(body.get("gmail_message_id", "")).strip()
            if opp_id > 0:
                conn = ops_workflow.init_db(ops_dir)
                row = conn.execute("SELECT * FROM opportunities WHERE id = ?", (opp_id,)).fetchone()
                conn.close()
                if row:
                    to_email = to_email or str(row["contact_email"] or "")
                    subject = subject or str(row["subject"] or row["title"])
                    reply_msg_id = reply_msg_id or str(row["gmail_message_id"] or "")
                    if not body_text and row["draft_path"] and pathlib.Path(row["draft_path"]).exists():
                        body_text = _extract_clean_body(pathlib.Path(row["draft_path"]).read_text(encoding="utf-8"))
                    if row["draft_path"] and body_text:
                        _replace_draft_body_in_file(pathlib.Path(row["draft_path"]), body_text)
            res = periastra_llm.create_real_gmail_draft(ops_dir, to_email, subject, body_text, reply_message_id=reply_msg_id)
            if opp_id > 0:
                conn = ops_workflow.init_db(ops_dir)
                conn.execute(
                    "UPDATE opportunities SET contact_email = ?, subject = ?, gmail_draft_id = ?, crm_stage = 'gmail_drafted' WHERE id = ?",
                    (to_email, subject, str(res.get("draft_id", "")), opp_id),
                )
                conn.commit()
                conn.close()
            append_agent_log(
                ops_dir,
                "peer-note-drafter",
                "02-peer-outreach",
                f"Created Gmail draft ({res['mode']}) for {to_email or reply_msg_id}: {subject[:42]}",
                status="done",
                artifact_path=res.get("body_file", ""),
            )
            build_dashboard(ops_dir)
            return 200, {"ok": True, "result": res, "state": collect_os_state(ops_dir)}
        if path == "/api/opportunity-to-lead":
            opp_id = int(body.get("id", 0))
            if opp_id <= 0:
                return 400, {"error": "Opportunity id is required"}
            conn = ops_workflow.init_db(ops_dir)
            opp = conn.execute("SELECT * FROM opportunities WHERE id = ?", (opp_id,)).fetchone()
            conn.close()
            if not opp:
                return 404, {"error": f"Opportunity #{opp_id} not found"}
            lead_res = ops_workflow.create_lead_dossier(
                ops_dir=ops_dir,
                name=str(opp["org"] or opp["source"] or "Technical Lead"),
                email=str(body.get("email") or "pending-contact@prospect.org"),
                domain=str(opp["matched_domains"] or "Multiphysics"),
                summary=f"{opp['title']} — {opp['summary']} ({opp['url'] or 'no url'})",
                org=str(opp["org"] or ""),
            )
            approve_or_reject(ops_dir, "opportunities", opp_id, "approved")
            append_agent_log(
                ops_dir,
                "pre-call-technical-dossier",
                "03-scoping-deals",
                f"Promoted opportunity #{opp_id} ({opp['org'] or opp['title']}) to active lead with dossier & SOW",
                status="waiting_for_you",
                artifact_path=lead_res["dossier_path"],
            )
            import periastra_llm

            if periastra_llm.get_provider_status(ops_dir)["llm_ready"]:
                try:
                    periastra_llm.llm_build_enterprise_battlecard(ops_dir, int(lead_res["lead_id"]))
                except Exception:
                    pass
            build_dashboard(ops_dir)
            return 200, {"ok": True, "result": lead_res, "state": collect_os_state(ops_dir)}
        if path == "/api/llm-config":
            import periastra_llm

            res = periastra_llm.save_secrets(ops_dir, body)
            build_dashboard(ops_dir)
            return 200, {"ok": True, "result": res, "state": collect_os_state(ops_dir)}
        if path == "/api/llm-test":
            import periastra_llm

            res = periastra_llm.generate_text(
                ops_dir,
                "llm-health-check",
                periastra_llm.DEEP_TECH_SYSTEM_PROMPT,
                "In one concise sentence, confirm readiness to draft deep-tech CFD, thermal, and RLVR technical outreach for Swapnil Kumar Singh.",
                max_tokens=90,
                enforce_style_gate=True,
            )
            if res is None:
                return 400, {"error": "No free LLM key configured yet. Paste a free Gemini, Groq, or OpenRouter key first."}
            return 200, {"ok": True, "result": res, "state": collect_os_state(ops_dir)}
        if path == "/api/llm-rewrite":
            import periastra_llm

            table = str(body.get("table", "")).strip()
            item_id = int(body.get("id", 0))
            tone = str(body.get("tone", "short")).strip() or "short"
            if table == "opportunities":
                res = periastra_llm.llm_rewrite_opportunity_draft(ops_dir, item_id, tone=tone)
            elif table == "brand_queue":
                res = periastra_llm.llm_rewrite_brand_draft(ops_dir, item_id)
            elif table == "leads":
                res = periastra_llm.llm_build_enterprise_battlecard(ops_dir, item_id)
            else:
                return 400, {"error": "Unsupported table for LLM rewrite"}
            build_dashboard(ops_dir)
            return 200, {"ok": True, "result": res, "state": collect_os_state(ops_dir)}
        if path == "/api/llm-rewrite-all":
            import periastra_llm

            if not periastra_llm.get_provider_status(ops_dir)["llm_ready"]:
                return 400, {"error": "Add a free Gemini, Groq, or OpenRouter API key in AI & Free SaaS Keys first."}
            conn = ops_workflow.init_db(ops_dir)
            opp_ids = [int(r["id"]) for r in conn.execute("SELECT id FROM opportunities WHERE status = 'needs_review' ORDER BY fit_score DESC LIMIT 8").fetchall()]
            brand_ids = [int(r["id"]) for r in conn.execute("SELECT id FROM brand_queue WHERE status = 'needs_review' ORDER BY id DESC LIMIT 4").fetchall()]
            conn.close()
            done = []
            for oid in opp_ids:
                done.append(periastra_llm.llm_rewrite_opportunity_draft(ops_dir, oid))
            for bid in brand_ids:
                done.append(periastra_llm.llm_rewrite_brand_draft(ops_dir, bid))
            build_dashboard(ops_dir)
            return 200, {"ok": True, "result": {"rewritten": len(done), "items": done}, "state": collect_os_state(ops_dir)}
        if path == "/api/hunter-search":
            import periastra_llm

            domain = str(body.get("domain", "")).strip()
            if not domain:
                return 400, {"error": "Company domain is required (e.g. proximafusion.com)"}
            res = periastra_llm.hunter_domain_search(ops_dir, domain)
            if not res.get("ok"):
                return 400, {"error": res.get("error", "Hunter search failed")}
            return 200, {"ok": True, "result": res, "state": collect_os_state(ops_dir)}
        if path == "/api/deep-research":
            import periastra_engines

            opp_id = int(body.get("id", 0))
            tone = str(body.get("tone", "short")).strip() or "short"
            allow_net = bool(body.get("allow_network", True))
            if opp_id <= 0:
                return 400, {"error": "Valid opportunity id is required"}
            res = periastra_engines.run_langgraph_prospect_agent(ops_dir, opp_id, tone=tone, allow_network=allow_net)
            append_agent_log(
                ops_dir,
                "langgraph-researcher",
                "02-peer-outreach",
                f"LangGraph ({res['engine']}) researched #{opp_id}: email={res['contact_email'] or 'n/a'} (MX={res['mx_verified']}), critic={res['critic_score']}/10",
                status="waiting_for_you",
            )
            build_dashboard(ops_dir)
            return 200, {"ok": True, "result": res, "state": collect_os_state(ops_dir)}
        if path == "/api/discover-contacts":
            import periastra_engines

            allow_net = bool(body.get("allow_network", True))
            res = periastra_engines.enrich_missing_contacts(ops_dir, allow_network=allow_net, limit=10)
            append_agent_log(
                ops_dir,
                "contact-mx-engine",
                "01-signal-radar",
                f"Contact/MX sweep: scanned {res['scanned']}, found {res['found_new_emails']} new emails, {res['mx_verified']} MX-verified",
                status="done",
            )
            build_dashboard(ops_dir)
            return 200, {"ok": True, "result": res, "state": collect_os_state(ops_dir)}
        if path == "/api/scheduler-toggle":
            import periastra_engines

            enabled = bool(body.get("enabled", True))
            sched = _get_or_create_scheduler(ops_dir)
            cfg = sched.start() if enabled else sched.stop()
            append_agent_log(
                ops_dir,
                "apscheduler-cron",
                "07-back-office-compliance",
                f"APScheduler weekday 08:30 Europe/Rome cron {'enabled' if cfg.get('enabled') else 'paused'} (next: {cfg.get('next_run_at') or 'paused'})",
                status="done",
            )
            build_dashboard(ops_dir)
            return 200, {"ok": True, "result": cfg, "state": collect_os_state(ops_dir)}
        if path == "/api/generate-pov":
            import periastra_proposals

            opp_id = int(body.get("id", 0))
            allow_net = bool(body.get("allow_network", True))
            if opp_id <= 0:
                return 400, {"error": "Valid opportunity id is required"}
            res = periastra_proposals.generate_pov_brief(ops_dir, opp_id, allow_network=allow_net)
            append_agent_log(
                ops_dir,
                "pov-sow-architect",
                "03-scoping-deals",
                f"Generated 1-page PoV Brief & SOW for #{opp_id} ({res['org']}, €{res['pov_fee_eur']:,})",
                status="waiting_for_you",
                artifact_path=res["pov_path"],
            )
            build_dashboard(ops_dir)
            return 200, {"ok": True, "result": res, "state": collect_os_state(ops_dir)}
        if path == "/api/run-radars":
            import periastra_radars

            allow_net = bool(body.get("allow_network", True))
            wave = str(body.get("wave", "all")).strip() or "all"
            if wave == "all":
                res = periastra_radars.run_all_high_budget_radars(ops_dir, allow_network=allow_net)
                lbl = "3-Wave Global Radars"
            else:
                res = periastra_radars.run_wave(ops_dir, wave=wave, allow_network=allow_net)
                lbl = f"Wave {res.get('wave', wave)} Radar"
            append_agent_log(
                ops_dir,
                "high-budget-radars",
                "01-signal-radar",
                f"{lbl}: {res['total_new_deals']} new opportunities, {res['contact_enrichment']['found_new_emails']} new MX emails",
                status="waiting_for_you" if res["total_new_deals"] > 0 else "done",
            )
            build_dashboard(ops_dir)
            return 200, {"ok": True, "result": res, "state": collect_os_state(ops_dir)}
        if path == "/api/index-memory":
            import periastra_memory

            allow_net = bool(body.get("allow_network", True))
            res = periastra_memory.index_portfolio_and_hooks(ops_dir, allow_network=allow_net)
            append_agent_log(
                ops_dir,
                "sqlite-vec-memory",
                "knowledge",
                f"Indexed {res['total_docs']} portfolio proofs & {res['winning_hooks']} winning hooks ({res['backend']})",
                status="done",
            )
            build_dashboard(ops_dir)
            return 200, {"ok": True, "result": res, "state": collect_os_state(ops_dir)}
        if path == "/api/poll-replies":
            import periastra_gmail

            rep = periastra_gmail.poll_imap_replies_for_crm(ops_dir)
            cad = periastra_gmail.check_followup_cadence(ops_dir)
            return 200, {"ok": True, "result": {"imap": rep, "followups": cad}, "state": collect_os_state(ops_dir)}
        if path == "/api/finance-project":
            import periastra_finance

            res = periastra_finance.add_or_update_project(ops_dir, body)
            append_agent_log(
                ops_dir,
                "forfettario-revenue-ledger",
                "07-back-office-compliance",
                f"Updated finance project '{res['name']}' ({res['status']}, contract=${res['total_contract_usd']:,.0f})",
                status="done",
            )
            build_dashboard(ops_dir)
            return 200, {"ok": True, "result": res, "state": collect_os_state(ops_dir)}
        if path == "/api/finance-payout":
            import periastra_finance

            res = periastra_finance.log_payout(ops_dir, body)
            append_agent_log(
                ops_dir,
                "forfettario-revenue-ledger",
                "07-back-office-compliance",
                f"Logged payout ${res.get('gross_usd', 0):,.2f} ({res.get('month_key', '')})",
                status="done",
            )
            build_dashboard(ops_dir)
            return 200, {"ok": True, "result": res, "state": collect_os_state(ops_dir)}
        if path == "/api/finance-expense":
            import periastra_finance

            res = periastra_finance.log_expense(ops_dir, body)
            append_agent_log(
                ops_dir,
                "forfettario-revenue-ledger",
                "07-back-office-compliance",
                f"Logged expense ${res.get('amount_usd', 0):,.2f} ({res.get('category', '')})",
                status="done",
            )
            build_dashboard(ops_dir)
            return 200, {"ok": True, "result": res, "state": collect_os_state(ops_dir)}
        if path == "/api/scientist-planner":
            import periastra_scientist_bot

            meta = body.get("_sync_meta") if isinstance(body.get("_sync_meta"), dict) else {}
            clean_body = {k: v for k, v in body.items() if k != "_sync_meta"}
            saved = periastra_scientist_bot.save_scientist_state(ops_dir, clean_body)
            cloud_res = periastra_scientist_bot.sync_scientist_with_cloud(
                ops_dir,
                mode="push",
                payload=saved,
                changed_day=str(meta.get("changed_day") or ""),
                changed_track=str(meta.get("changed_track") or ""),
                changed_at=int(meta.get("changed_at") or 0),
                deleted_ids=meta.get("deleted_ids") if isinstance(meta.get("deleted_ids"), list) else None,
            )
            if cloud_res.get("ok") and isinstance(cloud_res.get("scientist_planner"), dict):
                saved = cloud_res["scientist_planner"]
            build_dashboard(ops_dir)
            return 200, {"ok": True, "result": saved, "cloud_sync": cloud_res, "state": collect_os_state(ops_dir)}
        if path == "/api/scientist-productivity":
            import periastra_scientist_bot

            res = periastra_scientist_bot.log_productivity_entry(
                ops_dir,
                hours=float(body.get("hours") or 0.0),
                output=str(body.get("output") or ""),
                category=str(body.get("category") or "Deep Work"),
                date_str=str(body.get("date") or ""),
            )
            cloud_res = periastra_scientist_bot.sync_scientist_with_cloud(ops_dir, mode="push")
            build_dashboard(ops_dir)
            return 200, {"ok": True, "result": res, "cloud_sync": cloud_res, "state": collect_os_state(ops_dir)}
        if path == "/api/scientist-token":
            import periastra_scientist_bot

            res = periastra_scientist_bot.toggle_or_add_token(
                ops_dir,
                track_id=str(body.get("track_id") or ""),
                delta=float(body.get("delta") if body.get("delta") is not None else 1.0),
                date_str=str(body.get("date") or ""),
                output=str(body.get("output") or ""),
            )
            cloud_res = periastra_scientist_bot.sync_scientist_with_cloud(
                ops_dir,
                mode="push",
                changed_day=str(res.get("date") or ""),
                changed_track=str(res.get("track_id") or ""),
                changed_at=int(res.get("changed_at") or 0),
            )
            build_dashboard(ops_dir)
            return 200, {"ok": True, "result": res, "cloud_sync": cloud_res, "state": collect_os_state(ops_dir)}
        if path == "/api/cloud-sync-now":
            import periastra_scientist_bot

            res = _maybe_pull_cloud_ephemeris(ops_dir, force=True)
            if body.get("push_after_pull") and res.get("ok"):
                res = periastra_scientist_bot.sync_scientist_with_cloud(ops_dir, mode="push")
            build_dashboard(ops_dir)
            return 200, {"ok": bool(res.get("ok")), "cloud_sync": res, "state": collect_os_state(ops_dir)}
        if path == "/api/vanguard-refresh":
            import periastra_vanguard

            rep = periastra_vanguard.compile_vanguard_evening_report(
                ops_dir,
                allow_network=bool(body.get("allow_network", True)),
            )
            build_dashboard(ops_dir)
            return 200, {"ok": True, "result": rep, "state": collect_os_state(ops_dir)}
        if path == "/api/scientist-weekly-report":
            import periastra_scientist_bot

            rep = periastra_scientist_bot.compile_weekly_executive_report(ops_dir)
            return 200, {"ok": True, "result": rep, "state": collect_os_state(ops_dir)}
        if path == "/api/finance-settings":
            import periastra_finance

            cfg = periastra_finance.update_finance_settings(ops_dir, body)
            build_dashboard(ops_dir)
            return 200, {"ok": True, "result": cfg, "state": collect_os_state(ops_dir)}
        if path == "/api/finance-sync-gmail":
            import periastra_finance

            res = periastra_finance.sync_finance_from_gmail(ops_dir, allow_network=bool(body.get("allow_network", True)))
            build_dashboard(ops_dir)
            return 200, {"ok": True, "result": res, "state": collect_os_state(ops_dir)}
        if path == "/api/finance-cfo":
            import periastra_finance

            res = periastra_finance.ask_llm_cfo_review(ops_dir)
            return 200, {"ok": True, "result": res, "state": collect_os_state(ops_dir)}
        if path == "/api/gmail-connect":
            import periastra_gmail
            import periastra_llm

            addr = str(body.get("address") or "swapnilsingh.ph@gmail.com").strip()
            raw_pw = str(body.get("app_password") or "").replace(" ", "").strip()
            if not raw_pw:
                return 400, {"ok": False, "error": "Paste your 16-character Google App Password from myaccount.google.com/apppasswords."}
            if not periastra_gmail.is_valid_app_password(raw_pw):
                return 400, {
                    "ok": False,
                    "error": f"Invalid format ({len(raw_pw)} chars). A Google App Password is ALWAYS 16 alphanumeric characters (4 groups of 4 letters) from myaccount.google.com/apppasswords — not your regular Gmail password.",
                }
            periastra_llm.save_secrets(ops_dir, {"GMAIL_ADDRESS": addr, "GMAIL_APP_PASSWORD": raw_pw})
            test_res = periastra_gmail.test_gmail_smtp_connection(ops_dir)
            if not test_res.get("ok"):
                return 400, {"ok": False, "error": test_res.get("error", "Gmail SMTP verification failed"), "state": collect_os_state(ops_dir)}
            append_agent_log(
                ops_dir,
                "gmail-direct-send",
                "02-peer-outreach",
                f"Linked & verified Gmail SMTP direct send for {addr}",
                status="done",
            )
            build_dashboard(ops_dir)
            return 200, {"ok": True, "result": test_res, "state": collect_os_state(ops_dir)}
        if path == "/api/send-email":
            import periastra_gmail

            opp_id = int(body.get("id", 0) or 0)
            to_em = str(body.get("to") or body.get("to_email") or "").strip()
            subj = ops_workflow.sanitize_plain_text(str(body.get("subject", "")).strip())
            msg_body = ops_workflow.sanitize_plain_text(str(body.get("body", "")).strip())
            confirmed = bool(body.get("confirm", False))
            attach_pov = bool(body.get("attach_pov", True))
            if not confirmed:
                return 400, {"ok": False, "error": "Explicit human click confirmation (confirm=true) is required before sending any email."}
            if not to_em or not subj or not msg_body:
                return 400, {"ok": False, "error": "Recipient email, subject, and body are all required."}

            # Persist any inline edits to the opportunity & draft first
            att_path = ""
            if opp_id > 0:
                conn = ops_workflow.init_db(ops_dir)
                row = conn.execute("SELECT draft_path, pov_path, url, org, title FROM opportunities WHERE id = ?", (opp_id,)).fetchone()
                if row is not None:
                    if row["draft_path"]:
                        _replace_draft_body_in_file(pathlib.Path(row["draft_path"]), msg_body)
                    if attach_pov and row["pov_path"] and pathlib.Path(row["pov_path"]).exists():
                        att_path = str(row["pov_path"])
                    conn.execute("UPDATE opportunities SET contact_email = ?, subject = ? WHERE id = ?", (to_em, subj, opp_id))
                    conn.commit()
                conn.close()

            gstat = periastra_gmail.get_gmail_connection_status(ops_dir)
            if gstat.get("smtp_ready"):
                res = periastra_gmail.send_email_via_gmail_smtp(
                    ops_dir, to_email=to_em, subject=subj, body_text=msg_body, attachment_path=att_path
                )
                if not res.get("ok"):
                    return 400, {"ok": False, "error": res.get("error", "Gmail SMTP send failed"), "violations": res.get("violations", [])}
                if opp_id > 0:
                    ops_workflow.dismiss_opportunity(ops_dir, opp_id, reason="sent", hard_delete=False)
                append_agent_log(
                    ops_dir,
                    "gmail-direct-send",
                    "02-peer-outreach",
                    f"Sent human-approved email to {to_em} ({subj[:52]}) via Gmail SMTP",
                    status="done",
                )
                build_dashboard(ops_dir)
                return 200, {"ok": True, "result": res, "state": collect_os_state(ops_dir)}

            # Fallback when GMAIL_APP_PASSWORD is not yet saved: 1-click pre-filled Gmail Web Compose (zero copy-paste!)
            violations = ops_workflow.lint_text(f"{subj}\n{msg_body}")
            if re.search(r"\b(?:2[1-9]|[3-6]\d)\s*(?:h|hr|hrs|hours?)\s*(?:/|\s*per\s*|\s*)?(?:w|wk|week)", msg_body, flags=re.IGNORECASE):
                violations.append("exceeds Italy 20 hrs/week student permit cap")
            if violations:
                return 400, {"ok": False, "error": f"Blocked by style/compliance gate: {', '.join(violations)}", "violations": violations}
            compose_url = periastra_gmail.build_gmail_web_compose_url(to_em, subj, msg_body)
            if opp_id > 0:
                ops_workflow.dismiss_opportunity(ops_dir, opp_id, reason="sent", hard_delete=False)
            append_agent_log(
                ops_dir,
                "gmail-web-compose",
                "02-peer-outreach",
                f"Prepared 1-click Gmail Web Compose for {to_em} ({subj[:52]})",
                status="done",
            )
            build_dashboard(ops_dir)
            return 200, {
                "ok": True,
                "result": {"ok": True, "mode": "gmail_web_compose", "to": to_em, "subject": subj, "gmail_compose_url": compose_url},
                "state": collect_os_state(ops_dir),
            }
        if path == "/api/delete-opportunity":
            opp_id = int(body.get("id", 0) or 0)
            reason = str(body.get("reason", "deleted")).strip() or "deleted"
            if opp_id <= 0:
                return 400, {"error": "Valid opportunity id is required"}
            res = ops_workflow.dismiss_opportunity(ops_dir, opp_id, reason=reason, hard_delete=True)
            if not res.get("ok"):
                return 404, {"error": res.get("error", "Not found")}
            append_agent_log(
                ops_dir,
                "pipeline-hygiene",
                "03-scoping-deals",
                f"Deleted & permanently tombstoned opportunity #{opp_id} ({reason})",
                status="done",
            )
            build_dashboard(ops_dir)
            return 200, {"ok": True, "result": res, "state": collect_os_state(ops_dir)}
        if path == "/api/find-email":
            import periastra_radars

            opp_id = int(body.get("id", 0) or 0)
            allow_net = bool(body.get("allow_network", True))
            res = periastra_radars.discover_opportunity_emails(
                ops_dir, allow_network=allow_net, limit=1 if opp_id > 0 else 12, opp_id=opp_id if opp_id > 0 else None
            )
            append_agent_log(
                ops_dir,
                "contact-mx-engine",
                "01-signal-radar",
                f"Email discovery: scanned {res['scanned']}, found {res['found_new_emails']} emails ({res['mx_verified']} MX✓)",
                status="done",
            )
            build_dashboard(ops_dir)
            return 200, {"ok": True, "result": res, "state": collect_os_state(ops_dir)}
        if path == "/api/daily-refresh":
            import periastra_radars

            wave = str(body.get("wave", "auto")).strip() or "auto"
            allow_net = bool(body.get("allow_network", True))
            max_age = int(body.get("max_age_days", 7) or 7)
            res = periastra_radars.run_daily_refresh_protocol(ops_dir, wave=wave, allow_network=allow_net, max_age_days=max_age)
            net_h = res.get("network_health") or {}
            net_blocked = bool(net_h.get("network_blocked"))
            net_note = f" · NETWORK BLOCKED ({net_h.get('sample_error', 'offline')})" if net_blocked else ""
            append_agent_log(
                ops_dir,
                "daily-refresh-protocol",
                "01-signal-radar",
                f"Daily Refresh (Wave {res['wave']}): pruned {res['pruned']['total_pruned']} old/reviewed, queued {res['total_new_deals']} fresh gigs, found {res['contact_enrichment']['found_new_emails']} MX✓ emails{net_note}",
                status="waiting_for_you" if net_blocked else "done",
            )
            build_dashboard(ops_dir)
            return 200, {"ok": True, "result": res, "state": collect_os_state(ops_dir)}
        if path == "/api/run-six-agents":
            import periastra_cloud_agents

            wave = str(body.get("wave", "auto")).strip() or "auto"
            top_n = int(body.get("top_n", 2) or 2)
            allow_net = bool(body.get("allow_network", True))
            agents_arg = body.get("agents")
            agent_ids = [str(a).strip() for a in agents_arg if str(a).strip()] if isinstance(agents_arg, list) else None
            res = periastra_cloud_agents.run_six_agent_pipeline(
                ops_dir, wave=wave, top_n=top_n, allow_network=allow_net, agents=agent_ids
            )
            append_agent_log(
                ops_dir,
                "periastra-6-agents",
                "03-scoping-deals",
                f"6-Agent Pipeline (Wave {wave}): {res['agents_run']} agents executed, {res['total_tool_calls']} tool calls ({res['duration_ms']}ms)",
                status="done" if res.get("ok") else "waiting_for_you",
                artifact_path=res.get("brief_path", ""),
            )
            build_dashboard(ops_dir)
            return 200, {"ok": True, "result": res, "state": collect_os_state(ops_dir)}
        if path == "/api/autonomous-ceo":
            import periastra_agents

            mission = str(body.get("mission", "") or body.get("question", "")).strip()
            allow_net = bool(body.get("allow_network", True))
            max_steps = int(body.get("max_steps", 6) or 6)
            res = periastra_agents.run_ceo_supervisor_agent(ops_dir, mission=mission, allow_network=allow_net, max_steps=max_steps)
            append_agent_log(
                ops_dir,
                "autonomous-ceo-supervisor",
                "03-scoping-deals",
                f"Autonomous CEO ({res['engine']} · {res['provider']}:{res['model']}): {res['steps_count']} tool calls completed",
                status="done",
            )
            build_dashboard(ops_dir)
            return 200, {"ok": True, "result": res, "state": collect_os_state(ops_dir)}
        if path == "/api/autonomous-bid":
            import periastra_agents

            opp_id = int(body.get("id", 0) or 0)
            allow_net = bool(body.get("allow_network", True))
            if opp_id <= 0:
                return 400, {"error": "Valid opportunity id is required"}
            res = periastra_agents.run_autonomous_bid_agent(ops_dir, opp_id=opp_id, allow_network=allow_net)
            append_agent_log(
                ops_dir,
                "autonomous-bid-agent",
                "02-peer-outreach",
                f"Autonomous Bid Agent on #{opp_id} ({res.get('provider')}:{res.get('model')}): {res.get('steps_count', 0)} tool calls",
                status="waiting_for_you",
            )
            build_dashboard(ops_dir)
            return 200, {"ok": True, "result": res, "state": collect_os_state(ops_dir)}
        if path == "/api/llm-ask":
            import periastra_llm

            question = str(body.get("question", "")).strip()
            if not question:
                return 400, {"error": "Prompt question is required"}
            st = collect_os_state(ops_dir)
            opps_brief = "\n".join(f"- [{o['fit_score']}/100] {o['org']}: {o['title']} ({o['source']})" for o in st["opportunities"][:8])
            res = periastra_llm.generate_text(
                ops_dir,
                "ceo-strategist",
                periastra_llm.DEEP_TECH_SYSTEM_PROMPT,
                f"Current live pipeline:\n{opps_brief}\n\nOwner question: {question}\n\nRespond with a sharp, concrete, revenue-focused engineering GTM answer.",
                max_tokens=700,
                enforce_style_gate=True,
            )
            if res is None:
                return 400, {"error": "Add a free Gemini, Groq, or OpenRouter API key in AI & Free SaaS Keys first."}
            return 200, {"ok": True, "result": res, "state": collect_os_state(ops_dir)}
        return 404, {"error": "Not found"}
    except Exception as exc:
        return 400, {"error": str(exc)}


_ACTIVE_SCHEDULERS: dict[str, Any] = {}


def _get_or_create_scheduler(ops_dir: pathlib.Path) -> Any:
    import periastra_engines
    import periastra_gmail
    import periastra_memory
    import periastra_radars

    key = str(ops_dir.resolve())
    if key not in _ACTIVE_SCHEDULERS:
        def _daily_job() -> str:
            import socket
            import time
            import periastra_digest

            # Wait briefly for DNS/Wi-Fi on laptop wake-from-sleep catch-up
            dns_ok = False
            for _attempt in range(3):
                try:
                    socket.getaddrinfo("api.ashbyhq.com", 443)
                    dns_ok = True
                    break
                except OSError:
                    time.sleep(3)

            dig = periastra_digest.generate_short_executive_digest(
                ops_dir, sync_gmail=False, run_sweep=False, wave="auto", run_radar=dns_ok, email_self=dns_ok
            )
            imap_note = "imap_skipped"
            if dns_ok and periastra_gmail.get_gmail_connection_status(ops_dir).get("imap_ready"):
                try:
                    rep = periastra_gmail.poll_imap_replies_for_crm(ops_dir)
                    imap_note = f"{rep.get('matched_replies', 0)} IMAP replies"
                except Exception as exc:
                    imap_note = f"IMAP err: {str(exc)[:60]}"
            em_deliv = dig.get("email_delivery") or {}
            em_s = "emailed" if em_deliv.get("sent") else str(em_deliv.get("mode") or "saved")
            net_s = "ok" if dns_ok else "offline/no-DNS"
            return f"Wave {dig.get('wave')} ({net_s}, {em_s}): {dig['counts']['total_live']} active gigs, +{dig['radar'].get('total_new_deals', 0)} new, {imap_note}"

        _ACTIVE_SCHEDULERS[key] = periastra_engines.PeriastraScheduler(ops_dir, _daily_job)
    return _ACTIVE_SCHEDULERS[key]


def create_dashboard_server(ops_dir: pathlib.Path, host: str = "127.0.0.1", port: int = 8787, access_token: str = "") -> ThreadingHTTPServer:
    import hmac
    from http.cookies import SimpleCookie
    import urllib.parse
    import periastra_dashboard  # local module in tools/
    import periastra_llm

    bootstrap_skilltree(ops_dir, force=False)
    _get_or_create_scheduler(ops_dir)
    req_token = (access_token or (periastra_llm.load_secrets(ops_dir).get("PERIASTRA_ACCESS_TOKEN", "") if host != "127.0.0.1" else "")).strip()
    allowed_hosts = {"127.0.0.1", "localhost", "::1", "[::1]"}
    if host and host not in ("0.0.0.0", "::"):
        allowed_hosts.add(host.lower())

    class Handler(BaseHTTPRequestHandler):
        def _send_security_headers(self) -> None:
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Cross-Origin-Resource-Policy", "same-origin")

        def _extract_hostname(self, host_hdr: str) -> str:
            h = (host_hdr or "").strip().lower()
            if h.startswith("["):
                return h.split("]", 1)[0] + "]"
            return h.split(":", 1)[0]

        def _check_host(self) -> bool:
            host_hdr = self.headers.get("Host", "")
            if not host_hdr:
                return True
            hname = self._extract_hostname(host_hdr)
            if host in ("0.0.0.0", "::"):
                return True
            if hname in allowed_hosts:
                return True
            self._send_json(403, {"error": "Forbidden host header (DNS rebinding protection)."})
            return False

        def _check_csrf(self) -> bool:
            sfs = (self.headers.get("Sec-Fetch-Site") or "").strip().lower()
            if sfs == "cross-site":
                self._send_json(403, {"error": "Cross-site POST blocked (CSRF protection)."})
                return False
            origin = (self.headers.get("Origin") or "").strip()
            if origin:
                try:
                    parsed = urllib.parse.urlparse(origin)
                    o_host = (parsed.hostname or "").lower()
                    req_host = self._extract_hostname(self.headers.get("Host", "")) or host.lower()
                    if o_host not in allowed_hosts and o_host != req_host:
                        self._send_json(403, {"error": "Cross-origin POST blocked (CSRF protection)."})
                        return False
                except Exception:
                    self._send_json(403, {"error": "Invalid Origin header."})
                    return False
            return True

        def _query_token(self) -> str:
            try:
                qs = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query)
                vals = qs.get("token") or []
                return str(vals[0] if vals else "").strip()
            except Exception:
                return ""

        def _check_auth(self) -> bool:
            if not self._check_host():
                return False
            if not req_token:
                return True
            auth_h = self.headers.get("Authorization", "").strip()
            if auth_h.startswith("Bearer ") and hmac.compare_digest(auth_h[7:].strip(), req_token):
                return True
            cookie_h = self.headers.get("Cookie", "")
            if cookie_h:
                jar: SimpleCookie[str] = SimpleCookie()
                try:
                    jar.load(cookie_h)
                    morsel = jar.get("periastra_tok")
                    if morsel and hmac.compare_digest(morsel.value, req_token):
                        return True
                except Exception:
                    pass
            qtok = self._query_token()
            if qtok and hmac.compare_digest(qtok, req_token):
                return True
            self._send_json(401, {"error": "Unauthorized — append ?token=<PERIASTRA_ACCESS_TOKEN> for remote/Tailscale access."})
            return False

        def _send_json(self, code: int, payload: Any) -> None:
            raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self._send_security_headers()
            self.end_headers()
            self.wfile.write(raw)

        def _send_html(self, code: int, html: str, set_cookie: str = "") -> None:
            raw = html.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self._send_security_headers()
            if set_cookie:
                self.send_header("Set-Cookie", set_cookie)
            self.end_headers()
            self.wfile.write(raw)

        def _read_json(self) -> dict[str, Any]:
            try:
                length = int(self.headers.get("Content-Length", "0"))
            except ValueError as exc:
                raise ValueError("Invalid Content-Length header") from exc
            if length < 0 or length > 256_000:
                raise ValueError("Request body exceeds 256 KB limit")
            if length == 0:
                return {}
            parsed = json.loads(self.rfile.read(length).decode("utf-8"))
            if not isinstance(parsed, dict):
                raise ValueError("JSON payload must be an object")
            return parsed

        def log_message(self, fmt: str, *args: Any) -> None:
            return

        def do_GET(self) -> None:  # noqa: N802
            path = self.path.split("?")[0]
            if path == "/health":
                if not self._check_host():
                    return
                self._send_json(200, {"ok": True, "node": detect_node_id()})
                return
            if not self._check_auth():
                return
            qtok = self._query_token()
            cookie_hdr = f"periastra_tok={req_token}; HttpOnly; SameSite=Strict; Path=/" if (req_token and qtok and hmac.compare_digest(qtok, req_token)) else ""
            if path in ("/", "/index.html", "/dashboard.html"):
                _maybe_pull_cloud_ephemeris(ops_dir, force=False)
                state = collect_os_state(ops_dir)
                self._send_html(200, periastra_dashboard.render_dashboard_html(state), set_cookie=cookie_hdr)
                return
            if path.startswith("/assets/"):
                rel = path.lstrip("/")
                asset_root = (ROOT / "assets").resolve()
                asset_file = (ROOT / rel).resolve()
                if asset_root in asset_file.parents and asset_file.is_file():
                    suffix = asset_file.suffix.lower()
                    ctype = {
                        ".jpg": "image/jpeg",
                        ".jpeg": "image/jpeg",
                        ".png": "image/png",
                        ".webp": "image/webp",
                        ".svg": "image/svg+xml",
                        ".woff": "font/woff",
                        ".woff2": "font/woff2",
                        ".css": "text/css; charset=utf-8",
                        ".js": "application/javascript; charset=utf-8",
                    }.get(suffix, "application/octet-stream")
                    raw = asset_file.read_bytes()
                    self.send_response(200)
                    self.send_header("Content-Type", ctype)
                    self.send_header("Content-Length", str(len(raw)))
                    self.send_header("Cache-Control", "public, max-age=3600")
                    self._send_security_headers()
                    self.end_headers()
                    self.wfile.write(raw)
                    return
                self._send_json(404, {"error": "Asset not found"})
                return
            if path.startswith("/sows/") and path.endswith(".html"):
                fname = pathlib.Path(path).name
                sow_file = (ops_dir / "sows" / fname).resolve()
                sow_root = (ops_dir / "sows").resolve()
                if sow_root in sow_file.parents and sow_file.exists():
                    self._send_html(200, sow_file.read_text(encoding="utf-8"))
                    return
                self._send_json(404, {"error": "PoV Brief not found"})
                return
            if path == "/api/state":
                _maybe_pull_cloud_ephemeris(ops_dir, force=False)
                self._send_json(200, collect_os_state(ops_dir))
                return
            if path == "/api/live-status":
                import periastra_workforce  # local module in tools/

                self._send_json(200, periastra_workforce.get_live_runtime_status())
                return
            self._send_json(404, {"error": "Not found"})

        def do_POST(self) -> None:  # noqa: N802
            if not self._check_auth():
                return
            if not self._check_csrf():
                return
            path = self.path.split("?")[0]
            try:
                body = self._read_json()
            except Exception as exc:
                self._send_json(400, {"error": str(exc)})
                return
            code, payload = dispatch_api_post(ops_dir, path, body)
            self._send_json(code, payload)

    return ThreadingHTTPServer((host, port), Handler)


def serve_dashboard(ops_dir: pathlib.Path, host: str = "127.0.0.1", port: int = 8787, open_browser: bool = False) -> None:
    import errno
    import socket

    url = f"http://{host}:{port}/"
    # Pre-check whether another instance is already listening (Windows SO_REUSEADDR allows double-bind without error)
    try:
        with socket.create_connection((host, port), timeout=0.4):
            print(f"Periastra SkillTree OS Command Center already running at {url} — exiting cleanly.", flush=True)
            return
    except OSError:
        pass
    try:
        server = create_dashboard_server(ops_dir, host=host, port=port)
    except OSError as exc:
        if exc.errno in (errno.EADDRINUSE, 10048, 48, 98):
            print(f"Periastra SkillTree OS Command Center already running at {url} — exiting cleanly.", flush=True)
            return
        raise
    print(f"Periastra SkillTree OS Command Center live at {url} (Ctrl+C to stop)", flush=True)
    if open_browser:
        try:
            webbrowser.open(url)
        except Exception:
            pass
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Periastra SkillTree OS Orchestrator (private ops/).")
    parser.add_argument("--ops-dir", type=pathlib.Path, default=ROOT / "ops")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_boot = sub.add_parser("bootstrap", help="Create all 8 clusters (48 .md files) and build ops/dashboard.html.")
    p_boot.add_argument("--force", action="store_true", help="Overwrite existing .md files.")

    p_morn = sub.add_parser("run-morning", help="Execute Wave 1 Morning Page agents and refresh dashboard.")
    p_morn.add_argument("--check-pypi", action="store_true", help="Also query live PyPI API.")

    p_ag = sub.add_parser("run-agent", help="Execute a single employee agent with SHA-256 receipt.")
    p_ag.add_argument("--id", required=True, help="Employee agent_id (e.g. micro-demo-generator).")
    p_ag.add_argument("--network", action="store_true", help="Allow live outbound API calls (arXiv, GitHub, INSPIRE, PyPI).")

    p_dept = sub.add_parser("run-department", help="Execute every employee in a department cluster.")
    p_dept.add_argument("--cluster", required=True, help="Cluster id (e.g. 05-delivery-ops).")
    p_dept.add_argument("--network", action="store_true", help="Allow live outbound API calls.")

    p_wf = sub.add_parser("run-workforce", help="Execute all 42 employees (or filter by --wave 1|2|3).")
    p_wf.add_argument("--wave", type=int, choices=[1, 2, 3], default=None)
    p_wf.add_argument("--network", action="store_true", help="Allow live outbound API calls.")

    sub.add_parser("build-dashboard", help="Rebuild ops/os_state.json and ops/dashboard.html from current state.")

    p_srv = sub.add_parser("serve", help="Run the interactive local Command Center HTTP server.")
    p_srv.add_argument("--host", default="127.0.0.1")
    p_srv.add_argument("--port", type=int, default=8787)
    p_srv.add_argument("--open", action="store_true", help="Open the dashboard in the default browser.")

    p_hrs = sub.add_parser("log-hours", help="Log billable consulting hours against the 20h/wk Florence student-permit cap.")
    p_hrs.add_argument("--hours", type=float, required=True)
    p_hrs.add_argument("--client", required=True)
    p_hrs.add_argument("--note", default="")
    p_hrs.add_argument("--date", default=None)

    p_app = sub.add_parser("approve", help="Approve a pending item in the Needs Your Yes queue.")
    p_app.add_argument("--table", required=True, choices=["opportunities", "brand_queue", "leads"])
    p_app.add_argument("--id", type=int, required=True)

    p_rej = sub.add_parser("reject", help="Reject/skip a pending item in the Needs Your Yes queue.")
    p_rej.add_argument("--table", required=True, choices=["opportunities", "brand_queue", "leads"])
    p_rej.add_argument("--id", type=int, required=True)

    args = parser.parse_args(argv)
    if args.cmd == "bootstrap":
        print(json.dumps(bootstrap_skilltree(args.ops_dir, force=args.force), indent=2))
        return 0
    if args.cmd == "run-morning":
        print(json.dumps(run_morning_page(args.ops_dir, check_network_pypi=args.check_pypi), indent=2))
        return 0
    if args.cmd == "run-agent":
        import periastra_workforce

        print(json.dumps(periastra_workforce.run_employee(args.ops_dir, args.id, allow_network=args.network), indent=2))
        return 0
    if args.cmd == "run-department":
        import periastra_workforce

        print(json.dumps(periastra_workforce.run_department(args.ops_dir, args.cluster, allow_network=args.network), indent=2))
        return 0
    if args.cmd == "run-workforce":
        import periastra_workforce

        print(json.dumps(periastra_workforce.run_workforce(args.ops_dir, wave=args.wave, allow_network=args.network), indent=2))
        return 0
    if args.cmd == "build-dashboard":
        sp, dp = build_dashboard(args.ops_dir)
        print(json.dumps({"state_path": str(sp), "dashboard_path": str(dp)}, indent=2))
        return 0
    if args.cmd == "serve":
        serve_dashboard(args.ops_dir, host=args.host, port=args.port, open_browser=args.open)
        return 0
    if args.cmd == "log-hours":
        print(json.dumps(log_hours(args.ops_dir, args.hours, args.client, args.note, args.date), indent=2))
        return 0
    if args.cmd == "approve":
        print(json.dumps(approve_or_reject(args.ops_dir, args.table, args.id, "approved"), indent=2))
        return 0
    if args.cmd == "reject":
        print(json.dumps(approve_or_reject(args.ops_dir, args.table, args.id, "rejected"), indent=2))
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
