"""Build the DMW control dashboard prototype (one HTML page) from an edition build.

Usage: python3 dmw/dashboard/build_dashboard.py <built index.html> <final EN pptx> <final AR pptx> <out.html> [t-side (Saad's pick, 13 Dec)|t-light|t-dark]
  <built index.html>  output of dmw/build/run.py (EN + AR pages, slot map, EDITION values)
  <final EN/AR pptx>  the edition's final decks; only the news bullets are read from them
                      (s1.news rows 2, 6, 10 and s2.flow row 2), since run.py builds no news
The page opens empty; each section button copies its own slots from the saved edition values.
Prototype only: no live fetches (Saad, 13 Dec 2026)."""
import json, sys, pathlib
from pptx import Presentation

HERE = pathlib.Path(__file__).parent
NEWS_CELLS = {'s1.news': (2, 6, 10), 's2.flow': (2,)}


def news(pptx, pre):
    out = {}
    if not pptx or not pathlib.Path(pptx).exists():                      # live page before any deck is made
        return out
    for si, s in enumerate(Presentation(pptx).slides):
        if si > 1:
            break
        for sh in s.shapes:
            if sh.has_table and sh.name in NEWS_CELLS:
                for ri in NEWS_CELLS[sh.name]:
                    c = sh.table.rows[ri].cells[0]
                    out[f'{pre}{sh.name}.r{ri}c0'] = [p.text for p in c.text_frame.paragraphs if p.text.strip()]
    return out


def swap(h, old, new):
    assert h.count(old) == 1, f'expected one {old[:60]!r}, found {h.count(old)}'
    return h.replace(old, new)


def main(src, en, ar, out, theme='t-side', live=None):
    """live: {'edition', 'mkt', 'glob'} when dmw/dashboard/server.py serves the page on the run machine (buttons run the real jobs)."""
    h = pathlib.Path(src).read_text(encoding='utf-8')
    nw = {**news(en, ''), **news(ar, 'ar.')}
    t0, t1 = h.index('<title>'), h.index('</head>')
    head = ('<title>DMW control dashboard</title>\n<meta name="claude:search" content="A control panel for building a '
            'daily equity market report in English and Arabic. One button per section fills only that section across '
            'three report pages, with a status for each section, a live side-by-side preview and a run log of what filled '
            'what. Prototype filled from one saved sample edition.">\n'
            '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
            '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap" rel="stylesheet">\n')
    style = h[h.index('<style>', t0):t1]
    style = style.replace('</style>', (HERE / 'panel.css').read_text(encoding='utf-8')
                          + '\n.p.dataonly.bu:has(.slot:not(:empty))::before{visibility:visible!important}\n</style>')
    h = h[:t0] + head + style + h[t1:]
    b0 = h.index('<div class="bar">')
    b1 = h.index('<div class="tip" id="tip">')
    h = h[:b0] + (HERE / 'panel.html').read_text(encoding='utf-8') + h[b1:]
    # page opens empty; the edition values become the sample the buttons copy from
    h = swap(h, '<body data-m="empty"', f'<body class="{theme}" data-m="empty"')
    h = swap(h, 'const EDITION=', 'const EDITION={};const SAMPLE=')
    h = swap(h, 'window.DMW={', 'window.SAMPLE=SAMPLE;window.DMWset=setSlot;window.DMW={')
    # the old Empty / Show slots / Sample text switch is gone; its handler would catch the language buttons
    h = swap(h, "for(const b of document.querySelectorAll('.seg button'))b.addEventListener('click',()=>mode(b.dataset.m));", '')
    lv = ('<script>window.DMWLIVE=' + json.dumps(live).replace('</', '<\\/') + ';</script>\n') if live else ''
    tail = (lv + '<script id="news" type="application/json">' + json.dumps(nw, ensure_ascii=False).replace('</', '<\\/')
            + '</script>\n<script>\n' + (HERE / 'panel.js').read_text(encoding='utf-8') + '</script>\n</body>')
    h = h[:h.rindex('</body>')] + tail + h[h.rindex('</body>') + 7:]
    if out is None:
        return h
    pathlib.Path(out).write_text(h, encoding='utf-8')
    print(f'wrote {out}: {len(h):,} bytes; news cells {len(nw)}')


if __name__ == '__main__':
    main(*sys.argv[1:6])
