"""Cloud side of the inbox (Saad, 10 Dec 2026 11:19 PM PKT): Saad sends his Technicals, Bloomberg Excel and changes
in the project chat; the project thread saves them to branch dmw-runs, runs/<edition>/inbox/, and the Mac run picks
them up every minute (dmw/ops/dmw_run.py inbox()).
Usage: python3 dmw/ops/inbox_push.py <edition> file <path> <name>      name: dmw-data-bloomberg.xlsx |
                                                                         dmw-technicals-en.pptx | dmw-technicals-ar.pptx
       python3 dmw/ops/inbox_push.py <edition> change "<Saad's words>"  appends one line to changes.txt"""
import datetime as dt, os, shutil, subprocess, sys, tempfile

ED, KIND = sys.argv[1], sys.argv[2]
NAMES = {'dmw-data-bloomberg.xlsx', 'dmw-technicals-en.pptx', 'dmw-technicals-ar.pptx'}
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
g = lambda *c, cwd=REPO: subprocess.run(['git', *c], cwd=cwd, check=True, capture_output=True, text=True, encoding='utf-8', errors='replace')
tmp = tempfile.mkdtemp()
r = subprocess.run(['git', 'fetch', 'origin', 'dmw-runs'], cwd=REPO, capture_output=True)
if r.returncode == 0:
    g('worktree', 'add', '-B', 'dmw-runs-inbox', tmp, 'origin/dmw-runs')
else:
    g('worktree', 'add', '--orphan', '-b', 'dmw-runs-inbox', tmp)
d = f'{tmp}/runs/{ED}/inbox'; os.makedirs(d, exist_ok=True)
if KIND == 'file':
    src, name = sys.argv[3], sys.argv[4]
    if name not in NAMES:
        sys.exit(f'name must be one of {sorted(NAMES)}')
    shutil.copy2(src, f'{d}/{name}'); what = name
else:
    t = dt.datetime.now(dt.timezone(dt.timedelta(hours=5))).strftime('%H:%M')
    with open(f'{d}/changes.txt', 'a', encoding='utf-8') as fh:
        fh.write(f'{t} {sys.argv[3].strip()}\n')
    what = 'change'
g('add', '-A', '.', cwd=tmp)
g('commit', '-m', f'inbox {ED}: {what}', cwd=tmp)
g('push', 'origin', 'HEAD:dmw-runs', cwd=tmp)
g('worktree', 'remove', '--force', tmp)
print(f'saved {what} to dmw-runs runs/{ED}/inbox/')
