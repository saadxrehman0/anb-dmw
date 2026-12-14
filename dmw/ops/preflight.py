"""Machine check before a DMW run (Saad, 10 Dec 2026: a tested flow for each machine so the run never hits a blocker).
Each check prints PASS / FAIL with the fix; exit 1 on any FAIL. Run it on each machine after every setup change and
once each morning before the run (RUNBOOK-mac.md, RUNBOOK-windows.md).
Roles (TREE A2b): mac  = Saad's Mac: the whole run from 7:15 (reads, builds, PowerPoint for Mac, Desktop copies, push)
                  pc   = office PC: pulls the finals at 10:15; backup finish in PowerPoint only if the Mac fails
Usage: python3 dmw/ops/preflight.py mac|pc [--build]   (--build also rebuilds the 10 Dec audit edition end to end)"""
import importlib, os, platform, shutil, subprocess, sys, tempfile

role = sys.argv[1] if len(sys.argv) > 1 else ''
if role not in ('mac', 'pc'):
    sys.exit(__doc__)
R = []
def check(name, ok, fix=''):
    R.append(ok); print(f"{'PASS' if ok else 'FAIL'}  {name}" + ('' if ok else f'\n      fix: {fix}'))
def run(cmd, **k):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=120, **k)
        return p.returncode, (p.stdout + p.stderr).strip()
    except Exception as e:
        return 99, str(e)

osname = platform.system()
check(f'OS is {"macOS" if role == "mac" else "Windows"} ({osname})', (osname == 'Darwin') if role == 'mac' else (osname == 'Windows'),
      'run this role on its own machine')
check(f'Python 3.10+ ({sys.version.split()[0]})', sys.version_info >= (3, 10), 'install Python 3.12 or later from python.org')
mods = {'openpyxl': 'openpyxl', 'pptx': 'python-pptx', 'lxml': 'lxml'}
if role == 'mac':
    mods.update({'matplotlib': 'matplotlib', 'yfinance': 'yfinance', 'docx': 'python-docx', 'PIL': 'Pillow'})
else:
    mods.update({'win32com.client': 'pywin32'})
for m, pkg in mods.items():
    try:
        importlib.import_module(m); ok = True
    except Exception:
        ok = False
    check(f'Python package {pkg}', ok, f'{sys.executable} -m pip install --user {pkg}')

# repo: git present, on main, up to date with origin, nothing uncommitted
rc, out = run(['git', '--version'])
check('git installed', rc == 0, 'Mac: xcode-select --install; Windows: install Git for Windows')
if rc == 0:
    rc, top = run(['git', 'rev-parse', '--show-toplevel'])
    check('running inside the anb-capital clone', rc == 0 and os.path.basename(top) == 'anb-capital', 'cd into the anb-capital clone first')
    rc, out = run(['git', 'fetch', '-q', 'origin', 'main'])
    check('git fetch origin main (GitHub reachable, signed in)', rc == 0, f'git says: {out[:200]}')
    rc, br = run(['git', 'rev-parse', '--abbrev-ref', 'HEAD'])
    check(f'on branch main ({br})', br.strip() == 'main', 'git checkout main && git pull origin main')
    rc, behind = run(['git', 'rev-list', '--count', 'HEAD..origin/main'])
    check('clone up to date with main', rc == 0 and behind.strip() == '0', 'git pull origin main')
    rc, dirty = run(['git', 'status', '--porcelain'])
    check('no uncommitted changes', rc == 0 and not dirty.strip(), f'commit or stash: {dirty[:200]}')
    if role == 'mac':
        rc, out = run(['git', 'push', '--dry-run', 'origin', 'HEAD:refs/heads/dmw-preflight-test'])
        check('git push allowed (the Mac pushes the decks)', rc == 0, f'sign in to GitHub for git (gh auth login or a token): {out[:200]}')
for f in ('dmw/templates/DMW Template v2 - EN.pptx', 'dmw/templates/DMW Template v2 - AR.pptx', 'dmw/templates/dmw-en-template.html',
          'dmw/data/companies.csv', 'dmw/data/market/TASI.csv', 'dmw/history/dmw_history.sqlite'):
    check(f'repo file {f}', os.path.exists(f), 'git pull origin main')

if role == 'mac':
    check('bash available (run.sh)', shutil.which('bash') is not None, 'bash ships with macOS')
    rc, out = run(['claude', '--version'])
    check(f'Claude Code CLI installed ({out[:40]})', rc == 0, 'install Claude Code; then run claude and /login')
    rc2, out2 = run(['claude', '--help'])
    check('claude CLI takes --effort (TREE R2: every stage pinned to medium)', rc2 == 0 and '--effort' in out2,
          'update Claude Code (claude update); the run passes --effort medium to every stage')
    if rc == 0:
        rc, out = run(['claude', '-p', 'Reply with the single word ok', '--model', 'claude-haiku-5-5'])
        check('Claude Code signed in (answers a prompt)', rc == 0 and 'ok' in out.lower(),
              f'run claude, then /login (the 9 Dec run stopped on an expired login): {out[-200:]}')
    import glob as _g
    fl = ' '.join(os.path.basename(f).lower() for d in ('/Library/Fonts', os.path.expanduser('~/Library/Fonts'),
                  '/Applications/Microsoft PowerPoint.app/Contents/Resources/DFonts') for f in _g.glob(d + '/*'))
    for font, key in (('Segoe UI', 'segoeui'), ('Arial Nova Cond', 'arialnovacond'), ('anb Apercu', 'anbapercu')):
        check(f'font {font} installed (deck text, PDFs)', key in fl, 'install it from the fonts folder on Saad\'s personal Google Drive into ~/Library/Fonts')
    check('PowerPoint for Mac installed (slides 4-5, PDFs)', os.path.isdir('/Applications/Microsoft PowerPoint.app'), 'install Microsoft PowerPoint for Mac')
    try:
        import urllib.request
        u = urllib.request.urlopen('https://query1.finance.yahoo.com/v8/finance/chart/%5EGSPC?range=5d&interval=1d', timeout=20)
        check('Yahoo chart API reachable (run.sh --live)', u.status == 200, 'check the network / VPN')
    except Exception as e:
        fix = ('python.org Python has no root certificates: run "/Applications/Python '
               f'{sys.version_info.major}.{sys.version_info.minor}/Install Certificates.command"') if 'CERTIFICATE_VERIFY_FAILED' in str(e) else str(e)
        check('Yahoo chart API reachable (run.sh --live)', False, fix)
else:
    try:
        import win32com.client
        pp = win32com.client.Dispatch('PowerPoint.Application'); v = pp.Version
        check(f'PowerPoint opens by script (version {v})', True)
    except Exception as e:
        check('PowerPoint opens by script', False, f'install pywin32 and Office; {e}')
    fonts = os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts')
    local = os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Microsoft', 'Windows', 'Fonts')
    names = ' '.join(os.listdir(fonts) + (os.listdir(local) if os.path.isdir(local) else [])).lower()
    check('font Segoe UI installed (deck text)', 'segoeui' in names, 'install Segoe UI')
    desk = os.path.join(os.path.expanduser('~'), 'Desktop')
    try:
        t = tempfile.NamedTemporaryFile(dir=desk, prefix='dmw-preflight-', delete=True); t.close(); ok = True
    except Exception:
        ok = False
    check(f'Desktop writable ({desk})', ok, 'check the Desktop path (OneDrive may move it)')

if '--build' in sys.argv and role == 'mac':
    out_dir = tempfile.mkdtemp(prefix='dmw-preflight-')
    rc, out = run(['bash', 'dmw/audit/run.sh', '2026-12-10', '2026-12-09', out_dir])
    check('10 Dec audit edition rebuilds, tie-out 0 mismatch', rc == 0 and '0 mismatch' in out, '\n      '.join(out.splitlines()[-6:]))
    run(['git', 'checkout', '--', 'dmw/audit/2026-12-10', 'dmw/audit/data'])
    rc, out = run([sys.executable, 'dmw/audit/pptx_fill.py', f'{out_dir}/index.html', f'{out_dir}/charts', f'{out_dir}/en.pptx'])
    check('EN deck written from the page', rc == 0 and '0 TK' in out, '\n      '.join(out.splitlines()[-4:]))
print(f"\n{sum(R)} of {len(R)} checks pass" + ('' if all(R) else ' -- fix the FAIL lines before the run'))
sys.exit(0 if all(R) else 1)
