"""The folder the finals are sent from: a checkout of branch dmw-runs in ~/dmw-work/<edition>/dmw-runs (22 Dec 2026).
It holds the branch's files without holding the branch (detached), so an earlier day's folder never blocks today's: git lets
only one folder hold a branch, and on 22 Dec the folder of 21 Dec still had it, so the push failed."""
import datetime as dt, os, shutil, subprocess

BRANCH = 'dmw-runs'


def git(cwd, *c):
    return subprocess.run(['git', '-C', cwd, *c], capture_output=True, text=True, encoding='utf-8', errors='replace')


def open_tree(repo, tmp):
    """Make tmp ready to add files to. Returns '' or what went wrong."""
    if os.path.isdir(tmp) and not os.path.exists(f'{tmp}/.git'):             # left by a run whose checkout failed: kept, out of the way
        os.rename(tmp, f'{tmp}-left-{dt.datetime.now():%H%M%S}')
    if os.path.isdir(tmp):
        return ''
    git(repo, 'worktree', 'prune')                                           # day folders deleted by hand
    if git(repo, 'fetch', 'origin', BRANCH).returncode == 0:
        r = git(repo, 'worktree', 'add', '--detach', tmp, f'origin/{BRANCH}')
        return r.stderr[-300:] if r.returncode else ''
    if git(repo, 'ls-remote', '--exit-code', 'origin', 'HEAD').returncode:    # no answer is not the same as no branch
        return 'GitHub could not be reached'
    r = git(repo, 'worktree', 'add', '--detach', tmp, 'HEAD')                 # first run: start the branch empty
    if r.returncode:
        return r.stderr[-300:]
    git(tmp, 'checkout', '-q', '--orphan', f'{BRANCH}-first'); git(tmp, 'rm', '-rq', '--cached', '.')
    for x in os.listdir(tmp):
        if x != '.git':
            p = os.path.join(tmp, x); shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    return ''


def send(tmp, path, message):
    """Commit path and push it to the branch, on top of whatever is there now. Returns '' or what went wrong."""
    git(tmp, 'add', '-A', path)
    if git(tmp, 'diff', '--cached', '--quiet').returncode:
        r = git(tmp, 'commit', '-m', message)
        if r.returncode:
            return 'commit: ' + (r.stderr or r.stdout)[-300:]
    if git(tmp, 'fetch', 'origin', BRANCH).returncode == 0:
        r = git(tmp, 'rebase', 'FETCH_HEAD')
        if r.returncode:
            git(tmp, 'rebase', '--abort'); return 'another machine changed the same files: ' + (r.stderr or r.stdout)[-300:]
    r = git(tmp, 'push', 'origin', f'HEAD:refs/heads/{BRANCH}')
    return r.stderr[-300:] if r.returncode else ''
