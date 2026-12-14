"""Mac version of the PowerPoint finish step (dmw/output/finish_decks.py picks it), for PowerPoint for Mac 16.x through osascript.
Does what finish_decks_windows.py does with PowerPoint COM, so the deck fonts render exactly:
  1. insert the Technicals slides (4 and 5) from Saad's Technicals PPT after slide 3,
  2. save the finished deck (.pptx) and a PDF into the out dir.
IF the Technicals file is missing: slides 4 and 5 are not inserted and the run lists it (TREE R1.4, A2b).

How it differs from the COM version (PowerPoint for Mac's AppleScript has no InsertFromFile):
  - each Technicals slide is copied and pasted after slide 3 ("copy object" / "paste object"). Like
    InsertFromFile, a pasted slide takes the deck's theme. The clipboard is saved first and put back after.
  - PowerPoint for Mac is sandboxed: the deck and Technicals are copied to a staging folder in Office's
    shared container (PowerPoint writes there without asking), finished there and moved to the out dir.
    DMW_FINISH_STAGE overrides the folder. The input files are never opened or changed.
  - only the files this script opened are closed; presentations already open are left alone. PowerPoint is
    quit at the end only if this script started it and nothing else is open.
Usage: python3 dmw/output/finish_decks_mac.py <built deck.pptx> <technicals.pptx or -> <out dir> [--tech-slides 4-5]"""
import argparse, os, shutil, subprocess, sys, tempfile, time

STAGE = os.environ.get('DMW_FINISH_STAGE') or os.path.expanduser(
    '~/Library/Group Containers/UBF8T346G9.Office/claude-work/finish-stage')

# argv: deck, tech ('' = none), lo, hi, pdf path. Returns the deck's slide count before and after.
FINISH_AS = r'''
on findPres(f)
  tell application "Microsoft PowerPoint"
    repeat with i from 1 to count of presentations
      if full name of presentation i is f then return presentation i
    end repeat
  end tell
  error "did not open: " & f
end findPres

-- closes the file at path f if it is open, by its path (references to "presentation i" shift when one closes)
on closeIfOpen(f)
  if f is "" then return
  tell application "Microsoft PowerPoint"
    repeat with i from (count of presentations) to 1 by -1
      try
        if full name of presentation i is f then close presentation i saving no
      end try
    end repeat
  end tell
end closeIfOpen

on run argv
  set d to item 1 of argv
  set t to item 2 of argv
  set lo to (item 3 of argv) as integer
  set hi to (item 4 of argv) as integer
  set pdf to item 5 of argv
  set p to missing value
  set tp to missing value
  tell application "Microsoft PowerPoint"
    launch
    repeat 60 times
      try
        count of presentations
        exit repeat
      on error
        delay 0.5
      end try
    end repeat
    try
      -- the Technicals file is opened first so that the deck, opened last, is the window in front:
      -- PowerPoint pastes into the front window ("activate" of a document window does not move it).
      if t is not "" then
        open (POSIX file t)
        set tp to my findPres(t)
      end if
      open (POSIX file d)
      set p to my findPres(d)
      set n0 to count of slides of p
      if t is not "" then
        if n0 is not 3 then error "built deck has " & n0 & " slides, expected 3: nothing inserted, nothing deleted"
        set w to document window 1 of p
        repeat with k from lo to hi
          set nb to count of slides of p
          copy object slide k of tp
          delay 0.3
          if full name of presentation of active window is not d then error "deck window is not in front: paste stopped"
          go to slide (view of w) number (3 + k - lo)
          paste object (view of w)
          delay 0.3
          if (count of slides of p) is not (nb + 1) then error "paste of Technicals slide " & k & " did not add a slide"
        end repeat
        my closeIfOpen(t)
        set tp to missing value
        set p to my findPres(d)
      end if
      set n1 to count of slides of p
      save p in (POSIX file pdf) as save as PDF
      set p to my findPres(d)
      save p
      my closeIfOpen(d)
      return (n0 as text) & " " & (n1 as text)
    on error m number e
      my closeIfOpen(t)
      my closeIfOpen(d)
      error m number e
    end try
  end tell
end run
'''

# Save every item and type on the general pasteboard to a folder, or put them back from it.
CLIP_JXA = r'''
ObjC.import("AppKit");
function run(argv) {
  var mode = argv[0], dir = argv[1], pb = $.NSPasteboard.generalPasteboard, fm = $.NSFileManager.defaultManager;
  if (mode === "save") {
    var items = pb.pasteboardItems, n = items.isNil() ? 0 : items.count, saved = [];
    for (var i = 0; i < n; i++) {
      var it = items.objectAtIndex(i), ts = it.types, types = [];
      for (var j = 0; j < ts.count; j++) {
        var ty = ts.objectAtIndex(j), data = it.dataForType(ty);
        if (data.isNil()) continue;
        var f = dir + "/" + i + "_" + j;
        data.writeToFileAtomically(f, true);
        types.push([ty.js, f]);
      }
      saved.push(types);
    }
    $(JSON.stringify(saved)).writeToFileAtomicallyEncodingError(dir + "/clip.json", true, $.NSUTF8StringEncoding, null);
    return n;
  }
  var saved = JSON.parse($.NSString.stringWithContentsOfFileEncodingError(dir + "/clip.json", $.NSUTF8StringEncoding, null).js);
  pb.clearContents;
  var out = $.NSMutableArray.array;
  saved.forEach(function (types) {
    var it = $.NSPasteboardItem.alloc.init;
    types.forEach(function (t) { it.setDataForType($.NSData.dataWithContentsOfFile(t[1]), t[0]); });
    out.addObject(it);
  });
  if (out.count) pb.writeObjects(out);
  return saved.length;
}
'''


def osa(args, timeout=300, js=False):
    r = subprocess.run(['osascript'] + (['-l', 'JavaScript'] if js else []) + args,
                       capture_output=True, text=True, timeout=timeout, encoding='utf-8', errors='replace')
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip())
    return r.stdout.strip()


def powerpoint_running():
    return subprocess.run(['pgrep', '-xq', 'Microsoft PowerPoint']).returncode == 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('deck'); ap.add_argument('tech'); ap.add_argument('out')
    ap.add_argument('--tech-slides', default='4-5', help='slide range in the Technicals file; a 2-slide file uses 1-2')
    a = ap.parse_args()
    if sys.platform != 'darwin':
        sys.exit('finish_decks_mac.py runs on the Mac only (needs PowerPoint for Mac); use finish_decks_windows.py on Windows')
    if not any(os.path.isdir(os.path.join(d, 'Microsoft PowerPoint.app')) for d in ('/Applications', os.path.expanduser('~/Applications'))):
        # without this, macOS shows a "Where is Microsoft PowerPoint?" window and the step hangs until its time-out
        print(f'FAIL {os.path.basename(a.deck)}: Microsoft PowerPoint is not installed in Applications; decks stay as built, no PDF')
        sys.exit(1)
    from pptx import Presentation

    deck, out = os.path.abspath(a.deck), os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    stem = os.path.splitext(os.path.basename(deck))[0]
    note, lo, hi, tech = [], 0, 0, ''
    if a.tech != '-' and os.path.exists(a.tech):
        n = len(Presentation(a.tech).slides)
        lo, hi = (int(x) for x in a.tech_slides.split('-'))
        if n == 2: lo, hi = 1, 2
        if hi > n:
            note.append(f'Technicals file has {n} slides, asked for {lo}-{hi}: not inserted (TK)')
        else:
            tech = os.path.abspath(a.tech)
    else:
        note.append('Technicals file not given: slides 4 and 5 not inserted (TK, TREE R1.4)')

    os.makedirs(STAGE, exist_ok=True)
    stage = tempfile.mkdtemp(prefix=stem + ' ', dir=STAGE)   # a folder of its own: two runs never collide
    s_deck, s_pdf = os.path.join(stage, stem + '.pptx'), os.path.join(stage, stem + '.pdf')
    shutil.copy2(deck, s_deck)
    s_tech = ''
    if tech:
        s_tech = os.path.join(stage, 'technicals.pptx'); shutil.copy2(tech, s_tech)
    clip = tempfile.mkdtemp(prefix='clip ', dir=stage)
    was_running = powerpoint_running()
    try:
        if s_tech:
            osa(['-e', CLIP_JXA, 'save', clip], js=True)
        try:
            n0, n1 = osa(['-e', FINISH_AS, s_deck, s_tech, str(lo), str(hi), s_pdf]).split()
        finally:
            if s_tech:
                osa(['-e', CLIP_JXA, 'restore', clip], js=True)
        if s_tech:
            note.append(f'Technicals slides {lo}-{hi} inserted as slides 4-{4 + hi - lo} ({n0} -> {n1} slides)')
        for _ in range(60):                      # PowerPoint may finish writing the PDF after it returns
            if os.path.exists(s_pdf) and os.path.getsize(s_pdf) > 0: break
            time.sleep(0.5)
        pptx, pdf = os.path.join(out, stem + '.pptx'), os.path.join(out, stem + '.pdf')
        shutil.move(s_deck, pptx); shutil.move(s_pdf, pdf)
        note.append(f'saved {pptx} and {pdf}')
    except Exception as e:
        print('\n'.join(note))
        sys.exit(f'FAIL {stem}: {e}')
    finally:
        shutil.rmtree(stage, ignore_errors=True)
        if not was_running and powerpoint_running():
            subprocess.run(['osascript', '-e',
                            'tell application "Microsoft PowerPoint" to if (count of presentations) is 0 then quit'])
    print('\n'.join(note))


if __name__ == '__main__':
    main()
