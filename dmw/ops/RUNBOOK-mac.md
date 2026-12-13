# DMW run on Saad's Mac (the whole run)

Role (TREE A2b; Saad, 10 Dec 2026 10:04 PM and 10:34 PM PKT): the Mac does the whole run. It is on from 7:00,
reaches Tadawul through the home router VPN, and launchd starts `dmw/ops/dmw_run.py` at 7:15 PKT Sun-Thu.
The run reads every page in Claude in Chrome (TREE R3), builds EN and AR slides 1 to 3, adds the news and results,
finishes in PowerPoint for Mac (slides 4 and 5, PDFs), writes the sales email doc and the Desktop copies, and pushes
the finals to branch dmw-runs. The office PC only pulls the finals to its Desktop (RUNBOOK-windows.md).

## One-time setup (each line checked by preflight)
| Need | How on the Mac |
| --- | --- |
| Python 3.10+ | python.org installer; use `python3` |
| Packages | `python3 -m pip install --user openpyxl python-pptx python-docx lxml matplotlib yfinance` |
| Certificates | python.org Python: run `/Applications/Python 3.15/Install Certificates.command` once (else HTTPS fails) |
| git + push rights | `xcode-select --install`; sign git in to GitHub (gh auth login or a token) |
| Clone and 7:15 job | `zsh dmw/ops/mac/install.sh` (clones to `~/anb-capital`, installs the launchd job), then the printed `sudo pmset` line once |
| Claude Code CLI | installed and `/login` done (expired logins stopped the 9 Dec run) |
| Claude in Chrome | Chrome open with the extension connected as "Browser 1 (macOS)" |
| PowerPoint for Mac | installed; allow Automation for the terminal the first time macOS asks |
| Fonts | `dmw/fonts/` installed (Segoe UI, Arial Nova Cond, anb Apercu) |

## Every morning (or after any setup change)
```
cd ~/anb-capital && git pull origin main
python3 dmw/ops/preflight.py mac          # all PASS, else fix and re-run
python3 dmw/ops/preflight.py mac --build  # after setup changes: full 10 Dec rebuild, 0 mismatch
```

## The run (dmw/ops/timeline.py; work folder ~/dmw-work/<edition>/)
1. 7:15 read: Claude reads each page and saves it with `dmw/readers/save_extract.py`. Tadawul first (prompt `dmw/ops/prompts/read_tadawul.md`, the same job as the dashboard's Tadawul Data button), then the rest (prompt `dmw/ops/prompts/read.md`).
2. 7:45 and 8:30: decks to the Desktop; 8:00 and 9:00 news checks; 9:30 Asia sentence.
3. Saad's Excel and Technicals come in the Claude app chat and are saved to `dmw/audit/data/<market>/`
   as `dmw-data-bloomberg.xlsx`, `dmw-technicals-en.pptx`, `dmw-technicals-ar.pptx`. From then on every
   Desktop copy carries slides 4 and 5.
4. 10:00 decks with Saad's files; news every minute to 10:15 (10:30 on a results day).
5. Finals at 10:15 (10:30): late news, `finish_decks_mac.py`, `email_mb.py`, `desktop_copies.py`, push to dmw-runs.
6. ALERT lines in `~/dmw-work/<edition>/log.txt` are posted in the project chat.
Restart from a step: `python3 dmw/ops/dmw_run.py --from <step>`; test without waiting: `--no-wait`.

## Finish step (finish_decks_mac.py, tested 10 Dec 2026 on PowerPoint for Mac 16.115.3)
```
python3 dmw/output/finish_decks_mac.py <deck>.pptx dmw/audit/data/<market>/dmw-technicals-en.pptx <out dir>
```
- Use `-` for the Technicals file if there is none: slides 4-5 are left out and the script says so.
- Each Technicals slide is copied and pasted (PowerPoint for Mac's AppleScript has no InsertFromFile); the clipboard
  is saved and put back. Don't use PowerPoint while it runs, about 5 s a deck.
- It works in `~/Library/Group Containers/UBF8T346G9.Office/claude-work/finish-stage`, so PowerPoint asks for no
  file access. Presentations already open are left alone.
- yfinance needs the Mac's network; Yahoo rate limits (HTTP 429) a run that calls it too often.

## Dashboard (Saad, 13 Dec 2026)
- Start: in Terminal, `cd ~/anb-capital && python3 dmw/dashboard/server.py`, then open http://127.0.0.1:8765 in Chrome. Ctrl+C stops it.
- Each wired button runs `python3 dmw/ops/dmw_run.py --edition <today> --section <key>`: read that section, rebuild, write the EN/AR decks and the Desktop copies (your Desktop edits kept, as at 7:45 and 8:30).
- One job at a time; a press while a job runs (the 7:15 run included) is refused. All 12 buttons are wired. After a merge: `git pull` and restart the server, or the page keeps the old buttons.
- State: ~/dmw-work/<edition>/state/ (sections.json, running.json). Log: ~/dmw-work/<edition>/log.txt, shown under the slides.
