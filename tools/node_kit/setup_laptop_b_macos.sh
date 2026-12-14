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
  if [ -z "$(git -C "${REPO_DIR}" status --porcelain)" ]; then
    git -C "${REPO_DIR}" pull --ff-only origin main
  else
    echo "  Note: local uncommitted changes present; skipping pull."
  fi
else
  echo "[1/5] Cloning public repository outside iCloud/OneDrive -> ${REPO_DIR}..."
  git clone "${PUBLIC_REPO}" "${REPO_DIR}"
fi

cd "${REPO_DIR}"

if [ -n "${PRIVATE_OPS_URL}" ]; then
  if [ -d "${REPO_DIR}/ops/.git" ]; then
    echo "[2/5] Updating private periastra-ops repo in ops/..."
    git -C "${REPO_DIR}/ops" pull --rebase origin main || echo "  Note: private ops pull skipped (check auth/remote)."
  else
    echo "[2/5] Attempting to clone private periastra-ops repo into ops/..."
    if ! git clone "${PRIVATE_OPS_URL}" "${REPO_DIR}/ops"; then
      echo "  Warning: could not clone ${PRIVATE_OPS_URL} (create the private repo on GitHub or authenticate gh/SSH first)."
      echo "  Falling back cleanly to local bootstrap in ops/..."
      python3 tools/periastra_os.py bootstrap
    fi
  fi
else
  echo "[2/5] Bootstrapping local ops/ SkillTree..."
  python3 tools/periastra_os.py bootstrap
fi

echo "[3/5] Checking runtimes (Python, Node, Git)..."
python3 --version
command -v node >/dev/null && node --version || echo "  Note: install Node 20+ via Homebrew (brew install node) for check-site.mjs"
git --version

echo "[4/5] Running verification suites on macOS..."
python3 tools/verify_site_py.py
PYTHONPATH=periastra-guard       python3 -m unittest discover -s periastra-guard/tests
PYTHONPATH=periastra-rlvr        python3 -m unittest discover -s periastra-rlvr/tests
PYTHONPATH=periastra-coolops     python3 -m unittest discover -s periastra-coolops/tests
PYTHONPATH=periastra-adjoint-cht python3 -m unittest discover -s periastra-adjoint-cht/tests
python3 -m unittest tests/test_ops_workflow.py tests/test_periastra_os.py
if python3 -c "import numpy" >/dev/null 2>&1; then
  python3 -m unittest discover -s tests/workbench
else
  echo "  Note: numpy not installed yet (pip3 install numpy) — skipping tests/workbench."
fi

echo "[5/5] Laptop B (macOS) setup complete."
echo ""
echo "Launch the local interactive dashboard anytime on macOS:"
echo "  python3 ${REPO_DIR}/tools/periastra_os.py serve --port 8787"
echo ""
echo "Next 3 steps to link Laptop B to Laptop A (Windows):"
echo "  1. Enable macOS Remote Login: System Settings -> General -> Sharing -> Remote Login (ON)."
echo "  2. Install Tailscale on both laptops (https://tailscale.com) and note Laptop B's Tailscale name."
echo "  3. In Antigravity on macOS, open ${REPO_DIR}, enable 'Periastra Website Autopilot', and pause it on Laptop A."
