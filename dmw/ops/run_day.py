"""Is today a run day? (TREE A1) and the edition's dates, for the scheduler.
Usage: python3 dmw/ops/run_day.py [YYYY-MM-DD]      (default: today on this machine's clock, PKT)
Prints one line: "run <edition> <market>" or "no-run <date> <reason>".
Exit 0 = run, 3 = no run, 2 = holiday list has no row for the edition's year (the run still goes,
but the line says so, so Saad is told the list needs his check; TREE A1).
- Friday and Saturday: no run. A date in dmw/data/holidays.csv: no run.
- Market date = the latest Tadawul session before the edition date: the last Sunday to Thursday
  that is not on the holiday list. The report dates read at 7:15 must match it (E1); on a mismatch
  the TASI figures are TK and the run messages Saad (build.py ALERT lines), the rest of the deck still goes.
"""
import csv, datetime as dt, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HOL = os.path.join(HERE, '..', 'data', 'holidays.csv')
PKT = dt.timezone(dt.timedelta(hours=5))

def holidays(path=HOL):
    with open(path, encoding='utf-8-sig', newline='') as f:
        return {dt.date.fromisoformat(r['date']): r['name'] for r in csv.DictReader(f) if r.get('date')}

def is_session(d, hol):
    return d.weekday() not in (4, 5) and d not in hol

def market_date(ed, hol):
    m = ed - dt.timedelta(days=1)
    while not is_session(m, hol): m -= dt.timedelta(days=1)
    return m

def missed_sessions(last, m, hol):
    """Tadawul sessions after `last` (the newest date in the market CSVs) and before the market date `m`:
    the days a run did not happen (TREE A1 catch-up, Saad 14 Dec 2026). Oldest first."""
    out, d = [], last + dt.timedelta(days=1)
    while d < m:
        if is_session(d, hol): out.append(d)
        d += dt.timedelta(days=1)
    return out

def next_edition(d, hol):
    """The edition that reports market date d: the next run day after it."""
    e = d + dt.timedelta(days=1)
    while check(e, hol)[0] == 3: e += dt.timedelta(days=1)
    return e

def check(ed, hol):
    if ed.weekday() in (4, 5): return 3, f'no-run {ed} {ed.strftime("%A")}'
    if ed in hol: return 3, f'no-run {ed} holiday: {hol[ed]}'
    line = f'run {ed} {market_date(ed, hol)}'
    if not any(d.year == ed.year for d in hol):
        return 2, line + f' (holiday list has no {ed.year} rows: Saad to check dmw/data/holidays.csv)'
    return 0, line

if __name__ == '__main__':
    ed = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else dt.datetime.now(PKT).date()
    code, line = check(ed, holidays())
    print(line); sys.exit(code)
