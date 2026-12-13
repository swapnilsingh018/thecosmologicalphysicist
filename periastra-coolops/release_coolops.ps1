<#
.SYNOPSIS
  Tests, packages, mirrors to GitHub (swapnilsingh018/periastra-coolops), and publishes
  Periastra CoolOps to PyPI from a local Windows PowerShell terminal.
.EXAMPLE
  .\periastra-coolops\release_coolops.ps1 -PushGitHub -PublishPyPI
#>
param(
    [switch]$PushGitHub,
    [switch]$PublishPyPI,
    [string]$PythonExe = "C:\Users\swapn\AppData\Local\Programs\Python\Python314\python.exe"
)

$ErrorActionPreference = "Stop"
$RepoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
Push-Location $RepoRoot

try {
    Write-Host "[1/4] Running Periastra CoolOps verification suite..." -ForegroundColor Cyan
    $env:PYTHONPATH = "periastra-coolops"
    & $PythonExe -m unittest discover -s periastra-coolops/tests -v
    if ($LASTEXITCODE -ne 0) { throw "CoolOps unit tests failed." }

    Write-Host "[2/4] Building PEP 427 wheel & PEP 625 sdist..." -ForegroundColor Cyan
    & $PythonExe periastra-coolops/build_dist.py
    if ($LASTEXITCODE -ne 0) { throw "Dist build failed." }

    if ($PushGitHub) {
        Write-Host "[3/4] Mirroring periastra-coolops/ to github.com/swapnilsingh018/periastra-coolops..." -ForegroundColor Cyan
        git push origin main
        git subtree split --prefix=periastra-coolops -b coolops-mirror-tmp
        git push https://github.com/swapnilsingh018/periastra-coolops.git coolops-mirror-tmp:main
        git branch -D coolops-mirror-tmp
    } else {
        Write-Host "[3/4] Skipping GitHub mirror (pass -PushGitHub to push)." -ForegroundColor Yellow
    }

    if ($PublishPyPI) {
        Write-Host "[4/4] Uploading wheel & sdist to PyPI (skip-existing)..." -ForegroundColor Cyan
        & $PythonExe -m pip install --upgrade twine
        & $PythonExe -m twine upload --skip-existing periastra-coolops/dist/*
    } else {
        Write-Host "[4/4] Skipping PyPI upload (pass -PublishPyPI with TWINE_USERNAME=__token__ & TWINE_PASSWORD=pypi-...)." -ForegroundColor Yellow
    }
} finally {
    Pop-Location
}
