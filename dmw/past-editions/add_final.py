"""Add a published final to the repeat-test archive (TREE B5): reads the Economic and Corporate items from the team's
EN and AR decks and writes dmw/past-editions/editions/<edition>.csv, the copy that wins over the run's own.
Every item is checked as it comes in (dmw/lib/history.py): brackets the Arabic text box put out of order are set right, a mistake
corrected before stays corrected, anything else is one ALERT line naming the command that settles it, and a deck saved over with
another day's is not written.
Usage: python3 dmw/past-editions/add_final.py <edition date> <EN deck.pptx> <AR deck.pptx>"""
import csv, os, sys
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'dmw', 'lib'))
import history, market_csv                                                  # noqa: E402
from deck_reader import read_deck, printed_date, pair_by_code, first_code, source_of        # noqa: E402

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
        t = history.corrected(ed, sec, n, 'text_en', e[2] if e else '')
        ar_t = history.corrected(ed, sec, n, 'text_ar', history.fix_brackets(a[2]) if a else '')
        rows.append((sec, n, first_code(t) or '', '', source_of(t) or '', t, ar_t))
if not any(r[0] == 'Corporate' for r in rows):
    sys.exit('no Corporate items found in the decks: nothing written')
past = {}
for d, _, _, t, _ in [(r['edition_date'], 0, 0, r['text_en'], 0) for r in history.news()] + list(history.edition_items()):
    if d != ed and t.strip():
        past.setdefault(d, set()).add(t.strip())
for d, seen in past.items():
    same = sum(r[5].strip() in seen for r in rows)
    if same * 2 > len(rows):
        sys.exit(f'the deck of {ed} is saved over with the {d} one ({same} of {len(rows)} items word for word): nothing written. Read the PDFs or the sales email')
out = os.path.join(REPO, 'dmw', 'past-editions', 'editions', f'{ed}.csv')
if os.path.exists(out):                                                    # the team changed its deck: what it said before is logged
    with open(out, encoding='utf-8', newline='') as f:
        was = {(r['section'], int(r['position'])): r['text_en'] for r in csv.DictReader(f)}
    is_ = {(r[0], r[1]): r[5] for r in rows}
    os.chdir(REPO)
    for k in sorted(was.keys() | is_.keys()):
        if was.get(k, '') != is_.get(k, ''):
            market_csv.log(ed, f'published edition / {k[0]} {k[1]}', was.get(k, ''), is_.get(k, ''), os.path.basename(en_p), 'the final deck changed after it was read')
with open(out, 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f, lineterminator='\r\n')
    w.writerow(('section', 'position', 'company_code', 'type', 'source', 'text_en', 'text_ar')); w.writerows(rows)
print(f'{ed}: {len(rows)} items -> dmw/past-editions/editions/{ed}.csv')
ok = history.settled()
for r in rows:
    p = history.problems(r[5], r[6])
    if p and (ed, r[0], str(r[1])) not in ok:
        print(f"ALERT the {ed} final, {r[0]} {r[1]}: {'; '.join(p)} | {(r[5] or r[6])[:80]}. Settle it: dmw/lib/history.py correct or settle")
