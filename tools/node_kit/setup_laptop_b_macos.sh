#!/usr/bin/env bash
# One-shot setup for Laptop B (macOS — Heavy Compute, Solvers & Hourly Website Autopilot)
# Usage:
#   bash setup_laptop_b_macos.sh [PRIVATE_OPS_REPO_URL]
set -euo pipefail

DEV_DIR="${HOME}/dev"
REPO_DIR="${DEV_DIR}/thecosmologicalphysicist"
PUBLIC_REPO="https://github.com/swapnilsingh018/thecosmologicalphysicist.git"
PRIVATE_OPS_URL="${1:-}"

echo "=== Periastra SkillTree OS — Laptop B (macOS Compute Node) Setup ==="
mkdir -p "${DEV_DIR}"

if [ -d "${REPO_DIR}/.git" ]; then
  echo "[1/5] Updating existing clone at ${REPO_DIR}..."
  git -C "${REPO_DIR}" pull --ff-only origin main
else
  echo "[1/5] Cloning public repository outside iCloud/OneDrive -> ${REPO_DIR}..."
  git clone "${PUBLIC_REPO}" "${REPO_DIR}"
fi

cd "${REPO_DIR}"

if [ -n "${PRIVATE_OPS_URL}" ]; then
  if [ -d "${REPO_DIR}/ops/.git" ]; then
    echo "[2/5] Updating private periastra-ops repo in ops/..."
    git -C "${REPO_DIR}/ops" pull --rebase origin main || true
  else
    echo "[2/5] Cloning private periastra-ops repo into ops/..."
    git clone "${PRIVATE_OPS_URL}" "${REPO_DIR}/ops"
  fi
else
  echo "[2/5] No private ops repo URL passed; bootstrapping local ops/ SkillTree..."
  python3 tools/periastra_os.py bootstrap
fi

echo "[3/5] Checking runtimes (Python, Node, Git)..."
python3 --version
command -v node >/dev/null && node --version || echo "Note: install Node 20+ via Homebrew (brew install node) for check-site.mjs"
git --version

echo "[4/5] Running full verification suite on macOS..."
python3 tools/verify_site_py.py
PYTHONPATH=periastra-guard       python3 -m unittest discover -s periastra-guard/tests
PYTHONPATH=periastra-rlvr        python3 -m unittest discover -s periastra-rlvr/tests
PYTHONPATH=periastra-coolops     python3 -m unittest discover -s periastra-coolops/tests
PYTHONPATH=periastra-adjoint-cht python3 -m unittest discover -s periastra-adjoint-cht/tests
python3 -m unittest discover -s tests/workbench
python3 -m unittest tests/test_ops_workflow.py tests/test_periastra_os.py

echo "[5/5] Laptop B (macOS) verified."
echo ""
echo "Next 3 steps to link Laptop B to Laptop A (Windows):"
echo "  1. Enable macOS Remote Login: System Settings -> General -> Sharing -> Remote Login (ON)."
echo "  2. Install Tailscale on both laptops (https://tailscale.com) and note Laptop B's Tailscale hostname (e.g. macbook-compute)."
echo "  3. In Antigravity on macOS, open ${REPO_DIR}, enable 'Periastra Website Autopilot', and pause it on Laptop A so only macOS commits hourly."
