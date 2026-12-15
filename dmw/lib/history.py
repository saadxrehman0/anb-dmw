"""The one way in to the past editions up to 10 Dec 2026 (dmw/history/dmw_history.sqlite). Every script reads them here and nowhere
else (Saad, 15 Dec 2026; dmw/tests/test_history_clean.py fails if one opens the file itself), so they all see the same, corrected text.

  news(sections, examples)    edition_date, section, position, type_code, company_code, source, text_en, text_ar
  results()                   one row per results line, figures as numbers
  calendar(kind, examples)    event and economic calendar rows
  editions() / last()         the edition dates
examples=True leaves out old wording and text the run itself translated: it ran, but nothing is written like it.

A mistake found later is corrected, never flagged: the value changes and the line goes in dmw/history/fixes/register.csv.
  python3 dmw/lib/history.py check                                      every item against the rules below; exit 1 = something is unsettled
  python3 dmw/lib/history.py correct <id> <column> <value> --source ... --reason ...          an item in the database
  python3 dmw/lib/history.py correct <edition> <section> <position> <column> <value> --source ... --reason ...    an edition file
  python3 dmw/lib/history.py settle <id | edition section position> --reason ...              looked at, and it is not a mistake"""
import csv, glob, os, re, sqlite3, sys, unicodedata

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DB = os.path.join(REPO, 'dmw', 'history', 'dmw_history.sqlite')
REGISTER = os.path.join(REPO, 'dmw', 'history', 'fixes', 'register.csv')
EDS = os.path.join(REPO, 'dmw', 'past-editions', 'editions')
COLS = ['edition', 'section', 'item', 'field', 'old_value', 'new_value', 'outcome', 'problem', 'source']
ORDER = {'Global': 1, 'TASI': 2, 'Economic': 3, 'Corporate': 4}


# ---------------------------------------------------------------- reading
def _q(sql, args=(), db=None):
    con = sqlite3.connect(f"file:{(db or DB).replace(os.sep, '/')}?mode=ro", uri=True); con.row_factory = sqlite3.Row
    try:
        return [dict(r) for r in con.execute(sql, args)]
    finally:
        con.close()


def news(sections=('Economic', 'Corporate'), examples=False, edition=None, db=None):
    rows = _q('select * from news' + (' where example=1' if examples else ''), db=db)
    rows = [r for r in rows if r['section'] in sections and (edition is None or r['edition_date'] == edition)]
    return sorted(rows, key=lambda r: (r['edition_date'], ORDER[r['section']], r['position']))


def results(edition=None, db=None):
    return [r for r in _q('select * from results order by edition_date, position', db=db) if edition is None or r['edition_date'] == edition]


def calendar(kind, examples=False, edition=None, db=None):
    rows = _q('select * from calendar where kind=?' + (' and example=1' if examples else '') + ' order by edition_date, position', (kind,), db=db)
    return [r for r in rows if edition is None or r['edition_date'] == edition]


def editions(db=None):
    return [r['edition_date'] for r in _q('select edition_date from editions order by 1', db=db)]


def last():
    return editions()[-1]


def _fig(v):
    return '-' if v is None else f'{v:,.1f}'


def results_line(r):
    """A results row as the deck prints it."""
    return ' | '.join([r['short_name'], r['code'], r['ticker'] or '-'] + [_fig(r[k]) for k in ('profit', 'prior', 'change', 'pct', 'consensus', 'variance')])


# ---------------------------------------------------------------- the register
def register():
    with open(REGISTER, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def log(*row):
    with open(REGISTER, 'a', encoding='utf-8', newline='') as f:
        csv.writer(f, lineterminator='\r\n').writerow(row)


def settled():
    """Items looked at and found right as they are: {(edition, section, item)}."""
    return {(r['edition'], r['section'], r['item']) for r in register() if r['outcome'] == 'not an error'}


def corrected(ed, section, position, field, text):
    """The corrected text of an edition file's item, if this exact text was corrected before: a final that is read again
    (close_gaps.py does so every morning) must not bring a settled mistake back."""
    for r in register():
        if (r['edition'], r['section'], r['item'], r['field'], r['outcome']) == (ed, section, str(position), field, 'corrected') and r['old_value'] == text:
            text = r['new_value']
    return text


# ---------------------------------------------------------------- the rules
AR = 'ء-ي'
SOURCES = 'تداول|أرقام|زاوية|عرب نيوز|رويترز|بلومبرغ|بلومبيرغ|الهيئة العامة للإحصاء|ساما'


def fix_brackets(t):
    """Arabic text out of a deck with the brackets of a Latin name out of order: 'شركة X ( (SARCO ABأن' -> 'شركة X (SARCO AB) أن'.
    Only brackets, spaces and the full stop move; no letter or figure changes."""
    if not t:
        return t
    s = re.sub(r'\([v ]*\(([A-Z0-9]{2,10} AB)(?![A-Za-z])\)?', r'(\1)', t)                    # ( (SARCO ABأن      ((RJHI AB،
    s = re.sub(rf'\([v ]*\(([A-Za-z][A-Za-z .&]*?)\)?(?=[{AR}،])', r'(\1)', s)                  # ( (REDFمبلغ
    s = re.sub(rf' ?\(? ?\.\(([A-Za-z0-9]+(?: AB)?)\)?(?=[ {AR}])', r' (\1). ', s)              # ( .(SRCويحظى        .(ALINMA AB)وتبلغ
    s = re.sub(rf'\(([A-Z0-9]{{2,10}} AB) ?\((?=[{AR}])', r'(\1) ', s)                          # (ARAMCO AB (والشركة
    s = re.sub(rf'\(([A-Z0-9]{{2,10}} AB)(?=[{AR}])', r'(\1) ', s)
    s = re.sub(rf'\(({SOURCES}) ?\(\s*$', r'(\1)', s)                                           # (تداول(
    s = re.sub(rf'\)(?=[{AR}0-9])', ') ', s); s = re.sub(rf'([{AR}])\((?=[A-Z])', r'\1 (', s)
    s = re.sub(r'\) +([،.])', r')\1', s)
    return s if s == t else re.sub(r'  +', ' ', s).strip()


def _numbers(s, decimals=False):
    s = unicodedata.normalize('NFKC', s or '').replace('٫', '.').replace('٬', ',')
    return [float(x.replace(',', '')) for x in re.findall(r'\d[\d,]*(?:\.\d+)?', s) if '.' in x or not decimals]


def _unmatched(a, b):
    """Figures of a that b does not have, at the rounder of the two."""
    near = lambda x, y: abs(x - y) <= 0.0501 or abs(x - y * 1000) < 0.5 or abs(x * 1000 - y) < 0.5 or abs(x * 1e6 - y) < 1 or abs(x - y * 1e6) < 1
    return sorted({x for x in a if not any(near(x, y) for y in b)})


_T = None
def tickers():
    global _T
    if _T is None:
        with open(os.path.join(REPO, 'dmw', 'data', 'companies.csv'), encoding='utf-8') as f:
            _T = {r['Bloomberg Ticker'] for r in csv.DictReader(f)}
    return _T


def problems(en, ar):
    """What is wrong with one published item, EN and AR together; [] = nothing. Each rule is a mistake found in the 106 editions."""
    en, ar, p = en or '', ar or '', []
    if not en.strip() or not ar.strip():
        return ['no English' if ar.strip() else 'no Arabic']
    for lang, t in (('EN', en), ('AR', ar)):
        if t.count('(') != t.count(')'):
            p.append(f'{lang} brackets do not close')
        if re.search(r'(?<![\d.,A-Za-z])\.\d|\d\. (?:mn|bn|tn)\b', t):
            p.append(f'{lang} broken figure')
        bad = {x for x in re.findall(r'\(([A-Za-z0-9]+ (?:AB|CO))\)', t) if x not in tickers()}
        if bad:
            p.append(f"{lang} ticker not in companies.csv: {', '.join(sorted(bad))}")
    if not re.search(r'\([A-Za-z .,&\-]+\)\.?\s*$', en):
        p.append('EN has no source')
    if re.search(rf'([{AR}]{{3,}} [{AR}]{{3,}}) \1(?![{AR}])|(?<![{AR}])([{AR}]{{4,}}) \2(?![{AR}])', ar):
        p.append('AR words repeated')
    if re.search('[کی]', ar):
        p.append('AR Persian letter')
    if re.search(rf'[.،] ?\((?:{SOURCES})\)\s*[^\s.]', ar):
        p.append('AR goes on after its source')
    te, ta = set(re.findall(r'\(([A-Z0-9]+) AB\)', en)), set(re.findall(r'\(([A-Z0-9]+) AB\)', ar))
    if te and ta and not te & ta:
        p.append(f"EN and AR name different companies: {', '.join(sorted(te))} / {', '.join(sorted(ta))}")
    ne, na = _numbers(en), _numbers(ar); ue, ua = _unmatched(_numbers(en, True), na), _unmatched(_numbers(ar, True), ne)
    if ue and ua:
        p.append(f'figures differ: EN {ue} / AR {ua}')
    elif len(set(ne)) > 3 and len({x for x in ne if x in na or x / 1000 in na}) * 4 < min(len(set(ne)), len(set(na))):
        p.append('EN and AR are different stories')
    return p


def edition_items():
    """Every item of the edition files (from 13 Dec 2026): (edition, section, position, en, ar)."""
    for f in sorted(glob.glob(os.path.join(EDS, '*.csv'))):
        with open(f, encoding='utf-8', newline='') as fh:
            for r in csv.DictReader(fh):
                yield os.path.basename(f)[:-4], r['section'], r['position'], r['text_en'], r['text_ar']


def unsettled():
    """[(edition, section, item, text, problems)] over the database and the edition files, less what the register settles."""
    done, out, seen = settled(), [], {}
    rows = [(r['edition_date'], r['section'], str(r['item_id']), r['text_en'], r['text_ar']) for r in news(tuple(ORDER))] + list(edition_items())
    for ed, sec, item, en, ar in rows:
        p = problems(en, ar); twin = seen.get((en or '').strip())
        if twin and twin != ed:                                             # a deck saved over with another day's
            p.append(f'word for word in the {twin} edition')
        if (en or '').strip():
            seen[en.strip()] = ed
        if p and (ed, sec, item) not in done:
            out.append((ed, sec, item, en or ar, p))
    return out


# ---------------------------------------------------------------- correcting
def correct(a, source, reason):
    if not a[-1].strip():
        sys.exit('the corrected value is blank: nothing changed')
    if len(a) == 3:
        item, col, new = a; con = sqlite3.connect(DB); con.execute('pragma foreign_keys=on')
        for t in ('news', 'results', 'calendar'):
            cols = [r[1] for r in con.execute(f'pragma table_info({t})')]
            hit = con.execute(f'select edition_date, {"section" if t == "news" else chr(39) + t.capitalize() + chr(39)}, "{col}" from {t} where item_id=?',
                              (item,)).fetchone() if col in cols and col != 'item_id' else None
            if hit:
                con.execute(f'update {t} set "{col}"=? where item_id=?', (new, item)); con.commit(); con.close()
                log(hit[0], hit[1], item, col, hit[2], new, 'corrected', reason, source)
                return print(f'{hit[0]} item {item} {col}: corrected and logged')
        sys.exit(f'no item {item} with a column {col}')
    ed, sec, pos, col, new = a; f = os.path.join(EDS, f'{ed}.csv')
    if not os.path.exists(f):
        sys.exit(f'no edition file {ed}')
    with open(f, encoding='utf-8', newline='') as fh:
        rows = list(csv.DictReader(fh))
    r = next((r for r in rows if r['section'] == sec and r['position'] == pos), None)
    if r is None or col not in r:
        sys.exit(f'no {sec} {pos} with a column {col} in {ed}')
    old, r[col] = r[col], new
    with open(f, 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, rows[0], lineterminator='\r\n'); w.writeheader(); w.writerows(rows)
    log(ed, sec, pos, col, old, new, 'corrected', reason, source)
    print(f'{ed} {sec} {pos} {col}: corrected and logged')


def main(a):
    sys.stdout.reconfigure(encoding='utf-8')
    opt = {}
    for k in ('--source', '--reason'):
        if k in a:
            i = a.index(k); opt[k] = a[i + 1].strip() if i + 1 < len(a) else ''; del a[i:i + 2]
    if a == ['check']:
        bad = unsettled()
        for ed, sec, item, t, p in bad:
            print(f"UNSETTLED {ed} {sec} {item}: {'; '.join(p)} | {t[:90]}")
        print(f'{len(bad)} unsettled'); sys.exit(1 if bad else 0)
    if a[:1] == ['correct'] and len(a) in (4, 6):
        if not opt.get('--source') or not opt.get('--reason'):
            sys.exit('a correction needs --source and --reason')
        return correct(a[1:], opt['--source'], opt['--reason'])
    if a[:1] == ['settle'] and len(a) in (2, 4):
        if not opt.get('--reason'):
            sys.exit('settling needs --reason')
        key = a[1:]
        if len(key) == 1:
            r = next((r for r in news(tuple(ORDER)) if str(r['item_id']) == key[0]), None)
            key = [r['edition_date'], r['section'], key[0]] if r else sys.exit(f'no news item {key[0]}')
        log(*key, '', '', '', 'not an error', opt['--reason'], ''); return print('settled:', *key)
    sys.exit(__doc__)


if __name__ == '__main__':
    main(sys.argv[1:])
