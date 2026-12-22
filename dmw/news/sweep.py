"""One news sweep (TREE B1, B2, B3.1 locked items, B5 input). Claude reads each source page in Claude in Chrome on the run machine (TREE R3) and
saves what it read with dmw/readers/save_extract.py as dmw/extracts/<market date>/news-<source>*.json, rows:
  {"source": "Tadawul|Argaam|Zawya|Arab News", "title": "...", "url": "...",
   "page_date": "YYYY-MM-DD" or "", "page_time": "HH:MM" or "", "tz": "Riyadh|PKT|UTC",
   "locked": false, "company_code": "2222" or "", "text": "<the item as published>"}
This script applies the mechanical rules only and writes dmw/news/<edition date>/candidates.csv (status in or
left out, with the TREE reason). Judgment stays with Claude: same event on two sources (B3), repeat test against
dmw/past-editions/past_items.py (B5), triage (C) and ranking (D).
The sweep's start time is logged in dmw/past-editions/sweeps.csv (edition, start PKT, last yes/no); the next edition's
window starts at this edition's last sweep (B1, A2b).
Usage: python3 dmw/news/sweep.py <edition date> <market date> "<sweep start YYYY-MM-DD HH:MM PKT>" [--last]
       [--window-start "YYYY-MM-DD HH:MM"]  (only when sweeps.csv has no last sweep: B1 says 10:00 PKT on the
       previous run day)"""
import argparse, csv, datetime as dt, glob, json, os, sys

ap = argparse.ArgumentParser()
ap.add_argument('edition'); ap.add_argument('market'); ap.add_argument('start')
ap.add_argument('--last', action='store_true'); ap.add_argument('--window-start')
a = ap.parse_args()
P = lambda s: dt.datetime.strptime(s.replace(' PKT', ''), '%Y-%m-%d %H:%M')
start = P(a.start)
SW = 'dmw/past-editions/sweeps.csv'
past = list(csv.DictReader(open(SW, encoding='utf-8'))) if os.path.exists(SW) else []
lasts = [P(r['start_pkt']) for r in past if r['last'] == 'yes' and r['edition'] < a.edition]
if lasts:
    w0 = max(lasts)
elif a.window_start:
    w0 = P(a.window_start)
else:
    sys.exit('no saved last sweep: pass --window-start "<previous run day> 10:00" (TREE B1)')
OK = ('Tadawul', 'Argaam', 'Zawya', 'Arab News')                      # B2
ORDER = {s: i for i, s in enumerate(OK)}
out = []
for f in sorted(glob.glob(f'dmw/extracts/{a.market}/news-*.json')):
    for r in json.load(open(f, encoding='utf-8'))['rows']:
        if 'source' not in r:      # a detail read (article or filing page), not a list row
            continue
        why = ''
        if r['source'] not in OK:
            why = f"source {r['source']} not approved (B2)"
        elif r.get('locked'):
            why = 'locked'                                                                            # B3
        elif not r.get('page_date'):
            why = 'no date on page'                                                                   # B1.1
        elif r.get('page_time'):
            tz = 'UTC' if r['source'] == 'Zawya' else r.get('tz', 'Riyadh')     # Zawya: UTC from its page source (Saad, 13 Dec 2026)
            t = P(f"{r['page_date']} {r['page_time']}") + dt.timedelta(hours={'Riyadh': 2, 'UTC': 5}.get(tz, 0))
            if not (w0 <= t <= start):
                why = f"dated {r['page_date'][8:10]}/{r['page_date'][5:7]}, outside the window"      # B1.3
        else:   # date but no time: in if on or after the previous edition's date (Saad 12 Dec); the B5 test is Claude's
            d = dt.date.fromisoformat(r['page_date'])
            if not (w0.date() <= d <= start.date()):
                why = f"dated {r['page_date'][8:10]}/{r['page_date'][5:7]}, outside the window"
        out.append({'status': 'left out' if why else 'in', 'reason': why, 'order': ORDER.get(r['source'], 99),
                    'file': os.path.basename(f), **{k: r.get(k, '') for k in ('source', 'company_code', 'page_date', 'page_time', 'tz', 'title', 'url', 'text')}})
# The same item read again in a later sweep (a refreshed extract, -2, -3 ...) is listed once, from its first read
# (audit B-17). Same item = same source and URL, or same source and title when there is no URL.
# A read that has the time replaces one that has only the date (the Argaam feeds against its page list), so B1 tests the time.
_seen, _out = {}, []
for r in out:
    k = (r['source'], r['url'] or r['title'])
    if k not in _seen:
        _seen[k] = len(_out); _out.append(r)
        continue
    o = _out[_seen[k]]; keep = r if r['page_time'] and not o['page_time'] else o
    keep = {**keep, 'company_code': o['company_code'] or r['company_code'], 'text': keep['text'] or o['text'] or r['text']}
    if 'locked' in (o['reason'], r['reason']):                               # locked on either read stays locked
        keep.update(status='left out', reason='locked')
    _out[_seen[k]] = keep
out = _out
out.sort(key=lambda r: (r['status'] != 'in', r['order'], r['page_date'], r['page_time']))
d = f'dmw/news/{a.edition}'; os.makedirs(d, exist_ok=True)
cols = ['status', 'reason', 'source', 'company_code', 'page_date', 'page_time', 'tz', 'title', 'url', 'text', 'file']
with open(f'{d}/candidates.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, cols, extrasaction='ignore', lineterminator='\r\n'); w.writeheader(); w.writerows(out)
new = not os.path.exists(SW)
with open(SW, 'a', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\r\n')
    if new: w.writerow(('edition', 'start_pkt', 'last'))
    w.writerow((a.edition, start.strftime('%Y-%m-%d %H:%M'), 'yes' if a.last else 'no'))
n = sum(r['status'] == 'in' for r in out)
print(f'window {w0:%Y-%m-%d %H:%M} to {start:%Y-%m-%d %H:%M} PKT: {n} in, {len(out) - n} left out -> {d}/candidates.csv')
