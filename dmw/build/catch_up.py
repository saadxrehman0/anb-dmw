"""Add one missed market day's rows to the market CSVs (TASI, Nomu, 22 sectors) from a catch-up read.
A missed day = a Tadawul session with no run (the Mac was off). The catch-up stage (dmw/ops/prompts/catch_up.md)
reads the past day's figures from Tadawul's own history pages and saves dmw/extracts/<day>/catch-up.csv:
    name,open,high,low,close,volume,value,trades,change,source
name = TASI, Nomu or a sector CSV name (dmw/data/market/<name>.csv). change = Tadawul's points change for the day
(blank if the page does not print it). Values as printed; thousands commas allowed.
Checks per row, a failed row is skipped with an ALERT and its figures stay TK (TREE A1 catch-up, E1, K1.3):
- the day is the next missing session for that CSV (rows go in date order; never overwrites a date);
- every figure is a number; low <= open, close <= high;
- with a change: previous session close in the CSV + change = close (0.005), the same check as append.py.
A day's close is checked again by the next day's read: its Prev. Close must equal this row (append.py).
Usage: python3 dmw/build/catch_up.py <day YYYY-MM-DD>      exit 0 = TASI row written or already there, 1 = not"""
import csv, datetime as dt, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ops'))
import run_day

D = dt.date.fromisoformat(sys.argv[1]); M = 'dmw/data/market/'; F = f'dmw/extracts/{D}/catch-up.csv'
SECTORS = ['Energy', 'Materials', 'Capital Goods', 'Commercial and Prof Svc', 'Transportation', 'Consumer Durables and Apparel',
           'Consumer Services', 'Media and Entertainment', 'Cons Disc Dist and Retail', 'Cons Staples Dist and Retail',
           'Food and Beverages', 'Household and Personal Products', 'Health Care Equip and Svc', 'Pharma Biotech and Life Sci',
           'Banks', 'Financial Services', 'Insurance', 'Software and Services', 'Telecom Services', 'Utilities', 'REITs',
           'Real Estate Mgmt and Dev']
NAMES = ['TASI', 'Nomu'] + SECTORS
hol = run_day.holidays()
if not run_day.is_session(D, hol):
    sys.exit(f'ALERT {D} is not a Tadawul session (weekend or holiday): nothing to catch up')
if not os.path.exists(F):
    print(f'ALERT catch-up read for {D} not saved ({F} missing): no rows written'); sys.exit(1)
num = lambda s: float(str(s).replace(',', '').strip())
got = {r['name'].strip(): r for r in csv.DictReader(open(F, encoding='utf-8'))}
wrote = same = 0; bad = []
for name in NAMES:
    if name not in got:
        bad.append(name); print(f'ALERT catch-up {D}: no {name} row in the read: {name} figures TK'); continue
    r = got[name]
    rows = list(csv.reader(open(M + name + '.csv', encoding='utf-8')))
    try:
        v = [num(r[k]) for k in ('open', 'high', 'low', 'close', 'volume', 'value', 'trades')]
    except (ValueError, KeyError) as e:
        bad.append(name); print(f'ALERT catch-up {D} {name}: a figure is not a number ({e}): row not written'); continue
    out = [D.isoformat()] + [str(r[k]).replace(',', '').strip() for k in ('open', 'high', 'low', 'close', 'volume', 'value', 'trades')]
    have = [x for x in rows if x and x[0] == D.isoformat()]
    if have:
        if have[0] == out: same += 1
        else: bad.append(name); print(f'ALERT catch-up {D} {name}: the CSV already has this date with other values: kept, not overwritten')
        continue
    last = max(x[0] for x in rows[1:] if x and x[4])
    gap = run_day.missed_sessions(dt.date.fromisoformat(last), D, hol)
    if last > D.isoformat() or gap:
        bad.append(name); print(f'ALERT catch-up {D} {name}: not the next missing day (CSV ends {last}, missing before it: {gap or "none"}): row not written'); continue
    o, h, l, c = v[:4]
    if not (l - 0.005 <= min(o, c) and max(o, c) <= h + 0.005):
        bad.append(name); print(f'ALERT catch-up {D} {name}: open {o} / close {c} outside low {l} - high {h}: row not written'); continue
    ch = (r.get('change') or '').strip()
    if ch:
        prev = float(next(x[4] for x in rows if x[0] == last))
        if abs(prev + num(ch) - c) > 0.005:
            bad.append(name); print(f'ALERT catch-up {D} {name}: {last} close {prev} + change {ch} is not close {c}: row not written'); continue
    with open(M + name + '.csv', 'a', encoding='utf-8', newline='') as fh:
        csv.writer(fh, lineterminator='\r\n').writerow(out); wrote += 1
print(f'catch-up {D}: appended to {wrote} CSVs; {same} already had the identical row; {len(bad)} not written')
sys.exit(1 if 'TASI' in bad else 0)
