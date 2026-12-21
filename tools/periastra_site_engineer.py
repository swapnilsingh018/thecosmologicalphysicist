#!/usr/bin/env python3
"""Automation 2: Autonomous Daily Site R&D & Codebase Upgrade Engineer.

Executes 1 unchecked item per day from tools/automation-backlog.md (strictly
following tools/autopilot-prompt.md) inside a native multi-turn function-calling
ReAct loop (periastra_llm.call_llm_with_tools):
  - Enforces hard-coded path allowlist/denylist in Python (cannot weaken style
    gates, tests, CI workflows, CNAME, private encrypted vaults, or PyPI versions).
  - Iteratively reads files, implements physics/product upgrades + independent
    Python reference tests, checks JS<->Python parity via Node, runs fast 4s
    build+style checks during iteration, and requires full 11-gate verification
    (including headless Chromium Playwright checks) before finish_upgrade succeeds.
  - Streams live turn-by-turn progress to stderr (flush=True) and includes a
    compact trace in the JSON summary.
  - Auto-replenishes tools/automation-backlog.md with 6 concrete items from
    content/research_dispatches.json when zero unchecked items remain.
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
import time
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
    re.compile(r"^tools/automation-backlog\.md$"),
    re.compile(r"^tools/autopilot-log\.md$"),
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
    re.compile(r"^periastra-coolops/periastra_coolops/[a-z0-9_]+\.py$"),
    re.compile(r"^periastra-coolops/tests/test_[a-z0-9_]+\.py$"),
)

ENGINEER_TOOL_SCHEMAS: list[dict[str, Any]] = [
    {
        "name": "list_files",
        "description": "List files in a repository directory.",
        "parameters": {
            "type": "object",
            "properties": {"directory": {"type": "string", "description": "Relative directory path, e.g. tools/site_pkg/tools"}},
            "required": ["directory"],
        },
    },
    {
        "name": "read_file",
        "description": "Read a slice of lines from a repository file.",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string"},
                "start_line": {"type": "integer"},
                "end_line": {"type": "integer"},
            },
            "required": ["path"],
        },
    },
    {
        "name": "grep_files",
        "description": "Search code files in a directory by regex pattern.",
        "parameters": {
            "type": "object",
            "properties": {
                "pattern": {"type": "string"},
                "directory": {"type": "string"},
            },
            "required": ["pattern"],
        },
    },
    {
        "name": "write_file",
        "description": "Create or overwrite an allowlisted source/test file with full UTF-8 content.",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string"},
                "content": {"type": "string"},
            },
            "required": ["path", "content"],
        },
    },
    {
        "name": "edit_file",
        "description": "Replace one exact target snippet in an allowlisted existing file.",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string"},
                "target": {"type": "string"},
                "replacement": {"type": "string"},
            },
            "required": ["path", "target", "replacement"],
        },
    },
    {
        "name": "replace_lines",
        "description": "Replace 1-indexed inclusive line range [start_line, end_line] in an allowlisted existing file (immune to whitespace mismatches).",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string"},
                "start_line": {"type": "integer"},
                "end_line": {"type": "integer"},
                "replacement": {"type": "string"},
            },
            "required": ["path", "start_line", "end_line", "replacement"],
        },
    },
    {
        "name": "run_python_tests",
        "description": "Run Python unittest on a specific test file (e.g. tests/workbench/test_shock_tube.py).",
        "parameters": {
            "type": "object",
            "properties": {"test_path": {"type": "string"}},
            "required": ["test_path"],
        },
    },
    {
        "name": "run_node_eval",
        "description": "Evaluate a short Node.js script to verify JS solver syntax and float64 parity.",
        "parameters": {
            "type": "object",
            "properties": {"script": {"type": "string"}},
            "required": ["script"],
        },
    },
    {
        "name": "run_fast_site_check",
        "description": "Fast 4s check: build.py + verify_site_py.py + check-site.mjs + test-site.mjs.",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "name": "run_all_gates",
        "description": "Run all 11 blocking gates (build, style, Node checks, 4 engines, all workbench tests, ops tests, Playwright).",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "name": "finish_upgrade",
        "description": "Finalize and commit-approve ONLY after run_all_gates passed on the unmodified final tree.",
        "parameters": {
            "type": "object",
            "properties": {
                "commit_subject": {"type": "string", "description": "Imperative commit subject <=70 chars"},
                "result_line": {"type": "string", "description": "One plain factual sentence with measured tolerances"},
                "tests_summary": {"type": "string", "description": "Short summary of passing test suites"},
            },
            "required": ["commit_subject", "result_line", "tests_summary"],
        },
    },
]


def _utc_today() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")


def _log_progress(msg: str) -> None:
    ts = dt.datetime.now(dt.timezone.utc).strftime("%H:%M:%S")
    print(f"[{ts} UTC] {msg}", file=sys.stderr, flush=True)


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
    lines = BACKLOG_PATH.read_text(encoding="utf-8").splitlines()
    raw_target = item["raw_line"]
    done_marker = f"- [x] **{item['item_id']}**"
    if any(ln.strip().startswith(done_marker) for ln in lines):
        return
    for i, line in enumerate(lines):
        if line == raw_target and line.startswith("- [ ] "):
            lines[i] = "- [x] " + line[6:]
            clean_res = " ".join(result_line.split()).replace("!", ".")
            lines.insert(i + 1, f"  - Result ({_utc_today()}): {clean_res}")
            BACKLOG_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
            return
    # Fallback match by item_id prefix if whitespace differed slightly
    open_marker = f"- [ ] **{item['item_id']}**"
    for i, line in enumerate(lines):
        if line.strip().startswith(open_marker):
            lines[i] = line.replace("- [ ] ", "- [x] ", 1)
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
    # Prevent child unit tests (e.g. test_periastra_os) from appending mock output to live GITHUB_STEP_SUMMARY
    env.pop("GITHUB_STEP_SUMMARY", None)
    if env_extra:
        env.update(env_extra)
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(ROOT),
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
        out = ((proc.stdout or "") + "\n" + (proc.stderr or "")).strip()
        if len(out) > 4500:
            out = out[:1800] + "\n...[truncated]...\n" + out[-2400:]
        return {"ok": proc.returncode == 0, "returncode": proc.returncode, "output": out}
    except Exception as exc:
        return {"ok": False, "returncode": -1, "output": str(exc)}


def run_fast_site_check() -> dict[str, Any]:
    py = sys.executable
    steps = [
        ("build", [py, "-X", "utf8", "tools/build.py"]),
        ("verify_site_py", [py, "-X", "utf8", "tools/verify_site_py.py"]),
        ("check_site_mjs", ["node", "tools/check-site.mjs"]),
        ("test_site_mjs", ["node", "tools/test-site.mjs"]),
    ]
    results: list[dict[str, Any]] = []
    for name, cmd in steps:
        res = _run_cmd(cmd, timeout=90)
        if not res["ok"] and cmd[0] == "node" and "not found" in res["output"].lower() and not os.environ.get("GITHUB_ACTIONS"):
            results.append({"gate": name, "ok": True, "skipped_local_no_node": True})
            continue
        results.append({"gate": name, "ok": res["ok"], "output": res["output"][:2200] if not res["ok"] else "PASS"})
        if not res["ok"]:
            return {"ok": False, "gates": results}
    return {"ok": True, "gates": results}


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
        if not res["ok"] and cmd[0] == "node" and "not found" in res["output"].lower() and not os.environ.get("GITHUB_ACTIONS"):
            results.append({"gate": name, "ok": True, "skipped_local_no_node": True})
            continue
        results.append({"gate": name, "ok": res["ok"], "output": res["output"][:1800] if not res["ok"] else "PASS"})
        if not res["ok"]:
            all_ok = False
            break
    return {"ok": all_ok, "gates": results}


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
        e_line = min(len(lines), int(args.get("end_line") or (s_line + 260)))
        snippet = "\n".join(f"{i}: {lines[i - 1]}" for i in range(s_line, e_line + 1))
        return {"ok": True, "path": rel, "total_lines": len(lines), "start_line": s_line, "end_line": e_line, "content": snippet[:10500]}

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
        if not content.strip():
            return {
                "ok": False,
                "error": "Empty content rejected (likely truncated output). For existing files >200 lines, use edit_file with targeted replacements instead of write_file.",
            }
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
        if not target:
            return {"ok": False, "error": "Empty target string."}
        if target not in src:
            # Strip accidental line-number prefixes copied from read_file (e.g. '120: ')
            stripped_target = re.sub(r"(?m)^\s*\d+:\s?", "", target)
            if stripped_target and stripped_target in src:
                target = stripped_target
                replacement = re.sub(r"(?m)^\s*\d+:\s?", "", replacement)
            else:
                return {"ok": False, "error": "Exact target string not found in file. Use replace_lines(path, start_line, end_line, replacement) instead."}
        updated = src.replace(target, replacement, 1)
        path.write_text(updated, encoding="utf-8", newline="\n")
        state["dirty_since_last_gate"] = True
        state["touched_files"].add(str(path.relative_to(ROOT)).replace("\\", "/"))
        return {"ok": True, "path": str(path.relative_to(ROOT)).replace("\\", "/")}

    if tool == "replace_lines":
        path = validate_writable_path(str(args.get("path") or ""))
        if not path.exists():
            return {"ok": False, "error": f"File does not exist: {path.name}"}
        lines = path.read_text(encoding="utf-8").splitlines()
        s_line = max(1, int(args.get("start_line") or 1))
        e_line = min(len(lines), int(args.get("end_line") or s_line))
        if s_line > len(lines) or e_line < s_line:
            return {"ok": False, "error": f"Invalid line range {s_line}-{e_line} (file has {len(lines)} lines)."}
        rep_text = str(args.get("replacement") or "")
        rep_lines = rep_text.splitlines() if rep_text != "" else []
        new_lines = lines[: s_line - 1] + rep_lines + lines[e_line:]
        path.write_text("\n".join(new_lines) + "\n", encoding="utf-8", newline="\n")
        state["dirty_since_last_gate"] = True
        state["touched_files"].add(str(path.relative_to(ROOT)).replace("\\", "/"))
        return {
            "ok": True,
            "path": str(path.relative_to(ROOT)).replace("\\", "/"),
            "replaced_lines": f"{s_line}-{e_line}",
            "new_total_lines": len(new_lines),
        }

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

    if tool == "run_fast_site_check":
        return run_fast_site_check()

    if tool == "run_all_gates":
        res = run_all_verification_gates(run_playwright=bool(state.get("run_playwright", True)))
        if res["ok"]:
            state["dirty_since_last_gate"] = False
            state["gates_passed"] = True
        else:
            state["gates_passed"] = False
        return res

    if tool == "finish_upgrade":
        if not state["gates_passed"] or state["dirty_since_last_gate"]:
            gate_res = run_all_verification_gates(run_playwright=bool(state.get("run_playwright", True)))
            if gate_res["ok"]:
                state["gates_passed"] = True
                state["dirty_since_last_gate"] = False
            else:
                return {"ok": False, "error": "Cannot finish until run_all_gates passes on the final tree.", "gate": gate_res}
        state["finish_payload"] = {
            "commit_subject": str(args.get("commit_subject") or "").strip()[:72].rstrip("."),
            "result_line": str(args.get("result_line") or "").strip(),
            "tests_summary": str(args.get("tests_summary") or "11 CI gates passed").strip(),
        }
        return {"ok": True, "status": "approved_for_publish"}

    return {"ok": False, "error": f"Unknown tool: {tool}"}


def _extract_def_block(path: pathlib.Path, func_hint: str) -> str:
    """Extract a specific `def build_tool_...` block from pages_studio.py cleanly."""
    if not path.exists():
        return ""
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    tokens = [t for t in re.split(r"[^a-z0-9]+", func_hint.lower()) if len(t) >= 3]
    best_idx = -1
    best_score = 0
    for i, ln in enumerate(lines):
        if ln.startswith("def build_tool_"):
            low = ln.lower()
            sc = sum(1 for t in tokens if t in low)
            if sc > best_score:
                best_score = sc
                best_idx = i
    if best_idx < 0:
        return ""
    end_idx = len(lines)
    for j in range(best_idx + 1, len(lines)):
        if lines[j].startswith("def "):
            end_idx = j
            break
    snippet = "\n".join(f"{k + 1}: {lines[k]}" for k in range(best_idx, min(end_idx, best_idx + 160)))
    return snippet[:6000]


def _preload_item_context(item: dict[str, Any]) -> str:
    """Deterministically gather existing files relevant to the backlog item so Turn 1 starts coding."""
    desc = str(item.get("description") or "")
    parts: list[str] = []

    # Find matching workbench JS & Python test by keyword overlap
    raw_words = [w for w in re.split(r"[^a-z0-9]+", desc.lower()) if len(w) >= 4 and w not in ("with", "from", "into", "move", "tool", "tools", "workbench", "reference", "builder", "solver", "html", "site")]
    def _best_match(directory: pathlib.Path, glob_pat: str) -> pathlib.Path | None:
        best_p: pathlib.Path | None = None
        best_sc = 0
        for p in sorted(directory.glob(glob_pat)):
            stem = p.stem.lower()
            sc = sum(1 for w in raw_words if w in stem)
            if sc > best_sc:
                best_sc = sc
                best_p = p
        return best_p if best_sc >= 1 else None

    js_match = _best_match(ROOT / "assets" / "v3", "tool-*.js")
    test_match = _best_match(ROOT / "tests" / "workbench", "test_*.py")
    studio_block = _extract_def_block(ROOT / "tools" / "site_pkg" / "pages_studio.py", desc)

    if studio_block:
        parts.append(f"=== Existing builder in tools/site_pkg/pages_studio.py ===\n{studio_block}")
    if js_match and js_match.exists():
        js_lines = js_match.read_text(encoding="utf-8", errors="replace").splitlines()
        js_numbered = "\n".join(f"{i}: {ln}" for i, ln in enumerate(js_lines, start=1))
        parts.append(f"=== Existing JS: {js_match.relative_to(ROOT).as_posix()} ({len(js_lines)} lines) ===\n{js_numbered[:28000]}")
    if test_match and test_match.exists():
        t_lines = test_match.read_text(encoding="utf-8", errors="replace").splitlines()
        t_numbered = "\n".join(f"{i}: {ln}" for i, ln in enumerate(t_lines, start=1))
        parts.append(f"=== Existing Test: {test_match.relative_to(ROOT).as_posix()} ({len(t_lines)} lines) ===\n{t_numbered[:10000]}")

    build_py = (ROOT / "tools" / "build.py").read_text(encoding="utf-8", errors="replace")
    parts.append(f"=== tools/build.py ===\n{build_py[:4200]}")

    ref_tool = ROOT / "tools" / "site_pkg" / "tools" / "two_phase_chf.py"
    if ref_tool.exists():
        ref_txt = ref_tool.read_text(encoding="utf-8", errors="replace")
        parts.append(f"=== Reference modular builder pattern (tools/site_pkg/tools/two_phase_chf.py) ===\n{ref_txt[:3600]}")

    # For brand-new workbench tools (e.g. #60, #62, #64, #66), preload the workbench.html catalog tail so the new tool gets a card
    if "at `workbench/" in desc or "at workbench/" in desc:
        studio_p = ROOT / "tools" / "site_pkg" / "pages_studio.py"
        if studio_p.exists():
            s_lines = studio_p.read_text(encoding="utf-8", errors="replace").splitlines()
            for idx, ln in enumerate(s_lines):
                if "workbench/two-phase-chf.html" in ln:
                    lo = max(0, idx - 6)
                    hi = min(len(s_lines), idx + 22)
                    wb_snip = "\n".join(f"{k + 1}: {s_lines[k]}" for k in range(lo, hi))
                    parts.append(f"=== workbench.html catalog cards (tools/site_pkg/pages_studio.py) — add new tool card here ===\n{wb_snip}")
                    break

    return "\n\n".join(parts)


def _trim_messages(messages: list[dict[str, Any]], max_keep: int = 56, max_total_chars: int = 92000) -> list[dict[str, Any]]:
    """Preserve Turn 0 context + all recent turns without inducing amnesia on earlier reads/writes."""
    if len(messages) > max_keep:
        head = [messages[0]]
        tail = messages[-(max_keep - 1):]
        while tail and tail[0].get("role") == "tool":
            tail = tail[1:]
        messages = head + tail

    # Compact ONLY old bulky read_file/grep_files tool outputs if total context grows huge
    total = sum(len(json.dumps(m, default=str)) for m in messages)
    if total <= max_total_chars:
        return messages
    compacted = list(messages)
    for i in range(1, max(1, len(compacted) - 10)):
        m = compacted[i]
        if m.get("role") == "tool" and m.get("name") in ("read_file", "grep_files", "list_files"):
            res = m.get("result") or {}
            if isinstance(res, dict) and len(json.dumps(res, default=str)) > 800:
                compacted[i] = {
                    **m,
                    "result": {"ok": res.get("ok", True), "path": res.get("path", ""), "note": "Compacted earlier read to preserve memory budget."},
                }
                total = sum(len(json.dumps(x, default=str)) for x in compacted)
                if total <= max_total_chars:
                    break
    return compacted


def run_autonomous_upgrade(*, max_turns: int = 28, dry_run: bool = False, run_playwright: bool = True) -> dict[str, Any]:
    """Run the native function-calling ReAct coding engineer on the next unchecked backlog item."""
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

    prompt_spec = PROMPT_PATH.read_text(encoding="utf-8")[:4200] if PROMPT_PATH.exists() else ""
    banned_sample = ", ".join(verify_site_py.load_banned_terms()[:45])

    system_prompt = (
        "You are the Autonomous Site R&D Engineer for swapnilsingh.co.in (thecosmologicalphysicist).\n"
        "Implement ONLY the single assigned backlog item using the provided function tools.\n"
        "Workflow for fast, clean completion (aim to finish in 6-12 turns):\n"
        "1. Existing target files are preloaded in Turn 0. For EXISTING files >150 lines (like assets/v3/tool-*.js or pages_studio.py), ALWAYS use edit_file with focused replacements instead of rewriting the entire file with write_file (rewriting 20KB files risks output truncation).\n"
        "2. Create new modular builder tools/site_pkg/tools/<tool>.py with write_file, wire it in tools/build.py (and if adding a brand-new workbench/*.html tool, add both a card in build_workbench() inside tools/site_pkg/pages_studio.py AND its entry in _SEARCH_ITEMS inside tools/site_pkg/common.py so every page and console count stays 100% identical; or remove the old builder from pages_studio.py if migrating an existing one), upgrade/create assets/v3/tool-<name>.js, and update/create tests/workbench/test_<tool>.py.\n"
        "3. Run run_python_tests on your specific test file and run_fast_site_check to fix any math or style violations rapidly.\n"
        "4. Once those pass, run run_all_gates (full 11-gate check) and call finish_upgrade. Do NOT edit tools/automation-backlog.md or tools/autopilot-log.md yourself — finish_upgrade ticks the backlog and writes the log automatically.\n"
        "Hard rules:\n"
        f"- Zero banned words ({banned_sample}, ...), zero 'audit'/'honest', zero exclamation marks, zero emoji, zero ALL-CAPS words >=5 letters outside real acronyms, zero 'openai'/'chatgpt'/'generated by AI'.\n"
        "- Sentence-case headings <=8 words, mandatory 'Assumptions and limits' paragraph, every <a/button> inside .actions has class='btn' or 'btn btn-primary', every <canvas> has aria-label or aria-hidden='true'.\n\n"
        f"Reference specification:\n{prompt_spec}"
    )

    preloaded = _preload_item_context(item)
    messages: list[dict[str, Any]] = [
        {
            "role": "user",
            "content": (
                f"Assigned single backlog item ({item['section']}):\n"
                f"**{item['item_id']}** {item['description']}\n\n"
                "All relevant existing files have ALREADY been preloaded below so you do NOT need to spend turns re-reading them. "
                "Start implementing immediately on Turn 1 using write_file / edit_file, then run run_python_tests, run_fast_site_check, run_all_gates, and finish_upgrade.\n\n"
                f"{preloaded}"
            ),
        }
    ]

    state: dict[str, Any] = {
        "dirty_since_last_gate": True,
        "gates_passed": False,
        "touched_files": set(),
        "seen_reads": set(),
        "run_playwright": run_playwright,
        "finish_payload": None,
    }
    trace: list[str] = []

    _log_progress(f"Starting Autonomous Site R&D Engineer on {item['item_id']} (max_turns={max_turns}, preloaded={len(preloaded)} chars)")

    transient_retries = 0
    turn = 1
    while turn <= max_turns:
        res = periastra_llm.call_llm_with_tools(
            ops_dir=ROOT / "ops",
            agent_id="site-rd-engineer",
            system_prompt=system_prompt,
            messages=_trim_messages(messages, max_keep=56),
            tool_schemas=ENGINEER_TOOL_SCHEMAS,
            max_tokens=8192,
            tier="reasoning",
        )
        if not res:
            transient_retries += 1
            line = f"Turn {turn}: transient rate-limit/empty LLM response (retry {transient_retries}/8, sleeping 4s)"
            trace.append(line)
            _log_progress(line)
            if transient_retries <= 8:
                time.sleep(4.0)
                continue
            turn += 1
            messages.append({"role": "user", "content": "Previous LLM call failed transiently. Continue with your next tool call."})
            continue
        transient_retries = 0

        prov = res.get("provider", "?")
        model = res.get("model", "?")
        lat_s = float(res.get("latency_ms", 0)) / 1000.0
        tcs = res.get("tool_calls") or []
        txt = str(res.get("text") or "").strip()

        messages.append({"role": "assistant", "content": txt, "tool_calls": tcs})

        if not tcs:
            line = f"Turn {turn} ({prov}/{model}, {lat_s:.1f}s): text-only reply ({len(txt)} chars), nudging tool use"
            trace.append(line)
            _log_progress(line)
            messages.append({
                "role": "user",
                "content": "You did not call any tool. Call your next tool (or run_all_gates and finish_upgrade if complete).",
            })
            turn += 1
            continue

        for tc in tcs:
            tname = str(tc.get("name") or "")
            targs = tc.get("args") if isinstance(tc.get("args"), dict) else {}
            tid = str(tc.get("id") or f"call_{turn}_{tname}")
            if targs.get("_parse_error"):
                obs = {"ok": False, "error": str(targs["_parse_error"])}
            else:
                # Prevent infinite re-read loops on already-read slices
                read_sig = None
                if tname == "read_file":
                    read_sig = (str(targs.get("path") or ""), int(targs.get("start_line") or 1), int(targs.get("end_line") or 0))
                if read_sig and read_sig in state["seen_reads"]:
                    obs = {
                        "ok": False,
                        "error": f"Already read {read_sig[0]} lines {read_sig[1]}-{read_sig[2]} earlier. Stop re-reading and call write_file / edit_file / run_python_tests now.",
                    }
                else:
                    if read_sig:
                        state["seen_reads"].add(read_sig)
                    try:
                        obs = _dispatch_engineer_tool(tname, targs, state)
                    except PermissionError as exc:
                        obs = {"ok": False, "error": f"SECURITY_BLOCK: {exc}"}
                    except Exception as exc:
                        obs = {"ok": False, "error": f"{type(exc).__name__}: {exc}"}

            arg_hint = str(targs.get("path") or targs.get("test_path") or targs.get("directory") or targs.get("pattern") or "")[:60]
            byte_note = f" ({obs['bytes']} B)" if (obs.get("ok") and "bytes" in obs) else ""
            if obs.get("ok"):
                status_tag = f"ok{byte_note}"
            else:
                fail_detail = str(obs.get("error") or "").strip()
                if not fail_detail and isinstance(obs.get("gates"), list):
                    bad_gates = [f"{g.get('gate')}:{str(g.get('output') or '')[:60]}" for g in obs["gates"] if not g.get("ok")]
                    fail_detail = "; ".join(bad_gates)
                status_tag = f"FAIL:{fail_detail[:140]}"
            line = f"Turn {turn} ({prov}/{model}, {lat_s:.1f}s): {tname}({arg_hint}) -> {status_tag}"
            trace.append(line)
            _log_progress(line)

            messages.append({
                "role": "tool",
                "tool_call_id": tid,
                "name": tname,
                "result": obs,
            })

            if state.get("finish_payload"):
                fp = state["finish_payload"]
                commit_subject = fp["commit_subject"] or f"Implement {item['item_id']} physics workbench upgrade"
                result_line = fp["result_line"] or f"Completed {item['item_id']} and verified all 11 site gates."
                tests_summary = fp["tests_summary"] or "11 CI gates passed"

                # Preserve exact workbench module provenance in AUTOPILOT_LOG.md for downstream brand-post URL resolution
                if "workbench/" not in result_line and "tools/site_pkg/tools/" not in result_line:
                    tool_hint = next(
                        (p for p in sorted(state["touched_files"]) if p.startswith("tools/site_pkg/tools/") and p.endswith(".py")),
                        "",
                    )
                    if not tool_hint:
                        m_hint = re.search(r"tools/site_pkg/tools/[a-z0-9_]+\.py", item.get("description") or "")
                        if m_hint:
                            tool_hint = m_hint.group(0)
                    if tool_hint:
                        result_line = f"{result_line.rstrip('.')} ({tool_hint})."

                mark_backlog_done(item, result_line)
                append_autopilot_log(item["item_id"], "shipped", tests_summary, result_line)

                final_check = run_all_verification_gates(run_playwright=False)
                if not final_check["ok"]:
                    return {
                        "ok": False,
                        "status": "post_backlog_gate_failed",
                        "item": item,
                        "turns": turn,
                        "gate": final_check,
                        "trace": trace[-25:],
                    }

                return {
                    "ok": True,
                    "status": "shipped",
                    "item": item,
                    "turns": turn,
                    "commit_subject": commit_subject,
                    "result_line": result_line,
                    "touched_files": sorted(state["touched_files"]),
                    "trace": trace[-25:],
                }

        if turn in (5, 10) and not state["touched_files"]:
            messages.append({
                "role": "user",
                "content": "You have not written any file yet. Do NOT read more files. Immediately call write_file / edit_file / replace_lines on this turn to start implementing the backlog item.",
            })
        turn += 1

    return {
        "ok": False,
        "status": "max_turns_exhausted",
        "item": item,
        "turns": max_turns,
        "touched_files": sorted(state["touched_files"]),
        "trace": trace[-25:],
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
        "tool_schemas_count": len(ENGINEER_TOOL_SCHEMAS),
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
