"""The one door to the market tables, dmw/data/market/*.csv (Saad, 15 Dec 2026). Every row or cell goes through check():
  1. right date: a real date, not in the future, a day that market trades, and not later than the reading's own day;
  2. no duplicate: a date holds one row; the same figures again change nothing, other figures are kept out;
  3. no gap: no missing session before it. The 24 Tadawul tables follow the holiday list. For the other series the source
     proves it: its previous close is our last close, and it shows no session in between (no holiday list is held for them);
  4. previous close matches: the source's previous close (or close minus change) is the last close in the table.
A row that fails stays out and is one ALERT line. A filled cell is never changed here: correct() does that, and logs it in
dmw/data/corrections.csv (date, series, old, new, source, reason). guard() finds a change that went round both.
Paths are relative to the repo, like the scripts that use this.

  python3 dmw/lib/market_csv.py correct <table> <date> <column> <new value> --source "..." --reason "..."
  python3 dmw/lib/market_csv.py guard        filled cells changed, rows removed or saved readings changed since the last commit"""
import csv, datetime as dt, io, json, math, os, subprocess, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ops'))
import run_day                                                              # noqa: E402

MARKET, LOG = 'dmw/data/market/', 'dmw/data/corrections.csv'
COLS = ('logged_pkt', 'date', 'series', 'old_value', 'new_value', 'source', 'reason')
# days a series does not trade, Monday = 0: the Gulf rests Friday and Saturday, or Saturday and Sunday (TREE F4)
REST = {c: (5, 6) for c in ('DFM', 'ADX', 'BSX', 'MASI')}
REST.update({c: (4, 5) for c in ('KSE', 'QE', 'MSM', 'BHBX', 'EGX', 'SAIBOR 3M', 'SAIBOR 6M', 'KSA 10Y', 'TASI Fwd P/E 1Y', 'TASI Fwd P/E 2Y')})
_hol = None


def now():
    t = os.environ.get('DMW_NOW')                                            # tests only
    return dt.datetime.fromisoformat(t) if t else dt.datetime.now(dt.timezone(dt.timedelta(hours=5))).replace(tzinfo=None)


NY_MIDNIGHT = {'MSCI World'}          # Yahoo's daily bar is live until the New York date has moved on (22 Dec 2026)


def ny_moved_on(now, md):
    from zoneinfo import ZoneInfo
    return now.astimezone(ZoneInfo('America/New_York')).date() > md


def holidays():
    global _hol
    _hol = _hol or run_day.holidays()
    return _hol


def load(name):
    with open(MARKET + name + '.csv', encoding='utf-8', newline='') as fh:
        rows = [r for r in csv.reader(fh) if r]
    return rows[0], rows[1:]


def save(name, hdr, body):
    tmp = MARKET + name + '.csv.tmp'                                         # a stop half way never leaves half a table
    with open(tmp, 'w', encoding='utf-8', newline='') as fh:
        csv.writer(fh, lineterminator='\r\n').writerows([hdr] + sorted(body, key=lambda r: r[0]))
    os.replace(tmp, MARKET + name + '.csv')


def number(x):
    try:
        v = float(str(x).replace(',', ''))
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def check(hdr, body, col, date, value, prev=None, change=None, tol=0.005, latest=None, missed=(), level=False):
    """'' when the value may go into (date, col), 'same' when it is already there, else the reason it stays out.
    prev or change: the source's previous close or its change. latest: the newest day the reading can hold. missed: sessions
    the source shows between our last close and this one. level: a level with no change printed (TASI forward P/E)."""
    v = number(value)
    if v is None:
        return f'{value!r} is not a number'
    try:
        d = dt.date.fromisoformat(date)
    except (TypeError, ValueError):
        return f'wrong date: {date!r} is not a date'
    if d > now().date():
        return f'wrong date: {date} is in the future'
    if latest and date > latest:
        return f'wrong date: the source dates it {date}, after the day being read ({latest})'
    tadawul = 'Close' in hdr
    if tadawul and not run_day.is_session(d, holidays()):
        return f'wrong date: {date} is not a Tadawul session'
    if not tadawul and d.weekday() in REST.get(col, (5, 6)):
        return f'wrong date: {date} is a {d:%A}, when {col} does not trade'
    c = hdr.index(col)
    have = [r for r in body if r[0] == date]
    if len(have) > 1:
        return f'duplicate: the table already has {len(have)} rows for {date}'
    if have and have[0][c].strip():
        old = number(have[0][c])
        return 'same' if old is not None and abs(old - v) <= 1e-9 * max(1, abs(v)) else f'duplicate: {date} already holds {have[0][c]}, kept (new {value})'
    before = [r for r in body if r[0] < date and r[c].strip()]
    if not before:
        return 'no earlier close in the table to test against'
    last = max(before, key=lambda r: r[0])
    gap = [str(x) for x in run_day.missed_sessions(dt.date.fromisoformat(last[0]), d, holidays())] if tadawul else sorted(missed)
    if gap:
        return f"gap: no row for {', '.join(gap)} (the table's last close is {last[0]})"
    if level:
        return ''
    if change is not None:
        n = 0.0 if str(change).strip() == '-' else number(change)            # Tadawul prints "-" for an unchanged index
        prev = None if n is None else v - n
    p = number(prev) if prev is not None else None
    if p is None:
        return 'previous close not given by the source, so it cannot be tested'
    if abs(p - float(last[c])) > tol:
        return f'previous close {p:.10g} does not match the table ({last[c]} on {last[0]})'
    return ''


def add(name, date, cells):
    """Write cells {column: value} that passed check() into the date's row; only empty cells can be filled."""
    hdr, body = load(name)
    row = next((r for r in body if r[0] == date), None)
    if row is None:
        row = [date] + [''] * (len(hdr) - 1); body.append(row)
    for col, v in cells.items():
        i = hdr.index(col)
        if row[i].strip():
            raise ValueError(f'{name} {date} {col} is filled: use correct()')
        row[i] = str(v)
    save(name, hdr, body)


def log(date, series, old, new, source, reason):
    """One line in the correction log. It is only ever added to."""
    first = not os.path.exists(LOG)
    with open(LOG, 'a', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, lineterminator='\r\n')
        if first:
            w.writerow(COLS)
        w.writerow((now().strftime('%Y-%m-%d %H:%M'), date, series, old, new, source, reason))


def correct(name, date, col, new, source, reason):
    """Change one cell on purpose, or fill a blank one by hand. Logged first, then written. new = blank clears a false figure."""
    if not source.strip() or not reason.strip():
        raise SystemExit('a correction needs a source and a reason: nothing changed')
    clear = str(new).strip().lower() == 'blank'
    if number(new) is None and not clear:
        raise SystemExit(f'{new!r} is not a number: nothing changed')
    hdr, body = load(name)
    row = next((r for r in body if r[0] == date), None)
    if col not in hdr[1:]:
        raise SystemExit(f'{name} has no column {col}: {", ".join(hdr[1:])}')
    if row is None and clear:
        raise SystemExit(f'{name} has no row for {date}: nothing to clear')
    if row is None:                                                          # a day no reader could fill
        why = check(hdr, body, col, date, new, level=True)
        if 'Close' in hdr or why.startswith('wrong date'):
            raise SystemExit(f'{name} has no row for {date}, and one cell cannot make it: use catch_up.py' if 'Close' in hdr else why)
        row = [date] + [''] * (len(hdr) - 1); body.append(row)
    i = hdr.index(col); old, new = row[i], '' if clear else str(new).replace(',', '')
    if old == new:
        raise SystemExit(f'{name} {date} {col} already holds {new or 'nothing'}: nothing changed')
    log(date, f'{name} / {col}', old, new, source, reason)
    row[i] = new; save(name, hdr, body)
    print(f'corrected {name} {date} {col}: {old or "blank"} -> {new or "blank"}')


def _git(*c):
    r = subprocess.run(['git', *c], capture_output=True)
    return r.stdout.decode('utf-8', 'replace') if r.returncode == 0 else None


def _cells(text):
    rows = [r for r in csv.reader(io.StringIO(text)) if r]
    return rows[0], rows[1:]


def _kept(old, new):
    """A FRED read adds days to its file: True when every figure saved before is still there."""
    try:
        o, n = json.loads(old)['rows'], json.loads(new)['rows']
        return all(n.get(d, {}).get(k) == v for d, r in o.items() for k, v in r.items())
    except (ValueError, KeyError, AttributeError):
        return False


def guard(base='HEAD'):
    """What changed since the last commit without the log: [(file, what)]. Those files are left out of the day's push."""
    out = []
    logged = {}
    if os.path.exists(LOG):
        with open(LOG, encoding='utf-8', newline='') as fh:
            for r in csv.DictReader(fh):
                logged.setdefault((r['series'], r['date']), []).append((r['old_value'], r['new_value']))
    for line in (_git('-c', 'core.quotepath=off', 'diff', '--name-status', '--no-renames', base, '--', MARKET, 'dmw/extracts', LOG) or '').splitlines():
        kind, p = line.split('\t', 1)
        if kind == 'A':
            continue
        if kind == 'D':
            out.append((p, 'deleted')); continue
        with open(p, encoding='utf-8', errors='replace', newline='') as fh:
            new = fh.read()
        old = _git('show', f'{base}:{p}') or ''
        same = lambda s: s.replace('\r\n', '\n')
        if p == LOG:
            if not same(new).startswith(same(old)):
                out.append((p, 'an earlier correction was changed: the log is only added to'))
        elif p.startswith(MARKET):
            name = os.path.basename(p)[:-4]; (h0, a), (h1, b) = _cells(old), _cells(new); now_ = {r[0]: r for r in b}
            if len(now_) != len(b):
                out.append((p, 'a date is in it twice'))
            for r in a:
                if r[0] not in now_:
                    out.append((p, f'row {r[0]} removed')); continue
                for i, c in enumerate(h0[1:], 1):
                    x = now_[r[0]][h1.index(c)] if c in h1 else ''
                    if r[i].strip() and x != r[i] and not any(n == x for _, n in logged.get((f'{name} / {c}', r[0]), [])):
                        out.append((p, f'{r[0]} {c} changed from {r[i]} to {x or "blank"} with no line in the correction log'))
        elif os.path.basename(p) == 'archive.csv' or p.endswith('.source.txt'):
            continue                                                        # rebuilt from the readings; notes
        elif 'fred-sofr-extract' in p and _kept(old, new):
            continue
        elif not any(s == f'reading {p}' for s, _ in logged):
            out.append((p, 'a saved reading was overwritten'))
    return out


if __name__ == '__main__':
    import argparse
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='do', required=True)
    c = sp.add_parser('correct')
    for k in ('table', 'date', 'column', 'value'):
        c.add_argument(k)
    c.add_argument('--source', required=True); c.add_argument('--reason', required=True)
    sp.add_parser('guard')
    a = ap.parse_args()
    if a.do == 'correct':
        correct(a.table, a.date, a.column, a.value, a.source, a.reason)
    else:
        bad = guard()
        for p, why in bad:
            print(f'ALERT {p}: {why}')
        print('guard: every change is logged' if not bad else f'guard: {len(bad)} change(s) not logged')
        sys.exit(1 if bad else 0)
