"""Sending the finals day after day (22 Dec 2026). Throwaway repositories, nothing reaches GitHub. Run: python3 dmw/tests/test_runs_tree.py"""
import os, subprocess, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import runs_tree as t                                                        # noqa: E402

T = tempfile.mkdtemp(prefix='dmw-runs-').replace('\\', '/'); R = f'{T}/repo'
for k, v in (('GIT_AUTHOR_NAME', 'test'), ('GIT_COMMITTER_NAME', 'test'), ('GIT_AUTHOR_EMAIL', 't@example.invalid'), ('GIT_COMMITTER_EMAIL', 't@example.invalid')):
    os.environ[k] = v
run = lambda *c, cwd=T: subprocess.run(['git', *c], cwd=cwd, capture_output=True, text=True, check=True).stdout
run('init', '-q', '--bare', '-b', 'main', 'origin.git'); run('clone', '-q', 'origin.git', 'repo')
open(f'{R}/code.txt', 'w').write('x'); run('add', '.', cwd=R); run('commit', '-qm', 'a', cwd=R); run('push', '-q', 'origin', 'HEAD:main', cwd=R)
files = lambda: run('ls-tree', '-r', '--name-only', 'dmw-runs', cwd=f'{T}/origin.git').split()


def day(ed, text='deck', repo=R):
    tmp = f'{T}/work-{os.path.basename(repo)}/{ed}/dmw-runs'; os.makedirs(os.path.dirname(tmp), exist_ok=True)
    e = t.open_tree(repo, tmp); assert not e, e
    os.makedirs(f'{tmp}/runs/{ed}', exist_ok=True); open(f'{tmp}/runs/{ed}/en.txt', 'w').write(text)
    return t.send(tmp, f'runs/{ed}', f'finals {ed}')


assert day('d1') == '' and files() == ['runs/d1/en.txt'], 'first run: the branch starts with the finals only'
assert day('d2') == '' and files() == ['runs/d1/en.txt', 'runs/d2/en.txt'], "the day before's folder still there"
assert day('d2', 'changed') == '' and run('show', 'dmw-runs:runs/d2/en.txt', cwd=f'{T}/origin.git') == 'changed', 'the same day again'
assert day('d2', 'changed') == '', 'nothing new to send is not a failure'
# the state of 22 Dec: an older folder holds the branch itself, and today's folder was left without git
run('worktree', 'add', '-q', '-B', 'dmw-runs', f'{T}/old', 'origin/dmw-runs', cwd=R)
W = f'{T}/work-repo/d3'; os.makedirs(f'{W}/dmw-runs/runs/d3'); open(f'{W}/dmw-runs/runs/d3/x.txt', 'w').write('left')
assert day('d3') == '' and 'runs/d3/en.txt' in files() and 'runs/d3/x.txt' not in files()
left = [x for x in os.listdir(W) if '-left-' in x]; assert len(left) == 1 and os.path.exists(f'{W}/{left[0]}/runs/d3/x.txt'), 'kept, not deleted'
# another machine pushed in between: both stay
run('clone', '-q', 'origin.git', 'other'); assert day('d4', repo=f'{T}/other') == ''
assert day('d3', 'later') == '' and {'runs/d3/en.txt', 'runs/d4/en.txt'} <= set(files())
run('remote', 'set-url', 'origin', f'{T}/nowhere.git', cwd=R)
assert t.open_tree(R, f'{T}/off') == 'GitHub could not be reached' and t.send(f'{W}/dmw-runs', 'runs/d3', 'x'), 'offline is reported'
print('PASS finals are sent every day, whatever the day before left behind')
