# One-time office PC setup: Task Scheduler job "DMW pull finals", 10:15 Sun-Thu (TREE A2b).
$ps = "$env:USERPROFILE\Desktop\ANB Capital - DMW\anb-capital\dmw\ops\pc\pull_finals.ps1"
$a = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -ExecutionPolicy Bypass -File `"$ps`""
$t = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Sunday,Monday,Tuesday,Wednesday,Thursday -At 10:15
Register-ScheduledTask -TaskName 'DMW pull finals' -Action $a -Trigger $t -Force | Out-Null
Get-ScheduledTask -TaskName 'DMW pull finals' | Select-Object TaskName, State
