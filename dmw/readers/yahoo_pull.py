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
- MSCI World and MSCI EM (22 Dec 2026): free, from Yahoo, checked against Investing.com's historical data pages.
  World: the 15-minute bar of 22:45 UTC (23 Dec 2026). Its daily bar moves until midnight in New York (21 Dec read 4,698.75 at
  02:15 UTC, 4,697.40 from 05:00), so that one, used on a day without the 22:45 bar, counts only after that. EM has no daily bars on Yahoo: its close is the 15-minute bar of 23:45 UTC, which equalled the
  CSV on all 17 full days of 23 Nov-18 Dec; a day without that bar (a short session) stays TK.
- Writes a JSON extract (close, previous close, check result per row). It does not touch the CSVs:
  appending stays a separate, reviewed step (never overwrite a date).
"""
import math, sys, csv, json, argparse, os, datetime as dt
import yfinance as yf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import exchange_days, readings                                              # noqa: E402
from market_csv import NY_MIDNIGHT, ny_moved_on                             # noqa: E402

# csv file, csv column, Yahoo ticker, session end in UTC on the market date (HH:MM); '+1 HH:MM' = the next day.
# Commodities take the CLOSING price, never the live one (Saad, 17 Dec 2026). A futures bar holds the last trade until
# Yahoo replaces it with the exchange settlement, hours after the pit closes: on 17 Dec WTI's 16 Dec bar read 79.68 at
# 02:57 UTC, 79.55 by 03:15 and 79.51 at 03:06: the bar keeps trading until the next day's bar opens. So a commodity
# bar counts only once Yahoo shows a later bar ('final' in the extract), and only the bar dated the market date
# (never regularMarketPrice, never a bar dated today). Settled bars equalled the CSV
# (Bloomberg) on 11, 14 and 15 Dec for all five rows; Investing.com's did not (WTI 75.69 vs 76.08 on 15 Dec) and its
# row dated today is the live price.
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
    ('Commodities', 'WTI', 'CL=F', '+1 03:30'),
    ('Commodities', 'Brent', 'BZ=F', '+1 03:30'),
    ('Commodities', 'Nat Gas', 'NG=F', '+1 03:30'),
    ('Commodities', 'Sugar', 'SB=F', '+1 03:30'),
]
TOL = 0.06
# Rows whose close is one 15-minute bar (UTC). EM has no daily bars: the day's last bar. World: the level stands still from the US
# close until Australia opens; the 22:45 bar equalled the CSV on 19 of 19 days (23 Nov-21 Dec 2026), so the 7:15 PKT run
# has the close and need not wait for midnight in New York (Atif, 23 Dec 2026: "I need perm fix").
LAST_BAR = {'MSCI EM': (23, 45), 'MSCI World': (22, 45)}
# Energy futures: the contract itself, never Yahoo's front-month symbol, which moves to the next contract early and unannounced
# (23 Dec: CL=F and BZ=F stated 84.34 and 91.34 while BZ=F still showed the old contract's past bars; 16 Dec: Brent 84.60 was
# the next contract, the one Bloomberg was on settled at 86.18). The CSV sits on the nearest contract up to and including its
# expiry day (WTI moved to Z on 21 Oct, F on 23 Nov; Brent to G on 1 Dec 2026).
ENERGY = {'WTI': 'CL', 'Brent': 'BZ', 'Nat Gas': 'NG'}
MONTHS = 'FGHJKMNQUVXZ'


def session_of(t):
    """The settlement day a futures quote trades towards: from 23:00 UTC the next day, a weekend is Monday."""
    d = t.date() + dt.timedelta(days=t.hour >= 23)
    while d.weekday() > 4: d += dt.timedelta(days=1)
    return d


def fronts(root, md):
    """[(ticker, expiry date, stated previous close, time of the last trade)] of the next contracts Yahoo lists, nearest first."""
    out = []; y, m = md.year, md.month
    for _ in range(4):
        m += 1
        if m > 12: y, m = y + 1, 1
        t = f'{root}{MONTHS[m - 1]}{y % 100:02d}.NYM'
        try:
            i = yf.Ticker(t).info; at = lambda k: dt.datetime.fromtimestamp(i[k], dt.timezone.utc) if i.get(k) else None
            if at('expireDate'): out.append((t, at('expireDate').date(), i.get('regularMarketPreviousClose'), at('regularMarketTime')))
        except Exception:
            continue
    return out


def energy(rec, md, csv_prev, now):
    """Fill rec for an ENERGY row and return its status. The close is the settlement of the nearest contract not expired on md: the
    previous close Yahoo states for that contract once it trades in the next session, or its daily bar once a later one exists."""
    con = fronts(ENERGY[rec['column']], min(md, csv_prev[0]) if csv_prev else md)
    on = lambda d: next((c for c in con if c[1] >= d), None)
    c = on(md); rec.update(close=None, yahoo_prev=None, csv_prev=csv_prev[1] if csv_prev else None,
                           csv_prev_date=str(csv_prev[0]) if csv_prev else None, final=False)
    if not c or not csv_prev: return 'TK: no contract or no earlier close'
    bars = {}
    def bar(t):
        if t not in bars:
            s = yf.Ticker(t).history(period='1mo', auto_adjust=False)['Close'].dropna(); bars[t] = {i.date(): float(v) for i, v in s.items()}
        return bars[t]
    t, _, stated, traded = c; b = bar(t); rec['ticker'] = t
    if md not in b: return f'TK: {t} has no session on {md}'                       # a holiday, or not traded yet
    before = lambda d: d - dt.timedelta(days=3 if d.weekday() == 0 else 1)
    if any(d > md for d in b) or exchange_days.settled_by_rest(rec['column'], md, now): rec['close'] = b[md]
    elif stated and traded and before(session_of(traded)) == md and session_of(now) == session_of(traded) and now.hour < 18:
        rec['close'] = stated
    else: return 'TK: not settled yet (the contract has not traded in the next session)'
    rec['note'] = f'settlement of {t}'
    pd = csv_prev[0]                                                      # the CSV's last close: that day's contract, or this one
    prevs = [bar(x[0]).get(pd) for x in (on(pd), c) if x]
    ok = [v for v in prevs if v is not None and abs(v - csv_prev[1]) <= TOL]
    rec['yahoo_prev'] = (ok or [v for v in prevs if v is not None] or [None])[0]
    if not ok: return f"TK: Yahoo prev {rec['yahoo_prev']} != CSV {csv_prev[1]} ({pd})"
    missed = {str(d): bar(on(d)[0]).get(d) for d in sorted(b) if pd < d < md}
    missed = {d: v for d, v in missed.items() if v is not None}
    if missed: rec['missed'] = missed
    rec['final'] = True
    return 'OK'


def day_ends(bars, hm=(23, 45)):
    """{date: close} from 15-minute bars: the hm UTC bar of each weekday; a day without one is left out."""
    b = bars.dropna(); b.index = b.index.tz_convert('UTC')
    return {i.date(): float(v) for i, v in b.items() if (i.hour, i.minute) == hm and i.weekday() < 5}


def last_bar(rec, md, csv_prev, now):
    """Fill rec for a LAST_BAR row and return its status."""
    hm = LAST_BAR[rec.get('column', 'MSCI EM')]; at = '%02d:%02d' % hm
    try:
        s = day_ends(yf.Ticker(rec['ticker']).history(period='1mo', interval='15m', auto_adjust=False)['Close'], hm)
    except Exception:
        s = {}
    pd = csv_prev[0] if csv_prev else None
    rec.update(close=s.get(md), yahoo_prev=s.get(pd), csv_prev=csv_prev[1] if csv_prev else None, csv_prev_date=str(pd) if pd else None,
               session_ended=now.date() > md, note=f'15-minute bar of {at} UTC')
    if now.date() <= md: return 'TK: session not ended (ends 24:00 UTC)'
    if rec['close'] is None or rec['yahoo_prev'] is None: return f'TK: no {at} UTC bar for the day or the one before'
    if abs(rec['yahoo_prev'] - csv_prev[1]) > TOL: return f"TK: Yahoo prev {rec['yahoo_prev']} != CSV {csv_prev[1]} ({pd})"
    missed = {str(d): v for d, v in s.items() if pd < d < md}
    if missed: rec['missed'] = missed
    return 'OK'


def last_csv_close(name, col, before):
    rows = csv.DictReader(open(f'dmw/data/market/{name}.csv', encoding='utf-8'))
    best = None
    for r in rows:
        d = dt.date.fromisoformat(r['Date'])
        if d < before and r.get(col):
            best = (d, float(r[col]))
    return best


# Wheat (Saad, 17 Dec 2026): Bloomberg's wheat is not the front month. History since 15 Jul 2026 equals one CBOT
# contract at a time and moves to the next one in the month before the old contract's delivery month: Sep to Dec on
# 6 Aug, Dec to Mar on 11 Nov (not by volume: the old contract still traded more both times). The exact roll day is
# not known, so the reader follows the contract whose close equals the CSV's last close, and in a roll month
# (Feb, Apr, Jun, Aug, Nov) the row is TK for the Bloomberg Excel to fill.
WHEAT_MONTHS = {3: 'H', 5: 'K', 7: 'N', 9: 'U', 12: 'Z'}
# Cotton (Saad, 17 Dec 2026): Bloomberg CTA is the "active" contract, not Yahoo's front month CT=F. History: on Dec 2026
# from July to 4 Nov (it skipped Jul and Oct, which CT=F sat on), Mar 2027 from 5 Nov; CT=F moved to Mar only on 9 Dec.
# Same rule as wheat: the ICE contract whose close equals the CSV's last close; TK in the month before a delivery month.
COTTON_MONTHS = {3: 'H', 5: 'K', 7: 'N', 10: 'V', 12: 'Z'}
CONTRACTS = {'Wheat': ('ZW', WHEAT_MONTHS, 'CBT'), 'Cotton': ('CT', COTTON_MONTHS, 'NYB')}


def contract(col, md):
    """(ticker, roll month?) for the contract Bloomberg is on: the one whose bar on the CSV's last date equals the
    CSV's last close, from the next four contracts not yet in delivery."""
    root, months, ex = CONTRACTS[col]
    csv_prev = last_csv_close('Commodities', col, md)
    cands = []
    y, m = md.year, md.month
    while len(cands) < 4:
        m += 1
        if m > 12: y, m = y + 1, 1
        if m in months: cands.append((f'{root}{months[m]}{y % 100:02d}.{ex}', m))
    if csv_prev:
        for t, dm in cands:
            try:
                h = yf.Ticker(t).history(start=str(csv_prev[0]), end=str(csv_prev[0] + dt.timedelta(days=1)), auto_adjust=False)['Close']
            except Exception:
                continue
            if len(h) and abs(float(h.iloc[0]) - csv_prev[1]) <= TOL:
                return t, md.month == (dm - 1 if dm > 1 else 12)
    return cands[0][0], True


def wheat_contract(md):
    return contract('Wheat', md)


def pick_close(md, csv_date, sessions, bars, price, prev, price_day):
    """The market date's close when Yahoo's daily bars skip that day (22 Dec 2026: FTSE, DAX, Nikkei, Shanghai, Hang Seng), or None.
    sessions {day: last intraday price}; bars {day: daily close}. Yahoo states the close itself while that session is its latest, and as the
    previous close once the next session trades. It must lie within 0.25% of the day's last intraday price, must not be an earlier day's
    close again (Yahoo's previous close can skip a day), and no session may lie between our last close and this one."""
    days = sorted(sessions)
    if md not in sessions or [d for d in days if csv_date < d < md]: return None
    after = [d for d in days if d > md]
    c = price if price_day == md else prev if after and price_day == after[0] else None
    both = [d for d in days if d < md and d in bars]
    if len(both) >= 4 and all(abs(sessions[d] - bars[d]) <= TOL for d in both): c = sessions[md]   # Hang Seng: its last bar is the close, every day
    if c is None or not math.isfinite(c) or abs(c / sessions[md] - 1) > .0025: return None
    return None if c != sessions[md] and any(abs(c - v) <= TOL for d, v in bars.items() if d < md) else c


def day_bar_missing(rec, t, md, bars, csv_prev, price, prev):
    try:
        h = yf.Ticker(t).history(period='8d', interval='5m', auto_adjust=False)['Close'].dropna()
        ses = {d: float(x.iloc[-1]) for d, x in h.groupby(h.index.date)}
    except Exception as e:
        rec['note'] += f'; intraday bars not read ({e!r})'; return
    day = dt.date.fromisoformat(rec['close_date']) if rec.get('close_date') else None
    c = pick_close(md, csv_prev[0], ses, dict(bars.items()), price, prev, day)
    if c is not None:
        rec.update(recovered=c, close_date=str(md), note=f'no daily bar for {md}: the close Yahoo states, checked against the last 5-minute bar {ses[md]:.2f}')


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
    picked = {c: contract(c, md) for c in CONTRACTS}            # Wheat, Cotton: the contract Bloomberg is on
    rows = ROWS + [('Commodities', c, t, '+1 03:30') for c, (t, _) in picked.items()]
    tickers = [t for _, _, t, _ in rows]

    # the one step: daily bars for all tickers in a single call
    df = yf.download(tickers, period='1mo', interval='1d', auto_adjust=False,
                     group_by='ticker', progress=False, threads=False)  # threads: yfinance cache 'database is locked'

    out = {'market_date': str(md), 'read_utc': now.isoformat(timespec='seconds'), 'rows': {}}
    asked = md
    for name, col, t, end in rows:
        rec = {'csv': name, 'column': col, 'ticker': t}
        md = exchange_days.last_session(col, asked) if exchange_days.listed(col) else asked   # 25 Dec: the close of 24 Dec, Frankfurt's of 23 Dec
        if md != asked: rec['close_date'] = str(md)
        if col in LAST_BAR:
            rec['status'] = last_bar(rec, md, last_csv_close(name, col, md), now)
            if col not in NY_MIDNIGHT or rec['status'] == 'OK':
                out['rows'][col] = rec; continue
            rec = {'csv': name, 'column': col, 'ticker': t}          # (no holiday list, so no close_date) World, a short session: the daily bar, once it is final
        if col in ENERGY:
            try: rec['status'] = energy(rec, md, last_csv_close(name, col, md), now)
            except Exception as e: rec.update(close=None, yahoo_prev=None, csv_prev=None, status=f'TK: no data ({e!r})')
            out['rows'][col] = rec; continue
        plus = end.startswith('+1 ')
        h, m = map(int, end[3:].split(':') if plus else end.split(':'))
        ended = now >= dt.datetime(md.year, md.month, md.day, h, m, tzinfo=dt.timezone.utc) + dt.timedelta(days=plus)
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
            if bar_ok and name == 'Global indices':
                day_bar_missing(rec, t, md, s, csv_prev, close, prev_y)
                if rec.get('recovered'): close, prev_y = rec.pop('recovered'), csv_prev[1]
        rec.update(close=close, yahoo_prev=prev_y, csv_prev=csv_prev[1] if csv_prev else None,
                   csv_prev_date=str(csv_prev[0]) if csv_prev else None, session_ended=ended)
        if name == 'Commodities':
            # the closing price Yahoo states (previous close), saved with each pull so it can be checked against the
            # CSV on the next day (Saad, 17 Dec 2026: "match them to the 15 close and if they match, add them").
            # Yahoo states only its latest close, so the check needs a saved read.
            try:
                inf = yf.Ticker(t).info
                rec['stated_prev'] = inf.get('regularMarketPreviousClose')
                rt = inf.get('regularMarketTime')
                rec['stated_read_utc'] = now.isoformat(timespec='seconds')
                rec['market_time_utc'] = dt.datetime.fromtimestamp(rt, dt.timezone.utc).isoformat(timespec='minutes') if rt else None
            except Exception as e:
                rec['stated_prev'] = None
            # closing price, never the live one (Saad, 17 Dec 2026): Yahoo keeps trading into the market date's bar
            # until the next day's bar opens (WTI's 16 Dec bar read 79.68, 79.55 and 79.51 between 02:57 and 03:06
            # UTC on 17 Dec). Settled bars equal the CSV, so the bar is the close only once a later bar exists.
            rec['final'] = bool(s is not None and any(d > md for d in s.index)) or (close is not None and md in s.index and exchange_days.settled_by_rest(col, md, now))
            if not rec['final']:
                ended = False
                rec['status'] = 'TK: not the close yet (no bar after the market date, so the bar is still live)'
                out['rows'][col] = rec; continue
        if col in NY_MIDNIGHT and not ny_moved_on(now, md):
            rec['status'] = 'TK: not the close yet (the bar moves until midnight in New York)'
        elif not ended:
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
        if col in picked and picked[col][1] and rec['status'] == 'OK':
            rec['status'] = f'TK: {col.lower()} roll month, Bloomberg may have moved to the next contract (Excel fills it)'
        out['rows'][col] = rec

    path = a.out or f'dmw/extracts/{asked}/yahoo-extract.json'
    path = store(path, out)
    ok = sum(r['status'] == 'OK' for r in out['rows'].values())
    for c, r in out['rows'].items():
        print(f"{c:14} {r['ticker']:18} close={r['close']} prev={r['yahoo_prev']} csv={r['csv_prev']}  {r['status']}")
    print(f'{ok} of {len(rows)} OK -> {path}')


if __name__ == '__main__':
    main()
