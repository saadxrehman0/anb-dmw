"""SOFR 3M / 6M averages from FRED (SOURCES.csv: SOFR90DAYAVG, SOFR180DAYAVG; equal to the CSV on all shared days).

Usage (repo root): python3 dmw/readers/fred_pull.py <market date> [--out file]
Writes dmw/audit/data/<market date>/fred-sofr-extract.json in the same shape as the 10 Dec file:
{"source": ..., "rows": {"YYYY-MM-DD": {"SOFR 90D Avg": "x", "SOFR 180D Avg": "y"}}}, from 1 Dec of last year on.
append_global.py reads it (fills blanks only, never overwrites). Values are FRED's text, never retyped."""
import sys, csv, io, json, os, argparse, datetime as dt, urllib.request

SER = {'SOFR90DAYAVG': 'SOFR 90D Avg', 'SOFR180DAYAVG': 'SOFR 180D Avg'}

def pull(sid):
    url = f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}'
    req = urllib.request.Request(url, headers={'User-Agent': 'curl/8'})
    txt = urllib.request.urlopen(req, timeout=60).read().decode('utf-8')
    rows = list(csv.reader(io.StringIO(txt)))
    return {r[0]: r[1] for r in rows[1:] if len(r) > 1 and r[1] not in ('', '.')}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('market'); ap.add_argument('--out')
    a = ap.parse_args(); md = dt.date.fromisoformat(a.market)
    start = f'{md.year - 1}-12-01'
    out = {'source': f'FRED fredgraph.csv ({", ".join(SER)}), read {dt.datetime.now():%Y-%m-%d %H:%M} by dmw/readers/fred_pull.py', 'rows': {}}
    for sid, col in SER.items():
        for d, v in pull(sid).items():
            if start <= d <= str(md):
                out['rows'].setdefault(d, {})[col] = v
    out['rows'] = dict(sorted(out['rows'].items()))
    path = a.out or f'dmw/audit/data/{md}/fred-sofr-extract.json'
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(out, open(path, 'w', encoding='utf-8'), indent=1)
    last = max(out['rows']) if out['rows'] else None
    print(f'FRED SOFR: {len(out["rows"])} days, last {last} {out["rows"].get(last)} -> {path}')
    return 0 if last else 1

if __name__ == '__main__':
    sys.exit(main())
