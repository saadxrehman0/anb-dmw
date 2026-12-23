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
for x in E: x['ar'] = 'x'; x['_m'], _, x['_b'] = d.mark(x)
d.number(E)
check('every Economic item stays approved, in D1 order; the third on is reserve', {x['title']: (x['_m'], x['_n'], x['_r']) for x in E if x['section'] == 'Economic'},
      {'1': ('add', 'Economic 1', False), '2': ('add', 'Economic 2', False), '4': ('add', 'Economic 3', True), '5': ('add', 'Economic 4', True)})
check('proposed page: two Economic items and Corporate', sorted(x['title'] for x in d.layer_items(E, 'proposed')), ['1', '2', 'c'])
check('Approved holds all five', len(d.layer_items(E, 'approved')), 5)
P = d.page(sorted(E, key=lambda x: (d.ORDER.index(x['section']), *d.rank(x))), 'approved', '8:00 fetch'); check('reserve is written on the item', P.count('RESERVE, the deck runs 2'), 2)
E = [x for x in E if x['title'] != '1']; d.number(E)
check('the first one goes: the next takes its place', sorted(x['title'] for x in d.layer_items(E, 'proposed')), ['2', '4', 'c'])
check('Corporate is not limited', (E[-1]['_m'], E[-1]['_n']), ('add', 'Corporate 1'))
G = [dict(section='Global', en='U.S. stocks closed lower on Tuesday, on chip-export curbs.', ar='قديم'), dict(section='Corporate', en='c', ar='c')]
new = ('U.S. stocks closed lower on Tuesday, after the House passed the bill.', 'جديد')
check('US/Asia text changed in the deck: the doc item takes it', (d.refresh_bullets(G, {'Global': new}), G[0]['en'], G[0]['ar'], G[1]['en']), (['Global'], *new, 'c'))
check('same text: nothing to place', d.refresh_bullets(G, {'Global': new}), [])
check('deck has no text yet: item kept', (d.refresh_bullets(G, {}), G[0]['en']), ([], new[0]))
print('ALL PASS' if not f else f'{f} FAILED'); sys.exit(bool(f))
