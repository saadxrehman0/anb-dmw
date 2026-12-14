"""Second machine only: copy each new final from branch dmw-runs to this Desktop (TREE A2b, K3; Saad 10 Dec 2026).
Runs 10:15 to 10:50 PKT on run days, checking every 15 seconds. An older Desktop copy is moved to
Desktop/Archive/<edition>/<HHMM>/ first. Started by the schedule (dmw/ops/schedule.py install pull). Mac or Windows.
Usage: python3 dmw/ops/pull_finals.py [--edition YYYY-MM-DD] [--once]"""
import argparse, datetime as dt, hashlib, os, re, shutil, subprocess, sys, tempfile, time

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'dmw', 'lib'))
import machine                                                    # noqa: E402

machine.utf8_console()
ap = argparse.ArgumentParser(); ap.add_argument('--edition'); ap.add_argument('--once', action='store_true')
a = ap.parse_args()
now = lambda: dt.datetime.now(machine.PKT)
ED = a.edition or now().strftime('%Y-%m-%d')
END = now().replace(hour=10, minute=50, second=0, microsecond=0)
WANT = re.compile(r'(ANB Daily Market Watch - .*|EMAIL MB .*)\.(pptx|pdf|docx)$')
desk = machine.desktop()
git = lambda *c, text=True: subprocess.run(['git', *c], cwd=REPO, capture_output=True, **({'text': True, 'encoding': 'utf-8', 'errors': 'replace'} if text else {}))
md5 = lambda b: hashlib.md5(b).hexdigest()
last = ''
while True:
    git('fetch', '-q', 'origin', 'dmw-runs')
    head = git('rev-parse', 'origin/dmw-runs').stdout.strip()
    if head and head != last:
        for f in git('-c', 'core.quotepath=off', 'ls-tree', '--name-only', 'origin/dmw-runs', f'runs/{ED}/').stdout.splitlines():
            if not WANT.search(f):
                continue
            data = git('show', f'origin/dmw-runs:{f}', text=False).stdout
            if not data:
                continue
            dst = os.path.join(desk, os.path.basename(f))
            if os.path.exists(dst):
                if md5(open(dst, 'rb').read()) == md5(data):
                    continue
                arc = os.path.join(desk, 'Archive', ED, now().strftime('%H%M')); os.makedirs(arc, exist_ok=True)
                try:
                    shutil.move(dst, os.path.join(arc, os.path.basename(f)))
                except OSError as e:                    # open in PowerPoint: leave it, try again on the next change
                    print(f'{now():%H:%M:%S} ALERT {os.path.basename(f)} is open on the Desktop, not replaced: {e}', flush=True); continue
            fd, tmp = tempfile.mkstemp(dir=desk, prefix='.dmw-'); os.write(fd, data); os.close(fd); os.replace(tmp, dst)
            print(f'{now():%H:%M:%S} copied {os.path.basename(f)}', flush=True)
        last = head
    if a.once or now() >= END:
        break
    time.sleep(15)
