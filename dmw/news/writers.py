"""News writers' tools (TREE C, D, H3, K2; Saad 10 Dec 2026 11:12 PM: build the writers on his 8 Dec marks).
The writing itself is Claude's (dmw/news/WRITERS.md); this file gives it past finals to copy and checks each draft.

  python3 dmw/news/writers.py examples <type_code> [n]     n past finals of that type, EN + AR (default 4)
  python3 dmw/news/writers.py types                        type codes with counts and word ranges
  python3 dmw/news/writers.py check <edition>              checks every written item in dmw/news/<edition>/items.csv
  python3 dmw/news/writers.py backtest                     runs the checks on all history finals (pass rates)

items.csv (one row per candidate, written by Claude, read by rank.py and insert_news.py):
  id, found_pkt, source, url, title, company_code, triage (in | left out), reason, section (Economic | Corporate),
  type_code, group (D2 1-6), topic (C5 1-5), value_sar, published_pkt, text_en, text_ar"""
import csv, os, re, sqlite3, statistics as st, sys

DB = os.path.join(os.path.dirname(__file__), '..', 'history', 'dmw_history.sqlite')
COMP = os.path.join(os.path.dirname(__file__), '..', 'data', 'companies.csv')
SRC_AR = {'Tadawul': 'تداول', 'Argaam': 'أرقام', 'Zawya': 'زاوية', 'Arab News': 'عرب نيوز',
          'GASTAT': 'الهيئة العامة للإحصاء', 'SAMA': 'ساما'}
COLS = ['id', 'found_pkt', 'source', 'url', 'title', 'company_code', 'triage', 'reason', 'section', 'type_code', 'group',
        'topic', 'value_sar', 'published_pkt', 'text_en', 'text_ar']


def db():
    return sqlite3.connect(DB)


def finals():
    q = """select i.edition_date, i.section, coalesce(t.type_code, i.type, ''), i.text_en, i.text_ar, i.source, i.company_code
           from items i left join item_types t using(item_id) where i.section in ('Corporate', 'Economic') and i.text_en is not null
           and i.edition_date not in (select edition_date from edition_flags where decision like 'exclude%')"""
    return db().execute(q).fetchall()


def words(s):
    return len((s or '').split())


def ranges():
    """Word range per section from the finals: 5th to 95th percentile (Saad's 8 Dec mark: Corporate median 59)."""
    out = {}
    for sec in ('Corporate', 'Economic'):
        w = [words(r[3]) for r in finals() if r[1] == sec]
        q = st.quantiles(w, n=20)
        out[sec] = (round(q[0]), round(q[18]), st.median(w))
    return out


NUM = re.compile(r'\d[\d,]*(?:\.\d+)?')
AR_DIG = str.maketrans('٠١٢٣٤٥٦٧٨٩٫٬', '0123456789.,')


def nums(s):
    """House-format figures only (one or more decimals): years, quarters and counts are worded differently in AR."""
    return sorted(set(n.replace(',', '') for n in NUM.findall((s or '').translate(AR_DIG)) if '.' in n))


PERIOD = re.compile(r'(?<![A-Za-z0-9])(?:([1-4])Q(\d{2})|([12])H(\d{2})|9M(\d{2}))(?![A-Za-z0-9])')
Q_AR = {'1': 'الربع الأول', '2': 'الربع الثاني', '3': 'الربع الثالث', '4': 'الربع الرابع'}
H_AR = {'1': 'النصف الأول', '2': 'النصف الثاني'}


def period_ar(m):
    """Arabic form of a Latin period label: 3Q26 -> الربع الثالث 2026."""
    if m.group(1):
        return f'{Q_AR[m.group(1)]} 20{m.group(2)}'
    if m.group(3):
        return f'{H_AR[m.group(3)]} 20{m.group(4)}'
    return f'التسعة أشهر الأولى 20{m.group(5)}'


def ar_text(ar):
    """Arabic text slips, ported from the old run's check_ar_text.py. History DB, 1,116 finals: no Persian
    letter, no double space; a Latin period label in 20 finals, none after 25 Oct 2026 (the team's change).
    The old "Latin text in Arabic" flag is not ported: 490 finals keep Latin names (PIF, GASTAT, SAMA)."""
    p = []
    if re.search('[\u06a9\u06cc\u06c0\u06d5]', ar):
        p.append('AR Persian letter: use the Arabic kaf / yeh')
    if re.search(r'[ \t\u00a0]{2,}', ar.strip()):
        p.append('AR double space')
    for m in PERIOD.finditer(ar):
        p.append(f"AR period label '{m.group()}': write '{period_ar(m)}'")
    return p


def check(sec, en, ar, source, code='', rng=None, tickers=None):
    """Problems with one EN/AR pair (empty = pass). House style: Not branches, B4.2, E3 tickers, K2 twin."""
    p = []
    lo, hi, _ = (rng or ranges())[sec]
    n = words(en)
    if not lo <= n <= hi:
        p.append(f'EN {n} words, finals {lo}-{hi}')
    if '—' in en or '—' in (ar or ''):
        p.append('em dash')
    m = re.search(r'\(([^()]*)\)\s*$', en.strip())
    if not m or m.group(1) != source:
        p.append(f'EN must end "({source})"')
    if ar:
        ma = re.search(r'\(([^()]*)\)\s*\.?$', ar.strip())
        if not ma or ma.group(1) != SRC_AR.get(source, source):
            p.append(f'AR must end "({SRC_AR.get(source, source)})"')
    for x in re.findall(r'SAR\s*([\d,]+(?:\.\d+)?)\s*(mn|bn|tn|million|billion)\b', en):   # B4.2; per-share prices exempt
        if x[1] not in ('mn', 'bn', 'tn') or not re.fullmatch(r'[\d,]+\.\d', x[0]):
            p.append(f'SAR figure not house format: SAR {x[0]} {x[1]}'.strip())
    if code and tickers and tickers.get(code):
        t = tickers[code]
        if f'({t})' not in en:
            p.append(f'EN needs ticker ({t})')
        if ar and f'({t})' not in ar:
            p.append(f'AR needs ticker ({t})')
    if ar is not None:
        if not ar.strip():
            p.append('no Arabic')
        elif nums(en) != nums(ar):
            p.append(f'K2: figures differ EN {nums(en)} vs AR {nums(ar)}')
        p += ar_text(ar)
    return p


def tickers():
    return {r['Code']: r['Bloomberg Ticker'] for r in csv.DictReader(open(COMP, encoding='utf-8'))}


def main(a):
    if a[0] == 'types':
        c = {}
        for r in finals():
            c.setdefault((r[1], r[2]), []).append(words(r[3]))
        for (sec, t), w in sorted(c.items(), key=lambda kv: -len(kv[1])):
            print(f'{sec:10} {t or "-":22} {len(w):4}  words {min(w)}-{max(w)} median {st.median(w)}')
    elif a[0] == 'examples':
        n = int(a[2]) if len(a) > 2 else 4
        rows = [r for r in finals() if r[2] == a[1]]
        rows.sort(key=lambda r: r[0], reverse=True)
        for r in rows[:n]:
            print(f'--- {r[0]} {r[1]} {r[2]} ({words(r[3])} words)\nEN: {r[3]}\nAR: {r[4]}\n')
        if not rows:
            print('no finals of that type: run `types` and pick the nearest one')
    elif a[0] == 'check':
        f = f'dmw/news/{a[1]}/items.csv'
        rng, tk, bad = ranges(), tickers(), 0
        for r in csv.DictReader(open(f, encoding='utf-8')):
            if r['triage'] != 'in':
                continue
            p = check(r['section'], r['text_en'], r['text_ar'], r['source'], r['company_code'], rng, tk)
            bad += bool(p)
            print(f"{r['id']}: {'PASS' if not p else '; '.join(p)}")
        sys.exit(1 if bad else 0)
    elif a[0] == 'backtest':
        rng, tk, res = ranges(), tickers(), {}
        for ed, sec, t, en, ar, src, code in finals():
            src = 'Zawya' if src == 'ZAWYA' else src
            p = check(sec, en, ar, src, code or '', rng, tk)
            for x in p or ['PASS']:
                k = x.split(':')[0] if ':' in x else re.sub(r'\d+', 'n', x)
                res[k] = res.get(k, 0) + 1
        tot = len(finals())
        print(f'{tot} finals checked')
        for k, v in sorted(res.items(), key=lambda kv: -kv[1]):
            print(f'{v:5}  {v / tot:6.1%}  {k}')


if __name__ == '__main__':
    main(sys.argv[1:])
