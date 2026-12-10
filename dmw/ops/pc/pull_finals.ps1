# Office PC: copy each new final from branch dmw-runs to the Desktop (TREE A2b, K3; Saad 10 Dec 2026).
# Runs 10:15 to 10:50 PKT on run days, checking every 15 s. Older Desktop copies go to Desktop\Archive\<edition>\<HHMM>.
# Started by Task Scheduler (install.ps1). Usage: powershell -File pull_finals.ps1 [-Edition YYYY-MM-DD]
param([string]$Edition = (Get-Date -Format 'yyyy-MM-dd'))
$repo = "$env:USERPROFILE\Desktop\ANB Capital - DMW\anb-capital"
$desk = [Environment]::GetFolderPath('Desktop')
$log = "$repo\..\pull_finals.log"
$end = (Get-Date).Date.AddHours(10).AddMinutes(50)
$last = ''
Set-Location $repo
while ((Get-Date) -lt $end) {
  git fetch -q origin dmw-runs 2>$null
  $head = git rev-parse origin/dmw-runs 2>$null
  if ($head -and $head -ne $last) {
    $files = git ls-tree --name-only "origin/dmw-runs" "runs/$Edition/" 2>$null |
      Where-Object { $_ -match '(ANB Daily Market Watch - .*|EMAIL MB .*)\.(pptx|pdf|docx)$' }
    foreach ($f in $files) {
      $name = Split-Path $f -Leaf
      $tmp = Join-Path $env:TEMP $name
      cmd /c "git show `"origin/dmw-runs:$f`" > `"$tmp`""
      $dst = Join-Path $desk $name
      if (Test-Path $dst) {
        if ((Get-FileHash $dst).Hash -eq (Get-FileHash $tmp).Hash) { continue }
        $arc = Join-Path $desk ("Archive\$Edition\" + (Get-Date -Format 'HHmm'))
        New-Item -ItemType Directory -Force $arc | Out-Null
        Move-Item $dst $arc -Force
      }
      Move-Item $tmp $dst -Force
      Add-Content $log "$(Get-Date -Format 'HH:mm:ss') copied $name"
    }
    $last = $head
  }
  Start-Sleep -Seconds 15
}
