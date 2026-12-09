"""Tie-out: recompute every computed slot of the 9 Dec 2026 audit edition from full-precision
inputs, format with dmw/lib/fmt.py (round once), and compare to what the artifact shows.
Exit 1 on any mismatch. Run before every publish (TREE B4.6).
Covers: slide 1 TASI + Nomu cards, Index Performance (18), slide 3 sector tables (close, %Δ, YTD).
Also fails on an empty row left inside a filled table (B4.7).
Does NOT cover: values pasted from Saad's Excel (shown as given), bullet text, chart drawings."""
import sys, re, json, io, contextlib, datetime as dt, statistics as st
sys.path.insert(0, 'dmw/lib'); from fmt import num, pct
D = dt.date
art = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/dmw-artifact/index.html'
E = json.loads(re.search(r'const EDITION=(\{.*?\});', open(art).read(), re.S).group(1))
exp = {}

# --- TASI: sheet rows 2024-12-19..2026-12-08 (date, close, value) + older closes from the sheet
T = {D.fromisoformat(d): (c, v) for d, c, v in json.load(open('dmw/audit/data/tasi-2024-12-19_2026-12-08.json'))}
TC = {D(2023, 12, 7): 11225.35, D(2021, 12, 8): 10991.80}          # TASI sheet rows 983, 486
cl = lambda d: T[d][0] if d in T else TC[d]
VT = {d: v for d, (c, v) in T.items()}
def avgw(V, lo, hi, lo_incl): return st.mean([v for d, v in V.items() if (d >= lo if lo_incl else d > lo) and d <= hi])
def perf(close, V, base):
    c = close(D(2026, 12, 8)); ch = lambda o: (c / o - 1) * 100
    return [ch(close(D(2026, 12, 7))), ch(close(D(2026, 11, 30))), ch(close(D(2025, 12, 31))),
            (V[D(2026, 12, 8)] / V[D(2026, 12, 7)] - 1) * 100,
            (avgw(V, D(2026, 9, 8), D(2026, 12, 8), False) / avgw(V, D(2026, 6, 8), D(2026, 9, 8), True) - 1) * 100,
            (avgw(V, D(2026, 6, 8), D(2026, 12, 8), False) / avgw(V, D(2025, 12, 8), D(2026, 6, 8), True) - 1) * 100,
            ch(close(D(2025, 12, 8))), ch(close(D(2023, 12, 7))), ch(close(D(2021, 12, 8)))]
pt = perf(cl, VT, 0)
for i, x in enumerate(pt): exp[f's1.index.r5c{i}.0'] = pct(x)
exp['s1.cards.r2c1.0'] = num(cl(D(2026, 12, 8)), 2)
exp['s1.cards.r2c1.1'] = pct(pt[0]); exp['s1.cards.r4c1.0'] = pct(pt[2])
exp['s1.cards.r3c1.0'] = 'SAR ' + num(VT[D(2026, 12, 8)] / 1e9, 1) + ' bn'

# --- Nomu: inputs from the Nomu audit script (sheet rows)
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('dmw/audit/2026-12-09-nomu-index-performance.py').read(), g)
NC = {D.fromisoformat(k): v for k, v in g['C'].items()}
pn = perf(lambda d: NC[d], g['V'], 0)
for i, x in enumerate(pn): exp[f's1.index.r5c{9+i}.0'] = pct(x)
exp['s1.cards.r2c5.0'] = num(NC[D(2026, 12, 8)], 2)
exp['s1.cards.r2c5.1'] = pct(pn[0]); exp['s1.cards.r4c5.0'] = pct(pn[2])
exp['s1.cards.r3c5.0'] = 'SAR ' + num(g['V'][D(2026, 12, 8)] / 1e6, 1) + ' mn'

# --- Slide 3 sector tables: closes from the sector audit script (sheet rows)
g2 = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('dmw/audit/2026-12-09-sector-tables.py').read(), g2)
alias = {'Consumer Staples': 'Consumer Staples Distribution & Retail', 'Consumer Discretionary': 'Consumer Discretionary Distribution & Retail'}
for r in (4, 5, 6, 7, 8, 12, 13, 14, 15, 16):
    n = E.get(f's3.tasi.r{r}c0.0'); c7, c8, c31 = g2['S'][alias.get(n, n)]
    exp[f's3.tasi.r{r}c1.0'] = num(c8, 1)
    exp[f's3.tasi.r{r}c2.0'] = pct((c8 / c7 - 1) * 100)
    exp[f's3.tasi.r{r}c4.0'] = pct((c8 / c31 - 1) * 100)

bad = [(k, E.get(k), v) for k, v in exp.items() if E.get(k) != v]
print(f"checked {len(exp)} computed slots, {len(bad)} mismatch")
for k, got, want in bad: print(f"  MISMATCH {k}: shows {got!r}, should be {want!r}")

# --- Empty rows (TREE B4.7): tables flex to the day's rows. In each run of data rows
# (rows with 2+ slot cells), a row left empty while others are filled must be deleted.
html = open(art).read()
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
