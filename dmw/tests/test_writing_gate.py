"""dmw/news/writing_gate.py (TREE C9): every drafted item checked against the finals and Saad's edits; invented rows,
plus the measured rates on the real finals."""
import os, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(REPO)
sys.path.insert(0, 'dmw/news'); import writing_gate as g, writers
fails = 0


def ok(name, got, want):
    global fails
    fails += got != want; print(('PASS ' if got == want else 'FAIL ') + name + ('' if got == want else f'\n  got  {got}\n  want {want}'))


def fin(i, en, ar, code='contract_signed'):
    return dict(edition_date='2026-11-01', section='Corporate', position=i, type_code=code, company_code='SABIC', source='Tadawul',
                text_en=en, text_ar=ar, example=1)


EN = 'Saudi Basic Industries Corp. (SABIC AB) signed a SAR {v}.0 mn contract with a client{x} to supply cement for {i} years. (Tadawul)'
AR = 'وقعت الشركة السعودية للصناعات الأساسية (SABIC AB) عقدًا بقيمة {v}.0 مليون ريال لمدة {i} سنوات. (تداول)'
F = g.Finals([fin(i, EN.format(v=i, i=i, x=' in the region' * (i % 4)), AR.format(v=i, i=i)) for i in range(1, 13)])
CTX = dict(rng=writers.ranges(), tickers=writers.tickers(), tadawul_read=5, tadawul_codes={'2010'}, items=[])
d = dict(id='a', section='Corporate', type_code='contract_signed', source='Tadawul', company_code='',
         text_en=EN.format(v=7, i=3, x=''), text_ar=AR.format(v=7, i=3))
rules = lambda it, ctx=CTX: sorted({r for r, _, _ in g.check(it, F, ctx)})

ok('written like the finals: passes', rules(d), [])
ok('date of the act', rules(dict(d, text_en=d['text_en'].replace('signed a', 'signed on Dec. 14 a'))), ['date'])
ok('self-report opening, EN and AR', rules(dict(d, text_en=d['text_en'].replace('signed a', 'said it signed a'),
                                             text_ar=d['text_ar'].replace('وقعت الشركة السعودية للصناعات الأساسية (SABIC AB)',
                                                                          'أعلنت الشركة السعودية للصناعات الأساسية (SABIC AB) أنها وقعت'))), ['opening'])
ok('"said its subsidiary ..." is someone else\'s act: no opening failure',
   rules(dict(d, text_en=d['text_en'].replace('signed a', 'said its subsidiary signed a'))), [])
ok('two decimals on money', 'figures' in rules(dict(d, text_en=d['text_en'].replace('SAR 7.0 mn', 'SAR 7.25 mn'))), True)
ok('a unit the finals never write', 'units' in rules(dict(d, text_en=d['text_en'].replace('SAR 7.0 mn', 'SAR 7.0 million'))), True)
arg = dict(d, source='Argaam', company_code='2010', text_en=d['text_en'].replace('(Tadawul)', '(Argaam)'), text_ar=d['text_ar'].replace('(تداول)', '(أرقام)'))
ok('a listed company that filed on Tadawul today, cited from Argaam', rules(arg), ['tadawul'])
ok('no Tadawul announcement read today: Argaam for a listed company fails', rules(arg, dict(CTX, tadawul_read=0, tadawul_codes=set())), ['tadawul'])
ok('Argaam when the company filed nothing on Tadawul: passes', rules(arg, dict(CTX, tadawul_codes=set())), [])
one = dict(d, text_en=d['text_en'].replace('a client', 'Jubail desalination operator'))
twin = dict(one, id='b'); ok('two items on one story', rules(one, dict(CTX, items=[one, twin])), ['twin'])
ok('too long for its type', rules(dict(d, text_en=d['text_en'].replace('(Tadawul)', 'and more words ' * 12 + '(Tadawul)'))), ['length'])
ok('a Hijri date: cut', rules(dict(d, text_en=d['text_en'].replace('signed a', 'signed (corresponding to 1448-06-01) a'))), ['cut'])
ok('a "no related parties" line: cut', rules(dict(d, text_en=d['text_en'].replace(' (Tadawul)', ' There are no related parties. (Tadawul)'))), ['cut'])
bf = dict(d, type_code='bank_facility', url='https://x/2', text_en=d['text_en'].replace('a SAR 7.0 mn contract with', 'a facility agreement with'))
F.rows += [fin(20 + i, EN.format(v=i, i=i, x='').replace('contract', 'facility'), AR.format(v=i, i=i), 'bank_facility') for i in range(1, 9)]
ok('a bank facility without the value its source states: keep', 'keep' in rules(bf, dict(CTX, src_text={'https://x/2': 'Facility value | SAR 500,000,000 |'})), True)
ok('... and no keep failure when the source has no value', 'keep' in rules(bf, dict(CTX, src_text={'https://x/2': 'a facility agreement'})), False)
ok('a listed counterparty without its ticker: cp_ticker', rules(dict(d, text_en=d['text_en'].replace('a client', 'Meyar Co.'))), ['cp_ticker'])
ok('... with its ticker: passes', rules(dict(d, text_en=d['text_en'].replace('a client', 'Meyar Co. (MEYAR AB)'))), [])
ok('the Riyad Bank PMI series name: no cp_ticker', 'cp_ticker' in rules(dict(d, text_en=d['text_en'].replace('a client', 'a client cited in the Riyad Bank Saudi Arabia PMI'))), False)

# hold-out: the learned rules (cut, keep) on the finals paired with their filings from 22 Oct 2026, which they were
# not learned from; each must fail at most 5% (TREE C9.7)
import json
R0, RNG, TK = g.Finals(), writers.ranges(), writers.tickers()
P = [p for p in json.load(open('dmw/news/learn/pairs.json')) if p['edition'] >= '2026-10-22']
hold = {}
for p in P:
    it = dict(section=p['section'], type_code=p['type'], source='Tadawul', company_code='', url='u', text_en=p['final_en'], text_ar=p['final_ar'] or '')
    for rule in {x[0] for x in g.check(it, R0, dict(rng=RNG, tickers=TK, src_text={'u': p['body']}))} & {'cut', 'keep'}:
        hold[rule] = hold.get(rule, 0) + 1
print('   hold-out', len(P), 'pairs:', hold)
ok('learned rules fail at most 5% of held-out finals', {k: v for k, v in hold.items() if v / len(P) > 0.05}, {})

# the real finals: no rule may fail more than 5% of what Saad published since 15 Nov 2026 (TREE C9.4)
R = g.Finals(); rng, tk = writers.ranges(), writers.tickers(); recent = [r for r in R.rows if r['edition_date'] >= '2026-11-15']
rate = {}
for r in recent:
    for rule in {x[0] for x in g.check(dict(r, company_code=''), R, dict(rng=rng, tickers=tk))}:
        rate[rule] = rate.get(rule, 0) + 1
ok('every rule fails at most 5% of recent finals', {k: v for k, v in rate.items() if v / len(recent) > 0.05}, {})
_, lines = g.gate('2026-12-15', R)
ok('the 15 Dec drafts Saad rewrote are caught', sum(' FAIL ' in l for l in lines) >= 15, True)
print('ALL PASS' if not fails else f'{fails} FAILED'); sys.exit(bool(fails))
