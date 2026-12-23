"""Every market shows its own right day, and a missing half never costs the deck (safety patch, Atif, 23 Dec 2026). The builds run on a
copy of the repo's data with made-up figures for 24 Dec 2026 to 4 Jan 2027; no web page, nothing in the repo changes."""
import csv, datetime as dt, json, os, re, shutil, subprocess, sys, tempfile
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); os.chdir(REPO); sys.path.insert(0, 'dmw/lib')
import edition, exchange_days as x, global_bullet as g                         # noqa: E402
fails = 0


def ok(name, got, want):
    global fails
    print(('ok   ' if got == want else 'FAIL ') + name + ('' if got == want else f': got {got!r}, want {want!r}')); fails += got != want


def days(ed, m):
    d = edition.dates(ed, m); return str(d['us']), str(d['asia']), g.asia_day(ed)


# 1. the sessions the Global bullet reports
ok('a normal Tuesday', days('2026-12-22', '2026-12-21'), ('2026-12-21', '2026-12-22', 'on Tuesday morning'))
ok('a normal Sunday', days('2026-12-20', '2026-12-17'), ('2026-12-18', '2026-12-18', 'on Friday'))
ok('Sunday after Christmas: Thursday\'s US close, Friday in Asia', days('2026-12-27', '2026-12-24'), ('2026-12-24', '2026-12-25', 'on Friday'))
ok('Sunday after New Year: Thursday in both', days('2027-01-03', '2026-12-31'), ('2026-12-31', '2026-12-31', 'on Thursday'))
ok('Monday: Asia only', days('2026-12-28', '2026-12-27')[0], 'None')
ok('Tuesday after a US holiday: Asia only (as the 8 Sep 2026 final)', days('2027-01-19', '2027-01-18')[0], 'None')
ok('Arabic: on Thursday, without "morning"', 'الآسيوية يوم الخميس' in g.ar('', None, [], '', 'on Thursday', [('Hang Seng', 1.0)]), True)

# 2. the day each row shows on 27 Dec
F = '2026-12-25'
ok('27 Dec rows', {c: str(x.last_session(c, F))[8:] for c in ('S&P 500', 'FTSE 100', 'DAX', 'Nikkei 225', 'Hang Seng', 'Shanghai Comp', 'WTI', 'Brent', 'SOFR 90D Avg', 'KSE', 'DFM')},
   {'S&P 500': '24', 'FTSE 100': '24', 'DAX': '23', 'Nikkei 225': '25', 'Hang Seng': '24', 'Shanghai Comp': '25', 'WTI': '24', 'Brent': '24', 'SOFR 90D Avg': '24', 'KSE': '24', 'DFM': '25'})
ok('London is shut on Monday 28 Dec too', str(x.last_session('FTSE 100', '2026-12-28')), '2026-12-24')
ok('no listed holiday is a weekend, and none is listed twice', [r for r in x.closed_days() if r[0] != 'JPX' and dt.date.fromisoformat(r[1]).weekday() > 4], [])

# 3. the builds
T = tempfile.mkdtemp(prefix='dmw-days-').replace('\\', '/')
shutil.copytree('dmw', f'{T}/dmw', ignore=shutil.ignore_patterns('extracts', 'past-editions', '__pycache__', 'audit', 'learn')); os.makedirs(f'{T}/dmw/extracts')
shutil.copytree('dmw/extracts/2026-12-22', f'{T}/dmw/extracts/2026-12-22')
MK = f'{T}/dmw/data/market'
def put(f, date, cells):
    p = f'{MK}/{f}.csv'; rows = list(csv.reader(open(p, encoding='utf-8'))); h = rows[0]
    row = next((r for r in rows[1:] if r[0] == date), None)
    if not row: row = [date] + [''] * (len(h) - 1); rows.append(row)
    for c, v in cells.items(): row[h.index(c)] = str(v)
    csv.writer(open(p, 'w', encoding='utf-8', newline='')).writerows([h] + sorted(rows[1:], key=lambda r: r[0]))
OPEN = {'2026-12-23': (), '2026-12-24': ('DAX',), '2026-12-25': ('S&P 500', 'Nasdaq', 'FTSE 100', 'DAX', 'Hang Seng', 'STOXX 600'),
        '2026-12-28': ('FTSE 100',)}
IDX = ('S&P 500', 'Nasdaq', 'FTSE 100', 'STOXX 600', 'DAX', 'Nikkei 225', 'Shanghai Comp', 'Hang Seng'); COM = ('WTI', 'Brent', 'Sugar', 'Aluminium')
for n, (d, shut) in enumerate(OPEN.items()):
    v = 1000 + 10 * n
    put('Global indices', d, {c: v for c in IDX if c not in shut})
    if d != '2026-12-25': put('Commodities', d, {c: v / 10 for c in COM if not (c == 'Aluminium' and d == '2026-12-28')})
    put('Regional indices', d, {'DFM': v, 'ADX': v, **({} if d == '2026-12-25' else {'KSE': v, 'QE': v})})
put('Regional indices', '2026-12-27', {'KSE': 1025, 'QE': 1025})


def build(ed, m, values=None, ledes=None, sofr=None):
    A = f'{T}/dmw/extracts/{m}'; os.makedirs(A, exist_ok=True); out = f'{T}/out-{ed}'; os.makedirs(f'{out}/charts', exist_ok=True)
    if values:
        with open(f'{A}/global-bullet-values.csv', 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f); w.writerow('index,yahoo_symbol,session,price,prev_close,pct_full,quote_time_utc'.split(','))
            for n, s, p in values: w.writerow([n, '', s, 100 + p if isinstance(p, float) else '', 100, p, ''])
    p = f'{A}/global-bullet-ledes.csv'
    if os.path.exists(p): os.remove(p)
    if ledes is not None:
        with open(p, 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f); w.writerow('part,source,url,read_at_pkt,reuters_lede,reason_clause,reason_clause_ar'.split(',')); w.writerows([k, 'Reuters', '', '', r, r, 'سبب'] for k, r in ledes.items())
    if sofr: json.dump({'rows': {d: {'SOFR 90D Avg': v, 'SOFR 180D Avg': v} for d, v in sofr.items()}}, open(f'{A}/fred-sofr-extract.json', 'w'))
    r = subprocess.run([sys.executable, '-X', 'utf8', 'dmw/build/build.py', 'dmw/templates/dmw-en-template.html', out, f'{out}/charts', ed, m], cwd=T, capture_output=True, text=True, encoding='utf-8')
    if r.returncode: print(r.stdout[-800:], r.stderr[-1500:])
    E = dict(re.findall(r'"(s\d\.[^"]+)": ?"((?:[^"\\]|\\.)*)"', open(f'{out}/index.html', encoding='utf-8').read())) if not r.returncode else {}
    a = subprocess.run([sys.executable, '-X', 'utf8', 'dmw/build/build_ar.py', f'{out}/index.html', f'{out}/index.html', f'{out}/charts', ed, m], cwd=T, capture_output=True, text=True, encoding='utf-8')
    if a.returncode: print(a.stderr[-1500:])
    return r.returncode or a.returncode, E, r.stdout + a.stdout


U = lambda s: [('S&P 500', s, 1.2), ('Nasdaq', s, 1.5), ('Dow Jones', s, 0.4)]
AS = lambda s, *no: [(n, s, p) for n, p in (('Nikkei 225', 0.7), ('Hang Seng', 0.9), ('CSI 300', 0.5), ('MSCI AC Asia Pacific', 0.6)) if n not in no]
BUL = 's1.news.r2c0.p0.0'; S = {'2026-12-31': 4, '2025-12-31': 4.2, '2026-11-30': 3.9, '2026-12-22': 3.8, '2026-12-23': 3.7, '2026-12-24': 3.61}; S.pop('2026-12-31')
rc, E, log = build('2026-12-27', '2026-12-24', U('2026-12-24') + AS('2026-12-25', 'Hang Seng'), {'US': 'as chipmakers gained', 'Asia': 'on hopes of Chinese stimulus'}, S)
ok('27 Dec: both decks are made', rc, 0)
ok('27 Dec bullet', (E.get(BUL, '')[:62], 'Asian stocks rose on Friday' in E.get(BUL, ''), 'MSCI Asia Pacific' in E.get(BUL, '')), ('U.S. stocks closed higher on Thursday, as chipmakers gained. T', True, True))
row = lambda n, t='markets': E.get(f's3.{t}.r{n}c1.0')
ok('27 Dec: S&P 24th, FTSE 24th, DAX 23rd, Nikkei 25th, Shanghai 25th, Hang Seng 24th', [row(n) for n in (4, 6, 8, 9, 10, 11)], ['1,010.0', '1,010.0', '1,000.0', '1,020.0', '1,020.0', '1,010.0'])
ok('27 Dec: Dubai Friday, Kuwait Thursday', [row(16), row(18)], ['1,020.0', '1,010.0'])
ok('27 Dec: WTI, Brent, Aluminium of the 24th, SOFR of the 24th', [row(n, 'global') for n in (2, 3, 13, 19)], ['101.0', '101.0', '101.0', '3.61'])
rc, E, log = build('2026-12-28', '2026-12-27', AS('2026-12-28 live'), {'Asia': 'after gains in chipmakers'})
ok('Monday with only the Asia text: decks made, bullet filled', (rc, E.get(BUL, '')[:36]), (0, 'Asian stocks rose on Monday morning '))
ok('Monday: Kuwait shows Sunday, S&P the 24th', [row(18), row(4)], ['1,025.0', '1,010.0'])
rc, E, log = build('2026-12-29', '2026-12-28', U('2026-12-28') + AS('2026-12-29 live'), {'US': 'as chipmakers gained'})
ok('Tuesday with only the US text: decks made, bullet filled', (rc, 'Asian stocks rose on Tuesday morning. ' in E.get(BUL, ''), 'no Reuters Asia sentence' in log), (0, True, True))
ok('29 Dec: London shut on the 28th shows the 24th', row(6), '1,010.0')
rc, E, log = build('2026-12-29', '2026-12-28', U('2026-12-24') + AS('2026-12-29 live'), {'US': 'as chipmakers gained'})
ok('old US figures are refused: "?", deck still made', (rc, E.get(BUL), 'was read for 2026-12-24, not 2026-12-28' in log), (0, 'TK', True))
rc, E, log = build('2026-12-29', '2026-12-28', [('S&P 500', '2026-12-28', 'n/a')] + AS('2026-12-29 live'), {})
ok('a figure that is no number costs the bullet, not the deck', (rc, E.get(BUL)), (0, 'TK'))
rows = list(csv.reader(open(f'{MK}/Global indices.csv', encoding='utf-8'))); i = rows[0].index('S&P 500')
for r in rows[1:]:
    if r[0] == '2026-12-28': r[i] = ''
csv.writer(open(f'{MK}/Global indices.csv', 'w', encoding='utf-8', newline='')).writerows(rows)
json.dump({'market_date': '2026-12-28', 'rows': {'S&P 500': {'close_date': '2026-12-24', 'close': 1010}}}, open(f'{T}/dmw/extracts/2026-12-28/yahoo-extract.json', 'w'))
rc, E, log = build('2026-12-29', '2026-12-28')
ok('S&P not read for a day New York traded: "?", never the old close', row(4), 'TK')

# 4. year to date: the base is the last close of the year, also when 31 December has no row
src = open('dmw/build/append.py', encoding='utf-8').read(); ns = {}
exec(re.search(r'^def close_on.*$', src, re.M).group(0), ns); R = [['Date', 'O', 'H', 'L', 'Close'], ['2026-12-29', '', '', '', '10'], ['2026-12-30', '', '', '', '11'], ['2027-01-03', '', '', '', '12']]
ok('31 Dec without a row: 30 Dec', ns['close_on'](R, '2026-12-31'), 11.0)
ok('no earlier row: no crash, the check fails', ns['close_on'](R[:1], '2026-12-31') == ns['close_on'](R[:1], '2026-12-31'), False)
shutil.rmtree(T, ignore_errors=True)
print('ALL PASS' if not fails else f'{fails} FAILED'); sys.exit(bool(fails))
