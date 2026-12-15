"""Add a published final to the repeat-test archive (TREE B5): reads the Economic and Corporate items from the team's
EN and AR decks and writes dmw/past-editions/editions/<edition>.csv, the copy that wins over the run's own.
Usage: python3 dmw/past-editions/add_final.py <edition date> <EN deck.pptx> <AR deck.pptx>"""
import csv, os, sys
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'dmw', 'history'))
from reader import read_deck, printed_date                                  # noqa: E402
from import_finals import pair_by_code, first_code, source_of               # noqa: E402

ed, en_p, ar_p = sys.argv[1:4]
en, ar = read_deck(en_p, 'EN'), read_deck(ar_p, 'AR')
for d in (en, ar):
    got = printed_date(d)[0]
    if got != ed:
        sys.exit(f"{d['lang']} deck is dated {got}, not {ed}: nothing written")
paras = lambda d, box: [(b['slide'], f"s{b['slide']}.p{i}", p) for b in d['boxes'] if b['box'] == box for i, p in enumerate(b['paras'], 1)]
rows = []
for box, sec in (('ECO', 'Economic'), ('CORP', 'Corporate')):
    for n, (e, a, _) in enumerate(pair_by_code(paras(en, box), paras(ar, box)), 1):
        t = e[2] if e else ''
        rows.append((sec, n, first_code(t) or '', '', source_of(t) or '', t, a[2] if a else ''))
if not any(r[0] == 'Corporate' for r in rows):
    sys.exit('no Corporate items found in the decks: nothing written')
out = os.path.join(REPO, 'dmw', 'past-editions', 'editions', f'{ed}.csv')
with open(out, 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f, lineterminator='\r\n')
    w.writerow(('section', 'position', 'company_code', 'type', 'source', 'text_en', 'text_ar')); w.writerows(rows)
print(f'{ed}: {len(rows)} items -> dmw/past-editions/editions/{ed}.csv')
