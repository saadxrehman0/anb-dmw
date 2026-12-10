"""Study every past Global bullet: figure-line frames by direction pattern (TREE F5/F6)."""
import sqlite3, re, collections, json, sys
c = sqlite3.connect('dmw/history/dmw_history.sqlite')
rows = c.execute("select i.item_id,i.edition_date,i.text_en from items i where section='Global' and text_en is not null "
                 "and edition_date not in (select edition_date from edition_flags where decision like 'exclude%') order by 2").fetchall()
IDX = r"(?:the )?(?:MSCI AC Asia Pacific(?: Index)?|MSCI Asia Pacific(?: Index)?|Nikkei 225|Hang Seng|CSI 300|S&P 500|Nasdaq|Dow Jones|Dow|Shanghai Composite|Kospi|KOSPI)"
UPW = r"rose|increased|was up|were up|gained|climbed|advanced|added|surged|jumped|rallied|up|higher|edged up|ended higher|closed higher"
DNW = r"fell|declined|was down|were down|dropped|lost|decreased|slipped|down|lower|slid|retreated|tumbled|eased|closed lower|ended lower|declining|falling"
def sents(t):
    t = t.replace('U.S.', 'U_S_')
    return [s.replace('U_S_', 'U.S.') for s in re.split(r'(?<=[a-z%)\]])\.\s+(?=[A-Z(])', t)]
def template(s):
    s2 = re.sub(IDX, '{I}', s)
    s2 = re.sub(r'\d+\.\d+%', '{x}', s2)
    return s2.strip().rstrip('.')
def direction(s):
    """per-index direction in order of mention, by nearest verb in its clause"""
    out = []
    for cl in re.split(r', while |; | while |, but |, whereas ', s):
        k = len(re.findall(IDX, cl))
        if not k: continue
        d = 'U' if re.search(rf'\b({UPW})\b', cl) and not re.search(rf'\b({DNW})\b', cl) else \
            'D' if re.search(rf'\b({DNW})\b', cl) and not re.search(rf'\b({UPW})\b', cl) else \
            'F' if 'flat' in cl else '?'
        out += [d] * k
    return ''.join(out)
study = collections.defaultdict(collections.Counter); examples = {}
allfig = []
for iid, d, t in rows:
    for s in sents(t):
        if '%' not in s or not re.search(IDX, s): continue
        if re.match(r'(However, )?(U\.S\.|US|Wall|Asian|Asia)', s) and not s.startswith(('The ', 'Nasdaq', 'Nikkei', 'CSI', 'Hang', 'Dow', 'S&P', 'MSCI')):
            # lede sentence that also carries figures
            kind = 'lede+fig'
        else:
            kind = 'fig'
        pat = direction(s)
        tp = template(s)
        allfig.append((d, kind, pat, tp, s))
        study[pat][tp] += 1
        examples.setdefault((pat, tp), (d, s))
json.dump([dict(date=d, kind=k, pattern=p, template=tp, text=s) for d, k, p, tp, s in allfig],
          open('dmw/audit/2026-12-10/global-figure-lines.json', 'w'), indent=1, ensure_ascii=False)
print('figure lines:', len(allfig), '| lede+fig:', sum(1 for x in allfig if x[1] == 'lede+fig'))
for pat, cnt in sorted(study.items(), key=lambda kv: -sum(kv[1].values())):
    print(f'\n== pattern {pat or "-"}: {sum(cnt.values())} lines, {len(cnt)} templates')
    for tp, n in cnt.most_common(6):
        print(f'  {n:>2} | {tp[:150]}')
