"""Build one DMW EN edition: the empty template copy, then the fill (one set of scripts for every edition,
dates as arguments: Saad 10 Dec 2026 6:44 PM PKT; first written for the 10 Dec 2026 audit edition).
Rulebook: dmw/decision-tree/TREE.md only. Every fill below names its TREE rule; a slot with no rule
shows TK and its reason goes to the fill log. Numbers are formatted once by dmw/lib/fmt.py (B4.6).
Usage: python dmw/build/build.py <template html> <out dir> <charts dir> <edition date> <market date>
Writes <out>/empty.html (the template with EDITION cleared),
<out>/index.html (the fill) and <out>/fill-log.md.
Inputs: market CSVs (market date rows appended by append.py), the edition's saved reads in
dmw/extracts/<market date>/ (Tadawul extracts, calendar-extract.json, global figures and ledes, Saad's
Bloomberg Excel), the previous session's Detailed Daily closes in dmw/extracts/<previous session>/.
Dates: dmw/lib/edition.py (global date = last weekday before the edition; F1 US and Asia sessions)."""
import os, sys, re, json, csv, glob, base64, datetime as dt
sys.path.insert(0, 'dmw/lib'); from fmt import num, pct
BASE, OUT, CH = sys.argv[1:4]
import edition as edn, subprocess
import fmt as fmtmod
DT = edn.dates(sys.argv[4], sys.argv[5]); ED, M, G = DT['edition'], DT['market'], DT['glob']
A = f'dmw/extracts/{M}/'
ylast = lambda d: dt.date(d.year - 1, 12, 31)
LOGDIR = OUT   # fill log sits beside the page it describes, not in the repo
f = lambda s: float(s.replace(',', '').replace('%', '').strip())
E, LOG = {}, []          # EDITION map; log rows (area, slot(s), value, rule or TK reason)
def fill(area, slot, val, rule):
    E[slot] = val; LOG.append((area, slot, val, rule))
def tk(area, slot, reason, would=''):
    E[slot] = 'TK'; LOG.append((area, slot, 'TK', 'TK: ' + reason + (f' (source value: {would})' if would else '')))

# ---------- template ----------
h = open(BASE, encoding='utf-8').read()
data_m = re.search(r'(<script id="data" type="application/json">)(.*?)(</script>)', h, re.S)
D = json.loads(data_m.group(2))
s2 = D['slides'][1]
tr = lambda rid: re.search(r'<tr[^>]*>(?:(?!<tr).)*?data-id="s2\.flow\.' + rid + r'c0\.0".*?</tr>', s2, re.S).group(0)
# The Event row r8 deleted on 9 Dec is back in the template itself (audit L-12, 13 Dec 2026).
def put(html, d, edition):
    html = re.sub(r'(<script id="data" type="application/json">).*?(</script>)', lambda m: m.group(1) + json.dumps(d, ensure_ascii=False) + m.group(2), html, flags=re.S)
    return re.sub(r'const EDITION=\{.*?\};', lambda m: 'const EDITION=' + json.dumps(edition, ensure_ascii=False) + ';', html, flags=re.S)
empty = put(h, D, {})
empty = re.sub(r'/\* 9 Dec 2026 edition, audit fill\..*?\*/', '/* Empty template. The daily fill goes in EDITION. */', empty, flags=re.S)
open(f'{OUT}/empty.html', 'w', encoding='utf-8').write(empty)

# ---------- inputs ----------
def series(name):
    return {dt.date.fromisoformat(r['Date']): r for r in csv.DictReader(open(f'dmw/data/market/{name}.csv', encoding='utf-8')) if r['Close']}
T, N = series('TASI'), series('Nomu')
def alert(s): print('ALERT ' + s)
_NOT_READ = {'date': 'not read', 'summary': [], 'gainers': [], 'losers': [], 'val': [], 'vol': []}   # K6: page not read = TK, never a crash
dd = json.load(open(A + 'detailed-daily-extract.json', encoding='utf-8')) if os.path.exists(A + 'detailed-daily-extract.json') else _NOT_READ                    # the run posts ALERT lines in the project chat (A2b)
# A problem gives TK + an ALERT, never a crash, so the decks still go out on time (audit B-07, 13 Dec 2026; TREE B4.4,
# E1, K1.3). E1 market date check (audit B-16): the English Detailed Daily must carry the market date.
DD_OK = dd.get('date') == M.strftime('%Y/%m/%d')
if not DD_OK: alert(f"Detailed Daily report is dated {dd.get('date')}, not {M}: TASI figures TK (E1)")
_dfi = A + 'daily-financial-indicators-extract.json'
if not os.path.exists(_dfi): alert('Daily Financial Indicators date not saved: E1 market date check done on Detailed Daily only')
elif json.load(open(_dfi, encoding='utf-8')).get('date') != M.strftime('%Y/%m/%d'):
    DD_OK = False; alert(f"Daily Financial Indicators is dated {json.load(open(_dfi, encoding='utf-8')).get('date')}, not {M}: TASI figures TK (E1)")
TASI_OK, NOMU_OK = DD_OK and M in T, M in N
_ms = A + 'market-summary-extract.json'                       # E1.3 cross-check only (Saad, 13 Dec 2026)
if DD_OK and os.path.exists(_ms):
    _c = dict(dd['summary']).get('Close'); _t = json.load(open(_ms, encoding='utf-8')).get('tasi_close')
    try:
        if abs(float(_c.replace(',', '')) - float(str(_t).replace(',', ''))) > 0.005:
            alert(f'TASI close: Detailed Daily {_c} vs market summary {_t}; the Detailed Daily figure stays (E1.3)')
    except (AttributeError, ValueError):
        alert(f'TASI close cross-check could not compare Detailed Daily {_c} with market summary {_t} (E1.3)')
if DD_OK and not TASI_OK: alert(f'TASI CSV has no row for {M}: TASI figures TK')
if not NOMU_OK: alert(f'Nomu CSV has no row for {M}: Nomu figures TK')
# Company % change, rounded once (B4.6, Saad 9 Dec 2026 11:08 PM): close / previous session close - 1 at full precision,
# previous close from the previous session's Detailed Daily report. Must tie to Tadawul's printed 2 dp, else TK + message
# Saad (B4.4).
P = max(d for d in T if d < M)
_pf = f'dmw/extracts/{P}/detailed-daily-close-extract.csv'
if not os.path.exists(_pf): alert(f'no saved Detailed Daily closes for {P} (previous session): company % changes TK')
PREV = {r['Code']: float(r['Close']) for r in csv.DictReader(open(_pf, encoding='utf-8'))} if os.path.exists(_pf) else {}
_said = set()
def full_chg(row):
    v = _full_chg(row)
    if v is None and row[0] not in _said: _said.add(row[0]); alert(_why[row[0]])
    return v
_why = {}
def _full_chg(row):
    if row[0] not in PREV:
        _why[row[0]] = f'{row[1]}: no {P} close in the saved Detailed Daily closes, % TK'; return None
    v = (f(row[2]) / PREV[row[0]] - 1) * 100
    if abs(round(v, 2) - f(row[3])) >= 0.0051:
        _why[row[0]] = f'{row[1]}: computed {v:.4f}% does not tie to Tadawul {row[3]}, % TK (B4.4)'; return None
    return v
import sectors as _sectors
SEC = _sectors.load(A + 'indices-performance-extract.json', say=lambda s: alert(s.split('ALERT ', 1)[1]))
if not SEC: alert('Indices Performance not read: sector figures TK')

# ---------- slide 1: cards + Index Performance (B4.4; dmw/lib/perf.py) ----------
# The build's own code (dmw/lib/perf.py), not check_slots.py's, so the tie-out recomputes independently (audit B-15).
import perf as _perf
def series_m(name):                                  # {date: (close, value)} up to the market date
    out = {}
    for r in csv.DictReader(open(f'dmw/data/market/{name}.csv', encoding='utf-8')):
        d = dt.date.fromisoformat(r['Date'])
        if r['Close'] and d <= M: out[d] = (float(r['Close']), float(r['Value (SAR)']) if r['Value (SAR)'] else None)
    return out
def last_close_before(S, d): return S[max(k for k in S if k < d)][0]
g = {'series': series_m, 'perf': lambda S: _perf.figures(S, M), 'last_before': last_close_before}
TS, NS = g['series']('TASI'), g['series']('Nomu')
pt = g['perf'](TS) if TASI_OK else None
pn = g['perf'](NS) if NOMU_OK else None
names = ['DoD', 'MTD', 'YTD', 'Value Traded DoD', 'Value Traded 3M', 'Value Traded 6M', '1Y', '3Y', '5Y']
TASI_SLOTS = ['s1.cards.r2c1.0', 's1.cards.r2c1.1', 's1.cards.r3c1.0', 's1.cards.r4c1.0'] + [f's1.index.r5c{i}.0' for i in range(9)]
NOMU_SLOTS = ['s1.cards.r2c5.0', 's1.cards.r2c5.1', 's1.cards.r3c5.0', 's1.cards.r4c5.0'] + [f's1.index.r5c{9+i}.0' for i in range(9)]
if not TASI_OK:
    for k in TASI_SLOTS: tk('TASI card / Index Performance', k, f'no checked TASI row for {M} (E1)')
if not NOMU_OK:
    for k in NOMU_SLOTS: tk('Nomu card / Index Performance', k, f'no Nomu row for {M}')
if TASI_OK:
    fill('TASI card', 's1.cards.r2c1.0', num(TS[M][0], 2), 'B4.4 TASI close at 2 decimals, from TASI CSV')
    fill('TASI card', 's1.cards.r2c1.1', pct(pt[0]), 'B4.4 TASI DoD %')
    fill('TASI card', 's1.cards.r3c1.0', 'SAR ' + num(TS[M][1] / 1e9, 1) + ' bn', 'B4.2 house format (SAR bn, 1 dp), A2c.1 TASI card in bn')
    fill('TASI card', 's1.cards.r4c1.0', pct(pt[2]), 'B4.4 TASI YTD %')
    for i, x in enumerate(pt): fill('Index Performance TASI', f's1.index.r5c{i}.0', pct(x), f'B4.4 TASI {names[i]}')
if NOMU_OK:
    fill('Nomu card', 's1.cards.r2c5.0', num(NS[M][0], 2), 'B4.4 Nomu card: same Close rule (2 dp)')
    fill('Nomu card', 's1.cards.r2c5.1', pct(pn[0]), 'B4.4 Nomu card DoD %')
    fill('Nomu card', 's1.cards.r3c5.0', 'SAR ' + num(NS[M][1] / 1e6, 1) + ' mn', 'B4.4 Nomu Value Traded in SAR mn, 1 dp')
    fill('Nomu card', 's1.cards.r4c5.0', pct(pn[2]), 'B4.4 Nomu card YTD %')
    for i, x in enumerate(pn): fill('Index Performance Nomu', f's1.index.r5c{9+i}.0', pct(x), f'B4.4 Nomu {names[i]}')

# ---------- slide 3: sector tables (E1.3 copy from Indices Performance; H5.3 names; B4.2 1 dp) ----------
SHORT = {'Consumer Discretionary Distribution & Retail': 'Consumer Discretionary', 'Consumer Staples Distribution & Retail': 'Consumer Staples'}
# Sector 1D and YTD are computed from the sector CSVs and rounded once (B4.4, Saad 11 Dec 2026 12:11 AM PKT; C3).
# The Indices Performance page gives the list of sectors and is a cross-check only.
SFILE = {'energy': 'Energy', 'materials': 'Materials', 'capital goods': 'Capital Goods',
         'commercial & professional svc': 'Commercial and Prof Svc', 'transportation': 'Transportation',
         'consumer durables & apparel': 'Consumer Durables and Apparel', 'consumer services': 'Consumer Services',
         'media and entertainment': 'Media and Entertainment', 'consumer discretionary distribution & retail': 'Cons Disc Dist and Retail',
         'consumer staples distribution & retail': 'Cons Staples Dist and Retail', 'food & beverages': 'Food and Beverages',
         'household & personal products': 'Household and Personal Products', 'health care equipment & svc': 'Health Care Equip and Svc',
         'pharma, biotech & life science': 'Pharma Biotech and Life Sci', 'banks': 'Banks', 'financial services': 'Financial Services',
         'insurance': 'Insurance', 'software & services': 'Software and Services', 'telecommunication services': 'Telecom Services',
         'utilities': 'Utilities', 'reits': 'REITs', "real estate mgmt & dev't": 'Real Estate Mgmt and Dev'}
lb = g['last_before']
secs, sec_bad = [], []
if SEC and len(SEC) < len(json.load(open(A + 'indices-performance-extract.json', encoding='utf-8'))): sec_bad.append('a sector line could not be read')
for code, txt in SEC.items():
    m = re.match(r"(.+?) (-?[\d,]+\.\d+) (-?[\d.]+)% \|\|", txt)
    S = g['series'](SFILE[m.group(1).lower()])
    if M not in S: sec_bad.append(f'{m.group(1)}: no CSV row for {M}'); continue
    c = S[M][0]
    if abs(c - f(m.group(2))) >= 0.006: sec_bad.append(f'{m.group(1)}: CSV close {c} differs from Tadawul {m.group(2)}'); continue
    secs.append((m.group(1), c, (c / lb(S, M) - 1) * 100, (c / lb(S, dt.date(M.year, 1, 1)) - 1) * 100))
    _d1 = float(fmtmod.num(secs[-1][2], 2).replace(',', ''))           # sector 1D tie check (T-11; Saad, 13 Dec 2026, E1.3)
    if _d1 != float(m.group(3)):
        alert(f'{m.group(1)}: computed 1D {_d1:.2f}% does not tie to Tadawul {m.group(3)}%; the computed figure stays (E1.3)')
secs.sort(key=lambda z: -z[2])
top, bot = secs[:5], sorted(secs, key=lambda z: z[2])[:5]
ties = [a for a in secs if sum(1 for b in secs if b[2] == a[2]) > 1]
SEC_OK = DD_OK and bool(secs) and not sec_bad   # nothing read (K6) or the top and bottom 5 need every sector (E1 "TASI figures")
if not SEC_OK:
    alert('sector tables TK: ' + ('; '.join(sec_bad) if sec_bad else 'Detailed Daily date check failed' if not DD_OK else 'Indices Performance not read'))
    top = bot = []
    for r in list(range(4, 9)) + list(range(12, 17)):
        for k in range(5): tk('Slide 3 sectors', f's3.tasi.r{r}c{k}.0', 'sector rows not checked for ' + str(M))
for rows_, tbl in ((top, range(4, 9)), (bot, range(12, 17))):
    for (name, lvl, d1, y), r in zip(rows_, tbl):
        area = 'Slide 3 sectors'
        fill(area, f's3.tasi.r{r}c0.0', SHORT.get(name, name), 'E1.3 Tadawul sector name; H5.3 two short names')
        fill(area, f's3.tasi.r{r}c1.0', num(lvl, 1), 'E1.3 Index Level = Last Close; B4.2 slide 3 Last Close 1 dp')
        fill(area, f's3.tasi.r{r}c2.0', pct(d1), 'B4.4 sector 1D from the sector CSV, rounded once to 1 dp (C3)')
        tk(area, f's3.tasi.r{r}c3.0', 'sector forward P/E comes from Saad\'s Bloomberg Excel (A2.4), not given yet')
        fill(area, f's3.tasi.r{r}c4.0', pct(y), 'B4.4 sector YTD from the sector CSV, rounded once to 1 dp (C3)')

# ---------- slide 3: company tables (A2.1, E1.1 Detailed Daily; H5.1 trading names; B4.2) ----------
blocks = (('gainers', range(4, 9), 'Top Performers - Companies = Detailed Daily Top Gainers'),
          ('losers', range(12, 17), 'Top Laggards - Companies = Detailed Daily Top Losers'),
          ('val', range(20, 25), 'Value Leaders = Detailed Daily Most Active By Value'),
          ('vol', range(28, 33), 'Volume Leaders = Detailed Daily Most Active By Volume'))
for key, rr, what in blocks:
    for row, r in zip(dd[key], rr):
        code, name, close, chg, vol, val, mcap = row
        area = 'Slide 3 companies'
        if not DD_OK:
            for k in (6, 7, 8, 9, 10): tk(area, f's3.tasi.r{r}c{k}.0', 'Detailed Daily is not dated the market date (E1)')
            continue
        v = full_chg(row)
        fill(area, f's3.tasi.r{r}c6.0', name, f'A2.1/E1.1 {what}; H5.1 trading name as printed')
        fill(area, f's3.tasi.r{r}c7.0', num(f(close), 1), 'B4.2 slide 3 Last Close 1 dp')
        if v is None: tk(area, f's3.tasi.r{r}c8.0', 'does not tie to Tadawul 2 dp (B4.4)')
        else: fill(area, f's3.tasi.r{r}c8.0', pct(v), f'B4.6 close / {edn.short(P)} close - 1 at full precision, rounded once to 1 dp; ties to Tadawul 2 dp')
        fill(area, f's3.tasi.r{r}c9.0', num(f(vol) / 1e6, 1), 'E1.1 volume (Companies List); B4.4 scaling to mn is house format')
        fill(area, f's3.tasi.r{r}c10.0', num(f(val) / 1e6, 1), 'E1.1 value traded (Companies List); scaling to SAR mn is house format')
    for r in list(rr)[len(dd[key]):]:                # rows with nothing read (K6): TK, never an empty cell
        for k in (6, 7, 8, 9, 10): tk('Slide 3 companies', f's3.tasi.r{r}c{k}.0', f'{what}: not read (K6)')

# ---------- slide 1: TASI bullet (E2, E3, B4.4): dmw/lib/tasi_bullet.py, shared with the Arabic build ----------
import tasi_bullet as tb
if os.path.exists(f'{OUT}/tasi-bullet-inputs.json'): os.remove(f'{OUT}/tasi-bullet-inputs.json')   # never a stale input for AR
comps_ok = DD_OK and all(full_chg(x) is not None for x in dd['losers'][:3] + dd['gainers'][:3])
if not (TASI_OK and SEC_OK and comps_ok):
    tk('TASI bullet', 's1.news.r2c0.p1.0', 'TASI, sector or company figures not checked (E1, B4.4)')
else:
    pts = TS[M][0] - g['last_before'](TS, M)
    dn = tb.direction(dict(pct=pt[0], pts=pts))
    lag = dd['losers' if dn else 'gainers'][:3]
    CO = {r['Code']: r for r in csv.DictReader(open('dmw/data/companies.csv', encoding='utf-8'))}
    SCODE = {re.match(r"(.+?) -?[\d,]+\.\d+ ", v).group(1): k for k, v in SEC.items()}
    lead = bot if dn else top
    TB = dict(pct=pt[0], pts=pts, close=TS[M][0], vchg=pt[3],
              sectors=[(z[0], SCODE[z[0]], z[2]) for z in lead],
              comps=[(CO[x[0]]['Long Name - English'], x[0], CO[x[0]]['Bloomberg Ticker'], full_chg(x)) for x in lag])
    json.dump(TB, open(f'{OUT}/tasi-bullet-inputs.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)   # the Arabic build reads this (K2: same figures)
    bullet = tb.en(TB)
    fill('TASI bullet', 's1.news.r2c0.p1.0', bullet,
         'E3 opening + trading value sentence + sector + company sentence ("each" when shown figures are equal, E2); E2 3 companies from '
         'Top Laggards/Performers - Companies (slide 3); B4.4 points and value change from TASI CSV; names Long Name + (Bloomberg ticker); credit "(Tadawul)"')

# ---------- slide 1: Global bullet (F1-F6): dmw/lib/global_bullet.py, shared with the Arabic build ----------
import global_bullet as gbl, exchange_days as exd
gerr = []
if os.path.exists(f'{OUT}/global-bullet-inputs.json'): os.remove(f'{OUT}/global-bullet-inputs.json')   # never a stale input for AR
GVP, GLP = f'dmw/extracts/{M}/global-bullet-values.csv', f'dmw/extracts/{M}/global-bullet-ledes.csv'
def global_bullet_text():
    """(the bullet's inputs, its text, its problems). One half's Reuters sentence missing: that half goes without its reason, never the whole bullet."""
    GV = {}
    for r in csv.DictReader(open(GVP, encoding='utf-8')):
        need = DT['us'] if r['index'] in ('S&P 500', 'Nasdaq', 'Dow Jones') else DT['asia']
        if need and (r.get('session') or '')[:10] != str(need):
            alert(f"Global bullet: {r['index']} was read for {r.get('session')}, not {need}: not used"); continue
        if need and r.get('pct_full'): GV[r['index']] = float(r['pct_full'])
    GL = {r['part']: r for r in csv.DictReader(open(GLP, encoding='utf-8'))} if os.path.exists(GLP) else {}
    for p in ('US', 'Asia'):
        if p not in GL:
            GL[p] = dict(part=p, reason_clause='', reason_clause_ar='', reuters_lede='')
            if p == 'Asia' or DT['us']: alert(f'Global bullet: no Reuters {p} sentence saved; its figures go in without a reason')
    asia = gbl.asia_pick(GV, gbl.closed(DT['asia']))                   # F4.3/F4.4 exchange holiday lists (audit B-13)
    us_miss = [n for n in ('S&P 500', 'Nasdaq', 'Dow Jones') if DT['us'] and n not in GV]
    if asia is None or us_miss:
        return None, '', ['index figure missing on a trading day (F4.4): ' + ', '.join(us_miss or
                          [n for n in gbl.EXCHANGE if n not in GV] + (['MSCI AC Asia Pacific'] if 'MSCI AC Asia Pacific' not in GV else []))]
    GB = dict(us_day=DT['us_day'], us=[(n, GV[n]) for n in ('S&P 500', 'Nasdaq', 'Dow Jones')] if DT['us'] else [],
              asia=asia, asia_day=gbl.asia_day(ED), ledes=GL)          # F1 sessions; F4 Asia pick (MSCI AP swap)
    t = gbl.en(GL['US']['reason_clause'], GB['us_day'], GB['us'], GL['Asia']['reason_clause'], GB['asia_day'], GB['asia'])
    for p in ('US', 'Asia'):   # F2 Reuters wording: an alert for Saad, the bullet still fills
        for f in gbl.check_reuters_clause(p, GL[p]['reason_clause'], GL[p].get('reuters_lede', '')):
            alert('Global bullet: ' + f)
    return GB, t, (gbl.check_us_opening(t) + gbl.check_us_sentence(t, [p for _, p in GB['us']], GB['us_day'])
                   + gbl.check_asia_sentence(t, ED) + gbl.check_asia_direction(t, [p for _, p in GB['asia']]) + gbl.check_small_moves(t)
                   + (gbl.check_asia_repeat(GL['US']['reason_clause'], GL['Asia']['reason_clause']) if DT['us'] else []))
if os.path.exists(GVP):
    try:
        GB, gtxt, gerr = global_bullet_text()
    except Exception as e:                                               # noqa: BLE001  a bad row costs this bullet, never the deck
        gerr = [f'{type(e).__name__}: {e}']
if gerr:
    alert('Global bullet TK, checks failed: ' + '; '.join(map(str, gerr)))
    tk('Global bullet', 's1.news.r2c0.p0.0', 'F checks failed: ' + '; '.join(map(str, gerr)))
elif os.path.exists(GVP):
    json.dump(GB, open(f'{OUT}/global-bullet-inputs.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    fill('Global bullet', 's1.news.r2c0.p0.0', gtxt,
         f'F1 US {DT["us"]} + Asia {DT["asia"]}; F2 Reuters ledes (reuters.com, US and Asia stories), house form, direction from figures; '
         'F4 Yahoo figures (global-bullet-values.csv), MSCI AP swap; F5 marginally/2 dp; F6 order; checks pass')
else:
    E['s1.news.r2c0.p0.0'] = 'TK'
    LOG.append(('Global bullet', 's1.news.r2c0.p0.0', 'TK', 'TK: global-bullet-values.csv not in the data folder yet (Global read pending)'))

# ---------- charts (A2c) ----------
svg = lambda p: 'data:image/svg+xml;base64,' + base64.b64encode(open(p, 'rb').read()).decode()
import stopped_charts
for box, f, why in (('s1.chart1', 'tasi_perf', f'A2c.1 TASI Performance from TASI CSV, 1 Jan 2025 to {M}'), ('s1.chart2', None, ''),
                    ('s3.chart1', 'sector_ytd', 'A2c.3 Sector YTD from sector CSVs; names = slide 3 table names (A2c.3, C5)')):
    if box in stopped_charts.STOPPED:
        LOG.append(('Charts', box, '(not made)', 'A2c: stopped (Atif, 22 and 23 Dec 2026, dmw/lib/stopped_charts.py); pptx_fill.py takes its box and heading off'))
    else: fill('Charts', box, svg(f'{CH}/{f}.svg'), why)

# ---------- slide 3 global tables: A2.4 Saad's Excel ----------
gl = sorted(s['id'] for s in D['slots'] if s['id'].startswith(('s3.markets.', 's3.global.')) and not s.get('kind', '').startswith('Static'))   # all value slots, from the template
for k in gl: E[k] = 'TK'
LOG.append(('Slide 3 global tables', f'{len(gl)} slots in s3.markets and s3.global', 'TK',
            'TK until filled below: market CSVs (Yahoo and exchange sites via append_global.py, SOURCES.csv), FRED, '
            "then Saad's Bloomberg Excel (A2.4) for what is still TK"))
# Regional Markets, Saudi (TASI) row: same Tadawul figures as the TASI card (A2.1, B4.4; Saad 9 Dec 2026 11:13 PM). P/E* stays Bloomberg.
if TASI_OK:
    fill('Slide 3 Regional TASI', 's3.markets.r15c1.0', num(TS[M][0], 1), 'A2.1/B4.4 TASI close from TASI CSV; B4.2 slide 3 Last Close 1 dp (history: 10,223.8)')
    fill('Slide 3 Regional TASI', 's3.markets.r15c2.0', pct(pt[0]), 'B4.4 TASI DoD %, same as the TASI card')
    fill('Slide 3 Regional TASI', 's3.markets.r15c4.0', pct(pt[2]), 'B4.4 TASI YTD %, same as the TASI card')
# Interest Rates, SOFR 3M/6M = FRED SOFR90DAYAVG/SOFR180DAYAVG (equal to the CSV on all 1,731 shared days; Saad 9 Dec 2026).
# History format: Last Close 2 dp; changes in bps, whole numbers, negatives in brackets, e.g. "(12) bps".
FR = json.load(open(A + 'fred-sofr-extract.json', encoding='utf-8'))['rows'] if os.path.exists(A + 'fred-sofr-extract.json') else {}
def bps(x):
    v = num(x, 0)
    return f"({v.lstrip('-')}) bps" if v.startswith('-') else f'{v} bps'
for col, row in ((('SOFR 90D Avg', 19), ('SOFR 180D Avg', 20)) if FR else ()):
    fb = lambda d: max(k for k in FR if k < str(d) and FR[k].get(col))       # last FRED day before d
    GS = G if FR.get(str(G), {}).get(col) else exd.last_session(col, G)      # a US holiday has no fixing: the day before it
    if not FR.get(str(GS), {}).get(col):
        alert(f'Slide 3 {col}: the FRED extract has no {GS} row; cells stay TK'); continue
    v = float(FR[str(GS)][col]); p = float(FR[fb(GS)][col]); m = float(FR[fb(GS.replace(day=1))][col]); y = float(FR[fb(dt.date(GS.year, 1, 1))][col])
    fill('Slide 3 Rates', f's3.global.r{row}c1.0', num(v, 2), f'FRED {col} {edn.short(GS)}; history: 2 dp')
    fill('Slide 3 Rates', f's3.global.r{row}c2.0', bps((v - p) * 100), f'vs {fb(GS)}, bps, rounded once')
    fill('Slide 3 Rates', f's3.global.r{row}c3.0', bps((v - m) * 100), f'vs {fb(GS.replace(day=1))} (last of previous month), bps')
    fill('Slide 3 Rates', f's3.global.r{row}c4.0', bps((v - y) * 100), f'vs {fb(dt.date(GS.year, 1, 1))}, bps')
# International, Regional, Commodity rows come from the market CSVs, written by append_global.py after its previous-close
# test (A2.6); the old hand-read Yahoo extracts are no longer read here (audit L-03, 13 Dec 2026).
def csvser(f, col):
    return {r['Date']: float(r[col]) for r in csv.DictReader(open(f'dmw/data/market/{f}.csv', encoding='utf-8')) if r.get(col)}
# International and Regional rows from the market CSVs (filled by append_global.py from the Yahoo/site extracts; Saad 10 Dec
# 2026 9:13 PM: CSVs are the store, no hand-typed rows). Each row shows its own latest close on or before G, so on a Sunday
# Kuwait, Qatar, Oman, Bahrain and Egypt show Thursday and DFM, ADX and MASI show Friday (History DB, 21 Sundays).
# Previous = the prior non-empty close; YTD base = last close on or before the previous year-end. Same method as check_slots.py.
def csvrow(f, col, d):
    S = csvser(f, col); ks = sorted(k for k in S if k <= str(d))
    if not ks: return None
    cd = ks[-1]; prev = S[ks[-2]]; y0 = S[max(k for k in S if k <= str(ylast(dt.date.fromisoformat(cd))))]
    return cd, S[cd], prev, y0
def want_day(col):
    """The day the row must show (History DB: on a Sunday Kuwait, Qatar, Oman, Bahrain and Egypt show Thursday, the rest Friday; on a
    Monday Sunday and Friday), stepped back over the exchange's own holidays."""
    return exd.last_session(col, max(G, M) if col in exd.SUN_THU else G)
def not_traded_since(col, cd, v):
    """H4.1: the source itself still dates its latest close cd. Only for a market without a holiday list: where the list says it traded,
    an old date at the source is a late source, not a holiday."""
    if exd.listed(col): return False
    for p in sorted(glob.glob(f'dmw/extracts/{M}/yahoo-extract*.json')):
        r = json.load(open(p, encoding='utf-8'))['rows'].get(col) or {}
        if r.get('close_date') == cd and r.get('close') and abs(float(r['close']) - v) <= 0.02: return True
    return False
for f_, col, slot, area in [('Global indices', c, f's3.markets.r{r}', 'Slide 3 International') for c, r in
                            (('S&P 500', 4), ('Nasdaq', 5), ('FTSE 100', 6), ('STOXX 600', 7), ('DAX', 8), ('Nikkei 225', 9), ('Shanghai Comp', 10), ('Hang Seng', 11))] + \
                           [('Regional indices', c, f's3.markets.r{r}', 'Slide 3 Regional') for c, r in
                            (('DFM', 16), ('ADX', 17), ('KSE', 18), ('QE', 19), ('MSM', 20), ('BHBX', 21), ('EGX', 22), ('MASI', 24))]:
    if E.get(f'{slot}c1.0') != 'TK': continue
    # Each row's own latest close on or before the later of G and M, and not older than the day it must show (want_day). A Monday
    # edition (M = Sunday, G = Friday) shows Friday for International, DFM, ADX, MASI and Sunday for KSE, QE, MSM, BHBX,
    # EGX (History DB, 5 Monday finals 9 Nov-7 Dec 2026); the old "close >= M" test left every International row TK.
    r = csvrow(f_, col, max(G, M))
    if not r: continue
    cd, v, p, y0 = r
    wd = str(want_day(col))
    if cd < wd and not not_traded_since(col, cd, v):   # Atif, 23 Dec 2026: an old close and its old change were printed as the day's
        alert(f'{area} {col}: no close since {cd} in {f_}.csv and no proof that the exchange was shut (H4.1); the row stays TK')
        continue
    if cd < wd:   # older close: history (6 of 294 Monday cells) printed the last close when the exchange was shut
        alert(f'{area} {col}: no close for {wd}; showing the last close {cd} ({num(v, 1)}). Exchange holiday? If not, the read is missing.')
    fill(area, f'{slot}c1.0', num(v, 1), f'{f_}.csv {col} close {cd} (own latest close on or before {max(G, M)}); B4.2 1 dp')
    fill(area, f'{slot}c2.0', pct((v / p - 1) * 100), 'close / CSV previous close - 1, rounded once')
    fill(area, f'{slot}c4.0', pct((v / y0 - 1) * 100), 'close / CSV last year-end close - 1, rounded once')

# Bloomberg rows that have a database column (Saad 13 Dec 2026: Excel values go into the database first, the deck takes them
# from the database). run.py reads the Excel (bloomberg_excel.py) and append_global.py writes these columns; here each row
# needs a close dated exactly G (SAIBOR: M, a Saudi fixing), else it stays TK. %, MTD and YTD are worked from the CSV:
# previous = prior non-empty close, MTD base = last close before the month starts, YTD base = last close of the prior year.
def csvbase(f, col, d):
    S = csvser(f, col); ks = sorted(k for k in S if k <= str(d))
    if not ks or ks[-1] != str(d): return None
    v = S[ks[-1]]; p = S[ks[-2]]
    mb = S[max(k for k in S if k < str(d.replace(day=1)))]; yb = S[max(k for k in S if k < str(dt.date(d.year, 1, 1)))]
    return v, p, mb, yb
DBROWS = [('Global indices', 'MSCI World', 'markets', 2, G, 'idx'), ('Global indices', 'MSCI EM', 'markets', 3, G, 'idx'),
          ('Regional indices', 'BSX', 'markets', 23, G, 'idx')] + \
         [('Commodities', c, 'global', r, G, 'com') for c, r in (('WTI', 2), ('Brent', 3), ('Nat Gas', 4), ('Gold', 5), ('Silver', 6),
          ('Naphtha', 7), ('Ethylene', 8), ('Urea', 9), ('Sugar', 10), ('Wheat', 11), ('Cotton', 12), ('Aluminium', 13))] + \
         [('KSA rates', c, 'global', r, M, 'rate') for c, r in (('SAIBOR 3M', 17), ('SAIBOR 6M', 18))]
for f_, col, tab, row, d, kind in DBROWS:
    slot = f's3.{tab}.r{row}'
    if E.get(f'{slot}c1.0') != 'TK': continue
    if d == G and exd.listed(col): d = exd.last_session(col, G)          # 25 Dec: the settlement of 24 Dec
    b = csvbase(f_, col, d)
    if not b:
        alert(f'Slide 3 {col}: no {f_}.csv close dated {d}; Bloomberg cells stay TK'); continue
    v, p, mb, yb = b; src = f'{f_}.csv {col} {d}'
    if kind == 'rate':
        fill('Slide 3 Rates (database)', f'{slot}c1.0', num(v, 2), f'{src}; history: 2 dp')
        for c, base, what in ((2, p, 'previous fixing'), (3, mb, 'last fixing of previous month'), (4, yb, 'last fixing of previous year')):
            fill('Slide 3 Rates (database)', f'{slot}c{c}.0', bps((v - base) * 100), f'{src} vs {what}, bps, rounded once')
    elif kind == 'com':
        fill('Slide 3 Commodities (database)', f'{slot}c1.0', num(v, 1), f'{src}; B4.2 1 dp')
        for c, base, what in ((2, p, 'previous close'), (3, mb, 'last close of previous month'), (4, yb, 'last close of previous year')):
            fill('Slide 3 Commodities (database)', f'{slot}c{c}.0', pct((v / base - 1) * 100), f'{src} vs {what}, rounded once')
    else:
        fill('Slide 3 Markets (database)', f'{slot}c1.0', num(v, 1), f'{src}; B4.2 1 dp')
        fill('Slide 3 Markets (database)', f'{slot}c2.0', pct((v / p - 1) * 100), f'{src} vs previous close, rounded once')
        fill('Slide 3 Markets (database)', f'{slot}c4.0', pct((v / yb - 1) * 100), f'{src} vs last close of previous year, rounded once')

# ---------- slide 3: Saad's Bloomberg Excel (A2.4), saved as dmw-data-bloomberg.xlsx in the edition's data folder ----------
# Fills only slots still TK. Slots already filled from Tadawul, Yahoo, FRED or the exchanges keep their value; where the
# Excel disagrees at the shown decimals the difference goes to the log (and to Saad), it is not overwritten.
import openpyxl
XP = A + 'dmw-data-bloomberg.xlsx'
MON_SKIP = None
if not os.path.exists(XP) and ED.weekday() == 0:
    # Monday edition (Saad 13 Dec 2026, History DB 21 Sun/Mon pairs): everything shut on Sunday prints the same as the
    # Sunday edition (commodities, SOFR, International, DFM/ADX/MASI/BSX, P/E nearly always), so Friday's Excel saved for
    # the Sunday edition is reused. Not for Sunday-open rows (TASI and sectors, KSE, QE, MSM, BHBX, EGX) or SAIBOR (fixed
    # on Sunday): those stay TK until Monday's Excel.
    prev = sorted(d for d in os.listdir('dmw/extracts') if d < str(M) and os.path.exists(f'dmw/extracts/{d}/dmw-data-bloomberg.xlsx'))
    if prev and prev[-1] >= str(G - dt.timedelta(days=1)):
        XP = f'dmw/extracts/{prev[-1]}/dmw-data-bloomberg.xlsx'
        MON_SKIP = lambda slot: slot.startswith('s3.tasi.') or any(slot.startswith(f's3.markets.r{r}c') for r in (15, 18, 19, 20, 21, 22)) \
            or any(slot.startswith(f's3.global.r{r}c') for r in (17, 18))
        print(f'Monday edition: reusing Friday Bloomberg Excel {XP} (Sunday-open rows and SAIBOR left TK)')
XW = None
if os.path.exists(XP):
    import bbg_sheet, importlib.util as _iu
    _sp = _iu.spec_from_file_location('bloomberg_excel', 'dmw/readers/bloomberg_excel.py'); _be = _iu.module_from_spec(_sp); _sp.loader.exec_module(_be)
    XW = bbg_sheet.locate(XP, _be.check_layout)     # one-sheet export or the team's full workbook (Saad 13 Dec 2026)
    if isinstance(XW, list):
        alert(f'Bloomberg Excel {XP}: slide 3 layout not found on any sheet ({XW}); Bloomberg cells stay TK'); XW = None
xv = lambda c: XW[c].value
def xshow(x, kind):
    if not isinstance(x, (int, float)): return str(x).strip()          # "N/A" as printed (history: N/A on 309 P/E cells)
    return {'n1': num(x, 1), 'n2': num(x, 2), 'p': pct(x * 100), 'b': bps(x)}[kind]
from fmt import bps
XMAP = []   # (excel label cell, [(excel cell, slot, kind)])
def xblk(r0, n, lc, cols, tab, row0, kinds, cs=(1, 2, 3, 4)):
    for i in range(n):
        XMAP.append((f'{lc}{r0 + i}', [(f'{col}{r0 + i}', f's3.{tab}.r{row0 + i}c{c}.0', k) for col, c, k in zip(cols, cs, kinds)]))
# Sector rows (audit B-08): the Excel's top and bottom 5 can be in another order than the table's, and its labels are
# Bloomberg short names. Each table row takes the Excel row in the same block whose Index Level equals the table's
# Last Close (1 dp); no such row: the P/E stays TK and the run messages Saad.
def xsec(lc, cols, row0):
    for j in range(5):
        r = row0 + j; shown = E.get(f's3.tasi.r{r}c1.0')
        hit = [3 + i for i in range(5) if XW is not None and isinstance(xv(f'{cols[0]}{3 + i}'), (int, float))
               and num(xv(f'{cols[0]}{3 + i}'), 1) == shown]
        if shown in (None, 'TK') or XW is None or (MON_SKIP and MON_SKIP(f's3.tasi.r{r}c3.0')):
            continue   # Monday: sector P/E waits for Monday's Excel by rule, no alert
        if len(hit) != 1:
            alert(f"sector P/E for {E.get(f's3.tasi.r{r}c0.0')} TK: no single Excel row in {lc}3-{lc}7 with Index Level {shown}")
            continue
        i = hit[0]
        XMAP.append((f'{lc}{i}', [(f'{col}{i}', f's3.tasi.r{r}c{c}.0', k) for col, c, k in zip(cols, (1, 2, 3, 4), ('n1', 'p', 'n1', 'p'))]))
xsec('A', 'BCDE', 4); xsec('H', 'IJKL', 12)
for r0, lc, cols, row in ((11, 'A', 'BCDE', 4), (11, 'H', 'IJKL', 12), (19, 'A', 'BCDE', 20), (19, 'H', 'IJKL', 28)):
    xblk(r0, 5, lc, cols, 'tasi', row, ('n1', 'p', 'n1', 'n1'), cs=(7, 8, 9, 10))
xblk(35, 10, 'A', 'BCDE', 'markets', 2, ('n1', 'p', 'n1', 'p')); xblk(35, 10, 'G', 'HIJK', 'markets', 15, ('n1', 'p', 'n1', 'p'))
xblk(48, 12, 'A', 'BCDE', 'global', 2, ('n1', 'p', 'p', 'p')); xblk(48, 4, 'G', 'HIJK', 'global', 17, ('n2', 'b', 'b', 'b'))
XDIFF = []
for lab, cells in (XMAP if XW else []):
    for cell, slot, kind in cells:
        if MON_SKIP and MON_SKIP(slot): continue
        x = xshow(xv(cell), kind)
        if E.get(slot) == 'TK':
            fill('Slide 3 Bloomberg Excel', slot, x, f'A2.4 Saad\'s Bloomberg Excel, {cell} ({xv(lab)}) = {xv(cell)}; shown once by fmt.py')
        elif E.get(slot) is not None and E[slot] != x:
            XDIFF.append((xv(lab), slot, E[slot], x, xv(cell)))
# Cells Saad sends as his final slide (screenshot) when there is no Excel: slide3-from-saad.csv (slot, value, source),
# typed from the picture. Fills only slots still TK, like the Excel (Saad, 17 Dec 2026: "Add the ? data").
if os.path.exists(A + 'slide3-from-saad.csv'):
    for r in csv.DictReader(open(A + 'slide3-from-saad.csv', encoding='utf-8')):
        if E.get(r['slot']) == 'TK':
            fill("Slide 3 Saad's final slide", r['slot'], r['value'], r['source'])
# Forward P/E the team sends each day (dmw/readers/team_pe_sheet.py, 23 Dec 2026): only slots still TK, only the row dated M.
# A value Bloomberg gives as n.a. prints N/A (house history); a sector the sheet does not list stays TK.
MPE = {'MSCI World': 2, 'MSCI EM': 3, 'S&P 500': 4, 'Nasdaq': 5, 'FTSE 100': 6, 'STOXX 600': 7, 'DAX': 8, 'Nikkei 225': 9, 'Shanghai': 10, 'Hang Seng': 11,
       'TASI': 15, 'DFM': 16, 'ADX': 17, 'KSE': 18, 'QE': 19, 'MSM': 20, 'BHBX': 21, 'EGX': 22, 'BSX': 23, 'MASI': 24}
LONG = {v: k for k, v in SHORT.items()}
for pf, cells in (('Market PE', {f's3.markets.r{r}c3.0': c for c, r in MPE.items()}),
                  ('Sector PE', {f's3.tasi.r{r}c3.0': SFILE.get(LONG.get(E.get(f's3.tasi.r{r}c0.0'), E.get(f's3.tasi.r{r}c0.0') or '').lower())
                                 for r in (*range(4, 9), *range(12, 17))})):
    row = next((r for r in csv.DictReader(open(f'dmw/data/pe/{pf}.csv', encoding='utf-8')) if r['Date'] == str(M)), None)
    for slot, c in cells.items():
        if not row or not c or E.get(slot) != 'TK': continue
        na = c in row['Source'].split('; n.a.: ')[-1].split(';')[0].split(', ') if '; n.a.: ' in row['Source'] else False
        if row[c] or na: fill('Slide 3 forward P/E', slot, num(float(row[c]), 1) if row[c] else 'N/A', f'{pf}.csv {c} {M}: {row["Source"]}')
LOG.append(('Slide 3 Bloomberg Excel', 'differences', f'{len(XDIFF)}', 'kept value | Excel shown | Excel raw: ' + '; '.join(f'{a} {b}: {c} | {d} | {e}' for a, b, c, d, e in XDIFF)))

# ---------- calendars (L1, L2, L3): every read the run saved (calendar-extract.json, -2, -3 ...), joined by dmw/lib/calendars.py ----------
import calendars as cals
CX = cals.load(A, alert)                              # a calendar not read yet (e.g. only the Tadawul Data button has run): rows stay TK
CAL = CX['source']
EN_MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
cal_date = lambda iso: f"{iso[8:10]}-{EN_MON[int(iso[5:7]) - 1]}-{iso[2:4]}"          # History DB: dd-Mmm-yy (652 of 654)
ev_ids = ['r6', 'r7', 'r8'] + [f'r8{chr(98 + i)}' for i in range(max(0, len(CX['event']) - 3))]
for rid, r in zip(ev_ids, CX['event']):
    fill('Event calendar', f's2.flow.{rid}c0.0', cal_date(r['date']), 'History DB: dd-Mmm-yy on 652 of 654 calendar rows')
    fill('Event calendar', f's2.flow.{rid}c1.0', r['company_en'], f"L2.1 {r['type']}, {r['market']} included; L1.3 Tadawul for company events; name as Tadawul prints it (glossary); {r['source']}")
    if r.get('event_en'): fill('Event calendar', f's2.flow.{rid}c2.0', r['event_en'], 'History DB event form (L4.2), see calendar-extract.json source')
    else: fill('Event calendar', f's2.flow.{rid}c2.0', f"{r['type']} (SAR {r['sar_per_share']}/sh)", 'History DB: "Eligibility for Cash Dividend (SAR x/sh)", SAR at 2 dp (285 of 286)')
fill('Event calendar', 's2.flow.r9c0.0', CX['sources_used']['event'], 'B4.8 source line names the sources used')
ec_ids = ['r13', 'r14', 'r15'] + [f'r15{chr(98 + i)}' for i in range(max(0, len(CX['economic']) - 3))]
LOG.append(('Economic calendar', '(left out)', '', CX['left_out']))
for rid, r in zip(ec_ids, CX['economic']):       # L3.5 release-time order, as read
    fill('Economic calendar', f's2.flow.{rid}c0.0', cal_date(r['date']), 'History DB: dd-Mmm-yy (652 of 654)')
    fill('Economic calendar', f's2.flow.{rid}c1.0', r['name_en'], f"History DB: \"US\"/\"KSA\" prefix, period dropped (259 of 265); KSA rows before US rows (28 of 28); {r['time']}")
    fill('Economic calendar', f's2.flow.{rid}c3.0', r['prior'], r['rule'])
    fill('Economic calendar', f's2.flow.{rid}c4.0', r['estimate'], r['rule'])
fill('Slide 1 date', 's1.title.r1c3.0', edn.long_date(ED), 'History DB printed_date: Weekday, Month D, YYYY (edition date)')
fill('Economic calendar', 's2.flow.r16c0.0', CX['sources_used']['economic'], 'B4.8 sources actually used')

# rows: tables carry exactly the day's rows (B4.7): unused template rows deleted, extra rows cloned from the last one
s2 = D['slides'][1]; specs = {x['id']: x for x in D['slots']}
def resize(ids_used, base_ids, cols):
    global s2
    for rid in base_ids[len(ids_used):]:
        if f's2.flow.{rid}c0.0' in s2: s2 = s2.replace(tr(rid), '', 1); D['slots'][:] = [x for x in D['slots'] if not x['id'].startswith(f's2.flow.{rid}c')]
    last = base_ids[-1]; extra = ids_used[len(base_ids):]
    if extra:
        row = tr(last); s2 = s2.replace(row, row + ''.join(row.replace(f's2.flow.{last}', f's2.flow.{x}') for x in extra))
        for x in extra:
            for c in cols:
                sp = dict(specs[f's2.flow.{last}{c}.0']); sp['id'] = f's2.flow.{x}{c}.0'; D['slots'].append(sp)
tr = lambda rid: re.search(r'<tr[^>]*>(?:(?!<tr).)*?data-id="s2\.flow\.' + rid + r'c0\.0".*?</tr>', s2, re.S).group(0)
if CX['read']['event']:                           # B4.7 row trim only once that calendar is read
    resize(ev_ids[:len(CX['event'])], ['r6', 'r7', 'r8'], ('c0', 'c1', 'c2'))
if CX['read']['economic']:
    resize(ec_ids[:len(CX['economic'])], ['r13', 'r14', 'r15'], ('c0', 'c1', 'c3', 'c4'))
# news: not filled here. The run's own path fills the news in the decks (items.csv, rank.py, insert_news.py;
# Saad, 13 Dec 2026, audit C-05: the old news-items.csv path is removed).
D['slides'][1] = s2

out = put(h, D, E)
# glossary: a TK is shown in yellow on the slide (the template had no TK style)
out = out.replace("el.textContent=v==null?'':String(v);", "el.textContent=v==null?'':String(v);el.style.background=String(v)==='TK'?'#FFFF00':'';")
out = out.replace("function signColor(v){const t=String(v).trim();", "function signColor(v){const t=String(v).trim();if(t==='TK')return SIGN.zero;")
assert out.count("'#FFFF00'") == 1 and out.count("if(t==='TK')") == 1
TITLE = f'{ED.day} {ED.strftime("%b %Y")}'
out = re.sub(r'/\* 9 Dec 2026 edition, audit fill\..*?\*/', f'/* {TITLE} edition (market date {M}), fill from TREE.md only. Log: {LOGDIR}/fill-log.md */', out, flags=re.S)
out = out.replace('<title>DMW EN template, slides 1 to 3</title>', f'<title>DMW EN, {TITLE} edition</title>')
out = re.sub(r'<meta name="claude:search" content="[^"]*">', '<meta name="claude:search" content="A page-accurate web version of the first three pages of a daily equity market report in English, filled for one edition. Cards, index performance, sector and company tables, charts and calendars carry values; slots the rulebook does not cover show TK in yellow. Hover a cell to read its slot spec.">', out)
open(f'{OUT}/index.html', 'w', encoding='utf-8').write(out)

# ---------- log ----------
REV = subprocess.run(['git', 'log', '-1', '--format=%h', '--', 'dmw/decision-tree/TREE.md'], capture_output=True, text=True, encoding='utf-8', errors='replace').stdout.strip()
L = [f'# {TITLE} edition: fill log', '', f'Market date {M}; global date {G}. Rulebook: TREE.md ({REV}), plus the history DB where Saad asked (9 Dec 11 PM PKT). '
     'Each slot: value and the TREE rule or history count it follows, or TK and why.', '', CAL, '',
     f'Sector ties on the printed 1D %: {ties or "none"}.', '', '| Area | Slot | Value | Rule |', '|---|---|---|---|']
for a, s, v, r in LOG:
    v = v if not v.startswith('data:') else '(SVG chart)'
    L.append(f'| {a} | {s} | {v.replace("|", "/")} | {r.replace("|", "/")} |')
open(f'{LOGDIR}/fill-log.md', 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print(f'{len(E)} slots set ({sum(1 for v in E.values() if v == "TK")} TK); log rows {len(LOG)}')
print(E.get('s1.news.r2c0.p1.0'))
