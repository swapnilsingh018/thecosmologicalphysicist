#!/usr/bin/env python3
"""Private operations CLI for applying, scheduling, authority branding, and SOWs.

Zero external dependencies (Python 3.10+ stdlib + SQLite).
All state and drafts are written inside `.gitignore`-d `ops/` so the public
repository working tree stays clean for the hourly website autopilot.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import re
import sqlite3
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parents[1]
STYLE_BANNED_PATH = ROOT / "tools" / "style_banned.txt"
AUTOPILOT_LOG_PATH = ROOT / "tools" / "autopilot-log.md"
PROJECTS_PATH = ROOT / "content" / "projects.json"
LAB_PATH = ROOT / "content" / "periastra_lab.json"
SITE_ORIGIN = "https://www.swapnilsingh.co.in"

ALLOWED_ACRONYMS = {
    "OPENFOAM", "ANSYS", "COMSOL", "PYTORCH", "NUMPY", "SCIPY", "SYMPY",
    "CUDA", "NVIDIA", "JEDEC", "MODBUS", "REDFISH", "SQLITE", "DOCKER",
    "LINUX", "PYTHON", "GITHUB", "ARXIV", "INSPIRE", "ORCID", "HTTPS",
    "SHAP", "MCMC", "RLVR", "GRPO", "PINN", "FVM", "FEM", "CFD", "FEA",
    "CHT", "MHD", "HBM", "HBM4", "OOD", "IPT", "GCI", "ASME", "ISO",
    "NDA", "SOW", "CET", "UTC", "EUR", "USD", "API", "CLI", "JSON",
    "HTML", "PDF", "CAD", "STEP", "TPMS", "TSV", "CDU", "DLC", "PUE",
    "PCM", "HTS", "NZP", "LBM", "TRT", "BGK", "TVD", "UDS", "HLLC",
    "MUSCL", "RK4", "DESI", "JWST", "NAOJ", "ENEA", "NTHU", "TEEP",
    "FRSA", "FLRW", "LCDM", "SUGRA", "GUP", "MAC", "POD", "RBF",
    "SHA", "WAL", "CPU", "GPU", "HPC", "AI", "ML", "ODE", "PDE",
    "UQ", "CV", "PI", "VP", "CTO", "CEO", "EV", "LEO", "RF", "EMEA", "AMER", "AUROC", "PHYSICAL", "VALIDATED", "ADVISORY",
}

DOMAIN_SIGNALS: list[tuple[str, int, tuple[str, ...]]] = [
    ("cfd_openfoam", 26, ("openfoam", "cfd", "navier-stokes", "turbulence", "rans", "les", "mesh", "fluent", "comsol", "fluid dynamics", "aerodynamics", "multiphysics", "simulation engineer", "numerical solver")),
    ("thermal_cht", 26, ("thermal", "heat transfer", "conjugate", "cold plate", "cold-plate", "liquid cooling", "hbm", "battery", "pcm", "cooling", "cdu", "datacenter", "data center", "data centre", "thermodynamics", "immersion")),
    ("fea_topo", 22, ("fea", "finite element", "stress", "fatigue", "topology", "adjoint", "structural", "solidworks", "ansys", "cae", "computational mechanics")),
    ("bayesian_uq", 22, ("bayesian", "mcmc", "emcee", "pymc", "cobaya", "uncertainty", "uq", "conformal", "covariance", "posterior", "inference", "statistical physics")),
    ("sciml_surrogate", 26, ("surrogate", "digital twin", "pinn", "neural operator", "fno", "physics-informed", "conservation", "pde", "jax", "pytorch", "physics ai", "physics-ai", "scientific ml", "scientific computing", "computational physics", "physicist")),
    ("rlvr_evals", 28, ("rlvr", "grpo", "verifier", "verifiers", "reward hacking", "post-training", "physics benchmark", "scientific ai", "trl", "reinforcement learning", "reasoning", "stem expert", "physics expert", "research scientist", "model evaluation", "environment", "ai trainer", "data annotation")),
    ("fusion_cryo_aero", 24, ("mhd", "fusion", "stellarator", "plasma", "cryogenic", "quench", "hts", "magnet", "electromagnetic", "orbital", "kepler", "aeroacoustics", "combustion", "cosmology", "hpc", "cuda", "aerospace", "propulsion")),
    ("comp_ml_eng", 18, ("machine learning", "deep learning", "ml engineer", "ai engineer", "ai researcher", "research engineer", "applied scientist", "scientific python", "quantitative", "robotics", "autonomous", "optimization", "numerical", "algorithm", "gpu", "c++", "rust", "data scientist")),
]

BLOCKED_ORGS = ("mercor",)

NON_TECHNICAL_TITLE_BLOCKLIST = (
    "recruiter",
    "talent acquisition",
    "account executive",
    "sales",
    "business development",
    "marketing",
    "brand manager",
    "legal",
    "counsel",
    "attorney",
    "payroll",
    "accountant",
    "accounting",
    "office manager",
    "executive assistant",
    "people partner",
    "human resources",
    "customer support",
    "social media",
    "copywriter",
    "video editor",
    "electrician",
    "plumber",
    "security guard",
    "supply chain",
    "procurement",
    "real estate",
    "construction",
    "nurse",
    "physician",
    "lawyer",
    "chef",
    "werkstudent",
    "people operations",
    "people function",
    "sanctions",
    "wallet operations",
    "risk strategist",
    "macro research",
    "equity capital",
    "penetration testing",
    "security architect",
    "product strategy",
    "support engineer",
    "techical support",
    "technical support",
    "project manager",
    "technicien de maintenance",
    "network administrator",
    "sysadmin",
    "no longer accepting",
    "latam remote",
    "apac remote",
    "ue5",
    "unreal engine",
    "football game",
    "goalkeeper",
    "wordpress",
    "shopify",
    "seo specialist",
    "general counsel",
    "cloud alliance",
    "estimator",
    "vue developer",
    "react native",
    "ios developer",
    "android developer",
    "flutter",
    "qa tester",
    "scrum master",
    "account manager",
    "solutions consultant",
    "technical writer",
    "customer success",
    "forward deployed",
    "product manager",
    "program manager",
    "delivery manager",
    "voice actor",
    "translator",
    "bilingual",
    "asia only",
    "india only",
    "(india)",
    "latam",
    "apac",
    "enrollment",
    "outreach coordinator",
    "coordinator",
    "life sciences",
    "biology",
    "biologist",
    "medical",
    "healthcare",
    "clinical",
    "ruby on rails",
    "rails",
    "frontend",
    "front-end",
    "full-stack",
    "full stack",
    "fullstack",
    "consent-based marketing",
    "online grocery",
    "fleet intelligence",
    "account director",
    "recruiting",
    "operations manager",
    "field engineer",
    "customer engineer",
    "solutions architect",
)

import periastra_knowledge

PROOF_CATALOG: list[tuple[str, str, str, tuple[str, ...]]] = [
    (
        item["title"],
        item["url"],
        item["receipt"],
        tuple(item["strong_kws"]) + tuple(item["normal_kws"]),
    )
    for item in periastra_knowledge.VERIFIED_PROOF_CATALOG
]


def load_banned_terms(path: pathlib.Path = STYLE_BANNED_PATH) -> list[str]:
    if not path.exists():
        return []
    terms: list[str] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        terms.append(line)
    return terms


LOCKED_EMAIL_SIGNATURE = (
    "Swapnil Kumar Singh\n"
    "Computational Physicist & Multiphysics Engineer | Florence (CET)\n"
    "https://www.swapnilsingh.co.in"
)

CRM_STAGES = (
    "signal",
    "contact_found",
    "gmail_drafted",
    "sent",
    "call_booked",
    "proposal_sow",
    "won",
    "archived",
)


def sanitize_plain_text(text: str) -> str:
    """Convert accidental LaTeX math into clean Unicode/ASCII for Gmail and LinkedIn."""
    s = str(text or "")
    s = re.sub(r"\\times\s*", "x", s)
    s = re.sub(r"\\leq\b|\\le\b", "<=", s)
    s = re.sub(r"\\geq\b|\\ge\b", ">=", s)
    s = re.sub(r"\\approx\b", "~", s)
    s = re.sub(r"\\nabla\s*\\cdot\s*", "div ", s)
    s = re.sub(r"\\mathbf\{([^}]+)\}", r"\1", s)
    s = re.sub(r"\\mathrm\{([^}]+)\}", r"\1", s)
    s = re.sub(r"\\frac\{([^}]+)\}\{([^}]+)\}", r"(\1)/(\2)", s)
    s = re.sub(r"10\^\{(-?\d+)\}", r"1e\1", s)
    s = re.sub(r"\\infty\b", "inf", s)
    s = re.sub(r"\\(?:mu|nu|alpha|beta|gamma|theta|rho|sigma|Delta)\b", "", s)
    # Strip inline $...$ math delimiters while preserving currency like $150/hr
    s = re.sub(r"\$([^0-9\s][^$\n]{0,60})\$", r"\1", s)
    s = re.sub(r"\$([0-9]+(?:\.[0-9]+)?\s*[x×]\s*1e-?\d+)\$", r"\1", s)
    s = re.sub(r"\$(1e-?\d+)\$", r"\1", s)
    s = re.sub(r"\\([a-zA-Z]+)", r"\1", s)
    return s.strip()


def lint_text(text: str, banned_terms: list[str] | None = None) -> list[str]:
    """Check draft text against Swapnil's anti-hype and plain-text style rules."""
    terms = load_banned_terms() if banned_terms is None else banned_terms
    violations: list[str] = []
    for term in terms:
        pat = re.compile(r"\b" + re.escape(term) + r"\b", re.IGNORECASE)
        if pat.search(text):
            violations.append(f"banned term: {term}")
    if "!" in text:
        violations.append("contains exclamation mark")
    if re.search(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", text):
        violations.append("contains emoji")
    if re.search(r"\\(?:frac|nabla|times|leq|geq|cdot|mathbf|infty)\b", text) or re.search(r"\$[^0-9\s][^$\n]{1,50}\$", text):
        violations.append("contains raw LaTeX")
    for word in re.findall(r"\b[A-Z]{5,}\b", text):
        if word not in ALLOWED_ACRONYMS:
            violations.append(f"ALL-CAPS word: {word}")
    return violations


def slugify(text: str, max_len: int = 48) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return (s[:max_len].strip("-")) or "item"


def init_db(ops_dir: pathlib.Path) -> sqlite3.Connection:
    ops_dir.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(ops_dir / "pipeline.db")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS opportunities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            source TEXT NOT NULL,
            title TEXT NOT NULL,
            org TEXT,
            url TEXT,
            summary TEXT NOT NULL,
            fit_score INTEGER NOT NULL,
            matched_domains TEXT NOT NULL,
            proof_title TEXT NOT NULL,
            proof_url TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'needs_review',
            draft_path TEXT
        );

        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            name TEXT NOT NULL,
            org TEXT,
            email TEXT NOT NULL,
            domain TEXT NOT NULL,
            summary TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'new',
            dossier_path TEXT,
            sow_path TEXT
        );

        CREATE TABLE IF NOT EXISTS brand_queue (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            source_ref TEXT NOT NULL UNIQUE,
            channel TEXT NOT NULL,
            title TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'needs_review',
            draft_path TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS dismissed_opportunities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            dismissed_at TEXT NOT NULL,
            reason TEXT NOT NULL,
            url TEXT,
            fingerprint TEXT NOT NULL UNIQUE
        );
        """
    )
    existing_cols = {r["name"] for r in conn.execute("PRAGMA table_info(opportunities)").fetchall()}
    migrations = [
        ("contact_name", "TEXT DEFAULT ''"),
        ("contact_email", "TEXT DEFAULT ''"),
        ("contact_role", "TEXT DEFAULT ''"),
        ("subject", "TEXT DEFAULT ''"),
        ("crm_stage", "TEXT DEFAULT 'signal'"),
        ("est_value_eur", "INTEGER DEFAULT 6000"),
        ("gmail_draft_id", "TEXT DEFAULT ''"),
        ("gmail_message_id", "TEXT DEFAULT ''"),
        ("opportunity_kind", "TEXT DEFAULT 'consulting'"),
    ]
    for col, col_def in migrations:
        if col not in existing_cols:
            conn.execute(f"ALTER TABLE opportunities ADD COLUMN {col} {col_def}")
    conn.commit()
    return conn


def score_opportunity(title: str, summary: str) -> tuple[int, list[str]]:
    blob = f"{title} {summary}".lower()
    score = 20
    matched: list[str] = []
    for domain, weight, keywords in DOMAIN_SIGNALS:
        hits = sum(1 for kw in keywords if kw in blob)
        if hits:
            matched.append(domain)
            score += min(weight, weight // 2 + hits * 6)
    return min(100, score), matched


def select_proof(title: str, summary: str, org: str = "", source: str = "") -> tuple[str, str, str]:
    m = periastra_knowledge.match_verified_proof(title, summary, org=org, source=source)
    return m["proof_title"], m["proof_url"], m["verified_receipt"]


def reconcile_opportunity_proofs(ops_dir: pathlib.Path) -> dict[str, int]:
    """Repair mismatched proof titles/URLs across existing live opportunities using VERIFIED_PROOF_CATALOG."""
    conn = init_db(ops_dir)
    rows = conn.execute("SELECT id, source, org, title, summary, proof_title, proof_url FROM opportunities").fetchall()
    updated = 0
    for r in rows:
        m = periastra_knowledge.match_verified_proof(
            str(r["title"] or ""),
            str(r["summary"] or ""),
            org=str(r["org"] or ""),
            source=str(r["source"] or ""),
        )
        if r["proof_url"] != m["proof_url"] or r["proof_title"] != m["proof_title"]:
            conn.execute(
                "UPDATE opportunities SET proof_title = ?, proof_url = ? WHERE id = ?",
                (m["proof_title"], m["proof_url"], int(r["id"])),
            )
            updated += 1
    conn.commit()
    conn.close()
    return {"checked": len(rows), "updated": updated}


def estimate_deal_value_eur(title: str, summary: str, kind: str = "consulting") -> int:
    blob = f"{title} {summary}".lower()
    if kind in ("hourly_contract", "ai_rlvr_contract") or any(k in blob for k in ("hourly", "rlvr", "verifier", "opentrain", "surge", "mindrift", "alignerr", "post-training", "ai trainer")):
        return 4500
    if kind == "remote_job":
        return 7500
    if any(k in blob for k in ("surrogate", "digital twin", "neural operator", "coolops", "fusion", "stellarator", "adjoint")):
        return 12000
    if any(k in blob for k in ("openfoam", "cfd", "thermal", "cold plate", "battery", "fea", "bayesian")):
        return 7500
    return 6000


def classify_opportunity_kind(source: str, title: str, summary: str, explicit_kind: str = "") -> str:
    """Normalize lead into one of: direct_client, freelance, startup_contract, remote_board, research_lab."""
    src = (source or "").lower()
    blob = f"{source} {title} {summary}".lower()
    ek = (explicit_kind or "").strip().lower()
    if src.startswith("gmail:") or ek == "direct_client":
        return "direct_client"
    if src.startswith(("github:", "arxiv:", "eu:")) or ek in ("research_lab", "research_collab"):
        return "research_lab"
    if ek in ("freelance", "contract", "hourly_contract", "ai_rlvr_contract") or src.startswith(
        (
            "freelancer:",
            "hn:freelancer",
            "himalayas:contractor",
            "kolabtree",
            "upwork",
            "malt",
            "cadcrowd",
            "toptal",
            "ddgs:upwork",
            "ddgs:kolabtree",
            "ddgs:ai-rlvr",
        )
    ) or any(
        k in blob
        for k in (
            "freelance",
            "contractor",
            "hourly contract",
            "seeking freelancer",
            "ai trainer",
            "rlvr",
            "domain expert",
            "physics expert",
            "stem expert",
            "rfp",
            "bounty",
            "project-based",
        )
    ):
        return "freelance"
    if ek == "startup_contract" or src.startswith(("ashby:", "greenhouse:", "lever:", "hn:whoishiring", "himalayas:")):
        return "startup_contract"
    if ek in ("remote_board", "remote_job") or src.startswith(("wwr:", "jobscollider", "remoteok", "remotive", "jobicy", "workingnomads", "arbeitnow", "inspire:")):
        return "remote_board"
    return ek or "freelance"


def is_contract_or_direct_lead(source: str, title: str, summary: str, org: str = "", url: str = "") -> bool:
    """Keep real paying freelance projects, contractor gigs, and remote/EU startup technical openings; reject Mercor, interns, and strictly onsite-only W2 ads."""
    src = (source or "").lower()
    full_blob = f"{source} {org} {title} {summary} {url}".lower()
    if any(b in full_blob for b in BLOCKED_ORGS):
        return False
    if "swapnilsingh.ph@gmail.com" in full_blob:
        return False
    if any(p in (title or "").lower() for p in ("periastra 09:00", "periastra 14:00", "periastra 19:00", "periastra live freelance", "periastra executive dispatch")):
        return False

    low_title = (title or "").lower()
    if any(k in low_title for k in ("intern", "internship", "co-op", "apprentice", "working student")):
        return False

    direct_prefixes = (
        "freelancer:",
        "github:",
        "arxiv:",
        "gmail:",
        "hn:",
        "eu:",
        "ddgs:",
        "playwright:",
        "inspire:",
        "kolabtree",
        "malt",
        "upwork",
        "toptal",
        "cadcrowd",
        "mindrift",
        "surge",
        "alignerr",
        "opentrain",
        "direct",
        "targetaccount",
    )
    if any(src.startswith(p) for p in direct_prefixes):
        return True

    blob = f"{title} {summary}".lower()
    contract_markers = (
        "contract",
        "contractor",
        "freelance",
        "consultant",
        "consulting",
        "hourly",
        "part-time",
        "part time",
        "contributor",
        "domain expert",
        "physics expert",
        "stem expert",
        "advisor",
        "bounty",
        "rfp",
        "project-based",
        "ai trainer",
        "rlvr",
        "verifier",
    )
    if any(k in blob for k in contract_markers):
        return True

    # Remote / Startup technical job boards: keep genuine remote/EU roles, reject strictly onsite or US-only roles
    remote_boards = ("remoteok", "remotive", "jobicy", "workingnomads", "himalayas", "wwr:", "jobscollider")
    onsite_markers = ("on-site", "onsite", "in-office", "in office")
    remote_or_eu_markers = (
        "remote",
        "anywhere",
        "worldwide",
        "global",
        "europe",
        "emea",
        "italy",
        "florence",
        "eu ",
        "(eu)",
        "cet",
        "distributed",
        "work from home",
    )
    has_onsite = any(k in blob for k in onsite_markers)
    has_remote_eu = any(k in blob for k in remote_or_eu_markers)

    if any(src.startswith(rb) for rb in remote_boards):
        if has_onsite and "remote" not in blob:
            return False
        if any(k in blob for k in ("us only", "usa only", "united states only", "us-only", "must reside in the us", "united states (remote)")) and not any(
            k in blob for k in ("worldwide", "anywhere", "europe", "emea", "global", "italy")
        ):
            return False
        return True

    if src.startswith(("ashby:", "greenhouse:", "lever:", "arbeitnow")):
        if has_onsite and "remote" not in blob:
            return False
        # Require explicit Remote or Europe/EMEA eligibility (skip US-only startup roles!)
        if any(k in blob for k in ("us only", "usa only", "united states only", "us-only", "san francisco", "new york", "seattle", "palo alto", "mountain view")) and not any(
            k in blob for k in ("worldwide", "anywhere", "europe", "emea", "global", "italy", "remote - europe", "remote (eu)")
        ):
            return False
        if has_remote_eu:
            return True
        return False

    return True


def add_opportunity(
    ops_dir: pathlib.Path,
    source: str,
    title: str,
    summary: str,
    org: str = "",
    url: str = "",
    contact_name: str = "",
    contact_email: str = "",
    contact_role: str = "",
    est_value_eur: int | None = None,
    gmail_message_id: str = "",
    opportunity_kind: str = "consulting",
    subject: str = "",
) -> dict[str, Any]:
    conn = init_db(ops_dir)
    fit_score, domains = score_opportunity(title, summary)
    proof_title, proof_url, proof_note = select_proof(title, summary, org=org, source=source)
    created = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    est_eur = int(est_value_eur) if est_value_eur is not None else estimate_deal_value_eur(title, summary, opportunity_kind)
    clean_title = re.sub(r"[!]+", "", title).strip()
    clean_title = re.sub(r"\bREMOTE\b", "Remote", clean_title)
    subj = subject.strip() or f"{clean_title[:64]} — technical note"
    stage = "contact_found" if contact_email.strip() else "signal"

    cur = conn.execute(
        """
        INSERT INTO opportunities
        (created_at, source, title, org, url, summary, fit_score, matched_domains, proof_title, proof_url, status,
         contact_name, contact_email, contact_role, subject, crm_stage, est_value_eur, gmail_message_id, opportunity_kind)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            created,
            source,
            title,
            org,
            url,
            summary,
            fit_score,
            ",".join(domains),
            proof_title,
            proof_url,
            "needs_review" if fit_score >= 60 else "low_fit",
            contact_name.strip(),
            contact_email.strip(),
            contact_role.strip(),
            subj,
            stage,
            est_eur,
            gmail_message_id.strip(),
            opportunity_kind,
        ),
    )
    opp_id = int(cur.lastrowid)

    apps_dir = ops_dir / "applications"
    apps_dir.mkdir(parents=True, exist_ok=True)
    draft_file = apps_dir / f"{opp_id:03d}-{slugify(title)}.md"

    salutation = f"Hello {contact_name.split()[0]}," if contact_name.strip() else (f"Hello {org} team," if org else "Hello,")
    body_lines = [
        salutation,
        "",
        f"I saw your note regarding {clean_title}. I work on continuum CFD/thermal modeling, adjoint optimization, and verifiable physics solvers from Florence (CET).",
        "",
        f"A directly relevant reference is {proof_title} ({proof_url}): {proof_note}",
        "",
        "Happy to review your setup under mutual NDA or scope a short verification sprint if useful. Would a 15-minute technical call next week make sense?",
        "",
        "Best regards,",
        LOCKED_EMAIL_SIGNATURE,
    ]
    body_text = sanitize_plain_text("\n".join(body_lines))
    violations = lint_text(body_text)

    draft_doc = [
        "---",
        f"id: {opp_id}",
        f"source: {source}",
        f"subject: {subj}",
        f"contact_email: {contact_email.strip()}",
        f"fit_score: {fit_score}",
        f"est_value_eur: {est_eur}",
        f"status: {'needs_review' if fit_score >= 60 else 'low_fit'}",
        f"url: {url or 'n/a'}",
        f"style_violations: {len(violations)}",
        "---",
        "",
        f"# Application draft: {title}",
        "",
        "## Opportunity summary",
        summary,
        "",
        "## Matched proof",
        f"- {proof_title}: {proof_url}",
        "",
        "## Draft message (review before sending)",
        "",
        body_text,
        "",
    ]
    if violations:
        draft_doc.extend(["## Style warnings", *[f"- {v}" for v in violations], ""])

    draft_file.write_text("\n".join(draft_doc), encoding="utf-8")
    conn.execute("UPDATE opportunities SET draft_path = ? WHERE id = ?", (str(draft_file), opp_id))
    conn.commit()
    conn.close()

    return {
        "id": opp_id,
        "fit_score": fit_score,
        "matched_domains": domains,
        "proof_url": proof_url,
        "draft_path": str(draft_file),
        "style_violations": violations,
        "est_value_eur": est_eur,
        "crm_stage": stage,
        "contact_email": contact_email.strip(),
        "subject": subj,
    }


def is_technical_opportunity_title(title: str) -> bool:
    low = f" {title.lower()} "
    return not any(tok in low for tok in NON_TECHNICAL_TITLE_BLOCKLIST)


def _opportunity_fingerprint(url: str, org: str, title: str) -> str:
    u = str(url or "").strip().lower().rstrip("/")
    if u.startswith(("http://", "https://")):
        return f"url::{u}"
    return f"orgtitle::{str(org or '').strip().lower()}::{str(title or '').strip().lower()}"


def record_dismissed_opportunity(
    ops_dir: pathlib.Path,
    url: str = "",
    org: str = "",
    title: str = "",
    reason: str = "deleted",
) -> str:
    fp = _opportunity_fingerprint(url, org, title)
    conn = init_db(ops_dir)
    conn.execute(
        "INSERT OR IGNORE INTO dismissed_opportunities (dismissed_at, reason, url, fingerprint) VALUES (?, ?, ?, ?)",
        (dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), reason, str(url or "").strip(), fp),
    )
    conn.commit()
    conn.close()
    return fp


def dismiss_opportunity(
    ops_dir: pathlib.Path,
    opp_id: int,
    reason: str = "deleted",
    hard_delete: bool = True,
) -> dict[str, Any]:
    """Permanently tombstone an opportunity so daily refreshes never re-ingest it, and delete or archive it."""
    conn = init_db(ops_dir)
    row = conn.execute(
        "SELECT id, url, org, title, draft_path FROM opportunities WHERE id = ?",
        (int(opp_id),),
    ).fetchone()
    if row is None:
        conn.close()
        return {"ok": False, "error": f"Opportunity #{opp_id} not found"}
    fp = _opportunity_fingerprint(str(row["url"] or ""), str(row["org"] or ""), str(row["title"] or ""))
    conn.execute(
        "INSERT OR IGNORE INTO dismissed_opportunities (dismissed_at, reason, url, fingerprint) VALUES (?, ?, ?, ?)",
        (dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), reason, str(row["url"] or "").strip(), fp),
    )
    if hard_delete:
        conn.execute("DELETE FROM opportunities WHERE id = ?", (int(opp_id),))
        dp = pathlib.Path(row["draft_path"]) if row["draft_path"] else None
        if dp and dp.exists():
            try:
                dp.unlink()
            except Exception:
                pass
    else:
        new_stage = "sent" if reason == "sent" else "archived"
        new_status = "approved" if reason in ("sent", "reviewed") else "rejected"
        conn.execute(
            "UPDATE opportunities SET status = ?, crm_stage = ? WHERE id = ?",
            (new_status, new_stage, int(opp_id)),
        )
    conn.commit()
    conn.close()
    return {"ok": True, "id": int(opp_id), "reason": reason, "hard_delete": hard_delete, "tombstoned": True, "fingerprint": fp}


def purge_stale_and_reviewed(ops_dir: pathlib.Path, max_age_days: int = 7) -> dict[str, Any]:
    """Daily hygiene protocol: permanently remove rejected/archived/noise/self-email rows and expire untouched >7d cold signals (protecting warm Gmail & active deals)."""
    conn = init_db(ops_dir)
    cutoff = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=max_age_days)).isoformat(timespec="seconds")
    rows = conn.execute(
        "SELECT id, created_at, source, org, title, url, summary, contact_email, status, crm_stage, draft_path FROM opportunities"
    ).fetchall()
    pruned_rejected = 0
    pruned_stale = 0
    pruned_noise = 0
    protected_stages = {"sent", "call_booked", "proposal_sow", "won"}
    for r in rows:
        src = str(r["source"] or "").lower()
        st = str(r["status"] or "").lower()
        stage = str(r["crm_stage"] or "").lower()
        title_s = str(r["title"] or "")
        org_s = str(r["org"] or "")
        url_s = str(r["url"] or "")
        summ_s = str(r["summary"] or "")
        em_s = str(r["contact_email"] or "").strip().lower()
        low_blob = f"{src} {org_s} {title_s} {summ_s} {url_s} {em_s}".lower()
        should_purge = False
        reason = ""
        if st == "rejected" or stage == "archived":
            should_purge = True
            reason = "archived_cleanup"
        elif (
            em_s == "swapnilsingh.ph@gmail.com"
            or (src.startswith("gmail:") and "singularity-inc.net" not in em_s and any(am in low_blob for am in ("prof.", "giovannimontani", "unifi.it", "infn.it", "in the introduction", "recent paper", "manuscript", "referee report", "thesis")))
            or any(p in title_s.lower() for p in ("periastra 09:00", "periastra 14:00", "periastra 19:00", "periastra live freelance", "periastra executive dispatch"))
            or any(b in low_blob for b in BLOCKED_ORGS)
            or (not src.startswith("gmail:") and any(bad_mode in f"{title_s} {summ_s}".lower() for bad_mode in ("on-site/hybrid", "onsite/hybrid", "on-site only", "onsite only", "hybrid only", "health coaching", "typescript framework")))
            or (not src.startswith("gmail:") and not is_technical_opportunity_title(title_s))
            or (not src.startswith("gmail:") and any(bad_geo in f"{title_s} {summ_s}".lower() for bad_geo in ("asia only", "india only", "(india)", "latam only", "apac only", "us only", "usa only")) and not any(ok_geo in f"{title_s} {summ_s}".lower() for ok_geo in ("worldwide", "anywhere", "global", "europe", "emea", "italy")))
        ):
            should_purge = True
            reason = "noise_filter"
        elif (
            not src.startswith("gmail:")
            and stage not in protected_stages
            and st != "approved"
            and str(r["created_at"] or "") < cutoff
        ):
            should_purge = True
            reason = "stale_expired"
        if should_purge:
            fp = _opportunity_fingerprint(url_s, org_s, title_s)
            conn.execute(
                "INSERT OR IGNORE INTO dismissed_opportunities (dismissed_at, reason, url, fingerprint) VALUES (?, ?, ?, ?)",
                (dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), reason, url_s.strip(), fp),
            )
            conn.execute("DELETE FROM opportunities WHERE id = ?", (int(r["id"]),))
            dp = pathlib.Path(r["draft_path"]) if r["draft_path"] else None
            if dp and dp.exists():
                try:
                    dp.unlink()
                except Exception:
                    pass
            if reason == "stale_expired":
                pruned_stale += 1
            elif reason == "noise_filter":
                pruned_noise += 1
            else:
                pruned_rejected += 1
    tombstones = conn.execute("SELECT COUNT(*) FROM dismissed_opportunities").fetchone()[0]
    conn.commit()
    conn.close()
    return {
        "ok": True,
        "pruned_rejected": pruned_rejected,
        "pruned_stale": pruned_stale,
        "pruned_noise": pruned_noise,
        "total_pruned": pruned_rejected + pruned_stale + pruned_noise,
        "tombstones_total": int(tombstones),
    }


def ingest_opportunity_if_new(
    ops_dir: pathlib.Path,
    source: str,
    title: str,
    summary: str,
    org: str = "",
    url: str = "",
    min_score: int = 60,
    contact_name: str = "",
    contact_email: str = "",
    contact_role: str = "",
    est_value_eur: int | None = None,
    gmail_message_id: str = "",
    opportunity_kind: str = "consulting",
    subject: str = "",
    require_contract_or_direct: bool = True,
) -> dict[str, Any] | None:
    """Score, filter to real contracts/direct engineers, deduplicate, and ingest into ops/pipeline.db."""
    title = " ".join(str(title or "").split()).strip()
    summary = " ".join(str(summary or "").split()).strip()
    org = " ".join(str(org or "").split()).strip()
    url = str(url or "").strip()
    if not title or not is_technical_opportunity_title(title):
        return None
    if require_contract_or_direct and not is_contract_or_direct_lead(source, title, summary, org=org, url=url):
        return None
    norm_kind = classify_opportunity_kind(source, title, summary, explicit_kind=opportunity_kind)
    opportunity_kind = norm_kind

    fit_score, _domains = score_opportunity(title, summary)
    if fit_score < min_score:
        return None

    conn = init_db(ops_dir)
    fp = _opportunity_fingerprint(url, org, title)
    dismissed = conn.execute(
        "SELECT id FROM dismissed_opportunities WHERE fingerprint = ? OR (? != '' AND LOWER(COALESCE(url, '')) = LOWER(?)) LIMIT 1",
        (fp, url, url),
    ).fetchone()
    if dismissed is not None:
        conn.close()
        return None
    existing = None
    if url:
        existing = conn.execute("SELECT id FROM opportunities WHERE url = ? LIMIT 1", (url,)).fetchone()
    if existing is None:
        existing = conn.execute(
            "SELECT id FROM opportunities WHERE LOWER(title) = LOWER(?) AND LOWER(COALESCE(org, '')) = LOWER(?) LIMIT 1",
            (title, org),
        ).fetchone()
    conn.close()
    if existing is not None:
        return None

    return add_opportunity(
        ops_dir=ops_dir,
        source=source,
        title=title,
        summary=summary,
        org=org,
        url=url,
        contact_name=contact_name,
        contact_email=contact_email,
        contact_role=contact_role,
        est_value_eur=est_value_eur,
        gmail_message_id=gmail_message_id,
        opportunity_kind=opportunity_kind,
        subject=subject,
    )


def list_opportunities(ops_dir: pathlib.Path, min_score: int = 0) -> list[dict[str, Any]]:
    conn = init_db(ops_dir)
    rows = conn.execute(
        "SELECT * FROM opportunities WHERE fit_score >= ? ORDER BY fit_score DESC, id DESC",
        (min_score,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def create_lead_dossier(
    ops_dir: pathlib.Path,
    name: str,
    email: str,
    domain: str,
    summary: str,
    org: str = "",
) -> dict[str, Any]:
    conn = init_db(ops_dir)
    created = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    proof_title, proof_url, proof_note = select_proof(domain, summary)

    cur = conn.execute(
        """
        INSERT INTO leads (created_at, name, org, email, domain, summary, status)
        VALUES (?, ?, ?, ?, ?, ?, 'qualified')
        """,
        (created, name, org, email, domain, summary),
    )
    lead_id = int(cur.lastrowid)

    dossiers_dir = ops_dir / "dossiers"
    dossiers_dir.mkdir(parents=True, exist_ok=True)
    dossier_file = dossiers_dir / f"lead-{lead_id:03d}-{slugify(org or name)}.md"

    reply_text = "\n".join(
        [
            f"Hello {name},",
            "",
            f"Thank you for sending the technical brief on {domain}. I have reviewed the initial summary and would like to schedule a 15-minute scoping call to confirm geometry, boundary conditions, validation targets, and deliverables.",
            "",
            "I am based in Florence (CET) and have openings on Tuesday or Thursday between 14:00 and 18:00 CET (08:00 to 12:00 EST). Please let me know which window suits you, or share two alternatives.",
            "",
            "Before we speak, two brief questions help make the call productive:",
            "1. Which solver stack or file format do you need the final model delivered in?",
            "2. Is there a reference experiment, test rig, or analytical benchmark you want the model validated against?",
            "",
            "If proprietary CAD or telemetry needs to be shared beforehand, I can sign a mutual NDA first.",
            "",
            "Best regards,",
            "Swapnil Kumar Singh",
            SITE_ORIGIN,
        ]
    )
    violations = lint_text(reply_text)

    doc = [
        f"# Pre-call technical dossier: {name}" + (f" ({org})" if org else ""),
        "",
        f"- **Lead ID:** {lead_id}",
        f"- **Date (UTC):** {created}",
        f"- **Email:** {email}",
        f"- **Domain:** {domain}",
        f"- **Recommended reference link:** {proof_title} ({proof_url})",
        f"- **Reference note:** {proof_note}",
        "",
        "## Client brief",
        summary,
        "",
        "## Call checklist (15 min)",
        "- Confirm physical regime, governing equations, and assumptions.",
        "- Confirm available CAD, meshes, sensor data, or reference benchmarks.",
        "- Confirm IP ownership, NDA status, and target handover format (OpenFOAM/ANSYS/Python/Docker).",
        "- Do not quote on the call if geometry or data has not been inspected; send written scope within 24 hours.",
        "",
        "## Scheduling reply draft (review before sending)",
        "",
        reply_text,
        "",
    ]
    dossier_file.write_text("\n".join(doc), encoding="utf-8")
    conn.execute("UPDATE leads SET dossier_path = ? WHERE id = ?", (str(dossier_file), lead_id))
    conn.commit()
    conn.close()

    return {
        "lead_id": lead_id,
        "dossier_path": str(dossier_file),
        "style_violations": violations,
    }


def create_sow_draft(
    ops_dir: pathlib.Path,
    lead_id: int,
    deliverables: list[str],
    timeline: str,
    fee_note: str = "To be set after final review of technical scope and compute requirements.",
) -> dict[str, Any]:
    conn = init_db(ops_dir)
    row = conn.execute("SELECT * FROM leads WHERE id = ?", (lead_id,)).fetchone()
    if row is None:
        conn.close()
        raise ValueError(f"Lead ID {lead_id} not found in pipeline.db")

    sows_dir = ops_dir / "sows"
    sows_dir.mkdir(parents=True, exist_ok=True)
    sow_file = sows_dir / f"sow-{lead_id:03d}-{slugify(row['org'] or row['name'])}.md"

    deliv_lines = [f"- {d}" for d in deliverables] if deliverables else [
        "- Validated numerical model and reproducible input files",
        "- Grid/time-step convergence and sensitivity study",
        "- Written technical report stating assumptions, error bounds, and limits",
    ]
    content = "\n".join(
        [
            f"# Technical Scope of Work: {row['domain']}",
            "",
            f"- **Prepared for:** {row['name']}" + (f", {row['org']}" if row["org"] else ""),
            f"- **Prepared by:** Swapnil Kumar Singh (Florence, Italy)",
            f"- **Date:** {dt.date.today().isoformat()}",
            f"- **Target timeline:** {timeline}",
            "",
            "## 1. Objective and physical scope",
            row["summary"],
            "",
            "## 2. Deliverables",
            *deliv_lines,
            "",
            "## 3. Verification standard",
            "- Independent check against closed-form limits or published benchmarks where applicable.",
            "- Explicit conservation residuals and convergence diagnostics reported alongside all outputs.",
            "- Reproducible code and execution instructions handed over in full.",
            "",
            "## 4. Commercial terms and IP",
            f"- **Fee structure:** {fee_note}",
            "- **Payment schedule:** 50% on kickoff, 50% upon delivery of agreed files and walkthrough.",
            "- **Intellectual property:** 100% ownership of custom project models, scripts, and reports transfers to the client upon final payment.",
            "- **Confidentiality:** Governed by mutual NDA executed prior to file exchange.",
            "",
        ]
    )
    violations = lint_text(content)
    sow_file.write_text(content, encoding="utf-8")
    conn.execute("UPDATE leads SET sow_path = ?, status = 'sow_drafted' WHERE id = ?", (str(sow_file), lead_id))
    conn.commit()
    conn.close()
    return {
        "lead_id": lead_id,
        "sow_path": str(sow_file),
        "style_violations": violations,
    }


def parse_recent_shipped_logs(log_path: pathlib.Path = AUTOPILOT_LOG_PATH, count: int = 3) -> list[dict[str, str]]:
    if not log_path.exists():
        return []
    entries: list[dict[str, str]] = []
    for raw in log_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line.startswith("- 20") and not line.startswith("20"):
            continue
        clean = line.lstrip("- ").strip()
        parts = [p.strip() for p in clean.split("|")]
        if len(parts) < 5:
            continue
        date_s, item_s, result_s, tests_s, reason_s = parts[0], parts[1], parts[2], parts[3], " | ".join(parts[4:])
        if result_s.lower() != "shipped":
            continue
        entries.append(
            {
                "date": date_s,
                "item": item_s,
                "tests": tests_s,
                "reason": reason_s,
            }
        )
    return entries[-count:]


TOOL_MODULE_TO_PAGE: dict[str, str] = {
    "kerr_raytracer": "workbench/kerr-shadow-raytracer.html",
    "adjoint_coldplate": "workbench/adjoint-coldplate-topo.html",
    "hts_quench": "workbench/hts-quench.html",
    "hbm4_thermal": "workbench/hbm4-thermal.html",
    "neural_pde_ood": "workbench/neural-pde-ood.html",
    "cosmo_tensions": "workbench/cosmo-tensions.html",
    "rlvr_auditor": "workbench/rlvr-auditor.html",
    "navier_stokes_cavity": "workbench/navier-stokes-cavity.html",
    "shock_tube": "workbench/shock-tube-sod.html",
    "schrodinger_splitstep": "workbench/schrodinger-splitstep.html",
    "kepler_symplectic": "workbench/kepler-symplectic.html",
    "pinn_checker": "workbench/pinn-checker.html",
}


def _extract_workbench_from_text(text: str) -> str | None:
    if not text:
        return None
    url_match = re.search(r"(workbench/[a-z0-9\-]+\.html)", text)
    if url_match:
        return url_match.group(1)
    mod_match = re.search(r"tools/site_pkg/tools/([a-z0-9_]+)\.py", text)
    if mod_match:
        mod = mod_match.group(1)
        if mod in TOOL_MODULE_TO_PAGE:
            return TOOL_MODULE_TO_PAGE[mod]
        candidate = f"workbench/{mod.replace('_', '-')}.html"
        if (ROOT / candidate).exists():
            return candidate
    js_match = re.search(r"assets/v3/tool-([a-z0-9\-]+)\.js", text)
    if js_match:
        candidate = f"workbench/{js_match.group(1)}.html"
        if (ROOT / candidate).exists():
            return candidate
    return None


def _resolve_workbench_rel_url(reason: str, item_id: str = "") -> str:
    found = _extract_workbench_from_text(reason)
    if found:
        return found

    # Cross-check tools/automation-backlog.md for the matching item_id (e.g. #65 -> pinn_checker.py)
    if item_id:
        backlog_path = ROOT / "tools" / "automation-backlog.md"
        if backlog_path.exists():
            needle = f"**{item_id.strip()}**"
            for line in backlog_path.read_text(encoding="utf-8", errors="ignore").splitlines():
                if needle in line:
                    found = _extract_workbench_from_text(line)
                    if found:
                        return found
                    break

    # Token-overlap fallback against existing workbench/*.html slugs
    wb_dir = ROOT / "workbench"
    if wb_dir.exists() and reason:
        low_tokens = set(re.findall(r"[a-z0-9]+", reason.lower()))
        best_slug = ""
        best_score = 0
        for p in sorted(wb_dir.glob("*.html")):
            parts = [t for t in p.stem.split("-") if len(t) >= 3]
            if not parts:
                continue
            hits = sum(1 for t in parts if t in low_tokens)
            if hits >= 2 and hits > best_score:
                best_score = hits
                best_slug = p.name
            elif len(parts) == 1 and hits == 1 and best_score == 0:
                best_score = 1
                best_slug = p.name
        if best_slug:
            return f"workbench/{best_slug}"

    return "workbench.html"


def draft_brand_posts(ops_dir: pathlib.Path, count: int = 2, log_path: pathlib.Path = AUTOPILOT_LOG_PATH) -> list[dict[str, Any]]:
    conn = init_db(ops_dir)
    entries = parse_recent_shipped_logs(log_path=log_path, count=count)
    brand_dir = ops_dir / "brand_queue"
    brand_dir.mkdir(parents=True, exist_ok=True)
    results: list[dict[str, Any]] = []

    for entry in entries:
        source_ref = f"{entry['date']}:{entry['item']}"
        existing = conn.execute(
            "SELECT id, status, draft_path FROM brand_queue WHERE source_ref = ?",
            (source_ref,),
        ).fetchone()
        if existing is not None and existing["status"] in {"approved", "rejected"}:
            # Never overwrite human-decided posts on subsequent runs.
            continue

        rel_url = _resolve_workbench_rel_url(entry["reason"], item_id=entry["item"])
        full_url = f"{SITE_ORIGIN}/{rel_url}"

        # Clean summary sentence while avoiding style violations.
        summary = entry["reason"].strip()
        summary = re.sub(r"\bexact\b", "closed-form", summary, flags=re.IGNORECASE)
        summary = re.sub(r"\bEXACT\b", "closed-form", summary)
        summary = re.sub(r"\bPASS\b", "pass", summary)
        summary = re.sub(r"\bVERIFIED\b", "checked", summary)
        summary = re.sub(r"\bLIVE\b", "browser", summary)
        summary = re.sub(r"\blive\b", "browser", summary)
        summary = re.sub(r"\b(HLLC|MUSCL)\b", lambda m: m.group(1), summary)

        linkedin_post = "\n".join(
            [
                f"New verification note ({entry['item']}): {summary}",
                "",
                f"Test coverage: {entry['tests']}.",
                "",
                f"The solver runs locally in the browser with its assumptions and reference tests documented alongside the code: {full_url}",
                "",
                "#ComputationalPhysics #Multiphysics #CFD #ScientificComputing",
            ]
        )
        violations = lint_text(linkedin_post)

        slug = slugify(f"{entry['date']}-{entry['item']}")
        out_file = brand_dir / f"{slug}.md"
        doc = "\n".join(
            [
                "---",
                f"source_ref: {source_ref}",
                "channel: linkedin",
                "status: needs_review",
                f"style_violations: {len(violations)}",
                "---",
                "",
                f"# Technical authority post draft ({entry['item']})",
                "",
                "## LinkedIn / X draft",
                "",
                linkedin_post,
                "",
                "## Visual attachment suggestion",
                f"- Capture a clean 1280px screenshot or 20-second screen recording of {full_url} showing the residual and reference overlay.",
                "",
            ]
            + (["## Style warnings", *[f"- {v}" for v in violations], ""] if violations else [])
        )
        out_file.write_text(doc, encoding="utf-8")

        if existing is None:
            conn.execute(
                """
                INSERT INTO brand_queue (created_at, source_ref, channel, title, status, draft_path)
                VALUES (?, ?, 'linkedin', ?, 'needs_review', ?)
                """,
                (
                    dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                    source_ref,
                    f"Technical note {entry['item']}",
                    str(out_file),
                ),
            )
        else:
            conn.execute(
                "UPDATE brand_queue SET draft_path = ? WHERE id = ?",
                (str(out_file), existing["id"]),
            )
        results.append(
            {
                "source_ref": source_ref,
                "draft_path": str(out_file),
                "url": full_url,
                "style_violations": violations,
            }
        )

    conn.commit()
    conn.close()
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Periastra private operations CLI (writes to .gitignore-d ops/).")
    parser.add_argument("--ops-dir", type=pathlib.Path, default=ROOT / "ops", help="Private ops directory (default: ops/).")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_opp = sub.add_parser("opp-add", help="Score an opportunity, log to CRM, and generate a style-gated application draft.")
    p_opp.add_argument("--source", required=True, help="Platform or referral source (e.g. Kolabtree, Malt, LinkedIn).")
    p_opp.add_argument("--title", required=True)
    p_opp.add_argument("--summary", required=True)
    p_opp.add_argument("--org", default="")
    p_opp.add_argument("--url", default="")

    p_list = sub.add_parser("opp-list", help="List scored opportunities in ops/pipeline.db.")
    p_list.add_argument("--min-score", type=int, default=0)

    p_lead = sub.add_parser("lead-dossier", help="Log an inbound lead and generate a pre-call dossier + CET scheduling reply.")
    p_lead.add_argument("--name", required=True)
    p_lead.add_argument("--email", required=True)
    p_lead.add_argument("--domain", required=True)
    p_lead.add_argument("--summary", required=True)
    p_lead.add_argument("--org", default="")

    p_sow = sub.add_parser("sow-draft", help="Generate a bespoke Scope of Work Markdown draft for a logged lead.")
    p_sow.add_argument("--lead-id", type=int, required=True)
    p_sow.add_argument("--timeline", default="3 to 4 weeks from kickoff")
    p_sow.add_argument("--deliverable", action="append", default=[])
    p_sow.add_argument("--fee-note", default="Custom fee scoped per technical brief and compute requirements.")

    p_brand = sub.add_parser("brand-draft", help="Generate style-gated LinkedIn/X technical posts from recent shipped autopilot items.")
    p_brand.add_argument("--count", type=int, default=2)

    p_lint = sub.add_parser("lint", help="Lint any text file against tools/style_banned.txt.")
    p_lint.add_argument("file", type=pathlib.Path)

    args = parser.parse_args(argv)
    if args.cmd == "opp-add":
        print(json.dumps(add_opportunity(args.ops_dir, args.source, args.title, args.summary, args.org, args.url), indent=2))
        return 0
    if args.cmd == "opp-list":
        print(json.dumps(list_opportunities(args.ops_dir, args.min_score), indent=2))
        return 0
    if args.cmd == "lead-dossier":
        print(json.dumps(create_lead_dossier(args.ops_dir, args.name, args.email, args.domain, args.summary, args.org), indent=2))
        return 0
    if args.cmd == "sow-draft":
        print(json.dumps(create_sow_draft(args.ops_dir, args.lead_id, args.deliverable, args.timeline, args.fee_note), indent=2))
        return 0
    if args.cmd == "brand-draft":
        print(json.dumps(draft_brand_posts(args.ops_dir, count=args.count), indent=2))
        return 0
    if args.cmd == "lint":
        v = lint_text(args.file.read_text(encoding="utf-8"))
        print(json.dumps({"file": str(args.file), "violations": v}, indent=2))
        return 1 if v else 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
