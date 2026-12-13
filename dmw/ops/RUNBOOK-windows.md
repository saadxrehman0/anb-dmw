# DMW on the office PC (pulls the finals; backup finish)

Role (TREE A2b; Saad, 10 Dec 2026 10:04 PM PKT): the Mac does the whole run. The office PC pulls each final the
Mac pushes to branch dmw-runs and copies it to its Desktop, where Saad saves it to G:. If the Mac fails, the PC can
finish the decks with `finish_decks.py` (backup only).

## One-time setup
| Need | How on Windows |
| --- | --- |
| Python 3.10+ | python.org installer; use `python` (not `python3`) |
| Packages | `python -m pip install --user openpyxl python-pptx python-docx lxml pywin32` |
| git | Git for Windows, signed in to GitHub |
| Clone | `git clone https://github.com/saadxrehman0/anb-capital "%USERPROFILE%\Desktop\ANB Capital - DMW\anb-capital"` (the path pull_finals.ps1 uses) |
| 10:15 pull job | `powershell -File dmw\ops\pc\install.ps1` (Task Scheduler "DMW pull finals", Sun-Thu 10:15) |
| PowerPoint and fonts | for the backup finish only: Office, and the .ttf fonts in `dmw\fonts\` |

## Every run day
- 10:15 to 10:50: `pull_finals.ps1` copies each new final (decks, PDFs, EMAIL MB doc) to the Desktop; older copies go
  to `Desktop\Archive\<edition>\<HHMM>`.
- Check the machine: `python dmw\ops\preflight.py pc`.

## Backup finish (only if the Mac fails)
`python dmw\output\finish_decks.py <deck>.pptx dmw\audit\data\<market>\dmw-technicals-en.pptx <out>`, the same for AR,
then copy to the Desktop.

## Windows-only differences
- Shell is cmd/PowerShell: no bash, so run.sh is never run here.
- PowerShell 5 writes UTF-8 with a BOM, so read JSON as utf-8-sig.
- Chrome only; never Edge (TREE R3.4).
