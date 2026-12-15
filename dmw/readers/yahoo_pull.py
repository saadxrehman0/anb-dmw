"""Pull every slide 3 row that Yahoo covers in one yfinance step, and check it before use.

Usage (the Mac run, or the office PC as backup; from the repo root):
    python dmw/readers/yahoo_pull.py 2026-12-09            # market date
    python dmw/readers/yahoo_pull.py 2026-12-09 --out x.json

Rules (TREE A2, F4; Saad 9 Dec 2026):
- Rows and tickers below are the ones whose Yahoo close equalled the repo CSV on 8 Dec 2026.
- Close, never Adj Close (auto_adjust=False).
- Each row's own last close up to the market date (History DB, 21 Sunday finals: Kuwait, Qatar,
  Oman, Bahrain and Egypt show Thursday's close, UAE and Morocco Friday's). close_date is recorded.
- A row is used only if its session for the market date has ended (CLOSE_UTC below) and Yahoo's
  previous close equals the CSV's last close before the market date (within 0.06). Otherwise the
  row is TK, with the reason. No row is ever filled or forward-filled.
- Right date and no gap (Saad, 15 Dec 2026): a close Yahoo dates after the day asked for is not that day's, so it is TK. Days
  Yahoo shows between the CSV's last close and this one are listed in "missed" and filled first (append_global.py); a
  Regional row uses the chart meta then, as its daily bars can be a day off.
- A later pull never replaces an earlier one: it is saved as -2, -3 when it holds a usable figure the others lack.
- Writes a JSON extract (close, previous close, check result per row). It does not touch the CSVs:
  appending stays a separate, reviewed step (never overwrite a date).
"""
import sys, csv, json, argparse, os, datetime as dt
import yfinance as yf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import readings                                                             # noqa: E402

# csv file, csv column, Yahoo ticker, session end in UTC on the market date (HH:MM)
ROWS = [
    ('Global indices', 'MSCI World', '^990100-USD-STRD', '23:00'),
    ('Global indices', 'MSCI EM', '^891800-USD-STRD', '23:00'),
    ('Global indices', 'S&P 500', '^GSPC', '21:00'),
    ('Global indices', 'Nasdaq', '^IXIC', '21:00'),
    ('Global indices', 'Dow Jones', '^DJI', '21:00'),
    ('Global indices', 'FTSE 100', '^FTSE', '16:35'),
    ('Global indices', 'STOXX 600', '^STOXX', '16:35'),
    ('Global indices', 'DAX', '^GDAXI', '16:35'),
    ('Global indices', 'Nikkei 225', '^N225', '06:30'),
    ('Global indices', 'Shanghai Comp', '000001.SS', '07:00'),
    ('Global indices', 'Hang Seng', '^HSI', '08:10'),
    ('Regional indices', 'DFM', 'DFMGI.AE', '11:00'),
    ('Regional indices', 'ADX', 'FADGI.FGI', '11:00'),
    ('Regional indices', 'KSE', '^BKP.KW', '10:15'),
    ('Regional indices', 'QE', '^GNRI.QA', '10:15'),
    ('Regional indices', 'EGX', '^EGX100EWI.CA', '12:30'),
    ('Commodities', 'WTI', 'CL=F', '22:00'),
    ('Commodities', 'Brent', 'BZ=F', '22:00'),
    ('Commodities', 'Nat Gas', 'NG=F', '22:00'),
    ('Commodities', 'Sugar', 'SB=F', '22:00'),
]
TOL = 0.06


def last_csv_close(name, col, before):
    rows = csv.DictReader(open(f'dmw/data/market/{name}.csv', encoding='utf-8'))
    best = None
    for r in rows:
        d = dt.date.fromisoformat(r['Date'])
        if d < before and r.get(col):
            best = (d, float(r[col]))
    return best


def store(path, out):
    """Save the pull beside the earlier ones, or not at all when it adds no usable figure."""
    good = lambda x: {(c, r.get('close_date'), r['close']) for c, r in x['rows'].items() if r['status'] == 'OK'}
    old = readings.versions(path); seen = set()
    for p in old:
        seen |= good(json.loads(readings.read(p)))
    if old and good(out) <= seen:
        print(f'no new figure: {len(old)} earlier pull(s) kept, nothing saved'); return old[-1]
    return readings.save(path, json.dumps(out, indent=1, default=str))[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('market_date')
    ap.add_argument('--out', default=None)
    a = ap.parse_args()
    md = dt.date.fromisoformat(a.market_date)
    now = dt.datetime.now(dt.timezone.utc)
    tickers = [t for _, _, t, _ in ROWS]

    # the one step: daily bars for all tickers in a single call
    df = yf.download(tickers, period='1mo', interval='1d', auto_adjust=False,
                     group_by='ticker', progress=False, threads=False)  # threads: yfinance cache 'database is locked'

    out = {'market_date': str(md), 'read_utc': now.isoformat(timespec='seconds'), 'rows': {}}
    for name, col, t, end in ROWS:
        rec = {'csv': name, 'column': col, 'ticker': t}
        h, m = map(int, end.split(':'))
        ended = now >= dt.datetime(md.year, md.month, md.day, h, m, tzinfo=dt.timezone.utc)
        try:
            s = df[t]['Close'].dropna()
            s.index = [i.date() for i in s.index]
        except Exception as e:
            s = None
        csv_prev = last_csv_close(name, col, md)
        close = float(s[md]) if s is not None and md in s.index else None
        # previous close: Yahoo's bar ON the CSV's last date. Gulf and MSCI series skip days on Yahoo
        # (9 Dec test: ADX's bar before 9 Dec was 7 Dec), so a missing bar falls back to fast_info.
        prev_y = float(s[csv_prev[0]]) if s is not None and csv_prev and csv_prev[0] in s.index else None
        bar_ok = prev_y is not None and csv_prev and abs(prev_y - csv_prev[1]) <= TOL
        missed = {str(d): float(v) for d, v in s.items() if csv_prev and csv_prev[0] < d < md} if bar_ok else {}
        if not bar_ok or close is None or (missed and name == 'Regional indices'):
            missed = {}
            # Yahoo's daily bars for Gulf and MSCI rows are shifted a day (9 Dec test: ADX bar dated 8 Dec
            # = the 7 Dec close), and fast_info previousClose is wrong for ADX and KSE (None, 9123.46).
            # The chart API's meta (one-day range) was right in the 9 Dec browser read: regularMarketPrice
            # = close, chartPreviousClose = previous session's close, regularMarketTime = the close's date.
            tk = yf.Ticker(t); tk.history(period='1d', interval='1d', auto_adjust=False)
            meta = tk.history_metadata or {}
            close, prev_y = meta.get('regularMarketPrice'), meta.get('chartPreviousClose')
            if meta.get('regularMarketTime'):
                from zoneinfo import ZoneInfo
                tz = ZoneInfo(meta.get('exchangeTimezoneName') or 'UTC')
                ts = meta['regularMarketTime']          # yfinance 1.8 gives a pandas Timestamp, older ones epoch seconds
                ts = ts.timestamp() if hasattr(ts, 'timestamp') else ts
                rec['close_date'] = str(dt.datetime.fromtimestamp(ts, tz).date())
            rec['note'] = 'chart meta (one-day range): daily bar did not tie'
        rec.update(close=close, yahoo_prev=prev_y, csv_prev=csv_prev[1] if csv_prev else None,
                   csv_prev_date=str(csv_prev[0]) if csv_prev else None, session_ended=ended)
        if not ended:
            rec['status'] = f'TK: session not ended (ends {end} UTC)'
        elif close is None or prev_y is None or csv_prev is None:
            rec['status'] = 'TK: no data'
        elif rec.get('close_date', str(md)) > str(md):
            rec['status'] = f"TK: wrong date, Yahoo dates this close {rec['close_date']}, after {md}"
        elif abs(prev_y - csv_prev[1]) > TOL:
            rec['status'] = f'TK: Yahoo prev {prev_y} != CSV {csv_prev[1]} ({csv_prev[0]})'
        else:
            rec['status'] = 'OK'
            if missed: rec['missed'] = missed
        out['rows'][col] = rec

    path = a.out or f'dmw/extracts/{md}/yahoo-extract.json'
    path = store(path, out)
    ok = sum(r['status'] == 'OK' for r in out['rows'].values())
    for c, r in out['rows'].items():
        print(f"{c:14} {r['ticker']:18} close={r['close']} prev={r['yahoo_prev']} csv={r['csv_prev']}  {r['status']}")
    print(f'{ok} of {len(ROWS)} OK -> {path}')


if __name__ == '__main__':
    main()
