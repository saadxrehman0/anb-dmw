"""History check on every news item before it is ranked (TREE B5, C8). rank.py runs it on each item marked "in"; nothing
reaches a deck without it. Three tests, against the history database and the published editions (dmw/past-editions):
  1. Repeat: the same company with the same money figure in one of the last 5 editions -> "ran on dd/mm" (B5).
  2. Same deal twice: a second item on one company's same named project in one edition -> the higher-ranked one runs.
  3. Precedent (Corporate): a story with no Saudi-listed company, no state body or state company, and whose company
     the team has never run -> "no past item on this company".
Before the tests: the last 5 sessions' editions must be in the archive; a missing one is an ALERT, since its items
can't be caught as repeats.
Usage: python3 dmw/news/history_check.py backtest      each test on every past item, using only earlier editions"""
import datetime as dt, os, re, sqlite3, sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'dmw', 'past-editions')); sys.path.insert(0, os.path.join(REPO, 'dmw', 'ops'))
import past_items, run_day                                                 # noqa: E402

WINDOW = 5                                                                 # editions looked back for a repeat
TICK = re.compile(r'\(([A-Z0-9]{2,10}) AB\)')
# State bodies, state companies and market institutions the team's items name; with these a story needs no listed company
STATE = re.compile(r"\b(PIF|Public Investment Fund|Aramco|Ministry|Minister|Crown Prince|Authority|Royal Commission|Tadawul|Saudi Exchange|"
                   r"TASI|Nomu|CMA|SAMA|Saudi Central Bank|Qiddiya|Diriyah|NEOM|Red Sea Global|Expo 2030|Saudi banks?|"
                   r"Fitch|Moody.s|S&P|MSCI|FTSE|[Ff]oreign institution\w*|institutional investors|retail investors)\b")
MONEY = re.compile(r'(SAR|USD|EUR|OMR|AED|GBP)\s*([\d,]+(?:\.\d+)?)\s*(mn|bn|tn)\b')
SCALE = {'mn': 1, 'bn': 1000, 'tn': 1000000}
STOP = set('The A An Co Company Ltd Limited Saudi Arabia Kingdom Real Estate Development Investment Holding Group SAR USD VAT Tadawul '
           'Argaam Zawya Riyadh Jeddah Madinah Jan Feb Mar Apr May Jun Jul Aug Sep Sept Oct Nov Dec Dec. Main Market AB It Its'.split())


def money(t):
    """Money figures of an item in mn, at the house's one decimal."""
    return {(c, round(float(v.replace(',', '')) * SCALE[u], 1)) for c, v, u in MONEY.findall(t or '')}


def lead(t):
    """The name an item opens with, in plain words: 'Bidaya Finance Co. signed ...' -> 'bidaya finance'."""
    out = []
    for w in re.sub(r'\([^)]*\)', ' ', (t or '').replace("'s", '')).split():
        if not (w[:1].isupper() or w[:1].isdigit() or w in ('for', 'and', 'of', '&')):
            break
        out.append(re.sub(r'\W', '', w).lower())
    while out and out[-1] in ('co', 'company', 'ltd', 'limited', 'for', 'and', 'of', '', 'the'):
        out.pop()
    return ' '.join(x for x in out if x not in ('the', 'co', ''))


def companies(t):
    return set(TICK.findall(t or ''))


def subject(t):
    """The company the item is about: the first ticker named (a bank or client named later is not the subject)."""
    m = TICK.search(t or '')
    return m.group(1) if m else None


def same_company(a, b):
    sa, sb, la = subject(a), subject(b), lead(a)
    return bool(sa and sa == sb) or bool(la and la == lead(b))


def projects(t):
    """Two capitalised words in a row that are not house words: the name of a project, park or programme."""
    w = [re.sub(r'[^\w-]', '', x) for x in re.sub(r'\([^)]*\)', ' . ', t or '').split()]
    return {f'{a} {b}' for a, b in zip(w, w[1:]) if a[:1].isupper() and b[:1].isupper() and a not in STOP and b not in STOP}


def repeat(text, past):
    """past = [(edition, text)], newest first. The edition the same event ran in, or None."""
    if re.search(r'week (ended|ending)', text or ''):                       # weekly flows: a new week is a new item
        return None
    m = money(text)
    for ed, t in past:
        if m and same_company(text, t) and m & money(t):
            return ed
    return None


def twin(text, other):
    """The same company's same named project, the company's own name apart."""
    own = set(lead(text).split()) | set(lead(other).split())
    p = {x for x in projects(text) & projects(other) if not set(x.lower().split()) <= own}
    return same_company(text, other) and (bool(p) or bool(money(text) & money(other)))


def same_story(a, b):
    """Two write-ups of one story, the run's and the team's: company and a figure, or most of the same words."""
    if same_company(a, b) and (money(a) & money(b) or projects(a) & projects(b)):
        return True
    if companies(a) and companies(b) and not companies(a) & companies(b):   # two listed companies: never one story, however alike the words
        return False
    w = lambda t: {x for x in re.findall(r'[a-z0-9.]{4,}', (t or '').lower())}
    x, y = w(a), w(b)
    return bool(x and y) and len(x & y) / min(len(x), len(y)) >= 0.5


def precedent(text, names):
    """names = the opening names of every past item. True when the team has run this kind of subject."""
    if companies(text) or STATE.search(text or ''):
        return True
    n = lead(text)
    return bool(n) and any(n == x or x.startswith(n + ' ') or n.startswith(x + ' ') for x in names if x)


def db_items():
    con = sqlite3.connect(f"file:{os.path.join(REPO, 'dmw', 'history', 'dmw_history.sqlite')}?mode=ro", uri=True)
    return con.execute("select edition_date, section, text_en from items where section in ('Economic','Corporate') and text_en is not null "
                       'order by edition_date, position').fetchall()


def history(before):
    """Every published Economic and Corporate item of the editions before a date: [(edition, section, text)]."""
    have = past_items.editions()
    rows = [r for r in db_items() if r[0] not in have]
    rows += [(ed, r['section'], r['text_en']) for ed, rs in have.items() for r in rs if r['section'] in ('Economic', 'Corporate')]
    return sorted((r for r in rows if r[0] < before), key=lambda r: r[0])


def sessions(before):
    """The last WINDOW edition dates before a date, oldest first."""
    hol = run_day.holidays(); d = dt.date.fromisoformat(before); out = []
    while len(out) < WINDOW:
        d -= dt.timedelta(days=1)
        if run_day.check(d, hol)[0] != 3:
            out.insert(0, d.isoformat())
    return out


def run(rows, ed, past=None, days=None):
    """rows: items marked "in", best-ranked first. Returns ({id: reason} for the ones that don't run, [alerts])."""
    past = history(ed) if past is None else past
    eds = sorted({r[0] for r in past})
    missing = [d for d in (sessions(ed) if days is None else days)[-WINDOW:] if d not in eds]
    alerts = [f'ALERT repeat check has no {d} edition: its items can run again. Add the final with dmw/past-editions/add_final.py (B5)' for d in missing]
    recent = [(e, t) for e, _, t in reversed(past) if e in eds[-WINDOW:]]
    names = {lead(t) for _, _, t in past}
    out, kept = {}, []
    for r in rows:
        t = r['text_en']
        hit = repeat(t, recent)
        dup = next((k for k in kept if twin(t, k['text_en'])), None) if not hit else None
        if hit:
            out[r['id']] = f'ran on {hit[8:10]}/{hit[5:7]}'
        elif dup:
            out[r['id']] = f"same deal as {dup['id']}"
        elif r['section'] == 'Corporate' and not precedent(t, names):
            out[r['id']] = 'no past item on this company'
        else:
            kept.append(r)
    return out, alerts


def backtest():
    """How often each test would have removed an item the team did run. 20 editions are left to build up the names."""
    rows = history('9999')
    eds = sorted({r[0] for r in rows}); n = 0; bad = {}; show = []
    for i, ed in enumerate(eds):
        if i < 20:
            continue
        items = [dict(id=f'{ed}#{k}', section=s, text_en=t) for k, (e, s, t) in enumerate(rows) if e == ed]
        out, _ = run(items, ed, past=[r for r in rows if r[0] < ed], days=[])
        n += len(items)
        for x in items:
            if x['id'] in out:
                k = re.sub(r' (on \d.*|as \d.*)', '', out[x['id']]); bad[k] = bad.get(k, 0) + 1; show.append((ed, out[x['id']], x['text_en'][:130]))
    print(f'{n} items in {len(eds) - 20} editions; removed {sum(bad.values())} ({sum(bad.values()) / n:.1%}): {bad}')
    return show


if __name__ == '__main__':
    if sys.argv[1:] != ['backtest']:
        sys.exit(__doc__)
    sys.stdout.reconfigure(encoding='utf-8')
    for s in backtest():
        print(*s, sep=' | ')
