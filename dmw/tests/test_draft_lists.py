"""draft_doc.py: which list an item goes in (user, 23 Dec 2026: the decision tree decides, P only holds back types that rarely run)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'news'))
import draft_doc as d
f = 0


def check(name, got, want):
    global f
    ok = got == want; f += not ok
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else f': {got}, want {want}'))


M = lambda kind, sec='Corporate', **k: d.mark(dict(section=sec, kind=kind, **k))[0]
check('the tree puts it out: rejected, whatever P says', M('contract', why='paid press release (C1.16)'), 'reject')
for k in ('contract', 'facility', 'mou', 'branch_opening', 'property_deal', 'contract_update', 'other_update', 'other_filing', 'facility_update', 'foreign_flows', 'project_state_company'):
    check(f'tree in, {k}: approved', M(k), 'add')
check('tree in, capital change: uncertain', M('capital_change'), 'uncertain')
check('no rule named for a board item: uncertain, a person looks', M('board'), 'uncertain')
check('TASI and Global: approved', [M(None, 'TASI'), M(None, 'Global')], ['add', 'add'])
E = [dict(section='Economic', kind='economic', group=g, value=None, en=str(g), title=str(g)) for g in (4, 1, 5, 2)] + [dict(section='Corporate', kind='contract', group=3, value=5, en='c', title='c')]
for x in E: x['_m'], _, x['_b'] = d.mark(x)
d.number(d.two_economic(E))
check('two Economic items approved, in D1 order', {x['title']: (x['_m'], x['_n']) for x in E if x['section'] == 'Economic'},
      {'1': ('add', 'Economic 1'), '2': ('add', 'Economic 2'), '4': ('uncertain', 'if approved: Economic 3'), '5': ('uncertain', 'if approved: Economic 3')})
check('Corporate is not limited', (E[4]['_m'], E[4]['_n']), ('add', 'Corporate 1'))
print('ALL PASS' if not f else f'{f} FAILED'); sys.exit(bool(f))
