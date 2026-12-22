"""Only approved sources may be stated (TREE B4.8, Atif, 22 Dec 2026). Usage: python3 dmw/tests/test_approved_sources.py"""
import os, sys, tempfile
sys.path.insert(0, 'dmw/lib')
import approved_sources as a
from pptx import Presentation
bad = 0


def ok(what, got, want):
    global bad
    print('PASS' if got == want else 'FAIL', what, '' if got == want else f'\n  got  {got}\n  want {want}'); bad += got != want


u = a.unapproved
ok('22 Dec line', u('GASTAT; IMF ARC unreadable, Investing.com (US + KSA)', 'calendars'), ['IMF ARC unreadable', 'Investing.com (US + KSA)'])
ok('approved calendar lines', u('Tadawul, Argaam', 'calendars') + u('الهيئة العامة للإحصاء، وإنفستينغ.كوم', 'calendars'), [])
ok('news: the four only', [u(s, 'news') for s in ('Arab News', 'زاوية', 'SPA', 'GASTAT', 'Reuters')], [[], [], ['SPA'], ['GASTAT'], ['Reuters']])
ok('Global bullet: Reuters only', [u(s, 'global bullet') for s in ('Reuters', 'رويترز', 'Bloomberg', 'Reuters, Bloomberg')], [[], [], ['Bloomberg'], ['Bloomberg']])
ok('a missing value states no source', u('?', 'calendars') + u('TK', 'calendars'), [])
for lang, old, new in (('EN', 'Bloomberg', 'ChatGPT'), ('AR', 'بلومبرغ', 'مصدر آخر')):          # a real deck, then one changed word
    p = f'dmw/templates/results/DMW Template - {lang} - Results.pptx'
    ok(f'{lang} results template is clean', a.check_deck(p), [])
    d = Presentation(p); n = 0
    for s in d.slides:
        for sh in s.shapes:
            for r in (sh.table.rows if sh.has_table else ()):
                for c in r.cells:
                    for q in c.text_frame.paragraphs:
                        t = ''.join(x.text for x in q.runs)
                        if not n and old in t and ('Source:' in t or 'المصدر:' in t):
                            q.runs[0].text = t.replace(old, new, 1); n = 1
                            for x in q.runs[1:]: x.text = ''
    f = os.path.join(tempfile.mkdtemp(), 'd.pptx'); d.save(f)
    ok(f'{lang}: one unapproved name is caught', (n, len(a.check_deck(f))), (1, 1))
print('ALL PASS' if not bad else f'{bad} FAILED'); sys.exit(bool(bad))
