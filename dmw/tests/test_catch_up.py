"""Missed-day catch-up (dmw/build/catch_up.py, run_day.missed_sessions). Run: python3 dmw/tests/test_catch_up.py
Works in a throwaway copy of the market CSVs; the repo's own files are not touched."""
import csv, datetime as dt, os, shutil, subprocess, sys, tempfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'dmw', 'ops'))
import run_day

hol = run_day.holidays(); d = dt.date
assert run_day.missed_sessions(d(2026, 12, 10), d(2026, 12, 13), hol) == []                       # Thu -> Sun: nothing missed
assert run_day.missed_sessions(d(2026, 12, 10), d(2026, 12, 15), hol) == [d(2026, 12, 13), d(2026, 12, 14)]
assert run_day.next_edition(d(2026, 12, 10), hol) == d(2026, 12, 13) and run_day.next_edition(d(2026, 12, 13), hol) == d(2026, 12, 14)

T = tempfile.mkdtemp()
try:
    for p in ('dmw/data/market', 'dmw/data/holidays.csv', 'dmw/build/catch_up.py', 'dmw/ops/run_day.py', 'dmw/lib/market_csv.py'):
        s, t = os.path.join(ROOT, p), os.path.join(T, p); os.makedirs(os.path.dirname(t), exist_ok=True)
        shutil.copytree(s, t) if os.path.isdir(s) else shutil.copy(s, t)
    last = lambda n: [r for r in csv.reader(open(f'{T}/dmw/data/market/{n}.csv', encoding='utf-8')) if r][-1]
    for n in ('TASI', 'Banks'):                              # cut the copies back to 10 Dec 2026, whatever the repo holds now
        f = f'{T}/dmw/data/market/{n}.csv'; rs = [r for r in csv.reader(open(f, encoding='utf-8')) if r]
        with open(f, 'w', newline='', encoding='utf-8') as fh:
            csv.writer(fh, lineterminator='\r\n').writerows([rs[0]] + [r for r in rs[1:] if r[0] <= '2026-12-10'])
    assert last('TASI')[0] == '2026-12-10'
    def run(day, rows):
        os.makedirs(f'{T}/dmw/extracts/{day}', exist_ok=True)
        with open(f'{T}/dmw/extracts/{day}/catch-up.csv', 'w', newline='', encoding='utf-8') as fh:
            w = csv.writer(fh); w.writerow(['name', 'open', 'high', 'low', 'close', 'volume', 'value', 'trades', 'change', 'source'])
            w.writerows(rows)
        r = subprocess.run([sys.executable, 'dmw/build/catch_up.py', day], cwd=T, capture_output=True, text=True, encoding='utf-8', errors='replace')
        return r.returncode, r.stdout
    c = float(last('TASI')[4]); b = float(last('Banks')[4])
    row = lambda n, c0, ch, close=None: [n, f'{c0:,.2f}', f'{c0 + 5:,.2f}', f'{c0 - 5:,.2f}', f'{(close if close is not None else c0 + ch):,.2f}', '1,000', '2,000.5', '30', ch, 'test']
    # a day that is not the next missing one is refused
    rc, out = run('2026-12-14', [row('TASI', c, 1.0)])
    assert rc == 1 and 'gap: no row for 2026-12-13' in out and last('TASI')[0] == '2026-12-10', out
    # a close that does not tie to the previous close + change is refused; a good row beside it is written
    rc, out = run('2026-12-13', [row('TASI', c, 1.0, close=c + 3), row('Banks', b, -2.0)])
    assert rc == 1 and 'does not match the table' in out and last('TASI')[0] == '2026-12-10' and last('Banks')[0] == '2026-12-13', out
    assert last('Banks')[1:] == ['', '', '', f'{b - 2:.2f}', '1000', '2000.5', ''], last('Banks')   # Open, High, Low, Trades not written (21 Dec 2026)
    # the corrected TASI row goes in; the Banks row already there is left alone; a second run changes nothing
    rc, out = run('2026-12-13', [row('TASI', c, 1.0), row('Banks', b, -2.0)])
    assert rc == 0 and last('TASI')[0] == '2026-12-13' and '1 already had the identical row' in out, out
    n = len(open(f'{T}/dmw/data/market/TASI.csv', encoding='utf-8').read()); rc, out = run('2026-12-13', [row('TASI', c, 1.0)])
    assert rc == 0 and len(open(f'{T}/dmw/data/market/TASI.csv', encoding='utf-8').read()) == n
    # a different figure for a date already saved is never overwritten
    rc, out = run('2026-12-13', [row('TASI', c, 2.0)])
    assert rc == 1 and 'not overwritten' in out and len(open(f'{T}/dmw/data/market/TASI.csv', encoding='utf-8').read()) == n, out
    # neither the change nor the previous close printed: refused; the previous close alone is enough
    rc, out = run('2026-12-14', [row('TASI', c + 1, '', close=c + 3)])
    assert rc == 1 and 'cannot be tested' in out and last('TASI')[0] == '2026-12-13', out
    # high below the close is refused; a Friday is not a session
    rc, out = run('2026-12-14', [['TASI', '100', '101', '99', '150', '1', '1', '1', '', 'test']])
    assert rc == 1 and 'outside low' in out, out
    assert subprocess.run([sys.executable, 'dmw/build/catch_up.py', '2026-12-11'], cwd=T, capture_output=True).returncode != 0
finally:
    shutil.rmtree(T)
print('ALL PASS')
