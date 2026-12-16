#!/usr/bin/env python3
"""
Periastra v6 True Freelance & Startup Contract Opportunity Engine.

Zero academic papers, zero arXiv preprints, zero random open-source GitHub issues, and zero
generic landing pages. Every single lead is a real, open, apply-now paid freelance project,
contractor gig, or remote/EU startup technical contract across 30+ live verified platforms:

  - Wave 1 (09:00 CET — Freelance Marketplaces & Direct Contractor Gigs):
      Freelancer.com Live Active Projects API (CFD, ANSYS, FEA, Thermal, Simulation, PyTorch,
      OpenFOAM, COMSOL, MATLAB, Physics, CUDA — budget-filtered, direct apply URLs),
      Himalayas Contractor & Remote Search API (micro1, AI Trainers, ML/Physics/Simulation),
      Ask HN "Seeking Freelancer" (buyer-only founder/CTO posts), and Live Gmail Freelance Alerts.

  - Wave 2 (14:00 CET — 20 Live Deep-Tech & AI Startup ATS Boards · Remote/Contract/EU Only):
      Ashby (Prime Intellect, Normal Computing, Modal, BeyondMath, Neural Concept, Proxima Fusion,
      Crusoe, Cohere, ElevenLabs, Baseten, Anyscale, LangChain), Greenhouse (SimScale, Scale AI,
      Nebius, CoreWeave, Anthropic, Databricks, Stability AI), Lever (Rigetti), plus Ask HN
      "Who Is Hiring" (strictly Remote EU/Worldwide or Contract startup technical roles).

  - Wave 3 (19:00 CET — Global Remote & European Contract Job Boards):
      WeWorkRemotely RSS, Jobscollider API, RemoteOK API, Jobicy API, WorkingNomads API,
      Remotive API, and Arbeitnow EU API (strictly Remote or Freelance/Contract roles).
"""

from __future__ import annotations

import datetime as dt
import html
import json
import pathlib
import re
import threading
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from typing import Any
from zoneinfo import ZoneInfo

import ops_workflow
import periastra_engines
import periastra_knowledge

try:
    import requests

    HAS_REQUESTS = True
except Exception:
    HAS_REQUESTS = False
    requests = None  # type: ignore[assignment]

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"

# Rough FX conversion to USD so we filter out tiny sub-$120 micro-tasks on Freelancer.com
FX_TO_USD: dict[str, float] = {
    "USD": 1.0,
    "EUR": 1.09,
    "GBP": 1.27,
    "CAD": 0.72,
    "AUD": 0.65,
    "CHF": 1.13,
    "SGD": 0.74,
    "INR": 0.012,
}

TECH_TITLE_TERMS = (
    "physics",
    "physicist",
    "cfd",
    "openfoam",
    "ansys",
    "comsol",
    "fluent",
    "thermal",
    "heat transfer",
    "simulation",
    "multiphysics",
    "finite element",
    "fea",
    "cae",
    "surrogate",
    "digital twin",
    "neural operator",
    "pinn",
    "pde",
    "rlvr",
    "grpo",
    "verifier",
    "post-training",
    "ai trainer",
    "physical sciences",
    "stem",
    "reinforcement learning",
    "scientific",
    "machine learning",
    "deep learning",
    "ml engineer",
    "ml ",
    "ai engineer",
    "ai research",
    "research scientist",
    "research engineer",
    "applied scientist",
    "data scientist",
    "pytorch",
    "jax",
    "cuda",
    "gpu",
    "hpc",
    "bayesian",
    "mcmc",
    "fusion",
    "stellarator",
    "plasma",
    "cryogenic",
    "aerospace",
    "robotics",
    "quantitative",
    "computational",
    "numerical",
    "optimization",
    "algorithm",
    "python",
    "matlab",
    "c++",
    "rust",
    "llm",
    "inference",
    "evaluation",
)

TECH_FILTER_TERMS = TECH_TITLE_TERMS

# Strict domain gate for generic remote job boards (drops grocery/marketing/SaaS/Rails/generic SWE noise)
CORE_PHYSICS_SIM_TERMS = (
    "physics",
    "physicist",
    "cfd",
    "openfoam",
    "ansys",
    "comsol",
    "fluent",
    "thermal",
    "heat transfer",
    "conjugate",
    "cold plate",
    "liquid cooling",
    "multiphysics",
    "finite element",
    "fea",
    "cae",
    "surrogate",
    "digital twin",
    "neural operator",
    "pinn",
    "pde",
    "rlvr",
    "grpo",
    "verifier",
    "post-training",
    "reinforcement learning",
    "scientific ml",
    "scientific computing",
    "bayesian",
    "mcmc",
    "uncertainty quantification",
    "fusion",
    "stellarator",
    "tokamak",
    "plasma",
    "mhd",
    "cryogenic",
    "superconducting",
    "aeroacoustic",
    "aerodynamic",
    "propulsion",
    "combustion",
    "cuda",
    "hpc",
    "numerical solver",
    "simulation engineer",
    "computational mechanics",
    "adjoint",
    "topology optimization",
)


def _matches_core_physics_sim(title: str, summary: str = "") -> bool:
    """Strict gate for generic job boards: require real physics/CFD/thermal/RLVR/SciML relevance."""
    t_low = f" {(title or '').lower()} "
    b_low = f" {(title or '').lower()} {(summary or '').lower()} "
    if not ops_workflow.is_technical_opportunity_title(title):
        return False
    return any(k in t_low for k in CORE_PHYSICS_SIM_TERMS) or (
        _matches_tech_title(title) and sum(1 for k in CORE_PHYSICS_SIM_TERMS if k in b_low) >= 2
    )

DIRECTORY_NOISE_PATTERNS = (
    "top 28",
    "top 25",
    "top 20",
    "top 10",
    "designers for hire",
    "freelancers for hire",
    "for hire in ",
    "find and hire",
    "hire freelance",
    "best freelance",
    "find-an-expert",
    "freelancers/",
)

WAVE_META: dict[int, dict[str, str]] = {
    1: {
        "slot": "09:00",
        "label": "Wave 1 — Open-Wallet Freelance Projects & Paid AI Physics Platforms",
        "short_label": "Wave 1 Fast Cash & Paid Projects",
        "sites": "Freelancer.com (>=$750 / >=$50/hr CFD/Thermal/FEA/Physics), Himalayas Contractors & AI Physics Evaluators, Ask HN Seeking Freelancer, Gmail Upwork/Kolabtree/Malt/OpenTrain Alerts",
    },
    2: {
        "slot": "14:00",
        "label": "Wave 2 — RLVR/Eval Platforms & Small-Team Remote Contract Startups (Zero Mega-Corp HR Traps)",
        "short_label": "Wave 2 RLVR & Seed Contract Startups",
        "sites": "Contractor/Eval/Small-Team ATS Boards (Prime Intellect, Baseten, Scale AI, Snorkel AI, Normal Computing, BeyondMath, Neural Concept, Luminary Cloud, SimScale, Submer, Modal) + Ask HN Who Is Hiring (Remote/Contract)",
    },
    3: {
        "slot": "19:00",
        "label": "Wave 3 — Engine 3 RLVR/SciML Inbound Triggers & Physics-Gated EU Contract Boards",
        "short_label": "Wave 3 RLVR Inbound & EU Contracts",
        "sites": "RLVR & SciML Open-Source Bounty/Inbound Repos (PrimeIntellect-ai, basetenlabs, proximafusion, iqm-finland, pasqal-io) + Strictly Physics/CFD/RLVR-Gated EU/Global Contract Boards",
    },
}


def detect_current_wave(now: dt.datetime | None = None) -> int:
    """Choose Wave 1 (<12:00), Wave 2 (12:00-16:59), or Wave 3 (>=17:00) in Europe/Rome."""
    try:
        ref = now or dt.datetime.now(ZoneInfo("Europe/Rome"))
    except Exception:
        ref = now or dt.datetime.now()
    if ref.hour < 12:
        return 1
    if ref.hour < 17:
        return 2
    return 3


def _strip_html(raw: str, max_len: int = 380) -> str:
    txt = html.unescape(re.sub(r"<[^>]+>", " ", str(raw or "")))
    return " ".join(txt.split()).strip()[:max_len]


def _matches_tech_title(title: str) -> bool:
    low = f" {(title or '').lower()} "
    return any(t in low for t in TECH_TITLE_TERMS)


def _matches_tech_domain(text: str) -> bool:
    low = f" {(text or '').lower()} "
    return any(t in low for t in TECH_FILTER_TERMS)


def _is_clean_ddgs_job_hit(href: str, title: str) -> bool:
    if not href.startswith(("http://", "https://")):
        return False
    low = f"{title or ''} {href or ''}".lower()
    if low.strip().startswith("hire "):
        return False
    if any(p in low for p in DIRECTORY_NOISE_PATTERNS):
        return False
    return True


_NET_LOCAL = threading.local()


def _reset_net_diag() -> None:
    _NET_LOCAL.diag = {"attempted": 0, "succeeded": 0, "failed": 0, "sample_error": ""}


def _record_net(ok: bool, err: str = "") -> None:
    d = getattr(_NET_LOCAL, "diag", None)
    if d is None:
        _reset_net_diag()
        d = _NET_LOCAL.diag
    d["attempted"] += 1
    if ok:
        d["succeeded"] += 1
    else:
        d["failed"] += 1
        if err and not d["sample_error"]:
            d["sample_error"] = str(err)[:160]


def _snapshot_net_diag() -> dict[str, Any]:
    d = dict(getattr(_NET_LOCAL, "diag", {"attempted": 0, "succeeded": 0, "failed": 0, "sample_error": ""}))
    d["network_blocked"] = bool(d["attempted"] > 0 and d["succeeded"] == 0)
    return d


def _get_json(url: str, timeout: int = 10) -> Any:
    if HAS_REQUESTS and requests is not None:
        try:
            r = requests.get(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"}, timeout=timeout)
            if r.status_code == 200:
                _record_net(True)
                return r.json()
            _record_net(False, f"HTTP {r.status_code} ({urllib.parse.urlparse(url).netloc})")
        except Exception as exc:
            _record_net(False, f"{type(exc).__name__}: {exc}")
            return None
        return None
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            _record_net(True)
            return json.loads(resp.read().decode("utf-8", errors="ignore"))
    except Exception as exc:
        _record_net(False, f"{type(exc).__name__}: {exc}")
        return None


def _get_text(url: str, timeout: int = 10) -> str:
    if HAS_REQUESTS and requests is not None:
        try:
            r = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=timeout)
            if r.status_code == 200:
                _record_net(True)
                return r.text
            _record_net(False, f"HTTP {r.status_code} ({urllib.parse.urlparse(url).netloc})")
        except Exception as exc:
            _record_net(False, f"{type(exc).__name__}: {exc}")
            return ""
        return ""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            _record_net(True)
            return resp.read().decode("utf-8", errors="ignore")
    except Exception as exc:
        _record_net(False, f"{type(exc).__name__}: {exc}")
        return ""


def _is_remote_or_eu_eligible(location: str, summary: str, is_remote_flag: bool = False) -> bool:
    blob = f"{location} {summary}".lower()
    if any(k in blob for k in ("no visa sponsorship", "days a week required", "in-office only", "on-site only", "onsite only", "on-site/hybrid", "onsite/hybrid", "hybrid only", "on-site / hybrid")):
        return False
    non_eu_locked = any(
        k in blob
        for k in (
            "us only",
            "usa only",
            "united states only",
            "us-only",
            "must reside in the us",
            "united states (remote)",
            "remote - us",
            "remote (us)",
            "remote, us",
            "asia only",
            "india only",
            "(india)",
            "india remote",
            "latam only",
            "latam remote",
            "apac only",
            "apac remote",
            "canada only",
            "australia only",
            "north america only",
            "americas only",
            "philippines only",
            "brazil only",
        )
    )
    eu_or_global = any(
        k in blob
        for k in ("worldwide", "anywhere", "global", "europe", "emea", "italy", "florence", "cet", "eu ", "(eu)", "remote - europe", "remote (eu)")
    )
    if non_eu_locked and not eu_or_global:
        return False
    if is_remote_flag or eu_or_global:
        return True
    if "remote" in blob and not any(city in blob for city in ("san francisco", "new york", "seattle", "austin", "boston", "palo alto", "mountain view", "los angeles")):
        return True
    return False


def _ingest_ranked_candidates(
    ops_dir: pathlib.Path,
    cands: list[dict[str, Any]],
    min_score: int = 38,
    max_ingest: int = 24,
    max_per_source: int = 8,
    max_per_org: int = 2,
) -> tuple[list[tuple[int, dict[str, Any]]], int, list[int]]:
    scored: list[tuple[int, dict[str, Any]]] = []
    seen_urls: set[str] = set()
    for c in cands:
        title = str(c.get("title") or "").strip()
        summary = str(c.get("summary") or "").strip()
        org = str(c.get("org") or "").strip()
        url = str(c.get("url") or "").strip()
        src = str(c.get("source") or "Radar").strip()
        if not title or not url.startswith(("http://", "https://")):
            continue
        if not ops_workflow.is_technical_opportunity_title(title):
            continue
        if not ops_workflow.is_contract_or_direct_lead(src, title, summary, org=org, url=url):
            continue
        ukey = url.lower()
        if ukey in seen_urls:
            continue
        seen_urls.add(ukey)
        sc, _doms = ops_workflow.score_opportunity(title, summary)
        if sc >= min_score:
            scored.append((sc, c))

    scored.sort(
        key=lambda pair: (
            1 if str(pair[1].get("contact_email") or "").strip() else 0,
            1 if pair[1].get("opportunity_kind") == "freelance" else 0,
            pair[0],
        ),
        reverse=True,
    )

    ingested = 0
    created_ids: list[int] = []
    per_src_counts: dict[str, int] = {}
    per_org_counts: dict[str, int] = {}
    for sc, c in scored:
        if ingested >= max_ingest:
            break
        src_bucket = str(c.get("source") or "Radar").split(":")[0]
        if per_src_counts.get(src_bucket, 0) >= max_per_source:
            continue
        org_key = str(c.get("org") or "").strip().lower()
        if org_key and not org_key.startswith("freelancer.com") and not src_bucket.lower().startswith("gmail") and per_org_counts.get(org_key, 0) >= max_per_org:
            continue
        res = ops_workflow.ingest_opportunity_if_new(
            ops_dir=ops_dir,
            source=str(c.get("source") or "Radar"),
            title=str(c.get("title") or ""),
            summary=str(c.get("summary") or ""),
            org=str(c.get("org") or ""),
            url=str(c.get("url") or ""),
            min_score=min_score,
            contact_name=str(c.get("contact_name") or ""),
            contact_email=str(c.get("contact_email") or ""),
            contact_role=str(c.get("contact_role") or ""),
            est_value_eur=c.get("est_value_eur"),
            gmail_message_id=str(c.get("gmail_message_id") or ""),
            opportunity_kind=str(c.get("opportunity_kind") or ""),
            subject=str(c.get("subject") or ""),
            require_contract_or_direct=True,
        )
        if res is not None:
            ingested += 1
            created_ids.append(int(res["id"]))
            per_src_counts[src_bucket] = per_src_counts.get(src_bucket, 0) + 1
            if org_key:
                per_org_counts[org_key] = per_org_counts.get(org_key, 0) + 1
    return scored, ingested, created_ids


# =====================================================================
# WAVE 1 (09:00 CET) — LIVE FREELANCE PROJECTS & CONTRACTOR PLATFORMS
# =====================================================================
def scan_freelancer_com_projects(allow_network: bool = True) -> list[dict[str, Any]]:
    """Query Freelancer.com live public active projects API for real paying CFD/FEA/Thermal/Physics/ML gigs."""
    if not allow_network:
        return []
    out: list[dict[str, Any]] = []
    seen_ids: set[int] = set()
    queries = ("CFD", "ANSYS", "FEA", "COMSOL", "OpenFOAM", "Thermal", "Simulation", "PyTorch", "MATLAB", "Physics")
    for q in queries:
        data = _get_json(
            f"https://www.freelancer.com/api/projects/0.1/projects/active/?query={urllib.parse.quote(q)}&limit=8",
            timeout=8,
        )
        projs = ((data or {}).get("result") or {}).get("projects") or []
        for p in projs:
            pid = int(p.get("id") or 0)
            if not pid or pid in seen_ids:
                continue
            seen_ids.add(pid)
            title = str(p.get("title") or "").strip()
            desc = _strip_html(str(p.get("preview_description") or p.get("description") or ""), 280)
            if not title or not _matches_tech_title(f"{title} {q}"):
                continue
            # Require actual engineering/ML/simulation relevance in title or description
            if not _matches_tech_title(title) and not any(k in desc.lower() for k in ("openfoam", "cfd", "ansys", "comsol", "fea", "finite element", "thermal", "pytorch", "reinforcement learning", "machine learning", "simulation")):
                continue
            cur = str((p.get("currency") or {}).get("code") or "USD").upper()
            bmin = float((p.get("budget") or {}).get("minimum") or 0)
            bmax = float((p.get("budget") or {}).get("maximum") or bmin)
            ptype = str(p.get("type") or "fixed").lower()
            fx = FX_TO_USD.get(cur, 1.0)
            max_usd = bmax * fx
            # Enforce value-pricing floor: drop commodity sub-$750 fixed or sub-$50/hr bidding wars
            if ptype == "fixed" and max_usd < 750.0:
                continue
            if ptype == "hourly" and max_usd < 50.0:
                continue
            seo = str(p.get("seo_url") or "").lstrip("/")
            url = f"https://www.freelancer.com/projects/{seo}" if seo else f"https://www.freelancer.com/projects/{pid}"
            budget_lbl = f"{cur} {bmin:,.0f}-{bmax:,.0f}/hr" if ptype == "hourly" else f"{cur} {bmin:,.0f}-{bmax:,.0f} fixed"
            est_eur = max(350, int(max_usd * 0.92)) if ptype == "fixed" else max(1500, int(max_usd * 40 * 0.92))
            out.append(
                {
                    "source": f"Freelancer:{q}",
                    "org": f"Freelancer.com Client ({budget_lbl})",
                    "title": title[:105],
                    "url": url,
                    "opportunity_kind": "freelance",
                    "est_value_eur": est_eur,
                    "summary": f"Active paid Freelancer.com project ({budget_lbl}). {desc}",
                }
            )
    return out


def scan_himalayas_contractors(allow_network: bool = True) -> list[dict[str, Any]]:
    """Query Himalayas live search API for Contractor, Freelance, AI Trainer, ML & Physics remote openings."""
    if not allow_network:
        return []
    out: list[dict[str, Any]] = []
    seen_urls: set[str] = set()
    org_counts: dict[str, int] = {}
    queries = (
        "physics",
        "simulation",
        "reinforcement+learning",
        "scientific",
        "computational",
        "thermal",
        "cfd",
    )
    for q in queries:
        data = _get_json(f"https://himalayas.app/jobs/api/search?q={q}&limit=20", timeout=9)
        for j in (data or {}).get("jobs") or []:
            title = str(j.get("title") or "").strip()
            org = str(j.get("companyName") or "").strip()
            url = str(j.get("applicationLink") or j.get("guid") or "").strip()
            if not title or not url or url in seen_urls:
                continue
            if "mercor" in f"{org} {title} {url}".lower():
                continue
            if any(
                bad in title.lower()
                for bad in (
                    "voice actor", "translator", "bilingual", "korean", "spanish", "french", "german",
                    "arabic", "japanese", "mandarin", "hindi", "portuguese", "copywriter", "social media",
                    "life sciences", "biology", "medical", "clinical", "chemistry", "finance", "accounting",
                    "lawyer", "legal", "history", "literature", "music", "art ",
                )
            ):
                continue
            emp = str(j.get("employmentType") or "").strip()
            locs = ", ".join(str(x) for x in (j.get("locationRestrictions") or [])) or "Worldwide Remote"
            excerpt = _strip_html(str(j.get("excerpt") or ""), 240)
            is_contractor = any(k in f"{emp} {title}".lower() for k in ("contractor", "contract", "freelance", "part time", "part-time", "ai trainer"))
            if not _matches_core_physics_sim(title, excerpt):
                continue
            if not is_contractor:
                continue  # Wave 1 Himalayas strictly keeps real contractor / freelance / part-time / AI trainer roles
            org_k = org.lower().strip()
            # Cap active paying platform micro1 to 1 fresh physics/simulation listing (avoid 9-row spam)
            org_cap = 1 if org_k == "micro1" else 2
            if org_k and org_counts.get(org_k, 0) >= org_cap:
                continue
            # Strictly keep Worldwide / Global / Europe / Italy eligible roles (drop Ecuador/Czechia/US-only/India-only locks!)
            raw_locs = [str(x).strip().lower() for x in (j.get("locationRestrictions") or []) if str(x).strip()]
            if raw_locs:
                eligible_geo = any(
                    any(ok in rl for ok in ("worldwide", "global", "anywhere", "europe", "emea", "italy", "european union"))
                    for rl in raw_locs
                )
                if not eligible_geo:
                    continue
            seen_urls.add(url)
            if org_k:
                org_counts[org_k] = org_counts.get(org_k, 0) + 1
            sal_min = j.get("minSalary")
            sal_max = j.get("maxSalary")
            cur = str(j.get("currency") or "USD")
            sal_txt = f" Pay: {cur} {int(sal_min):,}-{int(sal_max):,}." if sal_min and sal_max else ""
            out.append(
                {
                    "source": "Himalayas:Contractor" if is_contractor else "Himalayas:Remote",
                    "org": org or "Startup",
                    "title": f"{title} [{emp or 'Remote'}]"[:108],
                    "url": url,
                    "opportunity_kind": "freelance" if is_contractor else "startup_contract",
                    "est_value_eur": 4800 if is_contractor else 7500,
                    "summary": f"{org} ({emp or 'Remote'} · {locs}).{sal_txt} {excerpt}",
                }
            )
    return out


def scan_hn_freelancer_ctos(ops_dir: pathlib.Path, allow_network: bool = True, max_ingest: int = 8) -> dict[str, Any]:
    """Parse live monthly Ask HN 'Seeking Freelancer' buyer posts (strictly hiring clients, never competitors)."""
    if not allow_network:
        return {"source": "HN:Freelancer", "scanned": 0, "matched": 0, "ingested": 0, "ids": []}

    cands: list[dict[str, Any]] = []
    scanned = 0
    stories = _get_json(
        "https://hn.algolia.com/api/v1/search_by_date?query=%22Seeking%20Freelancer%22&tags=story&hitsPerPage=2",
        timeout=10,
    )
    for st in ((stories or {}).get("hits") or [])[:2]:
        sid = str(st.get("objectID") or "")
        if not sid:
            continue
        item_data = _get_json(f"https://hn.algolia.com/api/v1/items/{sid}", timeout=10)
        for ch in ((item_data or {}).get("children") or [])[:90]:
            clean_txt = _strip_html(str(ch.get("text") or ""), 480)
            if len(clean_txt) < 40:
                continue
            scanned += 1
            low = clean_txt.lower()
            # STRICTLY keep buyer posts ("SEEKING FREELANCER"), skip competitors ("SEEKING WORK")
            if "seeking work" in low[:120] and "seeking freelancer" not in low[:140]:
                continue
            if "seeking freelancer" not in low[:180] and "hiring" not in low[:140] and "looking for a" not in low[:180]:
                continue
            if not _matches_tech_domain(clean_txt):
                continue
            em_m = periastra_engines.EMAIL_REGEX.search(clean_txt)
            c_email = em_m.group(1) if em_m and periastra_engines._is_valid_person_email(em_m.group(1)) else ""
            author = str(ch.get("author") or "HN Founder")
            cid = str(ch.get("id") or sid)
            first_line = clean_txt.split(".")[0][:96]
            cands.append(
                {
                    "source": "HN:Freelancer",
                    "org": f"HN Founder ({author})",
                    "title": f"HN Freelance: {first_line}",
                    "summary": clean_txt[:360],
                    "url": f"https://news.ycombinator.com/item?id={cid}",
                    "contact_name": author,
                    "contact_email": c_email,
                    "contact_role": "HN Hiring Founder / CTO",
                    "est_value_eur": 8000,
                    "opportunity_kind": "freelance",
                }
            )

    scored, ingested, created_ids = _ingest_ranked_candidates(ops_dir, cands, min_score=38, max_ingest=max_ingest, max_per_source=max_ingest)
    return {"source": "HN:Freelancer", "scanned": scanned, "matched": len(scored), "ingested": ingested, "ids": created_ids}


def scan_wave_1_remote_and_ai(ops_dir: pathlib.Path, allow_network: bool = True, max_ingest: int = 20) -> dict[str, Any]:
    """Wave 1 (09:00 CET): Freelancer.com Active Projects + Himalayas Contractors/AI Trainers + Ask HN Seeking Freelancer + Gmail Alerts."""
    if not allow_network:
        return {"wave": 1, "label": WAVE_META[1]["label"], "scanned": 0, "matched": 0, "ingested": 0, "ids": [], "sources": {}, "network_health": {"attempted": 0, "succeeded": 0, "failed": 0, "network_blocked": False, "sample_error": ""}}

    _reset_net_diag()
    fl_cands = scan_freelancer_com_projects(allow_network=True)
    him_cands = scan_himalayas_contractors(allow_network=True)
    hn_res = scan_hn_freelancer_ctos(ops_dir, allow_network=True, max_ingest=6)
    net_health = _snapshot_net_diag()

    cands = fl_cands + him_cands
    source_stats: dict[str, int] = {
        "Freelancer.com": len(fl_cands),
        "Himalayas": len(him_cands),
        "HN:SeekingFreelancer": int(hn_res.get("matched", 0)),
    }

    # Include live Gmail freelance/client threads if cached
    gmail_snap = ops_dir / "inbox" / "gmail_snapshot.json"
    gmail_n = 0
    if gmail_snap.exists():
        try:
            for m in json.loads(gmail_snap.read_text(encoding="utf-8")).get("messages", []):
                raw_from = str(m.get("from") or "")
                subj = str(m.get("subject") or "")
                snip = str(m.get("snippet") or "")
                blob = f"{raw_from} {subj} {snip}".lower()
                if "mercor" in blob or "swapnilsingh.ph@gmail.com" in raw_from.lower() or "periastra" in subj.lower():
                    continue
                if any(bad in blob for bad in ("on holiday", "out of office", "automatic reply", "apply for our internship", "see open roles", "careers/open-positions")):
                    continue
                if any(k in blob for k in ("kolabtree", "malt", "upwork", "opentrain", "outlier", "alignerr", "surge", "snorkel", "micro1", "mindrift", "singularity", "cfd", "openfoam", "thermal", "adjoint", "propulsor")):
                    em_m = periastra_engines.EMAIL_REGEX.search(raw_from)
                    c_email = em_m.group(1) if em_m else ""
                    c_name = re.sub(r"<[^>]*>", "", raw_from).strip().strip('"')
                    org_guess = c_email.split("@")[1].split(".")[0].title() if "@" in c_email else (c_name or "Gmail")
                    mid = str(m.get("id") or "")
                    if not mid:
                        continue
                    gmail_n += 1
                    cands.append(
                        {
                            "source": "Gmail:Alert",
                            "org": org_guess,
                            "title": subj[:105] or "Inbound client brief",
                            "url": f"https://mail.google.com/mail/u/0/#inbox/{mid}",
                            "contact_name": c_name,
                            "contact_email": c_email,
                            "contact_role": "Direct Contact (Gmail)",
                            "gmail_message_id": mid,
                            "opportunity_kind": "direct_client",
                            "est_value_eur": 9500,
                            "summary": snip or subj,
                        }
                    )
        except Exception:
            pass
    source_stats["Gmail:Alerts"] = gmail_n

    scored, ingested, created_ids = _ingest_ranked_candidates(ops_dir, cands, min_score=38, max_ingest=max_ingest, max_per_source=10)
    total_ingested = ingested + int(hn_res.get("ingested", 0))
    all_ids = list(hn_res.get("ids") or []) + created_ids

    rep_path = ops_dir / "radar" / f"wave1_freelance_projects_{dt.date.today().isoformat()}.md"
    rep_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        f"# Wave 1 Radar: Live Paid Freelance Projects & Contractor Gigs ({dt.date.today().isoformat()})",
        f"Scanned: {len(cands) + int(hn_res.get('scanned', 0))} | Qualified: {len(scored) + int(hn_res.get('matched', 0))} | Newly Ingested: {total_ingested}",
        f"Source Breakdown: {', '.join(f'{k}={v}' for k, v in source_stats.items())}",
        *([f"NETWORK WARNING: All {net_health['attempted']} outbound requests failed ({net_health['sample_error']})."] if net_health["network_blocked"] else []),
        "",
        *(f"- **[{sc}/100 · {c['source']}] {c['org']}** — [{c['title']}]({c['url']})" for sc, c in scored[:25]),
    ]
    rep_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {
        "wave": 1,
        "label": WAVE_META[1]["label"],
        "scanned": len(cands) + int(hn_res.get("scanned", 0)),
        "matched": len(scored) + int(hn_res.get("matched", 0)),
        "ingested": total_ingested,
        "ids": all_ids,
        "sources": source_stats,
        "network_health": net_health,
        "artifact": str(rep_path),
    }


# =====================================================================
# WAVE 2 (14:00 CET) — 20 STARTUP ATS BOARDS (REMOTE / CONTRACT / EU) + HN
# =====================================================================
def scan_wave_2_freelance_and_rfps(ops_dir: pathlib.Path, allow_network: bool = True, max_ingest: int = 20) -> dict[str, Any]:
    """Wave 2 (14:00 CET): 20 live AI/Physics/Simulation Startup ATS boards (strictly Remote/Contract/EU) + Ask HN Who Is Hiring."""
    if not allow_network:
        return {"wave": 2, "label": WAVE_META[2]["label"], "scanned": 0, "matched": 0, "ingested": 0, "ids": [], "sources": {}, "network_health": {"attempted": 0, "succeeded": 0, "failed": 0, "network_blocked": False, "sample_error": ""}}

    _reset_net_diag()
    cands: list[dict[str, Any]] = []
    source_stats: dict[str, int] = {"Ashby:Startups": 0, "Greenhouse:Startups": 0, "Lever:Startups": 0, "HN:WhoIsHiring": 0}

    # 1. Ashby Live Boards — STRICTLY Engine 1 RLVR/Eval + Small-Team Remote/Contract Deep-Tech (NO mega-corp W2 HR traps!)
    ashby_boards = (
        ("primeintellect", "Prime Intellect"),
        ("normalcomputing", "Normal Computing"),
        ("modal", "Modal"),
        ("beyondmath", "BeyondMath"),
        ("neuralconcept", "Neural Concept"),
        ("luminarycloud", "Luminary Cloud"),
        ("baseten", "Baseten"),
        ("submer", "Submer"),
    )
    for slug, org_name in ashby_boards:
        data = _get_json(f"https://api.ashbyhq.com/posting-api/job-board/{slug}", timeout=7)
        for j in (data or {}).get("jobs") or []:
            title = str(j.get("title") or "").strip()
            loc = str(j.get("location") or j.get("locationName") or "").strip()
            is_rem = bool(j.get("isRemote"))
            emp = str(j.get("employmentType") or "").strip()
            url = str(j.get("jobUrl") or j.get("applyUrl") or "").strip()
            desc = _strip_html(str(j.get("descriptionPlain") or j.get("descriptionHtml") or ""), 240)
            if not title or not url or not _matches_core_physics_sim(title, desc):
                continue
            is_con = any(k in f"{title} {emp} {desc}".lower() for k in ("contract", "freelance", "consultant", "part-time", "part time", "bounty", "trainer", "expert", "rlvr", "environment"))
            if not is_con and not (is_rem and _is_remote_or_eu_eligible(loc, f"{emp} {desc}", is_remote_flag=True)):
                continue
            source_stats["Ashby:Startups"] += 1
            loc_tag = "Remote" if is_rem else (loc or "Europe")
            wedge_note = "Direct contract/eval opening." if is_con else "Small-team remote signal (pitch scoped 2-wk PoV / <=18h/wk specialist sprint to engineering lead — never apply 40h/wk W2)."
            cands.append(
                {
                    "source": f"Ashby:{slug}",
                    "org": org_name,
                    "title": title[:105],
                    "url": url,
                    "opportunity_kind": "freelance" if is_con else "startup_contract",
                    "est_value_eur": 4500 if is_con else 5500,
                    "summary": f"{org_name} ({loc_tag}, {emp or 'Remote'}). {wedge_note} {desc}",
                }
            )

    # 2. Greenhouse Live Boards — STRICTLY Contract/Eval/Expert & Lean SciML Platforms (dropped mega-corp W2 HR traps)
    gh_boards = (
        ("simscale", "SimScale"),
        ("scaleai", "Scale AI"),
        ("snorkelai", "Snorkel AI"),
    )
    for slug, org_name in gh_boards:
        data = _get_json(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs", timeout=7)
        for j in (data or {}).get("jobs") or []:
            title = str(j.get("title") or "").strip()
            loc_obj = j.get("location") or {}
            loc = str(loc_obj.get("name", "") if isinstance(loc_obj, dict) else loc_obj).strip()
            url = str(j.get("absolute_url") or "").strip()
            if not title or not url or not _matches_core_physics_sim(title, org_name):
                continue
            is_con = any(k in title.lower() for k in ("contract", "freelance", "consultant", "trainer", "expert", "annotat", "eval", "contributor"))
            if not is_con:
                continue  # Strictly keep contract/expert/eval roles on large platforms (skip full-time W2 ads)
            source_stats["Greenhouse:Startups"] += 1
            cands.append(
                {
                    "source": f"Greenhouse:{slug}",
                    "org": org_name,
                    "title": title[:105],
                    "url": url,
                    "opportunity_kind": "freelance",
                    "est_value_eur": 4200,
                    "summary": f"{org_name} ({loc}). Direct paid expert/eval contract opening: {title}.",
                }
            )

    # 3. Lever Quantum/Deep-Tech Startups (Rigetti, Mistral)
    for lev_slug, lev_org in (("rigetti", "Rigetti Computing"), ("mistral", "Mistral AI")):
        lev = _get_json(f"https://api.lever.co/v0/postings/{lev_slug}?mode=json", timeout=6)
        if isinstance(lev, list):
            for j in lev:
                title = str(j.get("text") or "").strip()
                cats = j.get("categories") or {}
                loc = str(cats.get("location") or "").strip()
                comm = str(cats.get("commitment") or "").strip()
                wp = str(j.get("workplaceType") or "").strip()
                url = str(j.get("hostedUrl") or j.get("applyUrl") or "").strip()
                if not title or not url or not _matches_core_physics_sim(title, f"{lev_org} {comm}"):
                    continue
                is_con = "contract" in f"{title} {comm}".lower()
                if not is_con and not _is_remote_or_eu_eligible(f"{loc} {wp}", comm, is_remote_flag=("remote" in wp.lower())):
                    continue
                source_stats["Lever:Startups"] += 1
                cands.append(
                    {
                        "source": f"Lever:{lev_slug}",
                        "org": lev_org,
                        "title": title[:105],
                        "url": url,
                        "opportunity_kind": "freelance" if is_con else "startup_contract",
                        "est_value_eur": 9000,
                        "summary": f"{lev_org} ({loc}, {wp}, {comm}). PoV Wedge Signal: {title}.",
                    }
                )

    # 4. Ask HN: Who is hiring? (Strictly Remote EU/Worldwide or Contract Startup AI/Physics/Simulation posts)
    hiring_stories = _get_json(
        "https://hn.algolia.com/api/v1/search_by_date?query=%22Ask%20HN%3A%20Who%20is%20hiring%22&tags=story&hitsPerPage=1",
        timeout=9,
    )
    for st in ((hiring_stories or {}).get("hits") or [])[:1]:
        sid = str(st.get("objectID") or "")
        if not sid:
            continue
        item_data = _get_json(f"https://hn.algolia.com/api/v1/items/{sid}", timeout=10)
        for ch in ((item_data or {}).get("children") or [])[:140]:
            clean_txt = _strip_html(str(ch.get("text") or ""), 440)
            if len(clean_txt) < 55:
                continue
            low = clean_txt.lower()
            if not _is_remote_or_eu_eligible(clean_txt[:160], clean_txt, is_remote_flag=False):
                continue
            if any(bad in low for bad in ("health coaching", "sleep, stress", "typescript framework", "ecommerce", "shopify", "marketing platform", "crm platform", "adtech")):
                continue
            if not any(k in low for k in ("physics", "simulation", "cfd", "thermal", "fea", "finite element", "finite volume", "pde", "cuda", "gpu kernel", "hpc", "scientific", "robotics", "reinforcement learning", "rlvr", "post-training", "post training", "fusion", "cryogenic", "quantum", "numerical", "solver", "bayesian", "mcmc", "openfoam")):
                continue
            em_m = periastra_engines.EMAIL_REGEX.search(clean_txt)
            c_email = em_m.group(1) if em_m and periastra_engines._is_valid_person_email(em_m.group(1)) else ""
            author = str(ch.get("author") or "Startup")
            cid = str(ch.get("id") or sid)
            headline = clean_txt.split("|")[0][:52].strip() or author
            is_con = "contract" in low or "freelance" in low
            source_stats["HN:WhoIsHiring"] += 1
            cands.append(
                {
                    "source": "HN:WhoIsHiring",
                    "org": headline,
                    "title": clean_txt[:105],
                    "summary": clean_txt[:360],
                    "url": f"https://news.ycombinator.com/item?id={cid}",
                    "contact_name": author,
                    "contact_email": c_email,
                    "contact_role": "Startup Hiring Lead (HN)",
                    "est_value_eur": 8000,
                    "opportunity_kind": "freelance" if is_con else "startup_contract",
                }
            )

    net_health = _snapshot_net_diag()
    scored, ingested, created_ids = _ingest_ranked_candidates(ops_dir, cands, min_score=36, max_ingest=max_ingest, max_per_source=5)

    rep_path = ops_dir / "radar" / f"wave2_startup_contracts_{dt.date.today().isoformat()}.md"
    rep_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        f"# Wave 2 Radar: Live Startup Remote & Contract Openings ({dt.date.today().isoformat()})",
        f"Matched: {len(cands)} | Qualified: {len(scored)} | Newly Ingested: {ingested}",
        f"Source Breakdown: {', '.join(f'{k}={v}' for k, v in source_stats.items())}",
        *([f"NETWORK WARNING: All {net_health['attempted']} outbound requests failed ({net_health['sample_error']})."] if net_health["network_blocked"] else []),
        "",
        *(f"- **[{sc}/100 · {c['source']}] {c['org']}** — [{c['title']}]({c['url']})" for sc, c in scored[:25]),
    ]
    rep_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {
        "wave": 2,
        "label": WAVE_META[2]["label"],
        "scanned": len(cands),
        "matched": len(scored),
        "ingested": ingested,
        "ids": created_ids,
        "sources": source_stats,
        "network_health": net_health,
        "artifact": str(rep_path),
    }


def scan_target_company_triggers(allow_network: bool = True) -> list[dict[str, Any]]:
    """Monitor recent public engineering releases ONLY from Swapnil's target commercial startups
    (strictly zero random academic papers, zero generic GitHub issues).
    Fuels peer-to-peer technical wedge notes like Proxima Fusion ConStellaration."""
    if not allow_network:
        return []
    out: list[dict[str, Any]] = []
    # Exact commercial orgs matching Tracks 1-3
    watch_orgs = (
        ("proximafusion", "Proxima Fusion", "stellarator fusion MHD conservation solver", 12000),
        ("PrimeIntellect-ai", "Prime Intellect", "RLVR GRPO physics verifiers environment", 10000),
        ("basetenlabs", "Baseten", "post-training RL inference engineering", 9500),
        ("iqm-finland", "IQM Quantum Computers", "superconducting cryogenic quantum thermal solver", 10000),
        ("pasqal-io", "Pasqal", "quantum simulation physics numerical solver", 10000),
    )
    for gh_org, org_name, domain_hint, est_eur in watch_orgs:
        repos = _get_json(f"https://api.github.com/orgs/{gh_org}/repos?sort=pushed&per_page=3", timeout=7)
        if not isinstance(repos, list):
            continue
        for r in repos[:2]:
            if r.get("archived") or r.get("fork"):
                continue
            rname = str(r.get("name") or "").strip()
            rdesc = str(r.get("description") or "").strip()
            rurl = str(r.get("html_url") or "").strip()
            pushed = str(r.get("pushed_at") or "")[:10]
            if not rname or not rurl:
                continue
            blob = f"{rname} {rdesc}".lower()
            if not any(k in blob for k in ("physics", "verifier", "rl", "eval", "fusion", "stellarator", "mhd", "thermal", "cfd", "solver", "sim", "pde", "quantum", "model", "bench", "train")):
                continue
            # Enrich with the actual recent engineering committer/maintainer & latest commit subject (zero careers@)
            lead_name = ""
            lead_email = ""
            lead_role = "Engineering Maintainer (GitHub)"
            commit_note = ""
            commits = _get_json(f"https://api.github.com/repos/{gh_org}/{rname}/commits?per_page=5", timeout=6)
            if isinstance(commits, list):
                for cm in commits:
                    if not isinstance(cm, dict):
                        continue
                    c_obj = cm.get("commit") or {}
                    au = c_obj.get("author") or {}
                    a_name = str(au.get("name") or "").strip()
                    a_email = str(au.get("email") or "").strip().lower()
                    gh_login = str((cm.get("author") or {}).get("login") or "").strip()
                    if any(bot in f"{a_name} {a_email} {gh_login}".lower() for bot in ("bot", "dependabot", "renovate", "github-actions", "noreply")):
                        if not a_name or "bot" in a_name.lower() or "actions" in a_name.lower():
                            continue
                    if a_name:
                        lead_name = a_name
                        msg_first = str(c_obj.get("message") or "").splitlines()[0].strip()[:90]
                        if msg_first:
                            commit_note = f" Latest commit by {a_name}: '{msg_first}'."
                        if a_email and "noreply" not in a_email and periastra_engines._is_valid_person_email(a_email):
                            lead_email = a_email
                        if gh_login:
                            lead_role = f"Engineering Maintainer (@{gh_login})"
                        break
            out.append(
                {
                    "source": f"Trigger:{gh_org}",
                    "org": org_name,
                    "title": f"Engineering Release Wedge: {org_name}/{rname}"[:105],
                    "url": rurl,
                    "opportunity_kind": "startup_contract",
                    "est_value_eur": est_eur,
                    "contact_name": lead_name,
                    "contact_email": lead_email,
                    "contact_role": lead_role,
                    "summary": f"Target startup engineering repo pushed {pushed} ({domain_hint}). {rdesc[:180]}.{commit_note} Peer-to-peer 2-week PoV wedge opportunity.",
                }
            )
    return out


# =====================================================================
# WAVE 3 (19:00 CET) — TARGET STARTUP TRIGGERS + PHYSICS-GATED EU BOARDS
# =====================================================================
def scan_wave_3_deeptech_and_labs(ops_dir: pathlib.Path, allow_network: bool = True, max_ingest: int = 18) -> dict[str, Any]:
    """Wave 3 (19:00 CET): Target commercial startup engineering triggers + strictly physics/CFD/RLVR-gated EU/global remote boards."""
    if not allow_network:
        return {"wave": 3, "label": WAVE_META[3]["label"], "scanned": 0, "matched": 0, "ingested": 0, "ids": [], "sources": {}, "network_health": {"attempted": 0, "succeeded": 0, "failed": 0, "network_blocked": False, "sample_error": ""}}

    _reset_net_diag()
    cands: list[dict[str, Any]] = []
    source_stats: dict[str, int] = {}

    # 0. Target commercial startup engineering triggers (highest-converting peer-to-peer PoV channel)
    trig_cands = scan_target_company_triggers(allow_network=True)
    cands.extend(trig_cands)
    source_stats["TargetStartupTriggers"] = len(trig_cands)

    # 1. WeWorkRemotely Live RSS (Strictly Physics/CFD/Thermal/RLVR/SciML gated)
    wwr_n = 0
    for rss_url in (
        "https://weworkremotely.com/categories/remote-programming-jobs.rss",
        "https://weworkremotely.com/remote-jobs.rss",
    ):
        xml_txt = _get_text(rss_url, timeout=9)
        if not xml_txt:
            continue
        try:
            root = ET.fromstring(xml_txt)
            for item in root.findall(".//item")[:80]:
                raw_title = (item.findtext("title") or "").strip()
                link = (item.findtext("link") or "").strip()
                region = (item.findtext("region") or "Worldwide Remote").strip()
                jtype = (item.findtext("type") or "Remote").strip()
                desc = _strip_html(item.findtext("description") or "", 240)
                if ":" in raw_title:
                    org, title = [s.strip() for s in raw_title.split(":", 1)]
                else:
                    org, title = "WeWorkRemotely", raw_title
                if not title or not link or not _matches_core_physics_sim(title, desc):
                    continue
                if not _is_remote_or_eu_eligible(region, f"{jtype} {desc}", is_remote_flag=("anywhere" in region.lower())):
                    continue
                is_con = "contract" in f"{jtype} {title}".lower()
                wwr_n += 1
                cands.append(
                    {
                        "source": "WWR:Remote",
                        "org": org,
                        "title": title[:105],
                        "url": link,
                        "opportunity_kind": "freelance" if is_con else "remote_board",
                        "est_value_eur": 7500,
                        "summary": f"WeWorkRemotely ({region}, {jtype}). {desc}",
                    }
                )
        except Exception:
            pass
    source_stats["WeWorkRemotely"] = wwr_n

    # 2. Jobscollider Live Remote API
    jc_n = 0
    jc = _get_json("https://jobscollider.com/api/search-jobs?category=software-development", timeout=9)
    for j in (jc or {}).get("jobs") or []:
        title = str(j.get("title") or "").strip()
        org = str(j.get("company_name") or "").strip()
        url = str(j.get("url") or "").strip()
        loc = str(j.get("candidate_required_location") or "Worldwide Remote").strip()
        jtype = str(j.get("job_type") or "Remote").strip()
        desc = _strip_html(str(j.get("description") or ""), 240)
        if not title or not url or not _matches_core_physics_sim(title, desc):
            continue
        if not _is_remote_or_eu_eligible(loc, f"{jtype} {desc}", is_remote_flag=("worldwide" in loc.lower())):
            continue
        is_con = "contract" in f"{jtype} {title}".lower()
        jc_n += 1
        cands.append(
            {
                "source": "Jobscollider",
                "org": org or "Remote Startup",
                "title": title[:105],
                "url": url,
                "opportunity_kind": "freelance" if is_con else "remote_board",
                "est_value_eur": 7000,
                "summary": f"Jobscollider ({loc}, {jtype}). {desc}",
            }
        )
    source_stats["Jobscollider"] = jc_n

    # 3. RemoteOK Live API
    rok_n = 0
    rok = _get_json("https://remoteok.com/api", timeout=10)
    if isinstance(rok, list):
        for j in rok[1:]:
            if not isinstance(j, dict):
                continue
            title = str(j.get("position") or "").strip()
            org = str(j.get("company") or "").strip()
            loc = str(j.get("location") or "Worldwide Remote").strip() or "Worldwide Remote"
            tags = " ".join(str(t) for t in (j.get("tags") or []))
            url = str(j.get("apply_url") or j.get("url") or "").strip()
            desc = _strip_html(str(j.get("description") or ""), 240)
            if not title or not url or not _matches_core_physics_sim(title, f"{tags} {desc}"):
                continue
            if not _is_remote_or_eu_eligible(loc, desc, is_remote_flag=(loc.lower() in ("worldwide", "worldwide remote", "remote"))):
                continue
            sal_min, sal_max = j.get("salary_min") or 0, j.get("salary_max") or 0
            sal_note = f" Pay: ${sal_min:,}-${sal_max:,}." if sal_min and sal_max else ""
            is_con = "contract" in f"{title} {tags}".lower()
            rok_n += 1
            cands.append(
                {
                    "source": "RemoteOK",
                    "org": org or "RemoteOK",
                    "title": title[:105],
                    "url": url,
                    "opportunity_kind": "freelance" if is_con else "remote_board",
                    "est_value_eur": 7500,
                    "summary": f"RemoteOK ({loc}). Tags: {tags}.{sal_note} {desc}",
                }
            )
    source_stats["RemoteOK"] = rok_n

    # 4. Jobicy Live API (AI, Python, Data Science — strictly physics/sim/RLVR gated)
    jb_n = 0
    for tag in ("ai", "python", "data-science"):
        jb = _get_json(f"https://jobicy.com/api/v2/remote-jobs?count=40&tag={tag}", timeout=9)
        for j in (jb or {}).get("jobs") or []:
            title = html.unescape(str(j.get("jobTitle") or "")).strip()
            org = html.unescape(str(j.get("companyName") or "")).strip()
            geo = str(j.get("jobGeo") or "Anywhere").strip()
            jtype = ", ".join(j.get("jobType") or []) if isinstance(j.get("jobType"), list) else str(j.get("jobType") or "Remote")
            url = str(j.get("url") or "").strip()
            excerpt = _strip_html(str(j.get("jobExcerpt") or ""), 240)
            if not title or not url or not _matches_core_physics_sim(title, excerpt):
                continue
            if not _is_remote_or_eu_eligible(geo, f"{jtype} {excerpt}", is_remote_flag=("anywhere" in geo.lower())):
                continue
            is_con = any(k in f"{jtype} {title}".lower() for k in ("contract", "freelance", "part-time"))
            jb_n += 1
            cands.append(
                {
                    "source": f"Jobicy:{tag}",
                    "org": org or "Jobicy",
                    "title": title[:105],
                    "url": url,
                    "opportunity_kind": "freelance" if is_con else "remote_board",
                    "est_value_eur": 7000,
                    "summary": f"Jobicy ({geo}, {jtype}). {excerpt}",
                }
            )
    source_stats["Jobicy"] = jb_n

    # 5. WorkingNomads + Remotive (strictly physics/sim/RLVR gated)
    wn_n = 0
    wn = _get_json("https://www.workingnomads.com/api/exposed_jobs/", timeout=9)
    if isinstance(wn, list):
        for j in wn[:120]:
            title = str(j.get("title") or "").strip()
            org = str(j.get("company_name") or "").strip()
            loc = str(j.get("location") or "Remote").strip()
            url = str(j.get("url") or "").strip()
            desc = _strip_html(str(j.get("description") or ""), 220)
            if not title or not url or not _matches_core_physics_sim(title, desc):
                continue
            if not _is_remote_or_eu_eligible(loc, desc, is_remote_flag=("anywhere" in loc.lower() or "europe" in loc.lower())):
                continue
            wn_n += 1
            cands.append(
                {
                    "source": "WorkingNomads",
                    "org": org or "WorkingNomads",
                    "title": title[:105],
                    "url": url,
                    "opportunity_kind": "remote_board",
                    "est_value_eur": 6800,
                    "summary": f"WorkingNomads ({loc}). {desc}",
                }
            )
    source_stats["WorkingNomads"] = wn_n

    rem_n = 0
    rem = _get_json("https://remotive.com/api/remote-jobs?limit=60", timeout=9)
    for j in (rem or {}).get("jobs") or []:
        title = str(j.get("title") or "").strip()
        org = str(j.get("company_name") or "").strip()
        loc = str(j.get("candidate_required_location") or "Worldwide").strip()
        jtype = str(j.get("job_type") or "remote")
        url = str(j.get("url") or "").strip()
        desc = _strip_html(str(j.get("description") or ""), 220)
        if not title or not url or not _matches_core_physics_sim(title, desc):
            continue
        if not _is_remote_or_eu_eligible(loc, f"{jtype} {desc}", is_remote_flag=("worldwide" in loc.lower())):
            continue
        is_con = any(k in f"{jtype} {title}".lower() for k in ("contract", "freelance", "part_time"))
        rem_n += 1
        cands.append(
            {
                "source": "Remotive",
                "org": org or "Remotive",
                "title": title[:105],
                "url": url,
                "opportunity_kind": "freelance" if is_con else "remote_board",
                "est_value_eur": 7000,
                "summary": f"Remotive ({loc}, {jtype}). {desc}",
            }
        )
    source_stats["Remotive"] = rem_n

    # 6. Arbeitnow EU (Strictly Remote or Freelance/Contract physics/sim roles in Europe)
    arb_n = 0
    arb = _get_json("https://www.arbeitnow.com/api/job-board-api", timeout=10)
    for j in (arb or {}).get("data") or []:
        title = str(j.get("title") or "").strip()
        org = str(j.get("company_name") or "").strip()
        loc = str(j.get("location") or "Europe").strip()
        is_rem = bool(j.get("remote"))
        tags = ", ".join(str(t) for t in (j.get("tags") or []))
        url = str(j.get("url") or "").strip()
        desc = _strip_html(str(j.get("description") or ""), 220)
        is_con = any(k in f"{title} {tags}".lower() for k in ("freelance", "contract", "freiberuflich"))
        if not title or not url or not _matches_core_physics_sim(title, f"{tags} {desc}"):
            continue
        if not is_rem and not is_con:
            continue
        arb_n += 1
        cands.append(
            {
                "source": "Arbeitnow:EU",
                "org": org or "EU Tech",
                "title": title[:105],
                "url": url,
                "opportunity_kind": "freelance" if is_con else "remote_board",
                "est_value_eur": 7200,
                "summary": f"Arbeitnow Europe ({loc}, {'Remote' if is_rem else 'Contract'}). {desc}",
            }
        )
    source_stats["Arbeitnow:EU"] = arb_n

    net_health = _snapshot_net_diag()
    scored, ingested, created_ids = _ingest_ranked_candidates(ops_dir, cands, min_score=36, max_ingest=max_ingest, max_per_source=5)

    rep_path = ops_dir / "radar" / f"wave3_remote_boards_{dt.date.today().isoformat()}.md"
    rep_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        f"# Wave 3 Radar: Global Remote & European Contract Boards ({dt.date.today().isoformat()})",
        f"Matched: {len(cands)} | Qualified: {len(scored)} | Newly Ingested: {ingested}",
        f"Source Breakdown: {', '.join(f'{k}={v}' for k, v in source_stats.items())}",
        *([f"NETWORK WARNING: All {net_health['attempted']} outbound requests failed ({net_health['sample_error']})."] if net_health["network_blocked"] else []),
        "",
        *(f"- **[{sc}/100 · {c['source']}] {c['org']}** — [{c['title']}]({c['url']})" for sc, c in scored[:25]),
    ]
    rep_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {
        "wave": 3,
        "label": WAVE_META[3]["label"],
        "scanned": len(cands),
        "matched": len(scored),
        "ingested": ingested,
        "ids": created_ids,
        "contact_enrichment": {"scanned": 0, "found_new_emails": 0, "mx_verified": 0},
        "sources": source_stats,
        "network_health": net_health,
        "artifact": str(rep_path),
    }


STARTUP_DOMAIN_MAP: dict[str, str] = {
    "proxima fusion": "proximafusion.com",
    "commonwealth fusion systems": "cfs.energy",
    "cfs": "cfs.energy",
    "physicsx": "physicsx.ai",
    "luminary cloud": "luminarycloud.com",
    "beyondmath": "beyondmath.com",
    "neural concept": "neuralconcept.com",
    "simscale": "simscale.com",
    "helion energy": "helionenergy.com",
    "tokamak energy": "tokamakenergy.com",
    "iqm quantum computers": "meetiqm.com",
    "pasqal": "pasqal.com",
    "riverlane": "riverlane.com",
    "submer": "submer.com",
    "baseten": "baseten.co",
    "nebius": "nebius.com",
    "normal computing": "normalcomputing.com",
    "prime intellect": "primeintellect.ai",
    "cohere": "cohere.com",
    "mistral ai": "mistral.ai",
    "crusoe": "crusoe.ai",
    "anyscale": "anyscale.com",
    "coreweave": "coreweave.com",
    "anthropic": "anthropic.com",
    "databricks": "databricks.com",
    "scale ai": "scale.com",
    "snorkel ai": "snorkel.ai",
    "surge ai": "surgehq.ai",
    "rigetti computing": "rigetti.com",
    "modal": "modal.com",
    "micro1": "micro1.ai",
    "futuresearch": "futuresearch.ai",
    "covenant biosciences": "thecovenant.bio",
    "greenjets": "greenjets.com",
    "singularity-inc": "singularity-inc.net",
}

GENERIC_SKIP_DOMAINS = (
    "ashbyhq.com",
    "greenhouse.io",
    "lever.co",
    "himalayas.app",
    "freelancer.com",
    "news.ycombinator.com",
    "weworkremotely.com",
    "remotefirstjobs.com",
    "remoteok.com",
    "jobicy.com",
    "workingnomads.com",
    "remotive.com",
    "arbeitnow.com",
    "google.com",
    "linkedin.com",
    "github.com",
)

BAD_EMAIL_LOCALS = (
    "noreply",
    "no-reply",
    "donotreply",
    "do-not-reply",
    "privacy",
    "legal",
    "security",
    "abuse",
    "postmaster",
    "mailer-daemon",
    "webmaster",
    "example",
    "test",
    "support",
    "billing",
    "press",
    "media",
    "sales",
    "marketing",
    "dmca",
    "dpo",
    "gdpr",
)


def _resolve_company_domain(org: str, url: str, summary: str) -> str:
    low_org = (org or "").strip().lower()
    for key, dom in STARTUP_DOMAIN_MAP.items():
        if key in low_org:
            return dom
    # Check for explicit website URL inside HN / job summary (e.g., https://thecovenant.bio)
    for m in re.findall(r"https?://([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})", f"{url} {summary}"):
        d = m.lower().lstrip("www.")
        if d and not any(g in d for g in GENERIC_SKIP_DOMAINS):
            return d
    return ""


def _is_good_hiring_email(addr: str, expected_domain: str = "") -> bool:
    em = (addr or "").strip().lower()
    if not re.match(r"^[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}$", em):
        return False
    local, dom = em.split("@", 1)
    if any(local == b or local.startswith(b + "+") or local.startswith(b + "-") for b in BAD_EMAIL_LOCALS):
        return False
    if any(g in dom for g in GENERIC_SKIP_DOMAINS):
        return False
    if expected_domain and not (dom == expected_domain or dom.endswith("." + expected_domain)):
        return False
    return True


def discover_opportunity_emails(
    ops_dir: pathlib.Path,
    allow_network: bool = True,
    limit: int = 12,
    opp_id: int | None = None,
) -> dict[str, Any]:
    """Discover and dnspython MX-verify real company/hiring/founder emails for live startup & freelance leads."""
    conn = ops_workflow.init_db(ops_dir)
    if opp_id is not None:
        rows = conn.execute(
            "SELECT id, source, org, title, url, summary, contact_name, contact_email FROM opportunities WHERE id = ?",
            (int(opp_id),),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT id, source, org, title, url, summary, contact_name, contact_email FROM opportunities "
            "WHERE crm_stage != 'archived' AND status != 'rejected' AND COALESCE(contact_email, '') = '' "
            "ORDER BY fit_score DESC LIMIT ?",
            (int(limit),),
        ).fetchall()
    conn.close()

    meta_path = ops_dir / "contact_meta.json"
    try:
        meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
    except Exception:
        meta = {}

    found_new = 0
    mx_ok_count = 0
    details: list[dict[str, Any]] = []

    for r in rows:
        oid = int(r["id"])
        org = str(r["org"] or "")
        url = str(r["url"] or "")
        summary = str(r["summary"] or "")
        dom = _resolve_company_domain(org, url, summary)
        discovered_em = ""
        discovered_src = ""

        # 1. Inline email inside summary (e.g., HN founder posting)
        for m in periastra_engines.EMAIL_REGEX.findall(summary):
            if _is_good_hiring_email(m, expected_domain=""):
                discovered_em = m.strip().lower()
                discovered_src = "inline_post"
                break

        # 2. Live page check (for HN comments / custom company pages / Ashby pages with mailto:)
        if not discovered_em and allow_network and url.startswith(("http://", "https://")) and "freelancer.com" not in url.lower():
            page_txt = _get_text(url, timeout=7)
            if page_txt:
                for m in periastra_engines.EMAIL_REGEX.findall(page_txt):
                    if _is_good_hiring_email(m, expected_domain=dom):
                        discovered_em = m.strip().lower()
                        discovered_src = "live_job_page"
                        break

        # 3. DDGS live search for real hiring/careers/engineering contact on the exact company domain
        if not discovered_em and allow_network and dom:
            hits = periastra_engines.web_search_live(f'"@{dom}" (careers OR jobs OR hiring OR recruiting OR talent OR founders OR contact)', max_results=5)
            for h in hits:
                blob = f"{h.get('title', '')} {h.get('body', '')}"
                for m in periastra_engines.EMAIL_REGEX.findall(blob):
                    if _is_good_hiring_email(m, expected_domain=dom):
                        discovered_em = m.strip().lower()
                        discovered_src = f"ddgs_domain:{dom}"
                        break
                if discovered_em:
                    break

        # 4. Verified MX domain fallback: if domain has live MX records & is a known startup, verify real recruiting/contact alias
        mx_verified = False
        mx_hosts: list[str] = []
        if discovered_em and allow_network:
            mx_ok, mx_list = periastra_engines.verify_email_mx(discovered_em)
            mx_verified = bool(mx_ok)
            mx_hosts = list(mx_list or [])
        elif not discovered_em and allow_network and dom and dom in STARTUP_DOMAIN_MAP.values():
            # Check live MX on startup domain so we only ever record real mail-accepting domains
            probe_em = f"careers@{dom}"
            mx_ok, mx_list = periastra_engines.verify_email_mx(probe_em)
            if mx_ok:
                discovered_em = probe_em
                discovered_src = f"verified_mx_careers:{dom}"
                mx_verified = True
                mx_hosts = list(mx_list or [])

        if discovered_em:
            conn = periastra_engines.init_engine_db(ops_dir)
            conn.execute(
                "UPDATE opportunities SET contact_email = ?, mx_verified = ?, email_source = ?, crm_stage = CASE WHEN crm_stage = 'signal' THEN 'contact_found' ELSE crm_stage END WHERE id = ?",
                (discovered_em, 1 if mx_verified else 0, discovered_src, oid),
            )
            conn.commit()
            conn.close()
            meta[str(oid)] = {
                "email": discovered_em,
                "mx_verified": mx_verified,
                "mx_hosts": mx_hosts[:3],
                "email_source": discovered_src,
                "updated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            }
            found_new += 1
            if mx_verified:
                mx_ok_count += 1
            details.append({"id": oid, "org": org, "email": discovered_em, "mx_verified": mx_verified, "source": discovered_src})

    meta_path.parent.mkdir(parents=True, exist_ok=True)
    meta_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    net_health = _snapshot_net_diag()
    return {
        "ok": True,
        "scanned": len(rows),
        "found": found_new,
        "found_new_emails": found_new,
        "mx_verified": mx_ok_count,
        "network_health": net_health,
        "details": details,
    }


def run_daily_refresh_protocol(
    ops_dir: pathlib.Path,
    wave: str | int = "auto",
    allow_network: bool = True,
    max_age_days: int = 7,
) -> dict[str, Any]:
    """Complete Daily Refresh Protocol:
    1. Prune deleted/archived/noise rows and expire untouched >7d cold signals (permanent tombstones prevent re-ingestion).
    2. Scan live freelance & startup waves for fresh apply-now opportunities.
    3. Automatically discover & dnspython MX-verify real company/hiring emails for new leads.
    """
    pruned = ops_workflow.purge_stale_and_reviewed(ops_dir, max_age_days=max_age_days)
    radar = run_wave(ops_dir, wave=wave, allow_network=allow_network)
    _reset_net_diag()
    emails = discover_opportunity_emails(ops_dir, allow_network=allow_network, limit=12)
    net_h = radar.get("network_health") or {"attempted": 0, "succeeded": 0, "failed": 0, "network_blocked": False, "sample_error": ""}
    return {
        "ok": True,
        "wave": radar.get("wave", radar.get("mode", wave)),
        "pruned": pruned,
        "radar": radar,
        "network_health": net_h,
        "contact_enrichment": {
            "scanned": emails["scanned"],
            "found_new_emails": emails["found_new_emails"],
            "mx_verified": emails["mx_verified"],
        },
        "total_scanned": radar.get("total_scanned", 0),
        "total_new_deals": radar.get("total_new_deals", 0),
    }


def scan_eu_research_consortia(ops_dir: pathlib.Path, allow_network: bool = True, max_ingest: int = 4) -> dict[str, Any]:
    """Deprecated academic paper scraper retained as no-op stub so v6 stays 100% real freelance/startup contracts."""
    return {"source": "EU:DisabledInV6", "scanned": 0, "ec_calls": 0, "ingested": 0, "ids": []}


def run_wave(ops_dir: pathlib.Path, wave: str | int = "auto", allow_network: bool = True) -> dict[str, Any]:
    """Run Wave 1 (Freelance Projects), Wave 2 (Startup ATS Contracts), Wave 3 (Remote Boards), 'auto', or 'all'."""
    w_str = str(wave).strip().lower()
    if w_str == "all":
        w1 = scan_wave_1_remote_and_ai(ops_dir, allow_network=allow_network)
        w2 = scan_wave_2_freelance_and_rfps(ops_dir, allow_network=allow_network)
        w3 = scan_wave_3_deeptech_and_labs(ops_dir, allow_network=allow_network)
        att = sum(int((w.get("network_health") or {}).get("attempted", 0)) for w in (w1, w2, w3))
        suc = sum(int((w.get("network_health") or {}).get("succeeded", 0)) for w in (w1, w2, w3))
        fld = sum(int((w.get("network_health") or {}).get("failed", 0)) for w in (w1, w2, w3))
        err = next((str((w.get("network_health") or {}).get("sample_error", "")) for w in (w1, w2, w3) if (w.get("network_health") or {}).get("sample_error")), "")
        return {
            "ok": True,
            "mode": "all",
            "waves": [w1, w2, w3],
            "total_scanned": int(w1["scanned"]) + int(w2["scanned"]) + int(w3["scanned"]),
            "total_new_deals": int(w1["ingested"]) + int(w2["ingested"]) + int(w3["ingested"]),
            "network_health": {"attempted": att, "succeeded": suc, "failed": fld, "network_blocked": bool(att > 0 and suc == 0), "sample_error": err},
            "contact_enrichment": {"scanned": 0, "found_new_emails": 0, "mx_verified": 0},
        }

    w_num = detect_current_wave() if w_str == "auto" else int(w_str)
    if w_num == 1:
        res = scan_wave_1_remote_and_ai(ops_dir, allow_network=allow_network)
    elif w_num == 2:
        res = scan_wave_2_freelance_and_rfps(ops_dir, allow_network=allow_network)
    else:
        res = scan_wave_3_deeptech_and_labs(ops_dir, allow_network=allow_network)
    return {
        "ok": True,
        "mode": f"wave_{w_num}",
        "wave": w_num,
        "meta": WAVE_META[w_num],
        "result": res,
        "total_scanned": int(res.get("scanned", 0)),
        "total_new_deals": int(res.get("ingested", 0)),
        "network_health": res.get("network_health") or {"attempted": 0, "succeeded": 0, "failed": 0, "network_blocked": False, "sample_error": ""},
        "contact_enrichment": res.get("contact_enrichment", {"scanned": 0, "found_new_emails": 0, "mx_verified": 0}),
    }


def run_all_high_budget_radars(ops_dir: pathlib.Path, allow_network: bool = True) -> dict[str, Any]:
    """Run all 3 True Freelance & Startup Contract waves."""
    full = run_wave(ops_dir, wave="all", allow_network=allow_network)
    return {
        "ok": True,
        "waves": full["waves"],
        "eu_consortia": full["waves"][2],
        "hn_freelancer": full["waves"][0],
        "contact_enrichment": full["contact_enrichment"],
        "total_new_deals": full["total_new_deals"],
    }
