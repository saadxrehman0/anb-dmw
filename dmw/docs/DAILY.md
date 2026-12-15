# The daily run: what happens and what to do

Run days are Sunday to Thursday, except Tadawul holidays (`dmw/data/holidays.csv`). All times are PKT.
The rules are in `dmw/decision-tree/TREE.md`; this page is the short operating guide.

## Before 7:15

The run machine is on, signed in, plugged in, Chrome open with the Claude extension. After any setup change,
and whenever in doubt:

```bash
python3 dmw/ops/preflight.py run
```

## The clock (`dmw/ops/timeline.py`)

| Time | What the run does |
|---|---|
| 7:15 | Catches up any missed market days, then reads every source page in Claude in Chrome (Tadawul first) and fills slides 1 to 3 |
| 7:45, 8:30 | EN and AR decks to the Desktop |
| 8:00, 9:00 | News checks |
| 9:30 | Asia sentence |
| 10:00 | Decks with the analyst's files (Bloomberg Excel, Technicals), then news every minute to 10:15 (10:30 on a results day) |
| 10:15 (10:30) | Finals: late news, PowerPoint finish (slides 4 and 5, PDFs), sales email, Desktop copies, push to branch `dmw-runs`, the day's data to `main` |

The analyst's Excel and Technicals files are saved to `dmw/extracts/<market date>/` as
`dmw-data-bloomberg.xlsx`, `dmw-technicals-en.pptx`, `dmw-technicals-ar.pptx`. From then on every Desktop
copy carries slides 4 and 5. Edits made to a Desktop deck are kept when the run writes its next copy
(`dmw/output/keep_edits.py`); a deck that is open is never replaced, the run's copy lands beside it.

## Where to look

- Work folder: `~/dmw-work/<edition>/` (`log.txt`, `out/`, `decks/`, `final/`).
- Every problem is a line starting `ALERT` in `log.txt`, and a desktop notification. A cell the run could
  not fill shows **TK** in the deck: it is never guessed.
- Scheduler output: `~/dmw-work/run.log`, `watchdog.log`, `pull.log`; on a Mac also `~/dmw-work/launchd-<job>.log` (where a failed start lands).

## When something goes wrong

| What you see | What to do |
|---|---|
| No `log.txt` by 7:20 | The job did not start. `python3 dmw/ops/schedule.py status`, then start by hand: `python3 dmw/ops/dmw_run.py` |
| The run stopped mid-way | The watchdog restarts it once from the same step. If it stops again: `python3 dmw/ops/dmw_run.py --from <step>` (the step name is in the log) |
| One section is wrong or TK | Dashboard: `python3 dmw/dashboard/server.py`, open http://127.0.0.1:8765, press that section's button. One job at a time |
| "claude ... failed" or "timed out" | Run `claude` in a terminal: is it signed in (`/login`)? Is Chrome open with the extension? Then re-run the step |
| PowerPoint finish failed | The decks as built are still on the Desktop without slides 4 and 5 and without PDFs. Close PowerPoint dialogs, then `python3 dmw/ops/dmw_run.py --from finals` |
| "run data not saved to main" | Someone pushed to `main` during the run. `git pull --rebase origin main`, then `git push origin main` |
| "... not written: gap", "wrong date" or "previous close" | The figure stayed out on purpose (TREE A1c). If it is right, add it by hand: `python3 dmw/lib/market_csv.py correct <table> <date> <column> <value> --source "..." --reason "..."` |
| "... not pushed: ..." | A figure was changed without the correction log. Undo it, or make the change with the `correct` command above |
| A market day was missed | `python3 dmw/ops/dmw_run.py --only catchup` (the 7:15 run does this itself) |

## Useful commands

```bash
python3 dmw/ops/dmw_run.py --dry
```

prints what would run today, and runs nothing.

```bash
python3 dmw/ops/dmw_run.py --no-wait
```

runs every step back to back, without waiting for the clock (trials only).

```bash
python3 dmw/tests/run_all.py --quick
```

checks the code on this laptop with made-up data, without touching PowerPoint (about 2 minutes; drop `--quick` for the full 12-minute set).
