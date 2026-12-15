"""Work done outside a full run reaches GitHub (Saad, 15 Dec 2026): a section button, one step on its own and a catch-up each
save the run's data to main when they end; a dry run saves nothing; code being edited is never swept in. Throwaway clone with
a local origin and a stand-in for claude. Run: python3 dmw/tests/test_save_after.py"""
import json, os, subprocess, sys, tempfile

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')).replace('\\', '/')
T = tempfile.mkdtemp(prefix='dmw-save-').replace('\\', '/'); R = f'{T}/repo'; H = f'{T}/home'; ED = '2026-12-13'
os.makedirs(f'{H}/Desktop')


def git(*c, cwd=None):
    return subprocess.run(['git', *c], cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace', check=True).stdout


git('clone', '-q', '--bare', REPO, f'{T}/origin.git'); git('push', '-q', '-f', f'{T}/origin.git', 'HEAD:refs/heads/main', cwd=REPO)
git('clone', '-q', '-b', 'main', f'{T}/origin.git', R)
for k, v in (('user.email', 'test@example.invalid'), ('user.name', 'test'), ('core.autocrlf', 'false')):
    git('config', k, v, cwd=R)
ENV = dict(os.environ, HOME=H, USERPROFILE=H, DMW_HOME=H, DMW_NO_NOTIFY='1', DMW_NO_POWERPOINT='1', FAKE_SCEN='noresults', FAKE_FAIL='',
           DMW_NOW=f'{ED} 10:30', PYTHONUTF8='1', PYTHONIOENCODING='utf-8',
           DMW_CLAUDE=json.dumps([sys.executable, f'{REPO}/dmw/tests/fake_claude.py']))
head = lambda: git('rev-parse', 'main', cwd=f'{T}/origin.git').strip()
files = lambda: git('show', '--name-only', '--format=', 'main', cwd=f'{T}/origin.git').split('\n')


def job(name, *args):
    """One job with a new reading on disk before it, as a page read leaves it. Returns (its output, whether main moved)."""
    mark = f'dmw/extracts/2026-12-10/made-up-{name}.json'
    os.makedirs(os.path.dirname(f'{R}/{mark}'), exist_ok=True); open(f'{R}/{mark}', 'w', encoding='utf-8').write('{"rows": []}')
    was = head()
    r = subprocess.run([sys.executable, 'dmw/ops/dmw_run.py', '--edition', ED, '--no-wait', *args], cwd=R, env=ENV, capture_output=True,
                       text=True, encoding='utf-8', errors='replace')
    out = r.stdout + r.stderr
    if head() != was:
        assert mark in files(), (name, files())
    return out, head() != was


code = f'{R}/dmw/lib/fmt.py'; open(code, 'a', encoding='utf-8').write('# being edited\n')      # must stay out of the data commit
out, moved = job('dry', '--section', 'comm', '--dry')
assert not moved, out[-2000:]
for name, args in (('section', ('--section', 'comm')), ('gaps', ('--only', 'gaps')), ('step', ('--only', 'asia'))):
    out, moved = job(name, *args)
    assert moved and 'run data saved to main' in out, (name, out[-3000:])
    assert 'dmw/lib/fmt.py' not in files(), (name, files())
    assert git('log', '-1', '--format=%s', 'main', cwd=f'{T}/origin.git').startswith(f'Run data {ED}')
# the live news step rebuilds the decks every few minutes: no commit each time, the finals step saves it
out, moved = job('refresh', '--only', 'decks_now')
assert not moved, out[-2000:]
# a figure changed by hand, not in the correction log: an ALERT, and that table does not go out; the rest does
f = f'{R}/dmw/data/market/FX.csv'; t = open(f, encoding='utf-8', newline='').read()
open(f, 'w', encoding='utf-8', newline='').write(t.replace('2026-12-14,3.7537', '2026-12-14,3.9999'))
out, moved = job('handedit', '--section', 'comm')
assert moved and 'FX.csv not pushed' in out and 'dmw/data/market/FX.csv' not in files(), (out[-2500:], files())
open(f, 'w', encoding='utf-8', newline='').write(t)
# GitHub cannot be reached: an ALERT, and the section still ends and gives its lock back
git('remote', 'set-url', 'origin', f'{T}/nowhere.git', cwd=R)
out, moved = job('offline', '--section', 'comm')
assert not moved and 'ALERT run data' in out and 'section comm done' in out, out[-3000:]
assert not [f for d, _, fs in os.walk(f'{H}/dmw-work') for f in fs if f == 'running.json'], 'lock left behind'
print('ALL PASS')
