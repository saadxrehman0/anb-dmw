"""Desktop copies (TREE A2b, K3): put the day's files on the Desktop root under fixed dated names.
Names (Saad, 14 Dec 2026: every name ends with " - YYYYMMDD", built by dmw/lib/names.py), YYYYMMDD = edition date:
  ANB Daily Market Watch - EN - YYYYMMDD.pptx / .pdf
  ANB Daily Market Watch - AR - YYYYMMDD.pptx / .pdf
  EMAIL MB - YYYYMMDD.docx
PDFs are taken from beside each deck (same file stem), as finish_decks*.py writes them.
Before a Desktop copy is replaced, the current one is moved to Desktop/Archive/<edition date>/<HHMMSS>/
(K3.2). An identical file is left alone. Nothing is ever deleted.

Saad's edits (TREE A2b "Working on Saad's file", audit B-03, 13 Dec 2026):
  - Every deck the run puts on the Desktop is also kept, as the run built it (before Saad's edits went in), as
    Desktop/Archive/<edition date>/last-run-copy/<name>. Saad's edits = his Desktop file minus that copy, so they
    are found again at every step, since each step rebuilds the run's deck.
  - IF the Desktop deck differs from that last copy, Saad edited it: his edits are laid onto the run's new deck
    (dmw/output/keep_edits.py) and the source deck is rewritten with them, so later steps (PDFs, email) use it.
  - IF the Desktop deck is open or locked (a "~$" lock file beside it, or lsof shows it open): the run's deck goes
    beside it as "ANB Daily Market Watch - EN run copy - YYYYMMDD.pptx" with an ALERT, and its PDF the same way.
    When his file is closed, the next copy merges again onto his file (the run's additions are in its new deck, so
    nothing in the run copy is lost); the run copy files then move to the Archive.
  - IF he added or removed slides, nothing can be merged: run copy + ALERT.
  - IF only his English changed, K2 (rewrite the Arabic twin) is NOT done here: ALERT names the slide.
The source deck itself is rewritten with Saad's edits (the run's own deck kept as <deck>.raw.pptx). At finals the
deck step (dmw_run decks) runs this before finish_decks makes the PDFs, so the final PDFs carry his edits.
Usage: python3 dmw/output/desktop_copies.py <edition date YYYY-MM-DD> <EN deck.pptx> <AR deck.pptx> [<email.docx>]
       [--desktop DIR]
"""
import filecmp, glob, os, shutil, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'lib'))
import approved_sources, keep_edits, machine, names

machine.utf8_console()

a = sys.argv[1:]
desk = machine.desktop()
if '--desktop' in a:
    i = a.index('--desktop'); desk = a[i + 1]; del a[i:i + 2]
if len(a) < 3: sys.exit(__doc__)
ed, en, ar = a[0], a[1], a[2]; email = a[3] if len(a) > 3 else None
ymd = ed.replace('-', '')
lastdir = os.path.join(desk, 'Archive', ed, 'last-run-copy')
arc = os.path.join(desk, 'Archive', ed, time.strftime('%H%M%S'))


def alert(m):
    print(f'ALERT: {m}')


def locked(path):
    d, b = os.path.split(path)
    if os.path.exists(os.path.join(d, '~$' + b)):
        return True
    if machine.IS_WIN:                               # Windows: an open Office file cannot be opened for writing
        try:
            open(path, 'r+b').close(); return False
        except PermissionError:
            return True
        except OSError:
            return False
    try:
        return subprocess.run(['lsof', '-t', path], capture_output=True, timeout=20).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def stash(path, name):
    """Move a Desktop file into this step's Archive folder (K3.2)."""
    os.makedirs(arc, exist_ok=True)
    to = os.path.join(arc, name)
    if os.path.exists(to): sys.exit(f'desktop_copies: {to} exists; nothing replaced')
    shutil.move(path, to)


# 1. Saad's edits onto the run's decks
side = {}                                            # deck name -> True when the run's copy must go to "-run"
for lang, deck in (('EN', en), ('AR', ar)):
    name = names.deck(lang, ymd)
    dst, last = os.path.join(desk, name), os.path.join(lastdir, name)
    if os.path.exists(deck[:-5] + '.raw.pptx'): os.remove(deck[:-5] + '.raw.pptx')   # the run's own stale work file
    if not (os.path.exists(deck) and os.path.exists(dst) and os.path.exists(last)) or filecmp.cmp(dst, last, shallow=False):
        continue                                     # no Desktop file yet, or Saad has not changed it
    if locked(dst):
        side[name] = True
        alert(f'{name} is open on the Desktop: the run saves its copy as "{names.deck(lang, ymd, run_copy=True)}" beside it; close yours and the next step merges')
        continue
    tmp = deck + '.merged.pptx'
    notes = keep_edits.merge(deck, dst, last, tmp)
    if notes is None:
        side[name] = True
        alert(f'{name}: you added or removed slides, so the run cannot merge; its copy is saved as "{names.deck(lang, ymd, run_copy=True)}" beside yours')
        continue
    shutil.copy2(deck, deck[:-5] + '.raw.pptx')      # the run's own deck: the next step's "last copy" (Saad's edits = Desktop - this)
    os.replace(tmp, deck)
    print(f'{name}: {len(notes)} of Saad\'s edits kept')
    for n in notes: print(f'  {n}')
    if lang == 'EN' and any('kept Saad' in n for n in notes):
        alert(f'{name}: you edited the English; K2 (match the Arabic twin) is not automatic yet, check the AR deck')

# 2. Approved sources only (Atif, 22 Dec 2026, TREE B4.8): a deck stating any other source is not delivered
bad = [(p, b) for p in (en, ar) if os.path.exists(p) for b in approved_sources.check_deck(p)]
for p, b in bad: alert(f'unapproved source in {os.path.basename(p)}: {b}')
if bad:
    alert('nothing copied to the Desktop: only approved sources may be stated (TREE B4.8)'); sys.exit(2)

# 3. Copies
pairs = []
for lang, deck in (('EN', en), ('AR', ar)):
    name = names.deck(lang, ymd)
    run = side.get(name)
    pairs.append((deck, names.deck(lang, ymd, run_copy=bool(run)), None if run else name))
    pairs.append((os.path.splitext(deck)[0] + '.pdf', names.deck(lang, ymd, 'pdf', run_copy=bool(run)), None))
if email: pairs.append((email, names.email(ymd), None))

done, same, missing, archived = [], [], [], []
for src, name, keep in pairs:
    if not os.path.exists(src): missing.append(name); continue
    dst = os.path.join(desk, name)
    if os.path.exists(dst):
        if filecmp.cmp(src, dst, shallow=False): same.append(name); continue
        try:
            stash(dst, name); archived.append(name)
        except PermissionError:                      # Windows: the file is open in PowerPoint, Word or a PDF viewer
            alert(f'{name} is open on the Desktop and was not replaced: close it; the next step replaces it'); continue
    shutil.copy2(src, dst); done.append(name)
    if keep:                                         # Saad's file now holds the run's copy: remember it, retire "-run"
        raw = src[:-5] + '.raw.pptx'
        os.makedirs(lastdir, exist_ok=True); shutil.copy2(raw if os.path.exists(raw) else src, os.path.join(lastdir, keep))
        rc = names.deck(keep.split(' - ')[1], ymd, run_copy=True)[:-5]
        for r in glob.glob(os.path.join(desk, rc + '.p*')):
            stash(r, os.path.basename(r)); archived.append(os.path.basename(r))
print(f'Desktop {desk}: {len(done)} copied, {len(same)} unchanged, {len(archived)} archived to {arc if archived else "-"}')
for n in missing: print(f'  missing: {n} (source not found)')
sys.exit(1 if missing and not done and not same else 0)
