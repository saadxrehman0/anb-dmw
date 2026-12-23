#!/usr/bin/env python3
"""Make the two files the team gets on WhatsApp for one DMW edition.

    python3 dmw/ops/whatsapp_files.py 2026-12-14
        [--template-dir DIR]   folder holding the previous edition's two files
                               (default: newest earlier edition folder in the
                               work-drive Submission tree, then ~/Desktop/DMW <date>;
                               none on this machine: a plain starter made here)
        [--out DIR]            default ~/Desktop/DMW YYYYMMDD
        [--html PATH]          default ~/dmw-work/<edition>/out/index.html
        [--news PICKS.csv]     default dmw/news/<edition>/picks.csv

Writes, from the previous edition's files used read-only as templates:
    DMW Write Up - YYYYMMDD.docx        Economic / Corporate news (approved picks),
                                        GLOBAL and TASI bullets EN+AR, Event and
                                        Economic calendar tables EN+AR
    Calendar - YYYYMMDD.xlsx            the same calendar rows
(names from dmw/lib/names.py: every name ends with " - YYYYMMDD"; templates found under old or new names)

Every value comes from the edition's rebuilt deck page (index.html, the EDITION
slot map) except the news, which comes from the edition's approved picks. A
section whose value is TK or empty is left out and listed in the report; the
files never carry TK. Every Write Up table is set to AutoFit to Window
(tblW pct 5000, tblLayout autofit, no fixed dxa cell widths).
Nothing is sent anywhere.
"""
import argparse, copy, csv, datetime as dt, glob, json, os, re, shutil, sys, zipfile
from xml.sax.saxutils import escape

import docx
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, "dmw", "lib"))
import names
# the team work drive's Submission tree; DMW_SUBMISSION overrides the search
WORKDRIVE = os.environ.get("DMW_SUBMISSION") or next(iter(sorted(glob.glob(os.path.expanduser(
    "~/Library/CloudStorage/GoogleDrive-*/.shortcut-targets-by-id/*/2026/03. Submission")))), "")
AR_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
AR_MONTHS = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو",
             "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]

left_out = []


def is_tk(v):
    return v is None or not str(v).strip() or re.search(r"\bTK\b", str(v)) is not None


# ---------------------------------------------------------------- inputs
def load_slots(path):
    s = open(path, encoding="utf-8").read()
    i = s.find("const EDITION=")
    if i < 0:
        sys.exit(f"no EDITION slot map in {path}")
    obj, _ = json.JSONDecoder().raw_decode(s[i + len("const EDITION="):])
    return obj


def ar_date(d):
    return f"{d.day} {AR_MONTHS[d.month - 1]} {d.year}م".translate(AR_DIGITS)


def row_ids(sl, *base):
    """The calendar's rows on deck slide 2, top to bottom: the template's three and every row the build
    added after the last one (r8b, r8c ... and r15b, r15c ...). No limit on their number."""
    pat = re.compile(rf"s2\.flow\.r(({'|'.join(map(str, base))})(\D*?))c0\.0")
    found = [m for m in map(pat.fullmatch, sl) if m]
    return [m.group(1) for m in sorted(found, key=lambda m: (int(m.group(2)), len(m.group(3)), m.group(3)))]


def calendars(sl):
    """Every event row (r6 on) and economic row (r13 on) of deck slide 2."""
    ev, eco = [], []
    for r in row_ids(sl, 6, 7, 8):
        en = [sl.get(f"s2.flow.r{r}c{c}.0") for c in (0, 1, 2)]
        ar = [sl.get(f"ar.s2.flow.r{r}c{c}.0") for c in (0, 3)]  # event, company
        if all(is_tk(x) for x in en):
            continue
        if any(is_tk(x) for x in en + ar):
            left_out.append(f"Event calendar row r{r} ({en[1]}): a value is TK")
            continue
        d = dt.datetime.strptime(en[0], "%d-%b-%y").date()
        ev.append(dict(date=d, company=en[1], event=en[2], event_ar=ar[0], company_ar=ar[1]))
    for r in row_ids(sl, 13, 14, 15):
        en = [sl.get(f"s2.flow.r{r}c{c}.0") for c in (0, 1, 3, 4)]
        ar = [sl.get(f"ar.s2.flow.r{r}c{c}.0") for c in (2,)]
        if all(is_tk(x) for x in en):
            continue
        if any(is_tk(x) for x in en + ar):
            left_out.append(f"Economic calendar row r{r} ({en[1]}): a value is TK")
            continue
        d = dt.datetime.strptime(en[0], "%d-%b-%y").date()
        eco.append(dict(date=d, event=en[1], prior=en[2], est=en[3], event_ar=ar[0]))
    return ev, eco


def news(picks_path, edition):
    out = {"Economic": [], "Corporate": []}
    if not os.path.exists(picks_path):
        return out
    urls = {}
    items = os.path.join(os.path.dirname(picks_path), "items.csv")
    if os.path.exists(items):
        for row in csv.DictReader(open(items, encoding="utf-8")):
            urls[row["id"]] = row.get("url", "")
    for row in csv.DictReader(open(picks_path, encoding="utf-8")):
        # every Economic item, the draft-only ones included, sits under Economic (D1.4, Saad 17 Dec 2026)
        sec = ((row.get("slot") or row.get("section") or "").split() or [""])[0]
        if sec not in out:
            continue
        en, ar = row.get("text_en", ""), row.get("text_ar", "")
        if is_tk(en) or is_tk(ar):
            left_out.append(f"{sec} news {row.get('id')}: text is TK or empty")
            continue
        out[sec].append(dict(en=en, ar=ar, url=urls.get(row.get("id"), "")))
    return out


def starter():
    """A plain pair to fill when no earlier edition's files are on this machine: same sections, tables and columns, no logo."""
    import tempfile, openpyxl
    from docx.opc.constants import RELATIONSHIP_TYPE as RT
    from openpyxl.styles import Alignment, Font, PatternFill
    d = tempfile.mkdtemp(prefix="dmw-wa-"); w, x = os.path.join(d, names.write_up("20000101")), os.path.join(d, names.calendar("20000101"))
    doc = docx.Document()
    for sec in ("Economic", "Corporate"):
        doc.add_heading(sec, 1); doc.add_paragraph("en"); doc.add_paragraph("ar")
        hl = OxmlElement("w:hyperlink"); hl.set(qn("r:id"), doc.part.relate_to("https://example.com", RT.HYPERLINK, is_external=True))
        r = OxmlElement("w:r"); t = OxmlElement("w:t"); t.text = "url"; r.append(t); hl.append(r)
        doc.add_paragraph()._p.append(hl); doc.add_paragraph()
    for sec in ("GLOBAL", "TASI"):
        doc.add_heading(sec, 1); doc.add_paragraph("en"); doc.add_paragraph("ar")
    heads = (("Event Calendar", ["Date", "Company", "Event"]), ("تقويم الأحداث", ["الحدث", "الشركة", "التاريخ"]),
             ("Economic Calendar", ["Date", "Event", "Prior", "Estimate"]), ("التقويم الاقتصادي", ["التقديرات", "السابق", "الحدث", "التاريخ"]))
    for title, cols in heads:
        t = doc.add_table(3, len(cols)); t.style = "Table Grid"
        t.rows[0].cells[0].merge(t.rows[0].cells[-1]).text = title
        for c, h in zip(t.rows[1].cells, cols): c.text = h
        for row in t.rows[:2]:
            for c in row.cells:
                for run in c.paragraphs[0].runs: run.bold = True
        if ARABIC.search(title):
            for c in [c for row in t.rows for c in row.cells]:
                ppr = c.paragraphs[0]._p.get_or_add_pPr()
                if ppr.find(qn("w:bidi")) is None: ppr.insert(0, OxmlElement("w:bidi"))
                if c.text: set_par_text(c.paragraphs[0], c.text)
        doc.add_paragraph()
    doc.save(w)
    wb = openpyxl.Workbook(); s = wb.active; s.title = "Calendar"
    for at, (title, cols) in zip(("B", "G", "N", "S"), heads):
        c0 = col_idx(at); s[f"{at}2"] = title; s[f"{at}2"].font = Font(bold=True)
        for i, h in enumerate(cols):
            c = s.cell(3, c0 + i, h); c.font = Font(bold=True); c.fill = PatternFill("solid", fgColor="D9E2EC"); c.alignment = Alignment(horizontal="center")
            v = s.cell(4, c0 + i, dt.date(2000, 1, 1) if h == "Date" else "x"); v.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            if ARABIC.search(title): c.alignment = Alignment(horizontal="center", readingOrder=2); v.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True, readingOrder=2)
            if h == "Date": v.number_format = "dd-mmm-yy"
    for c, wide in dict(B=12, C=24, D=30, G=30, H=24, I=18, N=12, O=36, P=11, Q=11, S=11, T=11, U=36, V=18).items(): s.column_dimensions[c].width = wide
    wb.save(x)
    return w, x


def find_templates(edition, given):
    ed = edition.replace("-", "")
    cands = []
    if given:
        cands.append(given)
    else:
        dirs = glob.glob(os.path.join(WORKDRIVE, "*", "2026????")) + \
            glob.glob(os.path.expanduser("~/Desktop/DMW 2026????"))
        for d in sorted(dirs, key=lambda p: os.path.basename(p)[-8:], reverse=True):
            if os.path.basename(d)[-8:] < ed:
                cands.append(d)
    for d in cands:
        w = names.find(d, names.WRITE_UP, "docx")
        x = names.find(d, names.CALENDAR, "xlsx")
        if w and x:
            return w[-1], x[-1]
    if not given:                                    # a laptop without the work drive and with no earlier pair (Atif, 23 Dec 2026)
        return starter()
    sys.exit("no folder with a DMW Write Up docx and a Calendar xlsx before " + ed)


# ---------------------------------------------------------------- docx
def set_par_text(p, text):
    runs = p.runs
    if not runs:
        p.add_run(text)
        runs = p.runs
    runs[0].text = text
    for r in runs[1:]:
        r._r.getparent().remove(r._r)
    if ARABIC.search(text):
        rtl_runs(runs[0]._r, text)


ARABIC = re.compile("[\u0600-\u06FF]")
LATIN = re.compile(r"([A-Za-z0-9][A-Za-z0-9&.+\- ]*[A-Za-z][A-Za-z0-9&.+\- ]*[A-Za-z0-9+]|[A-Za-z][A-Za-z0-9+])")


def rtl_runs(r, text):
    """Arabic text runs right to left, a Latin name or ticker inside it left to right. Without the run mark Word turns the brackets
    round and swaps the words beside a ticker (seen on the 23 Dec 2026 edition)."""
    at = r
    for part in [x for x in LATIN.split(text) if x]:
        new = copy.deepcopy(r)
        for t in new.findall(qn("w:t"))[1:]: new.remove(t)
        t = new.find(qn("w:t")); t.text = part; t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        pr = new.find(qn("w:rPr"))
        if pr is None: pr = OxmlElement("w:rPr"); new.insert(0, pr)
        for x in pr.findall(qn("w:rtl")): pr.remove(x)
        if not LATIN.fullmatch(part):
            mark = OxmlElement("w:rtl"); after = next((pr.find(qn(f"w:{n}")) for n in ("cs", "em", "lang", "eastAsianLayout", "specVanish", "oMath") if pr.find(qn(f"w:{n}")) is not None), None)
            pr.append(mark) if after is None else after.addprevious(mark)
        at.addnext(new); at = new
    r.getparent().remove(r)


def set_cell_text(cell, text):
    set_par_text(cell.paragraphs[0], text)
    for p in cell.paragraphs[1:]:
        p._p.getparent().remove(p._p)


def set_link(d, p_el, url):
    """The template's link line is a w:hyperlink (its runs are not in p.runs):
    point it at the new URL and show the URL as its text."""
    from docx.opc.constants import RELATIONSHIP_TYPE as RT
    hls = p_el.findall(qn("w:hyperlink"))
    if not hls:
        set_par_text(docx.text.paragraph.Paragraph(p_el, d), url)
        return
    for r in p_el.findall(qn("w:r")):  # stray runs outside the link
        p_el.remove(r)
    for hl in hls[1:]:
        p_el.remove(hl)
    hl = hls[0]
    hl.set(qn("r:id"), d.part.relate_to(url, RT.HYPERLINK, is_external=True))
    runs = hl.findall(qn("w:r"))
    for r in runs[1:]:
        hl.remove(r)
    ts = runs[0].findall(qn("w:t"))
    for t in ts[1:]:
        runs[0].remove(t)
    ts[0].text = url


def autofit(tbl):
    tblPr = tbl._tbl.tblPr
    w = tblPr.find(qn("w:tblW"))
    if w is None:
        w = OxmlElement("w:tblW")
        tblPr.append(w)
    w.set(qn("w:w"), "5000")
    w.set(qn("w:type"), "pct")
    lay = tblPr.find(qn("w:tblLayout"))
    if lay is None:
        lay = OxmlElement("w:tblLayout")
        # schema order: tblLayout comes after tblW/jc/tblCellSpacing/tblInd/tblBorders/shd
        anchor = None
        for tag in ("w:tblCellMar", "w:tblLook", "w:tblCaption", "w:tblDescription"):
            anchor = tblPr.find(qn(tag))
            if anchor is not None:
                break
        if anchor is not None:
            anchor.addprevious(lay)
        else:
            tblPr.append(lay)
    lay.set(qn("w:type"), "autofit")
    for tcW in tbl._tbl.iter(qn("w:tcW")):
        if tcW.get(qn("w:type")) == "dxa":
            tcW.set(qn("w:type"), "auto")
            tcW.set(qn("w:w"), "0")


def fill_table(tbl, rows):
    """Rows 0-1 are title and header; row 2 is the prototype data row."""
    trs = tbl._tbl.findall(qn("w:tr"))
    proto = trs[2]
    for tr in trs[2:]:
        tbl._tbl.remove(tr)
    for vals in rows:
        tr = copy.deepcopy(proto)
        tbl._tbl.append(tr)
        tcs = tr.findall(qn("w:tc"))
        for tc, v in zip(tcs, vals):
            cell = docx.table._Cell(tc, tbl)
            set_cell_text(cell, v)


def build_docx(tpl, out, slots, ev, eco, nws):
    d = docx.Document(tpl)
    body = d.element.body
    # sections: Heading 1 paragraph -> list of following elements until next Heading 1 / table
    kids = list(body.iterchildren())
    secs, cur = {}, None
    for el in kids:
        if el.tag == qn("w:p"):
            p = docx.text.paragraph.Paragraph(el, d)
            if p.style.name == "Heading 1":
                cur = p.text.strip()
                secs[cur] = [el]
                continue
        if el.tag == qn("w:tbl"):
            cur = None
        if cur:
            secs[cur].append(el)

    def P(el):
        return docx.text.paragraph.Paragraph(el, d)

    def drop(name):
        for el in secs.get(name, []):
            body.remove(el)

    # news: rebuild each section from the template's first item (EN, AR, URL, blank)
    for name in ("Economic", "Corporate"):
        els = secs.get(name)
        if not els:
            continue
        items = nws.get(name, [])
        if not items:
            left_out.append(f"{name} news: no approved items for this edition")
            drop(name)
            continue
        proto = els[1:5]
        for el in els[1:]:
            body.remove(el)
        anchor = els[0]
        for it in items:
            for k, (src, text) in enumerate(zip(proto, (it["en"], it["ar"], it["url"], ""))):
                el = copy.deepcopy(src)
                if k == 2:
                    set_link(d, el, text)
                elif text:
                    set_par_text(P(el), text)
                else:
                    for r in P(el).runs:
                        r._r.getparent().remove(r._r)
                anchor.addnext(el)
                anchor = el

    # GLOBAL and TASI: EN paragraph then AR paragraph after the heading
    for name, key in (("GLOBAL", "s1.news.r2c0.p0.0"), ("TASI", "s1.news.r2c0.p1.0")):
        els = secs.get(name)
        if not els:
            continue
        en, ar = slots.get(key), slots.get("ar." + key)
        if is_tk(en) or is_tk(ar):
            left_out.append(f"{name} bullet: deck slot {key} is TK")
            drop(name)
            continue
        set_par_text(P(els[1]), en)
        set_par_text(P(els[2]), ar)

    tbls = d.tables  # event EN, event AR, economic EN, economic AR
    fill_table(tbls[0], [[r["date"].strftime("%d-%b-%y"), r["company"], r["event"]] for r in ev])
    fill_table(tbls[1], [[r["event_ar"], r["company_ar"], ar_date(r["date"])] for r in ev])
    fill_table(tbls[2], [[r["date"].strftime("%d-%b-%y"), r["event"], r["prior"], r["est"]] for r in eco])
    fill_table(tbls[3], [[r["est"], r["prior"], r["event_ar"], ar_date(r["date"])] for r in eco])
    for t in d.tables:
        autofit(t)
    write_up_spacing(d)
    d.save(out)


def write_up_spacing(d):
    """Body paragraphs (not table cells), the same as the ANB Rough Draft tab (Saad, 14 Dec 2026;
    TREE, fixed writing rules): justified, line spacing 1.5, 0 pt before, 10 pt after. A paragraph
    with Arabic letters is right-to-left (w:bidi) so Word justifies it from the right; any other
    paragraph is left-to-right."""
    from docx.shared import Pt
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    for p in d.paragraphs:
        pf = p.paragraph_format
        pf.line_spacing = 1.5
        pf.space_before = Pt(0)
        pf.space_after = Pt(10)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        ppr = p._p.get_or_add_pPr()
        bidi = ppr.find(qn("w:bidi"))
        if re.search("[\u0600-\u06FF]", p.text):
            if bidi is None:
                bidi = OxmlElement("w:bidi")
                ppr.insert(0, bidi)
            bidi.set(qn("w:val"), "1")
        elif bidi is not None:
            ppr.remove(bidi)


# ---------------------------------------------------------------- xlsx (XML edit, keeps the logo image and styles)
def col_idx(c):
    n = 0
    for ch in c:
        n = n * 26 + ord(ch) - 64
    return n


def cell_style(sheet, ref):
    m = re.search(rf'<c r="{ref}"[^>]*?\ss="(\d+)"', sheet)
    return m.group(1) if m else None


def set_cell(row_xml, ref, value, formula=None, style=None):
    """Replace cell `ref` in a <row> keeping its style (or taking `style`); value None clears it."""
    m = re.search(rf'<c r="{ref}"(?P<a>[^>]*?)(?:/>|>.*?</c>)', row_xml, re.S)
    s = ""
    if m:
        sm = re.search(r'\ss="(\d+)"', m.group("a"))
        s = f' s="{sm.group(1)}"' if sm else ""
    if style is not None:
        s = f' s="{style}"'
    if value is None:
        new = f'<c r="{ref}"{s}/>'
    elif formula:
        new = f'<c r="{ref}"{s} t="str"><f>{formula}</f><v>{escape(str(value))}</v></c>'
    elif isinstance(value, (int, float)):
        new = f'<c r="{ref}"{s}><v>{value}</v></c>'
    else:
        new = f'<c r="{ref}"{s} t="inlineStr"><is><t xml:space="preserve">{escape(value)}</t></is></c>'
    if m:
        return row_xml[:m.start()] + new + row_xml[m.end():]
    # insert in column order
    col = col_idx(re.match(r"[A-Z]+", ref).group())
    for cm in re.finditer(r'<c r="([A-Z]+)\d+"', row_xml):
        if col_idx(cm.group(1)) > col:
            return row_xml[:cm.start()] + new + row_xml[cm.start():]
    return row_xml.replace("</row>", new + "</row>")


def serial(d):
    return (d - dt.date(1899, 12, 30)).days


def build_xlsx(tpl, out, ev, eco):
    zin = zipfile.ZipFile(tpl)
    sheet = zin.read("xl/worksheets/sheet1.xml").decode("utf-8")
    ev_cols, eco_cols = "B C D G H I".split(), "N O P Q S T U V".split()
    # how many data rows the template used (rows 4.. with a date in B or N), and the last one of each calendar:
    # a row below it takes that row's styles, else its date shows as a bare number
    used, last = 0, {"B": 4, "N": 4}
    for r in range(4, 60):
        m = re.search(rf'<row r="{r}"[^>]*>.*?</row>', sheet, re.S)
        if not m or not re.search(rf'<c r="[BN]{r}"[^>]*><v>', m.group()):
            break
        used = r - 3
        last.update({c: r for c in last if re.search(rf'<c r="{c}{r}"[^>]*><v>', m.group())})
    styles = {c: cell_style(sheet, f"{c}{last[b]}") for b, cols in (("B", ev_cols), ("N", eco_cols)) for c in cols}
    for i in range(max(used, len(ev), len(eco))):
        r = 4 + i
        m = re.search(rf'<row r="{r}"[^>]*>.*?</row>|<row r="{r}"[^>]*/>', sheet, re.S)
        if not m:                              # the template's sheet ends above: add the row
            nxt = next((x for x in re.finditer(r'<row r="(\d+)"', sheet) if int(x.group(1)) > r), None)
            at = nxt.start() if nxt else sheet.index("</sheetData>")
            sheet = sheet[:at] + f'<row r="{r}"></row>' + sheet[at:]
            m = re.search(rf'<row r="{r}"></row>', sheet)
        row = m.group()
        if row.endswith("/>"):
            row = row[:-2] + "></row>"
        e = ev[i] if i < len(ev) else None
        vals = dict(zip(ev_cols, [serial(e["date"]), e["company"], e["event"], e["event_ar"],
                                  e["company_ar"], ar_date(e["date"])] if e else [None] * 6))
        new = lambda c, b: styles[c] if r > last[b] else None
        for c in ev_cols:
            row = set_cell(row, f"{c}{r}", vals[c], style=new(c, "B") if e else None)
        k = eco[i] if i < len(eco) else None
        if k:
            for c, v in zip("N O P Q U V".split(), [serial(k["date"]), k["event"], k["prior"], k["est"],
                                                     k["event_ar"], ar_date(k["date"])]):
                row = set_cell(row, f"{c}{r}", v, style=new(c, "N"))
            row = set_cell(row, f"S{r}", k["est"], formula=f"Q{r}", style=new("S", "N"))
            row = set_cell(row, f"T{r}", k["prior"], formula=f"P{r}", style=new("T", "N"))
        else:
            for c in eco_cols:
                row = set_cell(row, f"{c}{r}", None)
        sheet = sheet[:m.start()] + row + sheet[m.end():]
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
        for it in zin.infolist():
            data = sheet.encode("utf-8") if it.filename == "xl/worksheets/sheet1.xml" else zin.read(it.filename)
            zout.writestr(it, data)


# ---------------------------------------------------------------- checks
def check_rows(docx_path, xlsx_path, sl):
    """Every calendar row on the deck page is in both files, or named in the "left out" list. Else stop."""
    import openpyxl
    t = docx.Document(docx_path).tables
    ws = openpyxl.load_workbook(xlsx_path, data_only=True).active
    for name, base, tbl, cols in (("Event", (6, 7, 8), 0, "BCD"), ("Economic", (13, 14, 15), 2, "NOPQ")):
        cells = ("c0", "c1", "c2") if tbl == 0 else ("c0", "c1", "c3", "c4")
        want = []
        for r in row_ids(sl, *base):
            v = [sl.get(f"s2.flow.r{r}{c}.0") for c in cells]
            if not all(is_tk(x) for x in v) and not any(f"{name} calendar row r{r} " in x for x in left_out):
                want.append(v)
        day = lambda v: v.strftime("%d-%b-%y") if hasattr(v, "strftime") else str(v)
        sheet = [[day(ws[f"{c}{4 + i}"].value) for c in cols] for i in range(len(want))]
        for where, got in (("Write Up", [[c.text for c in r.cells] for r in t[tbl].rows[2:]]),
                           ("Write Up Arabic", [len(t[tbl + 1].rows) - 2]), ("calendar file", sheet)):
            if got != ([len(want)] if where == "Write Up Arabic" else want):
                sys.exit(f"{name} calendar in the {where} does not match the deck page ({len(want)} rows): {got}")


def check(docx_path, xlsx_path):
    import openpyxl
    d = docx.Document(docx_path)
    txt = "\n".join(p.text for p in d.paragraphs)
    for t in d.tables:
        for row in t.rows:
            txt += "\n" + " | ".join(c.text for c in row.cells)
        assert t._tbl.tblPr.find(qn("w:tblLayout")).get(qn("w:type")) == "autofit"
        assert t._tbl.tblPr.find(qn("w:tblW")).get(qn("w:type")) == "pct"
    for p in d.paragraphs:
        pf = p.paragraph_format
        assert pf.line_spacing == 1.5 and pf.space_before.pt == 0 and pf.space_after.pt == 10, p.text[:40]
        assert p.alignment == 3, 'not justified: ' + p.text[:40]   # WD_ALIGN_PARAGRAPH.JUSTIFY
    wb = openpyxl.load_workbook(xlsx_path)
    for row in wb.active.iter_rows(values_only=True):
        txt += "\n" + " | ".join("" if v is None else str(v) for v in row)
    if re.search(r"\bTK\b", txt):
        sys.exit("TK found in output")
    return txt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("edition")
    ap.add_argument("--template-dir")
    ap.add_argument("--out")
    ap.add_argument("--html")
    ap.add_argument("--news")
    a = ap.parse_args()
    ed = a.edition.replace("-", "")
    edd = dt.datetime.strptime(ed, "%Y%m%d").date()
    html = a.html or os.path.expanduser(f"~/dmw-work/{edd.isoformat()}/out/index.html")
    picks = a.news or os.path.join(REPO, "dmw", "news", edd.isoformat(), "picks.csv")
    outdir = a.out or os.path.expanduser(f"~/Desktop/DMW {ed}")
    tpl_docx, tpl_xlsx = find_templates(ed, a.template_dir)

    slots = load_slots(html)
    ev, eco = calendars(slots)
    nws = news(picks, ed)

    os.makedirs(outdir, exist_ok=True)
    out_docx = os.path.join(outdir, names.write_up(ed))
    out_xlsx = os.path.join(outdir, names.calendar(ed))
    for p in (out_docx, out_xlsx):  # never overwrite: move an older copy aside
        if os.path.exists(p):
            old = os.path.join(outdir, "old", dt.datetime.now().strftime("%H%M%S"))
            os.makedirs(old, exist_ok=True)
            shutil.move(p, old)
    build_docx(tpl_docx, out_docx, slots, ev, eco, nws)
    build_xlsx(tpl_xlsx, out_xlsx, ev, eco)
    check(out_docx, out_xlsx)
    check_rows(out_docx, out_xlsx, slots)

    print(f"templates: {tpl_docx}\n           {tpl_xlsx}")
    print(f"deck page: {html}\nnews picks: {picks}")
    print(f"wrote {out_docx}\nwrote {out_xlsx}")
    print(f"event rows {len(ev)}, economic rows {len(eco)}, "
          f"news Economic {len(nws['Economic'])}, Corporate {len(nws['Corporate'])}")
    print("left out:" if left_out else "left out: none")
    for x in left_out:
        print("  - " + x)


if __name__ == "__main__":
    main()
