"""10 Dec 2026 audit edition, Arabic pages. Adds the AR template pages (built from
dmw/lessons/old-files/templates/DMW Template v2 - AR.pptx by pptx_to_sheet.py) beside the EN pages
of the filled EN artifact, with an EN | AR | Both switch, and fills the AR slots.
Rule: an AR slot takes the value of its EN twin slot (same figure, same TREE rule; K2: every
Arabic figure equals the English), with the AR template's own unit words where the template
shows them (SAR bn/mn -> "مليار ريال"/"مليون ريال"). Any slot holding words (names, bullets,
dates, calendar text, sources, chart labels) is TK: TREE has no Arabic wording rule yet
(TREE "Not branches": Arabic rules live in style files not yet in the repo).
Usage: python dmw/audit/2026-12-10-build-ar.py <EN filled index.html> <out index.html>"""
import sys, re, json
sys.path.insert(0, 'dmw/audit'); sys.path.insert(0, 'dmw/lib'); import pptx_to_sheet as P
SRC, OUT = sys.argv[1:3]
h = open(SRC).read()
D = json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>', h, re.S).group(1))
E = json.loads(re.search(r'const EDITION=(\{.*?\});', h, re.S).group(1))
AR, slots, pics = P.convert('dmw/lessons/old-files/templates/DMW Template v2 - AR.pptx', 'ar.')
spec = {s['id']: s for s in slots}
LOG = []

# ---- rows: same row changes as the EN calendar tables (B4.7): EN rows present decide AR rows ----
en2 = D['slides'][1]
tr = lambda s, rid: re.search(r'<tr[^>]*>(?:(?!<tr).)*?data-id="ar\.s2\.flow\.' + rid + r'c\d\.0".*?</tr>', s, re.S).group(0)
s2 = AR[1]
for rid in ('r6', 'r7', 'r8', 'r13', 'r14', 'r15'):
    if f's2.flow.{rid}c0.0' not in en2:
        s2 = s2.replace(tr(s2, rid), '', 1); slots = [s for s in slots if not s['id'].startswith(f'ar.s2.flow.{rid}c')]
extra = sorted({m for m in re.findall(r's2\.flow\.(r15[a-z])c', en2)})
if extra:
    r15 = tr(s2, 'r15')
    s2 = s2.replace(r15, r15 + ''.join(r15.replace('ar.s2.flow.r15', f'ar.s2.flow.{x}') for x in extra))
    for x in extra:
        for s in [s for s in slots if s['id'].startswith('ar.s2.flow.r15c')]:
            slots.append(dict(s, id=s['id'].replace('r15c', x + 'c')))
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

NUM = re.compile(r'^[-(]?\d[\d,]*(\.\d+)?\)?%?( bps)?$|^-$')
A = {}
for en, v in E.items():
    a = ar_id(en)
    if a is None or a not in spec and not a.startswith('ar.s') : continue
    if a not in spec:
        LOG.append(('no AR slot', en, a)); continue
    if 'chart' in a:
        A[a] = 'TK'; LOG.append((a, 'TK', 'chart labels need Arabic wording: no TREE rule')); continue
    if v == 'TK': A[a] = 'TK'; LOG.append((a, 'TK', 'EN twin is TK')); continue
    m = re.match(r'^SAR ([\d.,]+) (bn|mn)$', v)
    if m:
        A[a] = f'{m.group(1)} {"مليار" if m.group(2) == "bn" else "مليون"} ريال'
        LOG.append((a, A[a], f'= EN {en} ({v}); unit words from the AR template sample "{spec[a]["sample"]}"')); continue
    if NUM.match(v):
        A[a] = v; LOG.append((a, v, f'= EN {en} (K2: Arabic figure equals English)')); continue
    A[a] = 'TK'; LOG.append((a, 'TK', f'words (EN: {v[:60]}): no Arabic wording rule in TREE'))
# AR company names (Saad 10 Dec 2026 00:08 PKT): Arabic Detailed Daily, names as printed, same list and
# position as the EN row; tie check: printed close and % equal the EN Detailed Daily row, else TK.
DA = json.load(open('dmw/audit/data/2026-12-09/detailed-daily-ar-extract.json'))
assert DA['date'] == '2026/12/09'
DE = json.load(open('dmw/audit/data/2026-12-09/detailed-daily-extract.json'))
for key, ek, r0 in (('gainers', 'gainers', 4), ('losers', 'losers', 12), ('value', 'val', 20), ('volume', 'vol', 28)):
    for i, (name, close, ch) in enumerate(DA[key]):
        r = r0 + i
        ok = DE[ek][i][2:4] == [close, ch] and E.get(f's3.tasi.r{r}c6.0') not in (None, 'TK')
        a = f'ar.s3.tasi.r{r}c4.0'
        if ok:
            A[a] = name; LOG.append((a, name, f'Arabic Detailed Daily 9 Dec, {key} #{i+1}; close and % tie to EN row'))
        else:
            A[a] = 'TK'; LOG.append((a, 'TK', f'Arabic Detailed Daily {key} #{i+1} ({name}) does not tie to EN row'))
# AR sector names (Saad 10 Dec 2026 00:09 PKT): same page as EN (Indices Performance), site in Arabic;
# names as printed, matched to the EN row by index code.
SA = json.load(open('dmw/audit/data/2026-12-09/indices-performance-ar-names.json'))
SE = json.load(open('dmw/audit/data/2026-12-09/indices-performance-extract.json'))
code = {re.match(r"(.+?) -?[\d,]+\.\d+ ", t).group(1): k for k, t in SE.items()}
code.update({'Consumer Discretionary': 'TRLI', 'Consumer Staples': 'TFSI'})   # EN short names (build.py SHORT)
for r in (4, 5, 6, 7, 8, 12, 13, 14, 15, 16):
    n = E.get(f's3.tasi.r{r}c0.0'); a = f'ar.s3.tasi.r{r}c10.0'
    if n and n != 'TK' and n in code:
        A[a] = SA[code[n]]; LOG.append((a, A[a], f'Indices Performance (Arabic site), {code[n]} = EN "{n}"'))
# Event calendar company (mimic EN L1.3: name as Tadawul prints it): Tadawul issuer calendar, site in
# Arabic, Nomu list (#marketsList S): 9601, eligibility 2026-12-10, 2.00 (read 10 Dec 2026 00:14 PKT).
A['ar.s2.flow.r6c3.0'] = 'شركة محمد هادي الرشيد وشركاه'
LOG.append(('ar.s2.flow.r6c3.0', A['ar.s2.flow.r6c3.0'], 'Tadawul issuer calendar (Arabic site), 9601, eligibility 10 Dec, SAR 2.00'))
# TASI bullet (K2: the Arabic is written from the English and the source figures). Figures are the EN
# bullet's; names = Long Name - Arabic (companies.csv) + Bloomberg ticker, as EN uses Long Name - English;
# sector = Tadawul Arabic sector name; credit "(تداول)" (history: 100 of 101 AR TASI bullets).
en_b = E['s1.news.r2c0.p1.0']
m = re.match(r'TASI edged down ([\d.]+)% \((-[\d.,]+) points\) to close at ([\d,.]+)\. Trading value increased by ([\d.]+)% .*?The Food & Beverages sector was the top laggard, falling ([\d.]+)%\. .*?\(SCACO AB\) fell ([\d.]+)%.*?decreased ([\d.]+)% and ([\d.]+)%', en_b)
assert m, en_b
g = m.groups()
A['ar.s1.news.r2c0.p1.0'] = (f'تراجع المؤشر العام بنسبة {g[0]}% ({g[1]} نقطة) ليغلق عند {g[2]} نقطة. وارتفعت قيمة التداول بنسبة {g[3]}% مقارنة بالجلسة السابقة. '
    f'وكان قطاع {SA["TFBI"]} أكبر الخاسرين بتراجعه بنسبة {g[4]}%. ومن بين الأسهم الأكثر انخفاضاً، تراجع سهم شركة الكابلات السعودية (SCACO AB) بنسبة {g[5]}%، '
    f'تلاه سهما شركة كيمائيات الميثانول (CHEMANOL AB) وشركة طيران ناس (FLYNAS AB)، بانخفاضهما بنسبة {g[6]}% و{g[7]}% على التوالي. (تداول)')
LOG.append(('ar.s1.news.r2c0.p1.0', A['ar.s1.news.r2c0.p1.0'], 'K2 Arabic twin of the EN TASI bullet: same figures; names companies.csv Long Name - Arabic + ticker; sector Tadawul Arabic; wording Claude translation (history AR bullets have no fixed frame)'))
for s in slots:                                   # AR slots with no filled EN twin
    if s['id'] not in A and s['id'] in spec:
        A[s['id']] = 'TK' if s['id'].startswith(('ar.s1.title', 'ar.s1.news', 'ar.s2.flow')) else A.get(s['id'], '')
        if A[s['id']] == 'TK': LOG.append((s['id'], 'TK', 'EN twin empty or no rule'))
A = {k: v for k, v in A.items() if v != ''}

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
h = h.replace('<title>DMW EN, 10 Dec 2026 audit edition</title>', '<title>DMW EN + AR, 10 Dec 2026 audit edition</title>')
open(OUT, 'w').write(h)
L = ['# 10 Dec 2026 audit edition: AR fill log', '', 'AR slot = EN twin value (K2). Words are TK: TREE has no Arabic wording rule yet.', '', '| AR slot | Value | Rule |', '|---|---|---|']
L += [f'| {a} | {v} | {r} |' for a, v, *rr in LOG for r in [rr[0] if rr else '']]
open('dmw/audit/2026-12-10/fill-log-ar.md', 'w').write('\n'.join(L) + '\n')
tk = sum(1 for k, v in A.items() if v == 'TK')
print(f'AR slots {len(slots)}; filled {len(A) - tk}; TK {tk}; unmapped {sum(1 for x in LOG if x[0] == "no AR slot")}')
for x in LOG:
    if x[0] == 'no AR slot': print('  unmapped', x[1], x[2])
