"""Stopped charts stay off slides 1 and 3, with their headings, in both templates (Atif, 22 and 23 Dec 2026). Run: python3 dmw/tests/test_stopped_charts.py"""
import os, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path.insert(0, os.path.join(R, 'lib'))
from pptx import Presentation                                                # noqa: E402
import stopped_charts as s                                                   # noqa: E402
assert set(s.STOPPED) == {'s1.chart1', 's1.chart2', 's3.chart1'}, 'only a person may bring a chart back: change this line with it'
for lang in ('EN', 'AR'):
    p = Presentation(f'{R}/templates/DMW Template v2 - {lang}.pptx')
    text = lambda: [c.text for i in (0, 2) for x in p.slides[i].shapes if x.has_table for r in x.table.rows for c in r.cells if c.text]
    a = text()
    for box in s.STOPPED: assert s.clear_heading(p.slides[int(box[1]) - 1], box), (lang, box)
    assert len(a) - len(text()) == 3, (lang, 'only the three chart headings come off')
print('PASS stopped charts: three headings off, nothing else changed')
