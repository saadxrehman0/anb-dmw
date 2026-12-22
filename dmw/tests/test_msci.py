"""MSCI World and EM from Yahoo (22 Dec 2026): never a figure that is still moving. No network. Run: python3 dmw/tests/test_msci.py"""
import datetime as dt, os, sys
import pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'readers'))
import yahoo_pull as y                                                       # noqa: E402

D = dt.date; at = lambda s: dt.datetime.fromisoformat(s + '+00:00'); md = D(2026, 12, 21); prev = (D(2026, 12, 18), 1457.464478)
assert not y.ny_moved_on(at('2026-12-22T02:15'), md) and not y.ny_moved_on(at('2026-12-22T04:58'), md)
assert y.ny_moved_on(at('2026-12-22T05:01'), md)
assert not y.ny_moved_on(at('2026-07-22T03:59'), D(2026, 7, 21)) and y.ny_moved_on(at('2026-07-22T04:01'), D(2026, 7, 21)), 'summer time'

BARS = {'2026-12-18 23:30': 1457.0, '2026-12-18 23:45': 1457.46, '2026-12-20 23:45': 1457.46, '2026-12-21 23:45': 1483.39, '2026-12-22 02:15': 1474.57}


def em(bars, now='2026-12-22T02:15', md=md, prev=prev):
    s = pd.Series(list(bars.values()), index=pd.DatetimeIndex(list(bars), tz='UTC').tz_convert('America/New_York'))
    y.yf.Ticker = lambda t: type('T', (), {'history': lambda self, **k: pd.DataFrame({'Close': s})})()
    r = {'ticker': 'x'}; r['status'] = y.last_bar(r, md, prev, at(now)); return r


r = em(BARS); assert (r['status'], r['close'], r['yahoo_prev'], r.get('missed')) == ('OK', 1483.39, 1457.46, None), r   # the Sunday bar is no session
assert em(BARS, now='2026-12-21T23:50')['status'].startswith('TK: session not ended')
assert em({k: v for k, v in BARS.items() if k != '2026-12-21 23:45'})['status'].startswith('TK: no 23:45')
assert em(BARS, prev=(D(2026, 12, 18), 1450.0))['status'].startswith('TK: Yahoo prev')
assert em({**BARS, '2026-12-17 23:45': 1450.29}, prev=(D(2026, 12, 17), 1450.291626))['missed'] == {'2026-12-18': 1457.46}

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build'))
import json, tempfile                                                        # noqa: E402
import append_global as g                                                    # noqa: E402
A = tempfile.mkdtemp().replace('\\', '/') + '/'
for name, read, close in (('yahoo-extract.json', '2026-12-22T02:15:30+00:00', 4698.75), ('yahoo-extract-2.json', '2026-12-22T05:04:46+00:00', 4697.4)):
    json.dump({'market_date': '2026-12-21', 'read_utc': read, 'rows': {'MSCI World': {'csv': 'Global indices', 'column': 'MSCI World', 'ticker': 'x',
              'close': close, 'yahoo_prev': 4662.0, 'status': 'OK'}}}, open(A + name, 'w'))
assert [c[4] for c in g.candidates(A, '2026-12-21')] == [4697.4], 'a pull before midnight New York must not be written'
print('PASS MSCI World and EM: only final figures, previous close tested, missed days filled')
