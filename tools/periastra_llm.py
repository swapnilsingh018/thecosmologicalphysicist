#!/usr/bin/env python3
"""Multi-provider FREE LLM Router & Deep-Tech GTM SaaS Integration Layer.

Zero external dependencies (Python 3.10+ stdlib + SQLite).
Priority failover across 100% free (no-credit-card) LLM providers:
  1. Google AI Studio (Gemini 2.5 Flash Free Tier — EEA privacy-protected)
  2. GroqCloud Free Tier (Llama 3.3 70B Versatile — ultra-fast OpenAI-compatible)
  3. OpenRouter Free Pool (:free models — DeepSeek / Llama / Qwen)
  4. Local Ollama (http://127.0.0.1:11434 — unlimited private offline inference)

All API keys live strictly inside `.gitignore`-d `ops/secrets.json` (or process env vars)
and are NEVER exported to `os_state.json` or encrypted web bundles.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import pathlib
import re
import sqlite3
import sys
import threading
import time
import urllib.parse
import urllib.request
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parents[1]
TOOLS_DIR = ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import ops_workflow  # noqa: E402

_LLM_DB_LOCK = threading.Lock()

SECRET_KEYS = (
    "GEMINI_API_KEY",
    "GROQ_API_KEY",
    "OPENROUTER_API_KEY",
    "OLLAMA_URL",
    "OLLAMA_MODEL",
    "HUNTER_API_KEY",
    "APOLLO_API_KEY",
    "CALCOM_URL",
)

DEFAULT_MODELS = {
    "gemini": "gemini-3.5-flash-lite",
    "groq": "qwen/qwen3.8-27b",
    "openrouter": "openrouter/free",
    "ollama": "qwen2.5:7b",
}

GEMINI_FALLBACK_MODELS = (
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-3.5-flash",
    "gemini-flash-latest",
)

GROQ_FALLBACK_MODELS = (
    "qwen/qwen3.8-27b",
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
)

OPENROUTER_FALLBACK_MODELS = (
    "openrouter/free",
    "nvidia/nemotron-3.5-lightning:free",
    "google/gemma-4-31b-it:free",
    "z-ai/glm-5.3:free",
    "nvidia/nemotron-3-ultra-550b-a55b:free",
)

PROVIDER_CATALOG: list[dict[str, str]] = [
    {
        "id": "gemini",
        "name": "Google AI Studio (Gemini 3.5 Flash-Lite)",
        "secret_key": "GEMINI_API_KEY",
        "free_tier": "No card · Free tier · 1M context · EEA/Italy non-training",
        "signup_url": "https://aistudio.google.com/apikey",
        "kind": "llm",
    },
    {
        "id": "groq",
        "name": "GroqCloud (Qwen 3.8 27B / GPT-OSS 120B)",
        "secret_key": "GROQ_API_KEY",
        "free_tier": "No card · 30 RPM / 1,000 req/day · ultra-fast inference",
        "signup_url": "https://console.groq.com/keys",
        "kind": "llm",
    },
    {
        "id": "openrouter",
        "name": "OpenRouter (:free Pool — Gemma 4 / Nemotron 3)",
        "secret_key": "OPENROUTER_API_KEY",
        "free_tier": "No card · 20 RPM / 50 req/day across verified :free models",
        "signup_url": "https://openrouter.ai/keys",
        "kind": "llm",
    },
    {
        "id": "ollama",
        "name": "Local Ollama (Private Offline LLM)",
        "secret_key": "OLLAMA_URL",
        "free_tier": "100% free & unlimited local inference for NDA client SOWs",
        "signup_url": "https://ollama.com/download",
        "kind": "llm",
    },
    {
        "id": "hunter",
        "name": "Hunter.io (Decision-Maker Emails)",
        "secret_key": "HUNTER_API_KEY",
        "free_tier": "No card · 25 domain searches + 50 verifications/month",
        "signup_url": "https://hunter.io/api-keys",
        "kind": "gtm",
    },
    {
        "id": "calcom",
        "name": "Cal.com (Florence CET Booking Link)",
        "secret_key": "CALCOM_URL",
        "free_tier": "100% free unlimited bookings + webhooks",
        "signup_url": "https://app.cal.com",
        "kind": "gtm",
    },
]


def _secrets_path(ops_dir: pathlib.Path) -> pathlib.Path:
    return ops_dir / "secrets.json"


def load_secrets(ops_dir: pathlib.Path) -> dict[str, str]:
    stored: dict[str, str] = {}
    p = _secrets_path(ops_dir)
    if p.exists():
        try:
            raw = json.loads(p.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                for k, v in raw.items():
                    if k in SECRET_KEYS and isinstance(v, str) and v.strip():
                        stored[k] = v.strip()
        except Exception:
            pass
    # Process environment overrides empty fields
    for k in SECRET_KEYS:
        if not stored.get(k):
            env_val = os.environ.get(k, "").strip()
            if k == "GEMINI_API_KEY" and not env_val:
                env_val = os.environ.get("GOOGLE_API_KEY", "").strip()
            if env_val:
                stored[k] = env_val
    return stored


def save_secrets(ops_dir: pathlib.Path, updates: dict[str, Any]) -> dict[str, Any]:
    ops_dir.mkdir(parents=True, exist_ok=True)
    current = load_secrets(ops_dir)
    for k in SECRET_KEYS:
        if k in updates:
            val = str(updates[k] or "").strip()
            if val == "__CLEAR__":
                current.pop(k, None)
            elif val:
                current[k] = val
    p = _secrets_path(ops_dir)
    p.write_text(json.dumps(current, indent=2) + "\n", encoding="utf-8")
    return get_provider_status(ops_dir)


def init_llm_db(ops_dir: pathlib.Path) -> sqlite3.Connection:
    conn = ops_workflow.init_db(ops_dir)
    conn.execute("PRAGMA busy_timeout = 15000")
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS llm_calls (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            agent_id TEXT NOT NULL,
            provider TEXT NOT NULL,
            model TEXT NOT NULL,
            latency_ms INTEGER NOT NULL,
            input_chars INTEGER NOT NULL,
            output_chars INTEGER NOT NULL,
            style_retries INTEGER NOT NULL DEFAULT 0,
            status TEXT NOT NULL,
            error TEXT
        )
        """
    )
    conn.commit()
    return conn


def log_llm_call(
    ops_dir: pathlib.Path,
    agent_id: str,
    provider: str,
    model: str,
    latency_ms: int,
    input_chars: int,
    output_chars: int,
    style_retries: int,
    status: str,
    error: str = "",
) -> None:
    ts = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    with _LLM_DB_LOCK:
        conn = init_llm_db(ops_dir)
        conn.execute(
            """
            INSERT INTO llm_calls
            (timestamp, agent_id, provider, model, latency_ms, input_chars, output_chars, style_retries, status, error)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (ts, agent_id, provider, model, latency_ms, input_chars, output_chars, style_retries, status, error[:240]),
        )
        conn.commit()
        conn.close()


def get_llm_telemetry(ops_dir: pathlib.Path) -> dict[str, Any]:
    with _LLM_DB_LOCK:
        conn = init_llm_db(ops_dir)
        total = conn.execute("SELECT COUNT(*) FROM llm_calls").fetchone()[0]
        ok = conn.execute("SELECT COUNT(*) FROM llm_calls WHERE status = 'ok'").fetchone()[0]
        recent = [
            dict(r)
            for r in conn.execute(
                "SELECT timestamp, agent_id, provider, model, latency_ms, output_chars, style_retries, status FROM llm_calls ORDER BY id DESC LIMIT 12"
            ).fetchall()
        ]
        conn.close()
    return {"total_calls": int(total), "ok_calls": int(ok), "recent": recent}


def get_provider_status(ops_dir: pathlib.Path) -> dict[str, Any]:
    """Return safe, zero-secret provider configuration metadata for the console UI."""
    sec = load_secrets(ops_dir)
    providers: list[dict[str, Any]] = []
    active_llms: list[str] = []
    for item in PROVIDER_CATALOG:
        k = item["secret_key"]
        val = sec.get(k, "")
        configured = bool(val)
        if item["id"] == "ollama" and val:
            configured = True
        if configured and item["kind"] == "llm":
            active_llms.append(item["id"])
        providers.append(
            {
                "id": item["id"],
                "name": item["name"],
                "secret_key": k,
                "kind": item["kind"],
                "free_tier": item["free_tier"],
                "signup_url": item["signup_url"],
                "configured": configured,
                "preview": (val[:28] + "...") if k == "CALCOM_URL" and len(val) > 28 else (val if k in ("CALCOM_URL", "OLLAMA_URL") else ("configured" if configured else "")),
            }
        )
    tel = get_llm_telemetry(ops_dir)
    return {
        "llm_ready": len(active_llms) > 0,
        "active_llms": active_llms,
        "providers": providers,
        "telemetry": tel,
    }


def _http_post_json(url: str, payload: dict[str, Any], headers: dict[str, str], timeout: float = 28.0) -> dict[str, Any]:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "periastra-os/2.0", **headers},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def _call_gemini(api_key: str, system_prompt: str, user_prompt: str, model: str, max_tokens: int) -> str:
    models_to_try = [model] + [m for m in GEMINI_FALLBACK_MODELS if m != model]
    last_exc: Exception | None = None
    for m in models_to_try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{urllib.parse.quote(m)}:generateContent?key={urllib.parse.quote(api_key)}"
        payload = {
            "system_instruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": {"temperature": 0.35, "maxOutputTokens": max_tokens},
        }
        try:
            data = _http_post_json(url, payload, headers={})
            cands = data.get("candidates") or []
            parts = ((cands[0].get("content") or {}).get("parts") or []) if cands else []
            text = "".join(str(p.get("text", "")) for p in parts if not p.get("thought")).strip()
            if not text:
                raise RuntimeError(f"Empty Gemini response on {m}: {str(data)[:180]}")
            return text
        except Exception as exc:
            last_exc = exc
            continue
    raise last_exc if last_exc else RuntimeError("All Gemini fallback models failed")


def _strip_reasoning_tags(text: str) -> str:
    return re.sub(r"<think>[\s\S]*?</think>\s*", "", text or "", flags=re.IGNORECASE).strip()


def _call_openai_compat(
    base_url: str,
    api_key: str,
    system_prompt: str,
    user_prompt: str,
    model: str,
    max_tokens: int,
    extra_headers: dict[str, str] | None = None,
    fallback_models: tuple[str, ...] = (),
) -> str:
    headers = {"Authorization": f"Bearer {api_key}", **(extra_headers or {})}
    models_to_try = [model] + [m for m in fallback_models if m != model]
    last_exc: Exception | None = None
    for m in models_to_try:
        payload = {
            "model": m,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.35,
            "max_tokens": max(int(max_tokens), 384),
        }
        try:
            data = _http_post_json(base_url, payload, headers=headers)
            choices = data.get("choices") or []
            msg = (choices[0].get("message") or {}) if choices else {}
            raw_content = msg.get("content")
            text = _strip_reasoning_tags(raw_content.strip()) if isinstance(raw_content, str) else ""
            if not text:
                raise RuntimeError(f"Empty response on {m}")
            return text
        except Exception as exc:
            last_exc = exc
            continue
    raise last_exc if last_exc else RuntimeError("All OpenAI-compatible fallback models failed")


def _call_ollama(base_url: str, system_prompt: str, user_prompt: str, model: str, max_tokens: int) -> str:
    endpoint = base_url.rstrip("/") + "/api/chat"
    payload = {
        "model": model,
        "stream": False,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "options": {"temperature": 0.35, "num_predict": max_tokens},
    }
    data = _http_post_json(endpoint, payload, headers={}, timeout=60.0)
    text = str((data.get("message") or {}).get("content", "")).strip()
    if not text:
        raise RuntimeError(f"Empty Ollama response: {str(data)[:180]}")
    return text


def generate_text(
    ops_dir: pathlib.Path,
    agent_id: str,
    system_prompt: str,
    user_prompt: str,
    max_tokens: int = 700,
    enforce_style_gate: bool = True,
) -> dict[str, Any] | None:
    """Call the highest-priority configured free LLM with automatic failover and style-gate check.

    Returns None cleanly if no LLM provider is configured.
    """
    sec = load_secrets(ops_dir)
    chain: list[tuple[str, str, Any]] = []
    if sec.get("GEMINI_API_KEY"):
        m = DEFAULT_MODELS["gemini"]
        chain.append(("gemini", m, lambda sp, up: _call_gemini(sec["GEMINI_API_KEY"], sp, up, m, max_tokens)))
    if sec.get("GROQ_API_KEY"):
        m = DEFAULT_MODELS["groq"]
        chain.append(
            (
                "groq",
                m,
                lambda sp, up: _call_openai_compat(
                    "https://api.groq.com/openai/v1/chat/completions",
                    sec["GROQ_API_KEY"],
                    sp,
                    up,
                    m,
                    max_tokens,
                    fallback_models=GROQ_FALLBACK_MODELS,
                ),
            )
        )
    if sec.get("OPENROUTER_API_KEY"):
        m = DEFAULT_MODELS["openrouter"]
        chain.append(
            (
                "openrouter",
                m,
                lambda sp, up: _call_openai_compat(
                    "https://openrouter.ai/api/v1/chat/completions",
                    sec["OPENROUTER_API_KEY"],
                    sp,
                    up,
                    m,
                    max_tokens,
                    extra_headers={"HTTP-Referer": "https://www.swapnilsingh.co.in", "X-Title": "Periastra OS"},
                    fallback_models=OPENROUTER_FALLBACK_MODELS,
                ),
            )
        )
    if sec.get("OLLAMA_URL"):
        m = sec.get("OLLAMA_MODEL") or DEFAULT_MODELS["ollama"]
        chain.append(("ollama", m, lambda sp, up: _call_ollama(sec["OLLAMA_URL"], sp, up, m, max_tokens)))

    if not chain:
        return None

    in_chars = len(system_prompt) + len(user_prompt)
    errors: list[str] = []
    for prov, model, fn in chain:
        t0 = time.perf_counter()
        retries = 0
        try:
            text = fn(system_prompt, user_prompt)
            if enforce_style_gate:
                violations = ops_workflow.lint_text(text)
                if violations:
                    retries = 1
                    fix_prompt = (
                        f"Rewrite the following text to fix ONLY these style violations: {', '.join(violations)}.\n"
                        "Keep every technical number, equation, URL, and fact intact. Remove exclamation marks, emojis, and banned hype words.\n\n"
                        f"{text}"
                    )
                    text = fn(system_prompt, fix_prompt)
            latency_ms = max(1, int((time.perf_counter() - t0) * 1000))
            log_llm_call(ops_dir, agent_id, prov, model, latency_ms, in_chars, len(text), retries, "ok")
            return {
                "provider": prov,
                "model": model,
                "latency_ms": latency_ms,
                "style_retries": retries,
                "style_violations": ops_workflow.lint_text(text) if enforce_style_gate else [],
                "text": text,
            }
        except Exception as exc:
            latency_ms = max(1, int((time.perf_counter() - t0) * 1000))
            err = f"{type(exc).__name__}: {exc}"
            errors.append(f"{prov}: {err}")
            log_llm_call(ops_dir, agent_id, prov, model, latency_ms, in_chars, 0, retries, "error", error=err)

    raise RuntimeError("All configured LLM providers failed: " + " | ".join(errors))


def hunter_domain_search(ops_dir: pathlib.Path, domain: str, limit: int = 8) -> dict[str, Any]:
    """Query Hunter.io Free Tier API for verified engineering/R&D decision-maker emails."""
    sec = load_secrets(ops_dir)
    key = sec.get("HUNTER_API_KEY", "")
    if not key:
        return {"ok": False, "error": "Add a free HUNTER_API_KEY in AI & Free SaaS Keys (25 free searches/mo)."}
    clean_dom = re.sub(r"^https?://", "", domain.strip().lower()).split("/")[0]
    url = f"https://api.hunter.io/v2/domain-search?domain={urllib.parse.quote(clean_dom)}&limit={limit}&api_key={urllib.parse.quote(key)}"
    req = urllib.request.Request(url, headers={"User-Agent": "periastra-os/2.0"})
    with urllib.request.urlopen(req, timeout=15.0) as resp:
        raw = json.loads(resp.read().decode("utf-8", errors="replace"))
    data = raw.get("data") or {}
    contacts = []
    for e in data.get("emails", []):
        contacts.append(
            {
                "name": f"{e.get('first_name') or ''} {e.get('last_name') or ''}".strip() or "Unknown",
                "email": e.get("value", ""),
                "position": e.get("position") or e.get("department") or "",
                "confidence": int(e.get("confidence") or 0),
                "linkedin": e.get("linkedin") or "",
            }
        )
    out = ops_dir / "radar" / f"contacts_{ops_workflow.slugify(clean_dom)}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"domain": clean_dom, "pattern": data.get("pattern"), "contacts": contacts}, indent=2) + "\n", encoding="utf-8")
    return {"ok": True, "domain": clean_dom, "pattern": data.get("pattern") or "", "contacts": contacts, "artifact": str(out)}


def _read_kb_context(ops_dir: pathlib.Path) -> str:
    parts: list[str] = []
    for name in ("brand-voice.md", "proof-matrix.md", "value-pricing-playbook.md"):
        p = ops_dir / "skilltree" / "knowledge" / name
        if p.exists():
            parts.append(p.read_text(encoding="utf-8")[:1600])
    return "\n\n".join(parts)


DEEP_TECH_SYSTEM_PROMPT = (
    "You are the Principal Technical GTM & Engineering Strategist for Swapnil Kumar Singh "
    "(Computational Physicist & Multiphysics Engineer, Florence Italy CET, founder of Periastra Labs, https://www.swapnilsingh.co.in).\n"
    "Rules:\n"
    "- Write like a senior physicist speaking peer-to-peer to a VP of R&D, Head of Thermal/Simulation, or AI Lab Director.\n"
    "- Focus on high-value Paid Technical Feasibility Studies / Proofs of Value (€5k-€45k) or high-rate Scientific RLVR engagements ($100-$250/hr), NEVER begging for a job.\n"
    "- Cite concrete equations, conservation residuals, GCI tolerances, or HackBench numbers from Swapnil's verified proof catalog.\n"
    "- Strictly NO exclamation marks, NO emojis, NO marketing hype words (revolutionary, cutting-edge, seamless, leverage, robust, world-class, unlock, frontier).\n"
    "- ONLY when discussing Periastra CoolOps, note in plain prose that it is pre-hardware read-only advisory (not yet facility-validated); never print raw boolean flags in unrelated emails.\n"
)


def llm_rewrite_opportunity_draft(ops_dir: pathlib.Path, opp_id: int) -> dict[str, Any]:
    """Use configured live free LLM to generate a bespoke deep-tech wedge outreach note for an opportunity."""
    conn = ops_workflow.init_db(ops_dir)
    opp = conn.execute("SELECT * FROM opportunities WHERE id = ?", (opp_id,)).fetchone()
    conn.close()
    if not opp:
        raise ValueError(f"Opportunity #{opp_id} not found")

    sec = load_secrets(ops_dir)
    cal = sec.get("CALCOM_URL", "")
    cal_line = f"Include this Florence CET booking link naturally at the end: {cal}" if cal else "Propose a brief 15-minute technical call (Tue/Thu 14:30-17:30 CET)."
    kb = _read_kb_context(ops_dir)
    prompt = (
        f"Knowledge Base Context:\n{kb}\n\n"
        f"Target Opportunity:\n"
        f"- Organization: {opp['org'] or opp['source']}\n"
        f"- Title: {opp['title']}\n"
        f"- Source: {opp['source']} (Fit {opp['fit_score']}/100, domains: {opp['matched_domains']})\n"
        f"- Details: {opp['summary']}\n"
        f"- URL: {opp['url'] or 'n/a'}\n"
        f"- Closest Verified Proof on swapnilsingh.co.in: {opp['proof_title']} ({opp['proof_url']})\n\n"
        "Task: Write a razor-sharp 5-7 sentence direct technical note to the hiring engineering director / Head of R&D (bypassing generic HR phrasing).\n"
        "1. Name the exact governing physics or numerical verification bottleneck implied by this role/problem.\n"
        "2. Connect it cleanly to ONE concrete verified metric from the matched proof URL.\n"
        "3. Offer a high-status wedge: a scoped technical review or Paid Proof-of-Value sprint under mutual NDA (or senior contract contribution).\n"
        f"4. {cal_line}\n"
        "Output ONLY the email body text starting with 'Hello ...' and ending with Swapnil's signature."
    )
    res = generate_text(ops_dir, "peer-note-drafter", DEEP_TECH_SYSTEM_PROMPT, prompt, max_tokens=550, enforce_style_gate=True)
    if res is None:
        raise RuntimeError("No LLM provider configured. Open 'AI & Free SaaS Keys' and add a free Gemini, Groq, or OpenRouter key.")

    draft_path = pathlib.Path(opp["draft_path"]) if opp["draft_path"] else (ops_dir / "applications" / f"{opp_id:03d}-{ops_workflow.slugify(opp['title'])}.md")
    draft_path.parent.mkdir(parents=True, exist_ok=True)
    doc = "\n".join(
        [
            "---",
            f"id: {opp_id}",
            f"source: {opp['source']}",
            f"fit_score: {opp['fit_score']}",
            f"status: {opp['status']}",
            f"url: {opp['url'] or 'n/a'}",
            f"llm_provider: {res['provider']}:{res['model']}",
            f"llm_latency_ms: {res['latency_ms']}",
            f"style_violations: {len(res['style_violations'])}",
            "---",
            "",
            f"# Application draft: {opp['title']}",
            "",
            "## Opportunity summary",
            opp["summary"],
            "",
            "## Matched proof",
            f"- {opp['proof_title']}: {opp['proof_url']}",
            "",
            "## Draft message (review before sending)",
            "",
            res["text"],
            "",
        ]
    )
    draft_path.write_text(doc, encoding="utf-8")
    return {
        "id": opp_id,
        "provider": res["provider"],
        "model": res["model"],
        "latency_ms": res["latency_ms"],
        "style_violations": res["style_violations"],
        "draft_path": str(draft_path),
    }


def llm_rewrite_brand_draft(ops_dir: pathlib.Path, brand_id: int) -> dict[str, Any]:
    """Use configured live free LLM to upgrade a LinkedIn/X technical post into a CTO-grade teardown."""
    conn = ops_workflow.init_db(ops_dir)
    row = conn.execute("SELECT * FROM brand_queue WHERE id = ?", (brand_id,)).fetchone()
    conn.close()
    if not row:
        raise ValueError(f"Brand draft #{brand_id} not found")
    draft_path = pathlib.Path(row["draft_path"])
    existing = draft_path.read_text(encoding="utf-8") if draft_path.exists() else row["title"]
    prompt = (
        f"Existing draft metadata & benchmark facts:\n{existing}\n\n"
        "Task: Rewrite ONLY the LinkedIn/X post body into a compelling, deeply technical 120-160 word engineering breakdown.\n"
        "- Open with the concrete numerical failure mode or physical equation.\n"
        "- State the exact measured verification residual and test count from the facts above (do NOT invent numbers).\n"
        "- State one explicit physical limit or assumption.\n"
        "- End calmly with the exact swapnilsingh.co.in link from the facts above.\n"
        "- Zero hashtags spam, zero emojis, zero exclamation marks, zero hype words."
    )
    res = generate_text(ops_dir, "linkedin-x-drafter", DEEP_TECH_SYSTEM_PROMPT, prompt, max_tokens=450, enforce_style_gate=True)
    if res is None:
        raise RuntimeError("No LLM provider configured. Open 'AI & Free SaaS Keys' and add a free Gemini, Groq, or OpenRouter key.")

    doc = "\n".join(
        [
            "---",
            f"source_ref: {row['source_ref']}",
            f"channel: {row['channel']}",
            f"llm_provider: {res['provider']}:{res['model']}",
            f"llm_latency_ms: {res['latency_ms']}",
            f"style_violations: {len(res['style_violations'])}",
            "---",
            "",
            f"# {row['title']}",
            "",
            "## LinkedIn / X draft",
            "",
            res["text"],
            "",
        ]
    )
    draft_path.write_text(doc, encoding="utf-8")
    return {
        "id": brand_id,
        "provider": res["provider"],
        "model": res["model"],
        "latency_ms": res["latency_ms"],
        "style_violations": res["style_violations"],
        "draft_path": str(draft_path),
    }


def llm_build_enterprise_battlecard(ops_dir: pathlib.Path, lead_id: int) -> dict[str, Any]:
    """Use configured live free LLM to generate a deep-tech VP R&D battlecard & 3-phase PoV roadmap."""
    conn = ops_workflow.init_db(ops_dir)
    lead = conn.execute("SELECT * FROM leads WHERE id = ?", (lead_id,)).fetchone()
    conn.close()
    if not lead:
        raise ValueError(f"Lead #{lead_id} not found")
    prompt = (
        f"Prospect Lead:\n"
        f"- Name/Org: {lead['name']} / {lead['org']}\n"
        f"- Domain: {lead['domain']}\n"
        f"- Brief: {lead['summary']}\n\n"
        "Task: Write a sharp 1-page Deep-Tech Pre-Call Technical Battlecard:\n"
        "1. Governing equations & likely numerical bottlenecks in their stack.\n"
        "2. Three diagnostic technical questions for the VP of R&D / Chief Engineer.\n"
        "3. Land-and-Expand 3-Phase Engagement Structure (Phase 1: 2-4 wk Paid Feasibility Audit; Phase 2: Scoped Proof-of-Value Surrogate/Verifier; Phase 3: Annual Enterprise Licensing / Retainer) with explicit verification tolerances.\n"
        "No hype words, no exclamation marks."
    )
    res = generate_text(ops_dir, "pre-call-technical-dossier", DEEP_TECH_SYSTEM_PROMPT, prompt, max_tokens=850, enforce_style_gate=True)
    if res is None:
        raise RuntimeError("No LLM provider configured. Open 'AI & Free SaaS Keys' and add a free Gemini, Groq, or OpenRouter key.")
    target = pathlib.Path(lead["dossier_path"]) if lead["dossier_path"] else (ops_dir / "dossiers" / f"lead-{lead_id:03d}-battlecard.md")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        f"# Enterprise Technical Battlecard: {lead['name']} ({lead['org'] or lead['domain']})\n"
        f"_Generated via `{res['provider']}:{res['model']}` in {res['latency_ms']}ms_\n\n"
        + res["text"]
        + "\n",
        encoding="utf-8",
    )
    return {"id": lead_id, "provider": res["provider"], "model": res["model"], "latency_ms": res["latency_ms"], "dossier_path": str(target)}
