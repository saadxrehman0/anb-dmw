"""Append the global rows (Global indices, Regional indices, Commodities, US rates, KSA rates; FX no longer, 21 Dec 2026) to the market CSVs.

Usage: python dmw/build/append_global.py <market date YYYY-MM-DD> [<global date YYYY-MM-DD>] [--dry]
  market date = the edition's Tadawul session (its data folder); global date = the session of the slide 3 global
  tables (dmw/lib/edition.py: the last weekday before the edition date), default = the market date.
Reads the saved extracts in dmw/extracts/<market date>/ (whichever exist):
  yahoo-extract.json            dmw/readers/yahoo_pull.py (yfinance, Mac or office PC: run.py --live)
  bloomberg-extract.json        dmw/readers/bloomberg_excel.py (Saad's Bloomberg Excel)
  fred-sofr-extract.json        FRED SOFR90DAYAVG / SOFR180DAYAVG
  sites-extract.json            exchange sites read in Claude in Chrome on the run machine (TREE R3): {"rows": {"MSM": {"symbol", "close",
                                "prev", "date"}, ...}} (msx.om, bahrainbourse.com, Investing.com for MASI)
  yahoo-regional-extract.json   older hand-saved reads in the same shape as sites-extract.json
  yahoo-us-msci-commod-extract.json  older yfinance series {ticker: {date: close}} (S&P 500, Nasdaq only)

Rules:
- Each CSV column takes only the source SOURCES.csv names for it (SOURCE below). A value from any other source
  is ignored and listed. Columns with no named source (Arab Light, Nymex, UST 10Y, SOFR, Fed Funds, Term SOFR,
  KSA 10Y) are never written. TASI valuation: only 'TASI Fwd P/E 2Y', from the Excel's TASI forward P/E (J35); 1Y is not written.
- A value goes in only if the source's previous close equals the CSV's last value before the row's date
  (TREE A2.1). Yahoo and sites: within 0.06. Bloomberg Excel and FRED: within 1 part in 100,000.
  A value with no previous close to test is not written; it is listed.
- Every value passes the one check in dmw/lib/market_csv.py (right date, no duplicate, no gap, previous close matches);
  one that fails stays out with an ALERT. A day a run missed is filled first, from Yahoo's own daily bars, oldest first.
- Each value goes on its own close date (a Sunday edition's Kuwait row is Thursday's, Dubai's Friday's).
- Never overwrite (Saad, 10 Dec 2026 9:13 PM PKT): a new date adds a row; an existing date gets only its EMPTY
  cells filled. A filled cell with a different value is kept, the rest is written, and the difference is printed
  as an ALERT line for the chat (Saad's card, 10 Dec 2026 11:25 PM PKT).
  The same value again is a no-op. Rows stay in date order.
"""
import csv, json, os, struct, sys, datetime as dt

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import market_csv, readings                                                 # noqa: E402

M = 'dmw/data/market/'
SOURCE = {
    'Global indices': {'MSCI World': 'yahoo', 'MSCI EM': 'yahoo', 'S&P 500': 'yahoo', 'Nasdaq': 'yahoo',
                       'Dow Jones': 'yahoo', 'FTSE 100': 'yahoo', 'STOXX 600': 'yahoo', 'DAX': 'yahoo',
                       'Nikkei 225': 'yahoo', 'Shanghai Comp': 'yahoo', 'Hang Seng': 'yahoo'},
    'Regional indices': {'DFM': 'yahoo', 'ADX': 'yahoo', 'KSE': 'yahoo', 'QE': 'yahoo', 'EGX': 'yahoo',
                         'MSM': 'site', 'BHBX': 'site', 'MASI': 'site', 'BSX': 'bloomberg'},
    # WTI, Brent, Nat Gas, Sugar, Cotton: Yahoo's settled daily bar (Saad, 17 Dec 2026: the closing price, never the live one)
    'Commodities': {**{c: 'yahoo' for c in ('WTI', 'Brent', 'Nat Gas', 'Sugar', 'Cotton', 'Wheat')},
                    # Saad, 17 Dec 2026 ("add"): free sources, commod_free.py; Naphtha stays Bloomberg; Arab Light discontinued
                    'Aluminium': 'cnyes', 'Gold': 'cnbc', 'Silver': 'cnbc', 'Ethylene': 'polymerupdate',
                    'Urea': 'commodityscope', 'Naphtha': 'bloomberg'},
    'US rates': {'SOFR 90D Avg': 'fred', 'SOFR 180D Avg': 'fred'},
    'KSA rates': {'SAIBOR 3M': 'bloomberg', 'SAIBOR 6M': 'bloomberg'},
    'TASI valuation': {'TASI Fwd P/E 2Y': 'bloomberg'},   # Excel J35, a level: no previous-close test (Saad, 10 Dec 2026)
}
STOPPED = {'FX'}   # not in the DMW: no longer written; the CSV keeps its old rows (Atif, 21 Dec 2026)
EXCEL_TOO = {'MSCI World', 'MSCI EM'}   # Yahoo first (22 Dec 2026); the Bloomberg Excel, when given, still fills a blank
SITE_TOO = {'BSX'}   # Bloomberg first; Trading Economics (sites-extract.json) fills the blank it leaves (Atif, 23 Dec 2026: "yes", in all runs)
LEVELS = {('TASI valuation', 'TASI Fwd P/E 2Y')}
FREE_LEVEL = ('cnbc', 'polymerupdate', 'commodityscope')   # no previous close a script can test: written as levels
REGIONAL = set(SOURCE['Regional indices'])
YAHOO_SERIES = {'^GSPC': ('Global indices', 'S&P 500'), '^IXIC': ('Global indices', 'Nasdaq')}


def show(x):
    """The value as the source gave it. yfinance hands back float32 closes (7258.07 arrives as 7258.06982421875):
    such a value is written as the shortest decimal that is the same float32, which is the price Yahoo printed."""
    x = float(x)
    if x == int(x): return str(int(x))
    if struct.unpack('f', struct.pack('f', x))[0] == x:
        for n in range(6, 10):
            t = '%.*g' % (n, x)
            if struct.unpack('f', struct.pack('f', float(t)))[0] == x: return t
    return repr(x)


def tol(src, last):
    return 0.06 if src in ('yahoo', 'site') else 1e-5 * abs(last)


def load(path):
    return json.load(open(path, encoding='utf-8')) if os.path.exists(path) else None


def yahoo(r, day):
    """One Yahoo row, after the days missed before it (yahoo_pull.py "missed"), each with the close before it."""
    note, prev = f"yfinance {r['ticker']}", r['yahoo_prev']
    for d, c in sorted((r.get('missed') or {}).items()):
        yield 'yahoo', r['csv'], r['column'], d, c, prev, note + ' daily bar, a day with no row', day; prev = c
    yield 'yahoo', r['csv'], r['column'], r.get('close_date') or day, r['close'], prev, note, day


def candidates(A, md):
    # md here is the global date: the default close date of a value and the FRED / series lookup date
    """Yield (src, csv, column, date, close, prev, note) from every extract present."""
    for p in readings.versions(A + 'yahoo-extract.json'):
        y = load(p)
        for col, r in y.get('rows', {}).items():
            day = y.get('market_date') or md
            if col in market_csv.NY_MIDNIGHT and not str(r.get('note', '')).startswith('15-minute bar') and not (y.get('read_utc') and market_csv.ny_moved_on(dt.datetime.fromisoformat(y['read_utc']), dt.date.fromisoformat(day))):
                continue                                              # an early pull of the day: the figure was still moving
            if r.get('status') == 'OK' and (r['csv'] != 'Commodities' or r.get('final')):   # commodities: the settled close only
                yield from yahoo(r, y.get('market_date') or md)
    # Commodities: the closing price Yahoo states (previous close), when read on the day after the market date, before
    # that day's settlements (18:00 UTC). Saad, 17 Dec 2026: "Add these values"; the Bloomberg Excel is the match.
    for p in readings.versions(A + 'yahoo-stated-close.json') + readings.versions(A + 'yahoo-extract.json'):
        y = load(p); day = y.get('market_date') or md
        for col, r in y.get('rows', {}).items():
            # energy rows since 23 Dec 2026 carry their contract's settlement as the close (yahoo_pull.energy), no stated_prev
            # Brent: never the stated close (Saad, 17 Dec 2026: it gave 84.60 against ICE's 86.18 settlement); settled bar only
            if r.get('csv') != 'Commodities' or col == 'Brent' or r.get('stated_prev') is None or not r.get('stated_read_utc'):
                continue
            rd = dt.datetime.fromisoformat(r['stated_read_utc'])
            nxt = dt.date.fromisoformat(day) + dt.timedelta(days=1)
            if rd.date() != nxt or rd.hour >= 18 or r.get('status', '').startswith(('TK: wheat roll', 'TK: cotton roll')):
                continue
            yield 'yahoo', 'Commodities', col, day, r['stated_prev'], r['yahoo_prev'], f"Yahoo stated close {r['ticker']} read {r['stated_read_utc']}", day
    for p in readings.versions(A + 'yahoo-extract-market.json'):   # Monday: Gulf rows that trade on Sunday (run.py pulls the market date too)
        y = load(p)
        for col, r in y.get('rows', {}).items():
            if r.get('status') == 'OK' and r['csv'] == 'Regional indices':
                yield from yahoo(r, y['market_date'])
    fr = load(readings.latest(A + 'commod-free-extract.json'))                     # commod_free.py: cnyes, CNBC, Polymerupdate, CommodityScope
    for col, r in (fr or {}).get('rows', {}).items():
        if r.get('status') == 'OK':
            yield r['source'], 'Commodities', col, r['date'], r['close'], r['prev'], r['note'], r['date']
    b = load(readings.latest(A + 'bloomberg-extract.json'))          # a corrected Excel replaces the first
    for r in (b or {}).get('rows', {}).values():
        if r.get('status') == 'OK':
            yield 'bloomberg', r['csv'], r['column'], r['date'], r['close'], r['prev'], f"Excel {r['cell']} {r['excel_row']}"
    f = load(A + 'fred-sofr-extract.json')
    if f:                                                            # FRED lists every day: one missed earlier goes in first
        for col in ('SOFR 90D Avg', 'SOFR 180D Avg'):
            days = [d for d in sorted(f['rows']) if d <= md and f['rows'][d].get(col)]
            for before, d in list(zip(days, days[1:]))[-5:]:
                yield 'fred', 'US rates', col, d, float(f['rows'][d][col]), float(f['rows'][before][col]), f'FRED {col}'
    for name, src in [(os.path.basename(p), 'site') for p in readings.versions(A + 'sites-extract.json')] + [('yahoo-regional-extract.json', None)]:
        s = load(A + name)
        for col, r in (s or {}).get('rows', {}).items():
            if col in REGIONAL:   # older hand file mixes Yahoo and site reads: the column's own source decides
                yield src or SOURCE['Regional indices'][col], 'Regional indices', col, r.get('date') or md, r['close'], r.get('prev'), f"{name}: {r.get('symbol', '')}"
    i = load(A + 'yahoo-international-extract.json')   # older hand read: closes only, no previous close
    for col, r in (i or {}).get('rows', {}).items():
        yield 'yahoo', 'Global indices', col, md, r['close'], None, f"yahoo-international-extract.json {r.get('symbol', '')}"
    u = load(A + 'yahoo-us-msci-commod-extract.json')
    for tkr, (fn, col) in YAHOO_SERIES.items():
        ser = (u or {}).get('rows', {}).get(tkr)
        if ser and md in ser:
            yield 'yahoo', fn, col, md, ser[md], ser, f'yfinance {tkr} series'   # prev looked up on the CSV's last date


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]; dry = '--dry' in sys.argv
    md = dt.date.fromisoformat(args[0]).isoformat(); gd = dt.date.fromisoformat(args[1]).isoformat() if len(args) > 1 else md
    A = f'dmw/extracts/{md}/'
    tables = {}
    for fn in SOURCE:
        rows = list(csv.reader(open(M + fn + '.csv', encoding='utf-8')))
        tables[fn] = rows
    skipped, failed, stops, wrote, n, same = [], [], [], {}, 0, 0
    cands = [c if len(c) == 8 else c + (None,) for c in candidates(A, gd)]
    xl = {(fn, col, date): (close, prev) for src, fn, col, date, close, prev, note, _ in cands if src == 'bloomberg'}
    for src, fn, col, date, close, prev, note, day in cands:
        if fn in STOPPED: continue
        want = SOURCE.get(fn, {}).get(col)
        second = src == 'site' and col in SITE_TOO
        if second and (fn, col, str(date)) in xl: continue           # the team's Bloomberg figure for that day is used
        if want != src and not (src == 'bloomberg' and col in EXCEL_TOO) and not second:
            if src == 'bloomberg' and (want == 'yahoo' or fn == 'Commodities'):   # Excel row read as a cross-check only
                if fn == 'Commodities':   # Saad, 17 Dec 2026: Yahoo's stated close is kept only where it matches Bloomberg
                    ci = tables[fn][0].index(col); have = next((r[ci] for r in tables[fn][1:] if r[0] == str(date) and r[ci].strip()), None)
                    if have is not None:
                        ok = abs(float(have) - float(close)) <= 0.006
                        print(f"  {'MATCH' if ok else 'ALERT NO MATCH'} Commodities/{col} {date}: {want} {have}, Bloomberg {close}")
                continue
            skipped.append(f'{fn}/{col} {date}: from {src}, but SOURCES.csv names {want or "no source"} ({note})'); continue
        hdr, body = tables[fn][0], tables[fn][1:]
        ci = hdr.index(col); date = str(date)
        before = [r for r in body if r[0] < date and r[ci].strip()]
        if not before:
            skipped.append(f'{fn}/{col} {date}: no earlier CSV value to test'); continue
        last = float(before[-1][ci])
        if isinstance(prev, dict):                       # yfinance series: Yahoo's close on the CSV's last date
            prev = prev.get(before[-1][0])
        if prev is None and (fn, col, date) in xl and abs(xl[fn, col, date][0] - float(close)) <= 0.06:
            prev = xl[fn, col, date][1]                  # Saad 10 Dec 09:10 PKT: Yahoo = Excel, use Yahoo; Excel's
            note += f' (= Excel close {xl[fn, col, date][0]})'   # previous close then tests the session date
        val = show(close)
        why = market_csv.check(hdr, body, col, date, val, prev=prev, tol=tol(src, last), latest=str(day) if day else max(md, gd),
                               level=(fn, col) in LEVELS or src in FREE_LEVEL)
        if why == 'same':
            same += 1; continue
        if why.startswith('duplicate'):
            stops.append(f'{fn}/{col} {date}: {src} gives {close}; {why} ({note})'); continue
        if why:
            failed.append(f'{fn}/{col} {date} not written: {why} ({src}: {note})'); continue
        row = next((r for r in body if r[0] == date), None)
        if row is None:
            row = [date] + [''] * (len(hdr) - 1); tables[fn].append(row); tables[fn][1:] = sorted(tables[fn][1:], key=lambda r: r[0])
        row[ci] = val; n += 1; wrote.setdefault(fn, {}).setdefault(date, {})[col] = val
        print(f'  {fn}/{col} {date} = {val}  ({note})')
    for base in ('yahoo-extract.json', 'yahoo-extract-market.json'):           # refused by the reader itself (wrong date, previous close)
        y = load(readings.latest(A + base)) or {'rows': {}}; day = y.get('market_date') or gd
        for col, r in y['rows'].items():
            fn, st = r['csv'], r.get('status', '')
            if SOURCE.get(fn, {}).get(col) != 'yahoo' or not st.startswith(('TK: Yahoo prev', 'TK: wrong date')) or (base != 'yahoo-extract.json' and fn != 'Regional indices'):
                continue
            ci = tables[fn][0].index(col)
            if dt.date.fromisoformat(day).weekday() not in market_csv.REST.get(col, (5, 6)) and not any(t[0] == day and t[ci].strip() for t in tables[fn][1:]):
                failed.append(f'{fn}/{col} {day} not written: {st[4:]} (yahoo: {r["ticker"]})')
    for s in skipped: print('  not written:', s)
    for s in failed: print('  ALERT', s)
    # Saad, 10 Dec 2026 11:25 PM PKT (card): a filled cell is kept, never overwritten; the rest is
    # written and the run carries on; each difference is printed as an ALERT line for the chat.
    for s in stops: print('  ALERT kept filled cell:', s)
    if not dry:
        for fn, days in wrote.items():
            for date, cells in sorted(days.items()):
                market_csv.add(fn, date, cells)
    print(f"{'DRY RUN: would write' if dry else 'wrote'} {n} cells; {same} already held the same value; {len(skipped) + len(failed)} not written")


if __name__ == '__main__':
    main()
