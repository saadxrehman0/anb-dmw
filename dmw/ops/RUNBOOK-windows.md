# DMW run on the office PC (finishes in PowerPoint)

Role (TREE A2b, Saad 10 Dec 2026): the office PC is on from 9:10. It pulls the decks the Mac pushed, inserts the
Technicals (slides 4 and 5), saves PPTX and PDF, and puts the copies on the Desktop.

## One-time setup (each line checked by preflight)
| Need | How on Windows |
| --- | --- |
| Python 3.10+ | python.org installer; use `python` (not `python3`) |
| Packages | `python -m pip install --user openpyxl python-pptx lxml pywin32` |
| git | Git for Windows, signed in to GitHub |
| Clone | `git clone https://github.com/saadxrehman0/anb-capital "%USERPROFILE%\anb-capital"` |
| PowerPoint | Office installed and activated (finish_decks.py drives it) |
| Font | Segoe UI (Windows default) |

## Every morning at 9:10 (or after any setup change)
```
cd %USERPROFILE%\anb-capital && git pull origin main
python dmw\ops\preflight.py pc     :: all PASS, else fix and re-run
```

## The finish (9:30 copy 1, 10:00 copy 2)
1. `git pull` the Mac's deck branch.
2. `python dmw\output\finish_decks.py <en.pptx> dmw\audit\data\<market>\dmw-technicals-en.pptx <out>` and the same for AR.
3. Desktop copies (TREE K3): copy the PPTX and PDF to the Desktop root and `Desktop\Archive\<edition>\<time>`.
   File names: open in the TREE until Saad approves the names table at the first PC test.

## Windows-only differences
- Shell is cmd/PowerShell: no bash, so run.sh is never run here (the Mac builds).
- Paths use backslashes; PowerShell 5 writes UTF-8 with a BOM, so read JSON as utf-8-sig.
- Only Chrome and the built-in browser; never Edge (TREE R3.4).
- The office network has no Saudi route: Tadawul reads stay on the Mac.
