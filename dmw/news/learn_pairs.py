"""Pair the DMW's Tadawul-sourced finals with the filings they were written from, and learn what the team keeps and cuts
(TREE C9; Saad 17 Dec 2026: "Go ahead" on learning from the history DB and the filings behind it).

Input: the rows dmw/readers/tadawul_js/filings_for_finals.js read (one JSON list: code, an_id, listed, title, editions,
body). Each final (history DB, source Tadawul) is paired with the filing of its company, filed up to 7 days before the
edition, that shares the most of its words and figures. A pair below the match threshold is listed, not used.
Output: dmw/news/learn/pairs.json (one row per pair: ids, type, the facts in the filing and in the final, figures kept,
length ratio, the filing text) and a report of what is kept per fact and type. templates.py reads pairs.json.
Usage: python3 dmw/news/learn_pairs.py <filings.json>"""
import collections, csv, json, os, re, sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, 'dmw', 'lib')); sys.path.insert(0, os.path.join(REPO, 'dmw', 'news'))
import history, templates  # noqa: E402

OUT = os.path.join(REPO, 'dmw', 'news', 'learn')
STOP = set('the a an of and to in for on with by at from its is was as that this be are it or which will has have company co '
           'announces announcement saudi'.split())
# a filing states some facts in its table (labels), not in sentences: read those too
SRC = {
    'date_of_act': r'\b20\d\d-\d\d-\d\d\b|\b\d\d?/\d\d?/20\d\d\b',
    'hijri': r'Corresponding to|\b14\d\d-\d\d-\d\d\b',
    'related_party': r'related part[^|]*\|\s*(?!none|no\b|not\b|n/a|-)[A-Za-z]',
    'no_related_parties': r'related part[^|]*\|\s*(?:none|no\b|not\b|n/a)',
    'duration': r'(?:duration|term|period|tenor)[^|]{0,40}\|\s*[^|]*\b(?:\d+|one|two|three|four|five|ten)\s*(?:year|month|week)s?',
    'impact': r'financial impact',
    'value': r'(?:value|amount|price|cost)[^|]{0,40}\|\s*[^|]*\d[\d,.]+',
}
SRCRX = {k: re.compile(v, re.I) for k, v in SRC.items()}


def content(f):
    """The filing's own text: the page header (ticker, price change, Hijri and Gregorian posting date and time) cut."""
    b = f.get('body') or ''
    i = b.find('Element List')
    return b[i + len('Element List'):] if i >= 0 else b


def words(t):
    return {w for w in re.findall(r'[a-z][a-z\-]{2,}', (t or '').lower()) if w not in STOP}


def figures(t):
    """Figures as numbers, scaled to plain units: 'SAR 1.2 bn' and '1,200,000,000' compare equal."""
    out = set()
    for num, unit in re.findall(r'(\d[\d,]*(?:\.\d+)?)\s*(mn|bn|million|billion|thousand|k)?\b', t or ''):
        try:
            v = float(num.replace(',', ''))
        except ValueError:
            continue
        v *= {'mn': 1e6, 'million': 1e6, 'bn': 1e9, 'billion': 1e9, 'thousand': 1e3, 'k': 1e3}.get((unit or '').lower(), 1)
        if v >= 1 and not (1900 < v < 2100 and not unit):
            out.add(round(v, -int(len(str(int(v)))) + 2) if v >= 100 else round(v, 1))
    return out


def src_facts(body):
    f = templates.facts(body)
    f |= {k for k, rx in SRCRX.items() if rx.search(body or '')}
    if 'no_related_parties' in f and 'related_party' in f and not SRCRX['related_party'].search(body):
        f.discard('related_party')
    return f


def pair(finals, filings):
    by = collections.defaultdict(list)
    for f in filings:
        by[f['code']].append(f)
    comp = {r['Bloomberg Ticker'].replace(' AB', ''): r['Code'] for r in csv.DictReader(open(os.path.join(REPO, 'dmw', 'data', 'companies.csv'), encoding='utf-8'))}
    out, unmatched = [], []
    for r in finals:
        code = comp.get(r['company_code'] or '')
        cands = [f for f in by.get(code, []) if r['edition_date'] in f['editions'] and f.get('body')]
        best, bs = None, 0
        fw, ff = words(r['text_en']), figures(r['text_en'])
        for f in cands:
            sw, sf = words(f['title'] + ' ' + content(f)), figures(content(f))
            s = len(fw & sw) / max(1, len(fw)) + (len(ff & sf) / len(ff) if ff else 0)
            if s > bs: best, bs = f, s
        if not best or bs < 0.55:
            unmatched.append((r['item_id'], r['edition_date'], code, round(bs, 2), len(cands))); continue
        body = content(best)
        sf, ff2 = src_facts(body), templates.facts(r['text_en'])
        figs_src, figs_fin = figures(body), figures(r['text_en'])
        out.append(dict(item_id=r['item_id'], edition=r['edition_date'], section=r['section'], type=r['type_code'] or '',
                        code=code, an_id=best['an_id'], listed=best['listed'], match=round(bs, 2),
                        src_facts=sorted(sf), final_facts=sorted(ff2),
                        figures_src=len(figs_src), figures_kept=len(figs_src & figs_fin), figures_new=len(figs_fin - figs_src),
                        words_src=len(body.split()), words_final=len(r['text_en'].split()),
                        title=best['title'], body=body, final_en=r['text_en'], final_ar=r['text_ar']))
    return out, unmatched


def report(pairs):
    kept = collections.defaultdict(lambda: [0, 0]); by_t = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0]))
    for p in pairs:
        for k in p['src_facts']:
            kept[k][1] += 1; kept[k][0] += k in p['final_facts']
            by_t[p['type']][k][1] += 1; by_t[p['type']][k][0] += k in p['final_facts']
    lines = [f'{len(pairs)} pairs. Fact in the filing -> kept in the final (all types):']
    for k, (a, b) in sorted(kept.items(), key=lambda kv: -kv[1][1]):
        lines.append(f'   {k:20} in {b:4} filings, kept in {a:4} ({a / b:.0%})')
    lines.append('By type (facts in at least 10 filings of the type):')
    for t, d in sorted(by_t.items(), key=lambda kv: -sum(v[1] for v in kv[1].values())):
        row = ', '.join(f'{k} {a}/{b} ({a / b:.0%})' for k, (a, b) in sorted(d.items(), key=lambda kv: -kv[1][1]) if b >= 10)
        if row: lines.append(f'   {t}: {row}')
    fs = [p['figures_kept'] / p['figures_src'] for p in pairs if p['figures_src']]
    lines.append(f"Figures: a final keeps a median {sorted(fs)[len(fs) // 2]:.0%} of its filing's figures; "
                 f"{sum(p['figures_new'] > 0 for p in pairs)} of {len(pairs)} finals carry a figure not in the filing.")
    r = sorted(p['words_final'] / p['words_src'] for p in pairs if p['words_src'])
    lines.append(f'Length: a final is a median {r[len(r) // 2]:.0%} of its filing\'s words.')
    return lines


def main(a):
    filings = json.load(open(a[0], encoding='utf-8'))
    filings = filings.get('rows', filings) if isinstance(filings, dict) else filings
    finals = [r for r in history.news() if r['source'] == 'Tadawul' and r['section'] in ('Economic', 'Corporate')]
    pairs, unmatched = pair(finals, filings)
    os.makedirs(OUT, exist_ok=True)
    json.dump(pairs, open(f'{OUT}/pairs.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    lines = report(pairs) + [f'Unmatched finals: {len(unmatched)} of {len(finals)} (item, edition, code, best score, filings in window):'] + \
        [f'   {u}' for u in unmatched]
    open(f'{OUT}/report.txt', 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print('\n'.join(lines[:60])); print(f'{OUT}/pairs.json, {OUT}/report.txt')


if __name__ == '__main__':
    main(sys.argv[1:])
