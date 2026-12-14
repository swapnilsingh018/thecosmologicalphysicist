<#
.SYNOPSIS
  Launch the interactive Periastra SkillTree OS Command Center on http://127.0.0.1:8787
  and open it automatically in your default Windows browser.
#>
param(
  [int]$Port = 8787
)

$ErrorActionPreference = "Stop"
$RepoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")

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
& $Py tools/periastra_os.py serve --port $Port --open
