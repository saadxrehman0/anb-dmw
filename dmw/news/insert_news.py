"""Put the picked news into a filled deck (TREE D, H3): Economic in slide 1 news row 6, Corporate in slide 1 news
row 10 then slide 2 flow row 2, in picks.csv order. Each bullet is one paragraph, cloned from the template's
first paragraph so it keeps the template's font, size and bullet. Arabic deck: text_ar.
Usage: python3 dmw/news/insert_news.py <deck.pptx> <edition date> en|ar"""
import copy, csv, sys
from pptx import Presentation

DECK, ED, LANG = sys.argv[1], sys.argv[2], sys.argv[3]
picks = list(csv.DictReader(open(f'dmw/news/{ED}/picks.csv', encoding='utf-8')))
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


eco = [r[col] for r in picks if r['section'] == 'Economic' and r['slot'].startswith('Economic')]
c1 = [r[col] for r in picks if r['slot'].startswith('Corporate') and r['slide'] == '1']
c2 = [r[col] for r in picks if r['slot'].startswith('Corporate') and r['slide'] == '2']
put(cell(0, 's1.news', 6), eco)
put(cell(0, 's1.news', 10), c1)
put(cell(1, 's2.flow', 2), c2)
prs.save(DECK)
print(f'{LANG}: Economic {len(eco)}, Corporate slide 1 {len(c1)}, slide 2 {len(c2)} -> {DECK}')
