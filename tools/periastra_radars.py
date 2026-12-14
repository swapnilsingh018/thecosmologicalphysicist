#!/usr/bin/env python3
"""
Periastra 3-Wave Multi-Website Lead Discovery Engine (v5):
Divides live opportunity scouting across 3 realistic daily waves (09:00, 14:00, 19:00 Europe/Rome)
so every real remote job, AI/RLVR contract, freelance RFP, and deep-tech research opening is captured
without hitting rate limits or mixing noise into the pipeline.

  - Wave 1 (09:00 CET — Remote AI, RLVR, Scientific ML & Tech Job Boards):
      RemoteOK, Jobicy, WorkingNomads, Remotive, Arbeitnow EU, Deep-Tech Startup ATS
      (Ashby: Prime Intellect, Normal Computing, Modal, BeyondMath, Neural Concept, Proxima Fusion, Crusoe;
       Greenhouse: PhysicsX, SimScale, Scale AI, Nebius, CoreWeave — strictly excluding Mercor),
      plus DDGS live search for Mindrift, Surge AI, Alignerr, Turing, OpenTrain AI.

  - Wave 2 (14:00 CET — Freelance Marketplaces, Engineering RFPs & Founder/CTO Threads):
      Ask HN "Seeking Freelancer" (Algolia), Ask HN "Who Is Hiring" Remote/Contract/EU filter (Algolia),
      DDGS site-targeted search across Kolabtree, Upwork Freelance Jobs, Malt EU, CadCrowd, Toptal, Contra,
      plus live synced Gmail freelance alerts & warm replies.

  - Wave 3 (19:00 CET — Deep-Tech Labs, EU Grants, GitHub Pain Issues & Research Jobs):
      INSPIRE-HEP Open Jobs API, GitHub Open Issues (OpenFOAM/CHT/neuraloperator/GRPO),
      Official European Commission SEDIA Funding & Tenders API, OpenAlex 2025-2026 EU Labs,
      arXiv Live Preprints, plus Contact Discovery + dnspython MX email verification.
"""

from __future__ import annotations

import datetime as dt
import html
import json
import pathlib
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from typing import Any
from zoneinfo import ZoneInfo

import ops_workflow
import periastra_engines

try:
    import requests

    HAS_REQUESTS = True
except Exception:
    HAS_REQUESTS = False
    requests = None  # type: ignore[assignment]

USER_AGENT = "PeriastraOS/5.0 (Computational Physics Research; mailto:swapnilsingh.ph@gmail.com)"

TECH_FILTER_TERMS = (
    "physics",
    "physicist",
    "cfd",
    "openfoam",
    "thermal",
    "heat transfer",
    "simulation",
    "multiphysics",
    "finite element",
    "fea",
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
    "stem expert",
    "reinforcement learning",
    "scientific",
    "machine learning",
    "deep learning",
    "ml engineer",
    "ai engineer",
    "ai researcher",
    "research scientist",
    "research engineer",
    "applied scientist",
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
    "data scientist",
    "c++",
    "rust",
)

WAVE_META: dict[int, dict[str, str]] = {
    1: {
        "slot": "09:00",
        "label": "Wave 1 — Remote Jobs, AI/RLVR & Startup ATS",
        "short_label": "Wave 1 Remote & AI Jobs",
        "sites": "RemoteOK, Jobicy, WorkingNomads, Remotive, Arbeitnow EU, Ashby/Greenhouse Deep-Tech ATS, Mindrift/Surge/Alignerr/OpenTrain",
    },
    2: {
        "slot": "14:00",
        "label": "Wave 2 — Freelance Marketplaces & CTO/Founder RFPs",
        "short_label": "Wave 2 Freelance & Client RFPs",
        "sites": "Ask HN Seeking Freelancer, Ask HN Who Is Hiring (Remote/Contract), Kolabtree, Upwork, Malt EU, CadCrowd/Toptal/Contra, Gmail Alerts",
    },
    3: {
        "slot": "19:00",
        "label": "Wave 3 — Deep-Tech Labs, INSPIRE, GitHub & EU Grants",
        "short_label": "Wave 3 Deep-Tech & EU Labs",
        "sites": "INSPIRE-HEP Jobs, GitHub Open Issues, EC SEDIA Horizon/EuroHPC, OpenAlex EU Consortia, arXiv Preprints + MX Verifier",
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


def _strip_html(raw: str, max_len: int = 420) -> str:
    txt = html.unescape(re.sub(r"<[^>]+>", " ", str(raw or "")))
    return " ".join(txt.split()).strip()[:max_len]


def _get_json(url: str, timeout: int = 12, method: str = "GET", payload: dict[str, Any] | None = None) -> Any:
    if HAS_REQUESTS and requests is not None:
        try:
            headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
            if method == "POST":
                r = requests.post(url, json=payload or {}, headers=headers, timeout=timeout)
            else:
                r = requests.get(url, headers=headers, timeout=timeout)
            if r.status_code == 200:
                return r.json()
        except Exception:
            return None
        return None
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8") if method == "POST" else None,
        headers={"User-Agent": USER_AGENT, "Content-Type": "application/json", "Accept": "application/json"},
        method=method,
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8", errors="ignore"))
    except Exception:
        return None


def _get_text(url: str, timeout: int = 12) -> str:
    if HAS_REQUESTS and requests is not None:
        try:
            r = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=timeout)
            if r.status_code == 200:
                return r.text
        except Exception:
            return ""
        return ""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read().decode("utf-8", errors="ignore")
    except Exception:
        return ""


TECH_TITLE_TERMS = (
    "physics",
    "physicist",
    "cfd",
    "openfoam",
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
    "stem",
    "reinforcement learning",
    "scientific",
    "machine learning",
    "deep learning",
    "ml ",
    "ml/",
    "ai ",
    "ai/",
    "llm",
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
    "propulsion",
    "robotics",
    "quantitative",
    "quant ",
    "computational",
    "numerical",
    "optimization",
    "algorithm",
    "fluid",
    "mechanical",
    "energy",
    "battery",
    "c++",
    "rust",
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


def _matches_tech_title(title: str) -> bool:
    low = f" {(title or '').lower()} "
    return any(t in low for t in TECH_TITLE_TERMS)


def _is_clean_ddgs_job_hit(href: str, title: str) -> bool:
    if not href.startswith(("http://", "https://")):
        return False
    low = f"{title or ''} {href or ''}".lower()
    if low.strip().startswith("hire "):
        return False
    if any(p in low for p in DIRECTORY_NOISE_PATTERNS):
        return False
    return True


def _matches_tech_domain(text: str) -> bool:
    low = (text or "").lower()
    return any(t in low for t in TECH_FILTER_TERMS)


def _ingest_ranked_candidates(
    ops_dir: pathlib.Path,
    cands: list[dict[str, Any]],
    min_score: int = 44,
    max_ingest: int = 18,
    max_per_source: int = 5,
) -> tuple[list[tuple[int, dict[str, Any]]], int, list[int]]:
    scored: list[tuple[int, dict[str, Any]]] = []
    seen_urls: set[str] = set()
    for c in cands:
        title = str(c.get("title") or "").strip()
        summary = str(c.get("summary") or "").strip()
        org = str(c.get("org") or "").strip()
        url = str(c.get("url") or "").strip()
        src = str(c.get("source") or "Radar").strip()
        if not title or not ops_workflow.is_technical_opportunity_title(title):
            continue
        if not ops_workflow.is_contract_or_direct_lead(src, title, summary, org=org, url=url):
            continue
        ukey = url.lower() if url else f"{org.lower()}::{title.lower()}"
        if ukey in seen_urls:
            continue
        seen_urls.add(ukey)
        sc, _doms = ops_workflow.score_opportunity(title, summary)
        if sc >= min_score:
            scored.append((sc, c))

    scored.sort(
        key=lambda pair: (
            1 if str(pair[1].get("contact_email") or "").strip() else 0,
            pair[0],
        ),
        reverse=True,
    )

    ingested = 0
    created_ids: list[int] = []
    per_src_counts: dict[str, int] = {}
    for sc, c in scored:
        if ingested >= max_ingest:
            break
        src_bucket = str(c.get("source") or "Radar").split(":")[0]
        if per_src_counts.get(src_bucket, 0) >= max_per_source:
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
    return scored, ingested, created_ids


# =====================================================================
# WAVE 1 (09:00 CET) — REMOTE JOBS, AI/RLVR PLATFORMS & STARTUP ATS
# =====================================================================
def scan_wave_1_remote_and_ai(ops_dir: pathlib.Path, allow_network: bool = True, max_ingest: int = 18) -> dict[str, Any]:
    """Wave 1: RemoteOK, Jobicy, WorkingNomads, Remotive, Arbeitnow EU, Deep-Tech ATS (no Mercor), DDGS AI/RLVR."""
    if not allow_network:
        return {"wave": 1, "label": WAVE_META[1]["label"], "scanned": 0, "matched": 0, "ingested": 0, "ids": [], "sources": {}}

    cands: list[dict[str, Any]] = []
    source_stats: dict[str, int] = {}

    # 1. RemoteOK (100+ live remote postings)
    rok = _get_json("https://remoteok.com/api", timeout=14)
    rok_n = 0
    if isinstance(rok, list):
        for j in rok[1:]:
            if not isinstance(j, dict):
                continue
            title = str(j.get("position") or "").strip()
            org = str(j.get("company") or "").strip()
            tags = " ".join(str(t) for t in (j.get("tags") or []))
            loc = str(j.get("location") or "Worldwide Remote").strip() or "Worldwide Remote"
            desc = _strip_html(str(j.get("description") or ""), 280)
            blob = f"{title} {tags} {desc}"
            if not title or not _matches_tech_title(title):
                continue
            sal_min = j.get("salary_min") or 0
            sal_max = j.get("salary_max") or 0
            sal_note = f" Salary: ${sal_min:,}-${sal_max:,}." if sal_min and sal_max else ""
            url = str(j.get("apply_url") or j.get("url") or "").strip()
            rok_n += 1
            cands.append(
                {
                    "source": "RemoteOK",
                    "org": org or "RemoteOK Company",
                    "title": title,
                    "url": url,
                    "opportunity_kind": "remote_job",
                    "summary": f"RemoteOK ({loc}). Tags: {tags}.{sal_note} {desc}",
                }
            )
    source_stats["RemoteOK"] = rok_n

    # 2. Jobicy (Python + Data Science + AI remote roles)
    jobicy_n = 0
    for tag in ("python", "data-science", "ai"):
        jb = _get_json(f"https://jobicy.com/api/v2/remote-jobs?count=35&tag={tag}", timeout=12)
        for j in (jb or {}).get("jobs") or []:
            title = html.unescape(str(j.get("jobTitle") or "")).strip()
            org = html.unescape(str(j.get("companyName") or "")).strip()
            geo = str(j.get("jobGeo") or "Anywhere").strip()
            jtype = ", ".join(j.get("jobType") or []) if isinstance(j.get("jobType"), list) else str(j.get("jobType") or "Remote")
            excerpt = _strip_html(str(j.get("jobExcerpt") or ""), 260)
            if not title or not _matches_tech_title(title):
                continue
            sal = ""
            if j.get("annualSalaryMin") and j.get("annualSalaryMax"):
                sal = f" Salary: {j.get('salaryCurrency', 'USD')} {j['annualSalaryMin']}-{j['annualSalaryMax']}."
            jobicy_n += 1
            cands.append(
                {
                    "source": f"Jobicy:{tag}",
                    "org": org or "Jobicy Remote",
                    "title": title,
                    "url": str(j.get("url") or "").strip(),
                    "opportunity_kind": "remote_job",
                    "summary": f"Jobicy Remote ({geo}, {jtype}).{sal} {excerpt}",
                }
            )
    source_stats["Jobicy"] = jobicy_n

    # 3. WorkingNomads (exposed remote jobs)
    wn = _get_json("https://www.workingnomads.com/api/exposed_jobs/", timeout=14)
    wn_n = 0
    if isinstance(wn, list):
        for j in wn[:150]:
            title = str(j.get("title") or "").strip()
            org = str(j.get("company_name") or "").strip()
            cat = str(j.get("category_name") or "")
            tags = str(j.get("tags") or "")
            loc = str(j.get("location") or "Remote").strip()
            desc = _strip_html(str(j.get("description") or ""), 240)
            if not title or not _matches_tech_title(title):
                continue
            wn_n += 1
            cands.append(
                {
                    "source": "WorkingNomads",
                    "org": org or "WorkingNomads",
                    "title": title,
                    "url": str(j.get("url") or "").strip(),
                    "opportunity_kind": "remote_job",
                    "summary": f"WorkingNomads Remote ({loc}, {cat}, {tags}). {desc}",
                }
            )
    source_stats["WorkingNomads"] = wn_n

    # 4. Remotive (Data, Dev, Physics, Machine Learning)
    rem_n = 0
    rem_urls = (
        "https://remotive.com/api/remote-jobs?category=data&limit=25",
        "https://remotive.com/api/remote-jobs?search=machine%20learning&limit=20",
        "https://remotive.com/api/remote-jobs?search=physics&limit=15",
    )
    for rurl in rem_urls:
        rem = _get_json(rurl, timeout=12)
        for j in (rem or {}).get("jobs") or []:
            title = str(j.get("title") or "").strip()
            org = str(j.get("company_name") or "").strip()
            loc = str(j.get("candidate_required_location") or "Worldwide Remote").strip()
            jtype = str(j.get("job_type") or "remote")
            sal = str(j.get("salary") or "").strip()
            desc = _strip_html(str(j.get("description") or ""), 240)
            if not title or not _matches_tech_title(title):
                continue
            rem_n += 1
            cands.append(
                {
                    "source": "Remotive",
                    "org": org or "Remotive Remote",
                    "title": title,
                    "url": str(j.get("url") or "").strip(),
                    "opportunity_kind": "remote_job",
                    "summary": f"Remotive ({loc}, {jtype}{(', ' + sal) if sal else ''}). {desc}",
                }
            )
    source_stats["Remotive"] = rem_n

    # 5. Arbeitnow EU Job Board (300 live European jobs; prioritize remote/EU tech)
    arb_n = 0
    arb = _get_json("https://www.arbeitnow.com/api/job-board-api", timeout=14)
    for j in (arb or {}).get("data") or []:
        title = str(j.get("title") or "").strip()
        org = str(j.get("company_name") or "").strip()
        loc = str(j.get("location") or "Europe").strip()
        is_remote = bool(j.get("remote"))
        tags = ", ".join(str(t) for t in (j.get("tags") or []))
        desc = _strip_html(str(j.get("description") or ""), 240)
        if not title or not _matches_tech_title(title):
            continue
        arb_n += 1
        cands.append(
            {
                "source": "Arbeitnow:EU",
                "org": org or "EU Tech Company",
                "title": title,
                "url": str(j.get("url") or "").strip(),
                "opportunity_kind": "remote_job",
                "summary": f"Arbeitnow Europe ({loc}, {'Remote' if is_remote else 'Europe'}). Tags: {tags}. {desc}",
            }
        )
    source_stats["Arbeitnow:EU"] = arb_n

    # 6. Deep-Tech Startup ATS Boards (Ashby + Greenhouse — STRICTLY NO MERCOR)
    ats_n = 0
    ashby_boards = (
        ("primeintellect", "Prime Intellect"),
        ("normalcomputing", "Normal Computing"),
        ("modal", "Modal"),
        ("beyondmath", "BeyondMath"),
        ("neuralconcept", "Neural Concept"),
        ("proxima-fusion", "Proxima Fusion"),
        ("crusoe", "Crusoe"),
    )
    for slug, org_name in ashby_boards:
        data = _get_json(f"https://api.ashbyhq.com/posting-api/job-board/{slug}", timeout=10)
        for j in (data or {}).get("jobs") or []:
            title = str(j.get("title") or "").strip()
            loc = str(j.get("location") or j.get("locationName") or "").strip()
            is_rem = bool(j.get("isRemote"))
            emp = str(j.get("employmentType") or "")
            desc = _strip_html(str(j.get("descriptionPlain") or j.get("descriptionHtml") or ""), 260)
            if not title or not _matches_tech_title(title):
                continue
            ats_n += 1
            rem_tag = "Remote" if is_rem else loc
            cands.append(
                {
                    "source": f"Ashby:{slug}",
                    "org": org_name,
                    "title": title,
                    "url": str(j.get("jobUrl") or j.get("applyUrl") or "").strip(),
                    "opportunity_kind": "ai_rlvr_contract" if slug == "primeintellect" else "remote_job",
                    "summary": f"{org_name} ({rem_tag}, {emp}). {desc}",
                }
            )

    gh_boards = (
        ("physicsx", "PhysicsX"),
        ("simscale", "SimScale"),
        ("scaleai", "Scale AI"),
        ("nebius", "Nebius"),
        ("coreweave", "CoreWeave"),
    )
    for slug, org_name in gh_boards:
        data = _get_json(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs", timeout=10)
        for j in (data or {}).get("jobs") or []:
            title = str(j.get("title") or "").strip()
            loc_obj = j.get("location") or {}
            loc = str(loc_obj.get("name", "") if isinstance(loc_obj, dict) else loc_obj).strip()
            if not title or not _matches_tech_title(title):
                continue
            ats_n += 1
            cands.append(
                {
                    "source": f"Greenhouse:{slug}",
                    "org": org_name,
                    "title": title,
                    "url": str(j.get("absolute_url") or "").strip(),
                    "opportunity_kind": "ai_rlvr_contract" if slug == "scaleai" else "remote_job",
                    "summary": f"{org_name} ({loc}). Live opening: {title}.",
                }
            )
    source_stats["StartupATS"] = ats_n

    # 7. DDGS Live Search for High-Rate AI Training / RLVR Platforms (Mindrift, Surge, Alignerr, OpenTrain, Turing)
    rlvr_n = 0
    ddg_queries = (
        '("Mindrift" OR "Alignerr" OR "Surge AI") ("physics" OR "STEM" OR "reasoning") remote',
        '("OpenTrain AI" OR "Turing" OR "Outlier") ("physics" OR "scientific" OR "computational") remote contract',
    )
    for idx, q in enumerate(ddg_queries):
        if idx > 0:
            time.sleep(1.2)
        for h in periastra_engines.web_search_live(q, max_results=5):
            href = str(h.get("href") or "").strip()
            title = str(h.get("title") or "").strip()
            body = str(h.get("body") or "").strip()
            if not _is_clean_ddgs_job_hit(href, title) or "mercor" in f"{href} {title} {body}".lower():
                continue
            domain = urllib.parse.urlparse(href).netloc.replace("www.", "") or "AI Platform"
            rlvr_n += 1
            cands.append(
                {
                    "source": "DDGS:AI-RLVR",
                    "org": domain,
                    "title": title[:110],
                    "url": href,
                    "opportunity_kind": "ai_rlvr_contract",
                    "est_value_eur": 4800,
                    "summary": f"Live AI/RLVR contract board ({domain}, Remote): {body[:320]}",
                }
            )
    source_stats["DDGS:AI-RLVR"] = rlvr_n

    scored, ingested, created_ids = _ingest_ranked_candidates(ops_dir, cands, min_score=44, max_ingest=max_ingest, max_per_source=4)

    rep_path = ops_dir / "radar" / f"wave1_remote_ai_{dt.date.today().isoformat()}.md"
    rep_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        f"# Wave 1 Radar: Remote AI, RLVR & Deep-Tech Jobs ({dt.date.today().isoformat()})",
        f"Raw Technical Matches: {len(cands)} | Qualified: {len(scored)} | Newly Ingested: {ingested}",
        f"Source Breakdown: {', '.join(f'{k}={v}' for k, v in source_stats.items())}",
        "",
        *(f"- **[{sc}/100 · {c['source']}] {c['org']}** — [{c['title']}]({c['url']})" for sc, c in scored[:25]),
    ]
    rep_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {
        "wave": 1,
        "label": WAVE_META[1]["label"],
        "scanned": len(cands),
        "matched": len(scored),
        "ingested": ingested,
        "ids": created_ids,
        "sources": source_stats,
        "artifact": str(rep_path),
    }


# =====================================================================
# WAVE 2 (14:00 CET) — FREELANCE MARKETPLACES & FOUNDER/CTO RFPS
# =====================================================================
def scan_hn_freelancer_ctos(ops_dir: pathlib.Path, allow_network: bool = True, max_ingest: int = 8) -> dict[str, Any]:
    """Parse live monthly Ask HN 'Seeking Freelancer' + 'Who Is Hiring' (Remote/Contract/EU) founder threads."""
    if not allow_network:
        return {"source": "HN:Freelancer+Hiring", "scanned": 0, "matched": 0, "ingested": 0, "ids": []}

    cands: list[dict[str, Any]] = []
    scanned = 0

    # A. Ask HN: Freelancer? Seeking freelancer? (Direct buyer posts)
    stories = _get_json(
        "https://hn.algolia.com/api/v1/search_by_date?query=%22Seeking%20Freelancer%22&tags=story&hitsPerPage=2",
        timeout=12,
    )
    for st in ((stories or {}).get("hits") or [])[:2]:
        sid = str(st.get("objectID") or "")
        if not sid:
            continue
        item_data = _get_json(f"https://hn.algolia.com/api/v1/items/{sid}", timeout=12)
        for ch in ((item_data or {}).get("children") or [])[:80]:
            clean_txt = _strip_html(str(ch.get("text") or ""), 520)
            if len(clean_txt) < 40:
                continue
            scanned += 1
            low = clean_txt.lower()
            if "seeking work" in low[:90] and "seeking freelancer" not in low[:140]:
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
                    "summary": clean_txt[:420],
                    "url": f"https://news.ycombinator.com/item?id={cid}",
                    "contact_name": author,
                    "contact_email": c_email,
                    "contact_role": "HN Hiring Founder / CTO",
                    "est_value_eur": 8500,
                    "opportunity_kind": "freelance",
                }
            )

    # B. Ask HN: Who is hiring? (Filter strictly for Remote / Europe / Contract technical roles)
    hiring_stories = _get_json(
        "https://hn.algolia.com/api/v1/search_by_date?query=%22Ask%20HN%3A%20Who%20is%20hiring%22&tags=story&hitsPerPage=1",
        timeout=12,
    )
    for st in ((hiring_stories or {}).get("hits") or [])[:1]:
        sid = str(st.get("objectID") or "")
        if not sid:
            continue
        item_data = _get_json(f"https://hn.algolia.com/api/v1/items/{sid}", timeout=14)
        for ch in ((item_data or {}).get("children") or [])[:140]:
            clean_txt = _strip_html(str(ch.get("text") or ""), 520)
            if len(clean_txt) < 55:
                continue
            scanned += 1
            low = clean_txt.lower()
            if not any(k in low for k in ("remote", "europe", "eu ", "emea", "contract", "freelance", "worldwide")):
                continue
            if "us only" in low and not any(k in low for k in ("europe", "emea", "worldwide", "global", "anywhere")):
                continue
            if any(k in low for k in ("no visa sponsorship", "days a week required", "days/week in office", "no longer accepting")):
                continue
            if not _matches_tech_domain(clean_txt):
                continue
            # Prefer high-signal physics / simulation / ML / GPU / scientific posts
            if not any(k in low for k in ("physics", "simulation", "cfd", "thermal", "ml", "ai", "pytorch", "cuda", "gpu", "hpc", "scientific", "robotics", "rl", "rust", "c++")):
                continue
            em_m = periastra_engines.EMAIL_REGEX.search(clean_txt)
            c_email = em_m.group(1) if em_m and periastra_engines._is_valid_person_email(em_m.group(1)) else ""
            author = str(ch.get("author") or "HN Team")
            cid = str(ch.get("id") or sid)
            headline = clean_txt.split("|")[0][:56].strip() or author
            first_line = clean_txt[:104]
            cands.append(
                {
                    "source": "HN:WhoIsHiring",
                    "org": headline,
                    "title": first_line,
                    "summary": clean_txt[:420],
                    "url": f"https://news.ycombinator.com/item?id={cid}",
                    "contact_name": author,
                    "contact_email": c_email,
                    "contact_role": "HN Hiring Team",
                    "est_value_eur": 8000,
                    "opportunity_kind": "freelance" if ("contract" in low or "freelance" in low) else "remote_job",
                }
            )

    scored, ingested, created_ids = _ingest_ranked_candidates(ops_dir, cands, min_score=44, max_ingest=max_ingest, max_per_source=6)
    rep_path = ops_dir / "radar" / f"hn_freelancer_ctos_{dt.date.today().isoformat()}.md"
    rep_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        f"# HN Monthly Freelancer & Who-Is-Hiring Radar ({dt.date.today().isoformat()})",
        f"Comments Scanned: {scanned} | Qualified Technical Posts: {len(scored)} | Newly Ingested: {ingested}",
        "",
        *(
            f"- **[{sc}/100 · {c['source']}] {c['org']}** ({c.get('contact_email') or 'Apply via HN'}): [{c['title']}]({c['url']})"
            for sc, c in scored[:20]
        ),
    ]
    rep_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {"source": "HN:Freelancer+Hiring", "scanned": scanned, "matched": len(scored), "ingested": ingested, "ids": created_ids, "artifact": str(rep_path)}


def scan_wave_2_freelance_and_rfps(ops_dir: pathlib.Path, allow_network: bool = True, max_ingest: int = 16) -> dict[str, Any]:
    """Wave 2: Ask HN Seeking Freelancer + Who Is Hiring + DDGS Kolabtree/Upwork/Malt/CadCrowd/Toptal/Contra + Gmail Alerts."""
    if not allow_network:
        return {"wave": 2, "label": WAVE_META[2]["label"], "scanned": 0, "matched": 0, "ingested": 0, "ids": [], "sources": {}}

    hn = scan_hn_freelancer_ctos(ops_dir, allow_network=True, max_ingest=min(8, max_ingest))
    cands: list[dict[str, Any]] = []
    source_stats: dict[str, int] = {"HN:Freelancer+Hiring": int(hn.get("matched", 0))}

    # Multi-marketplace DDGS freelance radar
    marketplace_queries = (
        ("DDGS:Upwork", 'site:upwork.com/freelance-jobs ("OpenFOAM" OR "CFD" OR "COMSOL" OR "computational physics" OR "thermal")'),
        ("DDGS:Kolabtree", 'site:kolabtree.com ("CFD" OR "OpenFOAM" OR "finite element" OR "thermal" OR "physics")'),
        ("DDGS:FreelanceWeb", '("freelance" OR "contract") ("OpenFOAM" OR "CFD" OR "thermal simulation" OR "physics AI") remote'),
    )
    for idx, (src_tag, q) in enumerate(marketplace_queries):
        if idx > 0:
            time.sleep(1.2)
        hits = periastra_engines.web_search_live(q, max_results=5)
        kept = 0
        for h in hits:
            href = str(h.get("href") or "").strip()
            title = str(h.get("title") or "").strip()
            body = str(h.get("body") or "").strip()
            if not _is_clean_ddgs_job_hit(href, title) or "mercor" in f"{href} {title} {body}".lower():
                continue
            kept += 1
            domain = urllib.parse.urlparse(href).netloc.replace("www.", "") or src_tag
            cands.append(
                {
                    "source": src_tag,
                    "org": domain,
                    "title": title[:110],
                    "url": href,
                    "opportunity_kind": "freelance",
                    "est_value_eur": 6500,
                    "summary": f"Freelance marketplace listing ({domain}): {body[:340]}",
                }
            )
        source_stats[src_tag] = kept

    # Also scan cached Gmail snapshot for any Kolabtree/Upwork/Malt/OpenTrain/Direct alerts
    gmail_snap = ops_dir / "inbox" / "gmail_snapshot.json"
    gmail_n = 0
    if gmail_snap.exists():
        try:
            msgs = json.loads(gmail_snap.read_text(encoding="utf-8")).get("messages", [])
            for m in msgs:
                raw_from = str(m.get("from") or "")
                subj = str(m.get("subject") or "")
                snip = str(m.get("snippet") or "")
                blob = f"{raw_from} {subj} {snip}".lower()
                if "mercor" in blob:
                    continue
                if any(k in blob for k in ("kolabtree", "malt", "upwork", "opentrain", "micro1", "mindrift", "cfd", "openfoam", "thermal", "fusion", "adjoint", "propulsor")):
                    em_m = periastra_engines.EMAIL_REGEX.search(raw_from)
                    c_email = em_m.group(1) if em_m else ""
                    c_name = re.sub(r"<[^>]*>", "", raw_from).strip().strip('"')
                    org_guess = c_email.split("@")[1].split(".")[0].title() if "@" in c_email else (c_name or "Gmail Alert")
                    mid = str(m.get("id") or "")
                    gmail_n += 1
                    cands.append(
                        {
                            "source": "Gmail:Alert",
                            "org": org_guess,
                            "title": subj[:110] or "Inbound freelance/client inquiry",
                            "url": f"https://mail.google.com/mail/u/0/#inbox/{mid}" if mid else "",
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
    source_stats["Gmail:Alert"] = gmail_n

    scored, ingested_ddg, ids_ddg = _ingest_ranked_candidates(
        ops_dir, cands, min_score=42, max_ingest=max(4, max_ingest - int(hn.get("ingested", 0))), max_per_source=4
    )
    total_ingested = int(hn.get("ingested", 0)) + ingested_ddg
    all_ids = list(hn.get("ids") or []) + ids_ddg

    rep_path = ops_dir / "radar" / f"wave2_freelance_rfps_{dt.date.today().isoformat()}.md"
    rep_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        f"# Wave 2 Radar: Freelance Marketplaces & Founder/CTO RFPs ({dt.date.today().isoformat()})",
        f"HN Qualified: {hn.get('matched', 0)} | Marketplace/Gmail Matches: {len(scored)} | Newly Ingested: {total_ingested}",
        f"Source Breakdown: {', '.join(f'{k}={v}' for k, v in source_stats.items())}",
        "",
        *(f"- **[{sc}/100 · {c['source']}] {c['org']}** — [{c['title']}]({c['url']})" for sc, c in scored[:20]),
    ]
    rep_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {
        "wave": 2,
        "label": WAVE_META[2]["label"],
        "scanned": int(hn.get("scanned", 0)) + len(cands),
        "matched": int(hn.get("matched", 0)) + len(scored),
        "ingested": total_ingested,
        "ids": all_ids,
        "sources": source_stats,
        "artifact": str(rep_path),
    }


# =====================================================================
# WAVE 3 (19:00 CET) — DEEP-TECH LABS, INSPIRE JOBS, GITHUB & EU GRANTS
# =====================================================================
def scan_eu_research_consortia(ops_dir: pathlib.Path, allow_network: bool = True, max_ingest: int = 5) -> dict[str, Any]:
    """Query OpenAlex (2025-2026 European labs in fusion/thermal/CFD/DLC/RLVR) + EU SEDIA calls."""
    if not allow_network:
        return {"source": "EU:OpenAlex+SEDIA", "scanned": 0, "ec_calls": 0, "ingested": 0, "ids": []}

    cands: list[dict[str, Any]] = []
    queries = [
        ("conjugate heat transfer OR cold plate OR direct liquid cooling", 11000),
        ("stellarator MHD OR fusion magnet OR solenoidal neural operator", 14000),
    ]
    for q_str, est_eur in queries:
        q = urllib.parse.quote(q_str)
        url = (
            f"https://api.openalex.org/works?search={q}"
            "&filter=from_publication_date:2025-09-01,authorships.institutions.country_code:DE|FR|IT|CH|NL|GB|ES|SE"
            "&per-page=6&sort=cited_by_count:desc&mailto=swapnilsingh.ph@gmail.com"
        )
        data = _get_json(url, timeout=8)
        for w in (data or {}).get("results") or []:
            title = str(w.get("title") or "").strip()
            if not title or len(title) < 12:
                continue
            authorships = w.get("authorships") or []
            lead_name = ""
            inst_name = ""
            for a in authorships[:2]:
                auth = a.get("author") or {}
                if not lead_name and auth.get("display_name"):
                    lead_name = str(auth["display_name"]).strip()
                insts = a.get("institutions") or []
                if not inst_name and insts and isinstance(insts[0], dict):
                    inst_name = str(insts[0].get("display_name") or "").strip()
            doi = str(w.get("doi") or w.get("id") or "")
            arxiv_link = ""
            for loc in w.get("locations") or []:
                lurl = str(loc.get("landing_page_url") or loc.get("pdf_url") or "")
                if "arxiv.org" in lurl.lower():
                    arxiv_link = lurl
                    break
            target_url = arxiv_link or doi
            grants = w.get("grants") or []
            grant_note = f" Funded by {', '.join(str(g.get('funder_display_name', '')) for g in grants[:2])}." if grants else ""
            cands.append(
                {
                    "source": "EU:OpenAlex",
                    "org": inst_name or "EU Research Lab",
                    "title": title,
                    "contact_name": lead_name,
                    "contact_role": f"EU Principal Researcher ({inst_name})" if inst_name else "EU Researcher",
                    "url": target_url,
                    "opportunity_kind": "research_lab",
                    "est_value_eur": est_eur,
                    "summary": f"European computational physics research at {inst_name or 'EU lab'} by {lead_name}: {title}.{grant_note}",
                }
            )

    ec_url = (
        "https://api.tech.ec.europa.eu/search-api/prod/rest/search"
        "?apiKey=SEDIA&text=computational%20fluid%20dynamics%20OR%20fusion%20thermal%20OR%20digital%20twin%20cooling"
        "&pageSize=5&pageNumber=1"
    )
    ec_data = _get_json(ec_url, timeout=8, method="POST", payload={})
    ec_notes: list[str] = []
    for r in (ec_data or {}).get("results") or []:
        md = r.get("metadata") or {}
        t_list = md.get("title") or [r.get("summary") or "EU Horizon Call"]
        call_title = str(t_list[0]).strip()
        ident = str((md.get("identifier") or [""])[0]).strip()
        ec_notes.append(f"- [{ident or 'EU-CALL'}] {call_title[:120]}")

    rep_path = ops_dir / "radar" / f"eu_grants_consortia_{dt.date.today().isoformat()}.md"
    rep_path.parent.mkdir(parents=True, exist_ok=True)
    rep_lines = [
        f"# EU Horizon / EuroHPC & Research Consortia Radar ({dt.date.today().isoformat()})",
        f"OpenAlex EU Leads Scanned: {len(cands)} | EC SEDIA Portal Calls Matched: {len(ec_notes)}",
        "",
        "## EC Funding & Tenders Portal Signals",
        *(ec_notes or ["- No live SEDIA calls returned."]),
        "",
        "## Top European Physics & Multiphysics Labs",
        *(f"- **{c['org']}** ({c['contact_name']}): [{c['title']}]({c['url']})" for c in cands[:12]),
    ]
    rep_path.write_text("\n".join(rep_lines) + "\n", encoding="utf-8")

    _scored, ingested, created_ids = _ingest_ranked_candidates(ops_dir, cands, min_score=50, max_ingest=max_ingest, max_per_source=max_ingest)
    return {"source": "EU:OpenAlex+SEDIA", "scanned": len(cands), "ec_calls": len(ec_notes), "ingested": ingested, "ids": created_ids, "artifact": str(rep_path)}


def scan_wave_3_deeptech_and_labs(ops_dir: pathlib.Path, allow_network: bool = True, max_ingest: int = 14) -> dict[str, Any]:
    """Wave 3: INSPIRE-HEP Open Jobs, GitHub Open Technical Issues, EC SEDIA, OpenAlex EU Labs, arXiv + Contact/MX Enricher."""
    if not allow_network:
        return {"wave": 3, "label": WAVE_META[3]["label"], "scanned": 0, "matched": 0, "ingested": 0, "ids": [], "sources": {}}

    eu = scan_eu_research_consortia(ops_dir, allow_network=True, max_ingest=4)
    cands: list[dict[str, Any]] = []
    source_stats: dict[str, int] = {
        "EU:OpenAlex": int(eu.get("scanned", 0)),
        "EU:SEDIA": int(eu.get("ec_calls", 0)),
    }

    # 1. INSPIRE-HEP Live Open Jobs (European & Remote Computational Physics / ML / HPC / Cosmology)
    ins_n = 0
    ins = _get_json("https://inspirehep.net/api/jobs?sort=mostrecent&size=25&status=open", timeout=9)
    for hit in ((ins or {}).get("hits") or {}).get("hits") or []:
        jid = str(hit.get("id") or "").strip()
        md = hit.get("metadata") or {}
        pos = str(md.get("position") or "").strip()
        insts = [str(i.get("value") or "") for i in (md.get("institutions") or []) if isinstance(i, dict)]
        org = insts[0] if insts else "INSPIRE Research Institute"
        regions = ", ".join(str(r) for r in (md.get("regions") or []))
        ranks = ", ".join(str(r) for r in (md.get("ranks") or []))
        desc = _strip_html(str(md.get("description") or ""), 280)
        if not pos:
            continue
        blob = f"{pos} {org} {regions} {ranks} {desc}".lower()
        # Keep European / global computational, ML, numerical, cosmology, HPC, physics research jobs
        if not any(k in blob for k in ("computational", "simulation", "machine learning", "ai", "cosmology", "hpc", "numerical", "data", "software", "physics", "europe", "italy", "remote")):
            continue
        # Extract verified contact email directly from INSPIRE metadata when listed
        c_email = ""
        c_name = ""
        for cd in md.get("contact_details") or []:
            if isinstance(cd, dict):
                if not c_email and cd.get("email") and periastra_engines._is_valid_person_email(str(cd["email"])):
                    c_email = str(cd["email"]).strip()
                if not c_name and cd.get("name"):
                    c_name = str(cd["name"]).strip()
        ins_n += 1
        cands.append(
            {
                "source": "INSPIRE:Jobs",
                "org": org,
                "title": pos[:110],
                "url": f"https://inspirehep.net/jobs/{jid}" if jid else "",
                "contact_name": c_name,
                "contact_email": c_email,
                "contact_role": f"INSPIRE Hiring Contact ({org})",
                "opportunity_kind": "remote_job" if "remote" in blob else "research_lab",
                "est_value_eur": 9000,
                "summary": f"INSPIRE-HEP Open Position ({regions or 'Global'}, {ranks}). {org}: {desc}",
            }
        )
    source_stats["INSPIRE:Jobs"] = ins_n

    # 2. GitHub Open Technical Pain Issues (OpenFOAM / CHT / NeuralOperator / GRPO / PINN)
    gh_n = 0
    q_gh = urllib.parse.quote("(chtMultiRegionFoam OR OpenFOAM OR neuraloperator OR GRPOTrainer) is:issue is:open")
    gh_data = _get_json(f"https://api.github.com/search/issues?q={q_gh}&sort=updated&per_page=8", timeout=12)
    for it in (gh_data or {}).get("items") or []:
        repo = str(it.get("repository_url") or "").split("/")[-1]
        title = str(it.get("title") or "").strip()
        hurl = str(it.get("html_url") or "").strip()
        body = _strip_html(str(it.get("body") or ""), 280)
        login = str((it.get("user") or {}).get("login") or "")
        if not title or not hurl:
            continue
        gh_n += 1
        cands.append(
            {
                "source": "GitHub:Issues",
                "org": repo or "GitHub",
                "title": f"[{repo}] {title[:96]}",
                "url": hurl,
                "contact_name": login,
                "contact_role": f"GitHub Engineer (@{login})",
                "opportunity_kind": "research_lab",
                "est_value_eur": 7500,
                "summary": f"Open GitHub technical issue in {repo} by @{login}: {title}. {body}",
            }
        )
    source_stats["GitHub:Issues"] = gh_n

    # 3. arXiv Live Preprints (cold plate, neural operator, RLVR, conjugate heat transfer)
    arx_n = 0
    q_arx = urllib.parse.quote('all:"cold plate" OR all:"neural operator" OR all:"RLVR" OR all:"conjugate heat transfer"')
    xml_txt = _get_text(
        f"https://export.arxiv.org/api/query?search_query={q_arx}&sortBy=submittedDate&sortOrder=descending&max_results=8",
        timeout=9,
    )
    if xml_txt:
        try:
            ns = {"a": "http://www.w3.org/2005/Atom"}
            tree = ET.fromstring(xml_txt)
            for e in tree.findall("a:entry", ns):
                title = " ".join((e.findtext("a:title", "", ns)).split())
                abstract = " ".join((e.findtext("a:summary", "", ns)).split())[:260]
                link = (e.findtext("a:id", "", ns) or "").strip()
                authors = [a.findtext("a:name", "", ns) for a in e.findall("a:author", ns)[:2]]
                lead_author = authors[0] if authors else "Research Author"
                if not title or not link:
                    continue
                arx_n += 1
                cands.append(
                    {
                        "source": "arXiv:Author",
                        "org": f"arXiv Lab ({lead_author})",
                        "title": title[:110],
                        "url": link,
                        "contact_name": lead_author,
                        "contact_role": "Lead arXiv Author",
                        "opportunity_kind": "research_lab",
                        "est_value_eur": 9500,
                        "summary": f"Recent arXiv preprint by {', '.join(authors)}: {abstract}",
                    }
                )
        except Exception:
            pass
    source_stats["arXiv:Author"] = arx_n

    scored, ingested_extra, ids_extra = _ingest_ranked_candidates(
        ops_dir, cands, min_score=44, max_ingest=max(4, max_ingest - int(eu.get("ingested", 0))), max_per_source=4
    )

    # Automatic Contact Discovery + dnspython MX Verifier on new Wave 3 leads (fast cap=3)
    mx = periastra_engines.enrich_missing_contacts(ops_dir, allow_network=True, limit=3)

    total_ingested = int(eu.get("ingested", 0)) + ingested_extra
    all_ids = list(eu.get("ids") or []) + ids_extra

    rep_path = ops_dir / "radar" / f"wave3_deeptech_labs_{dt.date.today().isoformat()}.md"
    rep_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        f"# Wave 3 Radar: Deep-Tech Labs, INSPIRE, GitHub & EU Grants ({dt.date.today().isoformat()})",
        f"EU OpenAlex: {eu.get('scanned', 0)} | EC SEDIA Calls: {eu.get('ec_calls', 0)} | INSPIRE+GitHub+arXiv Qualified: {len(scored)} | Newly Ingested: {total_ingested} | New MX Emails: {mx.get('found_new_emails', 0)}",
        "",
        *(f"- **[{sc}/100 · {c['source']}] {c['org']}** — [{c['title']}]({c['url']})" for sc, c in scored[:20]),
    ]
    rep_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {
        "wave": 3,
        "label": WAVE_META[3]["label"],
        "scanned": int(eu.get("scanned", 0)) + len(cands),
        "matched": int(eu.get("scanned", 0)) + len(scored),
        "ingested": total_ingested,
        "ids": all_ids,
        "ec_calls": int(eu.get("ec_calls", 0)),
        "contact_enrichment": {
            "scanned": mx.get("scanned", 0),
            "found_new_emails": mx.get("found_new_emails", 0),
            "mx_verified": mx.get("mx_verified", 0),
        },
        "sources": source_stats,
        "artifact": str(rep_path),
    }


def run_wave(ops_dir: pathlib.Path, wave: str | int = "auto", allow_network: bool = True) -> dict[str, Any]:
    """Run Wave 1, Wave 2, Wave 3, 'auto' (by Europe/Rome time), or 'all' (all 3 waves)."""
    w_str = str(wave).strip().lower()
    if w_str == "all":
        w1 = scan_wave_1_remote_and_ai(ops_dir, allow_network=allow_network)
        w2 = scan_wave_2_freelance_and_rfps(ops_dir, allow_network=allow_network)
        w3 = scan_wave_3_deeptech_and_labs(ops_dir, allow_network=allow_network)
        return {
            "ok": True,
            "mode": "all",
            "waves": [w1, w2, w3],
            "total_scanned": int(w1["scanned"]) + int(w2["scanned"]) + int(w3["scanned"]),
            "total_new_deals": int(w1["ingested"]) + int(w2["ingested"]) + int(w3["ingested"]),
            "contact_enrichment": w3.get("contact_enrichment", {"scanned": 0, "found_new_emails": 0, "mx_verified": 0}),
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
        "contact_enrichment": res.get("contact_enrichment", {"scanned": 0, "found_new_emails": 0, "mx_verified": 0}),
    }


def run_all_high_budget_radars(ops_dir: pathlib.Path, allow_network: bool = True) -> dict[str, Any]:
    """Backward-compatible helper: runs all 3 waves when network is enabled (or returns clean empty struct offline)."""
    if not allow_network:
        eu = scan_eu_research_consortia(ops_dir, allow_network=False)
        hn = scan_hn_freelancer_ctos(ops_dir, allow_network=False)
        mx = periastra_engines.enrich_missing_contacts(ops_dir, allow_network=False, limit=10)
        return {
            "ok": True,
            "eu_consortia": eu,
            "hn_freelancer": hn,
            "contact_enrichment": {
                "scanned": mx["scanned"],
                "found_new_emails": mx["found_new_emails"],
                "mx_verified": mx["mx_verified"],
            },
            "total_new_deals": 0,
        }
    full = run_wave(ops_dir, wave="all", allow_network=True)
    return {
        "ok": True,
        "waves": full["waves"],
        "eu_consortia": full["waves"][2],
        "hn_freelancer": full["waves"][1],
        "contact_enrichment": full["contact_enrichment"],
        "total_new_deals": full["total_new_deals"],
    }
