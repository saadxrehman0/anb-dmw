# Register the 8:55 AM edition run in Windows Task Scheduler (Sunday to Thursday).
# Run once on the RUNNER (Saad's PC), in PowerShell as the user who is logged on in the morning:
#   powershell -ExecutionPolicy Bypass -File orchestrator\install_task.ps1 [-Python C:\Python315\python.exe]
# The task runs only while that user is logged on, because PowerPoint needs a desktop session.
# The PC's clock must be on Pakistan time (UTC+5).
#
# Why three ways in (6 Dec 2026): with one 8:55 weekly trigger the run never started when Saad
# logged on after 8:55, or when Google Drive (H:) was not mounted yet at 8:55 (30 Nov, 1 Dec and
# 6 Dec: no task entry in out\run_edition.log). Now:
#   1. 8:55 Sun-Thu, repeated every 5 minutes until 10:00 (a failed start tries again);
#   2. at logon (run_edition.py does nothing on Fri/Sat, after the run ended, or after 10:00
#      when no run was begun);
#   3. a second start while a runner is live exits at once (runner.lock + heartbeat).
# Remove with:  Unregister-ScheduledTask -TaskName "DMW edition run" -Confirm:$false
param(
  [string]$Python = "C:\Python315\python.exe",
  [string]$Repo = (Split-Path -Parent $PSScriptRoot),
  [string]$At = "08:55"
)
$script = Join-Path $Repo "scripts\run_edition.py"
$log = Join-Path $Repo "out\run_edition.log"
New-Item -ItemType Directory -Force -Path (Join-Path $Repo "out") | Out-Null
# Wait up to 4 minutes for the Drive folder (H:) before starting, so a late Drive mount is not a
# silent miss; every start attempt leaves a line in the log.
$cmd = "/c `"(for /l %i in (1,1,24) do @if not exist `"$script`" timeout /t 10 /nobreak >nul) & echo %date% %time% task start >> `"$log`" & `"$Python`" `"$script`" >> `"$log`" 2>&1`""
$action = New-ScheduledTaskAction -Execute "cmd.exe" -Argument $cmd -WorkingDirectory $env:USERPROFILE
$daily = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Sunday,Monday,Tuesday,Wednesday,Thursday -At $At
$daily.Repetition = (New-ScheduledTaskTrigger -Once -At $At -RepetitionInterval (New-TimeSpan -Minutes 5) `
  -RepetitionDuration (New-TimeSpan -Minutes 65)).Repetition
$logon = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -DontStopIfGoingOnBatteries `
  -AllowStartIfOnBatteries -ExecutionTimeLimit (New-TimeSpan -Hours 4) -MultipleInstances IgnoreNew `
  -WakeToRun
$principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName "DMW edition run" -Action $action -Trigger @($daily, $logon) `
  -Settings $settings -Principal $principal -Force
Write-Host "Registered 'DMW edition run': $At Sun-Thu every 5 min until 10:00, and at logon, for $env:USERNAME."
Get-ScheduledTask -TaskName "DMW edition run" | Get-ScheduledTaskInfo | Format-List LastRunTime, LastTaskResult, NextRunTime
