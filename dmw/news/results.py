"""Results table rows (TREE I1-I3) from the results filings Claude read on Tadawul and saved with save_extract.py as
dmw/extracts/<market date>/results-*.json, rows copied from each filing's own table cells:
  {"code": "2222", "market": "Main", "period": "Q3 2026" (any form; written as 3Q26), "current_sar": 1234567000, "prior_sar": 1100000000,
   "filing_pct": 12.2, "filed": "YYYY-MM-DD HH:MM" (PKT), "url": "..."}
Consensus (I3): the team's figures in dmw/extracts/<market date>/consensus.json (dmw/news/consensus.py), else the Bloomberg
Excel's rows "Consensus|<code>": {"close": <SAR>}; none yet: "-".
Writes dmw/news/<edition date>/results.csv, rows 'in' in I4 order (covered first, then the rest, each by net profit
high to low, so profits largest first then smallest loss first; another period at the end, starred).
Usage: python3 dmw/news/results.py <edition date> <market date> "<last sweep YYYY-MM-DD HH:MM>"
(the run passes the last sweep: 10:15, or 10:30 on a results day; I1.3)"""
import csv, glob, json, os, sys
sys.path.insert(0, 'dmw/lib'); from fmt import num, rnd
import results_rules, readings
CO = results_rules.companies()

ED, M, CUT = sys.argv[1], sys.argv[2], sys.argv[3]
A = f'dmw/extracts/{M}/'
bx = json.load(open(readings.latest(A + 'bloomberg-extract.json'), encoding='utf-8'))['rows'] if os.path.exists(A + 'bloomberg-extract.json') else {}
import consensus                                                             # noqa: E402
GIVEN = consensus.load(M)
rows = [r for f in sorted(glob.glob(A + 'results-*.json')) for r in json.load(open(f, encoding='utf-8'))['rows']]


def norm(p):
    """One period form for the deck: "Q3 2026", "3Q 2026", "3Q26" -> 3Q26; "9M 2026" -> 9M26; "FY 2026" -> FY26;
    "H1 2026" -> 1H26 (the forms the finals print)."""
    import re
    s = re.sub(r'\s+', '', str(p)).upper()
    m = re.fullmatch(r'(?:([1-4])Q|Q([1-4])|([12])H|H([12])|(9)M|(FY))(?:20)?(\d{2})', s)
    if not m:
        return str(p).strip()
    g = m.groups()
    kind = (g[0] or g[1]) and f"{g[0] or g[1]}Q" or (g[2] or g[3]) and f"{g[2] or g[3]}H" or g[4] and '9M' or 'FY'
    return kind + g[6]


for r in rows:
    r['period'] = norm(r['period'])
main = [r for r in rows if results_rules.out_reason(r, CO) is None]                            # I1: Main only, no REIT or fund
periods = [r['period'] for r in main]
mp = max(set(periods), key=lambda p: (periods.count(p), p)) if periods else ''                   # I1 main period
out = []
for r in rows:
    why = results_rules.out_reason(r, CO)
    if why:
        out.append({**r, 'status': 'left out', 'note': why}); continue
    if r['filed'] > CUT:
        out.append({**r, 'status': 'next edition', 'note': 'filed after the last sweep (I1.3)'}); continue
    cur, pri = rnd(r['current_sar'] / 1e6, 1), rnd(r['prior_sar'] / 1e6, 1)                 # I2.2 house format
    chg = num(cur - pri, 1)                                                                     # I2.3 from rounded figures
    flip = (cur < 0) != (pri < 0)
    pct = '' if flip else r.get('filing_pct', '')                                              # I2.5
    # filing's own rounding; Tadawul's % divides by the prior's size, so a smaller loss shows as a rise (-40 vs -90: +55.6%)
    fits = flip or not r['prior_sar'] or abs((r['current_sar'] - r['prior_sar']) / abs(r['prior_sar']) * 100 - float(r['filing_pct'])) <= 0.1
    c = GIVEN.get(r['code'], bx.get(f"Consensus|{r['code']}", {}).get('close'))
    if c:
        var = (r['current_sar'] - c) / abs(c) * 100                                             # I3: size of consensus (Saad, 11 Dec)
        verdict = 'in line' if r['current_sar'] == c else ('Beat' if r['current_sar'] > c else 'Miss')
        cons, varp = num(c / 1e6, 1), num(var, 1) + '%'
    else:
        cons = varp = verdict = '-'                                                             # I3.2
    out.append({**r, 'status': 'in', 'note': ('' if fits else 'filing % does not fit its figures (I2.4): runs as filed, news Doc notes it')
                + ('' if r['period'] == mp else ' another period'),
                'current_mn': num(cur, 1), 'prior_mn': num(pri, 1), 'change_mn': chg, 'pct': pct,
                'consensus_mn': cons, 'variance': varp, 'verdict': verdict})
# I4 order. Coverage list = dmw/data/coverage.csv (symbols), matched to codes through companies.csv.
cov = {r['symbol'].lower() for r in csv.DictReader(open('dmw/data/coverage.csv', encoding='utf-8'))}
COV = {c['Code'] for c in csv.DictReader(open('dmw/data/companies.csv', encoding='utf-8'))
       if any(str(v).lower() in cov for v in c.values())}
def i4(r):
    return (r['period'] != mp, r['code'] not in COV, -r['current_sar'])
ins = sorted([r for r in out if r['status'] == 'in'], key=i4)
for n, r in enumerate(ins, 1):
    r['order'] = n; r['covered'] = 'yes' if r['code'] in COV else ''
    if r['period'] != mp: r['note'] = (r['note'] + ' *starred, footnote (I4.3)').strip()
out = ins + [r for r in out if r['status'] != 'in']
d = f'dmw/news/{ED}'; os.makedirs(d, exist_ok=True)
cols = ['order', 'status', 'covered', 'note', 'code', 'period', 'current_mn', 'prior_mn', 'change_mn', 'pct', 'consensus_mn', 'variance', 'verdict', 'filed', 'url']
with open(f'{d}/results.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, cols, extrasaction='ignore', lineterminator='\r\n'); w.writeheader(); w.writerows(out)
print(f"main period {mp or '-'}: {sum(r['status'] == 'in' for r in out)} rows in, {len(out)} filings -> {d}/results.csv")
