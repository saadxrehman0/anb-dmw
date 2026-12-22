"""Fictional whole-run test (Saad, 11 Dec 2026: "all that needs to be tested, test using fictional scenario and data").
Runs dmw/ops/dmw_run.py start to finish with a stand-in for `claude` (dmw/tests/fake_claude.py) in a throwaway clone
whose origin is a local bare repo, with the home folder and Desktop in the test folder: nothing reaches GitHub, the real
Desktop or ~/dmw-work. Works the same on macOS, Windows and Linux.
Usage: python3 dmw/tests/run_fictional.py <scenario> [test dir] [edition date, default 2026-12-13]
  scenario: noresults | results (result found 10:00-10:15) | morning (result in the 8:30 check) | sitedown | inbox
Env: DMW_CLAUDE_STDIN=1 sends the prompt to the stand-in on stdin (the Windows .cmd launcher path)."""
import json, os, shutil, stat, subprocess, sys, tempfile

if len(sys.argv) < 2:
    sys.exit(__doc__)
SCEN = sys.argv[1]
T = os.path.join(os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.path.join(tempfile.gettempdir(), 'dmw-e2e')), SCEN).replace('\\', '/')
ED = sys.argv[3] if len(sys.argv) > 3 else '2026-12-13'
for s in (sys.stdout, sys.stderr):
    s.reconfigure(encoding='utf-8', errors='replace')


def git(*c, cwd=None, check=True):
    return subprocess.run(['git', *c], cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace', check=check)


def rmtree(p):
    def on_err(fn, path, _exc):                       # Windows: git objects are read-only
        os.chmod(path, stat.S_IWRITE); fn(path)
    if os.path.exists(p):
        shutil.rmtree(p, onerror=on_err)


SRC = git('rev-parse', '--show-toplevel').stdout.strip()
rmtree(T); os.makedirs(f'{T}/home/Desktop')
git('clone', '-q', '--bare', SRC, f'{T}/origin.git')
git('push', '-q', '-f', f'{T}/origin.git', 'HEAD:refs/heads/main', cwd=SRC)
git('clone', '-q', '-b', 'main', f'{T}/origin.git', f'{T}/repo')
R = f'{T}/repo'
rmtree(f'{R}/dmw/news/{ED}')
ident = (('user.email', 'test@example.invalid'), ('user.name', 'test'), ('core.autocrlf', 'false'))
for k, v in ident:
    git('config', k, v, cwd=R)
if SCEN in ('inbox', 'results'):      # Saad's change sent in the chat, saved by a thread to dmw-runs
    C = f'{T}/inbox-clone'            # made in a second clone, so the run's own clone stays on main with a clean tree
    git('clone', '-q', f'{T}/origin.git', C)
    for k, v in ident:
        git('config', k, v, cwd=C)
    git('checkout', '-q', '--orphan', 'dmw-runs', cwd=C); git('rm', '-rqf', '.', cwd=C)
    os.makedirs(f'{C}/runs/{ED}/inbox')
    with open(f'{C}/runs/{ED}/inbox/changes.txt', 'w', encoding='utf-8', newline='\n') as f:
        f.write('Slide 1 corporate item 2: say "24-month" not "24 months"\n')
    git('add', f'runs/{ED}/inbox', cwd=C); git('commit', '-qm', f'inbox {ED}', cwd=C); git('push', '-q', '-f', 'origin', 'dmw-runs', cwd=C)   # -f: the source repo may already hold a dmw-runs branch
FS, FF = SCEN, ''
if SCEN == 'sitedown':
    FS, FF = 'noresults', 'sitedown'
if SCEN == 'inbox':
    FS = 'noresults'
home = f'{T}/home'
env = dict(os.environ, HOME=home, USERPROFILE=home, DMW_HOME=home, DMW_NO_NOTIFY='1', DMW_NO_POWERPOINT='1', FAKE_SCEN=FS, FAKE_FAIL=FF, DMW_NOW=f'{ED} 10:30',
           PYTHONUTF8='1', PYTHONIOENCODING='utf-8', DMW_CLAUDE=json.dumps([sys.executable, f'{SRC}/dmw/tests/fake_claude.py']))
with open(f'{T}/run.out', 'w', encoding='utf-8') as out:
    try:                                          # the test clock stands still, so a refused item would be rewritten for ever
        rc = subprocess.run([sys.executable, 'dmw/ops/dmw_run.py', '--edition', ED, '--no-wait'], cwd=R, env=env, stdout=out, stderr=subprocess.STDOUT, timeout=1500).returncode
    except subprocess.TimeoutExpired:
        rc = 'none: stopped after 25 minutes'
with open(f'{T}/run.out', 'a', encoding='utf-8') as out:
    out.write(f'exit {rc}\n')
keys = ('step ', 'ALERT', 'results day', 'result found', 'decks made', 'inbox:', 'pushed', 'run done', 'exit')
print(f'== {SCEN}: steps and alerts')
for line in open(f'{T}/run.out', encoding='utf-8', errors='replace'):
    if any(k in line for k in keys):
        print(line.rstrip('\n'))
print('== Desktop'); print('\n'.join(sorted(os.listdir(f'{home}/Desktop'))))
print('== main after the run')
print('  ' + git('log', '-1', '--format=%s', 'main', cwd=f'{T}/origin.git').stdout.strip())
print('  branch: ' + git('rev-parse', '--abbrev-ref', 'HEAD', cwd=R).stdout.strip())
dirty = [l for l in git('status', '--porcelain', cwd=R).stdout.splitlines() if l.strip()]
print(f'  uncommitted: {len(dirty)}'); print(''.join(f'    {l}\n' for l in dirty), end='')
print('== dmw-runs')
print(''.join(f'  {l}\n' for l in git('ls-tree', '-r', '--name-only', 'dmw-runs', cwd=f'{T}/origin.git', check=False).stdout.splitlines()), end='')
print('== news')
N = f'{R}/dmw/news/{ED}'
print('\n'.join(sorted(os.listdir(N))) if os.path.isdir(N) else '')
if os.path.exists(f'{N}/results.csv'):
    for line in open(f'{N}/results.csv', encoding='utf-8'):
        print(','.join(line.rstrip('\n').split(',')[:12]))
if os.path.exists(f'{N}/changes-done.txt'):
    print(open(f'{N}/changes-done.txt', encoding='utf-8').read(), end='')
