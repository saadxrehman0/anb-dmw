"""first_out.py (TREE B3.4; Atif, 23 Dec 2026): a reprinted story is ranked by its first publication on any approved source."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'news'))
import first_out
f = 0


def row(i, src, when, title, why='', sec='Economic', text='', url=''):
    return dict(id=f'2026-12-23-{i:02d}', source=src, published_pkt=when, title=title, triage='left out' if why else 'in', reason=why,
                section='' if why else sec, text_en=text, url=url)


def check(name, items, want, note=''):
    global f
    first, notes = first_out.times(items); got = {k: v[2] for k, v in first.items()}
    ok = got == want and (note in ' '.join(notes)); f += not ok
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else f': {got}, want {want}; {notes}'))


Z = row(57, 'Zawya', '2026-12-23 08:04', 'Saudi construction costs rise 2.3% year-on-year in November', text='The construction cost index rose 2.3% YoY')
R = row(27, 'Argaam', '2026-12-22 14:31', 'Real estate transactions rise 3% to SAR25.3 B')
A = lambda why, src='Arab News', when='2026-12-22 13:39': row(51, src, when, 'Saudi construction costs stabilize at 2.3% as monthly inflation eases', why)
check('23 Dec: the copy named by id gives its time', [A('same event on Zawya (B3): 2026-12-23-57'), Z, R], {'2026-12-23-57': '2026-12-22 13:39'})
check('named in words, as on 23 Dec', [A('same event on Zawya (B3): construction cost index, November'), Z, R], {'2026-12-23-57': '2026-12-22 13:39'})
check('a later copy changes nothing', [A('same event on Zawya (B3): 2026-12-23-57', when='2026-12-23 09:00'), Z, R], {})
check('two copies: the earliest', [A('same event on Zawya (B3): 2026-12-23-57'), dict(A('same event on Zawya (B3): 2026-12-23-57', 'Argaam', '2026-12-22 12:00'), id='x'), Z], {'2026-12-23-57': '2026-12-22 12:00'})
check('an unapproved source never counts', [A('same event on Zawya (B3): 2026-12-23-57', 'SPA'), Z, R], {})
check('left out for another reason never counts', [A('outside the window (B1)'), Z, R], {})
T = row(7, 'Tadawul', '2026-12-22 17:36', 'Al Akaria buys four plots', sec='Corporate', url='https://x/?anId=99873&cs=4020')
check('a Tadawul filing keeps its own time (B3.1)', [A('same event on Tadawul (B3): anId 99873', 'Argaam', '2026-12-22 10:00'), T], {})
check('a copy with a date and no time counts as the end of that day', [A('same event on Zawya (B3): 2026-12-23-57', when='2026-12-22'), Z], {'2026-12-23-57': '2026-12-22'})
check('not certain which story: own time kept, ALERT', [A('same event on Zawya (B3)') | {'title': 'Budget talks'}, Z, R], {}, 'ALERT')
print('ALL PASS' if not f else f'{f} FAILED'); sys.exit(bool(f))
