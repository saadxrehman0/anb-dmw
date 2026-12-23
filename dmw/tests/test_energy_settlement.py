"""WTI, Brent, Nat Gas: the settlement of the right contract, at 7:15 PKT (23 Dec 2026). No network. Run: python3 dmw/tests/test_energy_settlement.py"""
import datetime as dt, os, sys
import pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'readers'))
import yahoo_pull as y                                                       # noqa: E402

D = dt.date; at = lambda s: dt.datetime.fromisoformat(s + '+00:00')
E = lambda s: at(s + 'T12:00').timestamp()
# contract: (expiry, stated previous close, last trade, daily bars), as Yahoo gave them on 23 Dec 2026 at 02:18 UTC
Q = {'CLF27.NYM': ('2026-12-21', 81.94, '2026-12-21T19:30', {'2026-12-18': 81.25, '2026-12-21': 81.94}),
     'CLG27.NYM': ('2027-01-20', 84.34, '2026-12-23T02:09', {'2026-12-18': 80.69, '2026-12-21': 81.67, '2026-12-22': 84.16}),
     'BZG27.NYM': ('2026-12-31', 93.9, '2026-12-23T02:08', {'2026-12-18': 90.02, '2026-12-21': 90.61, '2026-12-22': 93.1}),
     'BZH27.NYM': ('2027-02-01', 91.34, '2026-12-23T02:08', {'2026-12-18': 87.8, '2026-12-21': 88.59, '2026-12-22': 90.95})}


def pull(col, md, prev, now, q=Q):
    class T:
        def __init__(s, t): s.t = t
        @property
        def info(s):
            e, p, m, _ = q[s.t]; return {'expireDate': E(e), 'regularMarketPreviousClose': p, 'regularMarketTime': at(m).timestamp()}
        def history(s, **k):
            b = q[s.t][3]; return pd.DataFrame({'Close': list(b.values())}, index=pd.DatetimeIndex(list(b), tz='America/New_York'))
    y.yf.Ticker = T; r = {'column': col}; r['status'] = y.energy(r, D.fromisoformat(md), prev, at(now)); return r


now = '2026-12-23T02:18'
r = pull('Brent', '2026-12-22', (D(2026, 12, 21), 90.61), now); assert (r['status'], r['ticker'], r['close']) == ('OK', 'BZG27.NYM', 93.9), r   # not March's 91.34
r = pull('WTI', '2026-12-22', (D(2026, 12, 21), 81.94), now); assert (r['status'], r['close'], r['yahoo_prev']) == ('OK', 84.34, 81.94), r          # the day after January expired
r = pull('WTI', '2026-12-22', (D(2026, 12, 21), 81.67), now); assert (r['status'], r['yahoo_prev']) == ('OK', 81.67), r
r = pull('WTI', '2026-12-22', (D(2026, 12, 21), 79.0), now); assert r['status'].startswith('TK: Yahoo prev') and not r['final'], r
r = pull('WTI', '2026-12-22', (D(2026, 12, 18), 81.25), now); assert r['missed'] == {'2026-12-21': 81.94}, r                                        # expiry day keeps January
r = pull('Brent', '2026-12-22', (D(2026, 12, 21), 90.61), now, {**Q, 'BZG27.NYM': ('2026-12-31', 90.61, '2026-12-22T21:50', Q['BZG27.NYM'][3])})
assert r['status'].startswith('TK: not settled') and r['close'] is None, r                                                                           # still in the day's own session
r = pull('Brent', '2026-12-25', (D(2026, 12, 21), 90.61), '2026-12-28T02:18'); assert r['status'].startswith('TK: BZG27.NYM has no session'), r      # a holiday
F = {'BZG27.NYM': ('2026-12-31', 89.66, '2026-12-18T21:59', {'2026-12-17': 89.66, '2026-12-18': 90.02})}
r = pull('Brent', '2026-12-18', (D(2026, 12, 17), 89.66), '2026-12-20T02:18', F); assert (r['status'], r['close'], r['final']) == ('OK', 90.02, True), r         # Sunday: Friday's settled price
r = pull('Brent', '2026-12-18', (D(2026, 12, 17), 89.66), '2026-12-19T02:18', F); assert r['status'].startswith('TK: not settled'), r                         # Saturday before dawn: not yet
import exchange_days as x                                                   # noqa: E402
assert x.settled_by_rest('WTI', D(2026, 12, 24), at('2026-12-27T02:18')) and not x.settled_by_rest('WTI', D(2026, 12, 18), at('2026-12-20T23:05'))
assert not x.settled_by_rest('WTI', D(2026, 12, 22), at('2026-12-23T07:00'))                                                                             # a weekday still waits for the next session
assert y.session_of(at('2026-12-18T21:59')) == D(2026, 12, 18) and y.session_of(at('2026-12-20T23:05')) == D(2026, 12, 21)
print('PASS energy rows: right contract, settled price only, expiry day, holidays, Sundays')
