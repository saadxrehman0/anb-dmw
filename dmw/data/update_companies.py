"""Company list update, every Sunday run (TREE E1.4, K7; Atif, 22 Dec 2026: "create a code to self update new
listings/renames/add/removes on every Sunday run"). Source: Tadawul's TASI and Nomu index pages (Key Constituents) and the
Detailed Daily reports of both markets, EN and AR, read in Claude in Chrome by dmw/readers/tadawul_js/company_list_1.js and _2.js
(stage prompt dmw/ops/prompts/company_list.md). The page gives a short mark per company, so only the companies that
changed are copied, and one check value per block of codes (first two digits): after the update every block must give the
page's own check value, else nothing is written.
  python3 dmw/data/update_companies.py <market date> check <status.json>    which companies to read ("CODES [...]" or "NO CHANGE")
  python3 dmw/data/update_companies.py <market date> apply <rows.json>      update companies.csv, log in companies_history.csv (the run does this)
  python3 dmw/data/update_companies.py due <edition date>                   "yes" on a Sunday, or when the last update is over 7 days old
What changes:
  - a new code is added (its Bloomberg ticker is blank until the team's Bloomberg list has it: ALERT);
  - a changed name, trading name, sector or market is updated to Tadawul's exact spelling and logged;
  - a code missing from the pages is logged the first time and marked "Delisted" when a later weekly read misses it too. The row
    stays: past editions name the company. "Delisted" is neither Main nor Nomu, so nothing new uses it.
Safety: a page that did not load, a report not dated the market date, a list much shorter than ours, or more than 20 changes
stops with nothing written. Bloomberg tickers and ISINs are never touched here."""
import csv, datetime as dt, io, json, os, re, sys

CO, HI, COV = 'dmw/data/companies.csv', 'dmw/data/companies_history.csv', 'dmw/data/coverage.csv'
F = ('code', 'market', 'name_en', 'short_en', 'name_ar', 'short_ar', 'sector_en', 'sector_ar')
COL = ('Code', 'Market Type', 'Long Name - English', 'Short Name - English', 'Long Name - Arabic', 'Short Name - Arabic',
       'Sector Name - English', 'Sector Name - Arabic')
CHECKED = 'Saudi Exchange Last Check'
GONE = 'not on the Tadawul pages'
LIMIT = 20


def norm(s):
    return re.sub(r'\s+', ' ', re.sub('[\u200e\u200f\u00a0]', ' ', s or '')).strip()


def clean(s):
    """Tadawul's name as printed (Atif, 22 Dec 2026), without the "*" flag after some trading names and
    with a Persian kaf or yeh typed as the Arabic letter (history.problems() refuses Persian letters in the decks). Same as CLEAN in company_list_2.js."""
    return re.sub(r'\s*\*+$', '', norm(s)).replace('\u06a9', '\u0643').replace('\u06cc', '\u064a')


def fnv(s):
    h = 0x811c9dc5
    for b in s.encode('utf-8'):
        h = ((h ^ b) * 0x01000193) & 0xffffffff
    return f'{h:08x}'


def read(path):
    with open(path, encoding='utf-8', newline='') as f:
        rd = csv.DictReader(f); rows = list(rd)
        return rows, rd.fieldnames


def blocks(rows, skip=()):
    out = {}
    for r in sorted(rows, key=lambda r: r['Code']):
        if r['Market Type'] != 'Delisted' and r['Code'] not in skip:
            out.setdefault(r['Code'][:2], []).append('|'.join(clean(r[c]) for c in COL))
    return {k: fnv('\n'.join(v)) for k, v in out.items()}


def marks(rows):
    return {r['Code']: fnv('|'.join(clean(r[c]) for c in COL))[-3:] for r in rows if r['Market Type'] != 'Delisted'}


def page_marks(st):
    return dict(x.split(':') for x in st['marks'].split())


def stop(msg):
    print(f'ALERT company list not updated: {msg}'); sys.exit(1)


def sound(st, market, rows):
    """The page read is whole and of the day, else stop."""
    if st.get('err'):
        stop('not read: ' + '; '.join(f'{k} ({v})' for k, v in st['err'].items()))
    n = st['n']
    for m in ('Main', 'Nomu'):
        have = sum(r['Market Type'] == m for r in rows)
        got = [n.get(f'{p}_{m}_{l}', 0) for p in ('index', 'report') for l in ('en', 'ar')]
        if min(got) < 0.95 * have:
            stop(f'{m}: the pages list {got} companies, ours has {have}; a page is likely incomplete')
    late = {d for d in st['date'].values() if d != market.replace('-', '/')}
    if late:
        stop(f'the daily reports are dated {sorted(late)}, not {market}')


def due(edition, rows):
    d = dt.date.fromisoformat(edition); last = max(r[CHECKED] for r in rows)
    return d.weekday() == 6 or (d - dt.date.fromisoformat(last)).days > 7


def update(rows, head, st, market):
    """(rows, log) after the update. st = the page's rows and check values."""
    st.setdefault('rows', [])                                                # nothing to copy: only removals, or no change
    if st['rows'] and fnv(json.dumps(st['rows'], ensure_ascii=False, separators=(',', ':'))) != st['hash']:
        stop('the copied rows differ from the page; copy them again')
    hist = read(HI)[0] if os.path.exists(HI) else []
    by, log, seen = {r['Code']: r for r in rows}, [], set()
    src = f'Tadawul index pages and Detailed Daily reports, {market}'
    listed = set(page_marks(st))
    for v in st['rows']:
        x = dict(zip(F, map(clean, v)))
        seen.add(x['code']); r = by.get(x['code'])
        if r is None:
            r = {h: '' for h in head}; r.update({c: x[k] for k, c in zip(F, COL)}, Reuters=x['code'] + '.SE'); rows.append(r); by[x['code']] = r
            log.append((market, x['code'], 'New listing', '', f"{x['name_en']} ({x['market']})", src))
            old = next((o for o in rows if o is not r and norm(o[COL[2]]) == x['name_en']), None)
            print(f"ALERT new listing {x['code']} {x['name_en']} ({x['market']}): Bloomberg ticker needed from the team"
                  + (f"; it was {old['Code']} ({old['Bloomberg Ticker']}) before" if old else ''))
            continue
        for k, c in list(zip(F, COL))[1:]:
            if x[k] and x[k] != norm(r[c]):
                if k == 'name_en' and x[k].lower()[:4] != r[c].lower()[:4]:
                    print(f"ALERT {x['code']} {r[c]} is now {x[k]}: check its Bloomberg ticker ({r['Bloomberg Ticker']}) with the team")
                log.append((market, x['code'], c, r[c], x[k], src)); r[c] = x[k]
    absent = set()
    for r in rows:
        if r['Market Type'] == 'Delisted' or r['Code'] in listed:
            continue
        absent.add(r['Code'])
        before = [h['Date'] for h in hist if h['Code'] == r['Code'] and h['New Value'] == GONE]
        back = [h['Date'] for h in hist if h['Code'] == r['Code'] and h['Field'] == 'Status' and h['New Value'] == 'listed again']
        before = [d for d in before if d > max(back, default='')]
        if not before:
            log.append((market, r['Code'], 'Status', 'listed', GONE, src))
            print(f"ALERT {r['Code']} {r[COL[2]]} is not on the Tadawul pages: marked Delisted if the next weekly read misses it too")
        elif min(before) < market:
            log.append((market, r['Code'], 'Market Type', r['Market Type'], 'Delisted', src)); r['Market Type'] = 'Delisted'
            print(f"ALERT {r['Code']} {r[COL[2]]} removed from the active list (missing since {min(before)})")
    gone_before = {h['Code']: h['New Value'] for h in hist if h['Field'] == 'Status'}
    log += [(market, c, 'Status', GONE, 'listed again', src) for c in sorted(listed) if gone_before.get(c) == GONE]
    count = len({x[2:5] if x[2].startswith('Sector') else x for x in log})     # one sector spelled differently is one change, not 68
    if count > LIMIT:
        for x in log: print('  ' + ' | '.join(x))
        stop(f'{count} changes in one week is over the limit of {LIMIT}; check the pages')
    got = blocks(rows, absent)
    bad = sorted(k for k in set(got) | set(st['check']) if got.get(k) != st['check'].get(k))
    if bad:
        stop(f'after the update the blocks {bad} still differ from the pages: run the check again')
    return rows, log


def save(rows, head, log, market):
    for r in rows:
        if r['Market Type'] != 'Delisted' and not any(x[1] == r['Code'] and x[4] == GONE for x in log):
            r[CHECKED] = market
    if os.path.exists(COV):                                                  # the coverage list names companies by trading name
        cov, chead = read(COV); new = {x[3].lower(): x[4] for x in log if x[2] == COL[3] and x[3]}
        hit = [c for c in cov if c['symbol'].lower() in new]
        for c in hit:
            print(f"coverage list: {c['symbol']} is now {new[c['symbol'].lower()]}"); c['symbol'] = new[c['symbol'].lower()]
        if hit:
            with open(COV, 'w', newline='', encoding='utf-8') as f:
                w = csv.DictWriter(f, chead, lineterminator='\n'); w.writeheader(); w.writerows(cov)
    rows.sort(key=lambda r: r['Code'])
    b = io.StringIO(); w = csv.DictWriter(b, head, lineterminator='\n'); w.writeheader(); w.writerows(rows)
    with open(CO + '.tmp', 'w', newline='', encoding='utf-8') as f:
        f.write(b.getvalue())
    os.replace(CO + '.tmp', CO)                                             # whole file or nothing (finding B-01)
    with open(HI, 'a', newline='', encoding='utf-8') as f:
        csv.writer(f, lineterminator='\n').writerows(log)


def main(a):
    rows, head = read(CO)
    if a[0] == 'due':
        print('yes' if due(a[1], rows) else 'no'); return
    market, what, path = a
    st = json.load(open(path, encoding='utf-8')); sound(st, market, rows)
    if what == 'check':
        mine, page = marks(rows), page_marks(st)
        if blocks(rows) != st['check']:
            b, diff = blocks(rows), {c for c in page if mine.get(c) != page[c]}
            for k in st['check']:                                            # two texts can share a short mark: then read the whole block
                if b.get(k) != st['check'][k] and not any(c[:2] == k for c in diff | (set(mine) - set(page))):
                    diff |= {c for c in page if c[:2] == k}
            print('CODES ' + json.dumps(sorted(diff))); return
        print(f"NO CHANGE: {sum(r['Market Type'] != 'Delisted' for r in rows)} companies checked"); return
    rows, log = update(rows, head, st, market); save(rows, head, log, market)
    for x in log: print('  ' + ' | '.join(x[:5]))
    print(f"company list updated: {len(log)} changes, {sum(r['Market Type'] != 'Delisted' for r in rows)} companies")


if __name__ == '__main__':
    main(sys.argv[1:])
