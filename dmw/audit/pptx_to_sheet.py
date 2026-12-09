"""Convert one DMW template .pptx (slides 1-3) into page HTML in the same form as the EN template
artifact: absolutely placed tables read from the file's own geometry, labels fixed, every sample
value a blank slot (span.slot, data-id) that keeps its run formatting.
Usage (as a module): sheets, slots, pics = convert(path, prefix)   prefix e.g. 'ar.'
Slot rule: a run whose text is a template sample (a [.. paste] placeholder, a number, a % or bps
figure, or an amount with a unit word) is a slot; every other run is fixed text."""
import re, zipfile, base64, html
from lxml import etree
NS = {'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
      'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
      'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
EMU = 914400
SAMPLE = re.compile(r'^(\[.*\]|[-(]?\d[\d,]*(\.\d+)?\)?%?( bps)?|[-]?\d[\d,.]*%?\s*(مليار|مليون) ريال)$')
FONT = 'Segoe UI,Tahoma,sans-serif'
inch = lambda v: f'{int(v) / EMU:.4f}in'

def color(el, theme):
    if el is None: return None
    s = el.find('a:srgbClr', NS)
    if s is not None: return '#' + s.get('val').upper()
    s = el.find('a:schemeClr', NS)
    if s is not None: return theme.get(s.get('val'), '#241F20')
    return None

def en_geometry(path):
    """{table name: (left emu, total width emu, [col widths])} from a template, for mirroring."""
    z = zipfile.ZipFile(path); g = {}
    for n in (1, 2, 3):
        sx = etree.fromstring(z.read(f'ppt/slides/slide{n}.xml'))
        for fr in sx.iter('{%s}graphicFrame' % NS['p']):
            cols = [int(c.get('w')) for c in fr.find('.//a:tblGrid', NS)]
            g[fr.find('.//p:cNvPr', NS).get('name')] = (int(fr.find('.//a:off', NS).get('x')), sum(cols), cols)
        for fr in sx.iter('{%s}pic' % NS['p']):
            g[fr.find('.//p:cNvPr', NS).get('name')] = (int(fr.find('.//a:off', NS).get('x')), int(fr.find('.//a:ext', NS).get('cx')), None)
    return g

def convert(path, prefix='', mirror=None, page_w=7772400):
    """mirror: en_geometry() of the EN template. Each AR table with the same name and column count
    takes the EN column widths in reverse order and the mirrored left edge (Saad, 10 Dec 2026)."""
    z = zipfile.ZipFile(path)
    th = etree.fromstring(z.read('ppt/theme/theme1.xml'))
    theme = {}
    for c in th.find('.//a:clrScheme', NS):
        v = c.find('a:srgbClr', NS); s = c.find('a:sysClr', NS)
        theme[etree.QName(c).localname] = '#' + (v.get('val') if v is not None else s.get('lastClr')).upper()
    theme.update({'tx1': theme.get('dk1'), 'bg1': theme.get('lt1'), 'tx2': theme.get('dk2'), 'bg2': theme.get('lt2')})
    sheets, slots, pics = [], [], {}
    for n in (1, 2, 3):
        sx = etree.fromstring(z.read(f'ppt/slides/slide{n}.xml'))
        rels = etree.fromstring(z.read(f'ppt/slides/_rels/slide{n}.xml.rels'))
        rid = {r.get('Id'): r.get('Target') for r in rels}
        def img(r):
            t = rid[r].replace('../', 'ppt/')
            ext = t.rsplit('.', 1)[1].lower()
            return f'data:image/{"jpeg" if ext in ("jpg","jpeg") else ext};base64,' + base64.b64encode(z.read(t)).decode()
        out = []
        for fr in sx.iter('{%s}graphicFrame' % NS['p'], '{%s}pic' % NS['p']):
            name = fr.find('.//p:cNvPr', NS).get('name')
            off = fr.find('.//a:off', NS); ext = fr.find('.//a:ext', NS)
            x, y, w, h = off.get('x'), off.get('y'), ext.get('cx'), ext.get('cy')
            if etree.QName(fr).localname == 'pic':
                src = img(fr.find('.//a:blip', NS).get('{%s}embed' % NS['r']))
                if mirror and name in mirror and mirror[name][2] is None:
                    x, w = str(page_w - mirror[name][0] - mirror[name][1]), str(mirror[name][1])
                box = f'left:{inch(x)};top:{inch(y)};width:{inch(w)};height:{inch(h)}'
                if 'chart' in name:
                    sid = prefix + name
                    pics[sid] = src
                    slots.append({'id': sid, 'kind': 'chart image', 'box_in': f'{int(w)/EMU:.2f} x {int(h)/EMU:.2f} in', 'sample': 'template placeholder image'})
                    out.append(f'<div class="pic slot" data-id="{sid}" style="{box}"></div>')
                else:
                    out.append(f'<img alt="" src="{src}" style="position:absolute;{box}">')
                continue
            tbl = fr.find('.//a:tbl', NS)
            cols = [g.get('w') for g in tbl.find('a:tblGrid', NS)]
            if mirror and name in mirror and mirror[name][2] and len(mirror[name][2]) == len(cols) and not name.endswith('.page'):
                el, ew, ec = mirror[name]
                cols = [str(c) for c in reversed(ec)]; x = str(page_w - el - ew)
            rows = []
            for r, tr in enumerate(tbl.findall('a:tr', NS)):
                cells = []
                for c, tc in enumerate(tr.findall('a:tc', NS)):
                    if tc.get('hMerge') or tc.get('vMerge'): continue
                    cells.append(cell(tc, f'{prefix}{name}.r{r}c{c}', theme, img, slots))
                rows.append(f'<tr style="height:{inch(tr.get("h"))}">' + ''.join(cells) + '</tr>')
            cg = ''.join(f'<col style="width:{inch(w_)}">' for w_ in cols)
            out.append(f'<table class="t" data-frame="{prefix}{name}" style="left:{inch(x)};top:{inch(y)};width:{inch(sum(int(c_) for c_ in cols))}"><colgroup>{cg}</colgroup>' + ''.join(rows) + '</table>')
        sheets.append(''.join(out))
    return sheets, slots, pics

def cell(tc, cid, theme, img, slots):
    pr = tc.find('a:tcPr', NS)
    g = lambda k, d: int(pr.get(k, d)) if pr is not None else d
    st = [f'padding:{inch(g("marT",45720))} {inch(g("marR",91440))} {inch(g("marB",45720))} {inch(g("marL",91440))}',
          'vertical-align:' + {'ctr': 'middle', 'b': 'bottom'}.get(pr.get('anchor') if pr is not None else None, 'top')]
    if pr is not None:
        for side, css in (('lnL', 'left'), ('lnR', 'right'), ('lnT', 'top'), ('lnB', 'bottom')):
            ln = pr.find('a:' + side, NS)
            if ln is not None and ln.find('a:solidFill', NS) is not None and int(ln.get('w', '12700')) > 0:
                st.insert(0, f'border-{css}:{int(ln.get("w", "12700")) / 12700:.2f}pt solid {color(ln.find("a:solidFill", NS), theme)}')
        sf = pr.find('a:solidFill', NS)
        if sf is not None: st.append('background-color:' + color(sf, theme))
        bf = pr.find('a:blipFill', NS)
        if bf is not None:
            st.append(f'background:url({img(bf.find("a:blip", NS).get("{%s}embed" % NS["r"]))}) center/contain no-repeat')
    span = ''
    if tc.get('gridSpan'): span += f' colspan="{tc.get("gridSpan")}"'
    if tc.get('rowSpan'): span += f' rowspan="{tc.get("rowSpan")}"'
    paras = tc.findall('.//a:p', NS)
    multi = '.page.' not in cid and sum(1 for p in paras if any(SAMPLE.match((r.findtext('a:t', '', NS) or '').strip()) for r in p.findall('a:r', NS))) > 1
    body = ''.join(para(p, cid, pi, multi, theme, slots) for pi, p in enumerate(paras))
    return f'<td{span} style="{";".join(st)}">{body}</td>'

def para(p, cid, pi, multi, theme, slots):
    pp = p.find('a:pPr', NS)
    algn = {'l': 'left', 'r': 'right', 'ctr': 'center', 'just': 'justify', 'dist': 'justify'}.get(pp.get('algn') if pp is not None else None, 'left')
    rtl = pp is not None and pp.get('rtl') == '1'
    runs = p.findall('a:r', NS)
    if not runs:
        e = p.find('a:endParaRPr', NS); sz = int(e.get('sz', '1000')) / 100 if e is not None else 10
        return f'<div class="p" style="text-align:{algn};font-size:{sz:.1f}pt;line-height:{sz*1.2:.2f}pt">&#8203;</div>'
    bu = pp is not None and pp.find('a:buChar', NS) is not None
    st = [f'text-align:{algn}', 'line-height:1.2']
    if bu:
        st += ['padding-inline-start:0.1460in', 'text-indent:-0.1460in', 'margin-bottom:3.6pt']
    k, spans, only = 0, [], True
    for r in runs:
        rp = r.find('a:rPr', NS); t = r.findtext('a:t', '', NS)
        sz = int(rp.get('sz', '1000')) / 100 if rp is not None else 10
        col = color(rp.find('a:solidFill', NS), theme) if rp is not None else None
        css = [f'font-size:{sz:.1f}pt', f'font-weight:{700 if rp is not None and rp.get("b") == "1" else 400}', f'color:{col or "#241F20"}', f'font-family:{FONT}']
        if rp is not None and rp.get('cap') == 'all': css.append('text-transform:uppercase')
        if rp is not None and rp.get('spc'): css.append(f'letter-spacing:{int(rp.get("spc"))/100:.2f}pt')
        if SAMPLE.match(t.strip()) and ".page." not in cid:
            sid = f'{cid}.p{pi}.{k}' if multi else f'{cid}.{k}'; k += 1
            sign = '%' in t or 'bps' in t
            if not re.search('[\u0600-\u06FF]', t): css.append('direction:ltr;unicode-bidi:isolate')
            slots.append({'id': sid, 'font': 'Segoe UI', 'italic': False, 'size_pt': sz, 'bold': 'font-weight:700' in css[1], 'color': col or '#241F20', 'align': algn, 'sample': t} | ({'color_rule': '+ve #00B050, -ve #FF0000, zero #241F20'} if sign else {}))
            spans.append(f'<span class="slot" data-id="{sid}"{" data-sign=1" if sign else ""} style="{";".join(css)}"></span>')
        else:
            if t.strip():
                only = False
                fid = f'{cid}.p{pi}.h{len(spans)}'
                slots.append({'id': fid, 'font': 'Segoe UI', 'size_pt': sz, 'bold': 'font-weight:700' in css[1], 'italic': False,
                              'color': col or '#241F20', 'align': algn, 'kind': 'Static text (fixed)', 'sample': t})
                spans.append(f'<span class="fx" data-id="{fid}" style="{";".join(css)}">{html.escape(t)}</span>')
            else:
                spans.append(f'<span style="{";".join(css)}">{html.escape(t)}</span>')
    cls = 'p' + (' bu' if bu else '') + (' dataonly' if only else '')
    return f'<div class="{cls}"{" dir=rtl" if rtl else ""} style="{";".join(st)};font-size:{sz:.1f}pt">{"".join(spans)}</div>'
