"""What the schedule starts (dmw/ops/schedule.py), the same on a Mac and on Windows:
  python3 dmw/ops/start.py run        git pull, then the day's run (dmw_run.py)
  python3 dmw/ops/start.py watchdog   the 5-minute heartbeat check (watchdog.py)
  python3 dmw/ops/start.py pull       copy the day's finals to this Desktop (pull_finals.py; second machine only)
Output goes to ~/dmw-work/<job>.log. Prints nothing itself, so it also works under pythonw (no console window)."""
import os, subprocess, sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'dmw', 'lib'))
import machine                                                    # noqa: E402

JOBS = {'run': 'dmw_run.py', 'watchdog': 'watchdog.py', 'pull': 'pull_finals.py'}
job = sys.argv[1] if len(sys.argv) > 1 else ''
if job not in JOBS:
    sys.exit(__doc__)
work = os.path.join(os.path.expanduser('~'), 'dmw-work'); os.makedirs(work, exist_ok=True)
quiet = {'creationflags': 0x08000000} if machine.IS_WIN else {}       # CREATE_NO_WINDOW
py = machine.PY
if machine.IS_WIN and os.path.basename(py).lower() == 'pythonw.exe':    # children need a real python.exe (they print)
    py = os.path.join(os.path.dirname(py), 'python.exe')
with open(os.path.join(work, f'{job}.log'), 'a', encoding='utf-8') as log:
    if job in ('run', 'pull'):
        try:                                                          # never wait for a password: nobody is at the keyboard
            subprocess.run(['git', 'pull', '-q', '--ff-only', 'origin', 'main'], cwd=REPO, stdout=log, stderr=log, stdin=subprocess.DEVNULL,
                           timeout=300, env=machine.env(GIT_TERMINAL_PROMPT='0', GCM_INTERACTIVE='never'), **quiet)
        except subprocess.TimeoutExpired:
            log.write('git pull timed out; starting with the clone as it is\n'); log.flush()
    rc = subprocess.run([py, os.path.join(REPO, 'dmw', 'ops', JOBS[job]), *sys.argv[2:]], cwd=REPO, stdout=log, stderr=log,
                        stdin=subprocess.DEVNULL, env=machine.env(), **quiet).returncode
sys.exit(rc)
