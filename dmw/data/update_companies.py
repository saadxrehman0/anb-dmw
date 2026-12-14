"""Daily company master update (TREE E1.4, K7; Saad, 9 and 10 Dec 2026) from Tadawul's Indices Performance page,
Key Constituents table, saved by the run as dmw/extracts/<market date>/key-constituents-extract.json:
  {"source": "<page, time read>", "rows": [{"code": "2222", "name_en": "...", "sector_en": "...",
                                           "name_ar": "...", "sector_ar": "..."}, ...]}   (Arabic: locale=ar, same day)
Rules (Saad, 9 Dec 2026): a new code is added; a changed name or sector is updated and logged in
companies_history.csv; a Main Market code no longer listed is logged as "not in Key Constituents" (never deleted).
Safety: more than 20 changes in one day stops with nothing written (the page or the extract is likely wrong);
message Saad. Tickers are never touched here (monthly Bloomberg list, R1).
Usage: python3 dmw/data/update_companies.py <market date YYYY-MM-DD> [--dry]"""
import csv, json, sys

import os
M = sys.argv[1]; dry = '--dry' in sys.argv
SRC = f'dmw/extracts/{M}/key-constituents-extract.json'
if not os.path.exists(SRC):   # the fast Tadawul read (tadawul_js) does not pull this table yet: say so, change nothing
    print(f'ALERT company list not updated: {SRC} was not saved (new listings and renames since the last update are missing)')
    sys.exit(0)
X = json.load(open(SRC, encoding='utf-8'))
CO, HI = 'dmw/data/companies.csv', 'dmw/data/companies_history.csv'
rows = list(csv.DictReader(open(CO, encoding='utf-8')))
head = list(rows[0].keys())
by = {r['Code']: r for r in rows}
FIELDS = (('name_en', 'Long Name - English'), ('sector_en', 'Sector Name - English'),
          ('name_ar', 'Long Name - Arabic'), ('sector_ar', 'Sector Name - Arabic'))
src = f"Key Constituents {M}: {X.get('source', '')}"
log, seen = [], set()
for x in X['rows']:
    code = str(x['code']).strip(); seen.add(code)
    r = by.get(code)
    if r is None:
        r = {h: '' for h in head}; r.update({'Code': code, 'Market Type': 'Main'})
        for k, h in FIELDS:
            r[h] = x.get(k, '') or ''
        rows.append(r); by[code] = r
        log.append((M, code, 'New listing', '', r['Long Name - English'], src)); continue
    for k, h in FIELDS:
        v = (x.get(k) or '').strip()
        if v and v != r[h].strip():
            log.append((M, code, h, r[h], v, src)); r[h] = v
    r['Saudi Exchange Last Check'] = M
for r in rows:
    if r['Market Type'] == 'Main' and r['Code'] not in seen and X['rows']:
        log.append((M, r['Code'], 'Status', 'listed', 'not in Key Constituents (check: delisted?)', src))
for l in log:
    print('  ' + ' | '.join(l))
if len(log) > 20:
    sys.exit(f'STOP: {len(log)} changes in one day, nothing written. Check the extract and message Saad.')
if not dry:
    rows.sort(key=lambda r: r['Code'])
    with open(CO, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, head, lineterminator='\n')   # the file's own line endings (LF)
        w.writeheader(); w.writerows(rows)
    with open(HI, 'a', newline='', encoding='utf-8') as f:
        csv.writer(f, lineterminator='\r\n').writerows(log)
print(f"{'DRY RUN: ' if dry else ''}{len(log)} changes; {len(X['rows'])} codes on the page")
