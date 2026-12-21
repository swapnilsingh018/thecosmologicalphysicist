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
import shutil
import sqlite3
import subprocess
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
_HEALTH_LOCK = threading.Lock()
_PROVIDER_HEALTH: dict[str, dict[str, Any]] = {}


def reset_provider_health() -> None:
    """Clear in-process LLM provider circuit-breaker state (for tests or fresh runs)."""
    with _HEALTH_LOCK:
        _PROVIDER_HEALTH.clear()


def _record_provider_outcome(provider: str, ok: bool, latency_ms: int, err: str = "") -> None:
    now_m = time.monotonic()
    err_low = (err or "").lower()
    is_transient = any(tok in err_low for tok in ("429", "rate limit", "quota", "timed out", "timeout", "502", "503", "504", "402"))
    with _HEALTH_LOCK:
        rec = _PROVIDER_HEALTH.setdefault(
            provider,
            {
                "calls": 0,
                "successes": 0,
                "failures": 0,
                "rate_limits": 0,
                "consecutive_failures": 0,
                "total_latency_ms": 0,
                "open_until": 0.0,
                "last_error": "",
            },
        )
        rec["calls"] += 1
        rec["total_latency_ms"] += max(0, int(latency_ms))
        if ok:
            rec["successes"] += 1
            rec["consecutive_failures"] = 0
            rec["open_until"] = 0.0
            rec["last_error"] = ""
        else:
            rec["failures"] += 1
            rec["consecutive_failures"] += 1
            rec["last_error"] = str(err)[:160]
            if is_transient:
                rec["rate_limits"] += 1
            # Trip circuit for 90s after 2 consecutive rate-limit/timeout failures (or 3 general failures)
            if (is_transient and rec["consecutive_failures"] >= 2) or rec["consecutive_failures"] >= 3:
                rec["open_until"] = now_m + 90.0


def _circuit_is_open(provider: str) -> bool:
    now_m = time.monotonic()
    with _HEALTH_LOCK:
        rec = _PROVIDER_HEALTH.get(provider)
        return bool(rec and float(rec.get("open_until") or 0.0) > now_m)


def get_provider_health_snapshot() -> dict[str, dict[str, Any]]:
    """Return a clean JSON-safe snapshot of per-provider latency, success rate, and circuit state."""
    now_m = time.monotonic()
    out: dict[str, dict[str, Any]] = {}
    with _HEALTH_LOCK:
        for prov, rec in _PROVIDER_HEALTH.items():
            calls = max(1, int(rec["calls"]))
            out[prov] = {
                "calls": int(rec["calls"]),
                "successes": int(rec["successes"]),
                "failures": int(rec["failures"]),
                "rate_limits": int(rec["rate_limits"]),
                "avg_latency_ms": int(rec["total_latency_ms"] / calls),
                "circuit_open": float(rec.get("open_until") or 0.0) > now_m,
                "last_error": rec.get("last_error", ""),
            }
    return out

SECRET_KEYS = (
    "GEMINI_API_KEY",
    "GROQ_API_KEY",
    "OPENROUTER_API_KEY",
    "OLLAMA_URL",
    "OLLAMA_MODEL",
    "HUNTER_API_KEY",
    "APOLLO_API_KEY",
    "CALCOM_URL",
    "GMAIL_ADDRESS",
    "GMAIL_APP_PASSWORD",
    "PERIASTRA_ACCESS_TOKEN",
)

DEFAULT_MODELS = {
    "gemini": "gemini-3.5-flash-lite",
    "groq": "qwen/qwen3.8-27b",
    "openrouter": "openrouter/free",
    "ollama": "qwen2.5:7b",
}

# Fast, reliable free-tier coding models for multi-turn tool calling (avoid 300s+ <think> stalls)
REASONING_MODELS = {
    "gemini": "gemini-3.5-flash",
    "groq": "openai/gpt-oss-120b",
    "openrouter": "nvidia/nemotron-3.5-lightning:free",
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
    {
        "id": "gmail_imap",
        "name": "Gmail Direct Send & IMAP App Password (swapnilsingh.ph@gmail.com)",
        "secret_key": "GMAIL_APP_PASSWORD",
        "free_tier": "100% free · 16-char Google App Password enables silent 1-click SMTP send from the console + 24/7 IMAP reply watching",
        "signup_url": "https://myaccount.google.com/apppasswords",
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
    req_timeout = 90.0 if int(max_tokens) >= 2000 else 35.0
    last_exc: Exception | None = None
    for m in models_to_try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{urllib.parse.quote(m)}:generateContent?key={urllib.parse.quote(api_key)}"
        payload = {
            "system_instruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": {"temperature": 0.35, "maxOutputTokens": max_tokens},
        }
        try:
            data = _http_post_json(url, payload, headers={}, timeout=req_timeout)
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
    req_timeout = 90.0 if int(max_tokens) >= 2000 else 35.0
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
            data = _http_post_json(base_url, payload, headers=headers, timeout=req_timeout)
            choices = data.get("choices") or []
            msg = (choices[0].get("message") or {}) if choices else {}
            raw_content = msg.get("content")
            text = _strip_reasoning_tags(raw_content.strip()) if isinstance(raw_content, str) else ""
            if not text:
                raise RuntimeError(f"Empty response on {m}")
            return text
        except Exception as exc:
            last_exc = exc
            low = str(exc).lower()
            if "free-models-per-day" in low or "free_daily_limit" in low or ("429" in low and "openrouter" in base_url):
                break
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


def _call_gemini_with_tools(
    api_key: str,
    system_prompt: str,
    messages: list[dict[str, Any]],
    tool_schemas: list[dict[str, Any]],
    model: str,
    max_tokens: int = 1024,
) -> dict[str, Any]:
    """Native Google Gemini multi-turn function-calling turn."""
    contents: list[dict[str, Any]] = []
    for m in messages:
        role = m.get("role", "user")
        if role == "user":
            contents.append({"role": "user", "parts": [{"text": str(m.get("content", ""))}]})
        elif role == "assistant":
            parts: list[dict[str, Any]] = []
            if m.get("content"):
                parts.append({"text": str(m["content"])})
            for tc in m.get("tool_calls") or []:
                fc_part: dict[str, Any] = {"functionCall": {"name": tc["name"], "args": tc.get("args") or {}}}
                if tc.get("thoughtSignature"):
                    fc_part["thoughtSignature"] = tc["thoughtSignature"]
                parts.append(fc_part)
            if parts:
                contents.append({"role": "model", "parts": parts})
        elif role == "tool":
            resp_obj = m.get("result")
            if not isinstance(resp_obj, dict):
                resp_obj = {"output": resp_obj}
            contents.append(
                {
                    "role": "user",
                    "parts": [{"functionResponse": {"name": str(m.get("name", "tool")), "response": resp_obj}}],
                }
            )

    func_decls = [
        {
            "name": t["name"],
            "description": t["description"],
            "parameters": t["parameters"],
        }
        for t in tool_schemas
    ]

    models_to_try = [model] + [m for m in GEMINI_FALLBACK_MODELS if m != model]
    req_timeout = 90.0 if int(max_tokens) >= 2000 else 35.0
    last_exc: Exception | None = None
    for m in models_to_try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{urllib.parse.quote(m)}:generateContent?key={urllib.parse.quote(api_key)}"
        payload = {
            "system_instruction": {"parts": [{"text": system_prompt}]},
            "contents": contents,
            "tools": [{"functionDeclarations": func_decls}],
            "generationConfig": {"temperature": 0.2, "maxOutputTokens": max_tokens},
        }
        try:
            data = _http_post_json(url, payload, headers={}, timeout=req_timeout)
            cands = data.get("candidates") or []
            parts = ((cands[0].get("content") or {}).get("parts") or []) if cands else []
            text_chunks: list[str] = []
            tool_calls: list[dict[str, Any]] = []
            for idx, p in enumerate(parts):
                if p.get("thought"):
                    continue
                if "functionCall" in p:
                    fc = p["functionCall"]
                    tc_obj: dict[str, Any] = {
                        "id": f"gem_{idx}_{fc.get('name', 'fn')}",
                        "name": str(fc.get("name", "")),
                        "args": fc.get("args") if isinstance(fc.get("args"), dict) else {},
                    }
                    if p.get("thoughtSignature"):
                        tc_obj["thoughtSignature"] = p["thoughtSignature"]
                    tool_calls.append(tc_obj)
                elif p.get("text"):
                    text_chunks.append(str(p["text"]))
            text = "".join(text_chunks).strip()
            if not text and not tool_calls:
                raise RuntimeError(f"Empty Gemini tool turn on {m}")
            return {"provider": "gemini", "model": m, "text": text, "tool_calls": tool_calls}
        except Exception as exc:
            last_exc = exc
            continue
    raise last_exc if last_exc else RuntimeError("All Gemini tool-calling models failed")


def _call_openai_with_tools(
    base_url: str,
    api_key: str,
    system_prompt: str,
    messages: list[dict[str, Any]],
    tool_schemas: list[dict[str, Any]],
    model: str,
    max_tokens: int = 1024,
    provider_name: str = "groq",
    extra_headers: dict[str, str] | None = None,
    fallback_models: tuple[str, ...] = (),
) -> dict[str, Any]:
    """Native OpenAI-compatible multi-turn function-calling turn (Groq / OpenRouter)."""
    oai_msgs: list[dict[str, Any]] = [{"role": "system", "content": system_prompt}]
    for m in messages:
        role = m.get("role", "user")
        if role == "user":
            oai_msgs.append({"role": "user", "content": str(m.get("content", ""))})
        elif role == "assistant":
            entry: dict[str, Any] = {"role": "assistant", "content": str(m.get("content") or "") or None}
            tcs = m.get("tool_calls") or []
            if tcs:
                entry["tool_calls"] = [
                    {
                        "id": str(tc["id"]),
                        "type": "function",
                        "function": {"name": str(tc["name"]), "arguments": json.dumps(tc.get("args") or {})},
                    }
                    for tc in tcs
                ]
            oai_msgs.append(entry)
        elif role == "tool":
            oai_msgs.append(
                {
                    "role": "tool",
                    "tool_call_id": str(m.get("tool_call_id", "call_0")),
                    "name": str(m.get("name", "tool")),
                    "content": json.dumps(m.get("result", {}), ensure_ascii=False)[:12000],
                }
            )

    oai_tools = [
        {
            "type": "function",
            "function": {
                "name": t["name"],
                "description": t["description"],
                "parameters": t["parameters"],
            },
        }
        for t in tool_schemas
    ]
    headers = {"Authorization": f"Bearer {api_key}", **(extra_headers or {})}
    models_to_try = [model] + [m for m in fallback_models if m != model]
    req_timeout = 90.0 if int(max_tokens) >= 2000 else 35.0
    last_exc: Exception | None = None
    for m in models_to_try:
        payload = {
            "model": m,
            "messages": oai_msgs,
            "tools": oai_tools,
            "tool_choice": "auto",
            "temperature": 0.2,
            "max_tokens": max(int(max_tokens), 2560),
        }
        try:
            data = _http_post_json(base_url, payload, headers=headers, timeout=req_timeout)
            choices = data.get("choices") or []
            msg = (choices[0].get("message") or {}) if choices else {}
            text = _strip_reasoning_tags(str(msg.get("content") or "")).strip()
            tool_calls: list[dict[str, Any]] = []
            for idx, tc in enumerate(msg.get("tool_calls") or []):
                fn = tc.get("function") or {}
                raw_args = fn.get("arguments") or "{}"
                try:
                    parsed_args = json.loads(raw_args) if isinstance(raw_args, str) else dict(raw_args)
                except Exception as parse_exc:
                    parsed_args = {
                        "_parse_error": (
                            f"JSON tool arguments were truncated or invalid ({type(parse_exc).__name__}: {str(parse_exc)[:90]}). "
                            "Do NOT rewrite huge files with write_file; use edit_file with small targeted replacements instead."
                        )
                    }
                tool_calls.append(
                    {
                        "id": str(tc.get("id") or f"call_{idx}"),
                        "name": str(fn.get("name") or ""),
                        "args": parsed_args if isinstance(parsed_args, dict) else {},
                    }
                )
            if not text and not tool_calls:
                raise RuntimeError(f"Empty {provider_name} tool response on {m}")
            return {"provider": provider_name, "model": m, "text": text, "tool_calls": tool_calls}
        except Exception as exc:
            last_exc = exc
            low = str(exc).lower()
            if "free-models-per-day" in low or "free_daily_limit" in low or ("429" in low and provider_name == "openrouter"):
                break
            continue
    raise last_exc if last_exc else RuntimeError(f"All {provider_name} tool-calling models failed")


def call_llm_with_tools(
    ops_dir: pathlib.Path,
    agent_id: str,
    system_prompt: str,
    messages: list[dict[str, Any]],
    tool_schemas: list[dict[str, Any]],
    max_tokens: int = 1024,
    preferred_provider: str | None = None,
    tier: str = "fast",
) -> dict[str, Any] | None:
    """Execute one native function-calling turn with two-tier ('fast' vs 'reasoning') Gemini <-> Groq <-> OpenRouter failover."""
    sec = load_secrets(ops_dir)
    model_map = REASONING_MODELS if tier == "reasoning" else DEFAULT_MODELS
    chain: list[tuple[str, str]] = []
    if sec.get("GEMINI_API_KEY"):
        chain.append(("gemini", model_map["gemini"]))
    if sec.get("GROQ_API_KEY"):
        chain.append(("groq", model_map["groq"]))
    if sec.get("OPENROUTER_API_KEY"):
        chain.append(("openrouter", model_map["openrouter"]))
    if preferred_provider:
        chain.sort(key=lambda pair: 0 if pair[0] == preferred_provider else 1)
    # Deprioritize open-circuit (rate-limited/failing) providers while keeping fallback if all are tripped
    healthy = [pair for pair in chain if not _circuit_is_open(pair[0])]
    ordered_chain = healthy + [pair for pair in chain if _circuit_is_open(pair[0])] if healthy else chain
    if not ordered_chain:
        return None

    in_chars = sum(len(json.dumps(m, default=str)) for m in messages)
    for prov, model in ordered_chain:
        t0 = time.perf_counter()
        try:
            if prov == "gemini":
                res = _call_gemini_with_tools(sec["GEMINI_API_KEY"], system_prompt, messages, tool_schemas, model, max_tokens=max_tokens)
            elif prov == "groq":
                res = _call_openai_with_tools(
                    "https://api.groq.com/openai/v1/chat/completions",
                    sec["GROQ_API_KEY"],
                    system_prompt,
                    messages,
                    tool_schemas,
                    model,
                    max_tokens=max_tokens,
                    provider_name="groq",
                    fallback_models=GROQ_FALLBACK_MODELS,
                )
            else:
                res = _call_openai_with_tools(
                    "https://openrouter.ai/api/v1/chat/completions",
                    sec["OPENROUTER_API_KEY"],
                    system_prompt,
                    messages,
                    tool_schemas,
                    model,
                    max_tokens=max_tokens,
                    provider_name="openrouter",
                    extra_headers={"HTTP-Referer": "https://www.swapnilsingh.co.in", "X-Title": "Periastra OS"},
                    fallback_models=OPENROUTER_FALLBACK_MODELS,
                )
            lat = max(1, int((time.perf_counter() - t0) * 1000))
            _record_provider_outcome(prov, True, lat)
            log_llm_call(
                ops_dir,
                agent_id,
                res["provider"],
                res["model"],
                lat,
                in_chars,
                len(res.get("text", "")) + len(json.dumps(res.get("tool_calls", []))),
                0,
                "ok",
            )
            res["latency_ms"] = lat
            return res
        except Exception as exc:
            lat = max(1, int((time.perf_counter() - t0) * 1000))
            _record_provider_outcome(prov, False, lat, str(exc))
            log_llm_call(ops_dir, agent_id, prov, model, lat, in_chars, 0, 0, "error", str(exc))
            continue
    return None


def generate_text(
    ops_dir: pathlib.Path,
    agent_id: str,
    system_prompt: str,
    user_prompt: str,
    max_tokens: int = 700,
    enforce_style_gate: bool = True,
    preferred_provider: str | None = None,
    tier: str = "fast",
) -> dict[str, Any] | None:
    """Call the highest-priority configured free LLM with two-tier ('fast' vs 'reasoning') routing, failover, and style-gate check.

    Returns None cleanly if no LLM provider is configured.
    """
    sec = load_secrets(ops_dir)
    model_map = REASONING_MODELS if tier == "reasoning" else DEFAULT_MODELS
    chain: list[tuple[str, str, Any]] = []
    if sec.get("GEMINI_API_KEY"):
        m = model_map["gemini"]
        chain.append(("gemini", m, lambda sp, up, _m=m: _call_gemini(sec["GEMINI_API_KEY"], sp, up, _m, max_tokens)))
    if sec.get("GROQ_API_KEY"):
        m = model_map["groq"]
        chain.append(
            (
                "groq",
                m,
                lambda sp, up, _m=m: _call_openai_compat(
                    "https://api.groq.com/openai/v1/chat/completions",
                    sec["GROQ_API_KEY"],
                    sp,
                    up,
                    _m,
                    max_tokens,
                    fallback_models=GROQ_FALLBACK_MODELS,
                ),
            )
        )
    if sec.get("OPENROUTER_API_KEY"):
        m = model_map["openrouter"]
        chain.append(
            (
                "openrouter",
                m,
                lambda sp, up, _m=m: _call_openai_compat(
                    "https://openrouter.ai/api/v1/chat/completions",
                    sec["OPENROUTER_API_KEY"],
                    sp,
                    up,
                    _m,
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

    if preferred_provider:
        chain.sort(key=lambda item: 0 if item[0] == preferred_provider else 1)
    healthy = [item for item in chain if not _circuit_is_open(item[0])]
    ordered_chain = healthy + [item for item in chain if _circuit_is_open(item[0])] if healthy else chain

    in_chars = len(system_prompt) + len(user_prompt)
    errors: list[str] = []
    for prov, model, fn in ordered_chain:
        t0 = time.perf_counter()
        retries = 0
        try:
            raw_out = fn(system_prompt, user_prompt)
            text = ops_workflow.sanitize_plain_text(raw_out) if enforce_style_gate else str(raw_out or "").strip()
            if enforce_style_gate:
                violations = ops_workflow.lint_text(text)
                if violations:
                    retries = 1
                    fix_prompt = (
                        f"Rewrite the following text in clean plain text to fix ONLY these issues: {', '.join(violations)}.\n"
                        "Rules: NO raw LaTeX ($...$, \\times, \\nabla, \\frac), NO exclamation marks, NO emojis, NO banned hype words.\n"
                        "Use plain ASCII/Unicode math like 1e-5, 3.06e-14, <=, x.\n\n"
                        f"{text}"
                    )
                    text = ops_workflow.sanitize_plain_text(fn(system_prompt, fix_prompt))
            latency_ms = max(1, int((time.perf_counter() - t0) * 1000))
            _record_provider_outcome(prov, True, latency_ms)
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
            _record_provider_outcome(prov, False, latency_ms, err)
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
    "You write concise, plain-text technical emails and engineering notes for Swapnil Kumar Singh "
    "(Computational Physicist & Multiphysics Engineer in Florence, Italy, https://www.swapnilsingh.co.in).\n"
    "Hard rules:\n"
    "- Write like one real computational physicist emailing another: short, human, concrete, zero corporate fluff.\n"
    "- NEVER use LaTeX ($...$, \\times, \\nabla, \\frac, \\leq) — Gmail and LinkedIn do NOT render LaTeX. Write plain numbers like 2.7e-17, 0.057%, <=, div u.\n"
    "- NEVER use markdown bold/headers (**text**, ##) inside email bodies.\n"
    "- NEVER invent job titles or append a signature block (the app appends Swapnil's exact signature automatically).\n"
    "- NEVER promise >20 hrs/week (Italian student permit cap is strictly <= 20 hrs/week; pitch scoped 2-week paid PoV sprints or <=18h/wk specialist engagements).\n"
    "- NEVER cross-contaminate numbers across domains (e.g., never put RLVR anti-cheat stats in a fusion magnetics SOW). Cite ONLY the single matching verified receipt:\n"
    "  * periastra-rlvr (/rlvr.html): 9 parametric physics environments for TRL GRPO & Prime Intellect, 5-gate Physical IPT, 0/950 red-team cheats vs 614/950 naive.\n"
    "  * periastra-guard (/lawbench.html) & PNN (/pnn.html): 646 FVM runs, 2.7e-17 2D MAC curl divergence, 7.60e-15 1st-law closure, 0/200 unsafe false clearances vs 43/200 Soft-PINN.\n"
    "  * Helix-FCI GaugeCurl-FNO (/fusion-mhd-ml.html): 2,486x speedup, exact discrete div(u)=0 and div(J)=0, 0.87% Roache fine-grid MHD GCI.\n"
    "  * Cryo-TPMS PC-UFNO (/quantum-cfd-ml.html): 18-100 K helium CHT, 509x speedup, 3.41% enthalpy residual vs 42.8% U-Net, 0.947 OOD AUROC.\n"
    "  * periastra-coolops (/coolops.html): PHYSICAL_FACILITY_VALIDATED=False, READ_ONLY_ADVISORY default, 0/10 faults rated healthy, 34/34 tests (97.45% coverage).\n"
    "  * Cold-Plate CHT Twin (/projects/thermal-digital-twin.html): 0.057% energy balance residual, <0.65 C Tj vs OpenFOAM, 91.7% 95% Bayesian fault coverage.\n"
    "  * periastra-adjoint-cht (/workbench/adjoint-coldplate-topo.html): 2D Darcy-Brinkman CHT discrete adjoint verified against central FD (<1e-5).\n"
    "  * Bio-inspired Aeroacoustics (/projects/bio-inspired-aeroacoustics.html): INR 2.0M VGST wind-tunnel validated RANS SST k-w + FW-H (-6 dB).\n"
    "- Strictly NO exclamation marks, NO emojis, NO hype words (revolutionary, cutting-edge, seamless, leverage, robust, world-class, unlock, frontier).\n"
)


def _attach_locked_signature(body: str) -> str:
    clean = ops_workflow.sanitize_plain_text(body)
    # Remove any trailing LLM-generated sign-off or invented title
    clean = re.sub(
        r"\n+(?:Best regards,|Best,|Regards,|Sincerely,|Thanks,)[\s\S]*$",
        "",
        clean,
        flags=re.IGNORECASE,
    ).strip()
    clean = re.sub(r"\*\*([^*]+)\*\*", r"\1", clean)
    return f"{clean}\n\nBest regards,\n{ops_workflow.LOCKED_EMAIL_SIGNATURE}"


def llm_rewrite_opportunity_draft(ops_dir: pathlib.Path, opp_id: int, tone: str = "short") -> dict[str, Any]:
    """Use configured live free LLM to write a clean plain-text 60-110w email for an opportunity."""
    conn = ops_workflow.init_db(ops_dir)
    opp = conn.execute("SELECT * FROM opportunities WHERE id = ?", (opp_id,)).fetchone()
    conn.close()
    if not opp:
        raise ValueError(f"Opportunity #{opp_id} not found")

    sec = load_secrets(ops_dir)
    cal = sec.get("CALCOM_URL", "")
    cal_line = f"End with a brief offer to grab 15 min here: {cal}" if cal else "End with a single zero-pressure question asking if a 15-minute technical call next week makes sense."
    contact_first = (opp["contact_name"] or "").split()[0] if opp["contact_name"] else ""
    greeting = f"Hi {contact_first}," if contact_first else f"Hello {opp['org'] or 'team'},"

    tone_guide = {
        "short": "Keep it strictly 65-90 words total (3 short paragraphs). Direct peer-to-peer engineer email.",
        "deep": "Write 100-130 words (3 paragraphs) focusing on the exact governing equations, discretization, and verification residual.",
        "wedge": "Write 80-110 words pitching a scoped 2-week Paid Feasibility Audit / Proof-of-Value under mutual NDA instead of an open-ended pitch.",
    }.get(tone, "Keep it strictly 65-90 words total (3 short paragraphs).")

    prompt = (
        f"Target:\n"
        f"- Contact: {opp['contact_name'] or 'Engineering Lead'} ({opp['contact_role'] or opp['org']})\n"
        f"- Context / Issue / Thread: {opp['title']}\n"
        f"- Details: {opp['summary']}\n"
        f"- Matched Verified Proof on swapnilsingh.co.in: {opp['proof_title']} ({opp['proof_url']})\n\n"
        f"Instructions:\n"
        f"- Start with: {greeting}\n"
        f"- {tone_guide}\n"
        "- Paragraph 1: One specific observation about their actual technical problem (do NOT sound like a job application).\n"
        "- Paragraph 2: One measured verification number and the exact proof URL above (plain text like 1.27e-8, NEVER LaTeX).\n"
        f"- Paragraph 3: {cal_line}\n"
        "- Output ONLY the plain email body (NO Subject line, NO Best regards, NO signature)."
    )
    res = generate_text(ops_dir, "peer-note-drafter", DEEP_TECH_SYSTEM_PROMPT, prompt, max_tokens=450, enforce_style_gate=True)
    if res is None:
        raise RuntimeError("No LLM provider configured. Open 'AI & Free SaaS Keys' and add a free Gemini, Groq, or OpenRouter key.")

    final_body = _attach_locked_signature(res["text"])
    violations = ops_workflow.lint_text(final_body)
    draft_path = pathlib.Path(opp["draft_path"]) if opp["draft_path"] else (ops_dir / "applications" / f"{opp_id:03d}-{ops_workflow.slugify(opp['title'])}.md")
    draft_path.parent.mkdir(parents=True, exist_ok=True)
    doc = "\n".join(
        [
            "---",
            f"id: {opp_id}",
            f"source: {opp['source']}",
            f"subject: {opp['subject'] or opp['title'][:64]}",
            f"contact_email: {opp['contact_email'] or ''}",
            f"fit_score: {opp['fit_score']}",
            f"est_value_eur: {opp['est_value_eur'] or 6000}",
            f"status: {opp['status']}",
            f"url: {opp['url'] or 'n/a'}",
            f"tone: {tone}",
            f"llm_provider: {res['provider']}:{res['model']}",
            f"llm_latency_ms: {res['latency_ms']}",
            f"style_violations: {len(violations)}",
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
            final_body,
            "",
        ]
    )
    draft_path.write_text(doc, encoding="utf-8")
    return {
        "id": opp_id,
        "provider": res["provider"],
        "model": res["model"],
        "latency_ms": res["latency_ms"],
        "tone": tone,
        "body": final_body,
        "style_violations": violations,
        "draft_path": str(draft_path),
    }


def create_real_gmail_draft(
    ops_dir: pathlib.Path,
    to_email: str,
    subject: str,
    body_text: str,
    reply_message_id: str = "",
) -> dict[str, Any]:
    """Create a real Gmail Draft via the connected `gmail` plugin CLI (never auto-sends)."""
    to_email = to_email.strip()
    subject = re.sub(r'["\r\n]+', " ", subject.strip()) or "Technical note"
    body_clean = ops_workflow.sanitize_plain_text(body_text)
    if not to_email and not reply_message_id:
        raise ValueError("Recipient email (To) or reply message ID is required to create a Gmail draft.")

    outbox = ops_dir / "outbox"
    outbox.mkdir(parents=True, exist_ok=True)
    ts_slug = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
    body_file = outbox / f"gmail_draft_{ts_slug}.txt"
    body_file.write_text(body_clean + "\n", encoding="utf-8")

    if shutil.which("gmail"):
        # Escape Windows cmd.exe special chars in inline --subject (body is safe via --body-file)
        safe_subj = subject.replace("%", "%%") if os.name == "nt" else subject
        if reply_message_id:
            cmd = ["gmail", "mutate", "create-draft", "--message", reply_message_id, "--include-history", "--body-file", str(body_file)]
        else:
            cmd = ["gmail", "mutate", "create-draft", "--to", to_email, "--subject", safe_subj, "--body-file", str(body_file)]
        proc = subprocess.run(cmd, text=True, capture_output=True, timeout=20, check=False)
        if proc.returncode == 0:
            out_txt = (proc.stdout or "").strip()
            m = re.search(r"\b([a-zA-Z0-9_-]{8,})\b", out_txt)
            draft_id = m.group(1) if m else f"created_{ts_slug}"
            return {"ok": True, "mode": "gmail_live_draft", "draft_id": draft_id, "output": out_txt[:220], "body_file": str(body_file)}

    # 2. Direct Gmail IMAP Drafts (works 24/7 outside Antigravity when GMAIL_APP_PASSWORD is set)
    try:
        import periastra_gmail
        if periastra_gmail.get_imap_credentials(ops_dir)[1]:
            imap_res = periastra_gmail.create_imap_gmail_draft(
                ops_dir=ops_dir,
                to_email=to_email,
                subject=subject,
                body_text=body_clean,
                in_reply_to=reply_message_id,
            )
            if imap_res.get("ok"):
                return {**imap_res, "body_file": str(body_file), "output": f"Appended directly to [Gmail]/Drafts ({imap_res['draft_id']})"}
    except Exception:
        pass

    # 3. Graceful local fallback when neither Antigravity Gmail CLI nor IMAP App Password is set
    mailto = f"mailto:{urllib.parse.quote(to_email)}?subject={urllib.parse.quote(subject)}&body={urllib.parse.quote(body_clean)}"
    return {
        "ok": True,
        "mode": "staged_outbox",
        "draft_id": f"staged_{ts_slug}",
        "body_file": str(body_file),
        "mailto": mailto,
        "output": "Staged UTF-8 draft in ops/outbox/ (open Gmail compose link or run via Antigravity to push directly to Gmail Drafts).",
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
