"""Saves the Argaam feeds read (dmw/readers/argaam_js/feeds.js) as dmw/extracts/<market date>/news-argaam-rss.json, in the
row shape of dmw/news/sweep.py. A second read gets a new name (-2, -3 ...).
Times (checked 15 Dec 2026): the feeds label their times GMT but "Latest news" is stamped in Riyadh time and "Disclosures"
one hour ahead of that. Both are saved in Riyadh time. The read proves it each time: items in both feeds must be 60 minutes
apart, and none may lie in the future. If not, the rows are saved with the date only, and an ALERT says so.
The copy must match the page's hash, so a retyped value is refused.
Usage: python3 dmw/readers/argaam_save.py <market date> <raw.json> [--now "YYYY-MM-DD HH:MM"]  (PKT, for tests)"""
import argparse, datetime as dt, json, os, sys

ap = argparse.ArgumentParser(); ap.add_argument('market'); ap.add_argument('raw'); ap.add_argument('--now'); a = ap.parse_args()
sys.stdout.reconfigure(encoding='utf-8')
P = lambda s: dt.datetime.strptime(s, '%Y-%m-%d %H:%M')
now = P(a.now) if a.now else (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=5)).replace(tzinfo=None)
raw = json.loads(open(a.raw, encoding='utf-8-sig').read().strip()); d = raw['data']
h = 0x811c9dc5
for b in json.dumps(d, ensure_ascii=False, separators=(',', ':')).encode('utf-8'):
    h = ((h ^ b) * 0x01000193) & 0xffffffff
if h != raw['hash']:
    sys.exit(f"copy differs from the page (hash {h}, page {raw['hash']}): copy the page text again, nothing saved")
for feed, why in raw['err'].items():
    print(f'ALERT Argaam feed "{feed}" would not open ({why}); its items come from the page list only')
ok = all(m == 60 for m in d['shared_minutes'])
off = {'main': 0, 'disclosures': 60}
when = lambda r: P(r['stamped']) - dt.timedelta(minutes=off[r['feed']])
late = [r for r in d['rows'] if r['stamped'] and when(r) + dt.timedelta(hours=2) > now + dt.timedelta(minutes=5)]
sure = ok and not late
if not sure:
    print('ALERT Argaam feed times changed (' + (f"items in both feeds are {d['shared_minutes']} minutes apart, not 60" if not ok else f"{late[0]['id']} is stamped in the future")
          + '): saved with the date only')
rows, seen = [], set()
for r in sorted(d['rows'], key=lambda r: r['feed'] != 'main'):                # in both feeds: the "Latest news" copy
    if r['id'] in seen:
        continue
    seen.add(r['id']); known = bool(r['stamped'])
    timed = known and sure and (r['feed'] == 'main' or bool(d['shared_minutes']))   # the hour is proven only by a shared item
    rows.append({'source': 'Argaam', 'title': r['title'], 'url': f"https://www.argaam.com/en/article/articledetail/id/{r['id']}",
                 'page_date': when(r).strftime('%Y-%m-%d') if known else '', 'page_time': when(r).strftime('%H:%M') if timed else '',
                 'tz': 'Riyadh', 'locked': False, 'company_code': '', 'text': r['text']})
if not rows:
    print('Argaam feeds: no items since the time asked for, nothing to save'); sys.exit(0)
o = f'dmw/extracts/{a.market}'; os.makedirs(o, exist_ok=True); p, n = f'{o}/news-argaam-rss.json', 1
while os.path.exists(p):
    n += 1; p = f'{o}/news-argaam-rss-{n}.json'
json.dump({'source': 'Argaam RSS: Latest news, Disclosures', 'page': 'https://www.argaam.com/en/rss', 'time_read': now.strftime('%Y-%m-%d %H:%M PKT'),
           'machine': 'run machine', 'rows': rows}, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f"saved {p} ({len(rows)} items, {sum(bool(r['page_time']) for r in rows)} with a time)")
