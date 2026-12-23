"""Order and room for the news (TREE D1, D2, H3). Reads dmw/news/<edition>/items.csv, writes picks.csv:
Economic (2, D1), then Corporate in D2 order, each with its slide (1 or 2); items that do not fit go to the
Left out list, reason "no room" (H3.3). Economic items after the top two stay Economic, in D1 order, with slide
"draft": they go in the drafts (ANB Rough Draft tab, DMW Write Up) and never in the deck or Corporate (Saad, 17 Dec 2026).
D2 within a group: covered companies first (dmw/data/coverage.csv), then largest SAR value first, then
items with no value, newest first. Market cap is not used
(Saad, 14 Dec 2026: the value / market cap rule was added in error; TREE D2 has the history counts).
Room (H3): characters that fit, measured on the history finals (most Corporate text that fitted with the day's
calendar rows; see ROOM below). An estimate: the final check list says when the last item is within 10% of it.
Usage: python3 dmw/news/rank.py <edition date> <market date>"""
import csv, os, sys

ED, M = sys.argv[1], sys.argv[2]
# TREE C9 writing gate (Saad, 17 Dec 2026, mandatory): nothing is ranked, and so nothing reaches a deck, until every
# drafted item passes. dmw_run.py stops the run, rewrites and runs the gate again until it does.
sys.path.insert(0, 'dmw/news'); import writing_gate                         # noqa: E402
_ok, _lines = writing_gate.gate(ED)
if not _ok and os.path.exists(f'dmw/news/{ED}/items.csv'):
    open(f'dmw/news/{ED}/writing-gate.txt', 'w', encoding='utf-8').write('\n'.join(_lines) + '\n')
    print('ALERT writing gate failed: ' + _lines[-1] + f'; see dmw/news/{ED}/writing-gate.txt. Nothing ranked.')
    sys.exit(3)
D = f'dmw/news/{ED}'
os.makedirs(D, exist_ok=True)
items = [r for r in csv.DictReader(open(f'{D}/items.csv', encoding='utf-8'))] if os.path.exists(f'{D}/items.csv') else []
f = lambda x: float(x) if x not in (None, '') else None
# Court news, CMA rules, regulator actions in Corporate, foreign flows first: decided in code (type_check.py; Atif, 22 Dec 2026)
import type_check                                                          # noqa: E402
for _l in type_check.apply(items, type_check.changes(ED)):
    print(_l)


import first_out                                                            # noqa: E402
FIRST, _notes = first_out.times(items)
for _l in _notes: print(_l)


def ts(r):
    """Publish time as minutes for 'newest first'; a date with no time counts as that day's 00:00 (B1 date-only rule).
    A reprinted story: the time its first copy came out (B3.4)."""
    if r.get('id') in FIRST: return FIRST[r['id']][0]
    import datetime as dt
    p = (r.get('published_pkt') or '').strip()
    try:
        return dt.datetime.strptime(p if len(p) > 10 else p + ' 00:00', '%Y-%m-%d %H:%M').timestamp() / 60
    except ValueError:
        return 0

# ROOM, from the history DB (approved by Saad 13 Dec 2026, audit T-02; rechecked on 106 finals, 15 Jul-10 Dec 2026, same peaks): slide 2 Corporate held up to 5,334 characters with
# 4 calendar rows and 4,652 with 10, about 115 characters per calendar row; slide 1 Corporate up to 1,304.
CAL = 0
sys.path.insert(0, 'dmw/lib'); import calendars
if calendars.files(f'dmw/extracts/{M}'):
    c = calendars.load(f'dmw/extracts/{M}', lambda m: None); CAL = len(c['event']) + len(c['economic'])
RES = 0
if os.path.exists(f'{D}/results.csv'):
    RES = sum(r['status'] == 'in' for r in csv.DictReader(open(f'{D}/results.csv', encoding='utf-8')))
# Results day (Saad's design 25 Nov 2026): the Results table takes slide 1's Corporate space (ROOM1 = 0); up to 13 rows fit
# on slide 1 (dmw/output/insert_results.py), the rest go to the top of slide 2, about 160 characters of room each.
ROOM1, ROOM2 = (0, 5400 - 115 * CAL - 160 * (max(0, RES - 13) + 1 if RES > 13 else 0)) if RES else (1300, 5400 - 115 * CAL)

for i, r in enumerate(items):
    r['_n'] = i   # items.csv row order = source page order, top first (D1.3 / D2 tiebreak, Saad 11 Dec 2026)
APPROVED = ('Tadawul', 'Argaam', 'Zawya', 'Arab News')     # B2, same list as sweep.py (Saad 12 Dec 2026: SPA, GASTAT, SAMA out)
bad = [r for r in items if r['triage'] == 'in' and r.get('source') not in APPROVED]
for r in bad:
    print(f"ALERT news item {r.get('id')} from {r.get('source')!r} dropped: not an approved source (B2)")
run = [r for r in items if r['triage'] == 'in' and r.get('source') in APPROVED]
eco = sorted([r for r in run if r['section'] == 'Economic'], key=lambda r: (int(r['topic'] or 9), -ts(r), r['_n']))   # D1
corp = [r for r in run if r['section'] == 'Corporate']   # extra Economic items stay Economic (draft only), not Corporate


def coverage():
    """Codes (and Bloomberg tickers) of Saad's coverage list, dmw/data/coverage.csv (trading names) via
    dmw/data/companies.csv Short Name - English."""
    names = {x['symbol'].strip().upper() for x in csv.DictReader(open('dmw/data/coverage.csv', encoding='utf-8'))}
    out = set()
    for x in csv.DictReader(open('dmw/data/companies.csv', encoding='utf-8')):
        if x['Short Name - English'].strip().upper() in names:
            out |= {x['Code'].strip(), x['Bloomberg Ticker'].strip(), x['Bloomberg Ticker'].replace(' AB', '').strip()}
    return out


COV = coverage()


def key(r):
    g = int(r['group'] or 6)
    cov = 0 if (r.get('company_code') or '').strip() in COV else 1   # D2: covered companies first within the group
    v = f(r['value_sar'])
    if v is not None:
        return (g, cov, 0, -v, r['_n'])   # then largest SAR value first (not value / market cap; Saad, 14 Dec 2026)
    return (g, cov, 1, -ts(r), r['_n'])   # then no value: newest first


corp.sort(key=key)
# History check (B5, C8): every item, best-ranked first, against the past editions; the ones that fail go to Left out
sys.path.insert(0, 'dmw/news'); import history_check                        # noqa: E402
failed, alerts = history_check.run(eco + corp, ED)
eco = [r for r in eco if r['id'] not in failed]                             # a failed top-two item: the next candidate moves up
# the top two run in the final (slide 1); the rest are draft only (D1.4, Saad 17 Dec 2026)
picks = [dict(r, slot=f'Economic {i + 1}', slide='1' if i < 2 else 'draft',
              rank_note=f"D1 topic {r['topic']}" + ('' if i < 2 else '; draft only, not in the final')) for i, r in enumerate(eco)]
corp = [r for r in corp if r['id'] not in failed]
checked = [dict(r, triage='left out', reason=failed[r['id']]) for r in run if r['id'] in failed]
for a_ in alerts:
    print(a_)
# H3: fill slide 1, then slide 2, in D2 order. Once an item moves to slide 2, no later item goes back to slide 1; once an
# item does not fit slide 2, it and every lower-ranked item go to Left out (H3.3: the lowest-ranked go). Audit B-12.
used1 = used2 = 0
left, on2, full = [], False, False
for r in corp:
    n = len(r['text_en'])
    if not on2 and used1 + n <= ROOM1:
        used1 += n; s = '1'
    elif not full and used2 + n <= ROOM2:
        on2 = True; used2 += n; s = '2'
    else:
        full = True; left.append(dict(r, triage='left out', reason='no room')); continue
    k = sum(1 for x in picks if x['slot'].startswith('Corporate')) + 1
    picks.append(dict(r, slot=f'Corporate {k}', slide=s, rank_note=f"D2 group {r['group']}"))
cols = ['slot', 'slide', 'rank_note', 'id', 'section', 'group', 'topic', 'value_sar', 'company_code', 'source', 'text_en', 'text_ar']
with open(f'{D}/picks.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, cols, extrasaction='ignore', lineterminator='\r\n'); w.writeheader(); w.writerows(picks)
with open(f'{D}/left-out.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, ['id', 'source', 'title', 'reason'], extrasaction='ignore', lineterminator='\r\n'); w.writeheader()
    w.writerows([r for r in items if r['triage'] != 'in'] + checked + left)
for r in checked:
    print(f"history check: {r['id']} left out, {r['reason']}: {r['title'][:80]}")
for a_ in type_check.week_alert(ED, picks, history_check.history(ED)):
    print(a_)
near = used2 > 0.9 * ROOM2
print(f"Economic {len(picks) - len(corp) + len(left) if False else min(2, len(eco))}, Corporate {len(corp) - len(left)} "
      f"(slide 1 {used1}/{ROOM1} chars, slide 2 {used2}/{ROOM2}), no room {len(left)}"
      + ('; room estimate within 10%: check slide 2 fit' if near else ''))
if len(eco) < 2:
    print(f'Economic has {len(eco)} candidate(s): run only what exists (D1.1)')
