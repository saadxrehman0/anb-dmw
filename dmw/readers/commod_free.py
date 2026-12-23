"""Free-source commodity closes for the rows Bloomberg used to fill alone (Saad, 17 Dec 2026: "add").

    python3 dmw/readers/commod_free.py <global date> [--out PATH] [--urea VALUE DATE]

Writes PATH (default dmw/extracts/<global date>/commod-free-extract.json); append_global.py reads it.

  Aluminium  cnyes "Aluminum 3 Month" (AD3M) daily close. Equal to Bloomberg LMAHDS03 on 119 of 119 days, 1 Jul-15 Dec 2026.
             Previous close tested against the CSV like any close.
  Gold       CNBC XAU= daily bar close. NOT equal to Bloomberg XAU Curncy: median gap $0.99, largest $10.97 (Jul-Dec 2026).
  Silver     CNBC XAG= daily bar close. NOT equal to Bloomberg XAG Curncy: median gap 0.026.
  Ethylene   Polymerupdate "Asian ethylene" weekly report (Monday), high end of the CFR Southeast Asia range, held until the
             next weekly report. Equal to Bloomberg FINSESEA on 9 of 9 weeks; Bloomberg's date for a new value lags 0-3 days.
  Urea       CommodityScope "Granular Urea - Middle East Non-US" weekly (CS-W-UREA-ME-NONUS). NOT equal to Bloomberg
             GCFPURMG (10 Dec: 393.9 against 392.5). The site refuses scripts (Cloudflare), so the value is read in the
             browser and passed with --urea VALUE DATE.

Gold, Silver, Ethylene and Urea carry no previous close a script can test, so append_global.py writes them as levels.
Bloomberg's Excel, when it comes, is compared with each and a difference prints ALERT NO MATCH (the Excel then corrects
the cell through corrections.csv). Closing prices only: a row dated the market date is taken only after that day ends (UTC).
"""
import datetime as dt, json, os, re, ssl, sys, urllib.parse, urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import exchange_days, readings                                              # noqa: E402

UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36'


# Python 3.13+ also refuses a certificate without the "Subject Key Identifier" field, which cnyes's chain lacks (22 Dec 2026:
# Aluminium stayed "?"). Only that formality is dropped, for cnyes alone; the chain, the dates and the host name are checked.
TLS = ssl.create_default_context(); TLS.verify_flags &= ~ssl.VERIFY_X509_STRICT


def get(url, data=None):
    req = urllib.request.Request(url, data=urllib.parse.urlencode(data).encode() if data else None, headers={'User-Agent': UA})
    return urllib.request.urlopen(req, timeout=30, context=TLS if '://so.cnyes.com/' in url else None).read().decode('utf-8', 'replace')


def aluminium(md):
    h = get('https://so.cnyes.com/JavascriptGraphic/chartstudy.aspx?country=future&market=future&code=AD3M&divwidth=990&divheight=300')
    bars = [(f'{d[:4]}-{d[4:6]}-{d[6:]}', float(c)) for d, c in
            re.findall(r"globalData\.push\(\[[^,]*,[^,]*,'(\d{8})',[^,]*,[^,]*,[^,]*,([\d.]+)", h)]
    S = dict(bars); ks = sorted(S)
    if md not in S:
        return {'status': f'TK: cnyes AD3M has no row for {md} (last {ks[-1] if ks else "none"})'}
    prev = S[ks[ks.index(md) - 1]]
    return {'status': 'OK', 'date': md, 'close': S[md], 'prev': prev, 'source': 'cnyes', 'note': 'cnyes AD3M close'}


def cnbc(sym, md, dp):
    b = json.loads(get(f'https://ts-api.cnbc.com/harmony/app/charts/3M.json?symbol={sym}'))['barData']['priceBars']
    S = {f"{x['tradeTime'][:4]}-{x['tradeTime'][4:6]}-{x['tradeTime'][6:8]}": float(x['close']) for x in b}
    if md not in S:
        return {'status': f'TK: CNBC {sym} has no bar for {md}'}
    return {'status': 'OK', 'date': md, 'close': round(S[md], dp), 'prev': None, 'source': 'cnbc',
            'note': f'CNBC {sym} daily bar (not Bloomberg: approximate)'}


def ethylene(md):
    d = json.loads(get('https://www.polymerupdate.com/News/ListingJson', {'SearchCriteria[Type]': 'hdpe',
                       'SearchCriteria[Search]': 'Ethylene prices', 'SearchCriteria[Page]': '1'}))
    for a in d['newsListing']['list']:                      # newest first
        when = dt.datetime.strptime(a['newsDate'], '%d %b %Y %H:%M')
        txt = re.sub('<[^>]+>', ' ', json.dumps(a))
        m = re.search(r'South ?[Ee]ast Asia ethylene prices were assessed at USD (\d+)-(\d+)/mt levels,? [^.]*?previous week', txt)
        if when.date().isoformat() <= md and m:              # the weekly report (says "from the previous week")
            return {'status': 'OK', 'date': md, 'close': float(m.group(2)), 'prev': None, 'source': 'polymerupdate',
                    'note': f'Polymerupdate weekly Asian ethylene {when:%d %b %Y}: SE Asia USD {m.group(1)}-{m.group(2)}/mt, high end'}
    return {'status': 'TK: no Polymerupdate weekly Asian ethylene report found in the latest listing'}


def main():
    md = sys.argv[1]
    rows = {}
    if dt.datetime.now(dt.UTC).date().isoformat() <= md:
        sys.exit(f'{md} has not ended (UTC): closing prices only, run again tomorrow')
    on = lambda c: str(exchange_days.last_session(c, md))                 # 25 Dec: the close of 24 Dec
    for col, f in (('Aluminium', lambda: aluminium(on('Aluminium'))), ('Gold', lambda: cnbc('XAU=', on('Gold'), 4)),
                   ('Silver', lambda: cnbc('XAG=', on('Silver'), 4)), ('Ethylene', lambda: ethylene(md))):
        try:
            rows[col] = f()
        except Exception as e:                                # K6: a page not read is TK, never a crash
            rows[col] = {'status': f'TK: {type(e).__name__}: {e}'}
    if '--urea' in sys.argv:
        i = sys.argv.index('--urea'); v, d = float(sys.argv[i + 1]), sys.argv[i + 2]
        rows['Urea'] = {'status': 'OK', 'date': md, 'close': v, 'prev': None, 'source': 'commodityscope',
                        'note': f'CommodityScope Granular Urea Middle East Non-US weekly {d}, read in the browser (not Bloomberg: approximate)'}
    else:
        rows['Urea'] = {'status': 'TK: read CommodityScope in the browser and pass --urea VALUE DATE'}
    out = {'market_date': md, 'read_utc': dt.datetime.now(dt.UTC).strftime('%Y-%m-%d %H:%M'), 'rows': rows}
    path = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else f'dmw/extracts/{md}/commod-free-extract.json'
    last = readings.latest(path); old = json.load(open(last, encoding='utf-8')) if os.path.exists(last) else {}
    for c, r in old.get('rows', {}).items():                 # a rerun keeps what it could not read again (the browser-read urea too)
        if r.get('status') == 'OK' and rows.get(c, {}).get('status') != 'OK':
            rows[c] = r
    readings.save(path, json.dumps(out, indent=1), against='latest')       # saved beside the first read, never over it
    for c, r in rows.items():
        print(f"{c:10} {r.get('close', '')!s:10} {r['status']}  {r.get('note', '')}")


if __name__ == '__main__':
    main()
