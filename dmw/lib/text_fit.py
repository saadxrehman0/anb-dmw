"""How tall a table row will draw once its text wraps (PowerPoint grows a row to fit its text; the XML only holds
the minimum height). Used to place shapes under a table that grows, such as the Results table under the slide 1
news table on a results day (Saad's Mac test, 11 Dec 2026: the band landed on the economic news).
Text is measured with the deck's own fonts where installed (~/Library/Fonts, /Library/Fonts, Windows Fonts,
dmw/fonts); a missing font falls back to DejaVu Sans, and the estimate errs tall."""
import glob, os
from functools import lru_cache
from PIL import ImageFont

A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
EMU_PT = 12700
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DIRS = [os.path.expanduser('~/Library/Fonts'), '/Library/Fonts', '/System/Library/Fonts',
        os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts'),
        os.path.expanduser('~/AppData/Local/Microsoft/Windows/Fonts'), os.path.join(REPO, 'dmw', 'fonts'),
        '/usr/share/fonts/truetype/dejavu']
KEY = {'arial nova cond': 'arialnovacond', 'segoe ui': 'segoeui', 'anb apercu': 'anbapercu'}


@lru_cache(None)
def font(face, bold, arabic):
    key = KEY.get((face or '').lower(), (face or '').lower().replace(' ', ''))
    if arabic and key == 'anbapercu':
        key = 'apercuarabic'
    files = [f for d in DIRS for f in glob.glob(os.path.join(d, '*')) if os.path.basename(f).lower().replace('-', '').startswith(key)
             and f.lower().endswith(('.ttf', '.otf'))]
    files.sort(key=lambda f: (('bold' in f.lower() or f.lower().endswith('b.ttf')) != bold, len(f)))
    if files:
        return ImageFont.truetype(files[0], 1000), 1.0
    fb = '/usr/share/fonts/truetype/dejavu/DejaVuSans' + ('-Bold' if bold else '') + '.ttf'
    if not os.path.exists(fb):
        return ImageFont.load_default(1000), 1.15         # Windows and Mac have no DejaVu; without a size this measured text 100 times too narrow
    return ImageFont.truetype(fb, 1000), 1.0                 # no scaling: a missing face errs wide, so tall


def is_ar(s):
    return any('\u0600' <= ch <= '\u06ff' for ch in s)


def width_pt(text, face, bold, size_pt):
    ar = is_ar(text)
    f, k = font(face, bold, ar)
    return f.getlength(text) * k * size_pt / 1000


def _first(el, *tags):
    for t in tags:
        x = el.find('.//' + A + t)
        if x is not None:
            return x
    return None


def para_height(p, width_emu, lst=None):
    """Height in EMU of one paragraph: wrapped lines x line spacing, plus space before and after."""
    ppr = p.find(A + 'pPr')
    base = lst.find(A + 'lvl1pPr') if lst is not None else None
    get = lambda tag: (ppr.find(A + tag) if ppr is not None and ppr.find(A + tag) is not None
                       else base.find(A + tag) if base is not None else None)
    marl = int((ppr.get('marL') if ppr is not None and ppr.get('marL') else (base.get('marL') if base is not None else 0)) or 0)
    runs = p.findall(A + 'r')
    text = ''.join(r.findtext(A + 't') or '' for r in runs)
    rpr = runs[0].find(A + 'rPr') if runs else p.find(A + 'endParaRPr')
    defr = base.find(A + 'defRPr') if base is not None else None
    sz = int((rpr.get('sz') if rpr is not None and rpr.get('sz') else (defr.get('sz') if defr is not None else 1000)) or 1000) / 100
    bold = (rpr is not None and rpr.get('b') == '1')
    tf = None
    for src in (rpr, defr):
        if src is not None:
            e = src.find(A + ('cs' if is_ar(text) else 'latin'))
            if e is not None:
                tf = e.get('typeface'); break
    ls = get('lnSpc')
    if ls is not None and ls.find(A + 'spcPts') is not None:
        line = int(ls.find(A + 'spcPts').get('val')) / 100
    elif ls is not None and ls.find(A + 'spcPct') is not None:
        line = sz * 1.2 * int(ls.find(A + 'spcPct').get('val')) / 100000
    else:
        line = sz * 1.2
    sp = 0
    for tag in ('spcBef', 'spcAft'):
        e = get(tag)
        if e is not None and e.find(A + 'spcPts') is not None:
            sp += int(e.find(A + 'spcPts').get('val')) / 100
    avail = max(1, (width_emu - marl) / EMU_PT)
    lines, cur = 1, 0.0
    space = width_pt(' ', tf, bold, sz)
    for w in text.split():
        ww = width_pt(w, tf, bold, sz)
        if cur and cur + space + ww > avail:
            lines += 1; cur = ww
        else:
            cur = cur + (space if cur else 0) + ww
    return int((lines * line + sp) * EMU_PT)


def row_height(tr, col_widths):
    """Drawn height in EMU of a table row: the tallest cell, never less than the row's own minimum."""
    h = int(tr.get('h'))
    ci = 0
    for tc in tr.findall(A + 'tc'):
        span = int(tc.get('gridSpan', 1))
        w = sum(col_widths[ci:ci + span]); ci += span
        if tc.get('hMerge') or tc.get('vMerge'):
            continue
        pr = tc.find(A + 'tcPr')
        mar = lambda k, d: int(pr.get(k, d)) if pr is not None else d
        body = tc.find(A + 'txBody')
        if body is None:
            continue
        lst = body.find(A + 'lstStyle')
        ps = body.findall(A + 'p')
        if not any((p.findtext('.//' + A + 't') or '').strip() for p in ps):
            continue
        inner = w - mar('marL', 91440) - mar('marR', 91440)
        need = sum(para_height(p, inner, lst) for p in ps) + mar('marT', 45720) + mar('marB', 45720)
        h = max(h, need)
    return h


def table_height(tbl_el, rows=None):
    """Drawn height in EMU of a table (graphicFrame or a:tbl element), or of its rows[:n] when rows is given."""
    tbl = tbl_el if tbl_el.tag == A + 'tbl' else tbl_el.find('.//' + A + 'tbl')
    cols = [int(g.get('w')) for g in tbl.find(A + 'tblGrid').findall(A + 'gridCol')]
    trs = tbl.findall(A + 'tr')
    return sum(row_height(tr, cols) for tr in (trs if rows is None else trs[:rows]))
