"""Backtest the Arabic TASI bullet generator (dmw/lib/tasi_bullet.ar) against the history DB.

For each final in dmw/history/dmw_history.sqlite (items, section TASI) the English bullet is parsed
into the generator's inputs (figures as printed, tickers, sector), the Arabic is generated, and it is
compared with the Arabic the team published that day, part by part:
  figures   every number in the published Arabic appears in ours and the other way round
  tickers   same tickers, same order
  sector    our Tadawul Arabic sector name = the published one
  names     companies.csv Long Name - Arabic = the published name (spelling as published)
  frame     our sentence frame = the published one, per part (opening, value, sector, companies)
  credit    ends "(تداول)"
Usage: python dmw/audit/backtest_ar_bullet.py [--frames] [--show N]
Writes dmw/audit/2026-12-10/backtest-ar-bullet.md.
"""
import sys, re, json, csv, sqlite3, collections
sys.path.insert(0, 'dmw/lib'); import tasi_bullet as tb

DB = 'dmw/history/dmw_history.sqlite'; A = 'dmw/audit/data/2026-12-09/'
CO = {r['Bloomberg Ticker']: r for r in csv.DictReader(open('dmw/data/companies.csv', encoding='utf-8'))}
SE = json.load(open(A + 'indices-performance-extract.json')); SA = json.load(open(A + 'indices-performance-ar-names.json'))
EN2CODE = {re.match(r'(.+?) -?[\d,]+\.\d+ ', v).group(1): k for k, v in SE.items()}
AR_SECTORS = set(SA.values())
norm = lambda s: re.sub(r'\s+', ' ', s.replace('اً', 'ًا').replace('ّ', '').replace('%N', 'N%')).strip()
nums = lambda s: sorted(x.replace(',', '').lstrip('-') for x in re.findall(r'-?\d[\d,]*\.\d+|-?\d[\d,]*', s))

ALIAS = {'banking': 'TBNI', 'commercial and professional services': 'TCPI', 'health care equipment and service': 'THEI',
         'health care equipment and services': 'THEI', 'media and entertainment': 'TMDI', 'pharma biotech and life sciences': 'TPBI',
         'real estate management and development': 'TRMI', 'financial services': 'TDFI', 'energy': 'TENI'}   # older EN spellings in the history
key = lambda x: re.sub(r'[^a-z ]', '', re.sub(r'\s+(index|sector)$', '', x.strip(), flags=re.I).lower().replace('&', 'and').replace(',', '')).strip()
KEY2CODE = {key(n): c for n, c in EN2CODE.items()}; KEY2CODE.update(ALIAS)
def sector_codes(name):
    k = key(name)
    if k in KEY2CODE: return [KEY2CODE[k]]
    w = name.split(' and ')
    for i in range(1, len(w)):
        a, b = key(' and '.join(w[:i])), key(' and '.join(w[i:]))
        if a in KEY2CODE and b in KEY2CODE: return [KEY2CODE[a], KEY2CODE[b]]
    return None

def parse_en(e):
    m = re.search(r'TASI (.*?)\(\s*(-?[\d,.]+) points?\)', e) or re.search(r'TASI (closed flat), (?:gaining|losing) ([\d,.]+) points', e)
    c = re.search(r'to close at ([\d,]+\.\d+)', e)
    v = re.search(r'Trading value (increased|decreased|declined|rose|fell|dropped|jumped|surged|grew|was up|was down)(?: by)? ([\d.]+)%', e)
    s = re.search(r'The (.+?) (?:[Ss]ectors?|Index) (?:was|were) the (?:top |best |worst |biggest )?[a-z]+?s?, [a-z]+ ([\d.]+)%', e)
    i = e.find('Among')
    if not (m and c and v and s and i >= 0): return None
    pm = re.search(r'([\d.]+)%', m.group(1)); p = float(pm.group(1)) if pm else 0.0
    pts = float(m.group(2).replace(',', ''))
    if 'losing' in m.group(0): pts = -pts
    down_word = re.search(r'fell|declined|dropped|lower|down|decreased|slipped|edged down', m.group(1))
    dn = bool(down_word) if p else pts < 0
    part = e[i:]
    tick = [(x.start(), x.group(1)) for x in re.finditer(r'\(([A-Z0-9_]+ AB)\)', part)]
    pcs = [(x.start(), float(x.group(1))) for x in re.finditer(r'([\d.]+)%', part)]
    if len(tick) != 3 or not pcs: return None
    before = sum(1 for t in tick if t[0] < pcs[0][0])
    if len(pcs) == 3: cp = [x[1] for x in pcs]
    elif len(pcs) == 1: cp = [pcs[0][1]] * 3
    elif len(pcs) == 2: cp = [pcs[0][1]] * 2 + [pcs[1][1]] if before >= 2 else [pcs[0][1]] + [pcs[1][1]] * 2
    else: return None
    sign = -1 if dn else 1
    codes = sector_codes(s.group(1)); tk = [t[1] for t in tick]
    if codes is None or any(t not in CO for t in tk): return ('unmapped', s.group(1), [t for t in tk if t not in CO])
    vd = 1 if v.group(1) in ('increased', 'rose', 'jumped', 'surged', 'grew', 'was up') else -1
    return dict(pct=sign * p, pts=pts, close=float(c.group(1).replace(',', '')),
                vchg=vd * float(v.group(2)), sectors=[(SE[k], SA[k], sign * float(s.group(2))) for k in codes],
                comps=[(CO[t]['Long Name - English'], CO[t]['Long Name - Arabic'], t, sign * q) for t, q in zip(tk, cp)])

def parts(a):
    a = norm(a); out = {}
    out['opening'] = re.sub(r'-?[\d,]+(\.\d+)?', 'N', a.split('.')[0] if False else re.split(r'(?<=نقطة)\.\s', a)[0])
    out['value'] = re.sub(r'[\d.,]+', 'N', (re.search(r'(\S+ قيمة \S+ بنسبة [\d.,]+% مقارنة بالجلسة السابقة)', a) or [None, '-'])[1])
    sec = re.search(r'(\S+ قطاع[اي]?\S*) (.+?) ((?:القطاعات|الأكثر|أكبر|الأفضل|الأسوأ|المتراجع|هو)\S*[^.]*?[\d.]+%)', a)
    out['sector'] = re.sub(r'[\d.,]+', 'N', sec.group(1) + ' S ' + sec.group(3)) if sec else '-'
    out['_sector_name'] = sec.group(2) if sec else None
    c = re.search(r'(ومن|وعلى)(?:(?!\.\s).)*?(?=\.?\s*\(تداول\)\s*\.?$)', a)
    cs = c.group(0) if c else '-'
    cs = re.sub(r'(سهما? |أسهم |، |\sو|تلاها |تلتها |تلاه |يليه )([^،]*?)\(\s*\(?[A-Z0-9_]+ AB\)?\s*\)?', r'\1C', cs)
    out['companies'] = re.sub(r'[\d.,]+%?', 'N', cs)
    return out

def main():
    rows = sqlite3.connect(DB).execute("select edition_date, text_en, text_ar from items where section='TASI' order by edition_date").fetchall()
    R = collections.Counter(); fails = collections.defaultdict(list); framec = collections.defaultdict(collections.Counter)
    for d, e, a in rows:
        t = parse_en(e)
        if not t: R['EN not parsed'] += 1; fails['EN not parsed'].append(d); continue
        if isinstance(t, tuple): R['EN sector/ticker not mapped'] += 1; fails['EN sector/ticker not mapped'].append((d, t[1], t[2])); continue
        R['tested'] += 1
        g = tb.ar(t); pg, ph = parts(g), parts(a)
        R['figures'] += nums(g) == nums(re.sub(r'\([A-Z0-9_ ]+AB\)', '', a));
        if nums(g) != nums(re.sub(r'\([A-Z0-9_ ]+AB\)', '', a)): fails['figures'].append((d, nums(g), nums(a)))
        tg = re.findall(r'[A-Z0-9_]+ AB', g); th = re.findall(r'[A-Z0-9_]+ AB', a)
        R['tickers'] += tg == th
        sn = ph['_sector_name']
        if sn is not None:
            R['sector named'] += 1; ok = sn == t['sectors'][0][1] or ' و'.join(z[1] for z in t['sectors']) == sn
            R['sector = Tadawul AR'] += ok
            if not ok: fails['sector'].append((d, t['sectors'][0][1], sn))
        for co in t['comps']:
            R['names checked'] += 1
            pre = a[:a.find(co[2])] if co[2] in a else ''
            ok = re.sub(r'[\s(]+$', '', pre).endswith(co[1])
            R['name = companies.csv'] += ok
            if not ok: fails['names'].append((d, co[2], co[1], re.sub(r'[\s(]+$', '', pre)[-len(co[1]) - 8:]))
        for k in ('opening', 'value', 'sector', 'companies'):
            framec[k][ph[k]] += 1
            same = norm(pg[k]) == norm(ph[k]); R[f'frame {k}'] += same
        R['credit'] += a.strip().endswith('(تداول)')
    return rows, R, fails, framec

if __name__ == '__main__':
    rows, R, fails, framec = main()
    n = R['tested']
    L = ['# Backtest: Arabic TASI bullet generator vs the history DB', '',
         f'Finals: {len(rows)} (15 Jul to 6 Dec 2026). Parsed and tested: {n}.', '',
         '| Check | Pass | Of |', '|---|---|---|']
    for k, of in (('figures', n), ('tickers', n), ('sector = Tadawul AR', R['sector named']), ('name = companies.csv', R['names checked']),
                  ('frame opening', n), ('frame value', n), ('frame sector', n), ('frame companies', n), ('credit', n)):
        L.append(f'| {k} | {R[k]} | {of} |')
    L += ['', f"Not tested: EN not parsed {R['EN not parsed']}, EN sector/ticker not mapped {R['EN sector/ticker not mapped']}.", '']
    for k, v in fails.items():
        L += [f'## {k} ({len(v)})', ''] + [f'- {x}' for x in v[:40]] + ['']
    if '--frames' in sys.argv:
        for k, c in framec.items():
            L += [f'## frame {k}: top published forms', ''] + [f'- {m} x {f}' for f, m in c.most_common(6)] + ['']
    open('dmw/audit/2026-12-10/backtest-ar-bullet.md', 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L[:16]))
