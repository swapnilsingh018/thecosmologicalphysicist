<#
.SYNOPSIS
  Install native Windows Scheduled Tasks for Periastra Thrice-Daily Refresh (09:00, 14:00, 19:00 Europe/Rome)
  and optional On-Logon Operations Console (http://127.0.0.1:8787).
  Runs natively on Windows with full internet, real free LLMs, MX verification, and Gmail SMTP self-dispatch
  (never blocked by sandbox proxies or unattended permission prompts).
#>
param(
  [switch]$Remove,
  [switch]$IncludeConsoleOnLogon
)

$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path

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

$WaveTasks = @(
  @{ Name = "Periastra-Wave1-0900CET"; RomeHour = 9;  Wave = "1" },
  @{ Name = "Periastra-Wave2-1400CET"; RomeHour = 14; Wave = "2" },
  @{ Name = "Periastra-Wave3-1900CET"; RomeHour = 19; Wave = "3" }
)

if ($Remove) {
  foreach ($t in $WaveTasks) {
    Unregister-ScheduledTask -TaskName $t.Name -Confirm:$false -ErrorAction SilentlyContinue
  }
  Unregister-ScheduledTask -TaskName "Periastra-Ops-Console-8787" -Confirm:$false -ErrorAction SilentlyContinue
  Write-Host "Removed Periastra Windows Scheduled Tasks."
  exit 0
}

$RomeTz = [System.TimeZoneInfo]::FindSystemTimeZoneById("W. Europe Standard Time")
$LocalTz = [System.TimeZoneInfo]::Local
$Today = [DateTime]::Today

foreach ($t in $WaveTasks) {
  $RomeTime = [DateTime]::SpecifyKind($Today.AddHours($t.RomeHour), [DateTimeKind]::Unspecified)
  $LocalTriggerTime = [System.TimeZoneInfo]::ConvertTime($RomeTime, $RomeTz, $LocalTz)
  $ArgStr = "-X utf8 `"$RepoRoot\tools\periastra_digest.py`" --wave $($t.Wave) --no-gmail --email-self"
  $Action = New-ScheduledTaskAction -Execute $Py -Argument $ArgStr -WorkingDirectory $RepoRoot
  $Trigger = New-ScheduledTaskTrigger -Daily -At $LocalTriggerTime
  $Settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Minutes 10)
  Register-ScheduledTask -TaskName $t.Name -Action $Action -Trigger $Trigger -Settings $Settings -Force | Out-Null
  Write-Host ("Installed {0} -> runs daily at {1:HH:mm} local ({2:00}:00 Europe/Rome)" -f $t.Name, $LocalTriggerTime, $t.RomeHour)
}

if ($IncludeConsoleOnLogon) {
  $Pyw = Join-Path (Split-Path $Py) "pythonw.exe"
  $Exec = if (Test-Path $Pyw) { $Pyw } else { $Py }
  $ActionC = New-ScheduledTaskAction -Execute $Exec -Argument "-X utf8 `"$RepoRoot\tools\periastra_os.py`" serve --port 8787" -WorkingDirectory $RepoRoot
  $TriggerC = New-ScheduledTaskTrigger -AtLogOn
  $SettingsC = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit ([TimeSpan]::Zero)
  Register-ScheduledTask -TaskName "Periastra-Ops-Console-8787" -Action $ActionC -Trigger $TriggerC -Settings $SettingsC -Force | Out-Null
  Write-Host "Installed Periastra-Ops-Console-8787 (starts http://127.0.0.1:8787 automatically on Windows logon)."
}

Write-Host ""
Write-Host "Done. Verify anytime with: Get-ScheduledTask -TaskName 'Periastra-*' | Format-Table TaskName, State"
