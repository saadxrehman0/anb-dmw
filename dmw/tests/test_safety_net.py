"""The morning must go on (safety patch, Atif, 23 Dec 2026): no endless writing gate, a restart that finds its step, Tadawul read
again after a refusal. Runs dmw_run.py's own functions with stand-ins for Claude and the scripts; no web page, no push."""
import datetime as dt, json, os, shutil, subprocess, sys, tempfile

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); os.chdir(REPO)
T = tempfile.mkdtemp(prefix='dmw-safety-').replace('\\', '/')
os.environ.update(HOME=T, USERPROFILE=T, DMW_HOME=T, DMW_NO_NOTIFY='1', DMW_NOW='2026-12-23 07:45')
fails = 0


def ok(name, got, want):
    global fails
    print(('ok   ' if got == want else 'FAIL ') + name + ('' if got == want else f': got {got!r}, want {want!r}')); fails += got != want


def load(*argv):
    """dmw_run.py's functions, without starting the run."""
    src = open('dmw/ops/dmw_run.py', encoding='utf-8').read(); cut = src.index('\nif not a.dry and not a.only and not a.section:\n    machine.keep_awake()')
    sys.argv = ['dmw_run.py', '--edition', '2026-12-23', '--no-wait', *argv]
    ns = {'__file__': f'{REPO}/dmw/ops/dmw_run.py', '__name__': 'dmw_run'}
    exec(compile(src[:cut], 'dmw_run.py', 'exec'), ns)
    ns['alerts'] = []; ns['alert'] = lambda s: ns['alerts'].append(s); ns['log'] = lambda s: None
    ns['NEWS'] = f'{T}/news'; ns['DATA'] = f'{T}/data'; os.makedirs(ns['NEWS'], exist_ok=True); os.makedirs(ns['DATA'], exist_ok=True)
    return ns


# 1. the gate: a script fault ends after 3 tries, failing items are rewritten until they pass
n = load(); calls = []
n['sh'] = lambda *c, **k: calls.append(c[1]) or 2
n['claude'] = lambda s, **k: calls.append(s) or 0
ok('a broken gate script: rank gives up after 3 tries, ranks nothing', (n['rank'](), calls), (None, ['dmw/news/writing_gate.py'] * 3))
ok('... and says so once', len(n['alerts']), 1)
n = load(); seq = [1, 1, 0]; calls = []
n['sh'] = lambda *c, **k: seq.pop(0) if 'writing_gate' in c[1] else calls.append(c[1]) or 0
n['claude'] = lambda s, **k: calls.append(s) or 0
n['rank']()
ok('failing items: rewritten until they pass, then ranked', calls[:3], ['rewrite', 'rewrite', 'dmw/news/rank.py'])

n = load(); rc_ = []; calls = []
n['sh'] = lambda *c, **k: rc_.append(c) or (0 if '--hold' in c else 1 if 'writing_gate' in c[1] else calls.append(c[1]) or 0)
n['claude'] = lambda s, **k: calls.append(s) or 0
n['rank']()
ok('still failing after 3 rewrites: held, and the rest is ranked', (calls[:4], '--hold' in rc_[4]), (['rewrite'] * 3 + ['dmw/news/rank.py'], True))
sys.path.insert(0, 'dmw/news'); import csv, writing_gate as wg                 # noqa: E402
E_ = '2027-01-05'; d_ = f'dmw/news/{E_}'; os.makedirs(d_, exist_ok=True)
row_ = dict(id='a', section='Corporate', triage='in', reason='', type_code='mou', text_en='good', text_ar='x')
with open(f'{d_}/items.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(row_)); w.writeheader(); w.writerows([row_, dict(row_, id='b', text_en='bad')])
keep_ = wg.check, wg.context, wg.Finals
wg.check = lambda it, F, ctx: [('length', 'too long', '')] if it['text_en'] == 'bad' else []; wg.context = lambda *a: {}; wg.Finals = lambda: None
wg.hold(E_); ok('only the failing item is held', [(r['id'], r['triage']) for r in csv.DictReader(open(f'{d_}/items.csv', encoding='utf-8'))], [('a', 'in'), ('b', 'left out')])
ok('... and the gate then passes', wg.gate(E_)[0], True)
wg.check, wg.context, wg.Finals = keep_; shutil.rmtree(d_)

# 2. a news check that wrote nothing is read once more, then the run goes on
n = load(); calls = []
n['sh'] = lambda *c, **k: 0
n['claude'] = lambda s, **k: calls.append(s) or 0
n['news'](); ok('no item: news read twice, no loop', calls, ['news', 'news'])
r = subprocess.run([sys.executable, 'dmw/news/writing_gate.py', '2027-01-04'], capture_output=True, text=True, encoding='utf-8')
ok('the gate with no news folder passes', r.returncode, 0); shutil.rmtree('dmw/news/2027-01-04', ignore_errors=True)
env = dict(os.environ, PYTHONPATH=T); open(f'{T}/history_check.py', 'w').write('')
r = subprocess.run([sys.executable, '-c', "import sys; sys.argv=['g','x']; sys.path.insert(0,'dmw/news'); import writing_gate as g; g.gate=lambda e: 1/0; g.main(['x'])"], capture_output=True, text=True)
ok('a fault in the gate is exit 2, not a failing item', r.returncode, 2)


# 3. restart: the right step, also the second one of its name; an unknown step starts nothing
def steps(frm):
    n = load('--from', frm); done = []
    for f in ('wait_until', 'build', 'decks', 'calendar_again', 'ask_consensus', 'inbox', 'rank', 'save_after', 'tadawul_again', 'catchup', 'run_section'):
        n[f] = lambda *a, **k: 0
    n['sh'] = lambda *c, **k: 0; n['claude'] = lambda *a, **k: 0; n['news'] = lambda *a, **k: 0
    n['results_day'] = lambda: False
    n['finals'] = lambda r: done.append('finals') and 0
    n['log'] = lambda s: s.startswith('step ') and done.append(s.split()[1])
    return n['main'](), done, n
rc, done, n = steps('decks#2')
ok('restart at the second deck step', (rc, done[0], done.count('decks'), done[-1]), (None, 'decks', 1, 'finals'))
ok('restart at the first', steps('decks')[1].count('decks'), 2)
rc, done, n = steps('writing gate (before ranking)')
ok('an unknown step starts nothing and says so', (rc, done, len(n['alerts'])), (2, [], 1))
n = load(); n['sh'] = lambda *c, **k: 1 / 0; n['STEP']['now'] = 'news#2'
try: n['writing_gate']('x')
except ZeroDivisionError: pass
ok('inside the gate a restart still goes back to its step', n['STEP']['now'], 'news#2')

# 4. Tadawul: tried again when parts are missing, spaced, never after 9:45, not at all when all is read
def again(clock, last=None, have=()):
    os.environ['DMW_NOW'] = f'2026-12-23 {clock}'; n = load(); got = []
    shutil.rmtree(n['DATA']); os.makedirs(n['DATA'])
    for f in have: open(f"{n['DATA']}/{n['TASI_PARTS'][f]}", 'w').write('{}')
    n['sections'].load = lambda w: {'tasi': {'last': last}} if last else {}
    n['run_section'] = lambda k, **kw: got.append(k) or 0
    n['tadawul_again'](); return got
ALL = ('dd_en', 'dd_ar', 'nomu', 'ip_en', 'ip_ar')
ok('refused at 7:15: read again at 7:45', again('07:45', '07:15'), ['tasi'])
ok('8:00 is too soon after 7:45', again('08:00', '07:45'), [])
ok('8:30 tries again', again('08:30', '07:45'), ['tasi'])
ok('only the sector pages missing: tried again', again('08:30', '07:45', ('dd_en', 'dd_ar', 'nomu')), ['tasi'])
ok('all read: no request', again('08:30', '07:15', ALL), [])
ok('after 9:45: no request', again('10:00', '09:00'), [])

# 5. the sector pages saved on their own are checked against the close already saved
M = '2026-12-22'; raw = {}
O = f'{T}/dmw/extracts/{M}'
src = open('dmw/readers/tadawul_save.py', encoding='utf-8').read()
i = src.index("d = data.get('ip_en')"); block = src[i:src.index("d = data.get('ip_ar')")]
def ip(tasi):
    os.makedirs(O, exist_ok=True); json.dump({'summary': [['Close', '10,000.00']]}, open(f'{O}/detailed-daily-extract.json', 'w'))
    out = []
    exec(block, dict(data={'ip_en': {'A': {'text': 'a', 'tasi': tasi}, 'B': {'text': 'b', 'tasi': tasi}}}, close=None, os=os, json=json, OUT=O, J=json.dumps,
                     alert=lambda m: out.append('alert'), put=lambda *a: out.append(a[0])))
    return out
ok('sector pages alone: saved when the TASI close agrees', ip('10,000.00'), ['indices-performance-extract.json'])
ok('... refused when it does not', ip('9,999.00'), ['alert'])

# 6. the run saves its data to main, never a code change waiting on this machine
def git(*c, cwd=f'{T}/clone'): return subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', *c], cwd=cwd, capture_output=True, text=True).stdout.strip()
git('init', '-q', '--bare', '-b', 'main', f'{T}/hub', cwd=T); git('clone', '-q', f'{T}/hub', f'{T}/clone', cwd=T); C = f'{T}/clone'
git('config', 'user.name', 't'); git('config', 'user.email', 't@t'); git('checkout', '-q', '-b', 'main')
def write(p, s): os.makedirs(os.path.dirname(f'{C}/{p}'), exist_ok=True); open(f'{C}/{p}', 'w').write(s)
write('dmw/ops/x.py', '1'); git('add', '-A'); git('commit', '-qm', 'a'); git('push', '-q', 'origin', 'main'); git('fetch', '-q')
os.environ['DMW_NOW'] = '2026-12-23 09:50'; n = load(); n['REPO'] = C; n['market_csv'].guard = lambda: []
write('dmw/data/market/t.csv', '1'); ok('data alone goes to main', (n['save_data'](), git('rev-parse', 'HEAD') == git('rev-parse', 'main', cwd=f'{T}/hub')), (0, True))
write('dmw/ops/x.py', '2'); git('commit', '-qam', 'code'); write('dmw/data/market/t.csv', '2'); before = git('rev-parse', 'main', cwd=f'{T}/hub')
ok('with a code change waiting nothing goes to main, and it says so', (n['save_data'](), git('rev-parse', 'main', cwd=f'{T}/hub') == before, 'dmw/ops/x.py' in ' '.join(n['alerts'])), (1, True, True))
shutil.rmtree(T, ignore_errors=True)
print('ALL PASS' if not fails else f'{fails} FAILED'); sys.exit(bool(fails))
