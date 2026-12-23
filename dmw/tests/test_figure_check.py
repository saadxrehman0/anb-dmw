"""figure_check.py (TREE B3.5; Atif, 23 Dec 2026): two approved sources with different figures for one story raise an ALERT."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'news'))
import figure_check as fc
f = 0


def check(name, got, want):
    global f
    ok = got == want; f += not ok
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else f': {got}, want {want}'))


D = fc.differ
A = 'Construction costs rose 2.5% YoY in November; residential costs rose 2.2%'
check('2.5% against 2.3%', D(A, 'Saudi construction costs up 2.3 percent in November'), [('2.5%', '2.3 percent')])
check('the same figure, other wording', D(A.replace('2.5', '2.3'), 'Saudi construction costs up 2.3 percent in November'), [])
check('riyals against dollars, equal', D('signed a SAR 162.5 mn credit facility with SIDF', 'credit facility with SIDF worth $43mln'), [])
check('riyals against dollars, different', D('signed a SAR 162.5 mn credit facility with SIDF', 'signed credit facility with SIDF worth $53mln'), [('SAR 162.5 mn', '$53mln')])
check('rounding', D('a contract worth SAR 15.4 mn', 'a contract worth SAR 15.45 million'), [])
check('"nearly 17k" and 16,976', D('Active registrations rose to 16,976', 'Active registrations climb to nearly 17k'), [])
check('extra detail in one copy only', D(A, 'Saudi construction costs up 2.5 percent, energy prices up 3.0 percent, wages up'), [])
check('headline amounts, no shared words', D('Naseej moved SAR 15.4 mn to suppliers', 'Capital hike: SAR19.3 M reclassified', ('Naseej update', 'Capital hike: SAR19.3 M reclassified')), [('SAR 15.4 mn', 'SAR19.3 M')])
R = lambda i, src, title, why='', text='': dict(id=f'2026-12-23-{i:02d}', source=src, title=title, triage='left out' if why else 'in', reason=why, section='' if why else 'Economic',
                                                published_pkt='2026-12-23 08:04', text_en=text, url=src)
Z = R(57, 'Zawya', 'Saudi construction costs rise 2.5% year-on-year in November', text='The construction cost index rose 2.5% YoY')
N = lambda why, src='Arab News': R(51, src, 'Saudi construction costs stabilize at 2.3% in November', why)
W = 'same event on Zawya (B3): 2026-12-23-57'
check('from items.csv: both figures and sources', [(r['source'], r['figure'], r['other_source'], r['other_figure']) for r in fc.check([Z, N(W)], [])], [('Zawya', '2.5%', 'Arab News', '2.3%')])
check('left out for another reason is not compared', fc.check([Z, N('outside the window (B1)')], []), [])
check('an unapproved source is not compared', fc.check([Z, N(W, 'SPA')], []), [])
print('ALL PASS' if not f else f'{f} FAILED'); sys.exit(bool(f))
