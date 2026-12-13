<#
.SYNOPSIS
  Zero-touch Windows Task Scheduler script that mirrors periastra-coolops/
  (code, tests, .github/workflows/ci.yml & release.yml, version tags) to
  https://github.com/swapnilsingh018/periastra-coolops.git whenever
  periastra-coolops/ changes on main.
#>
$ErrorActionPreference = "Continue"

$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$StateFile = Join-Path $env:TEMP "periastra-coolops-last-synced-sha.txt"
$LogFile = Join-Path $env:TEMP "periastra-coolops-sync.log"

Push-Location $RepoRoot
try {
    $CurrentSha = (git log -n 1 --format=%H -- periastra-coolops 2>$null)
    if (-not $CurrentSha) { exit 0 }
    $CurrentSha = $CurrentSha.Trim()

    $LastSha = ""
    if (Test-Path $StateFile) {
        $LastSha = (Get-Content -Path $StateFile -Raw -ErrorAction SilentlyContinue).Trim()
    }
    if ($CurrentSha -eq $LastSha) {
        exit 0
    }

    $Stamp = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss")
    Add-Content -Path $LogFile -Value "[$Stamp] Detected periastra-coolops change ($CurrentSha). Running release_coolops.ps1..."

    $ReleaseScript = Join-Path $RepoRoot "periastra-coolops\release_coolops.ps1"
    $Output = & powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File $ReleaseScript -PushGitHub -SkipTests -SkipOriginPush 2>&1
    $Code = $LASTEXITCODE
    ($Output | Out-String).Trim() | Add-Content -Path $LogFile

    if ($Code -eq 0) {
        Set-Content -Path $StateFile -Value $CurrentSha -Encoding Ascii
        Add-Content -Path $LogFile -Value "[$Stamp] Sync succeeded for $CurrentSha."
        exit 0
    } else {
        Add-Content -Path $LogFile -Value "[$Stamp] Sync failed with exit code $Code."
        exit $Code
    }
} finally {
    Pop-Location
}
