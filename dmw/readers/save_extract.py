"""The one way a page read is saved (TREE R3.5, Saad 10 Dec 2026 9:29 PM PKT: Claude reads each page in Claude in
Chrome on the run machine, TREE R3; the built-in browser only for hand work; this script writes every extract in the same form, so nothing is hand-typed into a CSV or a deck).
Input: the values Claude read, as JSON on stdin (an object or a list of rows), exactly as printed on the page.
Output: dmw/extracts/<market date>/<name>.json =
  {"source": <site and page name>, "page": <URL>, "time_read": <YYYY-MM-DD HH:MM PKT>, "machine": <where read>,
   "rows": <the input>}
archive.py turns it into archive.csv rows; the readers and append scripts read "rows".
An existing extract is never overwritten: a second read of the same page gets a new name (-2, -3 ...).
Usage: echo '<json>' | python3 dmw/readers/save_extract.py <market date> <name> --source "..." --page URL [--time "..."] [--machine Mac]"""
import argparse, datetime as dt, json, os, sys

ap = argparse.ArgumentParser()
ap.add_argument('market'); ap.add_argument('name')
ap.add_argument('--source', required=True); ap.add_argument('--page', required=True)
ap.add_argument('--time'); ap.add_argument('--machine', default='')
a = ap.parse_args()
dt.date.fromisoformat(a.market)
rows = json.load(sys.stdin)
if not rows:
    sys.exit('nothing read: no extract written (the slot stays TK)')
t = a.time or (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=5)).strftime('%Y-%m-%d %H:%M PKT')
d = f'dmw/extracts/{a.market}'; os.makedirs(d, exist_ok=True)
base = a.name[:-5] if a.name.endswith('.json') else a.name
p, n = f'{d}/{base}.json', 1
while os.path.exists(p):
    n += 1; p = f'{d}/{base}-{n}.json'
json.dump({'source': a.source, 'page': a.page, 'time_read': t, 'machine': a.machine, 'rows': rows},
          open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f'saved {p} ({len(rows)} rows, read {t})')
