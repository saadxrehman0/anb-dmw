"""Seed the run's own archive of past editions from the history DB (TREE B5: "At launch the archive is
seeded from the history database's last edition"; K3: the run keeps its own copy of every final by
edition date). Writes dmw/archive/editions/<edition date>.csv with the news items the B5 repeat test
compares against: section, position, company_code, type, source, text_en, text_ar.
Never overwrites an existing edition file (the run's own copy wins).
Usage: python3 dmw/archive/seed_from_history.py            (the DB's last edition, as B5 says)
       python3 dmw/archive/seed_from_history.py <YYYY-MM-DD> (one named edition)"""
import csv, os, sqlite3, sys

DB = 'dmw/history/dmw_history.sqlite'
c = sqlite3.connect(DB)
ed = sys.argv[1] if len(sys.argv) > 1 else c.execute('select max(edition_date) from editions').fetchone()[0]
out = f'dmw/archive/editions/{ed}.csv'
if os.path.exists(out):
    sys.exit(f'{out} exists: not overwritten')
rows = c.execute("""select section, position, company_code, type, source, text_en, text_ar from items
                    where edition_date=? and section in ('Economic','Corporate','Results')
                    order by section, position""", (ed,)).fetchall()
if not rows:
    sys.exit(f'no news items for {ed} in {DB}')
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f, lineterminator='\r\n')
    w.writerow(('section', 'position', 'company_code', 'type', 'source', 'text_en', 'text_ar'))
    w.writerows(rows)
print(f'{out}: {len(rows)} items from the history DB')
