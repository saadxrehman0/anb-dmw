"""Add labels for newly appended editions to hand_types/, then run the label chain (apply_hand.py) and the flag scripts.
Usage, from the repo root: python3 dmw/history/add_labels.py <mine.txt> <judges folder with j1.txt..j5.txt> [calendar names.json]
Lines are "<item_id> TYPE/SUB" (mine.txt adds "# reason"). mine.txt must be frozen before the judges run.
Same rule as the first 101 editions: a label is confirmed only if all 5 blind judges chose it; anything else is held back.
Sub-type X = none of the listed sub-types fits, or the client's ownership is not verified: the sub-type is held back.
Refuses an id that already has a label. Calendar names: {"C101": ["economic", "US Federal Reserve Meeting"]} for names not seen before."""
import collections, json, os, re, sqlite3, sys
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(H, 'hand_types')
SUBBED = {'CS': 'contract_signed', 'CA': 'contract_award', 'BF': 'bank_facility', 'MA': 'acquisition', 'RE': 'real_estate_deal', 'MF': 'market_flows', 'BM': 'board_mgmt'}
def load(p): return json.load(open(os.path.join(T, p), encoding='utf-8'))
def save(p, d, indent): json.dump(d, open(os.path.join(T, p), 'w', encoding='utf-8'), indent=indent, ensure_ascii=False)
def indent_of(p):
    L = open(os.path.join(T, p), encoding='utf-8').read(400).split('\n')
    return None if len(L) == 1 else len(L[1]) - len(L[1].lstrip())
def lines(p):
    out = {}
    for l in open(p, encoding='utf-8'):
        m = re.match(r'\s*(C?\d+)\s+([A-Z]+(?:/[A-Z])?)\s*(?:#\s*(.*))?$', l)
        if l.strip():
            assert m and m.group(1) not in out, (p, l); out[m.group(1)] = (m.group(2), (m.group(3) or '').strip())
    return out
def main(mine_p, judges, names=None):
    mine = lines(mine_p); J = [lines(os.path.join(judges, f'j{k}.txt')) for k in range(1, 6)]
    for k, j in enumerate(J, 1): assert set(j) == set(mine), (k, set(j) ^ set(mine))
    sec = dict(sqlite3.connect(os.path.join(H, 'dmw_history.sqlite')).execute('select item_id, section from items'))
    files = ['final.json', 'judge_res.json', 'subtype/sub_res.json'] + [f'{s}/{f}.json' for s in ('economic', 'market', 'calendar') for f in ('final', 'judge_res')] + ['calendar/unique.json']
    D = {f: load(f) for f in files}; ind = {f: indent_of(f) for f in files}
    if names: D['calendar/unique.json'].update(json.load(open(names, encoding='utf-8')))
    for i, (lab, why) in mine.items():
        votes = [j[i][0] for j in J]; s = 'Calendar' if i[0] == 'C' else sec[int(i)]
        if s == 'Corporate':
            assert i not in D['final.json'], i
            t, _, sub = lab.partition('/'); tv = [v.split('/')[0] for v in votes]; top, n = collections.Counter(tv).most_common(1)[0]; a = tv.count(t)
            st, fin = ('pass', t) if a == 5 else ('switched', top) if top != t and n >= 3 else ('kept_majority', t) if a >= 3 else ('kept_split', t)
            D['final.json'][i] = [fin, why, st]
            D['judge_res.json'][i] = dict(mine=t, agree=a, votes=tv, top=top, topn=n)
            if fin in SUBBED:
                sv = [v.partition('/')[2] if v.split('/')[0] == fin else '-' for v in votes]; m = sub if fin == t else None
                stop, sn = collections.Counter(sv).most_common(1)[0]
                o, f = ('unconfirmed', None) if sn < 5 else ('unverified_client', None) if stop == 'X' else ('pass', stop) if stop == m else ('switched_unanimous', stop)
                D['subtype/sub_res.json'][i] = dict(type=SUBBED[fin], mine=m, votes=sv, agree=sv.count(m), outcome=o, final=f)
        else:
            d = {'Economic': 'economic', 'TASI': 'market', 'Global': 'market', 'Calendar': 'calendar'}[s]
            assert i not in D[f'{d}/final.json'], i
            top, n = collections.Counter(votes).most_common(1)[0]; a = votes.count(lab); ta = sum(v.split('/')[0] == lab.split('/')[0] for v in votes)
            st, fin = ('confirmed', lab) if a == 5 else ('switched_unanimous', top) if n == 5 else ('unconfirmed_subtype', lab) if ta == 5 else ('unconfirmed_type', lab)
            if fin.endswith('/X'): st = 'unconfirmed_subtype' if ta == 5 else 'unconfirmed_type'
            D[f'{d}/final.json'][i] = dict(final=fin, mine=lab, status=st, votes=votes, agree=a, reason=why)
            D[f'{d}/judge_res.json'][i] = dict(mine=lab, votes=votes, agree=a, type_agree=ta, top=top, topn=n, outcome=st)
        if votes.count(lab) < 5: print('not 5 of 5:', i, lab, votes)
    for f in files: save(f, D[f], ind[f])
    import subprocess
    for s in ('apply_hand', 'apply_calendar_flags', 'apply_style_flags', 'apply_tasi_flags'):
        print(subprocess.run([sys.executable, os.path.join(H, s + '.py')], check=True, capture_output=True, text=True, encoding='utf-8', errors='replace').stdout)
if __name__ == '__main__':
    main(*sys.argv[1:])
