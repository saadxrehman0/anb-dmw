"""Regenerate every past 3-index figure line from its own figures and compare the frame."""
import json, re, sys, collections
sys.path.insert(0, 'dmw/lib'); import global_bullet as gb
L = json.load(open('dmw/audit/2026-12-10/global-figure-lines.json'))
NAMES = ['MSCI AC Asia Pacific', 'MSCI Asia Pacific', 'Nikkei 225', 'Hang Seng', 'CSI 300', 'S&P 500', 'Nasdaq', 'Dow Jones']
def norm(t):
    t = re.sub(r'\b(the) ', '', t)
    t = re.sub(r'\b(rose|increased|was up|were up|gained|climbed|advanced|surged)\b', 'UP', t)
    t = re.sub(r'\b(fell|declined|was down|were down|dropped|decreased|slipped|plunged)\b', 'DN', t)
    t = re.sub(r'\d+\.\d+%', 'X', t); t = re.sub('|'.join(re.escape(n) for n in NAMES), 'I', t)
    return t.strip().rstrip('.')
res = collections.Counter(); miss = []
for l in L:
    s, p = l['text'], l['pattern']
    if l['kind'] != 'fig' or '?' in p or len(p) != 3: continue
    names = [m for m in re.findall('|'.join(re.escape(n) for n in NAMES), s)]
    xs = [float(x) for x in re.findall(r'(\d+\.\d+)%', s)]
    if len(names) != 3 or len(xs) != 3: continue
    items = [(n, x if d == 'U' else -x if d == 'D' else 0.0) for n, x, d in zip(names, xs, p)]
    gen = gb.figures(items)
    res['lines'] += 1
    same = norm(gen) == norm(s)
    res['same frame' if same else 'different'] += 1
    if not same: miss.append((l['date'], s, gen))
print(dict(res))
for d, s, g in miss[-12:]: print(d, '\n  final:', s[:150], '\n  ours :', g[:150])
