"""Append the market date's rows to the market CSVs (TASI, Nomu, 22 sectors). Never overwrites a date:
stops if the date already exists. Usage: python dmw/audit/append.py <market date YYYY-MM-DD>
Sources (saved in dmw/audit/data/<market date>/, read in Claude in Chrome on the Mac (TREE R3), one page at a time):
TASI: Detailed Daily (Market Summary). Nomu: DetailedDailySme (Market Summary NomuC).
Sectors: Indices Performance page, Key Parameters (Open, Day Range high - low, trades, volume, value).
Checks: each Prev. Close = the CSV's previous session Close; each 31 Dec. Value = the CSV's last year-end Close;
TASI/Nomu close = previous session close + Tadawul's change.
(One set of scripts for every edition, dates as arguments: Saad 10 Dec 2026 6:44 PM PKT.)"""
import csv, json, re, sys
import datetime as _dt
D = _dt.date.fromisoformat(sys.argv[1]).isoformat(); M = 'dmw/data/market/'; A = f'dmw/audit/data/{D}/'
f = lambda s: float(s.replace(',', ''))
FILE = {'TENI': 'Energy', 'TMTI': 'Materials', 'TCGI': 'Capital Goods', 'TCPI': 'Commercial and Prof Svc',
        'TTNI': 'Transportation', 'TDAI': 'Consumer Durables and Apparel', 'TCSI': 'Consumer Services',
        'TMDI': 'Media and Entertainment', 'TRLI': 'Cons Disc Dist and Retail', 'TFSI': 'Cons Staples Dist and Retail',
        'TFBI': 'Food and Beverages', 'THPI': 'Household and Personal Products', 'THEI': 'Health Care Equip and Svc',
        'TPBI': 'Pharma Biotech and Life Sci', 'TBNI': 'Banks', 'TDFI': 'Financial Services', 'TISI': 'Insurance',
        'TSSI': 'Software and Services', 'TTSI': 'Telecom Services', 'TUTI': 'Utilities', 'TRTI': 'REITs',
        'TRMI': 'Real Estate Mgmt and Dev'}
def rows(name): return list(csv.reader(open(M + name + '.csv', encoding='utf-8')))
def close_on(r, d): return next(float(x[4]) for x in r if x[0] == d)
def prev_d(r): return max(x[0] for x in r[1:] if x[0] < D and x[4])   # previous session in the CSV (ISO dates sort)
def fmtv(x): return ('%.2f' % x).rstrip('0').rstrip('.') if x != int(x) else str(int(x))
new = {}
dd = json.load(open(A + 'detailed-daily-extract.json')); S = dict(dd['summary'])
new['TASI'] = [S['Open'], S['High'], S['Low'], S['Close'], S['Volume Traded'], S['Value Traded (SAR)'], S['No. of Trades']]
chk = [('TASI close', close_on(rows('TASI'), prev_d(rows('TASI'))) + f(S['Change']), f(S['Close']))]
nm = open(A + 'nomu-detailed-daily-sme.txt').read()
g = lambda k: re.search(re.escape(k) + r' (-?[\d,.]+)', nm).group(1)
new['Nomu'] = [g('Open'), g('High'), g('Low'), g('Close'), g('Volume Traded'), g('Value Traded (SAR)'), g('No. of Trades')]
chk.append(('Nomu close', close_on(rows('Nomu'), prev_d(rows('Nomu'))) + f(g('Change')), f(g('Close'))))
for code, txt in json.load(open(A + 'indices-performance-extract.json')).items():
    p = lambda k: re.search(re.escape(k) + r' (-?[\d,.]+)', txt).group(1)
    last = re.search(r' (-?[\d,]+\.\d+) -?[\d.]+% \|\|', txt).group(1)
    hi, lo = re.search(r'Day Range ([\d,.]+) - ([\d,.]+)', txt).groups()
    r = rows(FILE[code])
    chk.append((FILE[code] + ' prev close', close_on(r, prev_d(r)), f(p('Prev. Close'))))
    chk.append((FILE[code] + ' 31 Dec', close_on(r, f'{int(D[:4]) - 1}-12-31'), f(p('31 Dec. Value'))))
    new[FILE[code]] = [p('Open'), hi, lo, last, p('Volume Traded'), p('Value Traded'), p('No. of Trades')]
bad = [c for c in chk if abs(c[1] - c[2]) > 0.005]
print(f'{len(chk)} checks, {len(bad)} fail'); [print('  FAIL', c) for c in bad]
if bad: sys.exit(1)
same = 0
for name, vals in new.items():
    r = rows(name)
    have = [x for x in r if x[0] == D]
    if have:                                     # re-run of a full sweep: never overwrite; identical row = already done
        want = [D] + [v.replace(',', '') for v in vals]
        if have[0] == want: same += 1; continue
        sys.exit(f'STOP: {name} already has {D} with different values {have[0]} vs {want} (never overwrite; message Saad)')
    with open(M + name + '.csv', 'a', encoding='utf-8', newline='') as fh:
        csv.writer(fh, lineterminator='\r\n').writerow([D] + [v.replace(',', '') for v in vals])
print(f'appended {D} to {len(new) - same} CSVs; {same} already had the identical row')
