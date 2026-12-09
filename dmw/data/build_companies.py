"""One-time seed of the company master from Mapping.xlsx (sheet 'mapping').
Writes dmw/data/companies.csv (UTF-8, one row per listed code, sorted by Code) and an empty
dmw/data/companies_history.csv for dated changes (name, sector, ticker, listing, delisting).
Preferred Name columns are not carried (Saad, 9 Dec 2026). Re-running overwrites companies.csv."""
import csv, datetime as dt, openpyxl, os
SRC = 'dmw/lessons/old-files/data/Mapping.xlsx'
ws = openpyxl.load_workbook(SRC, read_only=True)['mapping']
rows = list(ws.iter_rows(values_only=True))
head = [h for h in rows[0][1:]]                      # drop running "No"
assert 'Preferred' not in ' '.join(map(str, head))
out = []
for r in rows[1:]:
    if r[1] is None: continue
    r = list(r[1:])
    r = [v.date().isoformat() if isinstance(v, dt.datetime) else ('' if v is None else str(v).strip()) for v in r]
    out.append(r)
out.sort(key=lambda r: int(r[0]))
codes = [r[0] for r in out]; assert len(codes) == len(set(codes)), 'duplicate codes'
with open('dmw/data/companies.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(head); w.writerows(out)
if not os.path.exists('dmw/data/companies_history.csv'):
    with open('dmw/data/companies_history.csv', 'w', newline='', encoding='utf-8') as f:
        csv.writer(f).writerow(['Date', 'Code', 'Field', 'Old Value', 'New Value', 'Source'])
print(len(out), 'companies;', sum(r[1] == 'Main' for r in out), 'Main,', sum(r[1] == 'Nomu' for r in out), 'Nomu')
