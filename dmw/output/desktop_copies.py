"""Desktop copies (TREE A2b, K3): put the day's files on the Desktop root under fixed dated names.
Names (Saad, 10 Dec 2026), YYYYMMDD = edition date:
  ANB Daily Market Watch - EN YYYYMMDD.pptx / .pdf
  ANB Daily Market Watch - AR YYYYMMDD.pptx / .pdf
  EMAIL MB YYYYMMDD.docx
PDFs are taken from beside each deck (same file stem), as finish_decks*.py writes them.
Before a Desktop copy is replaced, the current one is moved to Desktop/Archive/<edition date>/<HHMMSS>/
(K3.2). An identical file is left alone. Nothing is ever deleted.
Usage: python3 dmw/output/desktop_copies.py <edition date YYYY-MM-DD> <EN deck.pptx> <AR deck.pptx> [<email.docx>] [--desktop DIR]
"""
import filecmp, os, shutil, sys, time

a = sys.argv[1:]
desk = os.path.expanduser('~/Desktop')
if '--desktop' in a:
    i = a.index('--desktop'); desk = a[i + 1]; del a[i:i + 2]
if len(a) < 3: sys.exit(__doc__)
ed, en, ar = a[0], a[1], a[2]; email = a[3] if len(a) > 3 else None
ymd = ed.replace('-', '')
pairs = []
for lang, deck in (('EN', en), ('AR', ar)):
    name = f'ANB Daily Market Watch - {lang} {ymd}'
    pairs.append((deck, f'{name}.pptx'))
    pairs.append((os.path.splitext(deck)[0] + '.pdf', f'{name}.pdf'))
if email: pairs.append((email, f'EMAIL MB {ymd}.docx'))

arc = os.path.join(desk, 'Archive', ed, time.strftime('%H%M%S'))
done, same, missing, archived = [], [], [], []
for src, name in pairs:
    if not os.path.exists(src): missing.append(name); continue
    dst = os.path.join(desk, name)
    if os.path.exists(dst):
        if filecmp.cmp(src, dst, shallow=False): same.append(name); continue
        os.makedirs(arc, exist_ok=True)
        to = os.path.join(arc, name)
        if os.path.exists(to): sys.exit(f'desktop_copies: {to} exists; nothing replaced')
        shutil.move(dst, to); archived.append(name)
    shutil.copy2(src, dst); done.append(name)
print(f'Desktop {desk}: {len(done)} copied, {len(same)} unchanged, {len(archived)} archived to {arc if archived else "-"}')
for n in missing: print(f'  missing: {n} (source not found)')
sys.exit(1 if missing and not done and not same else 0)
