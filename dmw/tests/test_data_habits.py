"""The data habits (Saad, 15 Dec 2026): one check before any row goes into a market table, saved readings never overwritten,
every correction logged. In a throwaway clone. Real days are taken out and added again by the run's own scripts: the tables
must come back exactly as they were. Run: python3 dmw/tests/test_data_habits.py"""
import csv, datetime as dt, glob, json, os, subprocess, sys, tempfile, types

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')).replace('\\', '/')
T = tempfile.mkdtemp(prefix='dmw-habits-').replace('\\', '/'); R = f'{T}/repo'; os.environ['DMW_NOW'] = '2026-12-15 21:00'
git = lambda *c, cwd=R: subprocess.run(['git', *c], cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace', check=True).stdout
git('clone', '-q', REPO, R, cwd=T)
for k, v in (('user.email', 'test@example.invalid'), ('user.name', 'test'), ('core.autocrlf', 'false')):
    git('config', k, v)
git('rm', '-rq', '--cached', '.'); git('reset', '-q', '--hard')
for p in git('ls-files', '-z', '--cached', cwd=REPO).split('\0'):          # the code being tested: the working tree, not the last commit
    if (p.endswith('.py') or p == 'dmw/data/corrections.csv') and os.path.exists(f'{REPO}/{p}'):
        os.makedirs(os.path.dirname(f'{R}/{p}') or R, exist_ok=True); open(f'{R}/{p}', 'wb').write(open(f'{REPO}/{p}', 'rb').read())
os.chdir(R); sys.path[:0] = [f'{R}/dmw/lib', f'{R}/dmw/readers', f'{R}/dmw/build']
import market_csv as m, readings                                            # noqa: E402
ENV = dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8')


def py(*a, rc=0, stdin=None):
    r = subprocess.run([sys.executable, *a], capture_output=True, text=True, encoding='utf-8', errors='replace', env=ENV, input=stdin)
    assert rc is None or r.returncode == rc, (a, r.returncode, r.stdout[-1500:], r.stderr[-1500:])
    return r.stdout


text = lambda p: open(p, encoding='utf-8', newline='').read()
table = lambda n: text(f'{m.MARKET}{n}.csv')

# ---------------------------------------------------------------- 1. the one check
H = ['Date', 'Open', 'Close']; B = [['2026-12-09', '1', '100.00'], ['2026-12-10', '1', '101.00']]        # Wed, Thu
say = lambda date, v, body=B, **k: m.check(H, body, 'Close', date, v, **k)
assert say('2026-12-13', '102.5', prev='101.00') == '' and say('2026-12-13', '102.5', change='1.5') == ''
assert say('2026-12-13', '101', change='-') == '', 'an unchanged index prints "-"'
for date, v, k, want in (('2026-12-11', '102', {'prev': 101}, 'not a Tadawul session'),                 # Friday
                         ('2026-12-16', '102', {'prev': 101}, 'in the future'),
                         ('13/12/2026', '102', {'prev': 101}, 'is not a date'),
                         ('2026-12-13', '102', {'prev': 101, 'latest': '2026-12-10'}, 'after the day being read'),
                         ('2026-12-13', 'n/a', {'prev': 101}, 'is not a number'),
                         ('2026-12-14', '102', {'prev': 101}, 'gap: no row for 2026-12-13'),
                         ('2026-12-13', '102', {'prev': 101.01}, 'does not match the table'),
                         ('2026-12-13', '102', {'change': '1.5'}, 'does not match the table'),
                         ('2026-12-13', '102', {}, 'cannot be tested'),
                         ('2026-12-10', '102', {'prev': 100}, 'already holds 101.00, kept')):
    assert want in say(date, v, **k), (date, v, k, say(date, v, **k))
assert say('2026-12-10', '101', prev=100) == 'same'
assert 'has 2 rows' in say('2026-12-10', '101', B + [B[-1]], prev=100)
G = ['Date', 'S&P 500', 'ADX']; GB = [['2026-12-10', '7000', '10000']]
assert m.check(G, GB, 'S&P 500', '2026-12-11', 7010, prev=7000) == ''
assert 'gap: no row for 2026-12-11' in m.check(G, GB, 'S&P 500', '2026-12-14', 7010, prev=7000, missed=['2026-12-11'])
assert 'Sunday, when ADX does not trade' in m.check(G, GB, 'ADX', '2026-12-13', 10001, prev=10000)

# every figure of 2026 through the check, as if it came in today: only the two Friday P/E dates are refused
n, no = 0, []
for p in sorted(glob.glob(m.MARKET + '*.csv')):
    name = os.path.basename(p)[:-4]; hdr, body = m.load(name)
    for col in (['Close'] if 'Close' in hdr else hdr[1:]):
        i = hdr.index(col); rows = [r for r in body if r[i].strip()]
        for a, b in zip(rows, rows[1:]):
            if '2026-01-01' <= b[0] <= '2026-12-14':
                n += 1; why = m.check(hdr, [a], col, b[0], b[i], prev=a[i])
                if why: no.append((name, b[0], why))
assert n > 18000 and {x[:2] for x in no} <= {('TASI valuation', '2026-10-09'), ('TASI valuation', '2026-11-13')}, no[:5]
print(f'1. {n} figures of 2026 replayed, {len(no)} refused: ' + '; '.join(f'{a} {b}' for a, b, _ in no))


# ---------------------------------------------------------------- real days, taken out and added again
def cut(day):
    for p in glob.glob(m.MARKET + '*.csv'):
        name = os.path.basename(p)[:-4]; hdr, body = m.load(name); m.save(name, hdr, [r for r in body if r[0] < day])


names = [os.path.basename(p)[:-4] for p in glob.glob(m.MARKET + '*.csv')]; was = {x: table(x) for x in names}
T24 = [x for x in names if 'Close' in m.load(x)[0]]
cut('2026-12-14')
assert 'appended 2026-12-14 to 24 CSVs' in py('dmw/build/append.py', '2026-12-14')
kept = lambda t: [[r[i] for i in (0, 4, 5, 6)] for r in csv.reader(t.splitlines()) if r[0] <= '2026-12-14' or r[0] == 'Date']   # Date Close Volume Value, to the day added back: Open High Low Trades are no longer written (21 Dec 2026)
assert all(kept(table(x)) == kept(was[x]) for x in T24), [x for x in T24 if kept(table(x)) != kept(was[x])]
o = py('dmw/build/append.py', '2026-12-14'); assert '24 already had the identical row' in o and all(kept(table(x)) == kept(was[x]) for x in T24)
o = py('dmw/build/append_global.py', '2026-12-14', '2026-12-14')
assert 'ADX 2026-12-15 not written: wrong date' in o, o                      # real: Yahoo gave ADX's 14 Dec close dated 15 Dec
assert table('FX') == ''.join(l for l in was['FX'].splitlines(True) if l[:10] < '2026-12-14' or l.startswith('Date')), 'FX is no longer written'
for x in ('Global indices', 'Commodities', 'US rates', 'KSA rates'):
    h, b = m.load(x); w = {r[0]: r for r in csv.reader(was[x].splitlines())}
    assert any(r[0] == '2026-12-14' for r in b), x
    for r in b:
        # MSCI World was typed from Bloomberg until 16 Dec 2026 (4510.94); Yahoo gives one decimal (4510.9)
        same = lambda i, v: v == w[r[0]][i] or (h[i] == 'MSCI World' and w[r[0]][i] and abs(float(v) - float(w[r[0]][i])) <= 0.06)
        assert all(same(i, v) for i, v in enumerate(r) if v), (x, r, w[r[0]])
print('2. 14 Dec taken out of all the tables and added again from the saved readings: the 24 Tadawul tables are the same in Date, Close, Volume and Value; FX is not written')
# a day missing: nothing of the next day goes in
for x in names: open(f'{m.MARKET}{x}.csv', 'w', encoding='utf-8', newline='').write(was[x])
cut('2026-12-13'); o = py('dmw/build/append.py', '2026-12-14')
assert 'appended 2026-12-14 to 0 CSVs' in o and o.count('ALERT') == 24 and o.count('gap: no row for 2026-12-13') == 24, o
print('3. with 13 Dec missing, all 24 rows of 14 Dec stay out, one ALERT each')
for x in names: open(f'{m.MARKET}{x}.csv', 'w', encoding='utf-8', newline='').write(was[x])

# ---------------------------------------------------------------- 2. readings
D = f'dmw/extracts/2026-12-15'; y = f'{D}/made-up.json'
J = lambda v, t: json.dumps({'source': f'a page, read {t}', 'time_read': t, 'rows': {'A': v}})
assert readings.save(y, J(1, '07:15')) == (y, 'new') and readings.save(y, J(1, '08:00')) == (y, 'same')
assert readings.save(y, J(2, '09:00')) == (f'{D}/made-up-2.json', 'differs') and text(y) == J(1, '07:15') and readings.latest(y) == f'{D}/made-up-2.json'
# Yahoo: the afternoon pull of 15 Dec 2026, which replaced the morning's
sys.modules.setdefault('yfinance', types.ModuleType('yfinance')); import yahoo_pull, append_global   # noqa: E402
row = lambda c, st='OK', **k: dict(csv='Global indices', column='DAX', ticker='^GDAXI', close=c, yahoo_prev=10.0, status=st, **k)
Y = f'{D}/yahoo-made-up.json'; am = {'market_date': '2026-12-14', 'rows': {'DAX': row(11.0), 'ADX': row(5.0, 'TK: session not ended')}}
assert yahoo_pull.store(Y, am) == Y; first = text(Y)
assert yahoo_pull.store(Y, {'market_date': '2026-12-14', 'rows': {'DAX': row(11.0), 'ADX': row(6.0, 'TK: Yahoo prev')}}) == Y and text(Y) == first and len(readings.versions(Y)) == 1
assert yahoo_pull.store(Y, {'market_date': '2026-12-14', 'rows': {'DAX': row(11.0), 'ADX': row(6.0)}}).endswith('-2.json') and text(Y) == first
# a row the reader refused is an ALERT too, while its cell is empty
h, b = m.load('Global indices'); m.save('Global indices', h, [x for x in b if x[0] < '2026-12-14'])
Z = 'dmw/extracts/2026-12-14/yahoo-extract.json'; s = text(Z); j = json.loads(s); j['rows']['Hang Seng'].update(close=1.0, yahoo_prev=5.0, status='TK: Yahoo prev 5.0 != CSV 22227.41 (2026-12-11)')
open(Z, 'w', encoding='utf-8', newline='').write(json.dumps(j)); o = py('dmw/build/append_global.py', '2026-12-14', '2026-12-14')
assert 'ALERT Global indices/Hang Seng 2026-12-14 not written: Yahoo prev 5.0' in o, o
open(Z, 'w', encoding='utf-8', newline='').write(s); open(m.MARKET + 'Global indices.csv', 'w', encoding='utf-8', newline='').write(was['Global indices'])
# a day a run missed is filled before the new one
got = list(append_global.yahoo(row(13.0, missed={'2026-12-11': 11.5, '2026-12-10': 11.0}), '2026-12-14'))
assert [(g[3], g[4], g[5]) for g in got] == [('2026-12-10', 11.0, 10.0), ('2026-12-11', 11.5, 11.0), ('2026-12-14', 13.0, 11.5)], got


# Tadawul read twice
def pull(close, t):
    d = {'nomu': {'date': '2026/12/15', 'title': 'Nomu', 'summary': [['Open', '1'], ['High', '2'], ['Low', '1'], ['Close', close], ['Change', '0.5'], ['Volume Traded', '9'], ['Value Traded (SAR)', '8'], ['No. of Trades', '7']]}}
    h = 0x811c9dc5
    for b in json.dumps(d, ensure_ascii=False, separators=(',', ':')).encode():
        h = ((h ^ b) * 0x01000193) & 0xffffffff
    open(f'{T}/raw.json', 'w', encoding='utf-8').write(json.dumps({'hash': h, 'err': {}, 'data': d, 't': t}))


out = f'{T}/tad/'; N = out + 'nomu-detailed-daily-sme.txt'
pull('21,221.81', 1); assert 'saved nomu' in py('dmw/readers/tadawul_save.py', '2026-12-15', f'{T}/raw.json', '--out', out); first = text(N)
open(N, 'w', encoding='utf-8', newline='').write(first.replace('read 2', 'read 1'))      # read at another time
first = text(N)
pull('21,221.81', 2); o = py('dmw/readers/tadawul_save.py', '2026-12-15', f'{T}/raw.json', '--out', out); assert 'same figures' in o and 'ALERT' not in o, o
pull('21,300.00', 3); o = py('dmw/readers/tadawul_save.py', '2026-12-15', f'{T}/raw.json', '--out', out, rc=1)
assert 'ALERT nomu' in o and text(N) == first and '21,300.00' in text(out + 'nomu-detailed-daily-sme-2.txt'), o
print('4. a second read: same figures save nothing and raise no alert; other figures are saved beside the first, with an ALERT')

# ---------------------------------------------------------------- 3. corrections and the guard
git('add', '-A'); git('commit', '-qm', 'start'); guard = lambda: py('dmw/lib/market_csv.py', 'guard', rc=None)
assert 'every change is logged' in guard()
lines = len(text(m.LOG).splitlines())
py('dmw/lib/market_csv.py', 'correct', 'Commodities', '2026-12-14', 'Gold', '1.5', '--source', 'made-up page', '--reason', 'test')
log = list(csv.DictReader(open(m.LOG, encoding='utf-8'))); g = log[-1]
old = {r['Date']: r for r in csv.DictReader(was['Commodities'].splitlines())}['2026-12-14']['Gold']
assert len(text(m.LOG).splitlines()) == lines + 1 and (g['date'], g['series'], g['old_value'], g['new_value'], g['source'], g['reason']) == ('2026-12-14', 'Commodities / Gold', old, '1.5', 'made-up page', 'test'), g
assert 'every change is logged' in guard()
r = subprocess.run([sys.executable, 'dmw/lib/market_csv.py', 'correct', 'FX', '2026-12-14', 'USDSAR', '9', '--source', 'x', '--reason', ' '], capture_output=True, env=ENV)
assert r.returncode and table('FX') == was['FX'], 'a correction with no reason'
git('add', '-A'); git('commit', '-qm', 'corrected')
open(m.MARKET + 'FX.csv', 'w', encoding='utf-8', newline='').write(was['FX'].replace('3.7537', '3.9999')); assert 'changed from 3.7537 to 3.9999 with no line' in guard()
git('checkout', '-q', '.'); h, b = m.load('TASI'); m.save('TASI', h, b[:-2] + b[-1:]); assert 'removed' in guard(); git('checkout', '-q', '.')
e = 'dmw/extracts/2026-12-14/yahoo-extract.json'; s = text(e); open(e, 'w', encoding='utf-8', newline='').write(s.replace('OK', 'NO', 1)); assert 'a saved reading was overwritten' in guard(); git('checkout', '-q', '.')
open(m.LOG, 'w', encoding='utf-8', newline='').write(m.LOG); assert 'only added to' in guard(); git('checkout', '-q', '.')
py('dmw/lib/readings.py', 'use', f'{D}/made-up-2.json', '--reason', 'the page was corrected')
assert json.loads(text(y))['rows'] == {'A': 2} and text(f'{D}/made-up-replaced-1.json') == J(1, '07:15') and 'every change is logged' in guard()
print('5. corrections are logged; a hand edit, a removed row, an overwritten reading and a changed log are each caught')
# 6. one master copy: the history database holds no market figure (dmw/tests/test_history_clean.py checks the rest of it)
import sqlite3
c = sqlite3.connect('file:dmw/history/dmw_history.sqlite?mode=ro', uri=True); names = {r[0] for r in c.execute("select name from sqlite_master where name not like 'sqlite_%'")}; c.close()
assert names == {'editions', 'types', 'news', 'results', 'calendar'}, names
print('6. one master copy: no market figure in the history database')
print('ALL PASS')
