"""Results rows: labels computed from the row's own printed figures (no reading, no keyword rules).
Type  = earnings direction, in the wording Argaam and Reuters use for results: Profit up, Profit down, Profit unchanged,
        Turned to profit, Turned to loss, Loss narrowed, Loss widened.
Sub-type = result against the Bloomberg consensus printed in the row: Beat, Miss, Matched, No consensus (sign only, no in-line band).
Period = the table's column header (e.g. 2Q26, 1H26, 2026) unless the row's stars point to a footnote period.
Checks (cleaning step 6 for Results): change = current - prior, % = change / prior, variance = (current - consensus) / consensus,
each against the printed value with rounding slack. A failed check is FLAGGED, never corrected (rule B4)."""
import json, os, re, sqlite3, collections
H = os.path.dirname(os.path.abspath(__file__)); DB = os.path.join(H, '..', '..', 'dmw_history.sqlite')
def num(x):
    x = x.strip().replace(',', '')
    return None if x in ('-', '', '—') else float(x)
def main():
    c = sqlite3.connect(DB)
    lab = collections.defaultdict(dict)
    for d, s, ref, t in c.execute("select edition_date, slide, ref, text from printed_labels where lang='EN' and ref like 'results.r%'"):
        lab[(d, s)][int(ref.split('.r')[1])] = t
    out = {}
    for i, d, ref, en, ar in c.execute("select item_id, edition_date, src_ref, text_en, text_ar from items where section='Results'"):
        if en:
            p = [x.strip() for x in en.split('|')]; name = p[0]; f = p[3:9]; slide = int(ref[1])
        else:  # Arabic-only row: columns printed right to left
            p = [x.strip() for x in ar.split('|')]; name = p[-1]; f = p[:6][::-1]; slide = None
        cur, pri, chg, pct, con, var = map(num, f)
        stars = len(re.search(r'(\**)$', name).group(1))
        L = lab.get((d, slide), {}) if slide else lab.get((d, 1), {})  # Arabic-only rows: same edition's table header
        hdr = L.get(2, '').split('|'); period = hdr[3].strip() if len(hdr) > 3 else None
        foot = ' '.join(t.split('|')[0] for t in L.values() if '*' in t.split('|')[0])
        if stars:
            m = re.search(r'(?<!\*)\*{%d}(?!\*)\s*(?:For|Year End(?:ing)?)?\s*([^*]+?)(?=\s*\*|\s*Source|$)' % stars, foot)
            period = (m.group(1).strip() if m else None) or None
        # direction
        if cur is None or pri is None: typ = None
        elif pri > 0 and cur > 0:
            sgn = pct if pct is not None else (chg if chg is not None else cur - pri)
            typ = 'Profit up' if sgn > 0 else 'Profit down' if sgn < 0 else 'Profit unchanged'
        elif pri <= 0 and cur > 0: typ = 'Turned to profit'
        elif pri > 0 and cur <= 0: typ = 'Turned to loss'
        elif pri < 0 and cur < 0: typ = 'Loss narrowed' if cur > pri else 'Loss widened' if cur < pri else 'Loss unchanged'
        else: typ = None
        if con is None: sub = 'No consensus'
        elif cur != con: sub = 'Beat' if cur > con else 'Miss'
        elif var and con > 0: sub = 'Beat' if var > 0 else 'Miss'   # equal when rounded: the printed variance carries the extra decimal
        else: sub = 'Matched'
        chk = []
        def rng(a, b, op):  # all values op(x, y) for x, y within +-0.05 of the printed (rounded) figures
            v = [op(a + da, b + db) for da in (-0.05, 0.05) for db in (-0.05, 0.05) if b + db != 0]
            return min(v), max(v)
        def ok(printed, lo, hi, slack): return lo - slack <= printed <= hi + slack
        if chg is not None and not ok(chg, cur - pri - 0.1, cur - pri + 0.1, 0.051): chk.append(f'change printed {chg}, figures give {cur - pri:.1f}')
        if pct is not None and pri and pri > 0:
            lo, hi = rng(cur, pri, lambda x, y: (x - y) / y * 100)
            if not ok(pct, lo, hi, 0.051): chk.append(f'% printed {pct}, figures give {(cur - pri) / pri * 100:.1f}')
        if var is not None and con:
            lo, hi = rng(cur, con, lambda x, y: (x - y) / abs(y) * 100)
            lo2, hi2 = rng(cur, con, lambda x, y: (x - y) / y * 100)  # negative consensus: team divides by the signed figure
            if not (ok(var, lo, hi, 0.051) or (con < 0 and ok(var, lo2, hi2, 0.051))):
                chk.append(f'variance printed {var}, figures give {(cur - con) / abs(con) * 100:.1f}')
        pc = (period or '')
        pclass = None if not period else 'Half year' if re.search(r'1H|2H|half', pc, re.I) else 'Quarter' if re.search(r'[1-4]Q', pc) else 'Full year' if re.search(r'20\d\d|FY|year|June|March', pc, re.I) else None
        out[i] = dict(edition=d, name=name, type=typ, subtype=sub, period=period, period_class=pclass, stars=stars, checks=chk, ar_only=not en)
    json.dump(out, open(os.path.join(H, 'computed.json'), 'w', encoding='utf-8'), indent=0, ensure_ascii=False)
    return out
if __name__ == '__main__':
    o = main()
    print(collections.Counter(v['type'] for v in o.values()))
    print(collections.Counter(v['subtype'] for v in o.values()))
    print(collections.Counter(v['period_class'] for v in o.values()))
    bad = {k: v for k, v in o.items() if v['checks']}
    print('check fails', len(bad))
    for k, v in list(bad.items())[:40]: print(k, v['edition'], v['name'], v['checks'])
    print('no period', [(k, v['edition'], v['name']) for k, v in o.items() if not v['period']][:20])
