"""Arabic pages of one DMW edition (one set of scripts for every edition, dates as arguments: Saad 10 Dec 2026
6:44 PM PKT; first written for the 10 Dec 2026 audit edition). Adds the AR template pages (built from
dmw/templates/DMW Template v2 - AR.pptx by pptx_to_sheet.py) beside the EN pages
of the filled EN artifact, with an EN | AR | Both switch, and fills the AR slots.
Rule: an AR slot takes the value of its EN twin slot (same figure, same TREE rule; K2: every
Arabic figure equals the English), with the AR template's own unit words where the template
shows them (SAR bn/mn -> "مليار ريال"/"مليون ريال"). Words follow TREE's Arabic deck rule ("Not branches",
E1.4; Saad, 10 Dec 2026): names and sectors from Tadawul's Arabic pages, bullets and calendar wording from
dmw/lib/tasi_bullet.py, global_bullet.py and ar_calendar.py. A word slot no rule covers stays TK.
Usage: python dmw/build/build_ar.py <EN filled index.html> <out index.html> <charts dir> <edition date> <market date>"""
import sys, re, json, csv, os
sys.path.insert(0, 'dmw/build'); sys.path.insert(0, 'dmw/lib'); import pptx_to_sheet as P
SRC, OUT, CH = sys.argv[1:4]
import edition as edn
DT = edn.dates(sys.argv[4], sys.argv[5]); ED, M = DT['edition'], DT['market']
A_ = f'dmw/extracts/{M}/'; TITLE = f'{ED.day} {ED.strftime("%b %Y")}'
import base64
svg = lambda p: 'data:image/svg+xml;base64,' + base64.b64encode(open(p, 'rb').read()).decode()
h = open(SRC, encoding='utf-8').read()
D = json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>', h, re.S).group(1))
E = json.loads(re.search(r'const EDITION=(\{.*?\});', h, re.S).group(1))
AR, slots, pics = P.convert('dmw/templates/DMW Template v2 - AR.pptx', 'ar.',
                            mirror=P.en_geometry('dmw/templates/DMW Template v2 - EN.pptx'))   # EN widths mirrored (Saad 10 Dec 00:17)
spec = {s['id']: s for s in slots}
LOG = []

# ---- rows: same row changes as the EN calendar tables (B4.7): EN rows present decide AR rows ----
en2 = D['slides'][1]
tr = lambda s, rid: re.search(r'<tr[^>]*>(?:(?!<tr).)*?data-id="ar\.s2\.flow\.' + rid + r'c\d\.0".*?</tr>', s, re.S).group(0)
s2 = AR[1]
for rid in ('r6', 'r7', 'r8', 'r13', 'r14', 'r15'):
    if f's2.flow.{rid}c0.0' not in en2:
        s2 = s2.replace(tr(s2, rid), '', 1); slots = [s for s in slots if not s['id'].startswith(f'ar.s2.flow.{rid}c')]
for last in ('r8', 'r15'):                         # extra rows the EN build cloned (r8b.., r15b..)
    extra = sorted({m for m in re.findall(r's2\.flow\.(' + last + r'[a-z])c', en2)})
    if extra:
        row = tr(s2, last)
        s2 = s2.replace(row, row + ''.join(row.replace(f'ar.s2.flow.{last}c', f'ar.s2.flow.{x}c') for x in extra))
        for x in extra:
            for s in [s for s in slots if s['id'].startswith(f'ar.s2.flow.{last}c')]:
                slots.append(dict(s, id=s['id'].replace(f'{last}c', x + 'c')))
# news: filled in the decks by insert_news.py (audit C-05, Saad 13 Dec 2026), not here.
AR[1] = s2
spec = {s['id']: s for s in slots}

# ---- EN slot -> AR slot (column order mirrored in the AR template) ----
def ar_id(en):
    m = re.match(r's(\d)\.(\w+)\.(r\w+?)c(\d+)\.(.+)$', en)
    if not m: return 'ar.' + en if 'chart' in en else None
    s, t, r, c, k = m.group(1), m.group(2), m.group(3), int(m.group(4)), m.group(5)
    if t == 'cards': c = {1: 5, 5: 1}[c]
    elif t == 'index': c = 9 + (8 - c) if c <= 8 else 8 - (c - 9)
    elif t == 'tasi': c = 10 - c
    elif t in ('markets', 'global'): c = 4 - c
    elif t == 'flow' and r not in ('r2',): c = {'r6': {0: 4, 1: 3, 2: 0}, 'r9': {0: 0}, 'r16': {0: 0}}.get(r if r in ('r9', 'r16') else ('r6' if int(re.sub(r'\D', '', r)) < 9 else 'r13'), {0: 4, 1: 2, 3: 1, 4: 0}).get(c, c)
    elif t == 'title': return 'ar.s1.title.r0c0.0'
    return f'ar.s{s}.{t}.{r}c{c}.{k}'

NUM = re.compile(r'^[-(]?\d[\d,]*(\.\d+)?\)?[%KMB]?( bps)?$|^-$|^N/A$')   # K/M/B figures as in EN (Saad 10 Dec: yes)
A = {}
for en, v in E.items():
    a = ar_id(en)
    if a is None or a not in spec and not a.startswith('ar.s') : continue
    if a not in spec:
        LOG.append(('no AR slot', en, a)); continue
    if 'chart' in a:
        continue
    if v == 'TK': A[a] = 'TK'; LOG.append((a, 'TK', 'EN twin is TK')); continue
    m = re.match(r'^SAR ([\d.,]+) (bn|mn)$', v)
    if m:
        A[a] = f'{m.group(1)} {"مليار" if m.group(2) == "bn" else "مليون"} ريال'
        LOG.append((a, A[a], f'= EN {en} ({v}); unit words from the AR template sample "{spec[a]["sample"]}"')); continue
    if NUM.match(v):
        A[a] = v; LOG.append((a, v, f'= EN {en} (K2: Arabic figure equals English)')); continue
    A[a] = 'TK'; LOG.append((a, 'TK', f'words (EN: {v[:60]}): no Arabic source or rule covers this slot'))
# AR company names (Saad 10 Dec 2026 00:08 PKT): Arabic Detailed Daily, names as printed, same list and
# position as the EN row; tie check: printed close and % equal the EN Detailed Daily row, else TK.
_daf = A_ + 'detailed-daily-ar-extract.json'
DA = json.load(open(_daf, encoding='utf-8')) if os.path.exists(_daf) else {'date': 'not read', 'gainers': [], 'losers': [], 'value': [], 'volume': []}
DA_OK = DA['date'] == M.strftime('%Y/%m/%d')       # E1 market date check; TK + ALERT, never a crash (audit B-07)
if not DA_OK: print(f"ALERT Arabic Detailed Daily is dated {DA['date']}, not {M}: Arabic company names taken from companies.csv instead (E1)")
if not DA_OK:                                       # missing or stale: every AR name cell TK, the rest of the page builds
    for _r in list(range(4, 9)) + list(range(12, 17)) + list(range(20, 25)) + list(range(28, 33)):
        A[f'ar.s3.tasi.r{_r}c4.0'] = 'TK'
DE = json.load(open(A_ + 'detailed-daily-extract.json', encoding='utf-8')) if os.path.exists(A_ + 'detailed-daily-extract.json') else {'gainers': [], 'losers': [], 'val': [], 'vol': []}   # not read: TK
for key, ek, r0 in (('gainers', 'gainers', 4), ('losers', 'losers', 12), ('value', 'val', 20), ('volume', 'vol', 28)):
    for i, (name, close, ch) in enumerate(DA[key]):
        r = r0 + i
        ok = DA_OK and i < len(DE.get(ek, [])) and DE[ek][i][2:4] == [close, ch] and E.get(f's3.tasi.r{r}c6.0') not in (None, 'TK')
        a = f'ar.s3.tasi.r{r}c4.0'
        if ok:
            A[a] = name; LOG.append((a, name, f'Arabic Detailed Daily {edn.short(M)}, {key} #{i+1}; close and % tie to EN row'))
        else:
            A[a] = 'TK'; LOG.append((a, 'TK', f'Arabic Detailed Daily {key} #{i+1} ({name}) does not tie to EN row'))
# Saad 13 Dec 2026 9:15 PM PKT: the Arabic names are already in the repo (companies.csv "Short Name - Arabic"); a missing
# or stale Arabic report never leaves them TK. Matched by the EN row's company code (10 Dec check: 19 of 20 identical,
# the 20th is 1325 where the report uses a Persian letter and the repo's spelling is right).
_CO = {r['Code']: r for r in csv.DictReader(open('dmw/data/companies.csv', encoding='utf-8'))}
for ek, r0 in (('gainers', 4), ('losers', 12), ('val', 20), ('vol', 28)):
    for i, row in enumerate(DE[ek][:5]):
        a = f'ar.s3.tasi.r{r0 + i}c4.0'
        nm = _CO.get(str(row[0]), {}).get('Short Name - Arabic')
        if A.get(a) in (None, 'TK') and nm and E.get(f's3.tasi.r{r0 + i}c6.0') not in (None, 'TK'):
            A[a] = nm; LOG.append((a, nm, f'companies.csv Short Name - Arabic, code {row[0]} (Arabic report missing or stale)'))
# AR sector names (Saad 10 Dec 2026 00:09 PKT): same page as EN (Indices Performance), site in Arabic;
# names as printed, matched to the EN row by index code.
SA = json.load(open(A_ + 'indices-performance-ar-names.json', encoding='utf-8')) if os.path.exists(A_ + 'indices-performance-ar-names.json') else {}   # not read: AR sector names TK
SE = json.load(open(A_ + 'indices-performance-extract.json', encoding='utf-8')) if os.path.exists(A_ + 'indices-performance-extract.json') else {}   # not read: TK
code = {re.match(r"(.+?) -?[\d,]+\.\d+ ", t).group(1): k for k, t in SE.items()}
code.update({'Consumer Discretionary': 'TRLI', 'Consumer Staples': 'TFSI'})   # EN short names (build.py SHORT)
for r in (4, 5, 6, 7, 8, 12, 13, 14, 15, 16):
    n = E.get(f's3.tasi.r{r}c0.0'); a = f'ar.s3.tasi.r{r}c10.0'
    if n and n != 'TK' and n in code and code[n] in SA:
        A[a] = SA[code[n]]; LOG.append((a, A[a], f'Indices Performance (Arabic site), {code[n]} = EN "{n}"'))
# Event calendar company (mimic EN L1.3: name as Tadawul prints it): Tadawul issuer calendar, site in
# Arabic, saved in calendar-extract.json (company_ar), same row order as the EN build.
import os; sys.path.insert(0, 'dmw/lib'); import tasi_bullet as tb, ar_calendar as ac, calendars as cals
CX = cals.load(A_, lambda m: None)                   # the EN build's own rows; it has given the alerts
ev_ids = ['r6', 'r7', 'r8'] + [f'r8{chr(98 + i)}' for i in range(max(0, len(CX['event']) - 3))]
ec_ids = ['r13', 'r14', 'r15'] + [f'r15{chr(98 + i)}' for i in range(max(0, len(CX['economic']) - 3))]
for rid, r in zip(ev_ids, CX['event']):
    a_ = ar_id(f's2.flow.{rid}c1.0'); A[a_] = r['company_ar']
    LOG.append((a_, A[a_], f"Tadawul issuer calendar (Arabic site), {r['code']}, {r['type']} {r['date']}"))
# TASI bullet (K2): dmw/lib/tasi_bullet.ar on the EN build's own inputs (same figures, same companies and
# sector); names companies.csv Long Name - Arabic + ticker, sector Tadawul Arabic name; wording = the
# history's most used Arabic frame per part (backtest: dmw/audit/backtest_ar_bullet.py, on branch pre-prune-2026-12).
_tbp = os.path.join(os.path.dirname(sys.argv[1]), 'tasi-bullet-inputs.json')
if os.path.exists(_tbp) and SA:                    # the EN build writes it only when the EN bullet is filled; AR sector names needed
    TB = json.load(open(_tbp, encoding='utf-8'))
    COA = {r['Code']: r for r in csv.DictReader(open('dmw/data/companies.csv', encoding='utf-8'))}
    TB['sectors'] = [(z[0], SA[z[1]], z[2]) for z in TB['sectors']]
    TB['comps'] = [(z[0], COA[z[1]]['Long Name - Arabic'], z[2], z[3]) for z in TB['comps']]
    A['ar.s1.news.r2c0.p1.0'] = tb.ar(TB)
else:
    A['ar.s1.news.r2c0.p1.0'] = 'TK'; LOG.append(('ar.s1.news.r2c0.p1.0', 'TK', 'EN TASI bullet is TK (K2)'))
import global_bullet as gbl
_gbp = os.path.join(os.path.dirname(sys.argv[1]), 'global-bullet-inputs.json')
if os.path.exists(_gbp):
    GB = json.load(open(os.path.join(os.path.dirname(sys.argv[1]), 'global-bullet-inputs.json'), encoding='utf-8'))
    for _p in ('US', 'Asia'):                      # an EN reason with no Arabic twin would drop out of the Arabic deck unseen
        if (GB['ledes'][_p].get('reason_clause') or '').strip() and not (GB['ledes'][_p].get('reason_clause_ar') or '').strip():
            print(f'ALERT Global bullet AR: the {_p} reason has no Arabic (reason_clause_ar is empty in global-bullet-ledes.csv)')
    A['ar.s1.news.r2c0.p0.0'] = gbl.ar(GB['ledes']['US']['reason_clause_ar'], GB['us_day'], [tuple(x) for x in GB['us']],
                                       GB['ledes']['Asia']['reason_clause_ar'], GB['asia_day'], [tuple(x) for x in GB['asia']])
else:
    A['ar.s1.news.r2c0.p0.0'] = 'TK'
LOG.append(('ar.s1.news.r2c0.p0.0', A['ar.s1.news.r2c0.p0.0'], 'K2 Arabic twin of the EN Global bullet (global_bullet.ar): EN figures; reason clauses translated by Claude (no Arabic Reuters); history-mode frames, credit (رويترز)'))
LOG.append(('ar.s1.news.r2c0.p1.0', A['ar.s1.news.r2c0.p1.0'], 'K2 Arabic twin of the EN TASI bullet (tasi_bullet.ar): EN figures; companies.csv Long Name - Arabic + ticker; Tadawul Arabic sector; history-mode frames, credit (تداول)'))
# ---- Saad's answers, 10 Dec 2026 00:13 PKT ----
MON = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
DAY = {'Sunday': 'الأحد', 'Monday': 'الاثنين', 'Tuesday': 'الثلاثاء', 'Wednesday': 'الأربعاء', 'Thursday': 'الخميس', 'Friday': 'الجمعة', 'Saturday': 'السبت'}
EN_MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
AD = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
def ar_cal_date(v):                      # EN dd-Mmm-yy -> "٩- ديسمبر-٢٠٢٦" (Saad's sample, 10 Dec 2026 00:16 PKT)
    d, mo, y = v.split('-'); return f'{str(int(d)).translate(AD)}- {MON[EN_MON.index(mo)]}-{str(2000 + int(y)).translate(AD)}'
# slide 1 date: changes daily like EN (edition date); Arabic weekday, D Month YYYY (Argaam's Arabic date style)
wd, rest = E['s1.title.r1c3.0'].split(', ', 1); mo, d_ = rest.split(', ')[0].split(' '); yr = rest.split(', ')[1]
EN_MONF = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
A['ar.s1.title.r0c0.0'] = f'{DAY[wd]}، {d_} {MON[EN_MONF.index(mo)]} {yr}'
LOG.append(('ar.s1.title.r0c0.0', A['ar.s1.title.r0c0.0'], 'edition date, as EN; Arabic weekday، D Month YYYY'))
for en, v in E.items():
    if re.match(r's2\.flow\.r\w+c0\.0$', en) and re.match(r'\d\d-[A-Z][a-z]{2}-\d\d$', v or ''):
        a = ar_id(en); A[a] = ar_cal_date(v); LOG.append((a, A[a], f'EN {v}; Arabic month'))
# event wording (ar_calendar.event_ar): TREE form for dividends, else the history's most used form
for rid, r in zip(ev_ids, CX['event']):
    a_ = ar_id(f's2.flow.{rid}c2.0'); A[a_], why = ac.event_ar(E[f's2.flow.{rid}c2.0'])
    if A[a_] is None: A[a_] = 'TK'; why = 'TK: ' + why
    LOG.append((a_, A[a_], why))
# economic names (ar_calendar.econ_ar): history "country – name (period)" form for the same EN name
for rid, r in zip(ec_ids, CX['economic']):
    a_ = ar_id(f's2.flow.{rid}c1.0'); A[a_], why = ac.econ_ar(E[f's2.flow.{rid}c1.0'])
    if A[a_] is None: A[a_] = 'TK'; why = 'TK: ' + why
    LOG.append((a_, A[a_], why))
# source lines: translated (Argaam AR names GASTAT "الهيئة العامة للإحصاء"; Tadawul "تداول" as in AR bullets)
for en, ar in (('s2.flow.r9c0.0', 'ar.s2.flow.r9c0.0'), ('s2.flow.r16c0.0', 'ar.s2.flow.r16c0.0')):
    A[ar] = 'TK' if E[en] == 'TK' else cals.source_ar(E[en]); LOG.append((ar, A[ar], f'EN "{E[en]}" translated'))
    r_ = ar.split('.')[3]
    AR[1] = re.sub(r'<span[^>]*>، </span><span class="slot" data-id="ar\.s2\.flow\.' + r_ + r'\.1"[^>]*></span>', '', AR[1])
    slots = [x for x in slots if x['id'] != f'ar.s2.flow.{r_}.1']
# charts: same charts, Arabic labels (charts.py ... ar)
import stopped_charts
for box, f, why in (('s1.chart1', 'tasi_perf', 'A2c.1 with Arabic labels'), ('s3.chart1', 'sector_ytd', 'A2c.3, Tadawul Arabic sector names')):
    if box in stopped_charts.STOPPED: LOG.append(('ar.' + box, '(not made)', 'A2c: stopped, see the EN log'))
    else: A['ar.' + box] = svg(f'{CH}/{f}_ar.svg'); LOG.append(('ar.' + box, '(SVG)', why))
for s in slots:                                   # AR slots with no filled EN twin
    if s['id'] not in A and s['id'] in spec and not s.get('kind', '').startswith('Static'):
        LOG.append((s['id'], '(empty)', 'EN twin empty: not started yet, left empty like EN (Saad 10 Dec: TK marks an issue only)'))
A = {k: v for k, v in A.items() if v != '' and not (k.startswith('ar.s2.flow.r') and k.endswith('.1') and 'c0.1' in k and k.split('.')[3] in ('r9c0', 'r16c0'))}

# ---- page: EN and AR side by side ----
D['slides_ar'] = AR; D['slots'] += slots; D['pics'].update(pics)
E.update(A)
h = re.sub(r'(<script id="data" type="application/json">).*?(</script>)', lambda m: m.group(1) + json.dumps(D, ensure_ascii=False) + m.group(2), h, flags=re.S)
h = re.sub(r'const EDITION=\{.*?\};', lambda m: 'const EDITION=' + json.dumps(E, ensure_ascii=False) + ';', h, flags=re.S)
old = "pages.innerHTML=D.slides.map((h,i)=>`<section class=\"frame-wrap\"><p class=\"cap\">Page ${i+1}</p><div class=\"frame\"><div class=\"sheet\" id=\"page-${i+1}\">${h}</div></div></section>`).join('');"
assert old in h
h = h.replace(old, "pages.innerHTML=D.slides.map((h,i)=>`<div class=\"pair\"><section class=\"frame-wrap en\"><p class=\"cap\">Page ${i+1} · EN</p><div class=\"frame\"><div class=\"sheet\" id=\"page-${i+1}\">${h}</div></div></section><section class=\"frame-wrap ar\"><p class=\"cap\">Page ${i+1} · AR</p><div class=\"frame\"><div class=\"sheet\" id=\"page-ar-${i+1}\" lang=\"ar\">${D.slides_ar[i]}</div></div></section></div>`).join('');")
h = h.replace('</style>', '.pair{display:flex;gap:18px;justify-content:center;width:100%;flex-wrap:wrap}.pair .frame-wrap{flex:1 1 380px;max-width:8.5in}\nbody[data-lang=en] .frame-wrap.ar,body[data-lang=ar] .frame-wrap.en{display:none}\n</style>', 1)
h = h.replace('<button class="btn" id="copy">', '<div class="seg" role="group" aria-label="Language"><button aria-pressed="false" data-lang="en">EN</button><button aria-pressed="false" data-lang="ar">AR</button><button aria-pressed="true" data-lang="both">Both</button></div>\n <button class="btn" id="copy">', 1)
h = h.replace('<body data-m="empty">', '<body data-m="empty" data-lang="both">', 1)
h = h.replace('const fit=new ResizeObserver', "for(const b of document.querySelectorAll('[data-lang] button,button[data-lang]'))b.addEventListener('click',()=>{document.body.dataset.lang=b.dataset.lang;for(const o of document.querySelectorAll('button[data-lang]'))o.setAttribute('aria-pressed',o===b)});\nconst fit=new ResizeObserver", 1)
h = h.replace(f'<title>DMW EN, {TITLE} edition</title>', f'<title>DMW EN + AR, {TITLE} edition</title>')
open(OUT, 'w', encoding='utf-8').write(h)
last = {}
for x in LOG: last[x[0]] = x
LOG = list(last.values())
L = [f'# {TITLE} edition: AR fill log', '', 'AR slot = EN twin value (K2). Words from the Arabic deck rule; TK where no rule covers the slot.', '', '| AR slot | Value | Rule |', '|---|---|---|']
L += [f'| {a} | {v} | {r} |' for a, v, *rr in LOG for r in [rr[0] if rr else '']]
open(os.path.join(os.path.dirname(OUT) or '.', 'fill-log-ar.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
tk = sum(1 for k, v in A.items() if v == 'TK')
print(f'AR slots {sum(1 for x in slots if not x.get("kind", "").startswith("Static"))} (+{sum(1 for x in slots if x.get("kind", "").startswith("Static"))} fixed-text specs); filled {len(A) - tk}; TK {tk}; unmapped {sum(1 for x in LOG if x[0] == "no AR slot")}')
for x in LOG:
    if x[0] == 'no AR slot': print('  unmapped', x[1], x[2])
