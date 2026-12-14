"""Fictional results test (Saad, 11 Dec 2026): made-up filings run through the real results path,
results.py (I1-I4) -> insert_results.py (deck), and every printed figure checked against its own sum.
Day A: 8 filings with the edge cases. Day B: 30 filings, so the table carries to slide 2.
Usage: python3 dmw/tests/results_fictional.py <filled EN deck.pptx> <filled AR deck.pptx> <out dir>
Writes <out>/A-en.pptx, A-ar.pptx, B-en.pptx, B-ar.pptx. Leaves no files in the repo."""
import csv, json, os, random, shutil, subprocess, sys
EN, AR, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
M, ED = '2099-01-01', '2099-01-02'
D, N = f'dmw/extracts/{M}/', f'dmw/news/{ED}'
C = {c['Code']: c for c in csv.DictReader(open('dmw/data/companies.csv', encoding='utf-8'))}
cov = {r['symbol'].lower() for r in csv.DictReader(open('dmw/data/coverage.csv', encoding='utf-8'))}
COV = sorted(k for k, c in C.items() if any(str(v).lower() in cov for v in c.values()))
REST = sorted(k for k, c in C.items() if c['Market Type'] == 'Main' and k not in COV)
NOMU = sorted(k for k, c in C.items() if c['Market Type'] != 'Main')


def f(code, period, cur, pri, filed='2099-01-02 09:40', market='Main'):
    pct = '' if (cur < 0) != (pri < 0) or pri == 0 else round((cur - pri) / abs(pri) * 100, 1)   # as Tadawul files it
    return {'code': code, 'market': market, 'period': period, 'current_sar': cur * 1e6, 'prior_sar': pri * 1e6,
            'filing_pct': pct, 'filed': filed, 'url': 'fictional'}


DAY_A = [f(COV[0], '4Q98', 1250.4, 1100.0),          # covered profit, up
         f(COV[1], '4Q98', -12.3, 40.5),             # covered profit -> loss (no %)
         f(REST[0], '4Q98', 88.8, 88.8),             # no change
         f(REST[1], '4Q98', -5.0, -9.5),             # smaller loss (loss to loss)
         f(REST[2], '4Q98', 30.2, -14.1),            # loss -> profit (no %)
         f(REST[3], 'FY98', 410.0, 380.0),           # another period: last, starred
         f(NOMU[0], '4Q98', 3.3, 2.1, market='Nomu'),  # Nomu: left out (I1)
         f(REST[4], '4Q98', 77.0, 70.0, filed='2099-01-02 10:22')]   # filed after the cut: next edition
CONS_A = {COV[0]: 1200.0, REST[0]: 95.0, REST[2]: -3.0}   # beat, miss, loss consensus
random.seed(11)
DAY_B = [f(c, '4Q98', round(random.uniform(-300, 3000), 1), round(random.uniform(-300, 3000), 1)) for c in COV[:6] + REST[:24]]
# Day C (the Mac test, 11 Dec): 13 for the quarter in the filing's own form "Q3 2098", one 9M row, and three long
# economic news items on slide 1, so the band must sit below text that wraps and the 9M row (alone on slide 2) is starred
DAY_C = [f(c, 'Q3 2098', round(random.uniform(10, 3000), 1), round(random.uniform(10, 3000), 1)) for c in COV[:5] + REST[5:13]] + \
        [f('2222', '9M 2098', 300000.5, 320000.1)]
ECON = ['Saudi Arabia\'s fictional non-oil PMI rose to 58.1 in a made-up month, its highest reading in a long while, as new '
        'orders and output grew at a fast pace and firms hired more staff to meet demand (Test Source).'] * 3


def fill_econ(deck, lang):
    """Three long economic news items in the slide 1 economic news cell, as insert_news would leave them."""
    import copy
    from pptx import Presentation
    A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
    prs = Presentation(deck); sh = [x for x in prs.slides[0].shapes if x.name == 's1.news'][0]
    trs = sh._element.findall('.//' + A + 'tr')
    model = [tc for tc in trs[2].findall(A + 'tc') if (tc.findtext('.//' + A + 't') or '').strip()][0]
    tc = trs[6].findall(A + 'tc')[0]
    tc.getparent().replace(tc, copy.deepcopy(model)); tc = trs[6].findall(A + 'tc')[0]
    body = tc.find(A + 'txBody'); ps = body.findall(A + 'p')
    for p in ps[1:]:
        body.remove(p)
    for i, t in enumerate(ECON):
        p = copy.deepcopy(ps[0]) if i else ps[0]
        for r in p.findall(A + 'r')[1:]:
            p.remove(r)
        hl = p.find('.//' + A + 'highlight')
        if hl is not None:
            hl.getparent().remove(hl)
        p.find('.//' + A + 't').text = t if lang == 'en' else 'ارتفع مؤشر مديري المشتريات غير النفطي الوهمي في المملكة إلى 58.1 في شهر افتراضي، وهو أعلى مستوى له منذ مدة طويلة، مع نمو الطلبات الجديدة والإنتاج بوتيرة سريعة وزيادة التوظيف لتلبية الطلب (مصدر اختباري).'
        if i:
            body.append(p)
    prs.save(deck)


def geometry(deck):
    """The Results table starts below the drawn news text, ends above the page number, and slide 2 news starts
    below the drawn Results table; the other-period row is starred wherever it lands."""
    sys.path.insert(0, 'dmw/lib'); import text_fit
    from pptx import Presentation
    prs = Presentation(deck); s1, s2 = prs.slides[0], prs.slides[1]
    g = lambda s, n: ([x for x in s.shapes if x.name == n] or [None])[0]
    news, r1, r2, flow = g(s1, 's1.news'), g(s1, 's1.results'), g(s2, 's2.results'), g(s2, 's2.flow')
    out = {}
    if r1 is not None:
        assert r1.top >= news.top + text_fit.table_height(news._element), 'results band over the news text'
        assert r1.top + text_fit.table_height(r1._element) <= 10.5 * 914400, 'results past the page number'
        out['s1'] = round((r1.top - news.top - text_fit.table_height(news._element)) / 914400, 2)
    if r2 is not None:
        gap = flow.top - r2.top - text_fit.table_height(r2._element)
        assert gap >= 0.09 * 914400, 'slide 2 news touches the Results table'
        out['s2_gap'] = round(gap / 914400, 2)
    txt = ' '.join(c.text for s in (r1, r2) if s is not None for row in s.table.rows for c in row.cells)
    return out, txt


def run(tag, filings, cons):
    shutil.rmtree(D, ignore_errors=True); shutil.rmtree(N, ignore_errors=True); os.makedirs(D)
    json.dump({'rows': filings}, open(D + 'results-fictional.json', 'w', encoding='utf-8'))
    json.dump({'rows': {f'Consensus|{k}': {'close': v * 1e6} for k, v in cons.items()}}, open(D + 'bloomberg-extract.json', 'w', encoding='utf-8'))
    subprocess.run([sys.executable, 'dmw/news/results.py', ED, M, '2099-01-02 10:15'], check=True)
    rows = list(csv.DictReader(open(f'{N}/results.csv', encoding='utf-8')))
    ins = [r for r in rows if r['status'] == 'in']
    # every printed figure checked against its own sum (I2, I3), order checked against I4
    for r in ins:
        cur, pri = float(r['current_mn'].replace(',', '')), float(r['prior_mn'].replace(',', ''))
        assert abs(cur - pri - float(r['change_mn'].replace(',', ''))) < 0.051, r
        flip = (cur < 0) != (pri < 0)
        assert (r['pct'] == '') == (flip or pri == 0), r
        if r['consensus_mn'] not in ('', '-'):
            c = float(r['consensus_mn'].replace(',', ''))
            want = (cur - c) / abs(c) * 100
            assert abs(want - float(r['variance'].rstrip('%').replace(',', ''))) < 0.051, r
    key = [(r['period'] != max(set(x['period'] for x in ins), key=[x['period'] for x in ins].count), r['code'] not in COV,
            -float(r['current_mn'].replace(',', ''))) for r in ins]
    assert key == sorted(key), 'I4 order'
    for lang, deck in (('en', EN), ('ar', AR)):
        out = f'{OUT}/{tag}-{lang}.pptx'; shutil.copy(deck, out)
        if tag == 'C':
            fill_econ(out, lang)
        subprocess.run([sys.executable, 'dmw/output/insert_results.py', out, ED, lang], check=True)
        gap, txt = geometry(out)
        stars = [r for r in ins if 'starred' in r['note']]
        for r in stars:
            nm = C.get(r['code'], {}).get('Long Name - Arabic' if lang == 'ar' else 'Short Name - English', r['code'])   # I4: AR long name, as insert_results.py
            assert nm + '*' in txt, f'{r["code"]} not starred in {lang}'
        print('  ', lang, 'geometry ok', gap, '| starred', [r['code'] for r in stars])
    print(tag, 'filings', len(rows), '| in', len(ins), '| held:', [(r['code'], r['status'], r['note']) for r in rows if r['status'] != 'in'])
    for r in ins:
        print('  ', r['order'], r['code'], r['period'], r['current_mn'], r['prior_mn'], r['change_mn'], r['pct'] or '-', r['consensus_mn'], r['variance'], r['note'])


os.makedirs(OUT, exist_ok=True)
try:
    run('A', DAY_A, CONS_A)
    run('B', DAY_B, {})
    run('C', DAY_C, {})
finally:
    shutil.rmtree(D, ignore_errors=True); shutil.rmtree(N, ignore_errors=True)
print('all checks passed')
