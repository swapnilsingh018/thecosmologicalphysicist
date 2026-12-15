<#
.SYNOPSIS
  Launch the interactive Periastra SkillTree OS Command Center on http://127.0.0.1:8787
  natively on Windows (full internet, live LLMs, MX verification, APScheduler 09/14/19 CET)
  and open it automatically in your default Windows browser.
#>
param(
  [int]$Port = 8787
)

$ErrorActionPreference = "Stop"
$env:PYTHONUTF8 = "1"
$RepoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")

# If already running on this port, open browser cleanly instead of failing with Address Already in Use
try {
  $Resp = Invoke-WebRequest -Uri "http://127.0.0.1:$Port/health" -TimeoutSec 2 -UseBasicParsing -ErrorAction Stop
  if ($Resp.StatusCode -eq 200) {
    Write-Host "Periastra Operations Console is already live at http://127.0.0.1:$Port/ — opening browser..."
    Start-Process "http://127.0.0.1:$Port/"
    exit 0
  }
} catch {}

$Candidates = @(
  "C:\Users\swapn\AppData\Local\Programs\Python\Python314\python.exe",
  "C:\Users\swapn\AppData\Local\Programs\Python\Python311\python.exe",
  "$env:LOCALAPPDATA\Programs\Python\Python314\python.exe",
  "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe",
  "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe",
  "$env:LOCALAPPDATA\Programs\Python\Python311\python.exe"
)

$Py = $Candidates | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $Py) {
  throw "Could not locate Python311-314 executable under $env:LOCALAPPDATA\Programs\Python."
}

Write-Host "Using Python: $Py"
Set-Location $RepoRoot
& $Py -X utf8 tools/periastra_os.py serve --port $Port --open
