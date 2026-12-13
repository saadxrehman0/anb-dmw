"""Index Performance figures for the build (TREE B4.4), written apart from check_slots.py so the tie-out recomputes
with its own code, not the build's (audit B-15, 13 Dec 2026). Input: {date: (close, value traded or None)} for one
series up to the market date. Output, full precision, in this order: DoD, MTD, YTD, Value Traded DoD, Value Traded 3M,
Value Traded 6M, 1Y, 3Y, 5Y (all in %).
- DoD, MTD, YTD: close / last close before (the market date, the 1st of its month, 1 Jan) - 1.
- Value Traded DoD: value / previous session's value - 1.
- Value Traded 3M (6M): average daily value over the last 3 (6) months / average over the 3 (6) months before - 1.
  Windows by calendar date: (M - 3m, M] against [M - 6m, M - 3m]; (M - 6m, M] against [M - 12m, M - 6m].
- 1Y, 3Y, 5Y: close / close on or before the same day 1, 3, 5 years back - 1."""
import bisect, calendar, datetime as dt


def months_back(d, n):
    y, m = divmod(d.year * 12 + (d.month - 1) - n, 12)
    return dt.date(y, m + 1, min(d.day, calendar.monthrange(y, m + 1)[1]))


def figures(series, M):
    days = sorted(series)
    close = lambda d: series[d][0]
    before = lambda d: days[bisect.bisect_left(days, d) - 1]          # last session strictly before d
    upto = lambda d: days[bisect.bisect_right(days, d) - 1]           # last session on or before d
    c = close(M); prev = before(M)
    def avg(lo, hi, lo_in):
        v = [series[d][1] for d in days if (lo <= d if lo_in else lo < d) and d <= hi]
        return sum(v) / len(v)
    r = lambda a, b: (a / b - 1) * 100
    return [r(c, close(prev)), r(c, close(before(M.replace(day=1)))), r(c, close(before(dt.date(M.year, 1, 1)))),
            r(series[M][1], series[prev][1]),
            r(avg(months_back(M, 3), M, False), avg(months_back(M, 6), months_back(M, 3), True)),
            r(avg(months_back(M, 6), M, False), avg(months_back(M, 12), months_back(M, 6), True)),
            r(c, close(upto(months_back(M, 12)))), r(c, close(upto(months_back(M, 36)))), r(c, close(upto(months_back(M, 60))))]
