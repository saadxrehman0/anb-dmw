"""Tie-out: recompute every computed slot of an audit edition from full-precision inputs (the repo
market CSVs, dmw/data/market), format with dmw/lib/fmt.py (round once), and compare to what the
artifact shows. Exit 1 on any mismatch. Run before every publish (TREE B4.6).
Usage: python dmw/audit/check_slots.py <artifact index.html> [market date YYYY-MM-DD, default 2026-12-08]
Covers: slide 1 TASI + Nomu cards, Index Performance (18), slide 3 sector tables (close, %Δ, YTD),
and the TASI bullet's opening figures (%, points, close, value change) when the bullet is filled.
Also fails on an empty row left inside a filled table (B4.7).
Does NOT cover: values pasted from Saad's Excel (shown as given), company tables, bullet wording,
calendars, chart drawings. Slots showing "TK" are skipped and listed.
(10 Dec 2026: generalised from the 9 Dec version, which hard-coded 8 Dec inputs; same results on the
9 Dec artifact.)"""
import sys, re, json, csv, calendar, datetime as dt, statistics as st
sys.path.insert(0, 'dmw/lib'); from fmt import num, pct
D = dt.date
art = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/dmw-artifact/index.html'
M = D.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else D(2026, 12, 8)
html = open(art).read()
E = json.loads(re.search(r'const EDITION=(\{.*?\});', html, re.S).group(1))
exp = {}

def series(name):
    r = list(csv.DictReader(open(f'dmw/data/market/{name}.csv', encoding='utf-8')))
    return {D.fromisoformat(x['Date']): (float(x['Close']), float(x['Value (SAR)']) if x['Value (SAR)'] else None)
            for x in r if x['Close'] and D.fromisoformat(x['Date']) <= M}
def back(d, months=0, years=0):
    y, m = d.year - years, d.month - months
    while m < 1: m += 12; y -= 1
    return D(y, m, min(d.day, calendar.monthrange(y, m)[1]))
def on_or_before(S, d): return S[max(k for k in S if k <= d)][0]
def last_before(S, d): return S[max(k for k in S if k < d)][0]
def avgw(S, lo, hi, lo_incl):
    return st.mean([v for d, (c, v) in S.items() if (d >= lo if lo_incl else d > lo) and d <= hi])
def perf(S):
    c = S[M][0]; prev = last_before(S, M); ch = lambda o: (c / o - 1) * 100
    pv = S[max(k for k in S if k < M)][1]
    return [ch(prev), ch(last_before(S, D(M.year, M.month, 1))), ch(last_before(S, D(M.year, 1, 1))),
            (S[M][1] / pv - 1) * 100,
            (avgw(S, back(M, 3), M, False) / avgw(S, back(M, 6), back(M, 3), True) - 1) * 100,
            (avgw(S, back(M, 6), M, False) / avgw(S, back(M, 12), back(M, 6), True) - 1) * 100,
            ch(on_or_before(S, back(M, years=1))), ch(on_or_before(S, back(M, years=3))),
            ch(on_or_before(S, back(M, years=5)))]
T = series('TASI'); N = series('Nomu')
pt, pn = perf(T), perf(N)
for i, x in enumerate(pt): exp[f's1.index.r5c{i}.0'] = pct(x)
for i, x in enumerate(pn): exp[f's1.index.r5c{9+i}.0'] = pct(x)
exp['s1.cards.r2c1.0'] = num(T[M][0], 2); exp['s1.cards.r2c1.1'] = pct(pt[0]); exp['s1.cards.r4c1.0'] = pct(pt[2])
exp['s1.cards.r3c1.0'] = 'SAR ' + num(T[M][1] / 1e9, 1) + ' bn'
exp['s1.cards.r2c5.0'] = num(N[M][0], 2); exp['s1.cards.r2c5.1'] = pct(pn[0]); exp['s1.cards.r4c5.0'] = pct(pn[2])
exp['s1.cards.r3c5.0'] = 'SAR ' + num(N[M][1] / 1e6, 1) + ' mn'

# Slide 3 sector tables: name shown (Tadawul name, H5.3 short forms) -> CSV file
FILE = {'Energy': 'Energy', 'Materials': 'Materials', 'Capital Goods': 'Capital Goods',
        'Commercial & Professional Svc': 'Commercial and Prof Svc', 'Transportation': 'Transportation',
        'Consumer Durables & Apparel': 'Consumer Durables and Apparel', 'Consumer Services': 'Consumer Services',
        'Media and Entertainment': 'Media and Entertainment', 'Consumer Discretionary': 'Cons Disc Dist and Retail',
        'Consumer Staples': 'Cons Staples Dist and Retail', 'Food & Beverages': 'Food and Beverages',
        'Household & Personal Products': 'Household and Personal Products',
        'Health Care Equipment & Svc': 'Health Care Equip and Svc', 'Pharma, Biotech & Life Science': 'Pharma Biotech and Life Sci',
        'Banks': 'Banks', 'Financial Services': 'Financial Services', 'Insurance': 'Insurance',
        'Software & Services': 'Software and Services', 'Telecommunication Services': 'Telecom Services',
        'Utilities': 'Utilities', 'REITs': 'REITs', "Real Estate Mgmt & Dev't": 'Real Estate Mgmt and Dev'}
for r in (4, 5, 6, 7, 8, 12, 13, 14, 15, 16):
    n = E.get(f's3.tasi.r{r}c0.0')
    if not n or n == 'TK': continue
    S = series(FILE[n]); c = S[M][0]
    exp[f's3.tasi.r{r}c1.0'] = num(c, 1)
    exp[f's3.tasi.r{r}c2.0'] = pct((c / last_before(S, M) - 1) * 100)
    exp[f's3.tasi.r{r}c4.0'] = pct((c / last_before(S, D(M.year, 1, 1)) - 1) * 100)

# TASI bullet opening figures (E3, B4.4), when filled
b = E.get('s1.news.r2c0.p1.0', '')
if b and not b.startswith('TK'):
    pts = T[M][0] - last_before(T, M)
    want = [pct(abs(pt[0]))[:-1], num(pts, 1), num(T[M][0], 2), pct(abs(pt[3]))[:-1]]
    got = re.match(r'TASI \w+ \w+ ([\d.]+)% \((-?[\d.,]+) points\) to close at ([\d,.]+)\. Trading value \w+ by ([\d.]+)%', b)
    exp['bullet: %, points, close, value %'] = ' | '.join(want)
    E['bullet: %, points, close, value %'] = ' | '.join(got.groups()) if got else '(opening not in E3 form)'

tk = [k for k, v in exp.items() if E.get(k) == 'TK']
bad = [(k, E.get(k), v) for k, v in exp.items() if E.get(k) != v and k not in tk]
print(f"market date {M}: checked {len(exp) - len(tk)} computed slots, {len(bad)} mismatch, {len(tk)} TK skipped")
for k, got, want in bad: print(f"  MISMATCH {k}: shows {got!r}, should be {want!r}")
for k in tk: print(f"  TK {k} (should be {exp[k]!r})")

# --- Empty rows (TREE B4.7): tables flex to the day's rows. In each run of data rows
# (rows with 2+ slot cells), a row left empty while others are filled must be deleted.
slides = json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>', html, re.S).group(1))['slides']
empty_rows, unfilled = [], []
for si, sl in enumerate(slides, 1):
    for tb in re.findall(r'<table.*?</table>', sl, re.S):
        frame = (re.search(r'data-frame="([^"]+)"', tb) or [None, '?'])[1]
        runs, cur = [], []
        for tr in re.findall(r'<tr.*?</tr>', tb, re.S):
            ids = re.findall(r'class="slot" data-id="([^"]+)"', tr)
            if len({i.rsplit('.', 1)[0] for i in ids}) >= 2: cur.append(ids)
            elif cur: runs.append(cur); cur = []
        if cur: runs.append(cur)
        for run in runs:
            filled = [any(E.get(i, '').strip() for i in ids) for ids in run]
            if not any(filled): unfilled.append(f"{frame} rows {run[0][0].split('.')[2]}..{run[-1][0].split('.')[2]}")
            else: empty_rows += [ids[0].rsplit('.', 2)[0] + '.' + ids[0].split('.')[2] for ids, f in zip(run, filled) if not f]
print(f"empty rows inside filled tables: {len(empty_rows)}")
for r in empty_rows: print(f"  EMPTY ROW {r}: delete it (B4.7)")
for u in unfilled: print(f"  not filled yet: {u}")
sys.exit(1 if bad or empty_rows else 0)
