#!/usr/bin/env bash
# Dual-machine (macOS / Linux) safe sync, verification & deploy helper for swapnilsingh.co.in
# Usage:
#   ./tools/mac_sync.sh --pull                     # Pull latest main (Windows + cloud automation) safely
#   ./tools/mac_sync.sh --check                    # Rebuild + run full Python, Node, Vitest, Astro checks
#   ./tools/mac_sync.sh "Update CoolOps specs"     # Rebuild, verify, rebase onto origin/main, commit & push
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

MODE="deploy"
COMMIT_MSG=""

case "${1:-}" in
  --pull)
    MODE="pull"
    ;;
  --check)
    MODE="check"
    ;;
  -h|--help|"")
    echo "Usage:"
    echo "  ./tools/mac_sync.sh --pull                 # Fetch & rebase cleanly onto origin/main"
    echo "  ./tools/mac_sync.sh --check                # Rebuild & run full local verification suite"
    echo "  ./tools/mac_sync.sh \"Your commit message\"  # Verify, rebase, commit & push to main (auto-deploys)"
    exit 0
    ;;
  *)
    COMMIT_MSG="$1"
    ;;
esac

BRANCH="$(git rev-parse --abbrev-ref HEAD)"
if [ "$BRANCH" != "main" ]; then
  echo "Error: current branch is '$BRANCH' (expected 'main'). Switch with: git checkout main"
  exit 1
fi

pull_latest() {
  echo "[1/3] Fetching origin/main..."
  git fetch origin main
  local old_lock_sha=""
  if [ -f web/package-lock.json ]; then
    old_lock_sha="$(shasum -a 256 web/package-lock.json | awk '{print $1}')"
  fi
  echo "[2/3] Rebasing cleanly onto origin/main (autostash enabled)..."
  git pull --rebase --autostash origin main
  local new_lock_sha=""
  if [ -f web/package-lock.json ]; then
    new_lock_sha="$(shasum -a 256 web/package-lock.json | awk '{print $1}')"
  fi
  if [ ! -d web/node_modules ] || [ "$old_lock_sha" != "$new_lock_sha" ]; then
    echo "[3/3] Syncing web/node_modules via npm ci..."
    (cd web && npm ci)
  else
    echo "[3/3] web/node_modules already up to date."
  fi
}

run_checks() {
  echo "[check 1/4] Rebuilding static pages from content/..."
  python3 tools/build.py
  echo "[check 2/4] Checking links, metadata, and Python parity..."
  node tools/check-site.mjs
  python3 tools/verify_site_py.py
  echo "[check 3/4] Running Astro 7 + React 19 Vitest, TypeScript check, and Cloudflare Workers build..."
  if [ ! -d web/node_modules ]; then
    (cd web && npm ci)
  fi
  (cd web && npm run test && npm run check && npm run build)
  echo "[check 4/4] All checks passed cleanly."
}

if [ "$MODE" = "pull" ]; then
  pull_latest
  git status -sb
  exit 0
fi

if [ "$MODE" = "check" ]; then
  run_checks
  exit 0
fi

# Full safe deploy flow (macOS -> GitHub -> Cloudflare Workers + GitHub Pages)
pull_latest
run_checks

# Guard against accidentally staging private secrets
if git status --porcelain | grep -Eq '(^| )(ops/secrets\.json|content/private/|\.env)'; then
  echo "ERROR: Private or secret file detected in git status. Aborting push."
  exit 1
fi

git add -A
if git diff --cached --quiet; then
  echo "Working tree has no new changes to commit."
  git status -sb
  exit 0
fi

git commit -m "$COMMIT_MSG"
echo "Pushing to origin/main (triggers GitHub Pages + Cloudflare Workers deploy)..."
git push origin main
echo "Done. Track live CI at: https://github.com/swapnilsingh018/thecosmologicalphysicist/actions"
