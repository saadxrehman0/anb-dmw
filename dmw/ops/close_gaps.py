"""No gaps in the history before a run (TREE B5, A1b): dmw_run.py runs this first, every day.
1. Published editions: every edition since the history database ends must be in dmw/past-editions/editions/. A missing one is read from
   the team's finals folder (add_final.py); the previous edition is read again, in case the final changed after it was added.
   The folder is this laptop's own setting: env DMW_FINALS_DIR, or one line in ~/dmw-work/finals-dir.txt, the folder that
   holds <yyyy>/. It is only ever read.
2. What the team changed: for an edition this run also made, dmw/past-editions/changes/<edition>.csv lists each news item
   the team added or took out, against the run's own list on dmw-runs.
3. Market data: TASI, Nomu and the 22 sectors must have a row for each of the last 30 sessions, except the days the
   catch-up is about to read. A gap makes the DoD missing and the 3M / 6M averages wrong.
4. The day before, for every other series (global and regional indices, rates, commodities; FX no longer, 21 Dec 2026): a blank cell is named,
   since today's change on the day needs it.
Each gap that can't be closed is one ALERT line. Exit 0 = no gaps, 1 = a gap is left.
Usage: python3 dmw/ops/close_gaps.py <edition date>"""
import csv, datetime as dt, glob, os, subprocess, sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
for p in ('dmw/ops', 'dmw/lib', 'dmw/news'):
    sys.path.insert(0, os.path.join(REPO, p))
import machine, run_day, history_check as hc                                # noqa: E402

EDS = os.path.join(REPO, 'dmw', 'past-editions', 'editions')
CHG = os.path.join(REPO, 'dmw', 'past-editions', 'changes')


def run_days(before):
    """The edition dates before a date, newest first, back to where the history database ends."""
    hol = run_day.holidays(); d = dt.date.fromisoformat(before); out = []; end = hc.past_items.history.last()
    while (d := d - dt.timedelta(days=1)).isoformat() > end:
        if run_day.check(d, hol)[0] != 3:
            out.append(d.isoformat())
    return out


def finals_dir():
    p = os.environ.get('DMW_FINALS_DIR', '')
    f = os.path.expanduser('~/dmw-work/finals-dir.txt')
    if not p and os.path.exists(f):
        with open(f, encoding='utf-8-sig') as fh:
            p = fh.read().strip()
    return p if p and os.path.isdir(p) else ''


def decks(root, ed):
    """The EN and AR finals of an edition: <root>/<yyyy>/03. Submission/<mm. Mon>/<yyyymmdd>/ANB Daily Market Watch - EN.pptx"""
    out = []
    for lang in ('EN', 'AR'):
        hit = [p for p in glob.glob(os.path.join(glob.escape(root), ed[:4], '*', f'{ed[5:7]}.*', ed.replace('-', ''), f'ANB Daily Market Watch*{lang}*.pptx'))
               if not os.path.basename(p).startswith('~$')]
        if not hit:
            return None
        out.append(max(hit, key=os.path.getmtime))
    return out


def editions(ed):
    left, root = 0, finals_dir()
    for i, d in enumerate(run_days(ed)):
        f = os.path.join(EDS, f'{d}.csv'); have = os.path.exists(f)
        if have and i:
            continue
        pair = decks(root, d) if root else None
        if pair:
            r = subprocess.run([machine.PY, os.path.join(REPO, 'dmw', 'past-editions', 'add_final.py'), d, *pair], capture_output=True,
                               text=True, encoding='utf-8', errors='replace', env=machine.env())
            if r.returncode == 0:
                print(r.stdout.strip()); have = True
            else:
                print(f'ALERT the {d} final could not be read: {(r.stderr or r.stdout).strip()[-200:]}')
        if not have:
            left += 1
            why = 'no EN and AR final in the finals folder' if root else 'no finals folder is set on this laptop (~/dmw-work/finals-dir.txt)'
            print(f'ALERT the {d} edition is missing from the history: {why}. Its news can repeat today')
    return left


def changes(ed):
    """The team's changes to the run's own news, one file per edition. Items are paired by company and figures, or by words."""
    own = hc.past_items.run_editions()
    for d in run_days(ed):
        f = os.path.join(EDS, f'{d}.csv')
        if d not in own or not os.path.exists(f):
            continue
        news = lambda rows: [r for r in rows if r['section'] in ('Economic', 'Corporate')]
        with open(f, encoding='utf-8') as fh:
            team = news(list(csv.DictReader(fh)))
        mine = news(own[d]); rest = list(team); out = []
        for r in mine:
            m = next((t for t in rest if hc.same_story(r['text_en'], t['text_en'])), None)
            if m: rest.remove(m)
            else: out.append(('taken out', r))
        out += [('added', t) for t in rest]
        os.makedirs(CHG, exist_ok=True)
        with open(os.path.join(CHG, f'{d}.csv'), 'w', newline='', encoding='utf-8') as fh:
            w = csv.writer(fh, lineterminator='\r\n'); w.writerow(('change', 'section', 'company_code', 'source', 'text_en'))
            w.writerows((c, r['section'], r['company_code'], r['source'], r['text_en']) for c, r in out)
        print(f"{d}: the team kept {len(mine) - sum(c == 'taken out' for c, _ in out)} of the run's {len(mine)} news items, "
              f"took out {sum(c == 'taken out' for c, _ in out)}, added {len(rest)}")


def market(ed):
    """Sessions with no row, in any of the 24 Tadawul CSVs. Days after the newest TASI row are the catch-up's job."""
    hol = run_day.holidays(); left = 0
    src = open(os.path.join(REPO, 'dmw', 'build', 'catch_up.py'), encoding='utf-8').read()
    block = src[src.index('SECTORS = ['):src.index('NAMES =')]
    ns = {}; exec(block, ns)                                                # the one list of sector names
    dates = lambda n: {r['Date'] for r in csv.DictReader(open(os.path.join(REPO, 'dmw', 'data', 'market', n + '.csv'), encoding='utf-8')) if r['Close']}
    for p in sorted(glob.glob(os.path.join(REPO, 'dmw', 'data', 'market', '*.csv'))):       # one row a date, in date order
        with open(p, encoding='utf-8') as fh:
            ds = [r['Date'] for r in csv.DictReader(fh)]
        if ds != sorted(set(ds)):
            left += 1; print(f"ALERT {os.path.basename(p)[:-4]} has a date twice or out of order: {', '.join(sorted({x for x in ds if ds.count(x) > 1})) or 'order'}")
    end = max(dates('TASI')); d = dt.date.fromisoformat(ed); want = []
    while len(want) < 30:
        d -= dt.timedelta(days=1)
        if run_day.is_session(d, hol) and d.isoformat() <= end:
            want.append(d.isoformat())
    for n in ['TASI', 'Nomu'] + ns['SECTORS']:
        gap = sorted(set(want) - dates(n))
        if gap:
            left += 1; print(f"ALERT {n} has no row for {', '.join(gap)}: its change and average figures are not reliable until the days are added")
    return left


NO_SOURCE = {'Arab Light', 'Nymex', 'UST 10Y', 'SOFR', 'Fed Funds Upper', 'Fed Funds Lower', 'Term SOFR 3M', 'Term SOFR 6M', 'KSA 10Y'}  # never written (append_global.py)
WEEKEND = {c: (5, 6) for c in ('DFM', 'ADX', 'BSX', 'MASI')}                # regional markets that trade Monday to Friday


def day_before(ed):
    """Cells with no figure on the last day before the newest one this edition shows, in the other market CSVs."""
    d = dt.date.fromisoformat(ed); hol = run_day.holidays(); m = run_day.market_date(d, hol)
    g = d - dt.timedelta(days=1)
    while g.weekday() > 4: g -= dt.timedelta(days=1)
    pg = g - dt.timedelta(days=1)
    while pg.weekday() > 4: pg -= dt.timedelta(days=1)
    pm = run_day.market_date(m, hol); out = []
    for n, day in (('Global indices', pg), ('US rates', pg), ('Commodities', pg), ('KSA rates', pm), ('Regional indices', pm)):
        with open(os.path.join(REPO, 'dmw', 'data', 'market', n + '.csv'), encoding='utf-8') as fh:
            rd = csv.DictReader(fh); row = next((r for r in rd if r['Date'] == day.isoformat()), {})
        out += [f'{c} {day:%d/%m}' for c in rd.fieldnames[1:] if not row.get(c) and c not in NO_SOURCE and not (n == 'Regional indices' and day.weekday() in WEEKEND.get(c, (4, 5)))]
    if out:
        print(f"ALERT no figure for the day before: {', '.join(out)}. Their change on the day is TK or against an older close (a holiday is fine)")
    return len(out)


if __name__ == '__main__':
    machine.utf8_console()
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    n = editions(sys.argv[1]); changes(sys.argv[1]); n += market(sys.argv[1]) + day_before(sys.argv[1])
    print('history: no gaps' if not n else f'history: {n} gap(s) left, see the ALERT lines')
    sys.exit(1 if n else 0)
