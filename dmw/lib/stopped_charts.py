"""Charts that are not made, and what comes off the slide with them. The one switch, read by charts.py, build.py, build_ar.py
and pptx_fill.py. Atif, 22 Dec 2026: the P/E and DY chart. Atif, 23 Dec 2026: the TASI Performance chart ("perm depreciated ...
this chart area will stay blank for some time") and the Sector Performance YTD chart ("until I say otherwise").
Only a person may take a line out. The templates are unchanged, so a chart comes back by removing its line."""
import re
from lxml import etree

# box: (chart file, table that holds its heading, heading words EN|AR)
STOPPED = {
    's1.chart1': ('tasi_perf', 's1.charts', r'TASI Performance|أداء مؤشر السوق'),
    's1.chart2': (None, 's1.charts', r'P/E|مكرر الربحية'),
    's3.chart1': ('sector_ytd', 's3.tasi', r'Sector Performance YTD|أداء القطاعات منذ بداية العام'),
}
FILES = {f for f, _, _ in STOPPED.values() if f}
_A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
A = '{%s}' % _A


def _no_line(tc):
    for ln in [x for k in ('lnT', 'lnB') for x in tc.findall(f'{A}tcPr/{A}{k}')]:
        for x in list(ln): ln.remove(x)
        etree.SubElement(ln, A + 'noFill')


def clear_heading(slide, box):
    """Take the heading of a stopped chart, and the rules under it, off its table. Nothing else on the slide moves."""
    _, table, words = STOPPED[box]
    for sh in slide.shapes:
        if sh.name != table or not sh.has_table: continue
        trs = sh._element.findall(f'.//{A}tr')
        for i, tr in enumerate(trs):
            tcs = tr.findall(A + 'tc')
            for k, tc in enumerate(tcs):
                if not re.search(words, ''.join(t.text or '' for t in tc.iter(A + 't'))): continue
                for t in tc.iter(A + 't'): t.text = ''
                span = int(tc.get('gridSpan', 1))
                for row in (trs if table == 's1.charts' else trs[i:i + 16]):       # slide 3: from the heading to the rule under the chart
                    for c in row.findall(A + 'tc')[k:k + span]: _no_line(c)
                return True
    return False
