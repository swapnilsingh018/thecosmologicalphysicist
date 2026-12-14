#!/usr/bin/env python3
"""Cross-laptop sync utility for Laptop A (Windows) and Laptop B (macOS).

Safely synchronizes:
1. Public repo `thecosmologicalphysicist` (fast-forward pull only when clean).
2. Private repo `ops/` (`periastra-ops`) storing `skilltree/`, `hours.json`,
   per-node `agent_log_<node>.jsonl`, `brand_queue/`, `applications/`, `cv/`,
   `dossiers/`, and `sows/` — while ignoring binary SQLite `pipeline.db` and
   generated `dashboard.html` / `os_state.json` to guarantee zero merge conflicts.
"""
from __future__ import annotations

import argparse
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
OPS_DIR = ROOT / "ops"
OPS_GITIGNORE = """# Rebuilt locally on each machine; never sync binary SQLite via Git
pipeline.db
pipeline.db-shm
pipeline.db-wal
os_state.json
dashboard.html
.DS_Store
__pycache__/
"""


def _run(cmd: list[str], cwd: pathlib.Path, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=str(cwd), text=True, capture_output=True, check=check)


def init_private_ops_repo(remote_url: str | None = None) -> None:
    OPS_DIR.mkdir(parents=True, exist_ok=True)
    gi = OPS_DIR / ".gitignore"
    if not gi.exists():
        gi.write_text(OPS_GITIGNORE, encoding="utf-8")
    if not (OPS_DIR / ".git").exists():
        _run(["git", "init", "-b", "main"], cwd=OPS_DIR)
        print("Initialized local git repo in ops/.")
    if remote_url:
        remotes = _run(["git", "remote"], cwd=OPS_DIR).stdout.split()
        if "origin" in remotes:
            _run(["git", "remote", "set-url", "origin", remote_url], cwd=OPS_DIR)
        else:
            _run(["git", "remote", "add", "origin", remote_url], cwd=OPS_DIR)
        print(f"Configured ops/ origin -> {remote_url}")


def sync_all(push: bool = False) -> int:
    # 1. Pull public repo only if working tree is clean
    st = _run(["git", "status", "--porcelain"], cwd=ROOT).stdout.strip()
    if not st:
        pull = _run(["git", "pull", "--ff-only", "origin", "main"], cwd=ROOT, check=False)
        if pull.returncode == 0:
            print("Public repo synced:", pull.stdout.strip() or "already up to date")
        else:
            print("Public repo pull skipped:", pull.stderr.strip())
    else:
        print("Public repo has local changes; skipping pull to avoid touching working tree.")

    # 2. Sync private ops/ repo if initialized
    if not (OPS_DIR / ".git").exists():
        print("ops/ is not yet a git repo. Run: python tools/node_kit/sync_ops.py init --remote <PRIVATE_REPO_URL>")
        return 0

    node = "laptop-b-macos" if sys.platform == "darwin" else "laptop-a-win"
    _run(["git", "add", "-A"], cwd=OPS_DIR)
    ops_st = _run(["git", "status", "--porcelain"], cwd=OPS_DIR).stdout.strip()
    if ops_st:
        _run(["git", "commit", "-m", f"Sync ops state from {node}"], cwd=OPS_DIR)
        print(f"Committed local ops changes on {node}.")

    remotes = _run(["git", "remote"], cwd=OPS_DIR).stdout.split()
    if "origin" in remotes:
        pull_ops = _run(["git", "pull", "--rebase", "origin", "main"], cwd=OPS_DIR, check=False)
        if pull_ops.returncode != 0:
            print("ops/ pull notice:", pull_ops.stderr.strip())
        if push:
            push_ops = _run(["git", "push", "-u", "origin", "main"], cwd=OPS_DIR, check=False)
            if push_ops.returncode == 0:
                print("Pushed ops/ to private origin/main.")
            else:
                print("ops/ push failed:", push_ops.stderr.strip())
                return 1

    # 3. Rebuild local dashboard from merged per-node logs + workflows
    py = sys.executable
    _run([py, str(ROOT / "tools" / "periastra_os.py"), "build-dashboard"], cwd=ROOT)
    print("Rebuilt ops/dashboard.html with latest cross-laptop state.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Sync Periastra SkillTree OS between Laptop A (Windows) and Laptop B (macOS).")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init", help="Initialize private ops/ git repo and set its private GitHub remote.")
    p_init.add_argument("--remote", default=None, help="Private GitHub repo URL (e.g. git@github.com:swapnilsingh018/periastra-ops.git)")

    p_sync = sub.add_parser("sync", help="Pull public repo, commit/rebase private ops/, and rebuild dashboard.")
    p_sync.add_argument("--push", action="store_true", help="Push ops/ changes to private origin/main.")

    args = parser.parse_args(argv)
    if args.cmd == "init":
        init_private_ops_repo(args.remote)
        return 0
    if args.cmd == "sync":
        return sync_all(push=args.push)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
