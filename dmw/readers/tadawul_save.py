"""Saves the one-call Tadawul read (dmw/readers/tadawul_js/2_pull.js, run in Claude in Chrome on the run machine, TREE R3)
as the day's extracts, in the same file names and shapes as the 10 Dec examples (dmw/extracts/2026-12-10/).
Input: the JSON that 2_pull.js prints in the page ({"hash", "err", "data"}), copied to a file as is.
The hash is checked first: if the copy differs from what the page gave by one character, nothing is written.
Date checks (TREE E1): Detailed Daily EN/AR, Nomu and Daily Financial Indicators must show the market date; each
sector page's TASI header must equal the Detailed Daily close (the sector pages print no date). A part that fails
is skipped with an ALERT line (and a MISSING line in --log); the slot stays TK. A saved read is never overwritten
(dmw/lib/readings.py): the same figures again save nothing, other figures are saved beside the first with an ALERT.
Usage: python3 dmw/readers/tadawul_save.py <market date YYYY-MM-DD> <raw.json> [--out DIR] [--log FILE]"""
import argparse, csv, datetime as dt, io, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import readings                                                             # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('market'); ap.add_argument('raw')
ap.add_argument('--out'); ap.add_argument('--log')
a = ap.parse_args()
M = dt.date.fromisoformat(a.market).strftime('%Y/%m/%d')
OUT = a.out or f'dmw/extracts/{a.market}/'
os.makedirs(OUT, exist_ok=True)
T = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=5)).strftime('%Y-%m-%d %H:%M')
W = 'https://www.saudiexchange.sa'
R2 = W + '/Resources/Reports-v2/'
IP = W + '/wps/portal/saudiexchange/ourmarkets/main-market-watch/indices-performance?locale='
MS = W + '/wps/portal/saudiexchange/ourmarkets/main-market-watch/marketsummary?locale=en'
VIA = f'read {T} PKT, Claude in Chrome, Mac, tadawul_js'

raw = json.load(open(a.raw, encoding='utf-8'))
data = raw['data']
h = 0x811c9dc5
for b in json.dumps(data, ensure_ascii=False, separators=(',', ':')).encode('utf-8'):
    h = ((h ^ b) * 0x01000193) & 0xffffffff
if h != raw['hash']:
    sys.exit(f'ALERT hash {h} != page hash {raw["hash"]}: the copy is not exact; nothing written, copy it again')
readings.save(os.path.join(OUT, 'tadawul-pull.raw'), json.dumps(raw, ensure_ascii=False))   # .raw: kept for audit, not archived

bad = 0
def alert(msg):
    global bad
    bad += 1
    print(f'{dt.datetime.now():%H:%M:%S} ALERT {msg}')
    if a.log:
        with open(a.log, 'a', encoding='utf-8') as f:
            f.write(f'{dt.datetime.now():%H:%M:%S} MISSING {msg}\n')

def put(name, text, note=''):
    p, state = readings.save(os.path.join(OUT, name), text)
    if state == 'differs':
        return alert(f'{name}: Tadawul shows other figures than the first read. The first is kept and used; the new one is {os.path.basename(p)}. '
                     f'To use it: python3 dmw/lib/readings.py use "{p}" --reason "..."')
    if state == 'same':
        return print(f'{dt.datetime.now():%H:%M:%S} {name}: same figures as the saved read {note}')
    print(f'{dt.datetime.now():%H:%M:%S} saved {name} {note}')

J = lambda o: json.dumps(o, ensure_ascii=False, indent=1)
for p, e in raw.get('err', {}).items():
    alert(f'{p} would not open ({e}), skipped')

def dated(part, page):
    d = data.get(part)
    if d is None:
        return None
    if d.get('date') != M:
        return alert(f'{page} shows {d.get("date") or "no date"}, not {M}; skipped')
    return d

close = None
d = dated('dd_en', 'DetailedDaily_en.html')
if d:
    close = dict(d['summary']).get('Close')
    lists = {k: d[k] for k in ('gainers', 'losers', 'vol', 'val')}
    if any(r[0] == '?' for v in lists.values() for r in v):
        alert('DetailedDaily_en.html: a top-list company is not in the full list; skipped')
    else:
        rows = d['close']
        cs = sum(float(r[1].replace(',', '')) for r in rows)
        put('detailed-daily-extract.json', J({
            'source': f'{R2}DetailedDaily_en.html ({VIA}); full company list in detailed-daily-close-extract.csv '
                      f'({len(rows)} rows, close checksum {cs:.2f})',
            'date': d['date'], 'summary': d['summary'], **lists}), f'(Close {close})')
        b = io.StringIO()
        w = csv.writer(b)
        w.writerow(['Code', 'Close', 'Market Cap'])
        w.writerows(rows)
        put('detailed-daily-close-extract.csv', b.getvalue(), f'({len(rows)} companies)')

d = dated('dd_ar', 'DetailedDaily_ar.html')
if d:
    put('detailed-daily-ar-extract.json', J({'source': f'{R2}DetailedDaily_ar.html ({VIA})', 'date': d['date'],
        **{k: d[k] for k in ('gainers', 'losers', 'volume', 'value')}}))

d = dated('nomu', 'DetailedDailySme_en.html')
if d:
    s = [f'{k} {v}' for k, v in d['summary']]
    put('nomu-detailed-daily-sme.txt', f'DetailedDailySme_en.html, Market Date {d["date"]}, {d["title"]} ({VIA})\n'
        + ' '.join(s[:6]) + '\n' + ' '.join(s[6:]) + '\n', f'(Close {dict(d["summary"]).get("Close")})')

d = dated('dfi', 'DailyFinancialIndicators_en.html')
if d:
    put('daily-financial-indicators-extract.json', J({'source': f'{R2}DailyFinancialIndicators_en.html, {VIA}',
                                                       'date': d['date']}))

d = data.get('ip_en')
if d and close is None and os.path.exists(os.path.join(OUT, 'detailed-daily-extract.json')):   # the sector pages read again on their own
    close = dict(json.load(open(os.path.join(OUT, 'detailed-daily-extract.json'), encoding='utf-8'))['summary']).get('Close')
if d:
    off = [c for c, v in d.items() if not v['text'] or v['tasi'] != close]
    if close is None:
        alert('Indices Performance: no Detailed Daily close to check the sector pages against; skipped')
    elif len({v['text'] for v in d.values()}) < len(d):
        alert('Indices Performance: two sectors gave the same text (the page did not switch sector); skipped')
    elif off:
        alert(f'Indices Performance: TASI header {d[off[0]]["tasi"]} on {", ".join(off)}, not {close}; skipped')
    else:
        put('indices-performance-extract.json', J({c: v['text'] for c, v in d.items()}), f'({len(d)} sectors)')

d = data.get('ip_ar')
if d:
    if not all(d.values()):
        alert(f'Indices Performance (ar): no name for {", ".join(c for c, v in d.items() if not v)}; skipped')
    else:
        put('indices-performance-ar-names.json', J({'source': f'{IP}ar, #newSectorsSelect options ({VIA})', **d}),
            f'({len(d)} names)')

d = data.get('ms')
if d:
    if close and d['tasi_close'] != close:
        print(f'{dt.datetime.now():%H:%M:%S} ALERT market summary TASI {d["tasi_close"]} != Detailed Daily close {close} (E1.3)')
    put('market-summary-extract.json', J({'source': f'{MS}, {VIA}', 'tasi_close': d['tasi_close']}),
        f'(TASI {d["tasi_close"]})')

print(f'{dt.datetime.now():%H:%M:%S} tadawul_save: {"all parts saved" if not bad else f"{bad} part(s) skipped, see ALERT lines"}')
sys.exit(1 if bad else 0)
