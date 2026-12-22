"""The finished decks as data for the "DMW templates" artifact: every table cell with the formatting stored in the file.
Usage: extract.py <EN.pptx> <AR.pptx> <edition> <market date> <folder>: writes templates.json (what the page draws) and
text.txt (the same words without the formatting, for the check before the update)."""
import sys, json, base64, re, colorsys
from pptx import Presentation
from lxml import etree
A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
EMU_PT = 12700

def theme(p):
    th = [r for r in p.slide_masters[0].part.rels.values() if 'theme' in r.reltype][0].target_part.blob.decode()
    m = {}
    for k, v in re.findall(r'<a:(dk1|lt1|dk2|lt2|accent\d|hlink|folHlink)>(.*?)</a:\1>', th):
        m[k] = (re.search(r'(?:lastClr|val)="([0-9A-Fa-f]{6})"', v) or re.search(r'val="(\w+)"', v)).group(1).upper()
    m.update(tx1=m['dk1'], bg1=m['lt1'], tx2=m['dk2'], bg2=m['lt2'])
    return m

def mod(hexv, el):
    r, g, b = (int(hexv[i:i + 2], 16) / 255 for i in (0, 2, 4))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    for c in el:
        v = int(c.get('val', '100000')) / 100000; t = etree.QName(c).localname
        if t == 'lumMod': l *= v
        elif t == 'lumOff': l += v
        elif t == 'tint': l = l + (1 - l) * (1 - v)
        elif t == 'shade': l *= v
    r, g, b = colorsys.hls_to_rgb(h, max(0, min(1, l)), s)
    return '%02X%02X%02X' % tuple(round(x * 255) for x in (r, g, b))

def color(parent, TH):
    """{'hex', 'how'} from a solidFill-like parent, or None."""
    if parent is None: return None
    for el in parent:
        t = etree.QName(el).localname
        if t == 'srgbClr': return {'hex': mod(el.get('val').upper(), el), 'how': 'RGB ' + el.get('val').upper()}
        if t == 'schemeClr':
            base = TH.get(el.get('val'), '000000'); mods = ', '.join(f"{etree.QName(c).localname} {int(c.get('val')) / 1000:g}%" for c in el)
            return {'hex': mod(base, el), 'how': f"theme {el.get('val')}" + (f' ({mods})' if mods else '')}
        if t == 'sysClr': return {'hex': el.get('lastClr', '000000').upper(), 'how': 'system ' + el.get('val')}
        if t == 'prstClr': return {'hex': {'black': '000000', 'white': 'FFFFFF'}.get(el.get('val'), '000000'), 'how': 'preset ' + el.get('val')}
    return None

def rpr(el, TH):
    """Formatting stored on one run (or the end-of-paragraph marker)."""
    if el is None: return {}
    o = {}
    if el.get('sz'): o['size'] = int(el.get('sz')) / 100
    for k, n in (('b', 'bold'), ('i', 'italic')):
        if el.get(k) is not None: o[n] = el.get(k) in ('1', 'true')
    if el.get('u') and el.get('u') != 'none': o['underline'] = el.get('u')
    if el.get('strike') and el.get('strike') != 'noStrike': o['strike'] = el.get('strike')
    if el.get('baseline'): o['baseline'] = int(el.get('baseline')) / 1000
    if el.get('spc'): o['spacing'] = int(el.get('spc')) / 100
    if el.get('cap') and el.get('cap') != 'none': o['caps'] = el.get('cap')
    if el.get('lang'): o['lang'] = el.get('lang')
    f = el.find(A + 'solidFill')
    if f is not None: o['color'] = color(f, TH)
    for k, n in (('latin', 'font'), ('cs', 'fontComplex'), ('ea', 'fontEastAsian')):
        e = el.find(A + k)
        if e is not None and e.get('typeface'): o[n] = e.get('typeface')
    h = el.find(A + 'highlight')
    if h is not None: o['highlight'] = color(h, TH)
    return o

def border(tcpr, side, TH):
    ln = tcpr.find(A + 'ln' + side) if tcpr is not None else None
    if ln is None: return None
    if ln.find(A + 'noFill') is not None or ln.get('w') == '0': return {'none': True}
    c = color(ln.find(A + 'solidFill'), TH)
    d = ln.find(A + 'prstDash')
    return {'width': int(ln.get('w', '12700')) / EMU_PT, 'color': c, 'dash': d.get('val') if d is not None else 'solid'}

def cell(tc, TH):
    tcpr = tc.find(A + 'tcPr'); o = {}
    for k in ('rowSpan', 'gridSpan'):
        if tc.get(k): o[k] = int(tc.get(k))
    for k in ('hMerge', 'vMerge'):
        if tc.get(k) in ('1', 'true'): o[k] = True
    if tcpr is not None:
        o['margin'] = {k: int(tcpr.get('mar' + k, {'L': 91440, 'R': 91440, 'T': 45720, 'B': 45720}[k])) / EMU_PT for k in 'LRTB'}
        o['anchor'] = {'t': 'top', 'ctr': 'middle', 'b': 'bottom'}.get(tcpr.get('anchor', 't'), tcpr.get('anchor'))
        if tcpr.get('vert'): o['vert'] = tcpr.get('vert')
        f = tcpr.find(A + 'solidFill'); o['fill'] = color(f, TH) if f is not None else None
        o['borders'] = {s: border(tcpr, s, TH) for s in ('L', 'R', 'T', 'B')}
    paras = []
    for p in tc.find(A + 'txBody').findall(A + 'p'):
        ppr = p.find(A + 'pPr'); q = {}
        if ppr is not None:
            if ppr.get('algn'): q['align'] = {'l': 'left', 'ctr': 'center', 'r': 'right', 'just': 'justify', 'dist': 'distributed'}.get(ppr.get('algn'), ppr.get('algn'))
            if ppr.get('rtl') in ('1', 'true'): q['rtl'] = True
            if ppr.get('indent'): q['indent'] = int(ppr.get('indent')) / EMU_PT
            if ppr.get('marL'): q['marginLeft'] = int(ppr.get('marL')) / EMU_PT
            for k, n in (('lnSpc', 'lineSpacing'), ('spcBef', 'spaceBefore'), ('spcAft', 'spaceAfter')):
                e = ppr.find(A + k)
                if e is not None:
                    pct, pts = e.find(A + 'spcPct'), e.find(A + 'spcPts')
                    q[n] = f"{int(pct.get('val')) / 1000:g}%" if pct is not None else f"{int(pts.get('val')) / 100:g} pt"
            bu, bf = ppr.find(A + 'buChar'), ppr.find(A + 'buFont')
            if bu is not None: q['bullet'] = {'char': bu.get('char'), 'font': bf.get('typeface') if bf is not None else None}
            d = ppr.find(A + 'defRPr')
            if d is not None and rpr(d, TH): q['default'] = rpr(d, TH)
        runs = []
        for r in p:
            t = etree.QName(r).localname
            if t == 'r': runs.append({'text': r.find(A + 't').text or '', **rpr(r.find(A + 'rPr'), TH)})
            elif t == 'br': runs.append({'text': '\n', **rpr(r.find(A + 'rPr'), TH)})
            elif t == 'fld': runs.append({'text': (r.find(A + 't').text or ''), 'field': r.get('type'), **rpr(r.find(A + 'rPr'), TH)})
        q['runs'] = runs; q['end'] = rpr(p.find(A + 'endParaRPr'), TH)
        paras.append(q)
    o['paras'] = paras
    return o

def deck(path, lang):
    p = Presentation(path); TH = theme(p)
    W, H = p.slide_width, p.slide_height; slides = []
    for i, s in enumerate(p.slides):
        items = []
        for sh in s.shapes:
            box = {'name': sh.name, 'x': sh.left / W * 100, 'y': sh.top / H * 100, 'w': sh.width / W * 100, 'h': sh.height / H * 100}
            if sh.has_table:
                t = sh._element.graphic.graphicData.tbl
                cols = [int(g.get('w')) for g in t.find(A + 'tblGrid')]
                rows = [{'h': int(tr.get('h')) / EMU_PT, 'cells': [cell(tc, TH) for tc in tr.findall(A + 'tc')]} for tr in t.findall(A + 'tr')]
                sid = t.find(A + 'tblPr/' + A + 'tableStyleId')
                items.append({**box, 'kind': 'table', 'cols': [c / EMU_PT for c in cols], 'rows': rows, 'style': sid.text if sid is not None else None,
                              'rtl': t.find(A + 'tblPr').get('rtl') in ('1', 'true')})
            elif sh.shape_type == 13:
                items.append({**box, 'kind': 'picture', 'src': f'data:{sh.image.content_type};base64,' + base64.b64encode(sh.image.blob).decode()})
        slides.append({'n': i + 1, 'items': items})
    return {'lang': lang, 'file': path.replace('\\', '/').split('/')[-1], 'w': W / EMU_PT, 'h': H / EMU_PT, 'theme': TH, 'slides': slides}

en, ar, edition, market, folder = sys.argv[1:6]
out = {'edition': edition, 'market': market, 'decks': [deck(en, 'EN'), deck(ar, 'AR')]}
if any(len(d['slides']) < 3 or not any(i['kind'] == 'table' for i in d['slides'][0]['items']) for d in out['decks']):
    sys.exit('a deck has fewer than 3 slides or no tables: not a finished DMW deck')
json.dump(out, open(f'{folder}/templates.json', 'w', encoding='utf-8'), ensure_ascii=False)
with open(f'{folder}/text.txt', 'w', encoding='utf-8') as f:
    for d in out['decks']:
        for s in d['slides']:
            f.write(f"== {d['lang']} slide {s['n']}\n")
            for it in s['items']:
                for r in it.get('rows', []):
                    t = [' / '.join(x for x in (''.join(q['text'] for q in p['runs']).strip() for p in c['paras']) if x) for c in r['cells']]
                    if any(t): f.write(' | '.join(x for x in t if x) + '\n')
print(f'{edition}: {sum(len(d["slides"]) for d in out["decks"])} slides')
