"""dmw/lib/calendar_check.py (TREE L5): every calendar row is checked against past editions. Invented rows."""
import json, os, sys, tempfile
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(REPO)
sys.path.insert(0, 'dmw/lib'); import calendar_check as k, calendars
fails = 0


def ok(name, got, want):
    global fails
    fails += got != want; print(('PASS ' if got == want else 'FAIL ') + name + ('' if got == want else f'\n  got  {got}\n  want {want}'))


pe = lambda ed, text, d=None, co='Alpha Co.', ar='شركة ألفا': dict(edition_date=ed, kind='event', event_date=d or ed, company_en=co, company_ar=ar, event_en=text)
pr = lambda ed, name, prior, est='-': dict(edition_date=ed, kind='economic', event_date=ed, company_en=None, company_ar=None, event_en=name, prior=prior, estimate=est)
past = [pe('2030-01-02', 'Eligibility for Cash Dividend (SAR 0.50/sh)'), pe('2030-01-03', 'Cash Dividend Distribution (SAR 1.00/sh)', co='Beta Co.', ar='شركة بيتا')]
past += [pr(f'2030-01-0{i}', 'US Jobless Claims', f'{v}.0K') for i, v in enumerate((210, 214, 220, 225), 1)] + [pr('2030-01-05', 'KSA CPI (YoY)', '2.0%')]
new = lambda text, **x: dict(dict(date='2030-01-20', code='9999', company_en='Alpha Co.', company_ar='شركة ألفا', event_en=text, sar_per_share='', source='s'), **x)
eco = lambda name, prior, est='-': dict(name_en=name, prior=prior, estimate=est)
E = lambda r, reg=(): k.check_event(r, past, reg)[0]
C = lambda r: k.check_economic(r, past, calendars.series_key)[0]

ok('right row passes', E(new('Cash Dividend Distribution (SAR 0.50/sh)')), 'PASS')
ok('wrong amount is caught', E(new('Cash Dividend Distribution (SAR 5.00/sh)')), 'CHECK')
ok('wrong Arabic name is caught', E(new('Cash Dividend Distribution (SAR 0.50/sh)', company_ar='شركة جاما')), 'CHECK')
ok('new wording is caught', E(new('Dividend payout day (SAR 0.50/sh)')), 'CHECK')
ok('same event under another date is caught', E(new('Eligibility for Cash Dividend (SAR 0.50/sh)', date='2030-01-04')), 'CHECK')
r = new('Cash Dividend Distribution'); st = E(r)
ok('missing amount is filled from the past edition', (st, r['event_en']), ('FILLED', 'Cash Dividend Distribution (SAR 0.50/sh)'))
r = new('Cash Dividend Distribution'); st = E(r, [dict(code='9999', dps='0.70', eligibility='', distribution='2030-01-20', an_id='1')])
ok('history and the register differ: not filled', (st, r['event_en']), ('CHECK', 'Cash Dividend Distribution'))
ok('missing amount with no source is caught', E(new('Cash Dividend Distribution', company_en='New Co.', company_ar='جديد', code='1')), 'CHECK')
ok('a company never seen passes on wording', E(new('Cash Dividend Distribution (SAR 2.00/sh)', company_en='New Co.', company_ar='جديد', code='1')), 'PASS')
ok('normal release passes', C(eco('US Jobless Claims', '218.0K')), 'PASS')
ok('changed unit is caught', C(eco('US Jobless Claims', '218.0M')), 'CHECK')
ok('slipped decimal is caught', C(eco('US Jobless Claims', '21.8K')), 'CHECK')
ok('a US release is not matched to the KSA one', C(eco('US CPI (YoY)', '2.0%')), 'CHECK')

d = tempfile.mkdtemp(prefix='dmw-cal-'); said = []           # through the loader every deck uses: a wrong row raises an ALERT
json.dump({'source': 'p', 'rows': {'event': [dict(date='2026-12-22', code='9601', market='Nomu', type='Cash Dividend Distribution', sar_per_share='20', source='Tadawul')]}},
          open(d + '/calendar-extract.json', 'w', encoding='utf-8'))
x = calendars.load(d, said.append)
ok('the loader checks every row and alerts', (x['event'][0]['check'], any('SAR 20.00/sh now, but 2026-12-10' in s for s in said)), ('CHECK', True))
print('all pass' if not fails else f'{fails} failed'); sys.exit(bool(fails))
