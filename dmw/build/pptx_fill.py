"""Write a filled DMW deck (.pptx, slides 1-3) from a built edition page.
Usage: python dmw/build/pptx_fill.py <index.html> <charts dir> <out.pptx> [ar]
Template: dmw/templates/DMW Template v2 - EN.pptx (or - AR.pptx).
Slot ids are found exactly as pptx_to_sheet.convert() makes them (table name + r/c + p + run index), so each
value goes into the run that holds the template sample and keeps that run's font, size and weight.
  - sign slots (%, bps): up green #00B050, down red #FF0000, zero ink #241F20, as on the page;
  - TK: printed as "?" with a yellow highlight (Saad, 17 Dec 2026; the page itself still says TK);
  - rows: the page decides which calendar rows exist (B4.7). A template row the page dropped is deleted;
    a row the page added (r8b, r15b, ...) is cloned from the row it follows;
  - charts: the page's SVG charts, rasterised with the preinstalled Chromium at 3x, replace the template pictures."""
import sys, re, json, copy, io, os
from lxml import etree
from pptx import Presentation
sys.path.insert(0, os.path.dirname(__file__))
from pptx_to_sheet import SAMPLE as _S, NS
# The EN page template (dmw/templates/dmw-en-template.html) also has "SAR 1.0 bn" amounts and the slide 1 date as slots.
SAMPLE = re.compile(_S.pattern + r'|^SAR [\d.,]+ (bn|mn)$')

HTML, CH, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
AR = len(sys.argv) > 4 and sys.argv[4] == 'ar'
PFX = 'ar.' if AR else ''
TPL = f"dmw/templates/DMW Template v2 - {'AR' if AR else 'EN'}.pptx"
h = open(HTML, encoding='utf-8').read()
i = h.index('const EDITION='); E = json.loads(h[i + len('const EDITION='):h.index('\n', i)].rstrip().rstrip(';'))
D = json.loads(re.search(r'<script[^>]*id="data"[^>]*>(.*?)</script>', h, re.S).group(1))
PAGE = D['slides_ar' if AR else 'slides']
A = '{%s}' % NS['a']

def sign_color(v):
    t = str(v).strip()
    if t == 'TK': return '241F20'
    if re.match(r'^-|^\(', t): return 'FF0000'
    n = re.sub(r'[^\d.]', '', t)
    return '241F20' if not n or float(n) == 0 else '00B050'

def set_run(r, v, sign):
    # Saad, 17 Dec 2026: a missing value prints "?" on the slide, not "TK" (still highlighted yellow); the page keeps TK
    r.find('a:t', NS).text = '' if v is None else re.sub(r'\bTK\b', '?', str(v))
    rp = r.find('a:rPr', NS)
    if rp is None: rp = etree.SubElement(r, A + 'rPr'); r.insert(0, rp)
    for old in rp.findall('a:highlight', NS): rp.remove(old)
    if sign and v not in (None, ''):
        for old in rp.findall('a:solidFill', NS): rp.remove(old)
        sf = etree.Element(A + 'solidFill'); etree.SubElement(sf, A + 'srgbClr', val=sign_color(v))
        rp.insert(0, sf)
    if re.search(r'\bTK\b', str(v)):
        hl = etree.Element(A + 'highlight'); etree.SubElement(hl, A + 'srgbClr', val='FFFF00')
        ln = rp.find('a:ln', NS); pos = 0
        for k, ch in enumerate(rp):     # schema order: ln, fill, effect, highlight, ...
            if etree.QName(ch).localname in ('ln', 'noFill', 'solidFill', 'gradFill', 'blipFill', 'pattFill', 'grpFill', 'effectLst', 'effectDag'): pos = k + 1
        rp.insert(pos, hl)

def fill_cell(tc, cid, done):
    paras = tc.findall('.//a:p', NS)
    multi = '.page.' not in cid and sum(1 for p in paras if any(SAMPLE.match((r.findtext('a:t', '', NS) or '').strip()) for r in p.findall('a:r', NS))) > 1
    for pi, p in enumerate(paras):
        k = 0; prev = None
        for r in p.findall('a:r', NS):
            t = r.findtext('a:t', '', NS)
            if SAMPLE.match(t.strip()) and '.page.' not in cid:
                sid = f'{cid}.p{pi}.{k}' if multi else f'{cid}.{k}'; k += 1
                set_run(r, E.get(sid), '%' in t or 'bps' in t); done.add(sid)
                if E.get(sid) in (None, '') and prev is not None and (prev.findtext('a:t', '', NS) or '').strip() in (',', '،'):
                    prev.find('a:t', NS).text = ''       # "Source: [1], [2]" with one value: no comma left hanging
            prev = r

prs = Presentation(TPL)
done, png = set(), {}
TCMAP = {}   # cell id -> (slide no, shape name, tc element): written next to the deck for the PPTX tie-out (audit B-15)
for n, slide in enumerate(prs.slides, 1):
    page = PAGE[n - 1]
    for sh in slide.shapes:
        if sh.shape_type == 13 and 'chart' in sh.name:
            png[PFX + sh.name] = sh; continue
        if not sh.has_table: continue
        name = sh.name; tbl = sh._element.find('.//a:tbl', NS)
        trs = tbl.findall('a:tr', NS)
        ids = [f'{PFX}{name}.r{r}' for r in range(len(trs))]
        # rows the page cloned: ids like s2.flow.r8b -> clone after r8
        for extra in sorted(set(re.findall(r'data-id="(%s\.r\d+[b-z])c' % re.escape(PFX + name), page))):
            base = re.sub(r'[b-z]$', '', extra); j = ids.index(base) if base in ids else ids.index(re.sub(r'[b-z]$', '', [x for x in ids if x.startswith(base)][-1]))
            while j + 1 < len(ids) and ids[j + 1].startswith(base) and ids[j + 1] != base: j += 1
            new = copy.deepcopy(trs[ids.index(base)]); trs[j].addnext(new)
            trs.insert(j + 1, new); ids.insert(j + 1, extra)
        for tr, rid in zip(trs, ids):
            if not tr.findall('a:tc', NS): continue
            row_has_slot = any(SAMPLE.match((r.findtext('a:t', '', NS) or '').strip()) for r in tr.iter(A + 'r'))
            if row_has_slot and '.page' not in name and f'data-id="{rid}c' not in page:
                tbl.remove(tr); continue                           # row the page deleted (B4.7)
            c = 0
            for tc in tr.findall('a:tc', NS):
                if tc.get('hMerge') or tc.get('vMerge'): c += 1; continue
                fill_cell(tc, f'{rid}c{c}', done); TCMAP[f'{rid}c{c}'] = (n, name, tc); c += 1
        # cells are counted as pptx_to_sheet counts them: merged continuation cells are skipped, not numbered
# slots whose template cell has no run (EN slide 1 date): add one run with the page's slot format
SPEC = {x['id']: x for x in D['slots']}
for n, slide in enumerate(prs.slides, 1):
    for sh in slide.shapes:
        if not sh.has_table: continue
        for sid in [k for k in E if re.match(re.escape(PFX + sh.name) + r'\.r\d+c\d+\.0$', k) and k not in done]:
            r_, c_ = map(int, re.search(r'\.r(\d+)c(\d+)\.0$', sid).groups())
            cell = sh.table.cell(r_, c_); para = cell.text_frame.paragraphs[0]
            if para.runs: continue
            fld = para._p.find('a:fld', NS)
            if fld is not None:                                   # EN slide 1 date is a datetime field: freeze it as text
                fld.tag = A + 'r'
                for k in ('id', 'type'): fld.attrib.pop(k, None)
                fld.find('a:t', NS).text = str(E[sid]); done.add(sid); continue
            sp = SPEC[sid]; run = para.add_run(); run.text = str(E[sid])
            run.font.size = __import__('pptx').util.Pt(sp['size_pt']); run.font.bold = sp['bold']
            run.font.name = 'Segoe UI'; run.font.color.rgb = __import__('pptx').dml.color.RGBColor.from_string(sp['color'].lstrip('#'))
            para.alignment = {'right': 3, 'center': 2, 'left': 1}[sp['align']]
            done.add(sid)
missing = sorted(k for k in E if k.startswith(PFX) and (AR or not k.startswith('ar.')) and 'chart' not in k and k not in done)

# charts
import subprocess, tempfile
def _chrome():                                              # CHROME env wins; else first browser found on this machine
    import shutil
    for c in (os.environ.get('CHROME'), '/opt/pw-browsers/chromium',
              '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
              r'C:\Program Files\Google\Chrome\Application\chrome.exe',
              r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
              shutil.which('google-chrome'), shutil.which('chromium'), shutil.which('chrome')):
        if c and os.path.exists(c): return c
    sys.exit('pptx_fill: no Chrome found; set CHROME to the Chrome binary')
CHROME = _chrome()
# One profile folder for every chart this machine draws, kept between runs: a fresh profile per chart costs Chrome
# most of its start time (macOS test machine, 14 Dec 2026: about 8 minutes a run with fresh profiles).
PROFILE = os.path.join(tempfile.gettempdir(), 'dmw-chart-chrome').replace('\\', '/')
from pptx.parts.image import ImagePart, Image
# DEPRECATED (Atif, 22 Dec 2026, TREE A2c.2): the "Historical Tadawul P/E & DY" chart is no longer made. Its box and heading
# come off slide 1 in both decks; the templates are unchanged, so nothing else on the slide moves. Do not draw it again.
STOPPED = 's1.chart2'
gone = png.pop(PFX + STOPPED, None)
if gone is not None:
    gone._element.getparent().remove(gone._element)
for sh in prs.slides[0].shapes:
    if sh.name == 's1.charts' and sh.has_table:
        trs = sh._element.findall('.//a:tr', NS); cells = trs[0].findall('a:tc', NS)
        col = next(k for k, tc in enumerate(cells) if re.search(r'P/E|مكرر الربحية', ''.join(t.text or '' for t in tc.iter(A + 't'))))
        for t in cells[col].iter(A + 't'): t.text = ''
        for tr in trs:                                                 # and the rule under its heading
            tc = tr.findall('a:tc', NS)[col]
            for ln in [x for k in ('lnT', 'lnB') for x in tc.findall('a:tcPr/a:' + k, NS)]:
                for x in list(ln): ln.remove(x)
                etree.SubElement(ln, A + 'noFill')
for sid, sh in png.items():
    f = {'s1.chart1': 'tasi_perf', 's3.chart1': 'sector_ytd'}.get(sid[len(PFX):])
    svg = open(f"{CH}/{f}{'_ar' if AR else ''}.svg", encoding='utf-8').read()
    w, hgt = round(sh.width / 914400 * 96), round(sh.height / 914400 * 96)
    with tempfile.TemporaryDirectory() as td:
        open(f'{td}/c.html', 'w', encoding='utf-8').write(
            f'<html><body style="margin:0;overflow:hidden"><div style="width:{w}px;height:{hgt}px">{svg}</div>'
            '<style>svg{width:100%;height:100%;display:block}</style></body></html>')
        td = td.replace('\\', '/')
        # its own profile (PROFILE), never the profile of the Chrome that is open for Claude in Chrome (that Chrome
        # would take the request over and write no picture), and no dependence on the home folder
        cmd = [CHROME, '--headless', '--no-sandbox', '--hide-scrollbars', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
               f'--user-data-dir={PROFILE}', '--force-device-scale-factor=3', f'--window-size={w},{hgt}', f'--screenshot={td}/c.png',
               'file://' + ('' if td.startswith('/') else '/') + f'{td}/c.html']
        r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=180)
        if not os.path.exists(f'{td}/c.png'):
            sys.exit(f'pptx_fill: Chrome did not draw the chart {sid} (exit {r.returncode}): {(r.stderr or r.stdout).strip()[-600:]}')
        data = open(f'{td}/c.png', 'rb').read()
    blip = sh._element.find('.//a:blip', NS)
    ip = ImagePart.new(prs.part.package, Image.from_blob(data))
    blip.set('{%s}embed' % NS['r'], sh.part.relate_to(ip, 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/image'))
prs.save(OUT)
_map = {}
for cid, (n, name, tc) in TCMAP.items():
    tr = tc.getparent(); tbl = tr.getparent()
    if tbl is None: continue                                   # row deleted after it was filled
    _map[cid] = [n, name, tbl.findall('a:tr', NS).index(tr), tr.findall('a:tc', NS).index(tc)]
json.dump(_map, open(OUT + '.slots.json', 'w', encoding='utf-8'), indent=0)
print(f'{OUT}: {len(done)} slots written, {sum(1 for k in done if E.get(k) == "TK")} TK; not placed: {missing}')
