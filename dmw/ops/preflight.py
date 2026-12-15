"""Machine check before a DMW run, the same command on a Mac and on Windows (Saad, 10 Dec 2026: a tested flow for each
machine so the run never hits a blocker; 14 Dec 2026: any team MacBook or Windows laptop).
Each check prints PASS / FAIL with the fix; exit 1 on any FAIL. Run it after every setup change and once each
morning before the run (dmw/docs/SETUP.md).
Roles (TREE A2b): run   the machine that makes the edition: reads, builds, PowerPoint, Desktop copies, push (default)
                  pull  a second machine that only copies the finals to its Desktop at 10:15 PKT
Usage: python3 dmw/ops/preflight.py [run|pull] [--build]
  --build also rebuilds the 10 Dec audit edition end to end and finishes one deck in PowerPoint (about 2 minutes).
  Old role names still work: mac = run, pc = pull."""
import glob, importlib, os, shutil, subprocess, sys, tempfile

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'dmw', 'lib')); sys.path.insert(0, os.path.join(REPO, 'dmw', 'ops'))
import machine                                                    # noqa: E402

machine.utf8_console()
args = [x for x in sys.argv[1:] if not x.startswith('--')]
role = {'mac': 'run', 'pc': 'pull', '': 'run'}.get(args[0] if args else '', args[0] if args else 'run')
if role not in ('run', 'pull'):
    sys.exit(__doc__)
os.chdir(REPO)
PY, WIN, MAC = machine.PY, machine.IS_WIN, machine.IS_MAC
R = []


def check(name, ok, fix=''):
    R.append(bool(ok)); print(f"{'PASS' if ok else 'FAIL'}  {name}" + ('' if ok else f'\n      fix: {fix}'), flush=True)


def run(cmd, timeout=120, **k):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=timeout, env=machine.env(), **k)
        return p.returncode, (p.stdout + p.stderr).strip()
    except Exception as e:  # noqa: BLE001
        return 99, str(e)


print(f'DMW preflight, role "{role}", {machine.OS_NAME}, repo {REPO}')
check(f'macOS or Windows ({machine.OS_NAME})', MAC or WIN, 'the run needs PowerPoint and Chrome: use a Mac or a Windows laptop')
check(f'Python 3.10+ ({sys.version.split()[0]})', sys.version_info >= (3, 10), 'install Python 3.12 or later from python.org')
mods = {'openpyxl': 'openpyxl', 'pptx': 'python-pptx', 'lxml': 'lxml'}
if role == 'run':
    mods.update({'matplotlib': 'matplotlib', 'yfinance': 'yfinance', 'docx': 'python-docx', 'PIL': 'Pillow'})
    if WIN:
        mods['win32com.client'] = 'pywin32'
for m, pkg in mods.items():
    try:
        importlib.import_module(m); ok = True
    except Exception:  # noqa: BLE001
        ok = False
    check(f'Python package {pkg}', ok, f'"{PY}" -m pip install -r requirements.txt')

if role == 'run':                                                 # the published finals feed the repeat check (TREE B5)
    sys.path.insert(0, os.path.join(REPO, 'dmw', 'news')); import close_gaps  # noqa: E402
    fd = close_gaps.finals_dir()
    check('team finals folder set and open (read only)', fd, 'write the folder that holds the yyyy folders into ~/dmw-work/finals-dir.txt, one line, and check the team drive is connected')

# repo: git present, on main, up to date with origin, nothing uncommitted
rc, out = run(['git', '--version'])
check('git installed', rc == 0, 'Mac: xcode-select --install; Windows: install Git for Windows (git-scm.com)')
if rc == 0:
    check('this folder is the DMW repo', os.path.exists('dmw/decision-tree/TREE.md') and os.path.isdir('.git'), 'clone the repo with git (dmw/docs/SETUP.md), do not copy the folder')
    rc, out = run(['git', 'fetch', '-q', 'origin', 'main'])
    check('git fetch origin main (GitHub reachable, signed in)', rc == 0, f'sign in to GitHub (gh auth login). git says: {out[:200]}')
    rc, br = run(['git', 'rev-parse', '--abbrev-ref', 'HEAD'])
    check(f'on branch main ({br})', br.strip() == 'main', 'git checkout main && git pull origin main')
    rc, behind = run(['git', 'rev-list', '--count', 'HEAD..origin/main'])
    check('clone up to date with main', rc == 0 and behind.strip() == '0', 'git pull origin main')
    rc, dirty = run(['git', 'status', '--porcelain'])
    check('no uncommitted changes', rc == 0 and not dirty.strip(), f'commit or stash: {dirty[:200]}')
    if role == 'run':
        rc, out = run(['git', 'push', '--dry-run', 'origin', 'HEAD:refs/heads/dmw-preflight-test'])
        check('git push allowed (the run pushes the decks and the day\'s data)', rc == 0,
              f'you need write access to the repo, and git signed in (gh auth login): {out[:200]}')
        rc, name = run(['git', 'config', 'user.name']); rc2, mail = run(['git', 'config', 'user.email'])
        check('git knows who commits (user.name, user.email)', bool(name.strip() and mail.strip()),
              'git config --global user.name "Your Name" && git config --global user.email "you@example.com"')
for f in ('dmw/templates/DMW Template v2 - EN.pptx', 'dmw/templates/DMW Template v2 - AR.pptx', 'dmw/templates/dmw-en-template.html',
          'dmw/data/companies.csv', 'dmw/data/market/TASI.csv', 'dmw/history/dmw_history.sqlite'):
    check(f'repo file {f}', os.path.exists(f), 'git pull origin main')

desk = machine.desktop()
try:
    t = tempfile.NamedTemporaryFile(dir=desk, prefix='dmw-preflight-', delete=True); t.close(); ok = True
except Exception:  # noqa: BLE001
    ok = False
check(f'Desktop writable ({desk})', ok, 'check the Desktop folder exists and is not read-only (OneDrive may have moved it)')

if role == 'run':
    exe, _ = machine.claude_cmd()
    check('Claude Code installed (claude on PATH)', bool(exe), 'install Claude Code (claude.com/claude-code), open a new terminal, run claude and /login')
    if exe:
        rc2, out2 = run(exe + ['--help'])
        check('claude takes --effort (TREE R2: every stage pinned to medium)', rc2 == 0 and '--effort' in out2,
              'update Claude Code (claude update); the run passes --effort medium to every stage')
        import re
        src = open('dmw/ops/dmw_run.py', encoding='utf-8').read()
        model = re.search(r"MODEL, EFFORT = '([^']+)'", src).group(1)
        rc, out = run(exe + ['-p', 'Reply with the single word ok', '--model', model], timeout=180)
        check(f'Claude Code signed in and allowed to use the run\'s model ({model})', rc == 0 and 'ok' in out.lower(),
              f'run claude, then /login; your plan must include {model}: {out[-200:]}')
    if WIN:
        check('Git Bash present (Claude Code runs its commands in it)', shutil.which('bash') is not None or
              os.path.exists(os.path.join(os.environ.get('ProgramFiles', 'C:\\Program Files'), 'Git', 'bin', 'bash.exe')),
              'install Git for Windows with the default options')
    chrome = (['/Applications/Google Chrome.app'] if MAC else
              [os.path.join(os.environ.get(v, ''), 'Google', 'Chrome', 'Application', 'chrome.exe') for v in ('ProgramFiles', 'ProgramFiles(x86)', 'LOCALAPPDATA')])
    check('Google Chrome installed (Claude in Chrome reads the pages)', any(os.path.exists(c) for c in chrome),
          'install Chrome, add the Claude extension, sign in to it (dmw/docs/SETUP.md)')
    # fonts: the two brand fonts ship in dmw/fonts/; Segoe UI and Arial Nova Cond come with Windows / Office
    dirs = (['/Library/Fonts', os.path.expanduser('~/Library/Fonts'), '/Applications/Microsoft PowerPoint.app/Contents/Resources/DFonts'] if MAC else
            [os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts'), os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Microsoft', 'Windows', 'Fonts')])
    fl = ' '.join(os.path.basename(f).lower().replace(' ', '').replace('-', '') for d in dirs for f in glob.glob(os.path.join(d, '*')))
    where = '~/Library/Fonts (double-click the file, Install Font)' if MAC else 'Windows (right-click the file, Install)'
    for font, key, src_ in (('anb Apercu', 'anbapercu', 'dmw/fonts/anbApercu-Regular.ttf in this repo'),
                            ('Apercu Arabic Pro', 'apercuarabic', 'dmw/fonts/ApercuArabic-Regular-Pro.ttf in this repo'),
                            ('Segoe UI', 'segoeui', 'it ships with Windows; on a Mac copy segoeui*.ttf from a Windows laptop (C:\\Windows\\Fonts)'),
                            ('Arial Nova Cond', 'arialnovacond', 'it ships with Office / the Windows "Pan-European Supplemental Fonts" feature; on a Mac PowerPoint downloads it as a cloud font, or copy ArialNova-Cond*.ttf')):
        check(f'font {font} installed (deck text, PDFs)', key in fl, f'install into {where}: {src_}')
    if MAC:
        check('PowerPoint for Mac installed (slides 4-5, PDFs)', any(os.path.isdir(os.path.join(d, 'Microsoft PowerPoint.app')) for d in ('/Applications', os.path.expanduser('~/Applications'))), 'install Microsoft PowerPoint for Mac')
    elif WIN:
        try:
            import win32com.client
            pp = win32com.client.Dispatch('PowerPoint.Application'); v = pp.Version
            check(f'PowerPoint opens by script (version {v})', True)
        except Exception as e:  # noqa: BLE001
            check('PowerPoint opens by script', False, f'install Microsoft PowerPoint (desktop version) and pywin32; {e}')
    try:
        import yfinance as yf                                       # the same library the run's reader uses (dmw/readers/yahoo_pull.py)
        bars = yf.Ticker('^GSPC').history(period='5d', interval='1d', auto_adjust=False)
        check('Yahoo chart API reachable (global rows)', len(bars) > 0, 'Yahoo gave no data: check the network / VPN, then try again in a few minutes')
    except Exception as e:  # noqa: BLE001
        fix = ('python.org Python on a Mac has no root certificates: run "/Applications/Python '
               f'{sys.version_info.major}.{sys.version_info.minor}/Install Certificates.command"') if 'CERTIFICATE_VERIFY_FAILED' in str(e) else str(e)
        check('Yahoo chart API reachable (global rows)', False, fix)

# the schedule: installed for this role, and still at the PKT time (a time-zone change moves it)
if MAC or WIN:
    import schedule
    for job, on, ok, text in schedule.status():
        mine = (job in ('run', 'watchdog')) == (role == 'run')
        if mine:
            check(f'schedule, {schedule.NAMES[job]}: {text}', on and ok, f'"{PY}" dmw/ops/schedule.py install {role}')
        elif on:
            check(f'schedule, {schedule.NAMES[job]}: installed, but this machine\'s role is "{role}"', False,
                  f'one machine makes the edition, another may pull: "{PY}" dmw/ops/schedule.py remove, then install {role}')

if '--build' in sys.argv and role == 'run':
    rc, d = run(['git', 'status', '--porcelain', '--', 'dmw/extracts', 'dmw/data'])
    if d.strip():                                                   # never throw away rows a run or a catch-up has not saved yet
        check('--build skipped: dmw/data or dmw/extracts holds run data not yet saved to main', False,
              'run --build before the catch-up, or after the run has saved its data (git status shows nothing)')
    else:
        out_dir = tempfile.mkdtemp(prefix='dmw-preflight-').replace('\\', '/')
        rc, out = run([PY, 'dmw/build/run.py', '2026-12-10', '2026-12-09', out_dir], timeout=600)
        check('10 Dec audit edition rebuilds, tie-out 0 mismatch', rc == 0 and '0 mismatch' in out, '\n      '.join(out.splitlines()[-6:]))
        run(['git', 'checkout', '--', 'dmw/extracts', 'dmw/data'])          # safe: both were clean before the build (checked above)
        rc, out = run([PY, 'dmw/build/pptx_fill.py', f'{out_dir}/index.html', f'{out_dir}/charts', f'{out_dir}/en.pptx'], timeout=600)
        check('EN deck written from the page', rc == 0 and '0 TK' in out, '\n      '.join(out.splitlines()[-4:]))
        rc, out = run([PY, 'dmw/output/finish_decks.py', f'{out_dir}/en.pptx', '-', f'{out_dir}/final'], timeout=600)
        check('PowerPoint finishes the deck and writes the PDF', rc == 0 and glob.glob(f'{out_dir}/final/*.pdf'), '\n      '.join(out.splitlines()[-4:]))
print(f"\n{sum(R)} of {len(R)} checks pass" + ('' if all(R) else ' -- fix the FAIL lines before the run'))
sys.exit(0 if all(R) else 1)
