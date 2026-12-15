"""Faults of the 15 Dec 2026 run, so they can't come back: a build with no sector read (K6), no comma left hanging in a
source line, and Corporate news that passes slide 1's bottom margin moving to slide 2 (H3). The rounding and TASI opening
cases are the self-tests of dmw/lib/fmt.py and dmw/lib/tasi_bullet.py.
Works in a throwaway copy of dmw/. Run: python3 dmw/tests/test_deck_faults.py"""
import csv, json, os, re, shutil, subprocess, sys, tempfile
from pptx import Presentation

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
W = tempfile.mkdtemp(prefix='dmw-faults-').replace('\\', '/')
shutil.copytree(f'{REPO}/dmw', f'{W}/dmw', ignore=shutil.ignore_patterns('__pycache__', 'past-editions'))
ENV = dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8')
ED, M = '2026-12-13', '2026-12-10'


def py(*a, ok=True):
    r = subprocess.run([sys.executable, *a], cwd=W, env=ENV, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if ok: assert r.returncode == 0, f"{a[0]} exit {r.returncode}\n{(r.stdout + r.stderr)[-3000:]}"
    return r.stdout


def table(deck, slide, name):
    return [s for s in Presentation(deck).slides[slide].shapes if s.name == name][0]


# 1. TASI read, sectors not read: the build ends, sector rows and the TASI bullet are TK
os.remove(f'{W}/dmw/extracts/{M}/indices-performance-extract.json')
out = py('dmw/build/run.py', ED, M, f'{W}/out')
assert 'sector tables TK: Indices Performance not read' in out, out[-2000:]
h = open(f'{W}/out/index.html', encoding='utf-8').read()
i = h.index('const EDITION='); E = json.loads(h[i + 14:h.index('\n', i)].rstrip().rstrip(';'))
assert E['s1.news.r2c0.p1.0'] == 'TK' and E['s3.tasi.r4c0.0'] == 'TK' and E['s3.tasi.r12c1.0'] == 'TK'

# 2. Source lines: every value kept, no comma left hanging, and the deck ties to the page
for lang in ('en', 'ar'):
    py('dmw/build/pptx_fill.py', f'{W}/out/index.html', f'{W}/out/charts', f'{W}/{lang}.pptx', *(['ar'] if lang == 'ar' else []))
    lines = [c.text_frame.text for r in table(f'{W}/{lang}.pptx', 1, 's2.flow').table.rows for c in r.cells
             if c.text_frame.text.startswith(('Source:', 'المصدر:'))]
    assert len(lines) == 2 and not any(re.search(r'[,،]\s*$', x) for x in lines), lines
tie = py('dmw/build/check_slots.py', f'{W}/out/index.html', M, ED, '--pptx', f'{W}/en.pptx', '--pptx', f'{W}/ar.pptx', ok=False)
assert 'DECK MISMATCH' not in tie and 'deck ' in tie, tie[-2000:]

# 3. Room: long Corporate items leave slide 1 from the bottom up, in order; what passes slide 2 is left out
sys.path.insert(0, f'{W}/dmw/lib'); import text_fit  # noqa: E402
N = f'{W}/dmw/news/{ED}'; os.makedirs(N, exist_ok=True)


def news(n, words):
    shutil.copy2(f'{W}/en.pptx', f'{W}/t.pptx'); shutil.copy2(f'{W}/ar.pptx', f'{W}/t-ar.pptx')
    if os.path.exists(f'{N}/left-out.csv'): os.remove(f'{N}/left-out.csv')
    rows = [dict(slot=f'Economic {k}', slide='1', id=f'e{k}', section='Economic', source='Argaam', text_en='Eco ' * 60, text_ar='خبر ' * 60) for k in (1, 2)]
    rows += [dict(slot=f'Corporate {k}', slide='1' if k <= 3 else '2', id=f'c{k}', section='Corporate', source='Argaam',
                  text_en=f'c{k} ' + 'word ' * words, text_ar=f'c{k} ' + 'كلمة ' * words) for k in range(1, n + 1)]
    with open(f'{N}/picks.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, list(rows[0])); w.writeheader(); w.writerows(rows)
    with open(f'{N}/items.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, ['id', 'title']); w.writeheader(); w.writerows([dict(id=r['id'], title='T ' + r['id']) for r in rows])
    py('dmw/news/insert_news.py', f'{W}/t.pptx', ED, 'en'); py('dmw/news/insert_news.py', f'{W}/t-ar.pptx', ED, 'ar')
    ids = lambda d, s, t, r: re.findall(r'\bc\d+\b', table(d, s, t).table.cell(r, 0).text_frame.text)
    en = ids(f'{W}/t.pptx', 0, 's1.news', 10), ids(f'{W}/t.pptx', 1, 's2.flow', 2)
    assert en == (ids(f'{W}/t-ar.pptx', 0, 's1.news', 10), ids(f'{W}/t-ar.pptx', 1, 's2.flow', 2)), 'Arabic split differs'
    for s, t in ((0, 's1.news'), (1, 's2.flow')):
        sh = table(f'{W}/t.pptx', s, t)
        assert sh.top + text_fit.table_height(sh._element) <= 10.5 * 914400, f'{t} passes the bottom margin'
    left = [r for r in csv.DictReader(open(f'{N}/left-out.csv', encoding='utf-8'))] if os.path.exists(f'{N}/left-out.csv') else []
    return en[0], en[1], left


assert news(5, 20) == (['c1', 'c2', 'c3'], ['c4', 'c5'], []), 'short items must stay where rank.py put them'
s1, s2, left = news(5, 170)
assert len(s1) < 3 and s1 + s2 == ['c1', 'c2', 'c3', 'c4', 'c5'] and not left, (s1, s2, left)
s1, s2, left = news(20, 170)
assert s1 + s2 + [r['id'] for r in reversed(left)] == [f'c{k}' for k in range(1, 21)], (s1, s2, left)
assert left and all(r['reason'] == 'no room' and r['title'] == 'T ' + r['id'] for r in left), left
shutil.rmtree(W, ignore_errors=True)
print('ALL PASS')
