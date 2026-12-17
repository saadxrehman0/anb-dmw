"""Put the picked news into a filled deck (TREE D, H3): Economic in slide 1 news row 6, Corporate in slide 1 news
row 10 then slide 2 flow row 2, in picks.csv order. Each bullet is one paragraph, cloned from the template's
first paragraph so it keeps the template's font, size and bullet. Arabic deck: text_ar.
Room (TREE H3): rank.py splits Corporate between the slides by characters, before the TASI and Global bullets exist.
Here the English deck is measured with them in (text_fit.py): Corporate items that would pass slide 1's bottom margin
move to the top of slide 2, and the lowest-ranked that then pass slide 2's go to left-out.csv, "no room" (H3.3).
picks.csv is updated, so the Arabic deck (made after the English) and every other reader use the same split.
Usage: python3 dmw/news/insert_news.py <deck.pptx> <edition date> en|ar"""
import copy, csv, os, sys
from pptx import Presentation
sys.path.insert(0, 'dmw/lib'); import text_fit  # noqa: E402

DECK, ED, LANG = sys.argv[1], sys.argv[2], sys.argv[3]
NEWS = f'dmw/news/{ED}'
BOTTOM = int(10.5 * 914400)                            # page number sits at 10.7 in; same margin as insert_results.py
with open(f'{NEWS}/picks.csv', encoding='utf-8') as fh:
    rd = csv.DictReader(fh); picks = list(rd); COLS = rd.fieldnames
col = 'text_ar' if LANG == 'ar' else 'text_en'
prs = Presentation(DECK)
A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'


def cell(slide, name, row):
    sh = [s for s in prs.slides[slide].shapes if s.name == name][0]
    return sh.table.cell(row, 0)


def put(c, texts):
    tf = c.text_frame
    ps = tf.paragraphs
    model = copy.deepcopy(ps[0]._p)
    for p in ps:
        p._p.getparent().remove(p._p)
    body = tf._txBody
    for t in texts or ['']:
        p = copy.deepcopy(model)
        rs = p.findall(A + 'r')
        for r in rs[1:]:
            p.remove(r)
        if rs:
            rs[0].find(A + 't').text = t
            rp = rs[0].find(A + 'rPr')
            for hl in (rp.findall(A + 'highlight') if rp is not None else []):   # the template marks samples in yellow
                rp.remove(hl)
        body.append(p)


eco = [r[col] for r in picks if r['section'] == 'Economic' and r['slot'].startswith('Economic') and r['slide'] != 'draft']   # top two only (D1.4)
on = lambda n: [r for r in picks if r['slot'].startswith('Corporate') and r['slide'] == n]


def over(slide, name):
    """Does the table, drawn with its text wrapped, pass the bottom margin?"""
    sh = [s for s in prs.slides[slide].shapes if s.name == name][0]
    return sh.top + text_fit.table_height(sh._element) > BOTTOM


def place():
    put(cell(0, 's1.news', 10), [r[col] for r in on('1')])
    put(cell(1, 's2.flow', 2), [r[col] for r in on('2')])


put(cell(0, 's1.news', 6), eco)
place()
if LANG == 'en':
    moved, dropped = [], []
    while on('1') and over(0, 's1.news'):              # last on slide 1 becomes first on slide 2: D2 order kept
        r = on('1')[-1]; r['slide'] = '2'; moved.append(r); place()
    while on('2') and over(1, 's2.flow'):
        r = on('2')[-1]; picks.remove(r); dropped.append(r); place()
    if moved or dropped:
        with open(f'{NEWS}/picks.csv', 'w', newline='', encoding='utf-8') as fh:
            w = csv.DictWriter(fh, COLS, lineterminator='\r\n'); w.writeheader(); w.writerows(picks)
        print('room (H3): moved to slide 2: ' + (', '.join(r['id'] for r in moved) or 'none'))
    if dropped:
        with open(f'{NEWS}/items.csv', encoding='utf-8') as fh:
            title = {r['id']: r.get('title', '') for r in csv.DictReader(fh)}
        new = not os.path.exists(f'{NEWS}/left-out.csv')
        with open(f'{NEWS}/left-out.csv', 'a', newline='', encoding='utf-8') as fh:
            w = csv.DictWriter(fh, ['id', 'source', 'title', 'reason'], lineterminator='\r\n')
            if new: w.writeheader()
            w.writerows([dict(id=r['id'], source=r['source'], title=title.get(r['id'], ''), reason='no room') for r in dropped])
        print('room (H3.3): left out, no room: ' + ', '.join(r['id'] for r in dropped))
    if over(0, 's1.news'):
        print('ALERT slide 1 news passes the bottom margin with no Corporate left to move: shorten a bullet (H3)')
c1, c2 = on('1'), on('2')
prs.save(DECK)
print(f'{LANG}: Economic {len(eco)}, Corporate slide 1 {len(c1)}, slide 2 {len(c2)} -> {DECK}')
