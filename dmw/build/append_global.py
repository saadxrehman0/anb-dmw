"""Append the global rows (Global indices, Regional indices, Commodities, FX, US rates, KSA rates) to the market CSVs.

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
- Each value goes on its own close date (a Sunday edition's Kuwait row is Thursday's, Dubai's Friday's).
- Never overwrite (Saad, 10 Dec 2026 9:13 PM PKT): a new date adds a row; an existing date gets only its EMPTY
  cells filled. A filled cell with a different value is kept, the rest is written, and the difference is printed
  as an ALERT line for the chat (Saad's card, 10 Dec 2026 11:25 PM PKT).
  The same value again is a no-op. Rows stay in date order.
"""
import csv, json, os, struct, sys, datetime as dt

M = 'dmw/data/market/'
SOURCE = {
    'Global indices': {'MSCI World': 'bloomberg', 'MSCI EM': 'bloomberg', 'S&P 500': 'yahoo', 'Nasdaq': 'yahoo',
                       'Dow Jones': 'yahoo', 'FTSE 100': 'yahoo', 'STOXX 600': 'yahoo', 'DAX': 'yahoo',
                       'Nikkei 225': 'yahoo', 'Shanghai Comp': 'yahoo', 'Hang Seng': 'yahoo'},
    'Regional indices': {'DFM': 'yahoo', 'ADX': 'yahoo', 'KSE': 'yahoo', 'QE': 'yahoo', 'EGX': 'yahoo',
                         'MSM': 'site', 'BHBX': 'site', 'MASI': 'site', 'BSX': 'bloomberg'},
    'Commodities': {c: 'bloomberg' for c in ('WTI', 'Brent', 'Nat Gas', 'Gold', 'Silver', 'Naphtha', 'Ethylene',
                                              'Urea', 'Sugar', 'Wheat', 'Cotton', 'Aluminium')},
    'FX': {c: 'bloomberg' for c in ('USDSAR', 'USDGBP', 'USDEUR', 'USDJPY', 'USDCHF', 'USDCNY')},
    'US rates': {'SOFR 90D Avg': 'fred', 'SOFR 180D Avg': 'fred'},
    'KSA rates': {'SAIBOR 3M': 'bloomberg', 'SAIBOR 6M': 'bloomberg'},
    'TASI valuation': {'TASI Fwd P/E 2Y': 'bloomberg'},   # Excel J35, a level: no previous-close test (Saad, 10 Dec 2026)
}
LEVELS = {('TASI valuation', 'TASI Fwd P/E 2Y')}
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


def ok_prev(src, prev, last):
    if src in ('yahoo', 'site'):
        return abs(prev - last) <= 0.06
    return abs(prev - last) <= 1e-5 * abs(last)


def load(path):
    return json.load(open(path, encoding='utf-8')) if os.path.exists(path) else None


def candidates(A, md):
    # md here is the global date: the default close date of a value and the FRED / series lookup date
    """Yield (src, csv, column, date, close, prev, note) from every extract present."""
    y = load(A + 'yahoo-extract.json')
    for col, r in (y or {}).get('rows', {}).items():
        if r.get('status') == 'OK':
            yield 'yahoo', r['csv'], r['column'], r.get('close_date') or md, r['close'], r['yahoo_prev'], f"yfinance {r['ticker']}"
    ym = load(A + 'yahoo-extract-market.json')   # Monday: Gulf rows that trade on Sunday (run.py pulls the market date too)
    for col, r in (ym or {}).get('rows', {}).items():
        if r.get('status') == 'OK' and r['csv'] == 'Regional indices':
            yield 'yahoo', r['csv'], r['column'], r.get('close_date') or ym['market_date'], r['close'], r['yahoo_prev'], f"yfinance {r['ticker']}"
    b = load(A + 'bloomberg-extract.json')
    for r in (b or {}).get('rows', {}).values():
        if r.get('status') == 'OK':
            yield 'bloomberg', r['csv'], r['column'], r['date'], r['close'], r['prev'], f"Excel {r['cell']} {r['excel_row']}"
    f = load(A + 'fred-sofr-extract.json')
    if f and md in f['rows']:
        days = sorted(d for d in f['rows'] if d < md)
        for col in ('SOFR 90D Avg', 'SOFR 180D Avg'):
            prev = next((float(f['rows'][d][col]) for d in reversed(days) if f['rows'][d].get(col)), None)
            yield 'fred', 'US rates', col, md, float(f['rows'][md][col]), prev, f'FRED {col}'
    for name, src in (('sites-extract.json', 'site'), ('yahoo-regional-extract.json', None)):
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
    writes, skipped, stops, same = {}, [], [], 0
    cands = list(candidates(A, gd))
    xl = {(fn, col, date): (close, prev) for src, fn, col, date, close, prev, note in cands if src == 'bloomberg'}
    for src, fn, col, date, close, prev, note in cands:
        want = SOURCE.get(fn, {}).get(col)
        if want != src:
            if src == 'bloomberg' and want == 'yahoo': continue      # Excel row read as a cross-check only
            skipped.append(f'{fn}/{col} {date}: from {src}, but SOURCES.csv names {want or "no source"} ({note})'); continue
        hdr, body = tables[fn][0], tables[fn][1:]
        ci = hdr.index(col)
        before = [r for r in body if r[0] < date and r[ci].strip()]
        if not before:
            skipped.append(f'{fn}/{col} {date}: no earlier CSV value to test'); continue
        last = float(before[-1][ci])
        if isinstance(prev, dict):                       # yfinance series: Yahoo's close on the CSV's last date
            prev = prev.get(before[-1][0])
        if prev is None and (fn, col) in LEVELS:
            prev = last                                   # a level with no change column: nothing to test
        if prev is None and (fn, col, date) in xl and abs(xl[fn, col, date][0] - float(close)) <= 0.06:
            prev = xl[fn, col, date][1]                  # Saad 10 Dec 09:10 PKT: Yahoo = Excel, use Yahoo; Excel's
            note += f' (= Excel close {xl[fn, col, date][0]})'   # previous close then tests the session date
        if prev is None:
            skipped.append(f'{fn}/{col} {date}: no previous close in the extract, not tested so not written ({note})'); continue
        if not ok_prev(src, float(prev), last):
            skipped.append(f'{fn}/{col} {date}: TK, source previous close {prev} != CSV {last} on {before[-1][0]} ({note})'); continue
        have = next((r for r in body if r[0] == date), None)
        val = show(close)
        if have is not None and have[ci].strip():
            if abs(float(have[ci]) - float(show(close))) <= 1e-9 * max(1, abs(float(close))):
                same += 1
            else:
                stops.append(f'{fn}/{col} {date}: CSV has {have[ci]}, {src} gives {close} ({note})')
            continue
        writes.setdefault(fn, {}).setdefault(date, {})[col] = (val, note)
    for s in skipped: print('  not written:', s)
    if stops:   # Saad, 10 Dec 2026 11:25 PM PKT (card): a filled cell is kept, never overwritten; the rest is
        # written and the run carries on; each difference is printed as an ALERT line for the chat.
        for s in stops: print('  ALERT kept filled cell:', s)
    n = 0
    for fn, bydate in writes.items():
        hdr, body = tables[fn][0], tables[fn][1:]
        for date, cols in bydate.items():
            row = next((r for r in body if r[0] == date), None)
            if row is None:
                row = [date] + [''] * (len(hdr) - 1); body.append(row)
            for col, (val, note) in cols.items():
                row[hdr.index(col)] = val; n += 1
                print(f'  {fn}/{col} {date} = {val}  ({note})')
        body.sort(key=lambda r: r[0])
        if not dry:
            with open(M + fn + '.csv', 'w', encoding='utf-8', newline='') as fh:
                csv.writer(fh, lineterminator='\r\n').writerows([hdr] + body)
    print(f"{'DRY RUN: would write' if dry else 'wrote'} {n} cells; {same} already held the same value; {len(skipped)} not written")


if __name__ == '__main__':
    main()
