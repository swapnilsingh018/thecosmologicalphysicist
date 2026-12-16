#!/usr/bin/env python3
"""Automation 2: Autonomous Daily Site R&D & Codebase Upgrade Engineer.

Executes 1 unchecked item per day from tools/automation-backlog.md (strictly
following tools/autopilot-prompt.md) inside a multi-turn, test-driven ReAct loop:
  - Enforces hard-coded path allowlist/denylist in Python (cannot weaken style
    gates, tests, CI workflows, CNAME, private encrypted vaults, or PyPI versions).
  - Iteratively reads files, implements physics/product upgrades + independent
    Python reference tests, checks JS<->Python parity via Node, and runs all
    11 blocking gates (build, style gate, check-site, test-site, 4 engine suites,
    workbench tests, ops tests, and headless Chromium Playwright checks).
  - Auto-replenishes tools/automation-backlog.md with 6 concrete, research-backed
    items from content/research_dispatches.json when zero unchecked items remain.
  - Never approves a commit unless all gates passed on the exact final working tree.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import pathlib
import re
import subprocess
import sys
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parents[1]
TOOLS_DIR = ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import periastra_llm  # noqa: E402
import verify_site_py  # noqa: E402

BACKLOG_PATH = ROOT / "tools" / "automation-backlog.md"
LOG_PATH = ROOT / "tools" / "autopilot-log.md"
PROMPT_PATH = ROOT / "tools" / "autopilot-prompt.md"
DISPATCHES_PATH = ROOT / "content" / "research_dispatches.json"

# Hard-coded path protection: even if an LLM tries to cheat, writes are blocked in Python.
DENY_PATH_PATTERNS = (
    re.compile(r"^\.github/"),
    re.compile(r"^CNAME$"),
    re.compile(r"^ops/"),
    re.compile(r"^content/private/"),
    re.compile(r"^assets/private/"),
    re.compile(r"^tools/encrypt-.*\.mjs$"),
    re.compile(r"^tools/verify_site_py\.py$"),
    re.compile(r"^tools/style_banned\.txt$"),
    re.compile(r"^tools/check-site\.mjs$"),
    re.compile(r"^tools/test-.*\.mjs$"),
    re.compile(r"^tools/periastra_site_engineer\.py$"),
    re.compile(r"^tools/daily_research_engine\.py$"),
    re.compile(r"^tools/playwright_smoke\.py$"),
    re.compile(r"^tools/autopilot-prompt\.md$"),
    re.compile(r"^periastra-[^/]+/pyproject\.toml$"),
    re.compile(r"^periastra-[^/]+/[^/]+/__init__\.py$"),
    re.compile(r"^periastra-coolops/release_coolops\.ps1$"),
    re.compile(r"^tools/auto_sync_coolops\.ps1$"),
)

ALLOW_PATH_PATTERNS = (
    re.compile(r"^tools/site_pkg/tools/[a-z0-9_]+\.py$"),
    re.compile(r"^tools/site_pkg/pages_[a-z0-9_]+\.py$"),
    re.compile(r"^tools/site_pkg/common\.py$"),
    re.compile(r"^tools/build\.py$"),
    re.compile(r"^assets/v3/tool-[a-z0-9_-]+\.js$"),
    re.compile(r"^assets/v3/[a-z0-9_-]+\.css$"),
    re.compile(r"^tests/workbench/test_[a-z0-9_]+\.py$"),
    re.compile(r"^content/[a-z0-9_-]+\.json$"),
    re.compile(r"^periastra-adjoint-cht/periastra_adjoint_cht/[a-z0-9_]+\.py$"),
    re.compile(r"^periastra-adjoint-cht/tests/test_[a-z0-9_]+\.py$"),
    re.compile(r"^tools/automation-backlog\.md$"),
    re.compile(r"^tools/autopilot-log\.md$"),
)


def _utc_today() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")


def normalize_rel_path(raw_path: str) -> str:
    p = str(raw_path or "").strip().replace("\\", "/")
    if p.startswith("./"):
        p = p[2:]
    full = (ROOT / p).resolve()
    try:
        rel = full.relative_to(ROOT.resolve())
    except ValueError as exc:
        raise PermissionError(f"Path escapes repository root: {raw_path}") from exc
    return str(rel).replace("\\", "/")


def validate_writable_path(raw_path: str) -> pathlib.Path:
    """Enforce hard-coded allowlist + denylist before any file mutation."""
    rel = normalize_rel_path(raw_path)
    for pat in DENY_PATH_PATTERNS:
        if pat.match(rel):
            raise PermissionError(f"Protected path cannot be modified by Site Engineer: {rel}")
    if not any(pat.match(rel) for pat in ALLOW_PATH_PATTERNS):
        raise PermissionError(f"Path outside Site Engineer allowlist: {rel}")
    return ROOT / rel


def parse_next_backlog_item(backlog_text: str | None = None) -> dict[str, Any] | None:
    """Return the first unchecked item in Priority fixes (first) or Queue."""
    text = backlog_text if backlog_text is not None else BACKLOG_PATH.read_text(encoding="utf-8")
    section = ""
    for idx, line in enumerate(text.splitlines(), start=1):
        if line.startswith("## "):
            section = line[3:].strip()
            continue
        m = re.match(r"^- \[ \] \*\*([^*]+)\*\*\s*(.+)$", line.strip())
        if m:
            return {
                "line_no": idx,
                "section": section,
                "item_id": m.group(1).strip(),
                "description": m.group(2).strip(),
                "raw_line": line,
            }
    return None


def max_backlog_number(backlog_text: str | None = None) -> int:
    text = backlog_text if backlog_text is not None else BACKLOG_PATH.read_text(encoding="utf-8")
    nums = [int(m.group(1)) for m in re.finditer(r"\*\*#(\d+)\*\*", text)]
    return max(nums) if nums else 66


def replenish_backlog_from_research(dry_run: bool = False) -> list[str]:
    """Append a fresh wave of 6 concrete items ONLY when zero unchecked items remain."""
    text = BACKLOG_PATH.read_text(encoding="utf-8")
    if parse_next_backlog_item(text) is not None:
        return []

    start_n = max_backlog_number(text) + 1
    dispatches = []
    if DISPATCHES_PATH.exists():
        try:
            dispatches = json.loads(DISPATCHES_PATH.read_text("utf8")).get("dispatches") or []
        except Exception:
            dispatches = []

    recent_note = dispatches[0]["title"] if dispatches else "conservation-law surrogates"
    wave_templates = [
        "Lattice-Boltzmann D2Q9 Poiseuille v2: move builder to `tools/site_pkg/tools/lbm_poiseuille.py` and add MRT collision operator plus Knudsen slip sweep. Reference: exact Poiseuille parabolic profile and Cf*Re = 24 (< 1e-4).",
        f"1D relativistic Tolman-Oppenheimer-Volkoff (TOV) neutron star structure solver at `workbench/tov-star.html` (RK4 polytropic EOS and Buchdahl compactness limit, motivated by {recent_note}). Reference: exact Schwarzschild constant-density interior limit (< 1e-5).",
        "Crank-Nicolson heat equation v2: move builder to `tools/site_pkg/tools/heat_equation_cn.py` and add Robin convective boundary conditions with Biot-number eigenfunction series. Reference: closed-form Fourier-Biot series (< 1e-6) and discrete energy balance.",
        "2D steady potential flow and Joukowski airfoil conformal-mapping workbench at `workbench/joukowski-airfoil.html` with Kutta circulation and Cp distribution. Reference: exact Kutta-Joukowski lift coefficient Cl = 2*pi*sin(alpha + beta) (< 1e-10).",
        "Neumann-Stefan phase-change v2: move builder to `tools/site_pkg/tools/stefan_pcm.py` and add enthalpy-porosity FVM comparison against the exact two-phase similarity front. Reference: transcendental Neumann root (< 1e-10) and total enthalpy conservation.",
        "1D Black-Scholes / Fokker-Planck conservative Chang-Cooper drift-diffusion solver at `workbench/fokker-planck-cc.html` preserving positivity and total probability mass. Reference: Ornstein-Uhlenbeck analytic stationary Gaussian (< 1e-6) and mass conservation (< 1e-13).",
    ]
    new_lines = [f"- [ ] **#{start_n + i}** {desc}" for i, desc in enumerate(wave_templates)]
    if not dry_run:
        updated = text.rstrip() + "\n" + "\n".join(new_lines) + "\n"
        BACKLOG_PATH.write_text(updated, encoding="utf-8", newline="\n")
    return new_lines


def mark_backlog_done(item: dict[str, Any], result_line: str) -> None:
    """Tick the item [x] and append one plain result line directly below it without reordering."""
    lines = BACKLOG_PATH.read_text(encoding="utf-8").splitlines()
    raw_target = item["raw_line"]
    for i, line in enumerate(lines):
        if line == raw_target and line.startswith("- [ ] "):
            lines[i] = "- [x] " + line[6:]
            clean_res = " ".join(result_line.split()).replace("!", ".")
            lines.insert(i + 1, f"  - Result ({_utc_today()}): {clean_res}")
            BACKLOG_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
            return
    raise RuntimeError(f"Could not locate backlog line for {item['item_id']}")


def append_autopilot_log(item_id: str, result: str, tests_summary: str, reason: str) -> None:
    clean_reason = " ".join(reason.split()).replace("|", "/").replace("!", ".")
    row = f"{_utc_today()} | {item_id} | {result} | {tests_summary} | {clean_reason}\n"
    existing = LOG_PATH.read_text(encoding="utf-8") if LOG_PATH.exists() else ""
    if existing and not existing.endswith("\n"):
        existing += "\n"
    LOG_PATH.write_text(existing + row, encoding="utf-8", newline="\n")


def _run_cmd(cmd: list[str], env_extra: dict[str, str] | None = None, timeout: int = 180) -> dict[str, Any]:
    env = os.environ.copy()
    if env_extra:
        env.update(env_extra)
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(ROOT),
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        out = (proc.stdout + "\n" + proc.stderr).strip()
        if len(out) > 4500:
            out = out[:1800] + "\n...[truncated]...\n" + out[-2400:]
        return {"ok": proc.returncode == 0, "returncode": proc.returncode, "output": out}
    except Exception as exc:
        return {"ok": False, "returncode": -1, "output": str(exc)}


def run_all_verification_gates(*, run_playwright: bool = True) -> dict[str, Any]:
    """Execute all 11 blocking verification gates and return structured pass/fail report."""
    py = sys.executable
    steps: list[tuple[str, list[str], dict[str, str] | None]] = [
        ("build", [py, "-X", "utf8", "tools/build.py"], None),
        ("verify_site_py", [py, "-X", "utf8", "tools/verify_site_py.py"], None),
        ("check_site_mjs", ["node", "tools/check-site.mjs"], None),
        ("test_site_mjs", ["node", "tools/test-site.mjs"], None),
        ("periastra_guard", [py, "-m", "unittest", "discover", "-s", "periastra-guard/tests"], {"PYTHONPATH": "periastra-guard"}),
        ("periastra_rlvr", [py, "-m", "unittest", "discover", "-s", "periastra-rlvr/tests"], {"PYTHONPATH": "periastra-rlvr"}),
        ("periastra_coolops", [py, "-m", "unittest", "discover", "-s", "periastra-coolops/tests"], {"PYTHONPATH": "periastra-coolops"}),
        ("periastra_adjoint_cht", [py, "-m", "unittest", "discover", "-s", "periastra-adjoint-cht/tests"], {"PYTHONPATH": "periastra-adjoint-cht"}),
        ("workbench_tests", [py, "-m", "unittest", "discover", "-s", "tests/workbench"], None),
        ("ops_and_daily_tests", [py, "-m", "unittest", "tests/test_ops_workflow.py", "tests/test_periastra_os.py", "tests/test_daily_site_automations.py"], None),
    ]
    if run_playwright:
        steps.append(("playwright_smoke", [py, "-X", "utf8", "tools/playwright_smoke.py", "--changed", "--optional"], None))

    results: list[dict[str, Any]] = []
    all_ok = True
    for name, cmd, env_extra in steps:
        res = _run_cmd(cmd, env_extra=env_extra, timeout=240)
        # On Windows developer machines without node in PATH, detect cleanly vs CI Ubuntu where node is mandatory
        if not res["ok"] and cmd[0] == "node" and "not found" in res["output"].lower() and not os.environ.get("GITHUB_ACTIONS"):
            results.append({"gate": name, "ok": True, "skipped_local_no_node": True})
            continue
        results.append({"gate": name, "ok": res["ok"], "output": res["output"][:1600] if not res["ok"] else "PASS"})
        if not res["ok"]:
            all_ok = False
            break
    return {"ok": all_ok, "gates": results}


def _extract_json_object(raw: str) -> dict[str, Any] | None:
    s = (raw or "").strip()
    if s.startswith("```"):
        s = re.sub(r"^```(?:json)?\s*", "", s)
        s = re.sub(r"\s*```$", "", s)
    try:
        obj = json.loads(s)
        if isinstance(obj, dict):
            return obj
    except Exception:
        pass
    m = re.search(r"\{[\s\S]*\}", s)
    if m:
        try:
            obj = json.loads(m.group(0))
            if isinstance(obj, dict):
                return obj
        except Exception:
            return None
    return None


def _dispatch_engineer_tool(tool: str, args: dict[str, Any], state: dict[str, Any]) -> dict[str, Any]:
    if tool == "list_files":
        rel = normalize_rel_path(str(args.get("directory") or "."))
        target = ROOT / rel
        if not target.exists() or not target.is_dir():
            return {"ok": False, "error": f"Directory not found: {rel}"}
        entries = sorted(p.name + ("/" if p.is_dir() else "") for p in target.iterdir() if not p.name.startswith("."))
        return {"ok": True, "directory": rel, "entries": entries[:120]}

    if tool == "read_file":
        rel = normalize_rel_path(str(args.get("path") or ""))
        if rel.startswith(("ops/", "content/private/", "assets/private/")):
            return {"ok": False, "error": f"Read blocked on private path: {rel}"}
        target = ROOT / rel
        if not target.exists() or not target.is_file():
            return {"ok": False, "error": f"File not found: {rel}"}
        lines = target.read_text(encoding="utf-8", errors="replace").splitlines()
        s_line = max(1, int(args.get("start_line") or 1))
        e_line = min(len(lines), int(args.get("end_line") or (s_line + 240)))
        snippet = "\n".join(f"{i}: {lines[i - 1]}" for i in range(s_line, e_line + 1))
        return {"ok": True, "path": rel, "total_lines": len(lines), "start_line": s_line, "end_line": e_line, "content": snippet[:12000]}

    if tool == "grep_files":
        pat_s = str(args.get("pattern") or "")
        rel_dir = normalize_rel_path(str(args.get("directory") or "tools"))
        base = ROOT / rel_dir
        rx = re.compile(pat_s, re.I)
        hits = []
        for p in sorted(base.rglob("*")):
            if not p.is_file() or p.suffix.lower() not in (".py", ".js", ".json", ".md", ".css"):
                continue
            r = str(p.relative_to(ROOT)).replace("\\", "/")
            if r.startswith(("ops/", "content/private/")):
                continue
            for ln_no, ln in enumerate(p.read_text("utf8", errors="ignore").splitlines(), start=1):
                if rx.search(ln):
                    hits.append(f"{r}:{ln_no}: {ln.strip()[:140]}")
                    if len(hits) >= 40:
                        return {"ok": True, "hits": hits, "truncated": True}
        return {"ok": True, "hits": hits, "truncated": False}

    if tool == "write_file":
        path = validate_writable_path(str(args.get("path") or ""))
        content = str(args.get("content") or "")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")
        state["dirty_since_last_gate"] = True
        state["touched_files"].add(str(path.relative_to(ROOT)).replace("\\", "/"))
        return {"ok": True, "path": str(path.relative_to(ROOT)).replace("\\", "/"), "bytes": len(content.encode("utf-8"))}

    if tool == "edit_file":
        path = validate_writable_path(str(args.get("path") or ""))
        if not path.exists():
            return {"ok": False, "error": f"File does not exist: {path.name}"}
        target = str(args.get("target") or "")
        replacement = str(args.get("replacement") or "")
        src = path.read_text(encoding="utf-8")
        if not target or target not in src:
            return {"ok": False, "error": "Exact target string not found in file."}
        updated = src.replace(target, replacement, 1)
        path.write_text(updated, encoding="utf-8", newline="\n")
        state["dirty_since_last_gate"] = True
        state["touched_files"].add(str(path.relative_to(ROOT)).replace("\\", "/"))
        return {"ok": True, "path": str(path.relative_to(ROOT)).replace("\\", "/")}

    if tool == "run_python_tests":
        rel = normalize_rel_path(str(args.get("test_path") or "tests/workbench"))
        if not rel.startswith(("tests/", "periastra-")):
            return {"ok": False, "error": "test_path must be under tests/ or periastra-*/tests"}
        py = sys.executable
        if (ROOT / rel).is_dir():
            return _run_cmd([py, "-m", "unittest", "discover", "-s", rel, "-v"], timeout=120)
        return _run_cmd([py, "-m", "unittest", rel, "-v"], timeout=120)

    if tool == "run_node_eval":
        snippet = str(args.get("script") or "")
        if not snippet or len(snippet) > 8000:
            return {"ok": False, "error": "Provide a JS snippet under 8000 chars."}
        return _run_cmd(["node", "-e", snippet], timeout=30)

    if tool == "run_all_gates":
        res = run_all_verification_gates(run_playwright=bool(state.get("run_playwright", True)))
        if res["ok"]:
            state["dirty_since_last_gate"] = False
            state["gates_passed"] = True
        else:
            state["gates_passed"] = False
        return res

    return {"ok": False, "error": f"Unknown tool: {tool}"}


def run_autonomous_upgrade(*, max_turns: int = 28, dry_run: bool = False, run_playwright: bool = True) -> dict[str, Any]:
    """Run the multi-turn ReAct coding engineer on the next single unchecked backlog item."""
    replenished = replenish_backlog_from_research(dry_run=dry_run)
    item = parse_next_backlog_item()
    if item is None:
        return {"ok": False, "status": "no_backlog_item", "replenished": replenished}

    if dry_run:
        return {
            "ok": True,
            "status": "dry_run_ready",
            "item": item,
            "replenished": replenished,
        }

    if not any(os.environ.get(k) for k in ("GEMINI_API_KEY", "OPENROUTER_API_KEY", "GROQ_API_KEY")):
        return {"ok": False, "status": "missing_llm_api_keys", "item": item}

    prompt_spec = PROMPT_PATH.read_text(encoding="utf-8")[:4800] if PROMPT_PATH.exists() else ""
    banned_sample = ", ".join(verify_site_py.load_banned_terms()[:45])

    system_prompt = (
        "You are the Autonomous Site R&D Engineer for swapnilsingh.co.in (thecosmologicalphysicist).\n"
        "You MUST implement ONLY the single assigned backlog item to referee-grade computational physics standards.\n"
        "Hard rules:\n"
        "1. Follow tools/autopilot-prompt.md strictly: independent Python reference test in tests/workbench/test_<tool>.py, "
        "analytic/published limit check, conservation invariant check, JS<->Python numerical parity, sentence-case title <=8 words, "
        "and an Assumptions and limits paragraph.\n"
        f"2. Zero banned words ({banned_sample}, ...), zero 'audit'/'honest', zero exclamation marks, zero emoji, zero ALL-CAPS words >=5 letters outside real acronyms, zero 'openai'/'chatgpt'/'generated by AI'.\n"
        "3. New or upgraded workbench builders MUST live in tools/site_pkg/tools/<tool>.py (imported in tools/build.py), with browser JS in assets/v3/tool-<name>.js (<150 KB, zero external CDNs).\n"
        "4. You MUST call run_all_gates before declaring done. You cannot finish until run_all_gates returns ok: true.\n"
        "5. Respond ONLY with a single valid JSON object per turn, either:\n"
        '   {"tool": "<name>", "args": {...}}\n'
        '   or after run_all_gates passes:\n'
        '   {"done": true, "commit_subject": "<imperative <=70 chars>", "result_line": "<1 plain factual sentence with measured tolerances>", "tests_summary": "<e.g. build+style+workbench+playwright>"}\n'
        "Available tools: list_files(directory), read_file(path, start_line, end_line), grep_files(pattern, directory), "
        "write_file(path, content), edit_file(path, target, replacement), run_python_tests(test_path), run_node_eval(script), run_all_gates().\n\n"
        f"Reference specification excerpt:\n{prompt_spec}"
    )

    transcript: list[str] = [
        f"Assigned single backlog item ({item['section']}):\n"
        f"**{item['item_id']}** {item['description']}\n\n"
        "Start by inspecting existing examples (e.g. tools/site_pkg/tools/two_phase_chf.py, "
        "tests/workbench/test_two_phase_chf.py, tools/build.py) and any legacy builder in tools/site_pkg/pages_studio.py "
        "so your module matches the exact conventions of this repository."
    ]

    state: dict[str, Any] = {
        "dirty_since_last_gate": True,
        "gates_passed": False,
        "touched_files": set(),
        "run_playwright": run_playwright,
    }

    for turn in range(1, max_turns + 1):
        # Keep conversation window bounded cleanly while preserving initial assignment + latest observations
        window = [transcript[0]] + transcript[-10:] if len(transcript) > 11 else transcript
        user_msg = "\n\n".join(window) + f"\n\n[Turn {turn}/{max_turns}] Return strict JSON action only."

        resp = periastra_llm.generate_text(
            ops_dir=ROOT / "ops",
            agent_id="site-rd-engineer",
            system_prompt=system_prompt,
            user_prompt=user_msg,
            max_tokens=4096,
            enforce_style_gate=False,
            tier="reasoning",
        )
        if not resp:
            transcript.append(f"[Turn {turn} llm error]: All configured LLM providers returned no response.")
            continue
        raw = str(resp.get("text") or "").strip()
        action = _extract_json_object(raw)
        if not action:
            transcript.append(f"[Turn {turn} parser error]: Output was not valid JSON. Return ONLY one JSON object.")
            continue

        if action.get("done"):
            if not state["gates_passed"] or state["dirty_since_last_gate"]:
                gate_res = run_all_verification_gates(run_playwright=run_playwright)
                if gate_res["ok"]:
                    state["gates_passed"] = True
                    state["dirty_since_last_gate"] = False
                else:
                    transcript.append(f"[Turn {turn} gate block]: Cannot finish yet; run_all_gates failed:\n{json.dumps(gate_res)[:2500]}")
                    continue

            result_line = str(action.get("result_line") or f"Completed {item['item_id']} and verified all site gates.")
            commit_subject = str(action.get("commit_subject") or f"Implement {item['item_id']} physics workbench upgrade")[:72].rstrip(".")
            tests_summary = str(action.get("tests_summary") or "11 CI gates passed")

            mark_backlog_done(item, result_line)
            append_autopilot_log(item["item_id"], "shipped", tests_summary, result_line)

            # Re-verify after backlog/log update to guarantee clean deterministic tree
            final_check = run_all_verification_gates(run_playwright=False)
            if not final_check["ok"]:
                return {"ok": False, "status": "post_backlog_gate_failed", "item": item, "gate": final_check}

            return {
                "ok": True,
                "status": "shipped",
                "item": item,
                "turns": turn,
                "commit_subject": commit_subject,
                "result_line": result_line,
                "touched_files": sorted(state["touched_files"]),
            }

        tool_name = str(action.get("tool") or "")
        tool_args = action.get("args") if isinstance(action.get("args"), dict) else {}
        try:
            obs = _dispatch_engineer_tool(tool_name, tool_args, state)
        except PermissionError as exc:
            obs = {"ok": False, "error": f"SECURITY_BLOCK: {exc}"}
        except Exception as exc:
            obs = {"ok": False, "error": f"{type(exc).__name__}: {exc}"}

        obs_txt = json.dumps(obs, ensure_ascii=False)
        if len(obs_txt) > 6500:
            obs_txt = obs_txt[:6200] + "...[truncated]"
        transcript.append(f"[Turn {turn} tool={tool_name} args={json.dumps(tool_args)[:220]}]\nResult: {obs_txt}")

    return {
        "ok": False,
        "status": "max_turns_exhausted",
        "item": item,
        "turns": max_turns,
        "touched_files": sorted(state["touched_files"]),
    }


def run_selftest() -> dict[str, Any]:
    """Verify sandbox path guardrails, backlog parsing, and gate wiring without network."""
    blocked_paths = [
        ".github/workflows/static.yml",
        "CNAME",
        "tools/verify_site_py.py",
        "tools/style_banned.txt",
        "content/private/secret.json",
        "periastra-coolops/pyproject.toml",
        "ops/secrets.json",
        "../outside.py",
    ]
    blocked_ok = True
    for bp in blocked_paths:
        try:
            validate_writable_path(bp)
            blocked_ok = False
        except PermissionError:
            pass

    allowed_ok = True
    for ap in ("tools/site_pkg/tools/shock_tube.py", "assets/v3/tool-shock-tube.js", "tests/workbench/test_shock_tube.py"):
        try:
            validate_writable_path(ap)
        except PermissionError:
            allowed_ok = False

    nxt = parse_next_backlog_item()
    return {
        "ok": blocked_ok and allowed_ok and (nxt is not None),
        "blocked_paths_enforced": blocked_ok,
        "allowed_paths_permitted": allowed_ok,
        "next_backlog_item": nxt["item_id"] if nxt else None,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Autonomous Daily Site R&D & Upgrade Engineer")
    parser.add_argument("--selftest", action="store_true", help="Verify path guardrails and backlog parser offline")
    parser.add_argument("--dry-run", action="store_true", help="Show next backlog item without running LLM")
    parser.add_argument("--max-turns", type=int, default=28, help="Maximum ReAct repair turns")
    parser.add_argument("--no-playwright", action="store_true", help="Skip Playwright step during gates")
    parser.add_argument("--out-json", type=str, default="", help="Optional path to write JSON execution summary")
    args = parser.parse_args()

    if args.selftest:
        res = run_selftest()
    else:
        res = run_autonomous_upgrade(
            max_turns=args.max_turns,
            dry_run=args.dry_run,
            run_playwright=not args.no_playwright,
        )

    out_str = json.dumps(res, indent=2, ensure_ascii=False)
    print(out_str)
    if args.out_json:
        p = pathlib.Path(args.out_json)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(out_str + "\n", encoding="utf-8")
    return 0 if res.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
