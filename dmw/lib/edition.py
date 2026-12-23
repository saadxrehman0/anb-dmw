"""Edition dates (TREE A1, F1), one place for every script: python dmw/build/run.py <edition date> <market date>.
- market date: the Tadawul session the edition reports (given, never guessed).
- global date: the last weekday before the edition date; slide 3 global tables and the US session use it.
- US session (F1): Sunday and Tuesday to Thursday editions report the global date's US close; Monday: Asia only.
- US holidays (Atif, 23 Dec 2026): dmw/lib/exchange_days.py; after a Friday holiday the Sunday edition reports Thursday's close.
- Asia session (F1): Sunday edition = Friday ("on Friday"), or the last day an Asian market traded; otherwise the edition day's morning.
Exchange holidays (F4.3): dmw/data/exchange_holidays.csv, read by dmw/lib/global_bullet.closed(); a figure missing
on a day the list does not close is TK (F4.4)."""
import datetime as dt, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exchange_days                                                        # noqa: E402

def dates(edition, market):
    ed = dt.date.fromisoformat(str(edition)); m = dt.date.fromisoformat(str(market))
    assert ed.weekday() not in (4, 5), f'{ed} is a Friday or Saturday: no run (A1)'
    assert m < ed, 'market date must be before the edition date'
    g = ed - dt.timedelta(days=1)
    while g.weekday() >= 5: g -= dt.timedelta(days=1)
    us, asia = exchange_days.us_session(ed, g), exchange_days.asia_session(ed, g)
    return dict(edition=ed, market=m, glob=g, us=us, asia=asia, us_day=us.strftime('%A') if us else None)

def long_date(d):
    """Slide 1 date line (A2.5): 'Thursday, December 10, 2026'."""
    return f"{d.strftime('%A')}, {d.strftime('%B')} {d.day}, {d.year}"

def short(d):
    """'9 Dec' for log text."""
    return f"{d.day} {d.strftime('%b')}"
