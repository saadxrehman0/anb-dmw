"""Results table into a filled deck on a results day (TREE I, H3; Saad's design 25 Nov 2026: a "Results Announcements"
band takes the place of Major Corporate News on slide 1; rows that do not fit carry to the top of slide 2 under
"Results Announcements (cont.)", then Major Corporate News and the calendars). No font is shrunk (H3.4).
Table look (band, header rows, columns, fonts) is copied from Saad's results templates in dmw/templates/results/
(from his Drive, 17 Nov 2026). Rows come from dmw/news/<edition>/results.csv, already in I4 order.
Names: Tadawul trading name (companies.csv Short Name - English / Arabic; Saad 25 Nov 2026), Bloomberg ticker.
Usage: python3 dmw/output/insert_results.py <deck.pptx> <edition date> en|ar"""
import copy, csv, os, sys
from pptx import Presentation
from pptx.util import Emu

DECK, ED, LANG = sys.argv[1], sys.argv[2], sys.argv[3]
AR = LANG == 'ar'
RES = f'dmw/news/{ED}/results.csv'
rows = [r for r in csv.DictReader(open(RES, encoding='utf-8')) if r['status'] == 'in'] if os.path.exists(RES) else []
if not rows:
    print(f'{LANG}: no results rows, deck unchanged'); sys.exit(0)
CO = {c['Code']: c for c in csv.DictReader(open('dmw/data/companies.csv', encoding='utf-8'))}
T = Presentation(f"dmw/templates/results/DMW Template - {'AR' if AR else 'EN'} - Results.pptx")
prs = Presentation(DECK)
A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
IN = 914400
BOTTOM = 10.6 * IN                                   # page number sits at 10.7 in
ARQ = {'1Q': 'الربع الأول', '2Q': 'الربع الثاني', '3Q': 'الربع الثالث', '4Q': 'الربع الرابع', '1H': 'النصف الأول', '2H': 'النصف الثاني',
       '9M': 'التسعة أشهر الأولى', 'FY': 'العام'}


def shape(slide, name):
    return [s for s in slide.shapes if s.name == name][0]


def prior(p):                                         # 3Q26 -> 3Q25
    return p[:2] + f'{int(p[2:]) - 1:02d}'


def label(p):
    if not AR:
        return p
    return f'{ARQ.get(p[:2], p[:2])} من عام 20{p[2:]}' if p[:2] != 'FY' else f'عام 20{p[2:]}'


def set_text(cell, text):
    tf = cell._tc.txBody
    ps = tf.findall(A + 'p')
    for p in ps[1:]:
        tf.remove(p)
    p = ps[0]
    rs = p.findall(A + 'r')
    for r in rs[1:]:
        p.remove(r)
    if rs:
        rs[0].find(A + 't').text = text
    else:
        cell.text = text


def band(el, model_tr, text):
    """Row 0 becomes a navy section band like the deck's own (Major Corporate News), per Saad's 25 Nov design."""
    tr0 = el.findall('.//' + A + 'tr')[0]
    tc0 = tr0.findall(A + 'tc')[0]
    m = copy.deepcopy(model_tr.findall(A + 'tc')[0])
    for k, v in tc0.attrib.items():
        m.set(k, v)                                   # keep gridSpan across the 9 columns
    tr0.replace(tc0, m)
    tr0.set('h', model_tr.get('h'))
    t = m.find('.//' + A + 't'); t.text = text
    for r in m.findall('.//' + A + 'r')[1:]:
        r.getparent().remove(r)


def table(src, data, title_suffix=''):
    """A copy of the template table with one data row per result (template row 3 is the model)."""
    el = copy.deepcopy(src._element)
    from pptx.shapes.graphfrm import GraphicFrame
    tbl = el.find('.//' + A + 'tbl')
    trs = tbl.findall(A + 'tr')
    model, src_row = trs[3], trs[4]
    tbl.remove(model)
    cur = data[0]['period'] if data else ''
    hdr = trs[2].findall(A + 'tc')
    order = list(range(9))[::-1] if AR else list(range(9))
    fake = lambda tc: type('C', (), {'_tc': tc, 'text': ''})()
    main = max(set(r['period'] for r in data), key=[r['period'] for r in data].count)
    set_text(fake(hdr[order[3]]), label(main)); set_text(fake(hdr[order[4]]), label(prior(main)))
    stars = []
    for r in data:
        tr = copy.deepcopy(model)
        tcs = tr.findall(A + 'tc')
        c = CO.get(r['code'], {})
        name = c.get('Short Name - Arabic' if AR else 'Short Name - English') or r['code']
        if r['period'] != main:
            name += '*'; stars.append(r['period'])
        vals = [name, r['code'], c.get('Bloomberg Ticker', ''), r['current_mn'], r['prior_mn'], r['change_mn'],
                r['pct'] or '-', r['consensus_mn'] or '-', r['variance'].rstrip('%') if r['variance'] not in ('', '-') else '-']
        for i, v in enumerate(vals):
            set_text(fake(tcs[order[i]]), v)
        src_row.addprevious(tr)
    if stars:
        st = src_row.find('.//' + A + 't')
        st.text = st.text + ('. * ' if not AR else '. * ') + ', '.join(label(p) for p in sorted(set(stars)))
    return el


def height(el):
    return sum(int(tr.get('h')) for tr in el.findall('.//' + A + 'tr'))


s1, s2 = prs.slides[0], prs.slides[1]
news = shape(s1, 's1.news')
ntrs = news._element.findall('.//' + A + 'tr')
BAND1 = copy.deepcopy(ntrs[8])                        # "Major Corporate News" band row, the model for the Results band
BAND2 = copy.deepcopy(shape(s2, 's2.flow')._element.findall('.//' + A + 'tr')[0])
TITLE = 'إعلانات النتائج' if AR else 'Results Announcements'
for tr in ntrs[8:]:                                   # Major Corporate News leaves slide 1 on a results day
    tr.getparent().remove(tr)
nh = sum(int(tr.get('h')) for tr in ntrs[:8])
news.height = Emu(nh)
top1 = news.top + nh
t1src = shape(T.slides[0], 's1.results.table')
t2src = shape(T.slides[1], 's2.results.table')
fixed = sum(int(tr.get('h')) for i, tr in enumerate(t1src._element.findall('.//' + A + 'tr')) if i != 3)
fixed += int(BAND1.get('h')) - int(t1src._element.findall('.//' + A + 'tr')[0].get('h'))
rowh = int(t1src._element.findall('.//' + A + 'tr')[3].get('h'))
n1 = max(0, int((BOTTOM - top1 - fixed) // rowh))
first, rest = rows[:n1], rows[n1:]
el1 = table(t1src, first); band(el1, BAND1, TITLE)
el1.find('.//{http://schemas.openxmlformats.org/presentationml/2006/main}cNvPr').set('name', 's1.results')
s1.shapes._spTree.append(el1)
f1 = s1.shapes[-1]; f1.left, f1.top = news.left, top1
msg = f'{LANG}: results {len(rows)} rows, slide 1 {len(first)}'
if rest:
    el2 = table(t2src, rest); band(el2, BAND2, TITLE + (' (تابع)' if AR else ' (cont.)'))
    el2.find('.//{http://schemas.openxmlformats.org/presentationml/2006/main}cNvPr').set('name', 's2.results')
    s2.shapes._spTree.append(el2)
    f2 = s2.shapes[-1]
    flow = shape(s2, 's2.flow')
    f2.left, f2.top = flow.left, flow.top
    flow.top = flow.top + height(el2) + int(0.1 * IN)
    msg += f', slide 2 {len(rest)}'
prs.save(DECK)
print(msg + f' -> {DECK}')
