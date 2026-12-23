"""Append the market date's rows to the market CSVs (TASI, Nomu, 22 sectors). Never overwrites a date.
A failed check, a report dated another day (E1 market date check) or a date already holding different values
skips that one row and prints an ALERT line for the chat; the other rows are still written and the build shows
TK where the row is missing (audit B-07, B-16, 13 Dec 2026; TREE E1, K1.3; Saad's 10 Dec 11:25 PM card). Usage: python dmw/build/append.py <market date YYYY-MM-DD>
Sources (saved in dmw/extracts/<market date>/, read in Claude in Chrome on the run machine (TREE R3), one page at a time):
TASI: Detailed Daily (Market Summary). Nomu: DetailedDailySme (Market Summary NomuC).
Sectors: Indices Performance page, Key Parameters (Open, Day Range high - low, trades, volume, value).
Checks: each Prev. Close = the CSV's previous session Close; each 31 Dec. Value = the CSV's last year-end Close;
TASI/Nomu close = previous session close + Tadawul's change. Every row then passes the one check in dmw/lib/market_csv.py
(right date, no duplicate, no gap, previous close matches).
(One set of scripts for every edition, dates as arguments: Saad 10 Dec 2026 6:44 PM PKT.)"""
import os, csv, json, re, sys
import datetime as _dt
sys.path.insert(0, 'dmw/lib'); import sectors, market_csv
D = _dt.date.fromisoformat(sys.argv[1]).isoformat(); M = 'dmw/data/market/'; A = f'dmw/extracts/{D}/'
f = lambda s: float(s.replace(',', ''))
FILE = {'TENI': 'Energy', 'TMTI': 'Materials', 'TCGI': 'Capital Goods', 'TCPI': 'Commercial and Prof Svc',
        'TTNI': 'Transportation', 'TDAI': 'Consumer Durables and Apparel', 'TCSI': 'Consumer Services',
        'TMDI': 'Media and Entertainment', 'TRLI': 'Cons Disc Dist and Retail', 'TFSI': 'Cons Staples Dist and Retail',
        'TFBI': 'Food and Beverages', 'THPI': 'Household and Personal Products', 'THEI': 'Health Care Equip and Svc',
        'TPBI': 'Pharma Biotech and Life Sci', 'TBNI': 'Banks', 'TDFI': 'Financial Services', 'TISI': 'Insurance',
        'TSSI': 'Software and Services', 'TTSI': 'Telecom Services', 'TUTI': 'Utilities', 'TRTI': 'REITs',
        'TRMI': 'Real Estate Mgmt and Dev'}
def rows(name): h, b = market_csv.load(name); return [h] + b
def close_on(r, d): return next((float(x[4]) for x in reversed(r[1:]) if x[0] <= d and x[4]), float('nan'))   # last close on or before d: 31 Dec can be a holiday or a weekend
def prev_d(r): return max(x[0] for x in r[1:] if x[0] < D and x[4])   # previous session in the CSV (ISO dates sort)
def fmtv(x): return ('%.2f' % x).rstrip('0').rstrip('.') if x != int(x) else str(int(x))
new = {}; tie = {}                                 # tie: the source's change or previous close, for the one check
skip = set(); chk = []
if os.path.exists(A + 'detailed-daily-extract.json'):
    dd = json.load(open(A + 'detailed-daily-extract.json', encoding='utf-8')); S = dict(dd['summary'])
    if dd.get('date') != D.replace('-', '/'):                       # E1 market date check, English Detailed Daily
        print(f"ALERT Detailed Daily report is dated {dd.get('date')}, not {D}: TASI row not written, TASI figures TK (E1)")
        skip.add('TASI')
    new['TASI'] = [S['Open'], S['High'], S['Low'], S['Close'], S['Volume Traded'], S['Value Traded (SAR)'], S['No. of Trades']]
    tie['TASI'] = {'change': S['Change']}
else:                                               # not read (site down, K6): no TASI row today, TASI figures TK
    print('ALERT Detailed Daily not read (detailed-daily-extract.json missing): TASI row not written, TASI figures TK')
if os.path.exists(A + 'nomu-detailed-daily-sme.txt'):
    nm = open(A + 'nomu-detailed-daily-sme.txt', encoding='utf-8').read()
    g = lambda k: re.search(re.escape(k) + r' (-?[\d,.]+)', nm).group(1)
    new['Nomu'] = [g('Open'), g('High'), g('Low'), g('Close'), g('Volume Traded'), g('Value Traded (SAR)'), g('No. of Trades')]
    tie['Nomu'] = {'change': g('Change')}
else:                                               # not read: no Nomu row today, Nomu figures stay as the CSV has them
    print('ALERT Nomu Detailed Daily not read (nomu-detailed-daily-sme.txt missing): Nomu row not written')
if not os.path.exists(A + 'indices-performance-extract.json'):
    print('ALERT Indices Performance not read (indices-performance-extract.json missing): sector rows not written, sector figures TK')
for code, txt in sectors.load(A + 'indices-performance-extract.json').items():
    p = lambda k: re.search(re.escape(k) + r' (-?[\d,.]+)', txt).group(1)
    last = re.search(r' (-?[\d,]+\.\d+) -?[\d.]+% \|\|', txt).group(1)
    hi, lo = re.search(r'Day Range ([\d,.]+) - ([\d,.]+)', txt).groups()
    r = rows(FILE[code])
    tie[FILE[code]] = {'prev': p('Prev. Close')}
    chk.append((FILE[code] + ' 31 Dec', close_on(r, f'{int(D[:4]) - 1}-12-31'), f(p('31 Dec. Value'))))
    new[FILE[code]] = [p('Open'), hi, lo, last, p('Volume Traded'), p('Value Traded'), p('No. of Trades')]
bad = [c for c in chk if not abs(c[1] - c[2]) <= 0.005]
print(f'{len(chk)} year-end checks, {len(bad)} fail')
for c in bad:
    n = next(v for v in FILE.values() if c[0].startswith(v + ' '))
    skip.add(n); print(f'ALERT {c[0]} check failed (CSV {c[1]} vs Tadawul {c[2]}): {n} row not written, its figures TK')
same = wrote = 0
KEPT = (3, 4, 5)   # Close, Volume, Value; Open, High, Low and Trades are not in the DMW and no longer written (Atif, 21 Dec 2026)
for name, vals in new.items():
    if name in skip: continue
    hdr, body = market_csv.load(name); row = [v.replace(',', '') if i in KEPT else '' for i, v in enumerate(vals)]
    have = next((x for x in body if x[0] == D), None)
    if have and [have[1 + i] for i in KEPT] != [row[i] for i in KEPT]:                     # re-run of a full sweep: never overwrite; identical row = already done
        print(f'ALERT {name} already has {D} with different values {have} vs {[D] + row}: kept, not overwritten (message Saad)'); skip.add(name); continue
    why = market_csv.check(hdr, body, 'Close', D, row[3], **tie[name])
    if why == 'same': same += 1; continue
    if why:
        print(f'ALERT {name} row for {D} not written, its figures TK: {why}'); skip.add(name); continue
    market_csv.add(name, D, dict(zip(hdr[1:], row))); wrote += 1
print(f'appended {D} to {wrote} CSVs; {same} already had the identical row; {len(skip)} skipped')
