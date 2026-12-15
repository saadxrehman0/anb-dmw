# ops: the run itself

| File | Purpose |
|---|---|
| `dmw_run.py` | **The run.** Every step of the morning on the fixed clock; `--from`, `--only`, `--section`, `--no-wait`, `--dry` |
| `timeline.py` | The clock: which step starts when (TREE A2b) |
| `run_day.py` | Is today a run day, which market date, which market days were missed (TREE A1, A1b) |
| `close_gaps.py` | Before every run: fills any missing past edition from the team's published finals and names any hole in the market data (TREE B5) |
| `sections.py` | The jobs behind the dashboard buttons; the run presses the same jobs in order |
| `schedule.py` | Installs or removes the 7:15 start and the watchdog on this laptop (launchd or Task Scheduler) |
| `start.py` | What the scheduler actually starts: `git pull`, then the job, output to `~/dmw-work/<job>.log` |
| `watchdog.py` | Every 5 minutes: restarts a run whose heartbeat stopped, once |
| `preflight.py` | The machine check: PASS or FAIL with the fix, for the `run` and `pull` roles |
| `pull_finals.py` | Second machine only: copies the day's finished files to its Desktop |
| `inbox_push.py` | Used by a Claude chat thread: saves the analyst's Excel, Technicals and change notes to branch `dmw-runs` for the run to pick up |
| `whatsapp_files.py` | Run by hand: makes the two files the team gets on WhatsApp, from the day's edition (the DMW Write Up and its Excel) |
| `prompts/` | One instruction file per step that Claude carries out; see its README |
