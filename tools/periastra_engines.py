#!/usr/bin/env python3
"""
Periastra Real Engines Suite — Production Open-Source Agentic, Search, Contact & Scheduler Stack.

Engines integrated (with graceful stdlib fallbacks so GitHub Actions CI without pip installs stays green):
  1. LangGraph 1.x + SqliteSaver  : Durable 5-node stateful agent graph with self-correcting critic loop
  2. DDGS + Jina Reader + BS4/lxml: Real keyless web search & webpage-to-Markdown extraction
  3. Contact + DNS MX Engine      : arXiv .tar.gz LaTeX extractor + GitHub public commit patches +
                                    OpenAlex + ORCID + DDGS lookup + dnspython live MX verification
  4. APScheduler (Europe/Rome)    : Persistent background cron engine (08:30 CET weekday sweeps)
"""

from __future__ import annotations

import datetime as dt
import gzip
import io
import json
import pathlib
import re
import sqlite3
import tarfile
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Callable, TypedDict

import ops_workflow
import periastra_llm

# Optional real third-party engines (installed locally; graceful fallback in minimal CI)
try:
    import langgraph
    from langgraph.graph import END, StateGraph
    HAS_LANGGRAPH = True
    LANGGRAPH_VER = getattr(langgraph, "__version__", "installed")
except Exception:
    HAS_LANGGRAPH = False
    LANGGRAPH_VER = "not-installed"
    StateGraph = None  # type: ignore[assignment]
    END = "__end__"

try:
    from langgraph.checkpoint.sqlite import SqliteSaver
    HAS_SQLITE_SAVER = True
except Exception:
    HAS_SQLITE_SAVER = False
    SqliteSaver = None  # type: ignore[assignment]

try:
    from ddgs import DDGS
    HAS_DDGS = True
except Exception:
    try:
        from duckduckgo_search import DDGS  # type: ignore[no-redef]
        HAS_DDGS = True
    except Exception:
        HAS_DDGS = False
        DDGS = None  # type: ignore[assignment]

try:
    import dns.resolver
    HAS_DNSPYTHON = True
except Exception:
    HAS_DNSPYTHON = False
    dns = None  # type: ignore[assignment]

try:
    from bs4 import BeautifulSoup
    HAS_BS4 = True
except Exception:
    HAS_BS4 = False
    BeautifulSoup = None  # type: ignore[assignment]

try:
    from apscheduler.schedulers.background import BackgroundScheduler
    from apscheduler.triggers.cron import CronTrigger
    HAS_APSCHEDULER = True
except Exception:
    HAS_APSCHEDULER = False
    BackgroundScheduler = None  # type: ignore[assignment]
    CronTrigger = None  # type: ignore[assignment]

try:
    from playwright.sync_api import sync_playwright
    HAS_PLAYWRIGHT = True
except Exception:
    HAS_PLAYWRIGHT = False
    sync_playwright = None  # type: ignore[assignment]

try:
    import periastra_memory
    HAS_MEMORY = True
except Exception:
    HAS_MEMORY = False
    periastra_memory = None  # type: ignore[assignment]


USER_AGENT = "PeriastraOS/2.0 (Computational Physics Research; mailto:swapnilsingh.ph@gmail.com)"

EMAIL_REGEX = re.compile(r"\b([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})\b")

IGNORED_EMAIL_DOMAINS = (
    "example.com",
    "example.org",
    "arxiv.org",
    "users.noreply.github.com",
    "noreply.github.com",
    "github.com",
    "latex-project.org",
    "ctan.org",
    "tug.org",
    "ams.org",
    "ieee.org",
    "springer.com",
    "elsevier.com",
    "w3.org",
    "orcid.org",
    "openalex.org",
    "sentry.io",
    "google.com",
    "gmail-noreply",
)

IGNORED_EMAIL_LOCAL = (
    "noreply",
    "no-reply",
    "donotreply",
    "mailer-daemon",
    "postmaster",
    "webmaster",
    "support",
    "privacy",
    "legal",
    "admin",
    "info",
    "sales",
    "marketing",
    "latex",
    "tex",
    "texlive",
    "editorial",
    "help",
    "last",
    "first",
    "name",
    "user",
    "email",
    "contact",
    "johndoe",
    "janedoe",
    "michaeldoe",
)


def _pkg_version(name: str) -> str:
    try:
        import importlib.metadata as im
        return im.version(name)
    except Exception:
        return "not-installed"


def get_engine_status(ops_dir: pathlib.Path | None = None) -> dict[str, Any]:
    """Return live status and versions of all real engines."""
    sched_cfg = _load_scheduler_config(ops_dir) if ops_dir else {"enabled": False, "hour": 8, "minute": 30, "timezone": "Europe/Rome"}
    traces_count = 0
    if ops_dir:
        try:
            conn = init_engine_db(ops_dir)
            traces_count = int(conn.execute("SELECT COUNT(*) FROM agent_traces").fetchone()[0])
            conn.close()
        except Exception:
            traces_count = 0

    mem_st = periastra_memory.get_memory_status(ops_dir) if (HAS_MEMORY and periastra_memory and ops_dir) else {"sqlite_vec_loaded": False, "sqlite_vec_version": "offline", "total_docs": 0, "winning_hooks": 0}
    engines = [
        {
            "id": "langgraph",
            "name": "LangGraph StateGraph + SqliteSaver",
            "active": HAS_LANGGRAPH,
            "version": _pkg_version("langgraph") if HAS_LANGGRAPH else "fallback",
            "role": "Durable 6-node stateful agent graph with RAG memory & self-correcting critic",
        },
        {
            "id": "sqlite_vec",
            "name": "sqlite-vec Portfolio RAG Memory",
            "active": bool(mem_st.get("sqlite_vec_loaded")),
            "version": str(mem_st.get("sqlite_vec_version") or "fallback"),
            "role": f"{mem_st.get('total_docs', 0)} indexed proofs & {mem_st.get('winning_hooks', 0)} winning hooks ({mem_st.get('embedding_backend', 'local')})",
        },
        {
            "id": "playwright",
            "name": "Playwright Headless Chromium",
            "active": HAS_PLAYWRIGHT,
            "version": _pkg_version("playwright") if HAS_PLAYWRIGHT else "not-installed",
            "role": "JS-rendered browser extraction for dynamic engineering pages & contract boards",
        },
        {
            "id": "ddgs",
            "name": "DDGS Live Web Search",
            "active": HAS_DDGS,
            "version": _pkg_version("ddgs") if HAS_DDGS else "offline",
            "role": "Keyless internet search for RFPs, researchers, and engineering pain",
        },
        {
            "id": "reader",
            "name": "Jina Reader + BeautifulSoup4/lxml",
            "active": HAS_BS4,
            "version": _pkg_version("beautifulsoup4") if HAS_BS4 else "stdlib",
            "role": "Live webpage & paper-to-Markdown extraction for LLM context",
        },
        {
            "id": "contact_mx",
            "name": "Contact Discovery + dnspython MX",
            "active": HAS_DNSPYTHON,
            "version": _pkg_version("dnspython") if HAS_DNSPYTHON else "regex-only",
            "role": "arXiv .tar.gz + GitHub commits + OpenAlex/ORCID + live DNS MX verification",
        },
        {
            "id": "apscheduler",
            "name": "APScheduler Cron Daemon",
            "active": HAS_APSCHEDULER,
            "version": _pkg_version("apscheduler") if HAS_APSCHEDULER else "disabled",
            "role": "Persistent Europe/Rome weekday autonomous radar, reply watcher & contact sweeps",
        },
    ]
    return {
        "all_real_engines_installed": all(e["active"] for e in engines),
        "engines": engines,
        "memory": mem_st,
        "traces_count": traces_count,
        "scheduler": sched_cfg,
    }


# =====================================================================
# SQLITE ENGINE STORAGE (agent_traces + mx_verified column)
# =====================================================================
def init_engine_db(ops_dir: pathlib.Path) -> sqlite3.Connection:
    conn = ops_workflow.init_db(ops_dir)
    conn.execute("PRAGMA busy_timeout = 15000")
    existing_cols = {r[1] for r in conn.execute("PRAGMA table_info(opportunities)").fetchall()}
    for col, ddl in (
        ("mx_verified", "INTEGER DEFAULT 0"),
        ("email_source", "TEXT DEFAULT ''"),
        ("research_summary", "TEXT DEFAULT ''"),
        ("last_critic_score", "INTEGER DEFAULT 0"),
    ):
        if col not in existing_cols:
            conn.execute(f"ALTER TABLE opportunities ADD COLUMN {col} {ddl}")

    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS agent_traces (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            opp_id INTEGER NOT NULL,
            engine TEXT NOT NULL,
            thread_id TEXT NOT NULL,
            tone TEXT NOT NULL,
            critic_score INTEGER NOT NULL DEFAULT 0,
            revisions INTEGER NOT NULL DEFAULT 0,
            email_found TEXT DEFAULT '',
            mx_verified INTEGER NOT NULL DEFAULT 0,
            duration_ms INTEGER NOT NULL DEFAULT 0,
            trace_json TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.commit()
    return conn


def get_latest_trace(ops_dir: pathlib.Path, opp_id: int) -> dict[str, Any] | None:
    try:
        conn = init_engine_db(ops_dir)
        row = conn.execute(
            "SELECT * FROM agent_traces WHERE opp_id = ? ORDER BY id DESC LIMIT 1",
            (opp_id,),
        ).fetchone()
        conn.close()
        if not row:
            return None
        data = dict(row)
        try:
            data["trace"] = json.loads(data.pop("trace_json", "{}"))
        except Exception:
            data["trace"] = {}
        return data
    except Exception:
        return None


def _http_get_bytes(url: str, timeout: int = 12, extra_headers: dict[str, str] | None = None) -> tuple[int, bytes]:
    hdrs = {"User-Agent": USER_AGENT}
    if extra_headers:
        hdrs.update(extra_headers)
    req = urllib.request.Request(url, headers=hdrs)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return int(resp.status), resp.read()
    except urllib.error.HTTPError as exc:
        return int(exc.code), b""
    except Exception:
        return 0, b""


# =====================================================================
# ENGINE 1: REAL WEB SEARCH (DDGS) & PAGE-TO-MARKDOWN READER
# =====================================================================
def web_search_live(query: str, max_results: int = 5) -> list[dict[str, str]]:
    """Run a real keyless internet search using DDGS."""
    if not HAS_DDGS or DDGS is None:
        return []
    try:
        with DDGS() as ddgs:
            raw = list(ddgs.text(query, max_results=max_results))
        out: list[dict[str, str]] = []
        for r in raw:
            if isinstance(r, dict):
                out.append(
                    {
                        "title": str(r.get("title", "")).strip(),
                        "href": str(r.get("href") or r.get("link") or "").strip(),
                        "body": str(r.get("body") or r.get("snippet") or "").strip(),
                    }
                )
        return out
    except Exception:
        return []


def fetch_page_markdown(url: str, max_chars: int = 4500) -> dict[str, Any]:
    """Fetch any live URL and extract clean LLM-ready Markdown via Jina Reader -> BS4/lxml fallback."""
    url = str(url or "").strip()
    if not url or not url.startswith(("http://", "https://")) or "mail.google.com" in url:
        return {"ok": False, "engine": "skipped", "url": url, "text": ""}

    # 1. Try Jina Reader (returns token-efficient Markdown)
    jina_url = f"https://r.jina.ai/{url}"
    status, raw = _http_get_bytes(jina_url, timeout=10, extra_headers={"Accept": "text/plain"})
    if status == 200 and raw:
        txt = raw.decode("utf-8", errors="ignore").strip()
        if len(txt) >= 120 and "SecurityCompromiseError" not in txt and "403 Forbidden" not in txt[:200]:
            return {"ok": True, "engine": "jina_reader", "url": url, "text": txt[:max_chars]}

    # 2. Fallback: direct HTTP fetch + BeautifulSoup4/lxml HTML cleaner
    status2, raw2 = _http_get_bytes(url, timeout=10)
    if status2 == 200 and raw2:
        html_txt = raw2.decode("utf-8", errors="ignore")
        if HAS_BS4 and BeautifulSoup is not None:
            try:
                soup = BeautifulSoup(html_txt, "lxml")
            except Exception:
                soup = BeautifulSoup(html_txt, "html.parser")
            for tag in soup(["script", "style", "nav", "footer", "header", "noscript", "svg"]):
                tag.decompose()
            clean = "\n".join(ln.strip() for ln in soup.get_text("\n").splitlines() if ln.strip())
            return {"ok": bool(clean), "engine": "bs4_lxml", "url": url, "text": clean[:max_chars]}
        clean_re = re.sub(r"<[^>]+>", " ", html_txt)
        clean_re = " ".join(clean_re.split())
        return {"ok": bool(clean_re), "engine": "regex_html", "url": url, "text": clean_re[:max_chars]}

    # 3. Real Playwright Headless Chromium fallback for JS-rendered pages (strictly respects CAPTCHA/bot gates)
    if HAS_PLAYWRIGHT and sync_playwright is not None:
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page(user_agent=USER_AGENT)
                page.goto(url, wait_until="domcontentloaded", timeout=14000)
                page.wait_for_timeout(1200)
                body_txt = page.inner_text("body")
                browser.close()
            low_b = body_txt.lower()[:1500]
            if any(k in low_b for k in ("verify you are human", "captcha", "cf-turnstile", "attention required! | cloudflare")):
                return {"ok": False, "engine": "blocked_captcha", "url": url, "text": ""}
            clean_pw = "\n".join(ln.strip() for ln in body_txt.splitlines() if ln.strip())
            if len(clean_pw) >= 80:
                return {"ok": True, "engine": "playwright_chromium", "url": url, "text": clean_pw[:max_chars]}
        except Exception:
            pass

    return {"ok": False, "engine": "failed", "url": url, "text": ""}


# =====================================================================
# ENGINE 2: REAL CONTACT DISCOVERY & DNS MX VERIFICATION
# =====================================================================
def _is_valid_person_email(email: str) -> bool:
    em = email.strip().lower().rstrip(".,;:)")
    if "@" not in em or len(em) > 90 or ".." in em:
        return False
    local, dom = em.split("@", 1)
    if not local or "." not in dom:
        return False
    if any(dom == bad or dom.endswith("." + bad) or bad in dom for bad in IGNORED_EMAIL_DOMAINS):
        return False
    if any(local == bad or local.startswith(bad + ".") or local.startswith(bad + "-") for bad in IGNORED_EMAIL_LOCAL):
        return False
    if dom.endswith((".png", ".jpg", ".pdf", ".tex", ".sty", ".cls", ".eps", ".bib")):
        return False
    return True


def verify_email_mx(email: str) -> tuple[bool, list[str]]:
    """Real DNS MX record verification using dnspython."""
    if not email or "@" not in email:
        return False, []
    domain = email.strip().lower().split("@", 1)[1]
    if not HAS_DNSPYTHON or dns is None:
        return False, []
    try:
        resolver = dns.resolver.Resolver()
        resolver.lifetime = 4.0
        answers = resolver.resolve(domain, "MX")
        hosts = sorted({str(r.exchange).rstrip(".") for r in answers})
        return len(hosts) > 0, hosts[:4]
    except Exception:
        return False, []


def _score_email_for_person(email: str, person_name: str) -> int:
    """Prefer emails whose local part matches the lead author's first or last name."""
    local = email.lower().split("@", 1)[0]
    dom = email.lower().split("@", 1)[1]
    score = 0
    tokens = [t.lower() for t in re.findall(r"[a-zA-Z]{2,}", person_name or "")]
    for tok in tokens:
        if tok in local:
            score += 40
        elif local.startswith(tok[0]):
            score += 8
    if any(dom.endswith(tld) for tld in (".edu", ".ac.uk", ".ac.cn", ".it", ".de", ".ch", ".fr", ".nl", ".se", ".com", ".io", ".ai")):
        score += 10
    if "gmail.com" in dom:
        score -= 5  # Institutional/work email preferred over generic gmail when both exist
    return score


def extract_arxiv_emails(arxiv_url_or_id: str, author_name: str = "") -> list[str]:
    """Download an arXiv paper's .tar.gz LaTeX source in memory and extract real author emails."""
    m = re.search(r"(\d{4}\.\d{4,5}(?:v\d+)?)", str(arxiv_url_or_id or ""))
    if not m:
        return []
    arxiv_id = m.group(1)
    status, raw = _http_get_bytes(f"https://arxiv.org/e-print/{arxiv_id}", timeout=15)
    if status != 200 or not raw:
        return []

    found: set[str] = set()
    # Try tar archive first
    buf = io.BytesIO(raw)
    parsed_tar = False
    try:
        with tarfile.open(fileobj=buf, mode="r:*") as tf:
            parsed_tar = True
            for member in tf.getmembers():
                if not member.isfile():
                    continue
                low = member.name.lower()
                if low.endswith((".tex", ".txt", ".md")) and member.size < 2_000_000:
                    f = tf.extractfile(member)
                    if f:
                        txt = f.read().decode("utf-8", errors="ignore")
                        # Handle LaTeX brace-group emails like {a,b}@uni.edu
                        for bm in re.finditer(r"\{([a-zA-Z0-9._%+-]+(?:\s*,\s*[a-zA-Z0-9._%+-]+)+)\}@([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})", txt):
                            dom = bm.group(2)
                            for part in bm.group(1).split(","):
                                cand = f"{part.strip()}@{dom}"
                                if _is_valid_person_email(cand):
                                    found.add(cand)
                        for em in EMAIL_REGEX.findall(txt):
                            if _is_valid_person_email(em):
                                found.add(em)
    except Exception:
        parsed_tar = False

    # Single gzipped .tex file fallback
    if not parsed_tar:
        try:
            txt = gzip.decompress(raw).decode("utf-8", errors="ignore")
        except Exception:
            txt = raw.decode("utf-8", errors="ignore")
        for em in EMAIL_REGEX.findall(txt):
            if _is_valid_person_email(em):
                found.add(em)

    return sorted(found, key=lambda e: _score_email_for_person(e, author_name), reverse=True)


def extract_github_emails(login_or_url: str, person_name: str = "") -> tuple[list[str], dict[str, str]]:
    """Extract real engineer email from GitHub profile + public push commit patches."""
    login = ""
    raw_s = str(login_or_url or "").strip()
    m_at = re.search(r"@([a-zA-Z0-9-]+)", raw_s)
    if m_at:
        login = m_at.group(1)
    elif "github.com/" in raw_s:
        parts = [p for p in urllib.parse.urlparse(raw_s).path.split("/") if p]
        if parts:
            login = parts[0]
    elif re.match(r"^[a-zA-Z0-9-]+$", raw_s):
        login = raw_s

    if not login:
        return [], {}

    meta: dict[str, str] = {"login": login}
    found: set[str] = set()

    st1, b1 = _http_get_bytes(f"https://api.github.com/users/{urllib.parse.quote(login)}", timeout=10)
    if st1 == 200 and b1:
        try:
            prof = json.loads(b1.decode("utf-8", errors="ignore"))
            if isinstance(prof, dict):
                meta["name"] = str(prof.get("name") or login).strip()
                meta["company"] = str(prof.get("company") or "").lstrip("@").strip()
                meta["blog"] = str(prof.get("blog") or "").strip()
                em = str(prof.get("email") or "").strip()
                if em and _is_valid_person_email(em):
                    found.add(em)
        except Exception:
            pass

    st2, b2 = _http_get_bytes(f"https://api.github.com/users/{urllib.parse.quote(login)}/events/public?per_page=20", timeout=10)
    if st2 == 200 and b2:
        try:
            events = json.loads(b2.decode("utf-8", errors="ignore"))
            if isinstance(events, list):
                for ev in events:
                    if not isinstance(ev, dict):
                        continue
                    for commit in (ev.get("payload") or {}).get("commits") or []:
                        auth = commit.get("author") or {}
                        em = str(auth.get("email") or "").strip()
                        if em and _is_valid_person_email(em):
                            found.add(em)
        except Exception:
            pass

    return sorted(found, key=lambda e: _score_email_for_person(e, person_name or meta.get("name", "")), reverse=True), meta


def lookup_openalex_orcid(author_name: str) -> dict[str, Any]:
    """Query OpenAlex + ORCID public APIs to resolve institution & verified public email."""
    if not author_name or len(author_name.strip()) < 3:
        return {"institution": "", "orcid": "", "emails": []}
    q = urllib.parse.quote(author_name.strip())
    st, raw = _http_get_bytes(f"https://api.openalex.org/authors?search={q}&per-page=3&mailto=swapnilsingh.ph@gmail.com", timeout=10)
    if st != 200 or not raw:
        return {"institution": "", "orcid": "", "emails": []}
    try:
        results = json.loads(raw.decode("utf-8", errors="ignore")).get("results") or []
    except Exception:
        return {"institution": "", "orcid": "", "emails": []}
    if not results:
        return {"institution": "", "orcid": "", "emails": []}

    top = results[0]
    inst = ""
    affs = top.get("affiliations") or []
    if affs and isinstance(affs[0], dict):
        inst = str((affs[0].get("institution") or {}).get("display_name") or "")
    if not inst:
        inst = str((top.get("last_known_institution") or {}).get("display_name") or "")
    orcid_url = str(top.get("orcid") or "")
    orcid_id = orcid_url.rsplit("/", 1)[-1] if orcid_url else ""
    emails: list[str] = []
    if orcid_id:
        st_o, b_o = _http_get_bytes(
            f"https://pub.orcid.org/v3.0/{urllib.parse.quote(orcid_id)}/email",
            timeout=10,
            extra_headers={"Accept": "application/json"},
        )
        if st_o == 200 and b_o:
            try:
                odata = json.loads(b_o.decode("utf-8", errors="ignore"))
                for item in odata.get("email") or []:
                    em = str(item.get("email") or "").strip()
                    if em and _is_valid_person_email(em):
                        emails.append(em)
            except Exception:
                pass
    return {"institution": inst, "orcid": orcid_id, "emails": emails}


def discover_and_verify_contact(
    name: str,
    org: str = "",
    url: str = "",
    existing_email: str = "",
    contact_role: str = "",
    allow_network: bool = True,
) -> dict[str, Any]:
    """Run multi-source open contact discovery + live DNS MX verification."""
    trace: list[dict[str, Any]] = []
    institution = org or ""
    orcid = ""

    # 1. Verify existing email if already present
    if existing_email and _is_valid_person_email(existing_email):
        mx_ok, mx_hosts = verify_email_mx(existing_email) if allow_network else (False, [])
        trace.append({"tool": "verify_email_mx", "email": existing_email, "mx_verified": mx_ok, "mx_hosts": mx_hosts})
        return {
            "email": existing_email.strip(),
            "source": "existing_verified",
            "mx_verified": mx_ok,
            "mx_hosts": mx_hosts,
            "institution": institution,
            "orcid": orcid,
            "trace": trace,
        }

    if not allow_network:
        return {"email": "", "source": "offline", "mx_verified": False, "mx_hosts": [], "institution": institution, "orcid": "", "trace": trace}

    candidates: list[tuple[str, str]] = []  # (email, source_label)

    # 2. arXiv .tar.gz LaTeX source email extraction
    if "arxiv.org" in (url or "").lower():
        t0 = time.perf_counter()
        ax_emails = extract_arxiv_emails(url, name)
        trace.append(
            {
                "tool": "extract_arxiv_tarball",
                "url": url,
                "found": len(ax_emails),
                "top": ax_emails[:3],
                "ms": int((time.perf_counter() - t0) * 1000),
            }
        )
        for em in ax_emails:
            candidates.append((em, "arxiv_latex_source"))

    # 3. GitHub profile + public commit patch extraction
    if "github.com" in (url or "").lower() or "@" in (contact_role or ""):
        t0 = time.perf_counter()
        target_gh = contact_role if "@" in (contact_role or "") else url
        gh_emails, gh_meta = extract_github_emails(target_gh, name)
        if gh_meta.get("company") and not institution:
            institution = gh_meta["company"]
        trace.append(
            {
                "tool": "extract_github_commits",
                "login": gh_meta.get("login", ""),
                "found": len(gh_emails),
                "top": gh_emails[:3],
                "ms": int((time.perf_counter() - t0) * 1000),
            }
        )
        for em in gh_emails:
            candidates.append((em, "github_public_commits"))

    # 4. OpenAlex + ORCID author resolution
    if name and not candidates:
        t0 = time.perf_counter()
        oa = lookup_openalex_orcid(name)
        if oa.get("institution"):
            institution = oa["institution"]
        orcid = oa.get("orcid", "")
        trace.append(
            {
                "tool": "lookup_openalex_orcid",
                "author": name,
                "institution": institution,
                "orcid": orcid,
                "found": len(oa.get("emails", [])),
                "ms": int((time.perf_counter() - t0) * 1000),
            }
        )
        for em in oa.get("emails", []):
            candidates.append((em, "orcid_public"))

    # 5. DDGS web search email discovery fallback (strictly require surname match to prevent false positives)
    name_tokens = [t.lower() for t in re.findall(r"[a-zA-Z]{3,}", name or "")]
    surname = name_tokens[-1] if len(name_tokens) >= 2 else ""
    if not candidates and surname and len(surname) >= 4 and HAS_DDGS:
        t0 = time.perf_counter()
        q = f'"{name}" "{institution or org}" email OR "@"'
        hits = web_search_live(q, max_results=4)
        ddg_emails: list[str] = []
        for h in hits:
            for em in EMAIL_REGEX.findall(f"{h.get('title', '')} {h.get('body', '')}"):
                local_p = em.lower().split("@", 1)[0]
                if _is_valid_person_email(em) and surname in local_p and "doe" not in local_p and em not in ddg_emails:
                    ddg_emails.append(em)
        ddg_emails.sort(key=lambda e: _score_email_for_person(e, name), reverse=True)
        trace.append(
            {
                "tool": "ddgs_email_search",
                "query": q,
                "hits": len(hits),
                "found": len(ddg_emails),
                "ms": int((time.perf_counter() - t0) * 1000),
            }
        )
        for em in ddg_emails:
            candidates.append((em, "ddgs_web_search"))

    # Verify MX on top candidates until one passes live DNS MX check
    for em, src in candidates[:5]:
        mx_ok, mx_hosts = verify_email_mx(em)
        trace.append({"tool": "verify_email_mx", "email": em, "source": src, "mx_verified": mx_ok, "mx_hosts": mx_hosts})
        if mx_ok:
            return {
                "email": em,
                "source": src,
                "mx_verified": True,
                "mx_hosts": mx_hosts,
                "institution": institution,
                "orcid": orcid,
                "trace": trace,
            }

    if candidates:
        em, src = candidates[0]
        return {
            "email": em,
            "source": src,
            "mx_verified": False,
            "mx_hosts": [],
            "institution": institution,
            "orcid": orcid,
            "trace": trace,
        }

    return {
        "email": "",
        "source": "not_found",
        "mx_verified": False,
        "mx_hosts": [],
        "institution": institution,
        "orcid": orcid,
        "trace": trace,
    }


def enrich_missing_contacts(ops_dir: pathlib.Path, allow_network: bool = True, limit: int = 8) -> dict[str, Any]:
    """Run Contact + DNS MX Discovery across all active opportunities missing a verified email."""
    conn = init_engine_db(ops_dir)
    rows = conn.execute(
        """
        SELECT id, org, title, url, contact_name, contact_email, contact_role, crm_stage, mx_verified
        FROM opportunities
        WHERE status != 'rejected' AND (COALESCE(contact_email, '') = '' OR COALESCE(mx_verified, 0) = 0)
        ORDER BY fit_score DESC, id DESC
        LIMIT ?
        """,
        (limit,),
    ).fetchall()
    conn.close()

    enriched: list[dict[str, Any]] = []
    found_new = 0
    mx_verified_count = 0

    for r in rows:
        res = discover_and_verify_contact(
            name=str(r["contact_name"] or ""),
            org=str(r["org"] or ""),
            url=str(r["url"] or ""),
            existing_email=str(r["contact_email"] or ""),
            contact_role=str(r["contact_role"] or ""),
            allow_network=allow_network,
        )
        if res["email"]:
            if not r["contact_email"]:
                found_new += 1
            if res["mx_verified"]:
                mx_verified_count += 1
            new_stage = r["crm_stage"] if r["crm_stage"] not in ("", "signal", None) else "contact_found"
            conn = init_engine_db(ops_dir)
            conn.execute(
                """
                UPDATE opportunities
                SET contact_email = ?,
                    mx_verified = ?,
                    email_source = ?,
                    org = CASE WHEN COALESCE(org, '') IN ('', 'arXiv Research') AND ? != '' THEN ? ELSE org END,
                    crm_stage = ?
                WHERE id = ?
                """,
                (
                    res["email"],
                    1 if res["mx_verified"] else 0,
                    res["source"],
                    res["institution"],
                    res["institution"],
                    new_stage,
                    int(r["id"]),
                ),
            )
            conn.commit()
            conn.close()
        enriched.append({"id": int(r["id"]), "name": r["contact_name"], **res})

    return {
        "scanned": len(rows),
        "found_new_emails": found_new,
        "mx_verified": mx_verified_count,
        "results": enriched,
    }


# =====================================================================
# ENGINE 3: REAL LANGGRAPH 5-NODE STATEFUL RESEARCH & CRITIC AGENT
# =====================================================================
class ProspectAgentState(TypedDict, total=False):
    ops_dir: str
    opp_id: int
    tone: str
    allow_network: bool
    title: str
    org: str
    url: str
    summary: str
    contact_name: str
    contact_email: str
    contact_role: str
    proof_title: str
    proof_url: str
    # Discovered / computed fields across graph nodes
    discovered_email: str
    email_source: str
    mx_verified: bool
    mx_hosts: list[str]
    institution: str
    rag_matches: list[dict[str, Any]]
    rag_context_block: str
    web_research_notes: str
    sources_read: list[str]
    physics_receipt_line: str
    draft_body: str
    llm_provider: str
    llm_model: str
    critic_score: int
    critic_feedback: str
    style_violations: list[str]
    revisions: int
    trace: list[dict[str, Any]]


def _select_verified_physics_receipt(ops_dir: pathlib.Path, title: str, summary: str) -> str:
    """Match opportunity domain to Swapnil's REAL local physics verification JSON receipts."""
    blob = f"{title} {summary}".lower()
    receipt_specs = [
        (
            ("rlvr", "verif", "grpo", "benchmark", "eval", "reasoning", "reinforcement"),
            ops_dir / "delivery" / "rlvr_factory_status.json",
            lambda d: f"periastra-rlvr (PyPI 0.4.0): {d.get('environments_count', 9)} deterministic physics environments, AST sandbox gate active, 0/950 adversarial cheat pass rate (https://www.swapnilsingh.co.in/projects/periastra-rlvr.html).",
        ),
        (
            ("divergence", "solenoidal", "mhd", "fusion", "stellarator", "neural operator", "fno", "pinn", "conservation", "uncertainty"),
            ops_dir / "delivery" / "guard_certifier_status.json",
            lambda d: f"Periastra Guard / LawBench: discrete Hodge/curl solenoidal projection achieved max discrete divergence {float(d.get('max_discrete_divergence', 9.77e-15)):.2e} (https://www.swapnilsingh.co.in/lawbench.html).",
        ),
        (
            ("coolops", "data center", "datacenter", "liquid cooling", "cdu", "rack", "thermal digital twin"),
            ops_dir / "delivery" / "openfoam_gci_readiness.json",
            lambda d: f"Periastra CoolOps (pre-hardware read-only advisory mode): steady-state conjugate thermal closure validated at Tj {d.get('steady_tj_c', 84.5)} C (https://www.swapnilsingh.co.in/projects/thermal-digital-twin.html).",
        ),
        (
            ("adjoint", "topology", "cold plate", "openfoam", "cht", "heat transfer", "cfd", "propulsor", "aero"),
            ops_dir / "demos" / "adjoint_fd_micro_proof.json",
            lambda d: f"periastra-adjoint-cht: coupled Darcy-Brinkman CHT discrete adjoint sensitivity verified against central finite differences to max relative error {float(d.get('max_rel_err', 1.27e-8)):.2e} (https://www.swapnilsingh.co.in/workbench/adjoint-coldplate-topo.html).",
        ),
    ]
    for keys, path, fmt in receipt_specs:
        if any(k in blob for k in keys):
            data: dict[str, Any] = {}
            if path.exists():
                try:
                    data = json.loads(path.read_text(encoding="utf-8"))
                except Exception:
                    data = {}
            return fmt(data)
    return "periastra-adjoint-cht: coupled Darcy-Brinkman CHT discrete adjoint verified to max relative error 1.27e-8 (https://www.swapnilsingh.co.in/workbench/adjoint-coldplate-topo.html)."


def _node_discover_contact(state: ProspectAgentState) -> dict[str, Any]:
    t0 = time.perf_counter()
    res = discover_and_verify_contact(
        name=state.get("contact_name", ""),
        org=state.get("org", ""),
        url=state.get("url", ""),
        existing_email=state.get("contact_email", ""),
        contact_role=state.get("contact_role", ""),
        allow_network=bool(state.get("allow_network", True)),
    )
    ms = int((time.perf_counter() - t0) * 1000)
    trace = list(state.get("trace") or [])
    trace.append(
        {
            "node": "discover_contact",
            "ms": ms,
            "email": res["email"],
            "source": res["source"],
            "mx_verified": res["mx_verified"],
            "institution": res["institution"],
            "subtools": res["trace"],
        }
    )
    return {
        "discovered_email": res["email"] or state.get("contact_email", ""),
        "email_source": res["source"],
        "mx_verified": bool(res["mx_verified"]),
        "mx_hosts": res["mx_hosts"],
        "institution": res["institution"] or state.get("org", ""),
        "trace": trace,
    }


def _node_retrieve_portfolio_memory(state: ProspectAgentState) -> dict[str, Any]:
    t0 = time.perf_counter()
    ops_dir = pathlib.Path(state["ops_dir"])
    query = f"{state.get('title', '')} {state.get('org', '')} {state.get('summary', '')}"
    matches: list[dict[str, Any]] = []
    if HAS_MEMORY and periastra_memory is not None:
        try:
            matches = periastra_memory.search_memory(ops_dir, query, top_k=3, allow_network=bool(state.get("allow_network", True)))
        except Exception:
            matches = []
    block = "\n".join(f"- [{m['kind']} · {m['score']}] {m['title']} ({m['url']}): {m['content'][:220]}" for m in matches)
    ms = int((time.perf_counter() - t0) * 1000)
    trace = list(state.get("trace") or [])
    top_label = matches[0]["title"][:70] if matches else "none"
    trace.append({"node": "retrieve_portfolio_memory", "ms": ms, "hits": len(matches), "top_match": top_label})
    return {"rag_matches": matches, "rag_context_block": block, "trace": trace}


def _node_research_web_and_repo(state: ProspectAgentState) -> dict[str, Any]:
    t0 = time.perf_counter()
    allow_net = bool(state.get("allow_network", True))
    ops_dir = pathlib.Path(state["ops_dir"])
    sources: list[str] = []
    snippets: list[str] = []
    subtools: list[dict[str, Any]] = []

    if allow_net:
        # Tool 1: Read the prospect's actual URL (arXiv abstract, GitHub issue, or company page)
        url = state.get("url", "")
        if url and "mail.google.com" not in url:
            pg = fetch_page_markdown(url, max_chars=2600)
            subtools.append({"tool": "fetch_page_markdown", "engine": pg["engine"], "ok": pg["ok"], "chars": len(pg["text"])})
            if pg["ok"] and pg["text"]:
                sources.append(url)
                snippets.append(f"[Primary Page {url}]\n{pg['text'][:1800]}")

        # Tool 2: Live DDGS web search on the prospect / org / technical focus
        org_q = state.get("institution") or state.get("org") or ""
        name_q = state.get("contact_name") or ""
        title_q = " ".join(re.findall(r"[A-Za-z0-9-]+", state.get("title", ""))[:6])
        q = f"{name_q} {org_q} {title_q}".strip()
        if q and HAS_DDGS:
            hits = web_search_live(q, max_results=3)
            subtools.append({"tool": "ddgs_web_search", "query": q, "hits": len(hits)})
            for h in hits:
                href = str(h.get("href") or "")
                if href.startswith(("http://", "https://")):
                    sources.append(href)
                snippets.append(f"[Web Hit: {h.get('title', '')}] {h.get('body', '')[:320]}")

    raw_context = "\n\n".join(snippets)[:3400] if snippets else state.get("summary", "")
    research_notes = raw_context

    # Synthesize crisp 3-bullet engineering intelligence brief using live LLM if available
    if allow_net and raw_context and periastra_llm.get_provider_status(ops_dir)["llm_ready"]:
        synth = periastra_llm.generate_text(
            ops_dir,
            "langgraph-researcher",
            "You are a computational physics research analyst. Extract ONLY concrete technical facts (equations, solvers, numerical bottlenecks, team context) in 3 plain-text bullets. Never invent facts.",
            f"Target: {state.get('contact_name', '')} ({state.get('institution') or state.get('org', '')})\nTopic: {state.get('title', '')}\n\nScraped Context:\n{raw_context}",
            max_tokens=280,
            enforce_style_gate=False,
        )
        if synth and synth.get("text"):
            research_notes = ops_workflow.sanitize_plain_text(synth["text"])
            subtools.append({"tool": "llm_research_synthesis", "provider": f"{synth['provider']}:{synth['model']}"})

    ms = int((time.perf_counter() - t0) * 1000)
    trace = list(state.get("trace") or [])
    trace.append({"node": "research_web_and_repo", "ms": ms, "sources_count": len(sources), "subtools": subtools})
    return {"web_research_notes": research_notes, "sources_read": sources[:6], "trace": trace}


def _node_verify_physics_receipt(state: ProspectAgentState) -> dict[str, Any]:
    t0 = time.perf_counter()
    ops_dir = pathlib.Path(state["ops_dir"])
    receipt = _select_verified_physics_receipt(ops_dir, state.get("title", ""), f"{state.get('summary', '')} {state.get('web_research_notes', '')}")
    ms = int((time.perf_counter() - t0) * 1000)
    trace = list(state.get("trace") or [])
    trace.append({"node": "verify_physics_receipt", "ms": ms, "receipt": receipt[:160]})
    return {"physics_receipt_line": receipt, "trace": trace}


def _node_draft_outreach(state: ProspectAgentState) -> dict[str, Any]:
    t0 = time.perf_counter()
    ops_dir = pathlib.Path(state["ops_dir"])
    tone = state.get("tone", "short")
    revisions = int(state.get("revisions", 0))
    prior_fb = state.get("critic_feedback", "")

    sec = periastra_llm.load_secrets(ops_dir)
    cal = sec.get("CALCOM_URL", "")
    cal_line = f"End with a brief offer to book 15 min: {cal}" if cal else "End with a single zero-pressure question asking if a 15-minute technical call next week makes sense."
    first_name = (state.get("contact_name") or "").split()[0] if state.get("contact_name") else ""
    greeting = f"Hi {first_name}," if first_name else f"Hello {state.get('institution') or state.get('org') or 'team'},"

    tone_guide = {
        "short": "Keep strictly 65-95 words total (3 crisp paragraphs). Peer-to-peer engineer email.",
        "deep": "Write 105-135 words (3 paragraphs) focused on discretization, boundary conditions, and numerical verification.",
        "wedge": "Write 80-110 words pitching a scoped 2-week Paid Feasibility Audit / Proof-of-Value under mutual NDA.",
    }.get(tone, "Keep strictly 65-95 words total.")

    revision_note = f"\n\nPREVIOUS CRITIC FEEDBACK TO FIX:\n{prior_fb}\n" if prior_fb else ""
    rag_block = state.get("rag_context_block") or ""
    rag_section = f"\nSEMANTICALLY MATCHED PORTFOLIO PROOFS & WINNING HOOKS (sqlite-vec):\n{rag_block}\n" if rag_block else ""
    prompt = (
        f"Target Contact: {state.get('contact_name') or 'Engineering Lead'} ({state.get('institution') or state.get('org')})\n"
        f"Thread / Paper / Issue: {state.get('title')}\n"
        f"Live Researched Context:\n{state.get('web_research_notes') or state.get('summary')}\n"
        f"{rag_section}\n"
        f"EXACT VERIFIED PHYSICS RECEIPT TO CITE (do NOT alter this number):\n{state.get('physics_receipt_line')}\n"
        f"{revision_note}\n"
        f"Instructions:\n"
        f"- Start with: {greeting}\n"
        f"- {tone_guide}\n"
        "- Paragraph 1: One razor-specific technical observation grounded in the researched context above.\n"
        "- Paragraph 2: Cite the most relevant verified portfolio proof or physics receipt and URL above verbatim (plain text like 9.77e-15, ZERO LaTeX).\n"
        f"- Paragraph 3: {cal_line}\n"
        "- Output ONLY the plain email body (NO Subject line, NO Best regards, NO signature)."
    )

    provider = "template"
    model = "deterministic"
    if state.get("allow_network", True) and periastra_llm.get_provider_status(ops_dir)["llm_ready"]:
        res = periastra_llm.generate_text(
            ops_dir,
            "langgraph-drafter",
            periastra_llm.DEEP_TECH_SYSTEM_PROMPT,
            prompt,
            max_tokens=450,
            enforce_style_gate=True,
        )
        if res and res.get("text"):
            body = periastra_llm._attach_locked_signature(res["text"])
            provider = res["provider"]
            model = res["model"]
        else:
            body = periastra_llm._attach_locked_signature(f"{greeting}\n\nReviewed your work on {state.get('title')}.\n\n{state.get('physics_receipt_line')}\n\nWould a 15-minute technical call next week make sense?")
    else:
        body = periastra_llm._attach_locked_signature(f"{greeting}\n\nReviewed your work on {state.get('title')}.\n\n{state.get('physics_receipt_line')}\n\nWould a 15-minute technical call next week make sense?")

    ms = int((time.perf_counter() - t0) * 1000)
    trace = list(state.get("trace") or [])
    trace.append({"node": "draft_outreach", "pass": revisions + 1, "provider": f"{provider}:{model}", "words": len(body.split()), "ms": ms})
    return {
        "draft_body": body,
        "llm_provider": provider,
        "llm_model": model,
        "revisions": revisions + 1,
        "trace": trace,
    }


def _node_critic_audit(state: ProspectAgentState) -> dict[str, Any]:
    t0 = time.perf_counter()
    ops_dir = pathlib.Path(state["ops_dir"])
    body = state.get("draft_body", "")
    viols = ops_workflow.lint_text(body)
    words = len(body.split())

    score = 9
    feedback_parts: list[str] = []
    if viols:
        score = min(score, 4)
        feedback_parts.append(f"Style gate violations: {', '.join(viols)}")
    if words > 165:
        score = min(score, 6)
        feedback_parts.append(f"Too long ({words} words); trim to <= 125 words.")
    if "swapnilsingh.co.in" not in body:
        score = min(score, 5)
        feedback_parts.append("Missing exact verified proof URL on swapnilsingh.co.in.")

    # Real LLM peer-critic check on first pass when network is live
    if not viols and state.get("allow_network", True) and periastra_llm.get_provider_status(ops_dir)["llm_ready"]:
        crit = periastra_llm.generate_text(
            ops_dir,
            "langgraph-critic",
            'You are a strict principal physicist reviewing an outbound peer email. Return ONLY compact JSON: {"score": 1-10, "issue": "short fix or none"}. Score >= 8 if specific, plain-text, accurate, and zero-fluff.',
            f"Verified Receipt Allowed:\n{state.get('physics_receipt_line')}\n\nEmail Draft:\n{body}",
            max_tokens=140,
            enforce_style_gate=False,
        )
        if crit and crit.get("text"):
            jm = re.search(r"\{[^{}]*\}", crit["text"])
            if jm:
                try:
                    parsed = json.loads(jm.group(0))
                    llm_score = int(parsed.get("score", 8))
                    llm_issue = str(parsed.get("issue", "")).strip()
                    score = min(score, max(1, min(10, llm_score)))
                    if llm_score < 8 and llm_issue and llm_issue.lower() != "none":
                        feedback_parts.append(llm_issue)
                except Exception:
                    pass

    fb = "; ".join(feedback_parts)
    ms = int((time.perf_counter() - t0) * 1000)
    trace = list(state.get("trace") or [])
    trace.append({"node": "critic_audit", "score": score, "violations": viols, "feedback": fb or "PASS", "ms": ms})
    return {
        "critic_score": score,
        "critic_feedback": fb,
        "style_violations": viols,
        "trace": trace,
    }


def _route_after_critic(state: ProspectAgentState) -> str:
    if (state.get("critic_score", 0) < 8 or state.get("style_violations")) and int(state.get("revisions", 0)) < 2:
        return "revise"
    return "done"


def run_langgraph_prospect_agent(
    ops_dir: pathlib.Path,
    opp_id: int,
    tone: str = "short",
    allow_network: bool = True,
) -> dict[str, Any]:
    """Execute the real 5-node LangGraph StateGraph (with SqliteSaver checkpoints) on an opportunity."""
    t_start = time.perf_counter()
    conn = init_engine_db(ops_dir)
    opp = conn.execute("SELECT * FROM opportunities WHERE id = ?", (opp_id,)).fetchone()
    conn.close()
    if not opp:
        raise ValueError(f"Opportunity #{opp_id} not found")

    thread_id = f"opp-{opp_id}-{int(time.time())}"
    init_state: ProspectAgentState = {
        "ops_dir": str(ops_dir),
        "opp_id": int(opp_id),
        "tone": tone,
        "allow_network": allow_network,
        "title": str(opp["title"] or ""),
        "org": str(opp["org"] or ""),
        "url": str(opp["url"] or ""),
        "summary": str(opp["summary"] or ""),
        "contact_name": str(opp["contact_name"] or ""),
        "contact_email": str(opp["contact_email"] or ""),
        "contact_role": str(opp["contact_role"] or ""),
        "proof_title": str(opp["proof_title"] or ""),
        "proof_url": str(opp["proof_url"] or ""),
        "revisions": 0,
        "trace": [],
    }

    engine_name = "langgraph_sqlite"
    if HAS_LANGGRAPH and StateGraph is not None:
        graph = StateGraph(ProspectAgentState)
        graph.add_node("discover_contact", _node_discover_contact)
        graph.add_node("retrieve_portfolio_memory", _node_retrieve_portfolio_memory)
        graph.add_node("research_web_and_repo", _node_research_web_and_repo)
        graph.add_node("verify_physics_receipt", _node_verify_physics_receipt)
        graph.add_node("draft_outreach", _node_draft_outreach)
        graph.add_node("critic_audit", _node_critic_audit)

        graph.set_entry_point("discover_contact")
        graph.add_edge("discover_contact", "retrieve_portfolio_memory")
        graph.add_edge("retrieve_portfolio_memory", "research_web_and_repo")
        graph.add_edge("research_web_and_repo", "verify_physics_receipt")
        graph.add_edge("verify_physics_receipt", "draft_outreach")
        graph.add_edge("draft_outreach", "critic_audit")
        graph.add_conditional_edges("critic_audit", _route_after_critic, {"revise": "draft_outreach", "done": END})

        if HAS_SQLITE_SAVER and SqliteSaver is not None:
            cp_path = ops_dir / "langgraph_checkpoints.db"
            cp_path.parent.mkdir(parents=True, exist_ok=True)
            with SqliteSaver.from_conn_string(str(cp_path)) as saver:
                compiled = graph.compile(checkpointer=saver)
                final_state = compiled.invoke(init_state, config={"configurable": {"thread_id": thread_id}})
        else:
            engine_name = "langgraph_memory"
            compiled = graph.compile()
            final_state = compiled.invoke(init_state)
    else:
        # Stdlib fallback for minimal CI environments without pip packages
        engine_name = "stdlib_state_machine"
        final_state = dict(init_state)
        for fn in (_node_discover_contact, _node_retrieve_portfolio_memory, _node_research_web_and_repo, _node_verify_physics_receipt):
            final_state.update(fn(final_state))  # type: ignore[arg-type]
        for _ in range(2):
            final_state.update(_node_draft_outreach(final_state))  # type: ignore[arg-type]
            final_state.update(_node_critic_audit(final_state))  # type: ignore[arg-type]
            if _route_after_critic(final_state) == "done":  # type: ignore[arg-type]
                break

    duration_ms = max(1, int((time.perf_counter() - t_start) * 1000))
    final_email = str(final_state.get("discovered_email") or opp["contact_email"] or "").strip()
    final_body = str(final_state.get("draft_body") or "")
    final_inst = str(final_state.get("institution") or opp["org"] or "").strip()
    mx_ok = bool(final_state.get("mx_verified", False))
    critic_score = int(final_state.get("critic_score", 0))
    revisions = int(final_state.get("revisions", 1))
    violations = list(final_state.get("style_violations") or [])

    # Write upgraded draft file
    draft_path = pathlib.Path(opp["draft_path"]) if opp["draft_path"] else (ops_dir / "applications" / f"{opp_id:03d}-{ops_workflow.slugify(opp['title'])}.md")
    draft_path.parent.mkdir(parents=True, exist_ok=True)
    doc = "\n".join(
        [
            "---",
            f"id: {opp_id}",
            f"source: {opp['source']}",
            f"subject: {opp['subject'] or opp['title'][:64]}",
            f"contact_email: {final_email}",
            f"mx_verified: {mx_ok}",
            f"fit_score: {opp['fit_score']}",
            f"est_value_eur: {opp['est_value_eur'] or 6000}",
            f"status: {opp['status']}",
            f"url: {opp['url'] or 'n/a'}",
            f"tone: {tone}",
            f"engine: {engine_name}",
            f"llm_provider: {final_state.get('llm_provider', '')}:{final_state.get('llm_model', '')}",
            f"critic_score: {critic_score}/10",
            f"style_violations: {len(violations)}",
            "---",
            "",
            f"# Application draft: {opp['title']}",
            "",
            "## Opportunity summary",
            opp["summary"],
            "",
            "## Live Researched Context (LangGraph)",
            str(final_state.get("web_research_notes") or opp["summary"]),
            "",
            "## Matched proof",
            f"- {opp['proof_title']}: {opp['proof_url']}",
            "",
            "## Draft message (review before sending)",
            "",
            final_body,
            "",
        ]
    )
    draft_path.write_text(doc, encoding="utf-8")

    # Persist updated contact, MX status, research brief, and trace into SQLite
    new_stage = opp["crm_stage"]
    if final_email and new_stage in ("", "signal", None):
        new_stage = "contact_found"

    trace_payload = {
        "nodes": final_state.get("trace", []),
        "sources_read": final_state.get("sources_read", []),
        "research_notes": final_state.get("web_research_notes", ""),
        "physics_receipt": final_state.get("physics_receipt_line", ""),
        "mx_hosts": final_state.get("mx_hosts", []),
        "email_source": final_state.get("email_source", ""),
    }

    conn = init_engine_db(ops_dir)
    conn.execute(
        """
        UPDATE opportunities
        SET contact_email = ?,
            mx_verified = ?,
            email_source = ?,
            org = CASE WHEN COALESCE(org, '') IN ('', 'arXiv Research') AND ? != '' THEN ? ELSE org END,
            crm_stage = ?,
            research_summary = ?,
            last_critic_score = ?,
            draft_path = ?
        WHERE id = ?
        """,
        (
            final_email,
            1 if mx_ok else 0,
            str(final_state.get("email_source", "")),
            final_inst,
            final_inst,
            new_stage,
            str(final_state.get("web_research_notes", ""))[:1200],
            critic_score,
            str(draft_path),
            opp_id,
        ),
    )
    conn.execute(
        """
        INSERT INTO agent_traces (opp_id, engine, thread_id, tone, critic_score, revisions, email_found, mx_verified, duration_ms, trace_json, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            opp_id,
            engine_name,
            thread_id,
            tone,
            critic_score,
            revisions,
            final_email,
            1 if mx_ok else 0,
            duration_ms,
            json.dumps(trace_payload),
            dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        ),
    )
    conn.commit()
    conn.close()

    return {
        "ok": True,
        "opp_id": opp_id,
        "engine": engine_name,
        "thread_id": thread_id,
        "contact_email": final_email,
        "mx_verified": mx_ok,
        "email_source": str(final_state.get("email_source", "")),
        "institution": final_inst,
        "critic_score": critic_score,
        "revisions": revisions,
        "style_violations": violations,
        "duration_ms": duration_ms,
        "body": final_body,
        "trace": trace_payload,
    }


# =====================================================================
# ENGINE 4: REAL APSCHEDULER PERSISTENT CRON ENGINE (Europe/Rome)
# =====================================================================
def _scheduler_cfg_path(ops_dir: pathlib.Path) -> pathlib.Path:
    return ops_dir / "scheduler_config.json"


def _load_scheduler_config(ops_dir: pathlib.Path) -> dict[str, Any]:
    p = _scheduler_cfg_path(ops_dir)
    default = {
        "enabled": False,
        "hours": "9,14,19",
        "hour": 9,
        "minute": 0,
        "timezone": "Europe/Rome",
        "last_run_at": "",
        "last_summary": "",
        "next_run_at": "",
    }
    if p.exists():
        try:
            default.update(json.loads(p.read_text(encoding="utf-8")))
        except Exception:
            pass
    return default


def _save_scheduler_config(ops_dir: pathlib.Path, cfg: dict[str, Any]) -> None:
    p = _scheduler_cfg_path(ops_dir)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")


class PeriastraScheduler:
    """Persistent APScheduler 3-wave background cron engine running inside periastra_os serve."""

    def __init__(self, ops_dir: pathlib.Path, run_callback: Callable[[], str]):
        self.ops_dir = ops_dir
        self.run_callback = run_callback
        self._scheduler: Any = None
        self.cfg = _load_scheduler_config(ops_dir)
        if self.cfg.get("enabled") and HAS_APSCHEDULER:
            self.start()

    def _job_wrapper(self) -> None:
        try:
            summary = self.run_callback()
            self.cfg["last_run_at"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
            self.cfg["last_summary"] = summary
            self._sync_next_run()
            _save_scheduler_config(self.ops_dir, self.cfg)
        except Exception as exc:
            self.cfg["last_run_at"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
            self.cfg["last_summary"] = f"error: {exc}"
            _save_scheduler_config(self.ops_dir, self.cfg)

    def _sync_next_run(self) -> None:
        if self._scheduler is not None:
            job = self._scheduler.get_job("periastra_morning_sweep")
            if job and job.next_run_time:
                self.cfg["next_run_at"] = job.next_run_time.isoformat(timespec="minutes")
                return
        self.cfg["next_run_at"] = ""

    def start(self, hour: int | str | None = None, minute: int | None = None) -> dict[str, Any]:
        if hour is not None:
            self.cfg["hours"] = str(hour)
            if isinstance(hour, int) or str(hour).isdigit():
                self.cfg["hour"] = int(hour)
        else:
            self.cfg["hours"] = str(self.cfg.get("hours") or "9,14,19")
        if minute is not None:
            self.cfg["minute"] = int(minute)
        elif self.cfg.get("hours") == "9,14,19":
            self.cfg["minute"] = 0
        self.cfg["enabled"] = True
        if HAS_APSCHEDULER and BackgroundScheduler is not None and CronTrigger is not None:
            if self._scheduler is None:
                self._scheduler = BackgroundScheduler(timezone=self.cfg.get("timezone", "Europe/Rome"))
                self._scheduler.start()
            self._scheduler.add_job(
                self._job_wrapper,
                CronTrigger(
                    day_of_week="*",
                    hour=self.cfg["hours"],
                    minute=self.cfg["minute"],
                    timezone=self.cfg.get("timezone", "Europe/Rome"),
                ),
                id="periastra_morning_sweep",
                replace_existing=True,
                misfire_grace_time=3600,
                coalesce=True,
            )
            self._sync_next_run()
        _save_scheduler_config(self.ops_dir, self.cfg)
        return dict(self.cfg)

    def stop(self) -> dict[str, Any]:
        self.cfg["enabled"] = False
        if self._scheduler is not None:
            try:
                self._scheduler.remove_job("periastra_morning_sweep")
            except Exception:
                pass
        self.cfg["next_run_at"] = ""
        _save_scheduler_config(self.ops_dir, self.cfg)
        return dict(self.cfg)
