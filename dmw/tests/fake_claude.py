#!/usr/bin/env python3
"""Stand-in for `claude -p` in the fictional run test (dmw/tests/run_fictional.py). It does what each stage prompt
asks, with made-up items, so dmw_run.py's own steps (clock order, rank, decks, results switch, inbox, finals, push,
alerts) run for real. Scenario from env FAKE_SCEN: noresults | results | morning; FAKE_FAIL=sitedown adds a K6 alert.
Never reads a web page. Runs in the test clone only (cwd)."""
import csv, json, os, subprocess, sys

p = sys.stdin.read() if os.environ.get('DMW_CLAUDE_STDIN') else sys.argv[sys.argv.index('-p') + 1]   # prompt: argument, or stdin
get = lambda k: p.split(k, 1)[1].split()[0].rstrip('.,)')
ED, M = get('edition '), get('market date ')
SCEN, FAIL = os.environ.get('FAKE_SCEN', 'noresults'), os.environ.get('FAKE_FAIL', '')
N, D = f'dmw/news/{ED}', f'dmw/extracts/{M}'
os.makedirs(N, exist_ok=True)
cnt_f = f'{N}/.fake-count'
cnt = int(open(cnt_f, encoding='utf-8').read()) if os.path.exists(cnt_f) else 0
cnt += 'Stage: calendar buttons' not in p        # a second try at the calendars is no news check: counting it left the run without news
open(cnt_f, 'w', encoding='utf-8').write(str(cnt))
sys.path.insert(0, 'dmw/news'); from writers import COLS                                           # noqa: E402
CO = {c['Code']: c for c in csv.DictReader(open('dmw/data/companies.csv', encoding='utf-8'))}


def add(rows):
    f = f'{N}/items.csv'; new = not os.path.exists(f)
    with open(f, 'a', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, COLS, extrasaction='ignore')
        if new:
            w.writeheader()
        w.writerows(rows)


# Made-up stories, each its own, written in the house form: they must pass dmw/news/writing_gate.py like real ones.
JOB = {250e6: ('with a made-up airport operator to supply baggage systems', 'مع مشغل مطار افتراضي لتوريد أنظمة الأمتعة'),
       500e6: ('with an invented water utility to build a desalination plant', 'مع شركة مياه افتراضية لبناء محطة تحلية'),
       750e6: ('with an imaginary rail company to lay freight track', 'مع شركة قطارات افتراضية لمد خط شحن'),
       600e6: ('with a dreamed-up cinema chain to fit out theatres', 'مع سلسلة سينما افتراضية لتجهيز صالات العرض'),
       610e6: ('with an unreal satellite maker to assemble antennas', 'مع مصنع أقمار صناعية افتراضي لتجميع الهوائيات'),
       90e6: ('with a pretend hospital group to run its laboratories', 'مع مجموعة مستشفيات افتراضية لتشغيل مختبراتها'),
       91e6: ('with a make-believe university to maintain student housing', 'مع جامعة افتراضية لصيانة سكن الطلاب'),
       92e6: ('with a fictitious farm cooperative to store grain', 'مع تعاونية زراعية افتراضية لتخزين الحبوب')}
ECO = {1: ("Saudi Arabia's fictional test shipping index rose 4.1% YoY to 61.3 points in a made-up month, as container traffic at the invented ports grew 7.2% and "
           'average waiting time fell to 1.4 days, while the transit share of all cargo reached 23.5% (GASTAT)',
           'ارتفع مؤشر الشحن الاختباري الوهمي في المملكة 4.1% على أساس سنوي إلى 61.3 نقطة في شهر افتراضي، مع نمو حركة الحاويات في الموانئ الوهمية 7.2% وانخفاض متوسط '
           'مدة الانتظار إلى 1.4 يوم، فيما بلغت حصة العبور من إجمالي البضائع 23.5% (الهيئة العامة للإحصاء)'),
       2: ('Fictional household spending on hobbies in Saudi Arabia fell 2.6% QoQ to SAR 3.9 bn in an invented quarter, led by a 9.8% drop in pottery classes, '
           'although spending on chess clubs grew 12.7% and made up 18.4% of the total (GASTAT)',
           'انخفض إنفاق الأسر الوهمي على الهوايات في المملكة 2.6% على أساس ربعي إلى 3.9 مليار ريال في ربع افتراضي، بقيادة تراجع دروس الفخار 9.8%، '
           'رغم نمو الإنفاق على أندية الشطرنج 12.7% ليشكل 18.4% من الإجمالي (الهيئة العامة للإحصاء)'),
       3: ("Saudi Arabia's pretend date harvest reached 845,000 tons in an imaginary season, up 5.5% YoY, with the largest invented orchards adding 31,000 tons in total "
           'and irrigation costs down 3.3%, while exports took 14.9% of the whole crop (GASTAT)',
           'بلغ محصول التمور الافتراضي في المملكة 845,000 طن في موسم وهمي، بارتفاع 5.5% على أساس سنوي، إذ أضافت أكبر البساتين الوهمية 31,000 طن '
           'وانخفضت تكاليف الري 3.3%، فيما شكلت الصادرات 14.9% من المحصول (الهيئة العامة للإحصاء)')}


def corp(i, code, value, group='2', paid=False):
    c = CO[code]; en, ar = c['Long Name - English'], c.get('Long Name - Arabic') or c['Short Name - Arabic']
    t = c['Bloomberg Ticker']
    return {'id': f'fake-{cnt}-{i}', 'found_pkt': f'{ED} 08:{cnt:02d}', 'source': 'Argaam' if paid else 'Tadawul',
            'url': 'fictional', 'title': f'Fictional item {i}', 'company_code': code,
            'triage': 'left out' if paid else 'in', 'reason': 'paid press release' if paid else '',
            'section': 'Corporate', 'type_code': 'contract', 'group': group, 'topic': '', 'value_sar': value,
            'published_pkt': '',
            'text_en': '' if paid else f'{en} ({t}) signed a SAR {int(value) / 1e6:,.1f} mn contract {JOB[value][0]} over 24 months; the financial impact is expected from the next quarter (Tadawul)',
            'text_ar': '' if paid else f'وقعت {ar} ({t}) عقدا بقيمة {int(value) / 1e6:,.1f} مليون ريال {JOB[value][1]} لمدة 24 شهرا، ويتوقع أن يظهر الأثر المالي اعتبارا من الربع القادم (تداول)'}


def eco(i, topic):
    return {'id': f'fake-eco-{cnt}-{i}', 'found_pkt': f'{ED} 08:{cnt:02d}', 'source': 'GASTAT', 'url': 'fictional',
            'title': 'Fictional PMI', 'company_code': '', 'triage': 'in', 'reason': '', 'section': 'Economic',
            'type_code': 'data', 'group': '', 'topic': topic, 'value_sar': '', 'published_pkt': f'{ED} 07:{30 + i}',
            'text_en': ECO[i][0], 'text_ar': ECO[i][1]}


def result(code, cur, pri, filed):
    pct = '' if (cur < 0) != (pri < 0) else round((cur - pri) / abs(pri) * 100, 1)
    json.dump({'rows': [{'code': code, 'market': 'Main', 'period': 'Q4 2026', 'current_sar': cur * 1e6, 'prior_sar': pri * 1e6,
                         'filing_pct': pct, 'filed': filed, 'url': 'fictional'}]},
              open(f'{D}/results-{code}.json', 'w', encoding='utf-8'))


codes = [k for k, c in CO.items() if c['Market Type'] == 'Main']
stage = p.split('Stage: ', 1)[1].split(' (')[0].split('.')[0]
if FAIL == 'sitedown' and stage.startswith('read'):
    print('ALERT Bahrain Bourse would not open, skipped')
if stage.startswith('catch up'):                                   # a missed day: made-up rows that tie to the CSVs' last closes
    day = stage.split()[-1]; os.makedirs(f'dmw/extracts/{day}', exist_ok=True)
    import glob
    with open(f'dmw/extracts/{day}/catch-up.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh); w.writerow(['name', 'open', 'high', 'low', 'close', 'volume', 'value', 'trades', 'change', 'source'])
        for f in sorted(glob.glob('dmw/data/market/*.csv')):
            rows = [r for r in csv.reader(open(f, encoding='utf-8')) if r]
            if rows[0][:5] != ['Date', 'Open', 'High', 'Low', 'Close'] or len(rows[0]) != 8:
                continue                                              # only the index files (TASI, Nomu, sectors)
            c = float(rows[-1][4])
            w.writerow([os.path.basename(f)[:-4], f'{c:.2f}', f'{c + 2:.2f}', f'{c - 1:.2f}', f'{c + 1:.2f}', rows[-1][5], rows[-1][6],
                        rows[-1][7], '1.00', 'fictional'])
    print(f'catch up {day}: 24 indices saved (fictional)')
elif stage.startswith('news check'):
    if cnt <= 3:
        add([eco(cnt, '1'), corp(1, codes[10 + cnt], 250e6 * cnt), corp(2, codes[20 + cnt], (89 + cnt) * 1e6, group='3'),
             corp(3, codes[30 + cnt], 40e6, paid=True)])
    if SCEN == 'morning' and not os.path.exists(f'{D}/results-{codes[0]}.json'):      # the first news check
        result(codes[0], 1250.4, 1100.0, f'{ED} 08:40')
    subprocess.run([sys.executable, 'dmw/news/rank.py', ED, M], check=False)
    print(f'news check {cnt}: 4 items, 3 written, 1 left out')
elif stage.startswith('news every minute'):
    until = p.split('until ', 1)[1].split()[0]                        # moves with --no-wait, so the results flag decides
    res_day = 'results day = yes' in p
    add([corp(9, codes[50 + cnt], 610e6 if res_day else 600e6, group='1')])
    if SCEN == 'results' and not res_day:
        result(codes[1], -12.3, 40.5, f'{ED} 10:07')
        result(codes[2], 88.8, 88.8, f'{ED} 10:12')
    if res_day and SCEN in ('results', 'morning'):
        result(codes[3], 30.2, -14.1, f'{ED} 10:22')
    subprocess.run([sys.executable, 'dmw/ops/dmw_run.py', '--edition', ED, '--only', 'inbox'], check=False)
    work = os.path.expanduser(f'~/dmw-work/{ED}')
    done = f'{N}/changes-done.txt'
    seen = open(done, encoding='utf-8').read() if os.path.exists(done) else ''
    if os.path.exists(f'{work}/changes.txt'):
        for line in open(f'{work}/changes.txt', encoding='utf-8').read().splitlines():
            if line.strip() and line not in seen:
                open(done, 'a', encoding='utf-8').write(f'{line} -- done 10:0{cnt % 10}\n')
    subprocess.run([sys.executable, 'dmw/news/rank.py', ED, M], check=False)
    if os.path.exists(f'{D}/results-{codes[1]}.json') or SCEN == 'morning':
        subprocess.run([sys.executable, 'dmw/news/results.py', ED, M, f'{ED} {until}'], check=False)
    print(f'news every minute to {until}: 1 item added, changes done')
elif stage.startswith('company list'):                               # Tadawul's pages, one made-up rename
    sys.path.insert(0, 'dmw/data'); import update_companies as u
    rows = [r for r in u.read(u.CO)[0] if r['Market Type'] != 'Delisted']; pg = [[u.clean(r[c]) for c in u.COL] for r in rows]
    pg[0][2] = 'Fictional ' + pg[0][2]; bl = {}
    for r in pg:
        bl.setdefault(r[0][:2], []).append('|'.join(r))
    n = {m: sum(r[1] == m for r in pg) for m in ('Main', 'Nomu')}; some = [pg[0]]
    json.dump({'n': {f'{q}_{m}_{l}': n[m] for q in ('index', 'report') for m in n for l in ('en', 'ar')}, 'date': {'Main_en': M.replace('-', '/')}, 'err': {},
               'check': {k: u.fnv('\n'.join(v)) for k, v in bl.items()}, 'marks': ' '.join(f"{r[0]}:{u.fnv('|'.join(r))[-3:]}" for r in pg), 'rows': some,
               'hash': u.fnv(json.dumps(some, ensure_ascii=False, separators=(',', ':')))},
              open(os.path.expanduser(f'~/dmw-work/{ED}/companies.json'), 'w', encoding='utf-8'), ensure_ascii=False)
elif stage.startswith('late'):
    open(f'{N}/final-check.txt', 'a', encoding='utf-8').write('nothing held (fictional)\n')
    print('final-check.txt: nothing held')
else:
    print(f'{stage}: done (fictional)')
