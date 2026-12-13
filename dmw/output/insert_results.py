"""Results table into a filled deck on a results day (TREE I, H3; Saad's design 25 Nov 2026: a "Results Announcements"
band takes the place of Major Corporate News on slide 1; rows that do not fit carry to the top of slide 2 under
"Results Announcements (cont.)", then Major Corporate News and the calendars). No font is shrunk (H3.4).
Table look (band, header rows, columns, fonts) is copied from Saad's results templates in dmw/templates/results/
(from his Drive, 17 Nov 2026). Rows come from dmw/news/<edition>/results.csv, already in I4 order.
Names: Tadawul trading name (companies.csv Short Name - English / Arabic; Saad 25 Nov 2026), Bloomberg ticker.
Usage: python3 dmw/output/insert_results.py <deck.pptx> <edition date> en|ar"""
import copy, csv, os, sys
from lxml import etree
from pptx import Presentation
from pptx.util import Emu
sys.path.insert(0, 'dmw/lib'); import text_fit  # noqa: E402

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
BOTTOM = 10.5 * IN                                   # page number sits at 10.7 in; keep clear of it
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


def one_line(tc):
    return ' '.join(' '.join(''.join(t.text or '' for t in p.findall('.//' + A + 't')) for p in tc.findall('.//' + A + 'p')).split())


def restyle(tr, model_tc, h=None):
    """Give every cell of a row the deck's own cell look (fill, lines, margins) and font (size, weight, colour),
    keeping the cell's text, alignment and merges."""
    mp, mr = model_tc.find(A + 'tcPr'), model_tc.find('.//' + A + 'rPr')
    for tc in tr.findall(A + 'tc'):
        old = tc.find(A + 'tcPr')
        new = copy.deepcopy(mp)
        if old is not None:
            tc.replace(old, new)
        else:
            tc.append(new)
        for r in (tc.findall('.//' + A + 'r') if mr is not None else []):
            o = r.find(A + 'rPr'); n = copy.deepcopy(mr)
            if o is not None:
                r.replace(o, n)
            else:
                r.insert(0, n)
        for br in tc.findall('.//' + A + 'br'):           # one-line headers, as in the slide 3 tables
            br.getparent().remove(br)
        for e in tc.findall('.//' + A + 'endParaRPr'):
            e.set('sz', mr.get('sz', '700') if mr is not None else '100')
    if h:
        tr.set('h', str(h))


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


def table(src, data, main):
    """A copy of the template table with one data row per result (template row 3 is the model)."""
    el = copy.deepcopy(src._element)
    for c in el.iter(A + 'srgbClr'):                  # the 17 Nov template draws row lines in blue 0070C0; the deck's own
        ln = c.getparent().getparent()                # tables use light grey D9D9D9 at 0.75 pt (Saad 11 Dec 2026)
        if c.get('val') == '0070C0' and ln.tag.startswith(A + 'ln'):
            c.set('val', 'D9D9D9'); ln.set('w', '9525')
    from pptx.shapes.graphfrm import GraphicFrame
    tbl = el.find('.//' + A + 'tbl')
    trs = tbl.findall(A + 'tr')
    model, src_row = trs[3], trs[4]
    tbl.remove(model)
    fake = lambda tc: type('C', (), {'_tc': tc, 'text': ''})()
    for tc in trs[2].findall(A + 'tc'):                # "TASI\nCode" -> "TASI Code": one-line headers
        if one_line(tc):
            set_text(fake(tc), one_line(tc))
    for tc in trs[1].findall(A + 'tc'):
        if one_line(tc):
            set_text(fake(tc), one_line(tc))
    restyle(trs[1], COLHDR, COLHDR_H); restyle(trs[2], COLHDR, COLHDR_H)
    for tc in trs[1].findall(A + 'tc'):                # group row: white with navy text; only the column header row is
        pr = tc.find(A + 'tcPr')                       # light blue, under a navy rule (Saad 11 Dec: no back-to-back blue rows)
        for tag in ('solidFill', 'noFill'):
            for e in pr.findall(A + tag):
                pr.remove(e)
        etree.SubElement(pr, A + 'noFill')
        lt = pr.find(A + 'lnT')
        for ch in list(lt):
            lt.remove(ch)
        lt.set('w', '0'); etree.SubElement(lt, A + 'noFill')
    restyle(model, DATA, DATA_H); restyle(src_row, SOURCE, SOURCE_H)
    spacer = copy.deepcopy(trs[1]); restyle(spacer, SPACER, SPACER_H)
    for r in spacer.findall('.//' + A + 'r'):          # an empty 0.05 in gap, as under the slide 3 band
        r.getparent().remove(r)
    trs[0].addnext(spacer)
    cur = data[0]['period'] if data else ''
    hdr = trs[2].findall(A + 'tc')
    order = list(range(9))[::-1] if AR else list(range(9))
    fake = lambda tc: type('C', (), {'_tc': tc, 'text': ''})()
    set_text(fake(hdr[order[3]]), label(main)); set_text(fake(hdr[order[4]]), label(prior(main)))
    stars = []
    for r in data:
        tr = copy.deepcopy(model)
        tcs = tr.findall(A + 'tc')
        c = CO.get(r['code'], {})
        name = c.get('Long Name - Arabic' if AR else 'Short Name - English') or r['code']   # I4: AR long name (history 542/604)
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
S3 = shape(prs.slides[2], 's3.tasi')._element.findall('.//' + A + 'tr')
FLOW = shape(prs.slides[1], 's2.flow')._element.findall('.//' + A + 'tr')
GROUP, COLHDR, DATA = S3[2].findall(A + 'tc')[0], S3[3].findall(A + 'tc')[1], S3[4].findall(A + 'tc')[1]
SPACER, SOURCE = S3[1].findall(A + 'tc')[0], FLOW[9].findall(A + 'tc')[0]
GROUP_H, COLHDR_H, DATA_H, SPACER_H, SOURCE_H = S3[2].get('h'), S3[3].get('h'), S3[4].get('h'), S3[1].get('h'), FLOW[9].get('h')
BAND1 = copy.deepcopy(ntrs[8])                        # "Major Corporate News" band row, the model for the Results band
BAND2 = copy.deepcopy(shape(s2, 's2.flow')._element.findall('.//' + A + 'tr')[0])
TITLE = 'إعلانات النتائج' if AR else 'Results Announcements'
for tr in ntrs[8:]:                                   # Major Corporate News leaves slide 1 on a results day
    tr.getparent().remove(tr)
nh = text_fit.table_height(news._element, 8)           # drawn height once the news text wraps, not the XML minimum
news.height = Emu(nh)
top1 = news.top + nh + int(0.05 * IN)
t1src = shape(T.slides[0], 's1.results.table')
t2src = shape(T.slides[1], 's2.results.table')
ps = [r['period'] for r in rows]
MAIN = max(set(ps), key=lambda p: (ps.count(p), p))   # one main period for both slides (I1, I4.3)
n1 = len(rows)
while n1 > 0:                                         # as many rows as fit above the page number, headers drawn as wrapped
    el1 = table(t1src, rows[:n1], MAIN); band(el1, BAND1, TITLE)
    if top1 + text_fit.table_height(el1) <= BOTTOM:
        break
    n1 -= 1
first, rest = rows[:n1], rows[n1:]
if n1 == 0:
    el1 = None
else:
    el1.find('.//{http://schemas.openxmlformats.org/presentationml/2006/main}cNvPr').set('name', 's1.results')
    s1.shapes._spTree.append(el1)
    f1 = s1.shapes[-1]; f1.left, f1.top = news.left, top1
msg = f'{LANG}: results {len(rows)} rows, slide 1 {len(first)}'
if rest:
    el2 = table(t2src, rest, MAIN); band(el2, BAND2, TITLE + ((' (تابع)' if AR else ' (cont.)') if first else ''))
    el2.find('.//{http://schemas.openxmlformats.org/presentationml/2006/main}cNvPr').set('name', 's2.results')
    s2.shapes._spTree.append(el2)
    f2 = s2.shapes[-1]
    flow = shape(s2, 's2.flow')
    f2.left, f2.top = flow.left, flow.top
    flow.top = flow.top + text_fit.table_height(el2) + int(0.1 * IN)
    msg += f', slide 2 {len(rest)}'
prs.save(DECK)
print(msg + f' -> {DECK}')
