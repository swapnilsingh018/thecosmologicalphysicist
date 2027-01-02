#!/usr/bin/env python3
"""
Export a self-contained, 100% private GitHub Actions Cloud Ops repository into
`.gitignore`-d `ops/periastra-cloud-ops/` (so ZERO private leads, CRM state, or
workflow logs ever appear in the public `thecosmologicalphysicist` repository).

Usage:
  python tools/export_cloud_repo.py
"""

from __future__ import annotations

import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]

TOOL_FILES = (
    "ops_workflow.py",
    "ops_sync.py",
    "periastra_agents.py",
    "periastra_ceo_desk.py",
    "periastra_cloud_agents.py",
    "periastra_cloud_runner.py",
    "periastra_dashboard.py",
    "periastra_digest.py",
    "periastra_engines.py",
    "periastra_finance.py",
    "periastra_gmail.py",
    "periastra_knowledge.py",
    "periastra_llm.py",
    "periastra_memory.py",
    "periastra_notify.py",
    "periastra_os.py",
    "periastra_proposals.py",
    "periastra_radars.py",
    "periastra_workforce.py",
    "rlvr_llm_bench.py",
    "style_banned.txt",
    "autopilot-log.md",
)

ENGINE_PACKAGE_DIRS = (
    "periastra-rlvr",
    "periastra-guard",
    "periastra-coolops",
    "periastra-adjoint-cht",
)

WORKFLOW_YML = """name: Periastra 24x7 Cloud 6-Agent Pipeline

on:
  schedule:
    # Off-minute crons (08:13, 13:13, 18:13 UTC = ~09:13, 14:13, 19:13 CET) avoid GitHub :00 peak drops
    - cron: '13 8,13,18 * * *'
  workflow_dispatch:
    inputs:
      wave:
        description: 'Radar wave to run (auto, 1, 2, 3, or all)'
        required: false
        default: 'auto'
        type: choice
        options:
          - auto
          - '1'
          - '2'
          - '3'
          - all
      top_n:
        description: 'Top leads for deep technical teardown & PoV SOW'
        required: false
        default: '2'
        type: string

permissions:
  contents: write

concurrency:
  group: periastra-cloud-ops
  cancel-in-progress: false

jobs:
  run-six-agents:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - name: Checkout Private Cloud Ops Repo
        uses: actions/checkout@v5

      - name: Set up Python 3.12
        uses: actions/setup-python@v6
        with:
          python-version: '3.12'
          cache: 'pip'

      - name: Install Cloud Agent Dependencies
        run: pip install -r requirements.txt

      - name: Run 6 Real Multi-Step Autonomous Agents & Deliver Brief
        env:
          PYTHONUTF8: '1'
          GEMINI_API_KEY: ${{ secrets.GEMINI_API_KEY }}
          GROQ_API_KEY: ${{ secrets.GROQ_API_KEY }}
          OPENROUTER_API_KEY: ${{ secrets.OPENROUTER_API_KEY }}
          TELEGRAM_BOT_TOKEN: ${{ secrets.TELEGRAM_BOT_TOKEN }}
          TELEGRAM_CHAT_ID: ${{ secrets.TELEGRAM_CHAT_ID }}
          RESEND_API_KEY: ${{ secrets.RESEND_API_KEY }}
          NOTIFY_TO_EMAIL: ${{ secrets.NOTIFY_TO_EMAIL }}
          RESEND_FROM_EMAIL: ${{ secrets.RESEND_FROM_EMAIL }}
          DISCORD_WEBHOOK_URL: ${{ secrets.DISCORD_WEBHOOK_URL }}
          GMAIL_CLIENT_ID: ${{ secrets.GMAIL_CLIENT_ID }}
          GMAIL_CLIENT_SECRET: ${{ secrets.GMAIL_CLIENT_SECRET }}
          GMAIL_REFRESH_TOKEN: ${{ secrets.GMAIL_REFRESH_TOKEN }}
          HUNTER_API_KEY: ${{ secrets.HUNTER_API_KEY }}
          CALCOM_URL: ${{ secrets.CALCOM_URL }}
        run: |
          WAVE="${{ github.event.inputs.wave || 'auto' }}"
          TOPN="${{ github.event.inputs.top_n || '2' }}"
          python tools/periastra_cloud_runner.py --wave "$WAVE" --top-n "$TOPN"

      - name: Persist Private CRM State & Generated Briefs
        run: |
          git config user.name "Periastra Cloud Agents"
          git config user.email "periastra-cloud@users.noreply.github.com"
          git add ops/pipeline.db ops/autonomous_runs.db ops/contact_meta.json ops/hours.json ops/digests ops/dossiers ops/sows ops/applications ops/brand_queue ops/finance ops/delivery ops/demos ops/benchmarks ops/agent_log_*.jsonl || true
          if ! git diff --cached --quiet; then
            git commit -m "chore(cloud): 6-agent dispatch $(date -u +%Y-%m-%dT%H:%M:%SZ) [skip ci]"
            git push
          fi
"""

REQUIREMENTS_TXT = """langgraph>=0.2.0
requests>=2.31.0
beautifulsoup4>=4.12.0
lxml>=5.0.0
ddgs>=7.0.0
dnspython>=2.6.0
"""

GITIGNORE_TXT = """__pycache__/
*.pyc
.env
.env.*
ops/secrets.json
ops/llm_cache/
ops/cache/
ops/dashboard.html
ops/os_state.json
ops/*.db-wal
ops/*.db-shm
"""

README_MD = """# Periastra Private Cloud Ops (Path A — Laptop OFF 24/7, $0/month)

This **private** repository runs your **6 Real Multi-Step Autonomous Tool-Calling Agents** automatically on GitHub Actions at `09:00`, `14:00`, and `19:00 CET` while your laptop is completely shut down.

## The 6 Real Autonomous Agents (4-Track, Two-Tier Free LLM Routing)
1. **P0 Warm-Deal Closer & Active-Client Guard** *(Runs FIRST)* — Triages live warm replies (`Proxima Fusion`, `CFS`, `Greenjets`, `Singularity INC`) and overdue follow-ups, staging sharp replies with Florence Tue/Thu `14:00-18:00 CET` call slots.
2. **4-Track Precision Lead Hunter & Decision-Maker Finder** — Scans high-budget contracts (`>=$750 / >=$50/hr`), 27+ deep-tech ATS boards (`PoV Wedge Signals`), target startup engineering releases, and strictly physics-gated EU boards; permanently tombstones noise and hunts real CTO/VP Engineering emails with DNS MX checks.
3. **Physics Teardown & Live 4-Engine Proof-Runner** *(Reasoning Tier)* — Researches top 3 prospects' stack, directly executes your matching zero-dependency float64 engine (`periastra-rlvr`, `periastra-guard`, `periastra-coolops`, or `periastra-adjoint-cht`) for a fresh SHA-256 receipt, and saves custom teardowns (`ops/dossiers/teardown_*.md`).
4. **Bespoke PoV SOW Architect & Adversarial Peer Critic** *(Reasoning Tier)* — Generates custom 1-Page Paid PoV SOWs (`ops/sows/`) and 90-135w peer-to-peer notes (2-week PoV or `<=18h/wk` specialist wedge — never 40h/wk W-2 job applications), audited for zero cross-contamination, zero 404s, CoolOps honesty, and `>=8/10` specificity. Never auto-sends.
5. **Code-Backed Technical Authority Writer** *(Reasoning Tier)* — Turns recently shipped verified workbench solvers & Periastra packages into calm, equation-backed LinkedIn/X drafts (`ops/brand_queue/`).
6. **CFO, Cash-Flow & Florence 20h/wk Visa Guard** — Audits real confirmed payouts, pending contracts, PayPal fee leaks vs Wise/SEPA, Italy EUR 85k Forfettario headroom, and 20h/wk student permit hours (`ops/finance/latest_cfo_brief.md`).

## 3-Minute Cloud Setup ($0/month, Zero Google App Password)

### Step 1: Create a **PRIVATE** GitHub repo named `periastra-cloud-ops`
Go to https://github.com/new → Name: `periastra-cloud-ops` → select **Private** → Create repository (empty, no README).

### Step 2: Push this folder from PowerShell
```powershell
Set-Location "C:\\Users\\swapn\\.gemini\\antigravity\\scratch\\Periastra Labs\\00-company-hq\\website\\thecosmologicalphysicist\\ops\\periastra-cloud-ops"
git init -b main
git add .
git commit -m "Initial Periastra Path A 24x7 Cloud 6-Agent Ops"
git remote add origin https://github.com/swapnilsingh018/periastra-cloud-ops.git
git push -u origin main
```

### Step 3: Add Encrypted Secrets in GitHub (`Settings -> Secrets and variables -> Actions`)
Add your existing free LLM keys (at least one, ideally all 3 for automatic failover):
- `GEMINI_API_KEY`
- `GROQ_API_KEY`
- `OPENROUTER_API_KEY`

Add **one or both** zero-App-Password notification channels so dispatches hit your phone/inbox while your laptop is OFF:
- **Telegram (Recommended — 100% Free, 60-sec setup):**
  1. Message `@BotFather` on Telegram → `/newbot` → copy `TELEGRAM_BOT_TOKEN`.
  2. Message `@userinfobot` → copy your numeric `TELEGRAM_CHAT_ID`.
  3. Add both as GitHub Secrets.
- **Resend Email API (Free 3,000 emails/mo — Zero Google App Password):**
  1. Sign up free at https://resend.com → create API key → add `RESEND_API_KEY`.
  2. Add `NOTIFY_TO_EMAIL` = `swapnilsingh.ph@gmail.com`.
- *(Optional)* `DISCORD_WEBHOOK_URL` for Discord alerts, or `GMAIL_CLIENT_ID` + `GMAIL_CLIENT_SECRET` + `GMAIL_REFRESH_TOKEN` for cloud OAuth2 Gmail inbox sync & Draft staging.

### Step 4: Test Immediately From Your Phone or Browser
Open your private repo on GitHub → **Actions** → **Periastra 24x7 Cloud 6-Agent Pipeline** → **Run workflow**.
You can now shut down your laptop completely — dispatches run at 09:00, 14:00, and 19:00 CET every day for $0/month.
"""


def export_private_cloud_repo(ops_dir: pathlib.Path | None = None, target_dir: pathlib.Path | None = None) -> dict[str, object]:
    src_ops = ops_dir or (ROOT / "ops")
    out = target_dir or (src_ops / "periastra-cloud-ops")
    out.mkdir(parents=True, exist_ok=True)

    # 1. Workflow + config files
    wf_dir = out / ".github" / "workflows"
    wf_dir.mkdir(parents=True, exist_ok=True)
    (wf_dir / "periastra-cloud-agents.yml").write_text(WORKFLOW_YML, encoding="utf-8")
    (out / "requirements.txt").write_text(REQUIREMENTS_TXT, encoding="utf-8")
    (out / ".gitignore").write_text(GITIGNORE_TXT, encoding="utf-8")
    (out / "README.md").write_text(README_MD, encoding="utf-8")

    # 2. Copy required tools/
    t_out = out / "tools"
    t_out.mkdir(parents=True, exist_ok=True)
    copied_tools = 0
    for fn in TOOL_FILES:
        src = ROOT / "tools" / fn
        if src.exists():
            shutil.copy2(src, t_out / fn)
            copied_tools += 1

    # 2b. Copy the 4 zero-dependency Periastra physics engines so GitHub Actions executes real live float64 micro-proofs
    copied_engines: list[str] = []
    ignore_patterns = shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache", "dist", "build", "*.egg-info", ".git")
    for pkg_dir in ENGINE_PACKAGE_DIRS:
        src_pkg = ROOT / pkg_dir
        if src_pkg.exists() and src_pkg.is_dir():
            dst_pkg = out / pkg_dir
            if dst_pkg.exists():
                shutil.rmtree(dst_pkg)
            shutil.copytree(src_pkg, dst_pkg, ignore=ignore_patterns)
            copied_engines.append(pkg_dir)

    # 3. Copy content/*.json, ops/skilltree/knowledge/*.md, and assets/v3/skilltree-os.{css,js}
    c_src = ROOT / "content"
    if c_src.exists():
        c_out = out / "content"
        c_out.mkdir(parents=True, exist_ok=True)
        for jf in c_src.glob("*.json"):
            shutil.copy2(jf, c_out / jf.name)
    kb_src = src_ops / "skilltree" / "knowledge"
    if kb_src.exists():
        kb_out = out / "ops" / "skilltree" / "knowledge"
        kb_out.mkdir(parents=True, exist_ok=True)
        for mf in kb_src.glob("*.md"):
            shutil.copy2(mf, kb_out / mf.name)
    a_out = out / "assets" / "v3"
    a_out.mkdir(parents=True, exist_ok=True)
    for fn in ("skilltree-os.css", "skilltree-os.js"):
        src_a = ROOT / "assets" / "v3" / fn
        if src_a.exists():
            shutil.copy2(src_a, a_out / fn)

    # 4. Seed current non-secret ops state (NEVER copy ops/secrets.json!)
    o_out = out / "ops"
    o_out.mkdir(parents=True, exist_ok=True)
    for fn in ("pipeline.db", "autonomous_runs.db", "contact_meta.json", "hours.json"):
        src_f = src_ops / fn
        if src_f.exists():
            shutil.copy2(src_f, o_out / fn)
    for sub in ("digests", "dossiers", "sows", "applications", "brand_queue", "finance", "delivery", "demos", "benchmarks", "legal"):
        (o_out / sub).mkdir(parents=True, exist_ok=True)
    legal_src = src_ops / "legal"
    if legal_src.exists():
        for lf in legal_src.glob("*.md"):
            shutil.copy2(lf, o_out / "legal" / lf.name)
    # Guarantee secrets.json is never present inside exported repo
    sec_leak = o_out / "secrets.json"
    if sec_leak.exists():
        sec_leak.unlink()

    return {
        "ok": True,
        "target_dir": str(out),
        "copied_tools": copied_tools,
        "copied_engines": copied_engines,
        "workflow_file": str(wf_dir / "periastra-cloud-agents.yml"),
        "secrets_excluded": not sec_leak.exists(),
    }


def main() -> int:
    import json

    print(json.dumps(export_private_cloud_repo(), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
