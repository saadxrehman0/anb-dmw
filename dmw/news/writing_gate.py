"""Writing gate (TREE C9, Saad 17 Dec 2026: "this need to be done for any item drafted; mandatory rule; if this rule fails,
stop the entire dmw run and keep trying it until fixed").

Every drafted item (dmw/news/<edition>/items.csv, triage "in") is checked against how the DMW actually writes: the
published finals in the history DB (example=1) and the edits Saad made to the run's drafts before publishing (15 Dec 2026,
9 draft/final pairs: signing dates cut, Argaam replaced by the company's Tadawul filing, figures to one decimal,
background cut). One failure anywhere -> exit 1: dmw_run.py stops the run there, sends the report to the rewrite stage
(dmw/ops/prompts/rewrite.md) and runs the gate again, until every item passes. rank.py refuses to rank until it passes.

Rules (each one measured on the finals; `backtest` prints how often a published final would fail it):
  house      writers.py house checks: source at the end in both languages, SAR figures "SAR x.x mn/bn", tickers,
             EN and AR figures the same, Arabic periods and spelling (the section-wide word range is replaced below).
  length     outside the 2nd-98th percentile of the finals of the item's type.
  opening    "X said / announced that ..." (AR "أعلنت ... أن") where 3 in 4 finals of the type open with the act itself.
  date       the date of the act ("signed ... on Dec. 14"): Saad cut 4 of 5 on 15 Dec.
  figures    a money or bpd figure with two or more decimals (9.53 mn bpd -> 9.5 mn bpd).
  units      a unit the finals never write ("SAR 5 million", "SR 3 bn").
  tadawul    a listed company's item citing Argaam or Zawya when that company filed on Tadawul that day (cite the filing),
             or no Tadawul announcement read that day at all (15 Dec: 0 read, 4 items switched to Tadawul by Saad).
  twin       two drafted items on the same story (17 Dec: Marafiq and Miahona on the same Arana signing).
  problems   history.problems(): brackets, broken figures, tickers, EN/AR different stories.
  cut        a fact the Tadawul filings state and the finals cut (340 final/filing pairs, dmw/news/learn_pairs.py; learned
             on the pairs to 21 Oct 2026, held out on those from 22 Oct): Hijri dates (filing had it 339, kept 2),
             "no related parties" (179, kept 0), a related party (88, kept 4), the date of the act in numbers
             (2026-12-14, 14/12/2026; the "on Dec. 14" form is the date rule). Held out: each fails at most 2% of finals.
  keep       a fact the finals of the type always keep when the source has it: a bank facility's value (31 of 31),
             when a contract award's impact lands (16 of 16). Held out: 0 fails. Checked only when the source text is
             there (items.csv url -> candidates.csv text). Other "kept in 90%" facts failed the hold-out (contract
             duration 17%, counterparty 8%, impact timing 21%) and are not rules.

  cp_ticker  a listed company named as the other party (companies.csv long name) without its Bloomberg ticker on first
             mention: "Meyar Co." -> "Meyar Co. (MEYAR AB)". Finals tag 101 of 113 such mentions; 11 of 1,113 finals
             (1.0%) would fail, 2 of the 248 since 15 Nov. The series name "Riyad Bank Saudi Arabia PMI" is exempt.
             (The company's own stated strategy line was measured too and is not a rule: finals keep it in 20-26% of
             the pairs whose filing has one.)

  flows      the week's foreign net sales or ownership item was found and left out, and has not run (type_check.py; 22 Dec 2026).

Usage: python3 dmw/news/writing_gate.py <edition>       exit 0 = every item passes; 1 = report in writing-gate.txt
       python3 dmw/news/writing_gate.py backtest        each rule on the finals and on the 15 Dec drafts"""
import collections, csv, math, os, re, sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, 'dmw', 'lib')); sys.path.insert(0, os.path.join(REPO, 'dmw', 'news'))
import history, writers, templates  # noqa: E402

STOP = set('the a an of and to in for on with by at from its is was as that this be are it or which will has have'.split())
REPORT_EN = re.compile(r'^[^.]{0,220}?\b(said|says|stated|announced that)\s+(?:that\s+)?(?:it|its|the company)\s+(?!subsidiar|unit|associate|affiliate|board|shareholders|general assembly|joint venture|\d)')   # the company reporting its own act
REPORT_AR = re.compile(r'^\S*\s*(أعلنت|أعلن|قالت|قال|ذكرت|أفادت)\b[^.]{0,250}?\sأنها\s(?!شركتها التابعة)')
MON = r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\.?'
DATE = re.compile(rf'\bon {MON} \d{{1,2}}\b|\bon \d{{1,2}} {MON}')
FIG2 = re.compile(r'(?:\b(?:SAR|USD|EUR|AED)\s?\d[\d,]*\.\d{2,}\s?(?:mn|bn|tn)\b|\b\d[\d,]*\.\d{2,}\s?(?:mn|bn)?\s?bpd\b)')
UNIT = re.compile(r'\b(SAR|SR|USD|US\$|\$|EUR)?\s?(\d[\d,]*(?:\.\d+)?)\s?(mn|bn|tn|million|billion|trillion)\b', re.I)
TICK = re.compile(r'\(([A-Z0-9]+) AB\)')
FIX = {
    'house': 'follow the house form shown (writers.py examples <type>)',
    'length': 'cut background to the key facts, or add the key fact missing, to the range of the type',
    'opening': 'open with the act itself, as the past items of the type do ("X signed a ...", AR "وقعت ...")',
    'date': 'drop the date of the act',
    'figures': 'round the figure to one decimal',
    'units': 'write the figure the house way: SAR x.x mn / bn, USD x.x bn',
    'tadawul': 'write it from the company\'s Tadawul filing and end it "(Tadawul)" / "(تداول)"',
    'twin': 'one item per story: keep the one from the main party (the lead or larger holder), mark the other left out',
    'problems': 'fix as stated',
    'cut': 'cut it, as the finals do (they keep the act, value, counterparty and impact; not Hijri dates, related-party lines or the date)',
    'keep': 'add it from the source, as every past final of the type does',
    'flows': 'write it (EN and AR) from its Argaam page: triage in, section Corporate, type market_flows, group 1, reason empty',
    'cp_ticker': 'add the listed company\'s Bloomberg ticker after its first mention, as the finals do: "Meyar Co. (MEYAR AB)"',
}
CUT = {'hijri': 'a Hijri date', 'no_related_parties': 'a "no related parties" line', 'related_party': 'a related-party line',
       'date_of_act': 'the date of the act'}
KEEP = {('Corporate', 'bank_facility'): {'value': 'the facility value'}, ('Corporate', 'contract_award'): {'impact_when': 'when the financial impact is expected'}}
_LISTED = []


def listed():
    """[(name form, Bloomberg ticker)] for every company in dmw/data/companies.csv, longest names first."""
    if not _LISTED:
        for r in csv.DictReader(open(os.path.join(REPO, 'dmw', 'data', 'companies.csv'), encoding='utf-8')):
            n = r['Long Name - English'].strip()
            for f in {n, re.sub(r'\bCompany\b', 'Co.', n), re.sub(r'\bCompany\b', 'Co', n)}:
                if len(f) >= 8 and r['Bloomberg Ticker']:
                    _LISTED.append((f, r['Bloomberg Ticker']))
        _LISTED.sort(key=lambda x: -len(x[0]))
    return _LISTED


def untagged(en):
    """Listed companies other than the subject named in EN without their ticker on first mention: [(name, ticker)]."""
    subj = set(re.findall(r'\(([A-Z0-9]+ AB)\)', en)[:1]); out, seen = [], set()
    for f, tk in listed():
        if tk in subj or tk in seen or f'({tk})' in en:
            continue
        m = re.search(r'(?<![\w])' + re.escape(f) + r'(?![\w])', en, re.I)
        if m and not re.match(r'\.?,?\s*\([A-Z0-9]+ AB\)|\s+Saudi Arabia PMI|\s+PMI', en[m.end():m.end() + 25]):
            out.append((f, tk)); seen.add(tk)
    return out



def words(t):
    t = re.sub(r'\([^()]*\)', ' ', t)
    return [w.lower() for w in re.findall(r"(?<![\w'])[a-z][a-z'\-]+", t) if w.lower() not in STOP]


def plain(t):
    return re.sub(r'\b(Co|Cos|Inc|Ltd|Corp|Bros|St|No)\.', r'\1', t)


def pct(xs, q):
    xs = sorted(xs); return xs[min(len(xs) - 1, int(q * (len(xs) - 1) + 0.5))]


class Finals:
    """The published finals, by section and type, and what the rules measure on them."""
    def __init__(self, rows=None):
        self.rows = rows if rows is not None else [r for r in history.news() if r['example'] and r['section'] in ('Economic', 'Corporate')]
        self.n = len(self.rows)
        self.df = collections.Counter(w for r in self.rows for w in set(words(r['text_en'])))
        self.units = collections.Counter(((c or '').upper(), u.lower()) for r in self.rows for c, _, u in UNIT.findall(r['text_en']))
        self._typ = {}

    def vec(self, t):
        c = collections.Counter(words(t))
        v = {w: (1 + math.log(k)) * math.log((self.n + 1) / (1 + self.df.get(w, 0))) for w, k in c.items()}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1
        return {w: x / norm for w, x in v.items()}

    def of_type(self, section, code):
        k = (section, code)
        if k not in self._typ:
            rows = [r for r in self.rows if r['section'] == section and r['type_code'] == code]
            self._typ[k] = rows if len(rows) >= 8 else [r for r in self.rows if r['section'] == section]
        return self._typ[k]


def sim(a, b):
    return sum(x * b.get(w, 0) for w, x in a.items())


def cite(r):
    return f"{r['edition_date']} {r['section']} {r['position']}: {r['text_en'][:150]}"


def check(item, F, ctx=None):
    """[(rule, what is wrong, a past final to follow)] for one drafted item; [] = it passes."""
    ctx = ctx or {}
    en, ar, sec, src = item['text_en'], item.get('text_ar') or '', item['section'], item.get('source') or ''
    code = item.get('type_code') or ''
    typ = F.of_type(sec, code); label = f"{code or sec} ({len(typ)} finals)"
    ex = lambda keep=lambda r: True: next((cite(r) for r in reversed(typ) if keep(r)), '')
    out = []
    for p in writers.check(sec, en, ar, src, item.get('company_code') or '', ctx.get('rng'), ctx.get('tickers')):
        if not re.match(r'EN \d+ words', p):
            out.append(('house', p, ex()))
    n, lens = len(en.split()), [len(r['text_en'].split()) for r in typ]
    lo, hi = pct(lens, .02), pct(lens, .98)
    if not lo <= n <= hi:
        out.append(('length', f'{n} words; 96% of {label} have {lo}-{hi} (median {pct(lens, .5)})',
                    ex(lambda r: abs(len(r['text_en'].split()) - pct(lens, .5)) < 5)))
    m = REPORT_EN.search(plain(en))
    if m and sum(bool(REPORT_EN.search(plain(r['text_en']))) for r in typ) * 4 < len(typ):
        out.append(('opening', f'opens "... {m.group(1)} ..."; most of {label} open with the act itself',
                    ex(lambda r: not REPORT_EN.search(plain(r['text_en'])))))
    m = REPORT_AR.search(ar)
    if m and sum(bool(REPORT_AR.search(r['text_ar'] or '')) for r in typ) * 4 < len(typ):
        out.append(('opening', f'AR opens "{m.group(1)} ... أن"; most of {label} open with the act\'s verb',
                    next((f"{r['edition_date']}: {r['text_ar'][:150]}" for r in reversed(typ) if not REPORT_AR.search(r['text_ar'] or '')), '')))
    m = DATE.search(en)
    if m:
        out.append(('date', f'"{m.group(0)}": the date of the act', ex(lambda r: not DATE.search(r['text_en']))))
    for m in FIG2.finditer(en):
        out.append(('figures', f'"{m.group(0)}" has two decimals', ''))
    for cur, num, u in UNIT.findall(en):
        if F.units[((cur or '').upper(), u.lower())] == 0:
            out.append(('units', f'"{(cur + " ") if cur else ""}{num} {u}" is never written so in the finals', ''))
    cc = (item.get('company_code') or '').strip()
    if sec == 'Corporate' and src in ('Argaam', 'Zawya') and cc and ctx.get('tickers', {}).get(cc):
        if ctx.get('tadawul_read') == 0:
            out.append(('tadawul', f'listed company {cc} cited from {src}, and no Tadawul announcement was read today', ''))
        elif cc in ctx.get('tadawul_codes', set()):
            out.append(('tadawul', f'{cc} filed on Tadawul today; the item cites {src}', ''))
    v = F.vec(en)
    for o in ctx.get('items', ()):
        if o is not item and o['section'] == sec and sim(v, F.vec(o['text_en'])) > 0.55:
            out.append(('twin', f"same story as item {o['id']}: {o['text_en'][:100]}", ''))
    fin = templates.facts(en)
    for k, what in CUT.items():
        if k in fin and not (k == 'date_of_act' and any(r == 'date' for r, _, _ in out)):
            out.append(('cut', f'{what}: the finals cut it from the filing (see header)', ''))
    for f, tk in untagged(en):
        out.append(('cp_ticker', f'"{f}" is listed: write "{f} ({tk})"', ''))
    stext = (ctx.get('src_text') or {}).get(item.get('url') or '')
    if stext:
        import learn_pairs
        for k, what in KEEP.get((sec, code), {}).items():
            if k in learn_pairs.src_facts(stext) and k not in fin:
                out.append(('keep', f'{what} is in the source and every past {code} final states it', ex(lambda r: k in templates.facts(r['text_en']))))
    for p in history.problems(en, ar):
        out.append(('problems', p, ''))
    return out


def context(ed, items):
    d = os.path.join(REPO, 'dmw', 'news', ed)
    cand = list(csv.DictReader(open(f'{d}/candidates.csv', encoding='utf-8'))) if os.path.exists(f'{d}/candidates.csv') else None
    tad = [r for r in cand or [] if r['source'] == 'Tadawul']
    return dict(rng=writers.ranges(), tickers=writers.tickers(), items=items,
                tadawul_read=None if cand is None else len(tad), tadawul_codes={r['company_code'] for r in tad if r['company_code']},
                src_text={r['url']: r['text'] for r in cand or [] if r.get('url') and r.get('text')})


def gate(ed, F=None):
    """(passed, report lines) for every drafted item of the edition."""
    p = os.path.join(REPO, 'dmw', 'news', ed, 'items.csv')
    items = [r for r in csv.DictReader(open(p, encoding='utf-8')) if r.get('triage') == 'in' and r.get('text_en')] if os.path.exists(p) else []
    F = F or Finals(); ctx = context(ed, items); lines, bad = [], 0
    for it in items:
        res = check(it, F, ctx)
        bad += bool(res)
        lines.append(f"{it['id']} [{it['section']} {it.get('type_code') or '-'}]: " + ('PASS' if not res else f'FAIL ({len(res)})'))
        for rule, what, past in res:
            lines.append(f'   {rule}: {what}\n      fix: {FIX[rule]}' + (f'\n      past: {past}' if past else ''))
    import history_check, type_check
    every = list(csv.DictReader(open(p, encoding='utf-8'))) if os.path.exists(p) else []
    cp = os.path.join(os.path.dirname(p), 'candidates.csv')
    miss, alerts = type_check.flows(every, list(csv.DictReader(open(cp, encoding='utf-8'))) if os.path.exists(cp) else [], history_check.history(ed))
    lines += alerts
    hp = os.path.join(os.path.dirname(p), 'writing-gate-held.txt')
    held = open(hp, encoding='utf-8').read().splitlines() if os.path.exists(hp) else []
    for m in (m for m in miss if m not in held):
        bad += 1; lines.append(f'{m}: FAIL (1)\n   flows: the weekly foreign item is missing\n      fix: {FIX["flows"]}')
    lines.append(f'writing gate {ed}: {len(items)} drafted items, {bad} failing' + (': the run stops until they pass' if bad else ': all pass'))
    return not bad, lines                                                 # nothing drafted: nothing to stop (dmw_run.news reads again)


def hold(ed):
    """After 3 failed rewrites only the failing items stay out, the rest runs (Atif, 23 Dec 2026: "yes"). Returns what was held."""
    d = os.path.join(REPO, 'dmw', 'news', ed); p = os.path.join(d, 'items.csv')
    rows = list(csv.DictReader(open(p, encoding='utf-8'))); F = Finals()
    items = [r for r in rows if r.get('triage') == 'in' and r.get('text_en')]; ctx = context(ed, items); out = []
    for it in items:
        rules = sorted({x[0] for x in check(it, F, ctx)})
        if rules: it.update(triage='left out', reason='held: still failed after 3 rewrites (' + ', '.join(rules) + ')'); out.append(f"{it['id']} ({', '.join(rules)})")
    if out:
        with open(p + '.tmp', 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
        os.replace(p + '.tmp', p)
    miss = [l.split(': FAIL')[0] for l in gate(ed, F)[1] if ': FAIL (1)' in l and '[' not in l.split(': FAIL')[0]]   # a weekly item never written
    if miss: open(os.path.join(d, 'writing-gate-held.txt'), 'a', encoding='utf-8').write('\n'.join(miss) + '\n')
    return out + miss


def backtest():
    F = Finals(); rng, tk = writers.ranges(), writers.tickers()
    for since in ('2026-07-01', '2026-11-15'):
        rows = [r for r in F.rows if r['edition_date'] >= since]; c = collections.Counter(); any_ = 0
        for r in rows:
            res = {x[0] for x in check(dict(r, source='Zawya' if r['source'] == 'ZAWYA' else r['source'], company_code=''), F, dict(rng=rng, tickers=tk))}
            c.update(res); any_ += bool(res)
        print(f'finals from {since}: {len(rows)}; would fail the gate: {any_} ({any_ / len(rows):.1%})')
        for k, v in c.most_common():
            print(f'   {k:9} {v:4}  {v / len(rows):5.1%}')
    print('\n15 Dec 2026 drafts (Saad edited 9 of the 18 before publishing):')
    ok_, lines = gate('2026-12-15', F)
    print('\n'.join(lines))


def main(a):
    if a and a[0] == 'backtest':
        return backtest()
    try:
        if '--hold' in a: print('HELD ' + '; '.join(hold(a[0])))
        ok_, lines = gate(a[0])
    except Exception:                                                     # noqa: BLE001  a fault in this script is not a failing item
        import traceback; traceback.print_exc(); sys.exit(2)
    out = os.path.join(REPO, 'dmw', 'news', a[0], 'writing-gate.txt')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print('\n'.join(lines)); print(out)
    sys.exit(0 if ok_ else 1)


if __name__ == '__main__':
    main(sys.argv[1:])
