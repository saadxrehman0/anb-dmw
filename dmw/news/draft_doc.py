"""Draft for the team's Google Doc "ANB Rough", tab "Draft - Claude" (Saad 22 Dec 2026). Never the tab "Draft".
Marks every item add / uncertain / reject from history, puts them in order and places them on the clipboard as formatted text.
P = how often the team ran that kind of item (RATES: Tadawul filings 31 Oct - 20 Dec 2026 against the published finals within 4 days).
P >= 0.70 add; 0.25 to 0.69 uncertain; below 0.25 reject. A rate from fewer than 5 cases is (ran + 1) / (seen + 2).
Input: JSON list; each item {"section": "Economic|Corporate|TASI|Global", "kind": <RATES key>, "group": 1-6 (Corporate, D2) or 1-5 (Economic
topic, D1), "value": SAR mn or null, "title", "url", "en", "ar", "why": <reason, only for a rule reject>}. "why" set = reject by rule.
Work folder: ~/dmw-work/<edition>/draft-doc/  (one <label>.json per fetch; its URLs are the "already in the document" list).
Usage: python3 dmw/news/draft_doc.py seen <edition>                       URLs and titles already handled, and the last fetch time
       python3 dmw/news/draft_doc.py make <edition> "<label>" <items.json> writes <label>.html, copies it to the clipboard, prints the marks
       python3 dmw/news/draft_doc.py done <edition> "<label>" "<fetch start YYYY-MM-DD HH:MM PKT>" [missed sources, e.g. Tadawul]   after the paste was checked in the document"""
import datetime as dt, glob, html, json, os, re, subprocess, sys
sys.stdout.reconfigure(encoding='utf-8')
RATES = {  # kind: (ran, seen)
    'contract': (68, 84), 'contract_update': (7, 13), 'facility': (25, 32), 'facility_update': (1, 4), 'mou': (12, 14),
    'branch_opening': (6, 9), 'operations_start': (5, 7), 'property_deal': (5, 11), 'property_update': (2, 5), 'auction': (2, 3),
    'fund_reit': (6, 26), 'board': (12, 158), 'dividend': (1, 11), 'assembly': (10, 94), 'results_call': (20, 243),
    'capital_change': (9, 53), 'court': (4, 20), 'other_filing': (63, 172), 'other_update': (18, 33),
    # not Tadawul filings: the run's own drafts of 15, 16, 17 and 21 Dec against the finals
    'project_state_company': (2, 4), 'economic': (6, 21)}
SOURCES = ['Tadawul', 'Argaam', 'Zawya', 'Arab News']
ORDER = ['Economic', 'Corporate', 'TASI', 'Global']
COL = {'add': '#188038', 'uncertain': '#b06000', 'reject': '#c5221f'}


def folder(ed):
    dt.date.fromisoformat(ed)
    d = os.path.expanduser(f'~/dmw-work/{ed}/draft-doc'); os.makedirs(d, exist_ok=True); return d


def mark(x):
    if x.get('why'):
        return 'reject', None, x['why']
    if x['section'] in ('TASI', 'Global'):
        return 'add', None, 'runs in every edition'
    if x.get('kind') == 'foreign_flows':
        return 'add', None, 'weekly item, runs every week'
    r, n = RATES[x['kind']]
    p = r / n if n >= 5 else (r + 1) / (n + 2)
    m = 'add' if p >= .7 else 'uncertain' if p >= .25 else 'reject'
    return m, p, f"P {p:.2f}: {r} of {n} {x['kind'].replace('_', ' ')} items ran"


def key(i, x):
    m = x['_m']
    return (ORDER.index(x['section']), m == 'reject', x.get('group') or 9, -(x.get('value') or 0), i)


def page(items, label):
    e = lambda s: html.escape(s or '')
    st = 'font-family:Arial;font-size:11pt;line-height:1.5;margin-top:0pt;margin-bottom:10pt;text-align:justify'
    o = [f'<p style="{st}"><b>{e(label)}</b></p>']
    for sec in ORDER:
        xs = [x for x in items if x['section'] == sec]
        if not xs:
            continue
        o.append(f'<h1>{sec}</h1>')
        for x in xs:
            o.append(f'<p style="{st}"><b><span style="color:{COL[x["_m"]]}">{x["_m"].upper()}</span></b> ({e(x["_b"])})</p>')
            if x.get('en'):
                o.append(f'<p style="{st}">{e(x["en"])}</p>')
                o.append(f'<p dir="rtl" style="{st}">{e(x["ar"])}</p>')
            else:
                o.append(f'<p style="{st}">{e(x["title"])}</p>')
            if x.get('url'):
                o.append(f'<p style="{st}"><a href="{e(x["url"])}">{e(x["url"])}</a></p>')
    return ''.join(o)


def clip(h, d):
    pre = 'Version:0.9\r\nStartHTML:{:010d}\r\nEndHTML:{:010d}\r\nStartFragment:{:010d}\r\nEndFragment:{:010d}\r\n'
    a, z = '<html><body><!--StartFragment-->', '<!--EndFragment--></body></html>'
    n = len(pre.format(0, 0, 0, 0)); b = len(h.encode()); s = n + len(a)
    data = pre.format(n, s + b + len(z), s, s + b) + a + h + z
    f = os.path.join(d, 'clip.bin'); open(f, 'wb').write(data.encode())
    ps = ("Add-Type -AssemblyName System.Windows.Forms; $b=[IO.File]::ReadAllBytes($env:CLIPF); $m=New-Object IO.MemoryStream(,$b);"
          "$o=New-Object Windows.Forms.DataObject; $o.SetData('HTML Format',$m); [Windows.Forms.Clipboard]::SetDataObject($o,$true)")
    subprocess.run(['powershell', '-NoProfile', '-STA', '-Command', ps], env={**os.environ, 'CLIPF': f}, check=True)


def main(a):
    d = folder(a[1])
    if a[0] == 'seen':
        last = {}                                                          # a source that did not open keeps its older window start
        for f in sorted(glob.glob(d + '/*.done')):
            j = json.load(open(f, encoding='utf-8'))
            last.update({s: j['start'] for s in SOURCES if s not in j.get('missed', [])})
        for s in SOURCES:
            print('WINDOW START', s, last.get(s, 'not read yet: newest yes row of dmw/past-editions/sweeps.csv'))
        for f in sorted(glob.glob(d + '/*.done')):
            j = json.load(open(f, encoding='utf-8')); print('LAST FETCH', j['start'], j['label'])
            for x in j['items']:
                print(x.get('url', ''), '|', x.get('title') or x['en'][:90])
        return
    safe = re.sub(r'[^\w-]+', '-', a[2])
    if a[0] == 'done':
        dt.datetime.strptime(a[3], '%Y-%m-%d %H:%M')
        missed = a[4:]
        if set(missed) - set(SOURCES): sys.exit(f'sources are {SOURCES}')
        items = json.load(open(f'{d}/{safe}.json', encoding='utf-8'))
        json.dump({'label': a[2], 'start': a[3], 'missed': missed, 'items': items}, open(f'{d}/{a[3].replace(":", "").replace(" ", "-")}.done', 'w', encoding='utf-8'), ensure_ascii=False)
        return print('saved')
    items = json.load(open(a[3], encoding='utf-8'))
    for x in items:
        if x['section'] not in ORDER: sys.exit(f"wrong section: {x['section']}")
        x['_m'], _, x['_b'] = mark(x)
        if x['_m'] != 'reject' and not (x.get('en') and x.get('ar')): sys.exit('EN or AR text missing: ' + (x.get('title') or ''))
    items = [x for i, x in sorted(enumerate(items), key=lambda t: key(*t))]
    json.dump(items, open(f'{d}/{safe}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    h = page(items, a[2]); open(f'{d}/{safe}.html', 'w', encoding='utf-8').write(h); clip(h, d)
    for x in items: print(x['section'], x['_m'], x['_b'], '|', (x.get('title') or x['en'])[:80])
    print('on the clipboard:', len(items), 'items')


if __name__ == '__main__':
    main(sys.argv[1:])
