"""Saves the Tadawul dividend read (dmw/readers/tadawul_js/dividends.js) into the dividend register, dmw/data/dividends.csv
(TREE L2.5, Saad 17 Dec 2026: Argaam's dividend calendar is confirmed against Tadawul's own announcements, in one read).

One row per Tadawul announcement (an_id). A row already saved is never rewritten; the same announcement read again with a
different figure is an ALERT. Dates are saved as Tadawul prints them first ("2026-12-17 Corresponding to 1448-07-08"
-> 2026-12-17); a field Tadawul leaves for later ("will be announced later") is saved empty.
The copy must match the page's hash, so a retyped value is refused.
Usage: python3 dmw/readers/tadawul_dividends_save.py <raw.json> [--register dmw/data/dividends.csv] [--log <work>/log.txt]"""
import argparse, csv, datetime as dt, json, os, re, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COLS = ['an_id', 'code', 'ticker', 'listed', 'board_date', 'assembly_date', 'dps', 'eligibility', 'distribution', 'total',
        'title', 'url', 'read']
URL = ('https://www.saudiexchange.sa/wps/portal/saudiexchange/newsandreports/issuer-news/issuer-announcements/'
       'issuer-announcements-details/?anId={an_id}&anCat=1&cs={code}&locale=en')


def day(v):
    m = re.search(r'(\d{4})-(\d{2})-(\d{2})', v or '')
    return '-'.join(m.groups()) if m else ''


def sar(v):
    """'SAR 0.60 per share' -> '0.60'; '0.6 SAR' -> '0.6'. Anything without one number -> ''."""
    m = re.findall(r'\d[\d,]*\.?\d*', v or '')
    return m[0].replace(',', '') if len(m) == 1 else ''


def fnv(text):
    h = 0x811c9dc5
    for b in text.encode('utf-8'):
        h = ((h ^ b) * 0x01000193) & 0xffffffff
    return h


def load(path):
    if not os.path.exists(path):
        return {}
    return {r['an_id']: r for r in csv.DictReader(open(path, encoding='utf-8'))}


def save(raw, path, now=None):
    """Merges one read into the register. Returns (added, alerts)."""
    d = raw['data']
    if fnv(json.dumps(d, ensure_ascii=False, separators=(',', ':'))) != raw['hash']:
        sys.exit('copy differs from the page (hash): copy the page text again, nothing saved')
    alerts = [f'ALERT Tadawul dividend read: {k} would not open ({v})' for k, v in raw.get('err', {}).items()]
    reg, added = load(path), 0
    now = now or dt.datetime.now().strftime('%Y-%m-%d %H:%M')
    for r in d['rows']:
        row = {'an_id': r['an_id'], 'code': r['code'], 'ticker': r.get('ticker', ''), 'listed': r.get('listed', ''),
               'board_date': day(r.get('board_date')), 'assembly_date': day(r.get('assembly_date')),
               'dps': sar(r.get('dps')), 'eligibility': day(r.get('eligibility')), 'distribution': day(r.get('distribution')),
               'total': r.get('total', ''), 'title': r.get('title', ''), 'url': URL.format(**r), 'read': now}
        old = reg.get(row['an_id'])
        if old:
            for k in ('dps', 'eligibility', 'distribution'):
                if old[k] != row[k]:
                    alerts.append(f"ALERT Tadawul announcement {row['an_id']} ({row['code']}) now shows {k} {row[k]!r}, "
                                  f"saved {old[k]!r}: the saved row is kept, check it")
            continue
        reg[row['an_id']] = row; added += 1
    rows = sorted(reg.values(), key=lambda r: -int(r['an_id']))
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, COLS, lineterminator='\n'); w.writeheader(); w.writerows(rows)
    return added, alerts


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('raw')
    ap.add_argument('--register', default=os.path.join(HERE, 'data', 'dividends.csv')); ap.add_argument('--log')
    a = ap.parse_args(); sys.stdout.reconfigure(encoding='utf-8')
    raw = json.loads(open(a.raw, encoding='utf-8-sig').read().strip())
    added, alerts = save(raw, a.register)
    for line in alerts:
        print(line)
        if a.log:
            open(a.log, 'a', encoding='utf-8').write(line + '\n')
    n = len(load(a.register))
    print(f"Tadawul dividends: {len(raw['data']['rows'])} announcements read ({raw['data']['period']}), {added} new; register {n} rows")
