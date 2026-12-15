"""EMAIL MB (TREE K5): the sales email as a Word .docx, built only from the final EN deck.
Layout copied from dmw/templates/email-mb-template.docx (the 10 Dec 2026 email: Calibri 12, letter page,
bold heads in Normal style, bullets, calendar in List Paragraph, 6 pt after).
Sections, in this order, with text exactly as in the deck:
  Markets Performance/News  <- s1.news "Markets Performance & News" bullets
  Major Economic/Sector News <- s1.news "Major Economic/Sector News" bullets
  Major Corporate News      <- results sentences (K5.3-4, from results.csv) first, then s1.news + s2.flow corporate bullets
  Corporate Calendar        <- s2.flow Event Calendar rows, "DD-Mmm-YY: Company, Event", every row except EGMs (K5.2)
Usage: python3 dmw/output/email_mb.py <final EN deck.pptx> <edition date YYYY-MM-DD> <out dir> [--results results.csv]
       python3 dmw/output/email_mb.py --history <edition date> <out dir>   (backtest: text from the history DB)
Writes <out dir>/EMAIL MB - YYYYMMDD.docx (dmw/lib/names.py); never overwrites (stops)."""
import copy, csv, datetime as dt, os, re, sys
from lxml import etree
import docx

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
TPL = os.path.join(ROOT, 'dmw/templates/email-mb-template.docx')
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
EGM = re.compile(r'\bextraordinary\s+general\s+(meeting|assembly)\b|\bEGM\b', re.I)
HEADS = ['Markets Performance/News', 'Major Economic/Sector News', 'Major Corporate News', 'Corporate Calendar']


def from_deck(path):
    from pptx import Presentation
    p = Presentation(path); sec = {h: [] for h in HEADS}; cal = []
    deck_head = {'Markets Performance & News': HEADS[0], 'Major Economic/Sector News': HEADS[1], 'Major Corporate News': HEADS[2]}
    for s in p.slides:
        for sh in s.shapes:
            if not sh.has_table or sh.name not in ('s1.news', 's2.flow'): continue
            cur = None; rows = list(sh.table.rows)
            for r in rows:
                c = [x.text.strip() for x in r.cells]
                if c[0] in deck_head: cur = deck_head[c[0]]; continue
                if c[0] in ('Event Calendar',): cur = 'cal'; continue
                if c[0] in ('Economic Calendar',) or c[0].startswith('Source:'): cur = None; continue
                if cur == 'cal':
                    if c[0] and c[0] != 'Date': cal.append((c[0], c[1], c[2]))
                elif cur:
                    sec[cur] += [t.strip() for t in r.cells[0].text.split('\n') if t.strip()]
    return sec, cal


def from_history(ed):
    sys.path.insert(0, os.path.join(ROOT, 'dmw', 'lib')); import history
    q = lambda s: [r['text_en'] for r in history.news((s,), edition=ed)]
    sec = {HEADS[0]: q('Global') + q('TASI'), HEADS[1]: q('Economic'), HEADS[2]: q('Corporate')}
    cal = [(dt.date.fromisoformat(r['event_date']).strftime('%d-%b-%y'), r['company_en'], r['event_en']) for r in history.calendar('event', edition=ed)]
    return sec, cal


def names():
    out = {}
    for r in csv.DictReader(open(os.path.join(ROOT, 'dmw/data/companies.csv'), encoding='utf-8')):
        out[r['Code']] = (r['Long Name - English'], r['Bloomberg Ticker'])
    return out


def result_sentence(r, nm):
    """K5.3-4 wording: the most-used forms in the 234 past emails (1,244 results sentences, Jan-Dec 2026); consensus clause
    per Saad 10 Dec 2026. Figures as results.csv prints them."""
    name, tk = nm.get(r['code'], (r['code'], r['code']))
    cur, pri, chg = float(r['current_mn'].replace(',', '')), float(r['prior_mn'].replace(',', '')), r['change_mn'].lstrip('-')
    pct = r.get('pct', '')
    kind = 'profit' if cur >= 0 else 'loss'
    s = f"{name} ({tk}) posted a net {kind} of SAR {r['current_mn'].lstrip('-')} mn for {r['period']}, "
    P = r['prior_mn'].lstrip('-')
    if cur >= 0 and pri >= 0:
        if cur == pri: s += f"reflecting no change from the net profit of SAR {P} mn in the same period last year."
        else:
            pc = pct.lstrip('+-'); pc = pc if cur > pri else '-' + pc                                 # house form: (7.7%), (-6.7%)
            s += f"reflecting {'an increase' if cur > pri else 'a decline'} of SAR {chg} mn ({pc}%) from the net profit of SAR {P} mn in the same period last year."
    elif cur < 0 and pri < 0:
        s += f"reflecting {'an increase in loss' if cur < pri else 'a decrease in loss'} of SAR {chg} mn from the net loss of SAR {P} mn in the same period last year."
    elif cur >= 0:
        s += f"reflecting a swing to profit of SAR {chg} mn from the net loss of SAR {P} mn in the same period last year."
    else:
        s += f"reflecting a decrease of SAR {chg} mn from the net profit of SAR {P} mn in the same period last year."
    if r.get('consensus_mn', '-') not in ('-', ''):
        var = abs(float(r['variance'].rstrip('%')))
        c = r['consensus_mn'].lstrip('-'); ck = 'loss' if r['consensus_mn'].startswith('-') else 'profit'
        word = ('came in line with' if var < 2 else 'was broadly in line with' if var < 5          # Saad 10 Dec 2026: year's most used
                else 'exceeded' if r['verdict'] == 'Beat' else 'fell short of')
        s += f" The result {word} the consensus net {ck} of SAR {c} mn, {'up' if r['verdict'] == 'Beat' else 'down'} by {var:.1f}%."
    return s + ' (Tadawul, Bloomberg)'


def build(sec, cal, ed, out_dir, results=None):
    sys.path.insert(0, os.path.join(ROOT, 'dmw', 'lib')); import names as file_names   # not `names`: that would hide names() below
    fn = os.path.join(out_dir, file_names.email(ed))
    if os.path.exists(fn):                     # A2b fixed action 5: a change after the final checks redoes the email (B-14)
        import shutil, datetime as _dt
        keep = os.path.join(out_dir, 'Archive', _dt.datetime.now().strftime('%H%M%S')); os.makedirs(keep, exist_ok=True)
        shutil.move(fn, keep); print(f'email_mb: earlier {os.path.basename(fn)} moved to {keep}')
    if results:
        nm = names()
        rs = [result_sentence(r, nm) for r in csv.DictReader(open(results, encoding='utf-8')) if r['status'] == 'in']
        sec[HEADS[2]] = rs + sec[HEADS[2]]
    d = docx.Document(TPL); body = d.element.body
    ps = body.findall(W + 'p')
    proto = {'head': ps[0], 'bullet': ps[1], 'corp': ps[7], 'cal': ps[17]}
    tail = ps[-1]                                                     # empty List Paragraph before sectPr, as in the finals
    for p in ps: body.remove(p)
    sect = body.find(W + 'sectPr')

    def add(kind, text):
        p = copy.deepcopy(proto[kind])
        runs = p.findall(W + 'r')
        for r in runs[1:]: p.remove(r)
        runs[0].find(W + 't').text = text
        runs[0].find(W + 't').set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
        sect.addprevious(p)

    for h in HEADS:
        add('head', h)
        if h == HEADS[3]:
            for day, co, ev in cal:
                if not EGM.search(ev): add('cal', f'{day}: {co}, {ev}')
        else:
            for t in sec[h]: add('corp' if h == HEADS[2] else 'bullet', t)
    sect.addprevious(copy.deepcopy(tail))
    os.makedirs(out_dir, exist_ok=True); d.save(fn)
    tk = [t for v in sec.values() for t in v if 'TK' in t]
    print(f"{fn}: {sum(len(v) for v in sec.values())} bullets, {sum(not EGM.search(c[2]) for c in cal)} calendar rows"
          + (f"; TK left in {len(tk)} bullets" if tk else ''))
    return fn


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == '--history':
        build(*from_history(a[1]), a[1], a[2])
    else:
        res = a[a.index('--results') + 1] if '--results' in a else None
        build(*from_deck(a[0]), a[1], a[2], res)
