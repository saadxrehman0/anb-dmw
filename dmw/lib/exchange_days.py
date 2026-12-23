"""Which day each slide 3 row should show, from the exchanges' own holiday lists (dmw/data/exchange_holidays.csv; TREE F4.3, H4.1).
Safety patch, Atif, 23 Dec 2026: with a flat "yesterday" the 27 Dec edition would have asked every market for 25 December.
A list is used where one is held (LISTED); a row without one keeps its source's own proof (dmw/build/build.py)."""
import csv, datetime as dt, functools, os

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'exchange_holidays.csv')
EXCHANGE = {'S&P 500': 'NYSE', 'Nasdaq': 'NYSE', 'Dow Jones': 'NYSE', 'FTSE 100': 'LSE', 'DAX': 'XETRA', 'Nikkei 225': 'JPX',
            'Hang Seng': 'HKEX', 'Shanghai Comp': 'SSE', 'CSI 300': 'SSE',
            'WTI': 'CME', 'Nat Gas': 'CME', 'Wheat': 'CME', 'Gold': 'CME', 'Silver': 'CME', 'Brent': 'ICE', 'Sugar': 'ICE', 'Cotton': 'ICE',
            'Aluminium': 'LSE',                                          # the London Metal Exchange keeps London's bank holidays
            'SOFR 90D Avg': 'NYSE', 'SOFR 180D Avg': 'NYSE'}             # no fixing on a US holiday
SUN_THU = {'KSE', 'QE', 'MSM', 'BHBX', 'EGX'}
ASIA = ('Nikkei 225', 'Hang Seng', 'CSI 300')


@functools.lru_cache(None)
def closed_days():
    return {(r['exchange'], r['date']) for r in csv.DictReader(open(PATH, encoding='utf-8'))}


def listed(col):
    """The row's exchange has a holiday list here."""
    return any(x == EXCHANGE.get(col) for x, _ in closed_days())


def is_open(col, d):
    return d.weekday() not in ((4, 5) if col in SUN_THU else (5, 6)) and (EXCHANGE.get(col), str(d)) not in closed_days()


def last_session(col, d):
    """The last day on or before d the row's market traded, as far as its week and its holiday list say."""
    d = dt.date.fromisoformat(str(d))
    while not is_open(col, d): d -= dt.timedelta(days=1)
    return d


def settled_by_rest(col, md, now):
    """Friday's price on a Sunday (Atif, 23 Dec 2026: "yes"): the day's bar is final although no later bar exists, because the market has
    rested since: it is past 06:00 UTC of the next day (settlements replace the last trade by about 05:00) and the next session, which opens
    the evening before, has not begun. now: UTC."""
    n = md + dt.timedelta(days=1)
    while not is_open(col, n): n += dt.timedelta(days=1)
    t = now.replace(tzinfo=None); mid = lambda d: dt.datetime(d.year, d.month, d.day)
    return (n - md).days > 1 and mid(md) + dt.timedelta(hours=30) <= t < mid(n) - dt.timedelta(hours=2)


def us_session(ed, g):
    """The US close an edition reports, or None (Asia only). Monday: None. A US holiday: Tuesday to Thursday None, as the 8 Sep 2026
    final did after Labor Day, because the edition before already reported the last close; Sunday: Thursday's close, which no edition has reported."""
    if ed.weekday() == 0: return None
    s = last_session('S&P 500', g)
    return s if s == g or (ed.weekday() == 6 and s.weekday() == 3) else None


def asia_session(ed, g):
    """Sunday: the last day on or before Friday that Tokyo, Hong Kong or Shanghai traded; other days: that morning."""
    if ed.weekday() != 6: return ed
    return max(last_session(n, g) for n in ASIA)
