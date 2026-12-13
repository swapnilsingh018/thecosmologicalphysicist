<#
.SYNOPSIS
  Tests, packages, syncs v0.9.0 (with tag) to GitHub (swapnilsingh018/periastra-coolops),
  and optionally publishes Periastra CoolOps to PyPI from Windows PowerShell.
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File .\periastra-coolops\release_coolops.ps1 -PushGitHub
  powershell -ExecutionPolicy Bypass -File .\periastra-coolops\release_coolops.ps1 -PushGitHub -PublishPyPI
#>
param(
    [switch]$PushGitHub,
    [switch]$PublishPyPI,
    [string]$CoolOpsRepoUrl = "https://github.com/swapnilsingh018/periastra-coolops.git",
    [string]$PythonExe = "C:\Users\swapn\AppData\Local\Programs\Python\Python314\python.exe"
)

$ErrorActionPreference = "Stop"
$RepoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
Push-Location $RepoRoot

try {
    $Version = & $PythonExe -c "import sys; sys.path.insert(0, 'periastra-coolops'); import periastra_coolops as c; print(c.__version__)"
    $Version = $Version.Trim()
    Write-Host "[Periastra CoolOps v$Version Release Pipeline]" -ForegroundColor Yellow

    Write-Host "[1/4] Running Periastra CoolOps verification suite..." -ForegroundColor Cyan
    $env:PYTHONPATH = "periastra-coolops"
    & $PythonExe -m unittest discover -s periastra-coolops/tests -v
    if ($LASTEXITCODE -ne 0) { throw "CoolOps unit tests failed." }

    Write-Host "[2/4] Building PEP 427 wheel & PEP 625 sdist..." -ForegroundColor Cyan
    & $PythonExe periastra-coolops/build_dist.py
    if ($LASTEXITCODE -ne 0) { throw "Dist build failed." }

    if ($PushGitHub) {
        Write-Host "[3/4] Syncing v$Version to $CoolOpsRepoUrl (clean fast-forward, no --force)..." -ForegroundColor Cyan
        git push origin main

        $TmpDir = Join-Path ([System.IO.Path]::GetTempPath()) ("coolops-gh-sync-" + [guid]::NewGuid().ToString("N"))
        git clone $CoolOpsRepoUrl $TmpDir
        if ($LASTEXITCODE -ne 0) {
            throw "Could not clone $CoolOpsRepoUrl. Ensure the repository exists on GitHub and you are signed in to git."
        }
        try {
            Push-Location $TmpDir
            # Remove old tracked files except .git, then copy current periastra-coolops sources
            Get-ChildItem -Force $TmpDir | Where-Object { $_.Name -ne ".git" } | Remove-Item -Recurse -Force
            $Src = Join-Path $RepoRoot "periastra-coolops"
            foreach ($Item in @("periastra_coolops", "tests", "README.md", "pyproject.toml", "build_dist.py")) {
                $SrcPath = Join-Path $Src $Item
                if (Test-Path $SrcPath) {
                    Copy-Item -Path $SrcPath -Destination (Join-Path $TmpDir $Item) -Recurse -Force
                }
            }
            Get-ChildItem -Path $TmpDir -Recurse -Directory -Filter "__pycache__" | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue

            git add -A
            $Diff = git status --porcelain
            if ($Diff) {
                git commit -m "Release Periastra CoolOps v$Version (Stage 1-6 software, OpenFOAM Stage 2b batch, Stage 3 shadow deploy kit, 34/34 tests)"
            } else {
                Write-Host "Standalone repository already matches v$Version." -ForegroundColor Green
            }

            $TagExists = git tag -l "v$Version"
            if (-not $TagExists) {
                git tag -a "v$Version" -m "Periastra CoolOps v$Version"
            }
            git push origin HEAD:main
            git push origin "v$Version"
            Write-Host "Successfully updated $CoolOpsRepoUrl to v$Version (main + tag v$Version)." -ForegroundColor Green
        } finally {
            Pop-Location
            Remove-Item -Recurse -Force $TmpDir -ErrorAction SilentlyContinue
        }
    } else {
        Write-Host "[3/4] Skipping GitHub mirror (pass -PushGitHub to push)." -ForegroundColor Yellow
    }

    if ($PublishPyPI) {
        Write-Host "[4/4] Uploading wheel & sdist to PyPI (--skip-existing)..." -ForegroundColor Cyan
        & $PythonExe -m pip install --upgrade twine
        if ($env:TWINE_PASSWORD) {
            & $PythonExe -m twine upload --verbose --skip-existing -u __token__ -p $env:TWINE_PASSWORD periastra-coolops/dist/*
        } else {
            $Tok = (Read-Host "Paste PyPI API token (pypi-...)").Trim()
            & $PythonExe -m twine upload --verbose --skip-existing -u __token__ -p $Tok periastra-coolops/dist/*
        }
    } else {
        Write-Host "[4/4] Skipping PyPI upload (pass -PublishPyPI to publish)." -ForegroundColor Yellow
    }
} finally {
    Pop-Location
}
