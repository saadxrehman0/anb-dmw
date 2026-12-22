"""Consensus net profit for the results table (TREE I3; Atif, 22 Dec 2026: the team gives it when it is needed, the run asks).
  python3 dmw/news/consensus.py ask <market date> "<cut-off YYYY-MM-DD HH:MM>"      companies that reported and still need a figure
  python3 dmw/news/consensus.py set <market date> <code>=<SAR mn> [<code>=<SAR mn> ...] [--by NAME]
"set" saves the team's figures as given; a loss is negative. Never fill one from another source or an estimate."""
import datetime as dt, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import readings, results_rules                                              # noqa: E402


def load(market):
    """{code: SAR} given by the team."""
    p = f'dmw/extracts/{market}/consensus.json'
    return {k: v['sar'] for k, v in json.load(open(p, encoding='utf-8'))['rows'].items()} if os.path.exists(p) else {}


def main(a):
    what, market = a[0], a[1]; co = results_rules.companies()
    if what == 'ask':
        have = set(load(market)); p = f'dmw/extracts/{market}/bloomberg-extract.json'
        if os.path.exists(p):
            have |= {k.split('|')[1] for k in json.load(open(readings.latest(p), encoding='utf-8'))['rows'] if k.startswith('Consensus|')}
        rows = results_rules.counting(f'dmw/extracts/{market}', a[2], '.')
        print(', '.join(f"{c} {co[c]['Long Name - English']}" for c in sorted({r['code'] for r in rows} - have))); return 0
    by = a[a.index('--by') + 1] if '--by' in a else 'the team'
    pairs = [x.split('=') for x in a[2:] if '=' in x]
    bad = [c for c, _ in pairs if c not in co]
    if bad or not pairs:
        print(f'not saved: no such company code {bad}' if bad else 'not saved: give <code>=<SAR mn>'); return 1
    os.makedirs(f'dmw/extracts/{market}', exist_ok=True); p = f'dmw/extracts/{market}/consensus.json'
    d = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {'source': 'given by the team (TREE I3)', 'rows': {}}
    for c, v in pairs:
        old = d['rows'].get(c, {})
        d['rows'][c] = {'sar': round(float(v.replace(',', '')) * 1e6), 'by': by, 'time': dt.datetime.now().strftime('%Y-%m-%d %H:%M'),
                        **({'before': old['sar']} if old else {})}
        print(f"{c} {co[c]['Long Name - English']}: SAR {v} mn")
    json.dump(d, open(p, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1); return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
