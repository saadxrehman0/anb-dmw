"""Draft for the team's Google Doc "ANB Rough", the edition's own tab "Draft - Claude - <D Mon>" (Saad 22 Dec 2026). Never the tab "Draft".
<D Mon> = edition date. The edition tab's own page holds the proposed deck: the approved items the deck has room for, in deck order (user, 23 Dec 2026).
Under it three sub-tabs, the layers: Approved (add, all of them), Uncertain (likeliest first), Rejected (one line each).
Marks every item add / uncertain / reject by the decision tree, puts them in order and places them on the clipboard as formatted text.
P = how often the team ran that kind of item (RATES: Tadawul filings 31 Oct - 20 Dec 2026 against the published finals within 4 days).
The decision tree decides (user, 23 Dec 2026: "Switch the lists"): a rule puts it out ("why" set) = reject; the tree lets it in = add; in, but P
below 0.25 (a type that rarely runs, e.g. capital changes) = uncertain. A rate from fewer than 5 cases is (ran + 1) / (seen + 2).
The deck runs two Economic items (TREE C5): the others stay approved, marked "reserve", and are not on the proposed page. A place in the order never
makes an item uncertain (user, 23 Dec 2026).
Test, 245 Tadawul filings of 1-20 Dec: add 121, 98 ran; uncertain 6, 0 ran; reject 118, 4 ran. The old rule (P >= 0.70 add) found 60 of the 102 that ran.
Input: JSON list; each item {"section": "Economic|Corporate|TASI|Global", "kind": <RATES key>, "group": 1-6 (Corporate, D2) or 1-5 (Economic
topic, D1), "value": SAR mn or null, "title", "url", "en", "ar", "why": <reason, only for a rule reject>}. "why" set = reject by rule.
Work folder: ~/dmw-work/<edition>/draft-doc/  (one <label>.json per fetch; its URLs are the "already in the document" list).
Usage: python3 dmw/news/draft_doc.py seen <edition>                       URLs and titles already handled, and the last fetch time
       python3 dmw/news/draft_doc.py make <edition> "<label>" <items.json> writes <label>-<layer>.html, prints the marks and which layers have items
       python3 dmw/news/draft_doc.py clip <edition> "<label>" <approved|uncertain|rejected>   copies that layer to the clipboard, for its sub-tab
       python3 dmw/news/draft_doc.py bullets <edition>     TASI and US/Asia text of the saved fetches replaced by the deck's, if the deck run changed it since
           (user, 23 Dec 2026: the 10:00 copy kept the early US reason after the deck had the full one). Prints changed / same. Changed: run sequence
       python3 dmw/news/draft_doc.py sequence <edition> ["<label>"]    the proposed page, Approved and Uncertain rebuilt from every fetch of the edition (and <label>, not yet
           done), numbered in deck order (user, 23 Dec 2026): Approved "Corporate 2", Uncertain "if approved: Corporate 2"
       python3 dmw/news/draft_doc.py check <edition> <proposed|approved|uncertain>   is the text on the clipboard (the whole page) what was last placed there?
           "unchanged": replace it all. "edited": people changed it, never overwrite. Then: clip <edition> sequence <layer>, paste, placed <edition> <layer>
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
    return 'add' if p >= .25 else 'uncertain', p, f"P {p:.2f}: {r} of {n} {x['kind'].replace('_', ' ')} items ran"


def key(i, x):
    m = x['_m']
    return (ORDER.index(x['section']), m == 'reject', x.get('group') or 9, -(x.get('value') or 0), i)


LAYERS = {'approved': 'add', 'uncertain': 'uncertain', 'rejected': 'reject'}


def tag(label):
    """Fetch time shown on each item: "9:00 fetch, 23 Dec" -> "9:00"."""
    return re.sub(r' (fetch|draft)$', '', label.split(',')[0])


def layer_items(items, layer):
    if layer == 'proposed':
        return [x for x in items if x['_m'] == 'add' and not x.get('_r')]
    xs = [x for x in items if x['_m'] == LAYERS[layer]]
    if layer == 'uncertain':                                               # likeliest first inside each section
        xs.sort(key=lambda x: (ORDER.index(x['section']), -(mark(x)[1] or 0)))
    return xs


def rank(x):
    return x.get('group') or 9, -(x.get('value') or 0)


ROOM = {'Economic': 2}                                                     # items the deck has room for (TREE C5); no limit on the others


def number(items):
    """Deck order inside each section (D1, D2): approved items get "_n"; an uncertain one gets the number it would take."""
    for sec in ORDER:
        ok = sorted((x for x in items if x['section'] == sec and x['_m'] == 'add'), key=rank)
        for i, x in enumerate(ok, 1):
            x['_n'] = f'{sec} {i}'; x['_r'] = i > ROOM.get(sec, 99)          # _r: approved, but the deck is full: reserve
        for x in items:
            if x['section'] == sec and x['_m'] == 'uncertain':
                x['_n'] = f'if approved: {sec} {1 + sum(rank(y) <= rank(x) for y in ok)}'
    return items


def edition_items(ed, label=None):
    """Every item of the edition's fetches, first read kept; plus the fetch <label> that is made but not done yet."""
    d, out, seen = folder(ed), [], set()
    packs = [json.load(open(f, encoding='utf-8')) for f in sorted(glob.glob(d + '/*.done'))]
    packs = [p for p in packs if p.get('edition', ed) == ed]
    if label and label not in [p['label'] for p in packs]:
        packs.append({'label': label, 'items': json.load(open(f"{d}/{re.sub(r'[^\w-]+', '-', label)}.json", encoding='utf-8'))})
    for p in packs:
        for x in p['items']:
            k = x.get('url') or x['section'] + (x.get('title') or x['en'][:60])
            if k not in seen:
                seen.add(k); out.append({**x, '_t': x.get('_t') or tag(p['label'])})
    return number(sorted(out, key=lambda x: (ORDER.index(x['section']), *rank(x))))


def deck_bullets(ed):
    """{'TASI': (en, ar), 'Global': (en, ar)} as the deck run's page has them now; {} before the page is built."""
    f = os.path.expanduser(f'~/dmw-work/{ed}/out/index.html')
    m = re.search(r'const EDITION=(\{.*?\});?\n', open(f, encoding='utf-8').read()) if os.path.exists(f) else None
    v = json.loads(m.group(1)) if m else {}
    out = {s: (v.get(k, ''), v.get('ar.' + k, '')) for s, k in (('Global', 's1.news.r2c0.p0.0'), ('TASI', 's1.news.r2c0.p1.0'))}
    return {s: t for s, t in out.items() if all(len(x) > 40 and 'TK' not in x for x in t)}      # an unfilled bullet never replaces a filled one


def refresh_bullets(items, deck):
    """Puts the deck's text in the TASI and Global items; returns the sections that changed."""
    ch = []
    for x in items:
        t = deck.get(x['section'])
        if t and (x['en'], x['ar']) != t:
            x['en'], x['ar'] = t; ch.append(x['section'])
    return ch


def plain(h):
    """Letters and figures only, so spacing and formatting never count as an edit."""
    return re.sub(r'[\W_]+', '', html.unescape(re.sub(r'<[^>]+>', ' ', h)))


def page(items, layer, label=''):
    """One layer as formatted text. Every item shows its fetch time: its own "_t", else the label's."""
    e = lambda s: html.escape(s or '')
    st = 'font-family:Arial;font-size:11pt;line-height:1.5;margin-top:0pt;margin-bottom:10pt;text-align:justify'
    o, xs = [], layer_items(items, layer)
    for sec in ORDER:
        ys = [x for x in xs if x['section'] == sec]
        if not ys:
            continue
        o.append(f'<h1 dir="ltr" style="text-align:left">{sec}</h1>')
        for x in ys:
            t, name = x.get('_t') or tag(label), e(x.get('title') or x.get('en', '')[:90])
            if layer == 'rejected':
                link = f'<a href="{e(x["url"])}">{name}</a>' if x.get('url') else name
                o.append(f'<p dir="ltr" style="{st}"><b>{e(t)}</b> | {link} | <span style="color:{COL["reject"]}">{e(x["_b"])}</span></p>')
                continue
            no = f'{e(x["_n"])} | ' if x.get('_n') else ''
            if layer == 'proposed':
                o.append(f'<p dir="ltr" style="{st}"><b>{no}{e(t)}</b></p>')
            else:
                res = f' | RESERVE, the deck runs {ROOM[sec]}' if x.get('_r') else ''
                o.append(f'<p dir="ltr" style="{st}"><b>{no}{e(t)} | <span style="color:{COL[x["_m"]]}">{x["_m"].upper()}</span>{res}</b> ({e(x["_b"])})</p>')
            o.append(f'<p dir="ltr" style="{st}">{e(x["en"])}</p>')
            o.append(f'<p dir="rtl" style="{st}">{e(x["ar"])}</p>')
            if x.get('url'):
                o.append(f'<p dir="ltr" style="{st}"><a href="{e(x["url"])}">{e(x["url"])}</a></p>')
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
    if a[0] == 'bullets':
        deck, ch = deck_bullets(a[1]), []
        for f in sorted(glob.glob(d + '/*.done')):
            j = json.load(open(f, encoding='utf-8'))
            if j.get('edition', a[1]) == a[1] and (c := refresh_bullets(j['items'], deck)):
                json.dump(j, open(f, 'w', encoding='utf-8'), ensure_ascii=False); ch += c
        return print('changed: ' + ', '.join(ch) if ch else 'same' if deck else 'the deck has no text yet')
    if a[0] == 'sequence':
        xs = edition_items(a[1], a[2] if len(a) > 2 else None)
        for l in ('proposed', 'approved', 'uncertain'):
            open(f'{d}/sequence-{l}.html', 'w', encoding='utf-8').write(page(xs, l))
        for x in xs:
            if x.get('_n'): print(x['_n'] + (' (reserve)' if x.get('_r') else ''), '|', x['_t'], '|', (x.get('title') or x['en'])[:90])
        return
    if a[0] in ('check', 'placed'):
        cur = f'{d}/placed-{a[2]}.html'
        if a[0] == 'placed':
            h = open(f'{d}/sequence-{a[2]}.html', encoding='utf-8').read(); open(cur, 'w', encoding='utf-8').write(h); return print('noted')
        t = subprocess.run(['powershell', '-NoProfile', '-Command', '[Console]::OutputEncoding=[Text.Encoding]::UTF8; Get-Clipboard -Raw'],
                           capture_output=True, check=True).stdout.decode('utf-8')
        old = open(cur, encoding='utf-8').read() if os.path.exists(cur) else ''
        return print('unchanged' if plain(t) == plain(old) else 'edited')
    safe = re.sub(r'[^\w-]+', '-', a[2])
    if a[0] == 'clip':
        h = open(f'{d}/{safe}-{a[3]}.html', encoding='utf-8').read()
        if not h: sys.exit(f'nothing in {a[3]}: do not paste')
        clip(h, d); return print('on the clipboard:', a[3])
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
    for l in LAYERS:
        n = len(layer_items(items, l))
        open(f'{d}/{safe}-{l}.html', 'w', encoding='utf-8').write(page(items, l, a[2]))
        print(l + ':', f'{n} items, clip and paste' if n else 'nothing, leave this sub-tab as it is')
    for x in items: print(x['section'], x['_m'], x['_b'], '|', (x.get('title') or x['en'])[:80])


if __name__ == '__main__':
    main(sys.argv[1:])
