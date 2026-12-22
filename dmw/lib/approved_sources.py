"""Only approved sources may be stated as sources (Atif, 22 Dec 2026, TREE B4.8: "None besides the approved sources can be
stated as sources. No LLM model has any authority to supersede this rule"). The names are fixed here, in code. No prompt, reader, saved
file or model answer can add one; a person changes this file. A deck naming any other source is not delivered:
desktop_copies.py does not copy it and dmw_run.py does not push it.
Usage: python3 dmw/lib/approved_sources.py <deck.pptx> ...     exit 1 when a deck states an unapproved source"""
import re, sys

NAMES = {'Tadawul': ('تداول',), 'Argaam': ('أرقام',), 'Zawya': ('زاوية',), 'Arab News': ('عرب نيوز',), 'Reuters': ('رويترز',),
         'Bloomberg': ('بلومبرغ', 'بلومبيرغ'), 'Investing.com': ('إنفستينغ.كوم',), 'GASTAT': ('الهيئة العامة للإحصاء',),
         'SAMA': ('البنك المركزي السعودي',), 'IMF': ('صندوق النقد الدولي',)}
PLACES = {'global bullet': {'Reuters'},                                                  # TREE F2
          'TASI bullet': {'Tadawul'},                                                    # TREE E
          'news': {'Tadawul', 'Argaam', 'Zawya', 'Arab News'},                           # TREE B2
          'calendars': {'Tadawul', 'Argaam', 'GASTAT', 'SAMA', 'IMF', 'Investing.com'},  # TREE L1, L3
          'results': {'Tadawul', 'Argaam', 'Bloomberg', 'Investing.com'},                # results template
          'slide 3': {'Bloomberg'}}                                                      # template note
EN = {form.lower(): en for en, ar in NAMES.items() for form in (en, *ar)}
A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'


def unapproved(text, place):
    """The parts of a stated source ("Tadawul, Argaam") that are not approved for that place. "?" and "TK" state none."""
    out = []
    for part in re.split(r'[,;،؛|/&]|\band\b', re.sub(r'[\u200e\u200f\u2066-\u2069]', '', text)):
        part = part.strip().strip('.').strip()
        if part in ('', '?', 'TK'): continue
        name = EN.get(part.lower()) or (EN.get(part[1:].strip().lower()) if part.startswith('و') else None)
        if name not in PLACES[place]: out.append(part)
    return out


def check_deck(path):
    """[what is wrong] for one deck: every "Source:" line, and the credit that ends every news bullet."""
    from pptx import Presentation
    bad = []
    for n, s in enumerate(Presentation(path).slides, 1):
        for sh in s.shapes:
            if not sh.has_table: continue
            markets = 0
            for ri, r in enumerate(sh.table.rows):
                for c in r.cells:
                    for p in c.text_frame.paragraphs:
                        t = ''.join(x.text for x in p.runs).strip()
                        m = re.search(r'(?:Sources?|المصدر|المصادر)\s*:\s*(.+?)(?:\.\s{2,}|$)', t)
                        if m:
                            place = 'calendars' if sh.name == 's2.flow' else 'slide 3' if sh.name.startswith('s3') else 'results'
                            bad += [f'slide {n}, source line: "{x}" is not an approved source here' for x in unapproved(m[1], place)]
                        ppr = p._p.find(A + 'pPr')
                        if ppr is None or ppr.find(A + 'buChar') is None or len(t) < 40: continue
                        place = 'news'
                        if sh.name == 's1.news' and ri <= 2:
                            place = ('global bullet', 'TASI bullet')[min(markets, 1)]; markets += 1
                            if place == 'global bullet' and re.match(r'TASI|.{0,12}المؤشر العام', t): place = 'TASI bullet'
                        m = re.search(r'\(([^()]*)\)[\s.]*$', t)
                        if not m: bad.append(f'slide {n}, news bullet with no source: "{t[:60]}..."')
                        else: bad += [f'slide {n}, {place}: "{x}" is not an approved source ("{t[:40]}...")' for x in unapproved(m[1], place)]
    return bad


if __name__ == '__main__':
    rc = 0
    for p in sys.argv[1:]:
        for b in check_deck(p): rc = 1; print(f'ALERT unapproved source in {p}: {b}')
    if not rc: print(f'approved sources only: {len(sys.argv) - 1} deck(s)')
    sys.exit(rc)
