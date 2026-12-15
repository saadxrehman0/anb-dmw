"""Fixed-position reader for the v1 (old) DMW template, final decks only.

Deterministic: every decision below is a fixed rule on shape type, slide,
position or printed header text. No model judgment is used anywhere.
"""
import re
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

EMU = 914400.0

# Printed section headers (EN and AR) -> section box
HEADERS = {
    'markets performance & news': 'MKT', 'أداء الأسواق/الأخبار': 'MKT',
    'major economic/sector news': 'ECO', 'أخبار اقتصادية/قطاعية رئيسية': 'ECO',
    'major corporate news': 'CORP', 'أهم أخبار الشركات': 'CORP',
}
BOX_SECTION = {'ECO': 'Economic', 'CORP': 'Corporate'}


def norm(t):
    """Collapse whitespace; used for matching only (stored text keeps its words exactly)."""
    return re.sub(r'\s+', ' ', (t or '').replace('\u200f', '').replace('\u200e', '').replace('\u200b', '').replace('\ufeff', '')).strip()


def walk(shapes):
    for sh in shapes:
        if sh.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from walk(sh.shapes)
        else:
            yield sh


def geom(sh):
    return ((sh.top or 0) / EMU, (sh.left or 0) / EMU, (sh.width or 0) / EMU, (sh.height or 0) / EMU)


def paragraphs(sh):
    out = []
    for p in sh.text_frame.paragraphs:
        t = norm(p.text.replace('\v', ' '))
        if t:
            out.append(t)
    return out


def table_rows(sh):
    return [[norm(c.text) for c in r.cells] for r in sh.table.rows]


def is_table(sh):
    return getattr(sh, 'has_table', False) and sh.has_table


def read_deck(path, lang):
    """Return a dict with everything the reader takes from one deck."""
    prs = Presentation(path)
    slides = list(prs.slides)
    out = {'lang': lang, 'boxes': [], 'tables': [], 'texts': [], 'all_fragments': []}
    for si, s in enumerate(slides[:3], 1):
        heads, bodies = [], []
        for sh in walk(s.shapes):
            top, left, w, h = geom(sh)
            if is_table(sh):
                rows = table_rows(sh)
                out['tables'].append({'slide': si, 'top': top, 'left': left, 'w': w, 'rows': rows})
                for ri, r in enumerate(rows):
                    for ci, c in enumerate(r):
                        if c:
                            out['all_fragments'].append((si, f'table@{top:.2f},{left:.2f}', c))
                continue
            if not sh.has_text_frame:
                continue
            paras = paragraphs(sh)
            for p in paras:
                out['all_fragments'].append((si, f'text@{top:.2f},{left:.2f}', p))
            if not paras:
                continue
            full = norm(' '.join(paras))
            key = HEADERS.get(full.lower())
            if key and si <= 2:
                heads.append((top, key))
            elif si <= 2 and w > 5.0 and len(full) > 30 and (si == 2 or top > 5.0):
                bodies.append((top, paras))
            else:
                out['texts'].append({'slide': si, 'top': top, 'left': left, 'w': w, 'paras': paras})
        bodies.sort(key=lambda b: b[0])
        for bi, (top, paras) in enumerate(bodies, 1):
            if si == 2:
                box = 'CORP'          # only corporate news continues onto slide 2
            else:
                above = [hh for hh in heads if hh[0] < top + 0.05]
                box = max(above)[1] if above else None
            out['boxes'].append({'slide': si, 'top': top, 'box': box, 'idx': bi, 'paras': paras})
    return out


# ---------- printed date ----------
EN_MONTHS = {m: i for i, m in enumerate(['January', 'February', 'March', 'April', 'May', 'June', 'July',
                                         'August', 'September', 'October', 'November', 'December'], 1)}
AR_MONTHS = {'يناير': 1, 'فبراير': 2, 'مارس': 3, 'أبريل': 4, 'ابريل': 4, 'مايو': 5, 'يونيو': 6, 'يوليو': 7,
             'أغسطس': 8, 'اغسطس': 8, 'سبتمبر': 9, 'أكتوبر': 10, 'اكتوبر': 10, 'نوفمبر': 11, 'ديسمبر': 12}
AR_DIGITS = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')


def printed_date(deck):
    for t in deck['texts']:
        if t['slide'] != 1:
            continue
        s = ' '.join(t['paras'])
        if deck['lang'] == 'EN':
            m = re.search(r'(?:Sunday|Monday|Tuesday|Wednesday|Thursday|Friday|Saturday),\s+([A-Z][a-z]+)\s+(\d{1,2}),\s+(\d{4})', s)
            if m and m.group(1) in EN_MONTHS:
                return f'{int(m.group(3)):04d}-{EN_MONTHS[m.group(1)]:02d}-{int(m.group(2)):02d}', s
        else:
            s2 = s.translate(AR_DIGITS)
            m = re.search(r'(\d{1,2})\s*([^\s\d,،]+)\s*[,،]?\s*(\d{4})', s2)
            if m and m.group(2) in AR_MONTHS:
                return f'{int(m.group(3)):04d}-{AR_MONTHS[m.group(2)]:02d}-{int(m.group(1)):02d}', s
    return None, None


# ---------------------------------------------------------------- pairing
CODE = re.compile(r'\(([A-Z0-9][A-Z0-9&.\-]*)\s+AB\)')
SOURCE = re.compile(r'\(([^()]{2,60})\)\s*\.?\s*$')


def first_code(t):
    m = CODE.search(t or '')
    return m.group(1) if m else None


def source_of(t):
    m = SOURCE.search(t or '')
    if m and not m.group(1).endswith(' AB'):
        return m.group(1).strip()
    return None


def pair_by_code(en_list, ar_list):
    """Pair EN and AR bullets. Same Bloomberg code -> pair (even if order differs).
    Bullets without a code pair by position among the leftovers. Fixed rule, no judgment."""
    ar_left = list(range(len(ar_list)))
    match = {}
    for i, e in enumerate(en_list):
        c = first_code(e[2])
        if not c:
            continue
        for j in ar_left:
            if first_code(ar_list[j][2]) == c:
                match[i] = j; ar_left.remove(j); break
    out = []
    for i, e in enumerate(en_list):
        if i in match:
            out.append((e, ar_list[match[i]], 'code' if match[i] == i else 'code_moved'))
        else:
            out.append((e, None, None))
    # fill unmatched EN with leftover AR in order
    for k, (e, a, how) in enumerate(out):
        if a is None and ar_left:
            j = ar_left.pop(0)
            out[k] = (e, ar_list[j], 'position')
    for j in ar_left:
        out.append((None, ar_list[j], 'ar_only'))
    return out
