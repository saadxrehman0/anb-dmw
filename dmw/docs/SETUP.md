# Set up a laptop for the DMW run

For anyone on the team, on a MacBook or a Windows laptop. The steps are the same on both; where a command
differs, both are shown. Allow about an hour the first time.

Two roles (TREE A2b):

- **run**: the one machine that makes the edition each morning. Only one machine at a time may have this role:
  two would both push the day's decks and data.
- **pull**: any other machine that only wants the finished files copied to its Desktop at 10:15 PKT.

The run's clock is Pakistan time (PKT) on every machine, whatever the laptop's own time zone.

## What you need first

| Need | Mac | Windows |
|---|---|---|
| Access | Write access to the GitHub repo, and a Claude plan that includes the model named in `dmw/ops/dmw_run.py` (`MODEL`) | same |
| Python 3.12 or later | python.org installer, then run `Install Certificates.command` in `/Applications/Python 3.x/` once | python.org installer, tick "Add python.exe to PATH" |
| git | `xcode-select --install` | Git for Windows (git-scm.com), default options. Claude Code needs its Git Bash |
| GitHub sign-in for git | `gh auth login` (GitHub CLI), or a token when git asks | same |
| Microsoft PowerPoint | PowerPoint for Mac | PowerPoint desktop app (Microsoft 365), not the web version |
| Google Chrome | with the Claude extension, signed in | same. Never Edge (TREE R3.4) |
| Claude Code | installed, then `claude` and `/login` | same |

In the commands below, `python3` is the Mac spelling. On Windows type `python` instead.

## Steps, in this order

1. **Clone the repo** (it is private; ask the repo owner for its address if you do not have it):

   ```bash
   git clone https://github.com/saadxrehman0/anb-dmw
   ```

   Any folder works. Do not put it inside a OneDrive or iCloud folder (sync locks files mid-run).

2. **Go into the folder and install the packages:**

   ```bash
   cd anb-dmw
   ```

   ```bash
   python3 -m pip install -r requirements.txt
   ```

3. **Tell git who you are** (once per laptop; the run commits the day's data under this name):

   ```bash
   git config --global user.name "Your Name"
   ```

   ```bash
   git config --global user.email "you@example.com"
   ```

4. **Fonts.** Install the two brand fonts from `dmw/fonts/` (double-click each `.ttf`, then Install).
   Segoe UI and Arial Nova Cond ship with Windows and Office. On a Mac, PowerPoint supplies Arial Nova Cond
   as a cloud font; copy the Segoe UI files (`segoeui*.ttf`) from a Windows laptop's `C:\Windows\Fonts`
   into `~/Library/Fonts`. The machine check below tells you which font is missing.

5. **Claude in Chrome.** Open Chrome, sign in to the Claude extension, and leave Chrome open. In Claude Code
   the browser shows as "Browser 1 (macOS)" or "Browser 1 (Windows)". No MCP server is added by hand.

   **Team finals folder.** The run reads the team's published decks so it knows what already ran (TREE B5).
   Connect the team drive, then save the path of the folder that holds `2026\03. Submission\...` as one line
   in `~/dmw-work/finals-dir.txt`. The run only reads there.

6. **Check the machine** until every line says PASS. Each FAIL line prints its own fix.

   ```bash
   python3 dmw/ops/preflight.py run
   ```

   The two "schedule" lines fail until step 9: that is expected at this point. Then once, with `--build`:
   it rebuilds a known edition and finishes one deck in PowerPoint (about 2 minutes). The first time, the
   system asks for permissions (Mac: Automation for PowerPoint, access to the Desktop). Allow them.

   ```bash
   python3 dmw/ops/preflight.py run --build
   ```

7. **Catch up missed market days** (TREE A1b), watched. Needed whenever the last run was more than one
   market day ago, and always on a new machine:

   ```bash
   python3 dmw/ops/dmw_run.py --only catchup
   ```

   Then the last line of `dmw/data/market/TASI.csv` must be the last Tadawul session before today's market
   date. ALERT lines in `~/dmw-work/<edition>/log.txt` name any day or index that could not be read.

8. **Trial edition, watched,** at a time when nothing has to be sent:

   ```bash
   python3 dmw/ops/dmw_run.py --no-wait
   ```

   This makes today's edition without waiting for the clock. Compare the Desktop decks with the team's
   final for the same day.

9. **Schedule it** (only after a good trial, and only on the one run machine):

   ```bash
   python3 dmw/ops/schedule.py install run
   ```

   This installs the 7:15 PKT start (Sunday to Thursday) and a 5-minute watchdog on the laptop's own
   scheduler (launchd on a Mac, Task Scheduler on Windows), converted to the laptop's clock.
   - Mac: run the `sudo pmset ...` line it prints, once, so the Mac wakes before the start. Then start the
     job once through the scheduler so macOS asks for its permissions under the scheduled job, not under
     Terminal: `launchctl kickstart gui/$(id -u)/com.anbcapital.dmw-run` (on a day off it stops at once).
   - Windows: stay signed in (locked is fine), plugged in, lid open or set "when I close the lid: do
     nothing". The task wakes the laptop but cannot sign you in.
   - After a time-zone or daylight-saving change, run the install command again. `preflight.py` fails when
     the start time no longer equals 7:15 PKT.

   A machine with the **pull** role does steps 1 to 3, then:

   ```bash
   python3 dmw/ops/schedule.py install pull
   ```

## Moving the run to another laptop

On the old one: `python3 dmw/ops/schedule.py remove`. On the new one: all the steps above. Never leave two
machines with `install run`.

## What has and has not been tested (14 Dec 2026)

- Tested on every change, on Linux, Windows and macOS test machines: the whole run with made-up data and a
  stand-in for Claude (reads, build, decks, news, results, push), without PowerPoint.
- Tested on a real Mac on 10 Dec 2026: the PowerPoint finish (`finish_decks_mac.py`).
- **Not yet tested on a real laptop:** the Windows PowerPoint finish in its 14 Dec form
  (`finish_decks_windows.py`), the Windows scheduled task, Claude in Chrome driven from Windows, and the new
  Mac installer. Steps 6 (`--build`) and 8 are where each of these shows up; do not skip them.
