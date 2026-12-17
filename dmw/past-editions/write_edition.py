"""The run's own copy of an edition's news (TREE K3.4, B5; audit B-06, 13 Dec 2026). Called by the run's push step
after the finals: writes <out dir>/edition.csv from dmw/news/<edition>/picks.csv (Economic and Corporate items as
placed) and results.csv (rows "in"), in the same columns as dmw/past-editions/editions/*.csv. The push step puts it on the
dmw-runs branch as runs/<edition>/edition.csv; dmw/past-editions/past_items.py reads it from there for the B5 repeat test.
Usage: python3 dmw/past-editions/write_edition.py <edition date> <out dir>"""
import csv, os, sys

ED, OUT = sys.argv[1], sys.argv[2]
D = f'dmw/news/{ED}'
rows = []
if os.path.exists(f'{D}/picks.csv'):
    n = {}
    for r in csv.DictReader(open(f'{D}/picks.csv', encoding='utf-8')):
        if r.get('slide') == 'draft':                  # extra Economic items were in the drafts only, not the final (D1.4)
            continue
        sec ='Economic' if r['slot'].startswith('Economic') else 'Corporate'
        n[sec] = n.get(sec, 0) + 1
        rows.append((sec, n[sec], r.get('company_code', ''), r.get('type_code', ''), r.get('source', ''), r['text_en'], r.get('text_ar', '')))
if os.path.exists(f'{D}/results.csv'):
    for r in csv.DictReader(open(f'{D}/results.csv', encoding='utf-8')):
        if r['status'] == 'in':
            rows.append(('Results', int(r['order']), r['code'], 'results', 'Tadawul',
                         f"{r['code']} {r['period']} net profit SAR {r['current_mn']} mn vs SAR {r['prior_mn']} mn", ''))
os.makedirs(OUT, exist_ok=True)
with open(f'{OUT}/edition.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f, lineterminator='\r\n')
    w.writerow(('section', 'position', 'company_code', 'type', 'source', 'text_en', 'text_ar'))
    w.writerows(rows)
print(f'{OUT}/edition.csv: {len(rows)} items')
