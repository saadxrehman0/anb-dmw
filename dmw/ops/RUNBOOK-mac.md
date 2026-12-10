# DMW run on Saad's Mac (reads, builds, pushes)

Role (TREE A2b, Saad 10 Dec 2026): the Mac is on from 7:00, reaches Tadawul through the home router VPN,
starts the run at 9:10 PKT, reads every page, builds EN and AR slides 1 to 3, and pushes the decks to the repo.
The office PC finishes them (RUNBOOK-windows.md).

## One-time setup (each line checked by preflight)
| Need | How on the Mac |
| --- | --- |
| Python 3.10+ | python.org installer; use `python3` |
| Packages | `python3 -m pip install --user openpyxl python-pptx lxml matplotlib yfinance` |
| Certificates | python.org Python: run `/Applications/Python 3.15/Install Certificates.command` once (else HTTPS fails) |
| git + push rights | `xcode-select --install`; sign git in to GitHub (gh auth login or a token) |
| Clone | `git clone https://github.com/saadxrehman0/anb-capital ~/anb-capital` |
| Claude app | signed in, built-in browser on, this project linked to the Mac |
| Claude Code CLI | installed and `/login` done (expired logins stopped the 9 Dec run) |

## Every morning (or after any setup change)
```
cd ~/anb-capital && git pull origin main
python3 dmw/ops/preflight.py mac          # all PASS, else fix and re-run
python3 dmw/ops/preflight.py mac --build  # after setup changes: full 10 Dec rebuild, 0 mismatch
```

## The run
1. 9:10 Claude reads each page in the built-in browser and saves it:
   `echo '<json>' | python3 dmw/readers/save_extract.py <market> <name> --source ... --page ... --machine Mac`
2. Saad's Excel and Technicals come in the Claude app chat: saved to `dmw/audit/data/<market>/`
   as `dmw-data-bloomberg.xlsx`, `dmw-technicals-en.pptx`, `dmw-technicals-ar.pptx`.
3. News: `python3 dmw/news/sweep.py <edition> <market> "<start PKT>"` each sweep (`--last` on the last one);
   results: `python3 dmw/news/results.py <edition> <market> "<last sweep>"`.
4. Build: `bash dmw/audit/run.sh <edition> <market> <out> --live` (yfinance only here, never in the cloud).
5. Decks: `python3 dmw/audit/pptx_fill.py <out>/index.html <out>/charts <out>/en.pptx` (and `ar`).
6. Push the decks and extracts on a branch for the PC by 9:27 (copy 1) and 10:00 (copy 2).

## Mac-only differences
- No PowerPoint step here: slides 4-5 and PDFs are the PC's.
- Segoe UI is a Windows font: Mac renders the decks with a fallback; the PC's PDFs are the ones that count.
- yfinance needs the Mac's network; Yahoo rate limits (HTTP 429) a run that calls it too often.

## Finish step on the Mac (finish_decks_mac.py, tested 10 Dec 2026 on PowerPoint for Mac 16.115.3)
Mac version of the PC's `finish_decks.py`: same arguments, same result (Technicals after slide 3, .pptx and PDF).
```
python3 dmw/output/finish_decks_mac.py <out>/en.pptx dmw/audit/data/<market>/dmw-technicals-en.pptx <out>/final
python3 dmw/output/finish_decks_mac.py <out>/ar.pptx dmw/audit/data/<market>/dmw-technicals-ar.pptx <out>/final
```
- Use `-` for the Technicals file if there is none: slides 4-5 are left out and the script says so.
- PowerPoint for Mac's AppleScript has no InsertFromFile, so each Technicals slide is copied and pasted.
  The script saves the clipboard and puts it back afterwards. Don't use PowerPoint while it runs, about 5 s a deck.
- It works in `~/Library/Group Containers/UBF8T346G9.Office/claude-work/finish-stage`, so PowerPoint asks for no file
  access. Presentations you already have open are left alone.
- Needs Automation permission for the terminal to control PowerPoint, which macOS asks for once.
