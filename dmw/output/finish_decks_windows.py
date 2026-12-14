"""Windows version of the PowerPoint finish step (TREE R1.4, A2b), after pptx_fill.py. The Mac version is
finish_decks_mac.py; dmw/output/finish_decks.py picks the right one for the machine.
Drives PowerPoint itself through COM (so the deck fonts render exactly) to:
  1. insert the Technicals slides (4 and 5) unchanged from Saad's Technicals PPT after slide 3,
  2. save the finished deck (.pptx) and a PDF into the out dir.
IF the Technicals file is missing: slides 4 and 5 are not inserted and the run lists it (TREE R1.4, A2b).
Same contract as the Mac version: the input files are never changed (PowerPoint works on a staged copy); only the
files this script opened are closed; PowerPoint is quit at the end only if nothing was open when it started; any
failure prints a line starting FAIL and exits 1.
Needs PowerPoint and pywin32 (pip install pywin32), and a signed-in desktop session: PowerPoint cannot be driven
from a scheduled task set to "run whether the user is logged on or not".
An earlier form of this script was tested on the office PC on 10 Dec 2026 (Technicals slides 4-5, 5-page PDFs).
This form (staged copy, FAIL line, PDF wait) was written on 14 Dec 2026 and is NOT yet tested on a Windows machine:
dmw/ops/preflight.py --build runs it once so a fault shows before the first edition.
Usage: python dmw/output/finish_decks_windows.py <built deck.pptx> <technicals.pptx or -> <out dir> [--tech-slides 4-5]"""
import argparse, os, shutil, sys, tempfile, time

ap = argparse.ArgumentParser()
ap.add_argument('deck'); ap.add_argument('tech'); ap.add_argument('out')
ap.add_argument('--tech-slides', default='4-5', help='slide range in the Technicals file; a 2-slide file uses 1-2')
a = ap.parse_args()
for s in (sys.stdout, sys.stderr):
    s.reconfigure(encoding='utf-8', errors='replace')
if os.name != 'nt':
    sys.exit('finish_decks_windows.py runs on Windows only (needs PowerPoint); use finish_decks_mac.py on a Mac')
stem = os.path.splitext(os.path.basename(a.deck))[0]
try:
    import win32com.client
except ImportError:
    print(f'FAIL {stem}: pywin32 is not installed (pip install pywin32)'); sys.exit(1)

out = os.path.abspath(a.out)
os.makedirs(out, exist_ok=True)
stage = tempfile.mkdtemp(prefix='dmw-finish-')
deck = os.path.join(stage, stem + '.pptx'); shutil.copy2(os.path.abspath(a.deck), deck)
tech = ''
if a.tech != '-' and os.path.exists(a.tech):
    tech = os.path.join(stage, 'technicals.pptx'); shutil.copy2(os.path.abspath(a.tech), tech)
pptx, pdf = os.path.join(stage, 'out', stem + '.pptx'), os.path.join(stage, 'out', stem + '.pdf')
os.makedirs(os.path.dirname(pptx))
note, pp, p, was_empty = [], None, None, False
try:
    pp = win32com.client.Dispatch('PowerPoint.Application')
    was_empty = pp.Presentations.Count == 0
    p = pp.Presentations.Open(deck, ReadOnly=False, Untitled=False, WithWindow=False)
    if tech:
        t = pp.Presentations.Open(tech, ReadOnly=True, Untitled=False, WithWindow=False)
        n = t.Slides.Count; t.Close()
        lo, hi = (int(x) for x in a.tech_slides.split('-'))
        if n == 2:
            lo, hi = 1, 2
        if hi > n:
            note.append(f'Technicals file has {n} slides, asked for {lo}-{hi}: not inserted (TK)')
        elif p.Slides.Count != 3:
            raise RuntimeError(f'built deck has {p.Slides.Count} slides, expected 3: nothing inserted, nothing deleted')
        else:
            p.Slides.InsertFromFile(tech, 3, lo, hi)
            note.append(f'Technicals slides {lo}-{hi} inserted as slides 4-5')
    else:
        note.append('Technicals file not given: slides 4 and 5 not inserted (TK, TREE R1.4)')
    p.SaveAs(pptx)
    p.SaveAs(pdf, 32)                                    # 32 = ppSaveAsPDF
    for _ in range(120):                                 # the PDF is written a moment after SaveAs returns
        if os.path.exists(pdf) and os.path.getsize(pdf) > 0:
            break
        time.sleep(0.5)
    else:
        raise RuntimeError('PowerPoint did not write the PDF within 60 seconds')
    p.Close(); p = None
    for f in (pptx, pdf):
        shutil.copy2(f, os.path.join(out, os.path.basename(f)))
    note.append(f'saved {os.path.join(out, stem + ".pptx")} and {os.path.join(out, stem + ".pdf")}')
except Exception as e:  # noqa: BLE001
    print('\n'.join(note))
    print(f'FAIL {stem}: {e}')
    sys.exit(1)
finally:
    try:
        if p is not None:
            p.Close()
        if pp is not None and was_empty and pp.Presentations.Count == 0:
            pp.Quit()
    except Exception:  # noqa: BLE001
        pass
    shutil.rmtree(stage, ignore_errors=True)
print('\n'.join(note))
