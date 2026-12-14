# Two-Laptop Node Kit: Laptop A (Windows) + Laptop B (macOS)

This kit connects your two Antigravity laptops cleanly without OneDrive `.git/index.lock` or SQLite database corruption.

## Quick Launch: Interactive Command Center
- **On Laptop A (Windows):**
  ```powershell
  .\tools\launch_dashboard.ps1
  ```
  *(Automatically avoids the broken Microsoft Store `python.exe` alias and opens `http://127.0.0.1:8787` in your browser with live Approve / Reject / Run Morning / Add Opportunity / Log Hours controls.)*
- **On Laptop B (macOS):**
  ```bash
  python3 tools/periastra_os.py serve --port 8787 --open
  ```

## Role Split
- **Laptop A (Windows — Command & GTM Node):** Runs Clusters `01`, `02`, `03`, `04`, `07`, the interactive Command Center, and human sign-off ("Needs Your Yes").
- **Laptop B (macOS — Compute & Autopilot Node):** Runs Cluster `05` (OpenFOAM, `PNN`, `Guard`, `periastra-rlvr` HackBench) and Cluster `06` (**Hourly Website Autopilot**).
- **GitHub Cloud:** Runs `static.yml` (217+ tests + style gate), `weekly-sync.yml` (INSPIRE/PyPI PRs), and `publish-coolops.yml`.

## 5-Minute Connection Steps

### 1. Create One Private Repo (`periastra-ops`) on GitHub
Create an empty **private** repository named `periastra-ops` under `github.com/swapnilsingh018`.

### 2. Initialize & Push `ops/` From Laptop A (Windows)
```powershell
$PY = "$env:LOCALAPPDATA\Programs\Python\Python314\python.exe"
& $PY tools/node_kit/sync_ops.py init --remote https://github.com/swapnilsingh018/periastra-ops.git
& $PY tools/node_kit/sync_ops.py sync --push
```
*(Per-node logs write to `agent_log_laptop_a_win.jsonl` and `agent_log_laptop_b_macos.jsonl`, while binary `pipeline.db` and `dashboard.html` stay local—guaranteeing zero merge conflicts.)*

### 3. Run the Bootstrap Script on Laptop B (macOS)
On your MacBook terminal (works even before `periastra-ops` exists—falls back cleanly to local bootstrap):
```bash
curl -fsSL https://raw.githubusercontent.com/swapnilsingh018/thecosmologicalphysicist/main/tools/node_kit/setup_laptop_b_macos.sh | bash -s -- https://github.com/swapnilsingh018/periastra-ops.git
```

### 4. Move the Hourly Website Autopilot to Laptop B (macOS)
- In Antigravity on **Laptop B (macOS)**, open `~/dev/thecosmologicalphysicist` and enable **Periastra Website Autopilot**.
- In Antigravity on **Laptop A (Windows)**, pause the hourly Website Autopilot so only macOS commits hourly to `main`.

### 5. Optional: Connect Laptop A -> Laptop B via Tailscale SSH
1. Install [Tailscale](https://tailscale.com) (free personal plan) on both laptops.
2. On macOS: **System Settings -> General -> Sharing -> Remote Login -> ON**.
3. Test remote compute dispatch from Laptop A (Windows):
```powershell
.\tools\node_kit\dispatch_to_macos.ps1 -Target "swapnil@<macos-tailscale-name>" -Task "status"
.\tools\node_kit\dispatch_to_macos.ps1 -Target "swapnil@<macos-tailscale-name>" -Task "rlvr-hackbench"
```
Every remote run automatically logs to `ops/agent_log_laptop_a_win.jsonl` and refreshes the dashboard.
