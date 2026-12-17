"""Today's decks in the team format: the 5-slide layout of the December finals (Saad, 17 Dec 2026: "translate our
ppt to the older version ... take it from one of the previous decks in dec month; en and ar both").

There is no v1 template file, so the template is the latest team-format final in the Submission folder. Slides 1-3
take their values and text from our finished decks (the build's 3-slide decks, so one-off edits made to them carry
over); slides 4-5 are today's Technicals decks. Company names come from dmw/data/companies.csv by code: the Long Name,
or the Short Name when the long one would wrap in its column (Saad, 17 Dec 2026). Charts are the vector EMFs taken
from the DMW Graphs decks.

    python3 dmw/output/team_format.py <edition YYYY-MM-DD> <market YYYY-MM-DD> --template DIR --tech DIR \
        --ours-en PPTX --ours-ar PPTX --charts DIR --out-dir DIR
"""
import argparse, copy, csv, io, json, os, re, sys
from lxml import etree
from pptx import Presentation
from pptx.opc.packuri import PackURI

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'dmw', 'lib'))
import text_fit as tf  # noqa: E402

A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
RED, GREEN = 'FF0000', '00B050'
AR_DIGITS = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
NOTES = []


# ---------- text helpers
def colour_for(text):
    t = text.strip()
    if not re.search(r'\d', t):
        return None
    return RED if t.startswith(('-', '(')) else GREEN


def recolour(rpr, text):
    """Red/green figures follow the new value's sign; black text stays black."""
    if rpr is None:
        return
    clr = rpr.find(A + 'solidFill/' + A + 'srgbClr')
    want = colour_for(text)
    if clr is not None and want and clr.get('val', '').upper() in (RED, GREEN):
        clr.set('val', want)


def set_para(p, text, colour=False):
    runs = p.findall(A + 'r')
    if not runs:
        r = etree.SubElement(p, A + 'r')
        end = p.find(A + 'endParaRPr')
        rpr = copy.deepcopy(end) if end is not None else etree.Element(A + 'rPr')
        rpr.tag = A + 'rPr'
        r.append(rpr)
        etree.SubElement(r, A + 't')
        if end is not None:
            p.remove(r); end.addprevious(r)
        runs = [r]
    for x in p:
        if x.tag in (A + 'br', A + 'fld') or (x.tag == A + 'r' and x is not runs[0]):
            p.remove(x)
    runs[0].find(A + 't').text = text
    if colour:
        recolour(runs[0].find(A + 'rPr'), text)


def set_cell(cell, text, colour=True):
    body = cell._tc.find(A + 'txBody')
    ps = body.findall(A + 'p')
    for p in ps[1:]:
        body.remove(p)
    set_para(ps[0], text, colour)


def fill_paras(shape, texts):
    body = shape.text_frame._txBody
    ps = body.findall(A + 'p')
    first, rest = ps[0], (ps[1] if len(ps) > 1 else ps[0])
    protos = [copy.deepcopy(first), copy.deepcopy(rest)]
    for p in ps:
        body.remove(p)
    for i, t in enumerate(texts):
        p = copy.deepcopy(protos[0 if i == 0 else 1])
        set_para(p, t)
        body.append(p)


THEME = {}


def theme_fonts(prs):
    th = prs.slide_masters[0].part.part_related_by('http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme')
    x = etree.fromstring(th.blob)
    out = {}
    for kind, tag in (('mj', 'majorFont'), ('mn', 'minorFont')):
        f = x.find('.//' + A + tag)
        out[f'+{kind}-lt'] = f.find(A + 'latin').get('typeface')
        out[f'+{kind}-cs'] = f.find(A + 'cs').get('typeface') or next(
            (e.get('typeface') for e in f.findall(A + 'font') if e.get('script') == 'Arab'), '') or out[f'+{kind}-lt']
    return out


def resolved(body):
    """A copy of the text body whose fonts text_fit can find: theme references (+mj-lt ...) swapped for the theme's
    faces, and an Arabic face (cs) added wherever only a Latin one is given."""
    b = copy.deepcopy(body)
    for el in b.iter(A + 'rPr', A + 'defRPr', A + 'endParaRPr'):
        lat, cs = el.find(A + 'latin'), el.find(A + 'cs')
        for e in (lat, cs):
            if e is not None and e.get('typeface', '').startswith('+'):
                e.set('typeface', THEME.get(e.get('typeface'), THEME['+mn-lt']))
        if cs is None:
            cs = etree.SubElement(el, A + 'cs')
            cs.set('typeface', THEME['+mn-cs'] if lat is None else (lat.get('typeface') if lat.get('typeface') != THEME['+mj-lt'] else THEME['+mj-cs']))
        if lat is None:
            etree.SubElement(el, A + 'latin').set('typeface', THEME['+mn-lt'])
    return b


def text_height(shape):
    body = resolved(shape.text_frame._txBody)
    bp = body.find(A + 'bodyPr')
    ins = lambda k, d: int(bp.get(k, d))
    inner = shape.width - ins('lIns', 91440) - ins('rIns', 91440)
    lst = body.find(A + 'lstStyle')
    return sum(tf.para_height(p, inner, lst) for p in body.findall(A + 'p')) + ins('tIns', 45720) + ins('bIns', 45720)


# Drawn height / text_fit estimate for the news boxes, once theme fonts are resolved. The December finals' boxes are
# hand-sized (noAutofit; EN 0.9-1.1, AR 0.7-0.9 of the estimate, their text often runs past the box), so the
# estimate is used as it is: it errs tall.
RATIO = {'en': 1.0, 'ar': 1.0}
PAGE_BOTTOM = 9_700_000


def refill(shape, texts, lang):
    fill_paras(shape, texts)
    shape.height = int(text_height(shape) * RATIO[lang])


def sub_number(shape, new, colour=False):
    """Replace the figure in the run that holds one (cards: close, value traded, YTD)."""
    for p in shape.text_frame.paragraphs:
        for r in p.runs:
            if re.search(r'\d', r.text):
                r.text = re.sub(r'-?[\d,]+(?:\.\d+)?%?', new, r.text, count=1)
                if colour:
                    recolour(r._r.find(A + 'rPr'), new)
                return
    raise SystemExit(f'no figure in {shape.name}')


# ---------- table helpers
def by_name(slide, name, nth=0):
    hits = [s for s in slide.shapes if s.name == name]
    return hits[nth]


def tables(slide):
    return {s.name: s for s in slide.shapes if s.has_table}


def rows_text(tshape):
    return [[c.text for c in r.cells] for r in tshape.table.rows]


def fit_rows(tshape, first, have, need):
    """Grow or shrink the data rows first..first+have-1 to `need` rows (copies of the last data row)."""
    tbl = tshape.table._tbl
    trs = tbl.findall(A + 'tr')
    last = trs[first + have - 1]
    for _ in range(need - have):
        last.addnext(copy.deepcopy(last))
    for tr in trs[first + need:first + have]:
        tbl.remove(tr)


def frame_fit(tshape):
    tshape.height = tf.table_height(tshape._element)


# ---------- names
def companies():
    return {r['Code']: r for r in csv.DictReader(open(os.path.join(REPO, 'dmw', 'data', 'companies.csv'), encoding='utf-8-sig'))}


def sector_labels(market):
    """Our sector row -> the team's own label (learned from the December finals), matched on the market date's close."""
    lab = {r['series']: r for r in csv.DictReader(open(os.path.join(REPO, 'dmw', 'data', 'team_sector_labels.csv'), encoding='utf-8'))}
    closes = {}
    for s in lab:
        for r in csv.DictReader(open(os.path.join(REPO, 'dmw', 'data', 'market', s + '.csv'), newline='')):
            if r['Date'] == market:
                closes[s] = float(r['Close'])
    return lab, closes


def sector_label(close_txt, lang, lab, closes):
    v = float(close_txt.replace(',', ''))
    hit = [s for s, c in closes.items() if abs(c - v) <= 0.051]
    if len(hit) != 1:
        raise SystemExit(f'sector close {close_txt}: {len(hit)} matches on the market date')
    return lab[hit[0]]['label_en' if lang == 'en' else 'label_ar']


def pick_name(code, lang, tshape, col, C):
    row = C[code]
    long_ = row['Long Name - English' if lang == 'en' else 'Long Name - Arabic'].strip()
    short = row['Short Name - English' if lang == 'en' else 'Short Name - Arabic'].strip()
    cell = tshape.table.cell(2, col)
    pr = cell._tc.find(A + 'tcPr')
    mar = lambda k, d: int(pr.get(k, d)) if pr is not None else d
    avail = (tshape.table.columns[col].width - mar('marL', 91440) - mar('marR', 91440)) / tf.EMU_PT
    rpr = cell._tc.find('.//' + A + 'rPr')
    sz = int(rpr.get('sz', 700)) / 100 if rpr is not None else 7
    bold = rpr is not None and rpr.get('b') == '1'
    face = None
    if rpr is not None:
        for tag in (('cs', 'latin') if lang == 'ar' else ('latin', 'cs')):
            e = rpr.find(A + tag)
            if e is not None and not e.get('typeface', '').startswith('+'):
                face = e.get('typeface'); break
    if tf.width_pt(long_, face, bold, sz) <= avail:
        return long_
    if tf.width_pt(short, face, bold, sz) > avail:
        NOTES.append(f'{lang} {code}: even the short name "{short}" may wrap')
    return short


# ---------- pictures
def put_picture(slide, pic, path, tag):
    part, rid = slide.part.get_or_add_image_part(path)
    if path.lower().endswith('.emf'):
        part._content_type = 'image/x-emf'
        part.partname = PackURI(f'/ppt/media/team{tag}.emf')
    blip = pic._element.find('.//' + A + 'blip')
    old = blip.get(R + 'embed')
    blip.set(R + 'embed', rid)
    if old != rid:
        slide.part.drop_rel(old)


def copy_slide(src, dst, tag):
    """Swap dst's shapes for src's, carrying pictures and links across packages."""
    tree = dst.shapes._spTree
    for el in list(tree)[2:]:
        tree.remove(el)
    n = 0
    for el in list(src.shapes._spTree)[2:]:
        new = copy.deepcopy(el)
        for node in new.iter():
            for attr in (R + 'embed', R + 'link', R + 'id'):
                rid = node.get(attr)
                if not rid:
                    continue
                rel = src.part.rels[rid]
                if rel.is_external:
                    node.set(attr, dst.part.relate_to(rel.target_ref, rel.reltype, is_external=True))
                elif rel.reltype.endswith('/image'):
                    n += 1
                    ct = rel.target_part.content_type
                    part, nrid = dst.part.get_or_add_image_part(io.BytesIO(rel.target_part.blob))
                    if part.content_type != ct:
                        part._content_type = ct
                        part.partname = PackURI(f'/ppt/media/tech{tag}_{n}{os.path.splitext(str(rel.target_part.partname))[1]}')
                    node.set(attr, nrid)
                else:
                    raise SystemExit(f'technicals slide has a {rel.reltype} link; not copied')
        tree.append(new)
    used = {v for el in tree.iter() for k, v in el.attrib.items() if k.startswith(R)}
    for rid, rel in list(dst.part.rels.items()):
        if rel.reltype.endswith('/image') and rid not in used:
            dst.part.drop_rel(rid)


# ---------- our decks
def our_content(path, lang):
    p = Presentation(path)
    s1, s2, s3 = (tables(p.slides[i]) for i in range(3))
    news = s1['s1.news'].table
    paras = lambda cell: [q.text for q in cell.text_frame.paragraphs if q.text.strip()]
    d = {'markets': paras(news.cell(2, 0)), 'economic': paras(news.cell(6, 0)), 'corporate1': paras(news.cell(10, 0))}
    flow = s2['s2.flow'].table
    rows = rows_text(s2['s2.flow'])
    d['corporate2'] = paras(flow.cell(2, 0))
    heads = ('Event Calendar', 'تقويم الأحداث', 'Economic Calendar', 'التقويم الاقتصادي')
    starts = [i for i, r in enumerate(rows) if r[0].strip() in heads or (r[-1].strip() in heads)]
    def block(i):
        out, j = [], i + 2
        while not any(c.strip().startswith(('Source', 'المصدر')) for c in rows[j]):
            out.append(rows[j]); j += 1
        src = next(c for c in rows[j] if c.strip().startswith(('Source', 'المصدر')))
        return out, src
    d['events'], d['events_src'] = block(starts[0])
    d['econ'], d['econ_src'] = block(starts[1])
    d['index'] = rows_text(s1['s1.index'])[5]
    d['title'] = [c for r in rows_text(s1['s1.title']) for c in r if re.search(r'\d{4}', c)][0]
    d['cards'] = rows_text(s1['s1.cards'])
    t = rows_text(s3['s3.tasi'])
    d['tasi'] = t
    d['markets_t'] = rows_text(s3['s3.markets'])
    d['global_t'] = rows_text(s3['s3.global'])
    return d


def card_values(cards):
    """From the EN cards: (close, DoD, value traded, YTD) for TASI and NOMU."""
    out = {}
    for key, col in (('tasi', 1), ('nomu', 5)):
        close, dod = cards[2][col].split()
        val = re.search(r'[\d.]+', cards[3][col]).group(0)
        ytd = re.search(r'-?[\d.]+%', cards[4][col]).group(0)
        out[key] = (close, dod, val, ytd)
    return out


# ---------- build
def build(lang, args, ours, en, C, ext):
    fn = 'EN' if lang == 'en' else 'AR'
    tmpl = os.path.join(args.template, f'ANB Daily Market Watch - {fn}.pptx')
    tech = [f for f in os.listdir(args.tech) if f.lower().startswith('technicals') and (('en' in f.lower()) if lang == 'en' else ('ar' in f.lower()))]
    tech = Presentation(os.path.join(args.tech, tech[0]))
    p = Presentation(tmpl)
    THEME.clear(); THEME.update(theme_fonts(p))
    s1, s2, s3 = p.slides[0], p.slides[1], p.slides[2]
    cv = card_values(en['cards'])

    # slide 1: date, cards, index row, news, charts
    old_date = by_name(s1, 'Text 4' if lang == 'en' else 'TextBox 17')
    if lang == 'en':
        set_para(old_date.text_frame.paragraphs[0]._p, ours['title'])
    else:
        set_para(old_date.text_frame.paragraphs[0]._p, ours['title'].translate(AR_DIGITS))
    if lang == 'en':
        groups = {'tasi': lambda s: s.left < 3_900_000, 'nomu': lambda s: s.left >= 3_900_000}
        for key, inside in groups.items():
            close, dod, val, ytd = cv[key]
            for sh in s1.shapes:
                if not inside(sh) or not sh.has_text_frame:
                    continue
                if sh.name == 'Text 8':
                    sub_number(sh, close)
                elif sh.name in ('TextBox 59', 'TextBox 71'):
                    sub_number(sh, dod, colour=True)
                elif sh.name == 'Text 9':
                    sub_number(sh, val)
                elif sh.name == 'Text 10' and 'YTD' in sh.text_frame.text:
                    sub_number(sh, ytd, colour=True)
        idx = tables(s1)['Table 0']
    else:
        names = {'tasi': ('TextBox 42', 'TextBox 43', 'TextBox 2'), 'nomu': ('TextBox 10', 'TextBox 12', 'TextBox 20')}
        for key, (nc, nd, ny) in names.items():
            close, dod, val, ytd = cv[key]
            sub_number(by_name(s1, nc), close)
            sub_number(by_name(s1, nd), dod, colour=True)
            sub_number(by_name(s1, ny), ytd, colour=True)
            t9 = [s for s in s1.shapes if s.name == 'Text 9' and ((s.left > 3_900_000) == (key == 'tasi'))][0]
            sub_number(t9, val)
        idx = tables(s1)['Table 6']
    for c, v in enumerate(ours['index']):
        set_cell(idx.table.cell(3, c), v)

    if lang == 'en':
        heads = [by_name(s1, 'TextBox 41'), by_name(s1, 'TextBox 43'), by_name(s1, 'TextBox 8')]
        bodies = sorted([s for s in s1.shapes if s.name == 'Text 22'], key=lambda s: s.top)
    else:
        heads = [by_name(s1, 'TextBox 73'), by_name(s1, 'TextBox 77'), by_name(s1, 'TextBox 79')]
        bodies = sorted([by_name(s1, 'TextBox 21')] + [s for s in s1.shapes if s.name == 'TextBox 75'], key=lambda s: s.top)
    corp1, corp2 = list(ours['corporate1']), list(ours['corporate2'])
    offs = [b.top - h.top for h, b in zip(heads, bodies)]
    start = heads[0].top
    while True:
        top = start
        for h, b, t, off in zip(heads, bodies, [ours['markets'], ours['economic'], corp1], offs):
            h.top = top
            b.top = top + off
            refill(b, t, lang)
            top = b.top + b.height + 91440
        if top - 91440 <= PAGE_BOTTOM or len(corp1) <= 1:
            break
        corp2.insert(0, corp1.pop())       # the team's way: slide 1 keeps what fits, the rest opens slide 2
        NOTES.append(f'{lang}: a corporate item moved from slide 1 to slide 2 to fit')
    if top - 91440 > PAGE_BOTTOM:
        NOTES.append(f'{lang} slide 1: news runs {(top - 91440 - PAGE_BOTTOM) / 360000:.1f} cm past the page number')

    pics = sorted([s for s in s1.shapes if s.shape_type == 13 and s.name == 'DMW chart'], key=lambda s: s.left)
    left_kind, right_kind = ('tasi', 'pe') if lang == 'en' else ('pe', 'tasi')
    put_picture(s1, pics[0], os.path.join(args.charts, f'hq_{lang}_{left_kind}.emf'), f'{lang}1{left_kind}')
    put_picture(s1, pics[1], os.path.join(args.charts, f'hq_{lang}_{right_kind}.emf'), f'{lang}1{right_kind}')

    # slide 2: corporate news continued, calendars
    if lang == 'en':
        head2, body2 = by_name(s2, 'TextBox 54'), by_name(s2, 'Text 22')
        ev, ec = tables(s2)['Table 0'], tables(s2)['Table 1']
        ev_map, ec_map = (0, 1, 2), (0, 1, 3, 4)
    else:
        head2, body2 = by_name(s2, 'TextBox 14'), by_name(s2, 'TextBox 75')
        ev, ec = tables(s2)['Table 5'], tables(s2)['Table 2']
        ev_map, ec_map = (0, 3, 4), (0, 1, 2, 4)
    refill(body2, corp2, lang)
    for tshape, rows, cmap, src in ((ev, ours['events'], ev_map, ours['events_src']), (ec, ours['econ'], ec_map, ours['econ_src'])):
        trs = rows_text(tshape)
        have = len(trs) - 3
        fit_rows(tshape, 2, have, len(rows))
        for i, r in enumerate(rows):
            for c, oc in enumerate(cmap):
                set_cell(tshape.table.cell(2 + i, c), r[oc].strip(), colour=False)
        last = len(tshape.table.rows) - 1
        sc = [c for c in range(len(tshape.table.columns)) if tshape.table.cell(last, c).text.strip().startswith(('Source', 'المصدر'))][0]
        set_cell(tshape.table.cell(last, sc), src.strip(), colour=False)
        frame_fit(tshape)
    ev.top = body2.top + body2.height + 91440
    ec.top = ev.top + ev.height + 91440
    if ec.top + ec.height > PAGE_BOTTOM:
        NOTES.append(f'{lang} slide 2: economic calendar runs {(ec.top + ec.height - PAGE_BOTTOM) / 360000:.1f} cm past the page number')
    NOTES.append(f'{lang} slide 2: {(PAGE_BOTTOM - ec.top - ec.height) / 360000:.1f} cm free under the economic calendar')

    # slide 3
    T = tables(s3)
    t = ours['tasi']
    sec_cols, co_cols = ((range(0, 5), range(6, 11)) if lang == 'en' else (range(6, 11), range(0, 5)))
    name_col = 0 if lang == 'en' else 4
    if lang == 'en':
        plan = [('Table 21', 2, 4, sec_cols, None), ('Table 21', 10, 12, sec_cols, None),
                ('Table 23', 2, 4, co_cols, 'gainers'), ('Table 23', 10, 12, co_cols, 'losers'),
                ('Table 25', 2, 20, co_cols, 'val'), ('Table 25', 10, 28, co_cols, 'vol')]
    else:
        plan = [('Table 34', 2, 4, sec_cols, None), ('Table 52', 2, 12, sec_cols, None),
                ('Table 60', 2, 4, co_cols, 'gainers'), ('Table 63', 2, 12, co_cols, 'losers'),
                ('Table 66', 2, 20, co_cols, 'val'), ('Table 57', 2, 28, co_cols, 'vol')]
    for tname, trow, orow, cols, key in plan:
        ts = T[tname]
        for k in range(5):
            vals = [t[orow + k][c] for c in cols]
            if key:
                er = ext[key][k]
                close = vals[1] if lang == 'en' else vals[3]
                if abs(float(close.replace(',', '')) - float(er[2].replace(',', ''))) > 0.051:
                    raise SystemExit(f'{lang} {tname} row {k}: deck close {close} is not Tadawul {er[2]} for {er[0]}')
                vals[name_col] = pick_name(er[0], lang, ts, name_col, C)
            else:
                vals[name_col] = sector_label(vals[1] if lang == 'en' else vals[3], lang, *SECT)
            for c, v in enumerate(vals):
                set_cell(ts.table.cell(trow + k, c), v.strip())
    vcols = range(1, 5) if lang == 'en' else range(0, 4)
    lcol = 0 if lang == 'en' else 4
    m, g = ours['markets_t'], ours['global_t']
    mt = ('Table 27', 'Table 29', 'Table 31', 'Table 33') if lang == 'en' else ('Table 26', 'Table 50', 'Table 75', 'Table 81')
    at = lambda rows, *heads: next(i for i, r in enumerate(rows) if any(c.strip() in heads for c in r)) + 2
    reg, rat = at(m, 'Regional Markets', 'الأسواق الإقليمية'), at(g, 'Interest Rates', 'أسعار الفائدة')
    for tname, rows in ((mt[0], m[2:12]), (mt[1], m[reg:reg + 10]), (mt[2], g[2:14]), (mt[3], g[rat:rat + 4])):
        ts = T[tname]
        for k, r in enumerate(rows):
            NOTES.append(f'MAP {lang} {tname}: "{ts.table.cell(2 + k, lcol).text.strip()}" <- "{r[lcol].strip()}"')
            for c in vcols:
                set_cell(ts.table.cell(2 + k, c), r[c].strip())
    sec = [s for s in s3.shapes if s.shape_type == 13][0]
    put_picture(s3, sec, os.path.join(args.charts, f'hq_{lang}_sector.emf'), f'{lang}3sector')

    # slides 4-5: today's technicals
    for i in (0, 1):
        copy_slide(tech.slides[i], p.slides[3 + i], f'{lang}{i + 4}')

    out = os.path.join(args.out_dir, f'ANB Daily Market Watch - {fn} - {args.edition.replace("-", "")} - v1.pptx')
    p.save(out)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('edition'); ap.add_argument('market')
    for a in ('template', 'tech', 'ours_en', 'ours_ar', 'charts', 'out_dir'):
        ap.add_argument('--' + a.replace('_', '-'), required=True)
    args = ap.parse_args()
    C = companies()
    global SECT
    SECT = sector_labels(args.market)
    ext = json.load(open(os.path.join(REPO, 'dmw', 'extracts', args.market, 'detailed-daily-extract.json')))
    en = our_content(args.ours_en, 'en')
    ar = our_content(args.ours_ar, 'ar')
    for lang, ours in (('en', en), ('ar', ar)):
        print(build(lang, args, ours, en, C, ext))
    for n in NOTES:
        print(n)


if __name__ == '__main__':
    main()
