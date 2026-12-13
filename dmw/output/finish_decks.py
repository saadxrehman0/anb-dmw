"""Office PC BACKUP finish after pptx_fill.py (TREE R1.4, A2b: the Mac finishes with finish_decks_mac.py; the PC
only if the Mac fails, Saad 10 Dec 2026 10:04 PM PKT).
Drives PowerPoint itself (so the deck fonts render exactly) to:
  1. insert the Technicals slides (4 and 5) unchanged from Saad's Technicals PPT after slide 3,
  2. save the finished deck (.pptx) and a PDF beside it.
IF the Technicals file is missing: slides 4 and 5 are not inserted and the run lists it (TREE R1.4, A2b).
Windows only (PowerPoint COM via pywin32: pip install --user pywin32). Tested on the office PC
10 Dec 2026 (Technicals slides 4-5, 5-page PDFs).
Usage: python dmw/output/finish_decks.py <built deck.pptx> <technicals.pptx or -> <out dir> [--tech-slides 4-5]
  e.g. python dmw/output/finish_decks.py out/en.pptx dmw/audit/data/2026-12-10/dmw-technicals-en.pptx out"""
import argparse, os, sys

ap = argparse.ArgumentParser()
ap.add_argument('deck'); ap.add_argument('tech'); ap.add_argument('out')
ap.add_argument('--tech-slides', default='4-5', help='slide range in the Technicals file; a 2-slide file uses 1-2')
a = ap.parse_args()
if os.name != 'nt':
    sys.exit('finish_decks.py runs on the office PC only (needs PowerPoint)')
import win32com.client  # noqa: E402

deck, out = os.path.abspath(a.deck), os.path.abspath(a.out)
os.makedirs(out, exist_ok=True)
stem = os.path.splitext(os.path.basename(deck))[0]
pp = win32com.client.Dispatch('PowerPoint.Application')
p = pp.Presentations.Open(deck, ReadOnly=False, Untitled=False, WithWindow=False)
note = []
try:
    if a.tech != '-' and os.path.exists(a.tech):
        t = pp.Presentations.Open(os.path.abspath(a.tech), ReadOnly=True, Untitled=False, WithWindow=False)
        n = t.Slides.Count; t.Close()
        lo, hi = (int(x) for x in a.tech_slides.split('-'))
        if n == 2: lo, hi = 1, 2
        if hi > n:
            note.append(f'Technicals file has {n} slides, asked for {lo}-{hi}: not inserted (TK)')
        else:
            if p.Slides.Count != 3:
                sys.exit(f'built deck has {p.Slides.Count} slides, expected 3: nothing inserted, nothing deleted')
            p.Slides.InsertFromFile(os.path.abspath(a.tech), 3, lo, hi)
            note.append(f'Technicals slides {lo}-{hi} inserted as slides 4-5')
    else:
        note.append('Technicals file not given: slides 4 and 5 not inserted (TK, TREE R1.4)')
    pptx = os.path.join(out, stem + '.pptx'); pdf = os.path.join(out, stem + '.pdf')
    p.SaveAs(pptx)
    p.SaveAs(pdf, 32)                                    # 32 = ppSaveAsPDF
    note.append(f'saved {pptx} and {pdf}')
finally:
    p.Close()
print('\n'.join(note))
