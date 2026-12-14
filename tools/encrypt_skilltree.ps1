<#
.SYNOPSIS
  Encrypts your private Periastra SkillTree OS state into assets/private/skilltree_os.bin
  using AES-256-GCM + PBKDF2-HMAC-SHA256 (310,000 iterations) so only you can unlock
  https://www.swapnilsingh.co.in/os.html in the browser.
#>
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
  throw "Could not locate Python executable under $env:LOCALAPPDATA\Programs\Python."
}

Set-Location $RepoRoot
& $Py tools/encrypt_skilltree.py
