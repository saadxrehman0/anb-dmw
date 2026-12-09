"""10 Dec 2026 audit edition (market date 9 Dec 2026): build the empty DMW EN template copy and fill it.
Rulebook: dmw/decision-tree/TREE.md only. Every fill below names its TREE rule; a slot with no rule
shows TK and its reason goes to the fill log. Numbers are formatted once by dmw/lib/fmt.py (B4.6).
Usage: python dmw/audit/2026-12-10-build.py <9 Dec artifact html> <out dir> <charts dir>
Writes <out>/empty.html (the template: 9 Dec artifact with EDITION cleared and the deleted Event row
put back), <out>/index.html (10 Dec fill) and dmw/audit/2026-12-10/fill-log.md.
Inputs: market CSVs (9 Dec rows appended by 2026-12-10-append-0909.py), the 9 Dec Tadawul extracts in
dmw/audit/data/2026-12-09/, calendar reads listed in CAL below (read 9 Dec evening, built-in browser)."""
import sys, re, json, csv, base64, datetime as dt
sys.path.insert(0, 'dmw/lib'); from fmt import num, pct
BASE, OUT, CH = sys.argv[1:4]
M = dt.date(2026, 12, 9)
A = 'dmw/audit/data/2026-12-09/'
f = lambda s: float(s.replace(',', '').replace('%', '').strip())
E, LOG = {}, []          # EDITION map; log rows (area, slot(s), value, rule or TK reason)
def fill(area, slot, val, rule):
    E[slot] = val; LOG.append((area, slot, val, rule))
def tk(area, slot, reason, would=''):
    E[slot] = 'TK'; LOG.append((area, slot, 'TK', 'TK: ' + reason + (f' (source value: {would})' if would else '')))

# ---------- template ----------
h = open(BASE).read()
data_m = re.search(r'(<script id="data" type="application/json">)(.*?)(</script>)', h, re.S)
D = json.loads(data_m.group(2))
s2 = D['slides'][1]
tr = lambda rid: re.search(r'<tr[^>]*>(?:(?!<tr).)*?data-id="s2\.flow\.' + rid + r'c0\.0".*?</tr>', s2, re.S).group(0)
r7 = tr('r7')
if 's2.flow.r8c0.0' not in s2:                       # put back the Event row deleted on 9 Dec (B4.7)
    s2 = s2.replace(r7, r7 + r7.replace('s2.flow.r7', 's2.flow.r8'))
D['slides'][1] = s2
def put(html, d, edition):
    html = re.sub(r'(<script id="data" type="application/json">).*?(</script>)', lambda m: m.group(1) + json.dumps(d, ensure_ascii=False) + m.group(2), html, flags=re.S)
    return re.sub(r'const EDITION=\{.*?\};', lambda m: 'const EDITION=' + json.dumps(edition, ensure_ascii=False) + ';', html, flags=re.S)
empty = put(h, D, {})
empty = re.sub(r'/\* 9 Dec 2026 edition, audit fill\..*?\*/', '/* Empty template. The daily fill goes in EDITION. */', empty, flags=re.S)
open(f'{OUT}/empty.html', 'w').write(empty)

# ---------- inputs ----------
def series(name):
    return {dt.date.fromisoformat(r['Date']): r for r in csv.DictReader(open(f'dmw/data/market/{name}.csv', encoding='utf-8')) if r['Close']}
T, N = series('TASI'), series('Nomu')
assert M in T and M in N
dd = json.load(open(A + 'detailed-daily-extract.json'))
# Company % change, rounded once (B4.6, Saad 9 Dec 2026 11:08 PM): close / previous session close - 1 at full precision,
# previous close from the 8 Dec Detailed Daily report. Must tie to Tadawul's printed 2 dp, else stop.
PREV = {r['Code']: float(r['Close']) for r in csv.DictReader(open('dmw/audit/data/2026-12-08/detailed-daily-close-extract.csv'))}
def full_chg(row):
    v = (f(row[2]) / PREV[row[0]] - 1) * 100
    assert abs(round(v, 2) - f(row[3])) < 0.0051, f'{row[1]}: computed {v:.4f}% does not tie to printed {row[3]}'
    return v
SEC = json.load(open(A + 'indices-performance-extract.json'))

# ---------- slide 1: cards + Index Performance (B4.4, computed exactly as check_slots.py) ----------
cs_src = open('dmw/audit/check_slots.py').read()
calc = cs_src[cs_src.index('def series(name):'):cs_src.index("T = series('TASI')")]
g = {'D': dt.date, 'M': M, 'csv': csv, 'calendar': __import__('calendar'), 'st': __import__('statistics')}
exec(calc, g)
TS, NS = g['series']('TASI'), g['series']('Nomu')
pt, pn = g['perf'](TS), g['perf'](NS)
names = ['DoD', 'MTD', 'YTD', 'Value Traded DoD', 'Value Traded 3M', 'Value Traded 6M', '1Y', '3Y', '5Y']
fill('TASI card', 's1.cards.r2c1.0', num(TS[M][0], 2), 'B4.4 TASI close at 2 decimals, from TASI CSV')
fill('TASI card', 's1.cards.r2c1.1', pct(pt[0]), 'B4.4 TASI DoD %')
fill('TASI card', 's1.cards.r3c1.0', 'SAR ' + num(TS[M][1] / 1e9, 1) + ' bn', 'B4.2 house format (SAR bn, 1 dp), A2c.1 TASI card in bn')
fill('TASI card', 's1.cards.r4c1.0', pct(pt[2]), 'B4.4 TASI YTD %')
for i, x in enumerate(pt): fill('Index Performance TASI', f's1.index.r5c{i}.0', pct(x), f'B4.4 TASI {names[i]}')
fill('Nomu card', 's1.cards.r2c5.0', num(NS[M][0], 2), 'B4.4 Nomu card: same Close rule (2 dp)')
fill('Nomu card', 's1.cards.r2c5.1', pct(pn[0]), 'B4.4 Nomu card DoD %')
fill('Nomu card', 's1.cards.r3c5.0', 'SAR ' + num(NS[M][1] / 1e6, 1) + ' mn', 'B4.4 Nomu Value Traded in SAR mn, 1 dp')
fill('Nomu card', 's1.cards.r4c5.0', pct(pn[2]), 'B4.4 Nomu card YTD %')
for i, x in enumerate(pn): fill('Index Performance Nomu', f's1.index.r5c{9+i}.0', pct(x), f'B4.4 Nomu {names[i]}')

# ---------- slide 3: sector tables (E1.3 copy from Indices Performance; H5.3 names; B4.2 1 dp) ----------
SHORT = {'Consumer Discretionary Distribution & Retail': 'Consumer Discretionary', 'Consumer Staples Distribution & Retail': 'Consumer Staples'}
secs = []
for code, txt in SEC.items():
    m = re.match(r"(.+?) (-?[\d,]+\.\d+) (-?[\d.]+)% \|\|", txt)
    ytd = re.search(r'% Change (-?[\d.,]+)', txt).group(1)
    secs.append((m.group(1), f(m.group(2)), f(m.group(3)), f(ytd)))
secs.sort(key=lambda z: -z[2])
top, bot = secs[:5], sorted(secs, key=lambda z: z[2])[:5]
ties = [a for a in secs if sum(1 for b in secs if b[2] == a[2]) > 1]
for rows_, tbl in ((top, range(4, 9)), (bot, range(12, 17))):
    for (name, lvl, d1, y), r in zip(rows_, tbl):
        area = 'Slide 3 sectors'
        fill(area, f's3.tasi.r{r}c0.0', SHORT.get(name, name), 'E1.3 Tadawul sector name; H5.3 two short names')
        fill(area, f's3.tasi.r{r}c1.0', num(lvl, 1), 'E1.3 Index Level = Last Close; B4.2 slide 3 Last Close 1 dp')
        fill(area, f's3.tasi.r{r}c2.0', pct(d1), 'E1.3 1D Return as printed; B4.2 1 dp')
        tk(area, f's3.tasi.r{r}c3.0', 'sector forward P/E comes from Saad\'s Bloomberg Excel (A2.4), not given yet')
        fill(area, f's3.tasi.r{r}c4.0', pct(y), 'E1.3 YTD from "31 Dec. Value" / "% Change" as printed; B4.2 1 dp')

# ---------- slide 3: company tables (A2.1, E1.1 Detailed Daily; H5.1 trading names; B4.2) ----------
blocks = (('gainers', range(4, 9), 'Top Performers - Companies = Detailed Daily Top Gainers'),
          ('losers', range(12, 17), 'Top Laggards - Companies = Detailed Daily Top Losers'),
          ('val', range(20, 25), 'Value Leaders = Detailed Daily Most Active By Value'),
          ('vol', range(28, 33), 'Volume Leaders = Detailed Daily Most Active By Volume'))
for key, rr, what in blocks:
    for row, r in zip(dd[key], rr):
        code, name, close, chg, vol, val, mcap = row
        area = 'Slide 3 companies'
        fill(area, f's3.tasi.r{r}c6.0', name, f'A2.1/E1.1 {what}; H5.1 trading name as printed')
        fill(area, f's3.tasi.r{r}c7.0', num(f(close), 1), 'B4.2 slide 3 Last Close 1 dp')
        fill(area, f's3.tasi.r{r}c8.0', pct(full_chg(row)), 'B4.6 close / 8 Dec close - 1 at full precision, rounded once to 1 dp; ties to Tadawul 2 dp')
        fill(area, f's3.tasi.r{r}c9.0', num(f(vol) / 1e6, 1), 'E1.1 volume (Companies List); B4.4 scaling to mn is house format')
        fill(area, f's3.tasi.r{r}c10.0', num(f(val) / 1e6, 1), 'E1.1 value traded (Companies List); scaling to SAR mn is house format')

# ---------- slide 1: TASI bullet (E2, E3, B4.4) ----------
def band(x):
    a = abs(float(pct(x)[:-1]))
    return 0 if a < 1 else 1 if a < 5 else 2 if a < 9.5 else 3
FIRST = [('edged up', 'edged down'), ('rose', 'fell'), ('jumped', 'slumped'), ('surged', 'plunged')]
WHICH = [('inched up', 'inched down'), ('increased', 'decreased'), ('climbed', 'dropped'), ('soared', 'tumbled')]
d = pt[0]; dn = 1 if float(pct(d)[:-1]) < 0 else 0
pts = TS[M][0] - g['last_before'](TS, M)
open_s = f"TASI {FIRST[band(d)][dn]} {pct(abs(d))} ({num(pts, 1)} points) to close at {num(TS[M][0], 2)}."
vchg = pt[3]
val_s = f"Trading value {'increased' if vchg >= 0 else 'decreased'} by {pct(abs(vchg))} compared with the previous session."
lag = dd['losers' if dn else 'gainers'][:3]
CO = {r['Code']: r for r in csv.DictReader(open('dmw/data/companies.csv', encoding='utf-8'))}
cp = [full_chg(x) for x in lag]; nm = [f"{CO[x[0]]['Long Name - English']} ({CO[x[0]]['Bloomberg Ticker']})" for x in lag]  # history: Long Name + (ticker), 100 of 100
b0, b1, b2 = (band(x) for x in cp)
if b1 == b2:
    comp = f"Among the top {'decliners' if dn else 'gainers'}, {nm[0]} {FIRST[b0][dn]} {pct(abs(cp[0]))}, followed by {nm[1]} and {nm[2]}, which {WHICH[b1][dn]} {pct(abs(cp[1]))[:-1]}% and {pct(abs(cp[2]))}, respectively."
else:
    comp = f"Among the top {'decliners' if dn else 'gainers'}, {nm[0]} and {nm[1]} {FIRST[b0][dn]} {pct(abs(cp[0]))} and {pct(abs(cp[1]))}, respectively, followed by {nm[2]}, which {WHICH[b2][dn]} {pct(abs(cp[2]))}."
SECF = [('edging up', 'edging down'), ('rising', 'falling'), ('jumping', 'slumping'), ('surging', 'plunging')]
lead = (bot if dn else top); tied = [z for z in lead if pct(z[2]) == pct(lead[0][2])]
role = 'top laggard' if dn else 'top gainer'
if len(tied) == 1:
    sec_s = f"The {tied[0][0]} sector was the {role}, {SECF[band(tied[0][2])][dn]} {pct(abs(tied[0][2]))}."
else:
    sec_s = f"The {' and '.join(z[0] for z in tied)} sectors were the {role}s, {SECF[band(tied[0][2])][dn]} {pct(abs(tied[0][2]))}."
bullet = f"{open_s} {val_s} {sec_s} {comp} (Tadawul)"
fill('TASI bullet', 's1.news.r2c0.p1.0', bullet,
     'E3 opening + trading value sentence + company sentence; E2 3 decliners from Top Laggards - Companies (slide 3); '
     'B4.4 points and value change from TASI CSV. History DB (100 editions): sector frame "The X sector was the top '
     'gainer/laggard, <E3 sector verb> Y%." (Tadawul sector name), names Long Name + (Bloomberg ticker) 100/100, credit "(Tadawul)" 99/100')

# ---------- charts (A2c) ----------
svg = lambda p: 'data:image/svg+xml;base64,' + base64.b64encode(open(p, 'rb').read()).decode()
fill('Charts', 's1.chart1', svg(f'{CH}/tasi_perf.svg'), 'A2c.1 TASI Performance from TASI CSV, 1 Jan 2025 to 9 Dec 2026')
LOG.append(('Charts', 's1.chart2', '(empty)', 'TK: A2c.2 P/E and DY are OPEN items, chart box left empty (no source)'))
fill('Charts', 's3.chart1', svg(f'{CH}/sector_ytd.svg'), 'A2c.3 Sector YTD from sector CSVs; names Mapping.xlsx appendix Preferred sector')

# ---------- slide 3 global tables: A2.4 Saad's Excel ----------
gl = sorted(s['id'] for s in D['slots'] if s['id'].startswith(('s3.markets.', 's3.global.')) and not s.get('kind', '').startswith('Static'))   # all value slots, from the template
for k in gl: E[k] = 'TK'
LOG.append(('Slide 3 global tables', f'{len(gl)} slots in s3.markets and s3.global', 'TK',
            "TK: A2.4 International, Regional, Commodities and Interest Rates come in Saad's one Bloomberg Excel on the "
            'morning of the edition; not given. A2.3 Yahoo coverage is OPEN, so no part is filled from Yahoo'))
# Regional Markets, Saudi (TASI) row: same Tadawul figures as the TASI card (A2.1, B4.4; Saad 9 Dec 2026 11:13 PM). P/E* stays Bloomberg.
fill('Slide 3 Regional TASI', 's3.markets.r15c1.0', num(TS[M][0], 1), 'A2.1/B4.4 TASI close from TASI CSV; B4.2 slide 3 Last Close 1 dp (history: 10,223.8)')
fill('Slide 3 Regional TASI', 's3.markets.r15c2.0', pct(pt[0]), 'B4.4 TASI DoD %, same as the TASI card')
fill('Slide 3 Regional TASI', 's3.markets.r15c4.0', pct(pt[2]), 'B4.4 TASI YTD %, same as the TASI card')
# International rows whose 9 Dec session had closed at the read (Saad 9 Dec 2026 11:40 PM); US and MSCI rows stay TK until their close.
YI = json.load(open(A + 'yahoo-international-extract.json'))['rows']
GI = {dt.date.fromisoformat(r['Date']): r for r in csv.DictReader(open('dmw/data/market/Global indices.csv', encoding='utf-8'))}
GB = lambda col, d: float(next(GI[x][col] for x in sorted(GI, reverse=True) if x <= d and GI[x][col]))
for col, row in (('FTSE 100', 6), ('STOXX 600', 7), ('DAX', 8), ('Nikkei 225', 9), ('Shanghai Comp', 10), ('Hang Seng', 11)):
    y = YI[col]; c8 = GB(col, dt.date(2026, 12, 8)); c31 = GB(col, dt.date(2025, 12, 31))
    fill('Slide 3 International', f's3.markets.r{row}c1.0', num(y['close'], 1), f'Yahoo {y["symbol"]} close 9 Dec (session closed); B4.2 1 dp')
    fill('Slide 3 International', f's3.markets.r{row}c2.0', pct((y['close'] / c8 - 1) * 100), 'close / CSV 8 Dec close - 1, rounded once')
    fill('Slide 3 International', f's3.markets.r{row}c4.0', pct((y['close'] / c31 - 1) * 100), 'close / CSV last 2025 close - 1, rounded once')
# Interest Rates, SOFR 3M/6M = FRED SOFR90DAYAVG/SOFR180DAYAVG (equal to the CSV on all 1,731 shared days; Saad 9 Dec 2026).
# History format: Last Close 2 dp; changes in bps, whole numbers, negatives in brackets, e.g. "(12) bps".
FR = json.load(open(A + 'fred-sofr-extract.json'))['rows']
def bps(x):
    v = num(x, 0)
    return f"({v.lstrip('-')}) bps" if v.startswith('-') else f'{v} bps'
for col, row in (('SOFR 90D Avg', 19), ('SOFR 180D Avg', 20)):
    v = float(FR['2026-12-09'][col]); p = float(FR['2026-12-08'][col]); m = float(FR['2026-11-30'][col]); y = float(FR['2025-12-31'][col])
    fill('Slide 3 Rates', f's3.global.r{row}c1.0', num(v, 2), f'FRED {col} 9 Dec; history: 2 dp')
    fill('Slide 3 Rates', f's3.global.r{row}c2.0', bps((v - p) * 100), 'vs 8 Dec, bps, rounded once')
    fill('Slide 3 Rates', f's3.global.r{row}c3.0', bps((v - m) * 100), 'vs 30 Nov (last of previous month), bps')
    fill('Slide 3 Rates', f's3.global.r{row}c4.0', bps((v - y) * 100), 'vs 31 Dec 2025, bps')
# Other regional rows from Yahoo (Saad 9 Dec 2026 11:14 PM). prev close must equal the CSV 8 Dec close; YTD base = CSV 31 Dec 2025.
YR = json.load(open(A + 'yahoo-regional-extract.json'))['rows']
RG = {dt.date.fromisoformat(r['Date']): r for r in csv.DictReader(open('dmw/data/market/Regional indices.csv', encoding='utf-8'))}
for col, row in (('DFM', 16), ('ADX', 17), ('KSE', 18), ('QE', 19), ('MSM', 20), ('BHBX', 21), ('EGX', 22), ('MASI', 24)):
    y = YR[col]; c8 = float(RG[dt.date(2026, 12, 8)][col]); c31 = float(RG[dt.date(2025, 12, 31)][col])
    assert abs(y['prev'] - c8) < 0.06, (col, y['prev'], c8)
    fill('Slide 3 Regional', f's3.markets.r{row}c1.0', num(y['close'], 1), f'{y["symbol"]} close 9 Dec; B4.2 1 dp')
    fill('Slide 3 Regional', f's3.markets.r{row}c2.0', pct((y['close'] / c8 - 1) * 100), 'close / CSV 8 Dec close - 1 (= Yahoo prev close), rounded once')
    fill('Slide 3 Regional', f's3.markets.r{row}c4.0', pct((y['close'] / c31 - 1) * 100), 'close / CSV 31 Dec 2025 close - 1, rounded once')

# ---------- calendars (L1, L2, L3) ----------
CAL = """Reads, 9 Dec 2026 evening PKT, built-in browser, one page each:
 Tadawul Dividends Calendar (Main, Nomu), General Assembly Calendar (Main, Nomu), Corporate Actions (Main, Nomu);
 Argaam calendar (marketid 3); GASTAT statistical release calendar; IMF DSBB SAU advance release calendar;
 investing.com economic calendar (US + Saudi Arabia, 10 Dec 2026, US Eastern time)."""
# Event calendar: one row on 10 Dec (Nomu 9601 eligibility SAR 2.00; Argaam agrees: ALRASHEED)
fill('Event calendar', 's2.flow.r6c0.0', '10-Dec-26', 'History DB: dd-Mmm-yy on 652 of 654 calendar rows')
fill('Event calendar', 's2.flow.r6c1.0', 'Mohammed Hadi Al Rasheed and Partners Co.', 'L2.1 cash dividend eligibility, Nomu included; L1.3 Tadawul for company events; name as Tadawul prints it (glossary)')
fill('Event calendar', 's2.flow.r6c2.0', 'Eligibility for Cash Dividend (SAR 2.00/sh)', 'History DB: "Eligibility for Cash Dividend (SAR x/sh)", SAR at 2 dp (285 of 286)')
fill('Event calendar', 's2.flow.r9c0.0', 'Tadawul', 'B4.8 source line names the sources used')
# Economic calendar: 5 rows in release-time order (L3.5)
ECON = [  # (slot row, source name, release time, prior, estimate, rule)
    ('r13', 'KSA Industrial Production YoY', '9:00 Riyadh (01:00 US Eastern)', '-10.9%', '-', 'L3.2 GASTAT + IMF ARC both 10 Dec; series in history; L3.6 Prior = Sep first print, Estimate "-"'),
    ('r14', 'US Core CPI (MoM)', '08:30 ET, 3 stars', '0.3%', '0.2%', 'L3.1 3-star, series in history (US Core CPI (MoM))'),
    ('r15', 'US CPI (YoY)', '08:30 ET, 3 stars', '3.7%', '3.7%', 'L3.1 3-star, series in history (US CPI (YoY))'),
    ('r15b', 'US Initial Jobless Claims', '08:30 ET, 3 stars', '181.0K', '192.0K', 'L3.1 3-star, series in history (US Initial Jobless Claims); B4.2 1 dp on source 181K / 192K'),
    ('r15c', 'US 30-Year Bond Auction', '13:00 ET, 3 stars', '5.4%', '-', 'L3.1 3-star, series in history (US 30-Year Bond Auction); B4.2 1 dp on source 5.441%; Estimate "-": history shows "-" on all 42 auction rows'),
]
LOG.append(('Economic calendar', '(left out)', '', 'L3.1: CPI (MoM) (Nov) is 3-star but its series is not in the history; '
            'Saudi Thomson Reuters IPSOS PCSI (1 star) not in the history series list (L3.2)'))
for rid, name, when, prior, est, rule in ECON:
    fill('Economic calendar', f's2.flow.{rid}c0.0', '10-Dec-26', 'History DB: dd-Mmm-yy (652 of 654)')
    fill('Economic calendar', f's2.flow.{rid}c1.0', name, f'History DB: "US"/"KSA" prefix, period dropped (259 of 265); KSA rows before US rows (28 of 28); {when}')
    fill('Economic calendar', f's2.flow.{rid}c3.0', prior, rule)
    if est is None: tk('Economic calendar', f's2.flow.{rid}c4.0', 'B4.3 no source number: investing.com shows no forecast (L3.6 "-" is for Saudi rows only)')
    else: fill('Economic calendar', f's2.flow.{rid}c4.0', est, rule)
fill('Slide 1 date', 's1.title.r1c3.0', 'Thursday, December 10, 2026', 'History DB printed_date: Weekday, Month D, YYYY (edition date)')
fill('Economic calendar', 's2.flow.r16c0.0', 'GASTAT, Investing.com', 'B4.8 sources actually used')

# rows: Event table carries 1 row (delete r7, r8); Economic table 5 rows (add r15b, r15c) (B4.7, L table rule)
s2 = D['slides'][1]
s2 = s2.replace(tr('r8') if 's2.flow.r8c0.0' in s2 else '', '', 1)
s2 = s2.replace(tr('r7'), '', 1)
r15 = tr('r15')
s2 = s2.replace(r15, r15 + r15.replace('s2.flow.r15', 's2.flow.r15b') + r15.replace('s2.flow.r15', 's2.flow.r15c'))
D['slides'][1] = s2
specs = {s['id']: s for s in D['slots']}
for rid in ('r15b', 'r15c'):
    for c in ('c0', 'c1', 'c3', 'c4'):
        sp = dict(specs[f's2.flow.r15{c}.0']); sp['id'] = f's2.flow.{rid}{c}.0'; D['slots'].append(sp)
D['slots'] = [s for s in D['slots'] if not re.match(r's2\.flow\.r[78]c', s['id'])]

out = put(h, D, E)
# glossary: a TK is shown in yellow on the slide (the template had no TK style)
out = out.replace("el.textContent=v==null?'':String(v);", "el.textContent=v==null?'':String(v);el.style.background=String(v)==='TK'?'#FFFF00':'';")
out = out.replace("function signColor(v){const t=String(v).trim();", "function signColor(v){const t=String(v).trim();if(t==='TK')return SIGN.zero;")
assert out.count("'#FFFF00'") == 1 and out.count("if(t==='TK')") == 1
out = re.sub(r'/\* 9 Dec 2026 edition, audit fill\..*?\*/', '/* 10 Dec 2026 edition (market date 9 Dec 2026), audit fill from TREE.md only. Log: dmw/audit/2026-12-10/fill-log.md */', out, flags=re.S)
out = out.replace('<title>DMW EN template, slides 1 to 3</title>', '<title>DMW EN, 10 Dec 2026 audit edition</title>')
out = re.sub(r'<meta name="claude:search" content="[^"]*">', '<meta name="claude:search" content="A page-accurate web version of the first three pages of a daily equity market report in English, filled for one edition. Cards, index performance, sector and company tables, charts and calendars carry values; slots the rulebook does not cover show TK in yellow. Hover a cell to read its slot spec.">', out)
open(f'{OUT}/index.html', 'w').write(out)

# ---------- log ----------
L = ['# 10 Dec 2026 audit edition: fill log', '', 'Market date 9 Dec 2026. Rulebook: TREE.md (main, c5eb0f3), plus the history DB where Saad asked (9 Dec 11 PM PKT). '
     'Each slot: value and the TREE rule or history count it follows, or TK and why.', '', CAL, '',
     f'Sector ties on the printed 1D %: {ties or "none"}.', '', '| Area | Slot | Value | Rule |', '|---|---|---|---|']
for a, s, v, r in LOG:
    v = v if not v.startswith('data:') else '(SVG chart)'
    L.append(f'| {a} | {s} | {v.replace("|", "/")} | {r.replace("|", "/")} |')
open('dmw/audit/2026-12-10/fill-log.md', 'w').write('\n'.join(L) + '\n')
print(f'{len(E)} slots set ({sum(1 for v in E.values() if v == "TK")} TK); log rows {len(LOG)}')
print(bullet)
