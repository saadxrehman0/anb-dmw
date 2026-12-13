"""Run watchdog (TREE A2b fixed action 4; Saad, 13 Dec 2026 call 19). launchd starts it every 5 minutes, 7:15 to 10:50 PKT
on run days (dmw/ops/mac/com.anbcapital.dmw-watchdog.plist).
IF today's run wrote a heartbeat, has not logged "run done", its process is gone and the heartbeat is over 6 minutes old
(a crash, or the Mac slept): restart it once from the step it was on (~/dmw-work/<edition>/restarted marks the one restart).
IF it already restarted once: ALERT line in the run log (the run companion posts it in the project chat) and a Mac
notification; the run is not started again.
Usage: python3 dmw/ops/watchdog.py [--edition YYYY-MM-DD]"""
import datetime as dt, json, os, shutil, subprocess, sys

PKT = dt.timezone(dt.timedelta(hours=5))
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
now = dt.datetime.fromisoformat(os.environ['DMW_NOW']).replace(tzinfo=PKT) if os.environ.get('DMW_NOW') else dt.datetime.now(PKT)
ED = sys.argv[sys.argv.index('--edition') + 1] if '--edition' in sys.argv else now.strftime('%Y-%m-%d')
W = os.path.expanduser(f'~/dmw-work/{ED}')
hb, logf = f'{W}/heartbeat.json', f'{W}/log.txt'
if not os.path.exists(hb) or (os.path.exists(logf) and 'run done' in open(logf, encoding='utf-8').read()):
    sys.exit(0)                                                   # no run today, or it finished
h = json.load(open(hb))
try:
    os.kill(h['pid'], 0); alive = True
except OSError:
    alive = False
age = (now - dt.datetime.fromisoformat(h['time'])).total_seconds()
if alive or age < 360:
    sys.exit(0)


def note(s):
    with open(logf, 'a', encoding='utf-8') as f:
        f.write(f'{now:%H:%M:%S} {s}\n')
    print(s)


if os.path.exists(f'{W}/restarted'):
    if not os.path.exists(f'{W}/watchdog-alerted'):
        open(f'{W}/watchdog-alerted', 'w').write(now.isoformat())
        msg = f'run is down at step {h["step"]} after its one restart; other sections need you'
        note('ALERT ' + msg)
        if shutil.which('osascript'):
            subprocess.run(['osascript', '-e', 'on run argv', '-e', 'display notification (item 1 of argv) with title "DMW run"',
                            '-e', 'end run', msg], check=False, capture_output=True)
    sys.exit(0)
open(f'{W}/restarted', 'w').write(now.isoformat())
note(f'watchdog: heartbeat stopped {int(age // 60)} min ago at step {h["step"]}; restarting once from that step')
subprocess.Popen((['caffeinate', '-dimsu'] if shutil.which('caffeinate') else []) + [sys.executable, f'{REPO}/dmw/ops/dmw_run.py', '--edition', ED, '--from', h['step']],
                 cwd=REPO, env=dict(os.environ, DMW_RESTARTED='1'), start_new_session=True,
                 stdout=open(f'{W}/restart.log', 'a'), stderr=subprocess.STDOUT)
