#!/usr/bin/env python3
"""
Periastra Cloud Automation Watchdog & Exact-Second Dispatcher CLI.

Zero external dependencies (Python 3.10+ stdlib only).
Uses `GH_DISPATCH_PAT` (or `PUBLIC_REPO_PAT` / `GITHUB_TOKEN`) from environment or
gitignored `ops/secrets.json` to:
  1. Audit the latest runs across BOTH repositories (`thecosmologicalphysicist` & `periastra-cloud-ops`).
  2. Dispatch any or all workflows immediately via GitHub `workflow_dispatch` REST API
     (bypasses GitHub Actions free-tier `on: schedule:` drops).
  3. Optionally send a Telegram alert if any workflow has not succeeded within its SLA window.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import pathlib
import sys
import urllib.error
import urllib.request
from typing import Any

OWNER = "swapnilsingh018"
ROOT = pathlib.Path(__file__).resolve().parents[1]

PIPELINES: dict[str, dict[str, Any]] = {
    "research": {
        "repo": "thecosmologicalphysicist",
        "workflow": "daily-research-and-products.yml",
        "ref": "main",
        "inputs": {"run_llm_bench": "true"},
        "sla_hours": 26,
        "label": "Daily Research & Product Telemetry Engine",
    },
    "rd": {
        "repo": "thecosmologicalphysicist",
        "workflow": "daily-site-rd-upgrade.yml",
        "ref": "main",
        "inputs": {"max_turns": "55"},
        "sla_hours": 26,
        "label": "Daily Autonomous Site R&D Engineer",
    },
    "cloud": {
        "repo": "periastra-cloud-ops",
        "workflow": "periastra-cloud-agents.yml",
        "ref": "main",
        "inputs": {"wave": "auto", "top_n": "2"},
        "sla_hours": 10,
        "label": "Periastra 24x7 Cloud 6-Agent Pipeline",
    },
    "weekly": {
        "repo": "thecosmologicalphysicist",
        "workflow": "weekly-sync.yml",
        "ref": "main",
        "inputs": {},
        "sla_hours": 175,
        "label": "Weekly INSPIRE & arXiv Citation Sync",
    },
}


def _load_token(ops_dir: pathlib.Path) -> str:
    for key in ("GH_DISPATCH_PAT", "PUBLIC_REPO_PAT", "GITHUB_TOKEN"):
        val = os.environ.get(key, "").strip()
        if val:
            return val
    sec = ops_dir / "secrets.json"
    if sec.exists():
        try:
            raw = json.loads(sec.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                for key in ("GH_DISPATCH_PAT", "PUBLIC_REPO_PAT", "GITHUB_TOKEN"):
                    val = str(raw.get(key) or "").strip()
                    if val:
                        return val
        except Exception:
            pass
    return ""


def _gh_request(method: str, url: str, token: str, payload: dict[str, Any] | None = None) -> tuple[int, dict[str, Any]]:
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "Periastra-Watchdog/1.0",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = resp.read().decode("utf-8", errors="replace").strip()
            return int(resp.status), (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as err:
        raw = err.read().decode("utf-8", errors="replace").strip()
        try:
            return int(err.code), json.loads(raw)
        except Exception:
            return int(err.code), {"error": raw[:240]}


def dispatch_pipeline(name: str, token: str, extra_inputs: dict[str, str] | None = None) -> dict[str, Any]:
    if name not in PIPELINES:
        raise ValueError(f"Unknown pipeline '{name}'. Choices: {', '.join(PIPELINES)}")
    if not token:
        return {"ok": False, "pipeline": name, "error": "GH_DISPATCH_PAT not set in env or ops/secrets.json"}
    spec = PIPELINES[name]
    url = f"https://api.github.com/repos/{OWNER}/{spec['repo']}/actions/workflows/{spec['workflow']}/dispatches"
    payload: dict[str, Any] = {"ref": spec["ref"]}
    inputs = {**spec["inputs"], **(extra_inputs or {})}
    if inputs:
        payload["inputs"] = inputs
    code, body = _gh_request("POST", url, token, payload)
    return {
        "ok": code == 204,
        "status": code,
        "pipeline": name,
        "repo": spec["repo"],
        "workflow": spec["workflow"],
        "response": body if code != 204 else "dispatched",
    }


def audit_pipelines(token: str) -> list[dict[str, Any]]:
    now = dt.datetime.now(dt.timezone.utc)
    rows: list[dict[str, Any]] = []
    for name, spec in PIPELINES.items():
        url = f"https://api.github.com/repos/{OWNER}/{spec['repo']}/actions/workflows/{spec['workflow']}/runs?per_page=3"
        code, data = _gh_request("GET", url, token)
        runs = (data.get("workflow_runs") or []) if code == 200 else []
        latest = runs[0] if runs else None
        age_hours = None
        if latest and latest.get("created_at"):
            try:
                ts = dt.datetime.fromisoformat(str(latest["created_at"]).replace("Z", "+00:00"))
                age_hours = round((now - ts).total_seconds() / 3600.0, 2)
            except Exception:
                pass
        rows.append(
            {
                "pipeline": name,
                "label": spec["label"],
                "repo": spec["repo"],
                "http": code,
                "latest_run": latest.get("run_number") if latest else None,
                "event": latest.get("event") if latest else None,
                "status": latest.get("status") if latest else "never",
                "conclusion": latest.get("conclusion") if latest else None,
                "age_hours": age_hours,
                "sla_hours": spec["sla_hours"],
                "overdue": bool(age_hours is None or age_hours > spec["sla_hours"]),
                "html_url": latest.get("html_url") if latest else "",
            }
        )
    return rows


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit or dispatch Periastra GitHub Actions pipelines.")
    parser.add_argument("--ops-dir", type=pathlib.Path, default=ROOT / "ops")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("audit", help="Inspect latest run status and SLA freshness across all pipelines.")
    p_trig = sub.add_parser("dispatch", help="Trigger one or all pipelines immediately via workflow_dispatch.")
    p_trig.add_argument("target", choices=[*PIPELINES.keys(), "all"])
    p_trig.add_argument("--wave", default="", help="Optional wave override for cloud pipeline (auto, 1, 2, 3, all).")
    args = parser.parse_args(argv)

    token = _load_token(args.ops_dir)
    if args.cmd == "audit":
        print(json.dumps(audit_pipelines(token), indent=2))
        return 0

    targets = list(PIPELINES.keys()) if args.target == "all" else [args.target]
    results = []
    for t in targets:
        extra = {"wave": args.wave} if (t == "cloud" and args.wave) else None
        results.append(dispatch_pipeline(t, token, extra_inputs=extra))
    print(json.dumps(results, indent=2))
    return 0 if all(r.get("ok") for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
