<#
.SYNOPSIS
  Dispatch heavy compute/verification tasks from Laptop A (Windows) to Laptop B (macOS) over Tailscale SSH.

.EXAMPLE
  .\tools\node_kit\dispatch_to_macos.ps1 -Target "swapnil@macbook-compute" -Task "run-tests"
  .\tools\node_kit\dispatch_to_macos.ps1 -Target "swapnil@macbook-compute" -Task "rlvr-hackbench"
  .\tools\node_kit\dispatch_to_macos.ps1 -Target "swapnil@macbook-compute" -Task "coolops-openfoam-export"
#>
param(
  [Parameter(Mandatory = $true)]
  [string]$Target,

  [Parameter(Mandatory = $true)]
  [ValidateSet("status", "run-tests", "rlvr-hackbench", "coolops-openfoam-export", "sync-ops")]
  [string]$Task,

  [string]$RemoteRepo = "~/dev/thecosmologicalphysicist"
)

$ErrorActionPreference = "Stop"
$RepoRoot = Resolve-Path (Join-Path $PSScriptRoot "..\..")

$RemoteCmd = switch ($Task) {
  "status"                  { "cd $RemoteRepo && git status -s && git log -n 3 --oneline" }
  "run-tests"               { "cd $RemoteRepo && python3 tools/verify_site_py.py && PYTHONPATH=periastra-coolops python3 -m unittest discover -s periastra-coolops/tests && PYTHONPATH=periastra-rlvr python3 -m unittest discover -s periastra-rlvr/tests && python3 -m unittest discover -s tests/workbench" }
  "rlvr-hackbench"          { "cd $RemoteRepo && PYTHONPATH=periastra-rlvr python3 -m periastra_rlvr.cli hackbench" }
  "coolops-openfoam-export" { "cd $RemoteRepo && PYTHONPATH=periastra-coolops python3 -m periastra_coolops.cli openfoam-export-batch --out-dir ./ops/stage2b_openfoam_bundle" }
  "sync-ops"                { "cd $RemoteRepo && python3 tools/node_kit/sync_ops.py sync --push" }
}

Write-Host "Dispatching [$Task] to $Target ..."
ssh $Target $RemoteCmd
$Code = $LASTEXITCODE

$Py = "C:\Users\swapn\AppData\Local\Programs\Python\Python314\python.exe"
if (-not (Test-Path $Py)) { $Py = "python" }

$Status = if ($Code -eq 0) { "done" } else { "waiting_for_you" }
$Summary = "Dispatched '$Task' to Laptop B ($Target) -> exit $Code"

& $Py -c "import pathlib, sys; sys.path.insert(0, r'$RepoRoot\tools'); import periastra_os; periastra_os.append_agent_log(pathlib.Path(r'$RepoRoot\ops'), 'macos-ssh-dispatcher', '05-delivery-ops', r'$Summary', status='$Status'); periastra_os.build_dashboard(pathlib.Path(r'$RepoRoot\ops'))"

if ($Code -ne 0) { exit $Code }
Write-Host "Completed [$Task] on $Target and updated ops/dashboard.html."
