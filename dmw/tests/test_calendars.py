"""dmw/lib/calendars.py: the calendars come from every file the run saved, in the history's wording. Invented rows."""
import json, os, sys, tempfile
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(REPO)
sys.path.insert(0, 'dmw/lib'); import calendars as c, ar_calendar as ac
fails = 0


def ok(name, got, want):
    global fails
    fails += got != want; print(('PASS ' if got == want else 'FAIL ') + name + ('' if got == want else f'\n  got  {got}\n  want {want}'))


def load(*reads):
    d = tempfile.mkdtemp(prefix='dmw-cal-'); said = []
    for i, r in enumerate(reads):
        json.dump(r, open(f"{d}/calendar-extract{f'-{i + 1}' if i else ''}.json", 'w', encoding='utf-8'), ensure_ascii=False)
    return c.load(d, lambda m: m.startswith('Calendar history check') or said.append(m)), said      # invented rows: the history check has its own test


wrap = lambda **rows: {'source': 'page', 'page': 'u', 'time_read': 't', 'machine': 'm', 'rows': rows}
eco = lambda n, p='0.2%', e='0.1%', d='2030-01-02': dict(date=d, name_en=n, time='', prior=p, estimate=e, rule='')
ev = lambda code='2222', d='2030-01-03', **k: dict(dict(date=d, code=code, market='Main', type='Cash Dividend Distribution', sar_per_share='0.5', source='Tadawul'), **k)

# 15 Dec 2026: US rows in file 1, events in file 2, "No Events Scheduled" in file 3
x, said = load(wrap(economic=[eco('US Retail Sales (MoM) (Nov)')], sources_used={'economic': 'Investing.com'}),
               wrap(event=[ev()], sources_used={'event': 'Tadawul'}), wrap(printed='No Events Scheduled'))
ok('reads split over three files are joined', ([r['name_en'] for r in x['economic']], len(x['event']), x['sources_used'], said),
   (['US Retail Sales (MoM)'], 1, {'event': 'Tadawul', 'economic': 'Investing.com'}, []))
ok('company names come from companies.csv, SAR at two decimals', [x['event'][0][k] for k in ('company_en', 'company_ar', 'event_en')],
   ['Saudi Arabian Oil Co.', 'شركة الزيت العربية السعودية', 'Cash Dividend Distribution (SAR 0.50/sh)'])
x, _ = load({'source': 's', 'event': [ev()], 'economic': [eco('KSA CPI YoY')], 'left_out': '', 'sources_used': {'event': 'Tadawul, Argaam', 'economic': 'GASTAT, Investing.com'}})
ok('a single flat file reads as before', (len(x['event']), len(x['economic']), x['sources_used']['event'], x['sources_used']['economic']), (1, 1, 'Tadawul, Argaam', 'GASTAT, Investing.com'))
x, said = load(wrap(economic=[eco('US CPI (YoY)')]))
ok('a calendar no file holds is "not read", with an alert', (x['read'], x['sources_used']['event'], len(said)), ({'event': False, 'economic': True}, 'TK', 1))
x, said = load({'source': '', 'event': [], 'economic': [eco('US CPI (YoY)')], 'sources_used': {'event': 'TK', 'economic': 'Investing.com'}})
ok('an empty list marked TK is "not read" too', (x['read']['event'], len(said)), (False, 1))
note = {'economic': 'Investing.com (US + KSA), Argaam, GASTAT; IMF ARC unreadable'}                  # 22 Dec 2026, printed on slide 2
x, _ = load(wrap(economic=[eco('US CPI (YoY)')], sources_used=note))
ok('a note in the source field is never printed; US rows name Investing.com only', (x['sources_used']['economic'], 'IMF ARC unreadable' in x['left_out']), ('Investing.com', True))
x, _ = load(wrap(economic=[eco('KSA CPI YoY')], sources_used=note))
ok('with a Saudi row: approved names only', x['sources_used']['economic'], 'GASTAT, Argaam, Investing.com')
x, said = load(); ok('no file at all: both not read, no crash', (x['event'], x['economic'], len(said)), ([], [], 2))
x, said = load(wrap(economic=[eco('US CPI (YoY)', e='0.1%')]), wrap(economic=[eco('US CPI (YoY) (Dec)', e='0.3%')]))
ok('read twice: kept once, the first figure, and the change is an alert', ([r['estimate'] for r in x['economic']], sum('different estimate' in s for s in said)), (['0.1%'], 1))
x, _ = load(wrap(event=[ev(d='2030-01-05'), ev(d='2030-01-03'), ev('1180', d='2030-01-03')], economic=[], sources_used={'economic': 'GASTAT, Investing.com'}))
ok('one day per calendar, the earliest', ([r['date'] for r in x['event']], x['read']['economic'], x['economic']), (['2030-01-03'] * 2, True, []))
x, said = load(wrap(event=[ev('0000')], economic=[], sources_used={'economic': 'GASTAT, Investing.com'})); ok('a name nobody has is TK with an alert, never blank', (x['event'][0]['company_ar'], len(said)), ('TK', 2))
x, said = load(wrap(event=[], economic=[eco('US CPI (YoY)')])); ok('an empty list with no source named is not read, with an alert (23 Dec 2026)', (x['read']['event'], any('Event calendar not read' in s for s in said)), (False, True))
x, _ = load(wrap(economic=[eco(n) for n in ('US EIA Crude Oil Inventories', 'US Cushing Crude Oil Inventories', 'US Crude Oil Imports', 'US EIA Refinery Crude Runs (WoW)')]))
ok('crude rows that never ran stay out', [r['name_en'] for r in x['economic']], ['US EIA Crude Oil Inventories'])
x, _ = load(wrap(event=[], economic=[eco('US CPI (YoY)'), eco('KSA CPI YoY'), eco('US API Weekly Crude Oil Stock', '2.231M', '-0.7M'), eco('US 30-Year Bond Auction', '5.441%', '')]))
ok('Saudi first; API always "-"; no forecast is "-"', [(r['name_en'], r['prior'], r['estimate']) for r in x['economic']],
   [('KSA CPI YoY', '0.2%', '0.1%'), ('US CPI (YoY)', '0.2%', '0.1%'), ('US API Weekly Report on Crude Oil Inventories', '-', '-'), ('US 30-Year Bond Auction', '5.4%', '-')])
ok('names lose their period only', [c.release(n) for n in ('US S&P Global Services PMI (Dec) P', 'US GDP (QoQ) (Q3)', 'US Crude Oil Inventories', 'US CPI (YoY)', 'KSA CPI YoY')],
   ['US S&P Global Services PMI', 'US GDP (QoQ)', 'US EIA Crude Oil Inventories', 'US CPI (YoY)', 'KSA CPI YoY'])
ok('figures at one decimal, half up', [c.figure(v) for v in ('2.360M', '-0.700M', '181K', '2.250M', '15,598.1M', '53.8', '-10.9%', '-', '')],
   ['2.4M', '-0.7M', '181.0K', '2.3M', '15,598.1M', '53.8', '-10.9%', '-', ''])
ok('Arabic source lines: the finals\' forms, and any other mix', [c.source_ar(s) for s in ('Tadawul, Argaam', 'GASTAT, Investing.com', 'Argaam', 'GASTAT')],
   ['تداول، أرقام', 'الهيئة العامة للإحصاء، وإنفستينغ.كوم', 'أرقام', 'الهيئة العامة للإحصاء'])
ok('Arabic release name written "in the US" in the history', ac.econ_ar('US Core Retail Sales (MoM)')[0], 'الولايات المتحدة – مبيعات التجزئة الأساسية (على أساس شهري)')
# 17 Dec 2026 (TREE L3.1, Saad): US rows by the DMW calendar history, never by investing.com stars
x, _ = load(wrap(event=[], economic=[eco('US Philadelphia Fed Manufacturing Index (Dec)'), eco('US Housing Starts (Nov)'),
                                     eco('US Export Price Index (MoM) (Nov)'), eco('US Import Price Index (YoY) (Nov)'),
                                     eco('US Atlanta Fed GDPNow (Q4)', '', ''), eco('US 4-Week Bill Auction'), eco('KSA CPI YoY')]))
ok('US releases kept only when the series ran before; Saudi rows untouched', [r['name_en'] for r in x['economic']],
   ['KSA CPI YoY', 'US Philadelphia Fed Manufacturing Index', 'US Export Price Index (MoM)', 'US Atlanta Fed GDPNow'])
ok('the rest are listed as left out, not in the history', [s.split(' (')[0] for s in x['left_out'].split(' | ') if 'not in the calendar history' in s],
   ['US Housing Starts', 'US Import Price Index', 'US 4-Week Bill Auction'])
ok('one series whatever the wording; MoM and YoY apart', [c.series_key(n) for n in ('US EIA Weekly Report on Crude Oil Inventories', 'US Crude Oil Inventories', 'US Atlanta Fed GDPNow (3Q26)', 'US Import Price Index (YoY) (Nov)')],
   ['eia crude oil inventories', 'eia crude oil inventories', 'atlanta fed gdpnow', 'import price index (yoy)'])
ok('no prior printed is "-"', x['economic'][3][('prior')], '-')

# 17 Dec 2026 (TREE L2.5): a cash dividend on Argaam only is confirmed against Tadawul's announcement register
REG = [dict(an_id='98958', code='2370', listed='Nov 3, 2026', dps='0.60', eligibility='2026-12-06', distribution='2026-12-17', url='u')]
argaam = lambda sar='0.6', d='2026-12-17': dict(code='2370', company_en='MESC', date=d, type='Cash Dividend Distribution', sar_per_share=sar,
                                               event_en=f'Cash Dividend Distribution (SAR {float(sar):.2f}/sh)', source='Argaam')
e = argaam(); said = []
ok('found: confirmed, source names the announcement', (c.confirm_dividends([e], REG, said.append), 'announcement 98958' in e['source'], said), (True, True, []))
e = argaam(d='2026-12-18'); said = []
ok('not found: kept, with an alert to check Tadawul', (c.confirm_dividends([e], REG, said.append), e['source'], len(said)), (False, 'Argaam', 1))
e = argaam('0.5'); said = []
ok("a different SAR: Tadawul's figure wins, with an alert", (c.confirm_dividends([e], REG, said.append), e['sar_per_share'], e['event_en'], len(said)),
   (True, '0.60', 'Cash Dividend Distribution (SAR 0.60/sh)', 1))
e = dict(argaam(), source='Tadawul'); ok('a row read from Tadawul is not checked again', c.confirm_dividends([e], [], print), False)
print('ALL PASS' if not fails else f'{fails} FAILED'); sys.exit(bool(fails))
