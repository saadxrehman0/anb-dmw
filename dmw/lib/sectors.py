"""The sector lines read from Tadawul's Indices Performance page (dmw/extracts/<day>/indices-performance-extract.json).
An unchanged sector: Tadawul prints "-" where the % change goes ("Household & Personal Products 4,109.12 - || Prev. Close
4,109.12 ...", 15 Dec 2026). load() gives it as 0.00% when the last close equals Prev. Close; the file keeps the text as
printed. A "-" with any other close, or a line in no known form, is left out with an ALERT (its figures stay TK).
Self-test: python3 dmw/lib/sectors.py"""
import json, os, re

LINE = re.compile(r'(.+?) (-?[\d,]+\.\d+) (-?[\d.]+)% \|\| ')
DASH = re.compile(r'(.+?) (-?[\d,]+\.\d+) [-–—] (\|\| .*?Prev\. Close (-?[\d,]+\.\d+).*)', re.S)


def line(txt):
    """The line with a % change in it, or None."""
    if LINE.match(txt):
        return txt
    m = DASH.match(txt)
    return f'{m.group(1)} {m.group(2)} 0.00% {m.group(3)}' if m and m.group(2) == m.group(4) else None


def load(path, say=print):
    if not os.path.exists(path):
        return {}
    with open(path, encoding='utf-8') as fh:
        d = json.load(fh)
    out = {k: line(t) for k, t in d.items()}
    for k, t in out.items():
        if t is None:
            say(f'ALERT sector {k}: line not read ({d[k][:60]}): its figures TK')
    return {k: t for k, t in out.items() if t is not None}


if __name__ == '__main__':
    A = 'Banks 11,686.05 -1.04% || Prev. Close 11,808.97 Open 1.00'
    assert line(A) == A
    assert line('Household & Personal Products 4,109.12 - || Prev. Close 4,109.12 Open 4,143.65 Day Range 4,164.37 - 4,102.21') == \
        'Household & Personal Products 4,109.12 0.00% || Prev. Close 4,109.12 Open 4,143.65 Day Range 4,164.37 - 4,102.21'
    assert line('Banks 11,686.05 - || Prev. Close 11,808.97 Open 1.00') is None and line('Banks') is None
    print('ok')
