"""Two approved sources, one story, different figures (TREE B3.5; Atif, 23 Dec 2026: "create this rule and add to daily workflow").
For every story that runs, its figures are compared with those of each copy left out as "same event on <source> (B3)" (first_out.py finds
the pairs). A figure in one copy that the other does not have, next to a figure there of the same kind (%, SAR, USD, bps, count) about the
same thing, is an ALERT with both numbers and both sources. A figure only one copy gives is not a difference: it is extra detail.
The deck keeps the higher source's figure (B4.1); a person checks the original release. It stops nothing.
What is compared: the headline and the text the sweep saved for each copy (candidates.csv), and the drafted English text.
Usage: python3 dmw/news/figure_check.py <edition date>   writes dmw/news/<edition>/figure-check.csv (one row per difference)"""
import csv, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import first_out   # noqa: E402

SCALE = {'k': 1e-3, 'thousand': 1e-3, 'm': 1, 'mn': 1, 'mln': 1, 'million': 1, 'b': 1e3, 'bn': 1e3, 'bln': 1e3, 'billion': 1e3,
         't': 1e6, 'tn': 1e6, 'trln': 1e6, 'trillion': 1e6}
NUM = re.compile(r'(?P<cur>(?<![A-Za-z])(?:SAR|SR|USD|US\$|\$))?\s?(?(cur)|(?<![\w.,-]))(?P<n>\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)\s?'
                 r'(?P<u>%|percentage points?|percent|per cent|pps?\b|bps\b|basis points|(?:k|thousand|mn|mln|million|bn|bln|billion|tn|trln|trillion|[MBmbT])\b)?'
                 r'(?:\s(?P<cur2>riyals?|dollars?))?', re.I)
ABOUT = re.compile(r'\b(nearly|about|around|over|almost|some|exceed\w*|more than|less than|up to|approximately|roughly|close to|above)\W*$', re.I)
MONTH = r'(?:Jan|Feb|Mar|Apr|May|June?|July?|Aug|Sept?|Oct|Nov|Dec)[a-z]*\.?'
NOISE = re.compile(rf'\b{MONTH} \d{{1,2}}\b(?!%)|\b\d{{1,2}} {MONTH}\b|\b(?:14|19|20)\d\d\b(?!%|,\d|\.\d)|\b[1-4]Q\d\d\b|\b[QH]\d\b|\b[12]H\d\d\b|\b\d+[- ](?:year|month|day)s?\b', re.I)
STOP = set('the and for with its from was were that this which while after more than saudi arabia arabia\'s kingdom according year month compared '
           'earlier annual annually same period value worth total million billion percent increase decrease increased decreased rose rise rises '
           'fell fall falls up down stood reached reports report said'.split())


def stem(w):
    w = w.lower().strip("'").removesuffix("'s"); return w[:-1] if w.endswith('s') and len(w) > 4 else w


def figures(text):
    """[(kind, value, half step of the last digit shown, is it an "about" figure, words around it, as printed)]"""
    t = NOISE.sub(lambda m: ' ' * len(m.group(0)), text or ''); out = []
    for m in NUM.finditer(t):
        n, u, cur = m.group('n'), (m.group('u') or '').lower(), (m.group('cur') or m.group('cur2') or '').upper()
        v = float(n.replace(',', '')); step = 0.5 * 10 ** -(len(n.split('.')[1]) if '.' in n else 0)
        if u in ('%', 'percent', 'per cent'): kind = '%'
        elif u.startswith('percentage') or u in ('pp', 'pps'): kind = 'pp'
        elif u in ('bps', 'basis points'): kind = 'bps'
        elif cur:
            kind = 'USD' if ('$' in cur or cur.startswith(('US', 'DOLLAR'))) else 'SAR'
            k = SCALE.get(u, 1e-6 if v >= 1000 else None)
            if k is None: continue                                            # a price or a dividend per share
            v, step = v * k, step * k
        else:
            if not u and v < 100: continue                                    # "two contracts", "14th", list numbers
            k = SCALE.get(u, 1e-6); kind, v, step = 'count', v * k, step * k
        a, b = max(t.rfind('. ', 0, m.start()), 0), t.find('. ', m.end())      # its own sentence; nearest words
        left = re.findall(r"[A-Za-z][A-Za-z'-]{2,}", t[a:m.start()])[-7:]; right = re.findall(r"[A-Za-z][A-Za-z'-]{2,}", t[m.end():b if b > 0 else None])[:4]
        words = {stem(w) for w in left + right} - STOP
        out.append((kind, v, step, bool(ABOUT.search(t[:m.start()])), words, re.sub(r'\s+', ' ', m.group(0)).strip()))
    return out


def same(a, b):
    """One figure, shown with different rounding, in riyals or dollars, or as "nearly" / "over"."""
    ka, va, sa, aa, _, _ = a; kb, vb, sb, ab, _, _ = b
    loose = 0.05 * max(va, vb) if aa or ab else 0
    if ka == kb: return abs(va - vb) <= max(sa, sb, loose) + 1e-9
    if {ka, kb} == {'SAR', 'USD'}:
        r, u, su = (va, vb, sb) if ka == 'SAR' else (vb, va, sa)
        return abs(r - u * 3.75) <= max(su * 3.75, 0.02 * r, loose)
    return False


def differ(ours, theirs, heads=('', '')):
    """[(ours, theirs)] as printed: same kind, about the same thing, and neither figure is anywhere in the other text.
    heads = the two headlines: the amount in a headline is what the story is about, so it needs no shared words."""
    A, B = figures(ours), figures(theirs)
    A1 = [a for a in A if not any(same(a, b) for b in B)]; B1 = [b for b in B if not any(same(a, b) for a in A)]
    pairs = sorted(((len(a[4] & b[4]) / max(1, min(len(a[4]), len(b[4]))), len(a[4] & b[4]), i, j) for i, a in enumerate(A1) for j, b in enumerate(B1)
                    if a[0] == b[0] or {a[0], b[0]} == {'SAR', 'USD'}), reverse=True)
    out, seen, got = [], (set(), set()), set()
    for share, n, i, j in pairs:
        if n < 2 or share < .5 or i in seen[0] or j in seen[1]: continue
        seen[0].add(i); seen[1].add(j); p = (A1[i][5], B1[j][5])
        if p not in got: got.add(p); out.append(p)
    money = lambda L, used: [(i, x) for i, x in enumerate(L) if x[0] in ('SAR', 'USD') and i not in used]
    sar = lambda x: x[1] * (3.75 if x[0] == 'USD' else 1)
    for side, head, mine, other in ((1, heads[1], B1, A1), (0, heads[0], A1, B1)):
        for h in figures(head)[:2]:
            left, right = money(mine, seen[side]), money(other, seen[1 - side])
            m = next((i for i, x in left if same(x, h)), None)
            if out or m is None or not right: continue
            j, o = min(right, key=lambda x: abs(sar(x[1]) - sar(h))); seen[side].add(m); seen[1 - side].add(j)
            out.append((o[5], h[5]) if side else (h[5], o[5]))
    return out


def check(items, cands):
    running = [r for r in items if r.get('triage') == 'in']; saved = {c.get('url'): c for c in cands}; out = []
    txt = lambda r: '. '.join(x.strip().rstrip('.') for x in (r.get('title') or '', saved.get(r.get('url'), {}).get('text') or '') if x.strip())
    for row in items:
        if row.get('triage') == 'in' or row.get('source') not in first_out.APPROVED or not first_out.SAME.search(row.get('reason') or ''): continue
        r = first_out.runs_as(row, running)
        if r is None: continue
        for a, b in differ(txt(r) + '. ' + (r.get('text_en') or ''), txt(row), (r['title'], row['title'])):
            out.append(dict(id=r['id'], source=r['source'], figure=a, other_source=row['source'], other_figure=b, title=r['title'], url=r.get('url'), other_url=row.get('url')))
    return out


def main(ed):
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), ed); p, out = f'{d}/items.csv', f'{d}/figure-check.csv'
    if not os.path.exists(p): return 0
    rd = lambda f: list(csv.DictReader(open(f, encoding='utf-8'))) if os.path.exists(f) else []
    res = check(rd(p), rd(f'{d}/candidates.csv'))
    if not res:
        if os.path.exists(out): os.remove(out)                                # settled since the last check
        print('figure check: no story with different figures on two sources'); return 0
    with open(out, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, list(res[0]), lineterminator='\r\n'); w.writeheader(); w.writerows(res)
    for r in res:
        print(f"ALERT figures differ (B3.5): {r['source']} says {r['figure']}, {r['other_source']} says {r['other_figure']}: {r['title'][:90]}. "
              f"The deck prints {r['source']}'s; check the original release")
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); sys.exit(main(sys.argv[1]))
