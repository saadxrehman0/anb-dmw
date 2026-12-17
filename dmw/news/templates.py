"""How each type of item is written, learned from every published final in the history DB (TREE C9; Saad 17 Dec 2026:
"I have provided literally a database since July 15th to learn from and test against").

For each section/type with enough finals: how often each fact appears, how the item opens and ends, its length, and,
once dmw/news/learn_pairs.py has paired finals with their Tadawul filings, how often a fact in the filing was kept.
writing_gate.py turns these into rules:
  barred    a fact the filing had and the finals cut in at least 90% (from the pairs; without pairs, a fact the
            type's finals carry in at most 5%);
  required  a fact kept in at least 90% of the finals whose filing had it (from the pairs), when today's source has it.
Usage: python3 dmw/news/templates.py            writes dmw/news/templates.json and prints the table
       python3 dmw/news/templates.py <type>     one type in full"""
import collections, json, os, re, statistics as st, sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, 'dmw', 'lib'))
import history  # noqa: E402

OUT = os.path.join(REPO, 'dmw', 'news', 'templates.json')
MON = r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\.?'
# a fact = something a final states; the same patterns read the source filing (learn_pairs.py)
FACTS = {
    'value': r'\b(?:SAR|USD|EUR|AED|SR)\s?[\d,.]+\s?(?:mn|bn|tn|million|billion)\b|\b[\d,.]+\s?(?:million|billion) (?:Saudi )?(?:riyals?|SAR)\b',
    'pct_revenue': r'% of (?:the company.s |its )?(?:\d{4} |total |last year.s )*(?:revenue|sales)',
    'duration': r'\b(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten)[- ](?:year|month|week)s?\b',
    'counterparty': r'\bwith (?:the )?[A-Z]',
    'impact': r'financial impact|impact (?:is|will|on)|reflected (?:in|on)',
    'impact_when': r'(?:impact|reflected)[^.]{0,90}(?:\dQ\d{2}|[1-4](?:st|nd|rd|th) quarter|20\d\d|financial close|later)',
    'vat': r'\bVAT\b|value added tax',
    'related_party': r'related part',
    'date_of_act': rf'\bon {MON} \d{{1,2}}\b|\bon \d{{1,2}} {MON}|\bon \d{{4}}-\d\d-\d\d|\bon \d\d?/\d\d?/\d{{4}}',
    'self_report': r'^[^.]{0,220}?\b(?:said|says|stated|announced that)\s+(?:that\s+)?(?:it|its|the company)\s+(?!subsidiar|unit|associate|affiliate|board|shareholders|general assembly|joint venture|\d)',
    'subsidiary': r'\bsubsidiar',
    'hijri': r'\b14\d\d[-/]\d\d?[-/]\d\d?\b|Corresponding to',
    'board_approval': r"\bboard\b[^.]{0,40}\b(?:approv|resol|decid|recommend)",
    'no_related_parties': r'no related part|related parties: none|not a related party',
}
RX = {k: re.compile(v, re.I if k not in ('counterparty',) else 0) for k, v in FACTS.items()}
STOP = set('the a an of and to in for on with by at from its is was as that this be are it or which will has have'.split())


def facts(t):
    t = re.sub(r'\s*\((?:Tadawul|Argaam|Zawya|Arab News)\)\s*$', '', (t or '').strip())
    return {k for k, rx in RX.items() if rx.search(t)}


def sentences(t):
    t = re.sub(r'\s*\([^()]*\)\.?\s*$', '', t.strip())
    return [s for s in re.split(r'(?<=[a-z0-9%)"\'])\.\s+(?=[A-Z"])', t) if s.strip()]


def opening_verb(t):
    """The verb the item opens with, after its subject: 'signed', 'received', 'said its' ..."""
    t = re.sub(r'\b(Co|Inc|Ltd|Corp)\.', r'\1', t)
    m = re.search(r'\)\s*(?:,[^,]{0,120},\s*)?([a-z]+(?: (?:a|an|the|its|that|to))?)\b', t[:260])
    return m.group(1) if m else (t.split()[1] if len(t.split()) > 1 else '')


def pct(xs, q):
    xs = sorted(xs); return xs[min(len(xs) - 1, int(q * (len(xs) - 1) + 0.5))] if xs else 0


def build(rows=None, pairs=None):
    rows = rows if rows is not None else [r for r in history.news() if r['example'] and r['section'] in ('Economic', 'Corporate')]
    by = collections.defaultdict(list)
    for r in rows:
        by[(r['section'], r['type_code'] or '')].append(r)
    out = {}
    for (sec, code), rs in sorted(by.items(), key=lambda kv: -len(kv[1])):
        n = len(rs); fs = [facts(r['text_en']) for r in rs]
        share = {k: round(sum(k in f for f in fs) / n, 3) for k in FACTS}
        lens = [len(r['text_en'].split()) for r in rs]
        last = [sentences(r['text_en'])[-1] if sentences(r['text_en']) else '' for r in rs]
        out[f'{sec}/{code}'] = dict(
            section=sec, type=code, finals=n, share=share,
            barred=sorted(k for k, v in share.items() if v <= 0.05) if n >= 15 else [],
            words=dict(p2=pct(lens, .02), median=st.median(lens), p98=pct(lens, .98)),
            sentences=dict(median=st.median(len(sentences(r['text_en'])) for r in rs), p90=pct([len(sentences(r['text_en'])) for r in rs], .9)),
            ends_on_impact=round(sum(bool(RX['impact'].search(s)) for s in last) / n, 3),
            openings=collections.Counter(opening_verb(r['text_en']) for r in rs).most_common(6),
            kept={}, required=[])
    for p in pairs or []:                                         # learn_pairs.py: {section,type,src_facts,final_facts}
        t = out.get(f"{p['section']}/{p['type']}")
        if not t: continue
        for k in p['src_facts']:
            a = t['kept'].setdefault(k, [0, 0]); a[1] += 1; a[0] += k in p['final_facts']
    for t in out.values():
        t['required'] = sorted(k for k, (kept, had) in t['kept'].items() if had >= 10 and kept / had >= 0.9)
        if t['kept']:                       # with pairs, "barred" = in the filing, cut from the final in at least 90%
            t['barred'] = sorted(k for k, (kept, had) in t['kept'].items() if had >= 10 and kept / had <= 0.1)
    return out


def main(a):
    pairs = json.load(open(os.path.join(REPO, 'dmw', 'news', 'learn', 'pairs.json'))) if os.path.exists(os.path.join(REPO, 'dmw', 'news', 'learn', 'pairs.json')) else None
    T = build(pairs=pairs)
    if a:
        print(json.dumps({k: v for k, v in T.items() if k.endswith('/' + a[0])}, indent=1)); return
    json.dump(T, open(OUT, 'w'), indent=1)
    for k, t in T.items():
        if t['finals'] < 15: continue
        print(f"{k:32} {t['finals']:4}  words {t['words']['p2']}-{t['words']['p98']} (median {t['words']['median']})  "
              f"ends on impact {t['ends_on_impact']:.0%}  barred: {', '.join(t['barred'])}  required: {', '.join(t['required']) or '-'}")
    print(OUT)


if __name__ == '__main__':
    main(sys.argv[1:])
