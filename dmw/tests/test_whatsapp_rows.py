"""WhatsApp files (dmw/ops/whatsapp_files.py): every calendar row of the deck page reaches both files.
16 Dec 2026 had five economic releases and the maker read three; the other two were dropped with no message.
Invented rows and templates, made here; nothing outside a temp folder is read or written."""
import datetime as dt, json, os, subprocess, sys, tempfile
import docx, openpyxl

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MAKER = os.path.join(REPO, 'dmw', 'ops', 'whatsapp_files.py')
sys.path.insert(0, os.path.dirname(MAKER)); import whatsapp_files as w
fails = 0


def ok(name, good, note=''):
    global fails
    fails += not good
    print(('PASS ' if good else 'FAIL ') + name + ('' if good else f'  {note}'))


def template(d, rows):
    os.makedirs(d, exist_ok=True)
    doc = docx.Document(); doc.add_heading('TASI', 1); doc.add_paragraph('old'); doc.add_paragraph('قديم')
    for n in (3, 3, 4, 4):
        t = doc.add_table(3, n)
        for r in t.rows:
            for c in r.cells: c.text = 'x'
    doc.save(f'{d}/DMW Write Up - 20300101.docx')
    wb = openpyxl.Workbook(); s = wb.active; s['B3'] = 'Date'; s['N3'] = 'Date'
    for i in range(rows):
        for c in 'BCDGHINOPQSTUV':
            s[f'{c}{4 + i}'] = dt.date(2030, 1, 1) if c in 'BN' else 'old'
            if c in 'BN': s[f'{c}{4 + i}'].number_format = 'dd-mmm-yy'
    wb.save(f'{d}/Calendar - 20300101.xlsx')


def page(path, ev, eco, drop=None):
    sl = {'s1.news.r2c0.p1.0': 'TASI text. (Tadawul)', 'ar.s1.news.r2c0.p1.0': 'نص. (تداول)'}
    ids = lambda base, n: ([f'r{b}' for b in base] + [f'r{base[-1]}{chr(98 + i)}' for i in range(40)])[:n]
    for i, r in enumerate(ids((6, 7, 8), ev)):
        sl.update({f's2.flow.{r}c0.0': '02-Jan-30', f's2.flow.{r}c1.0': f'Company {i}', f's2.flow.{r}c2.0': f'Event {i}',
                   f'ar.s2.flow.{r}c0.0': f'حدث {i}', f'ar.s2.flow.{r}c3.0': f'شركة {i}'})
    for i, r in enumerate(ids((13, 14, 15), eco)):
        sl.update({f's2.flow.{r}c0.0': '02-Jan-30', f's2.flow.{r}c1.0': f'Release {i}', f's2.flow.{r}c3.0': f'{i}.1%',
                   f's2.flow.{r}c4.0': f'{i}.2%', f'ar.s2.flow.{r}c2.0': 'TK' if i == drop else f'بيان {i}'})
    sl = dict(reversed(list(sl.items())))                       # the page's own order must not matter
    open(path, 'w', encoding='utf-8').write('<script>const EDITION=' + json.dumps(sl) + ';</script>')


def make(name, ev, eco, used=3, drop=None):
    d = tempfile.mkdtemp(prefix='dmw-wa-'); template(f'{d}/tpl', used); page(f'{d}/index.html', ev, eco, drop)
    r = subprocess.run([sys.executable, MAKER, '2030-01-02', '--template-dir', f'{d}/tpl', '--out', f'{d}/out', '--html', f'{d}/index.html',
                        '--news', f'{d}/none.csv'], capture_output=True, text=True, encoding='utf-8', env=dict(os.environ, PYTHONUTF8='1'))
    if r.returncode:
        ok(name, False, (r.stdout + r.stderr)[-600:]); return None
    t = docx.Document(f'{d}/out/DMW Write Up - 20300102.docx').tables
    s = openpyxl.load_workbook(f'{d}/out/Calendar - 20300102.xlsx').active
    col = lambda c: [s[f'{c}{i}'].value for i in range(4, 60) if s[f'{c}{i}'].value is not None]
    return r.stdout, [[c.text for c in x.rows[i].cells] for x in t for i in range(2, len(x.rows))], [len(x.rows) - 2 for x in t], col, s


for ev, eco, used in ((3, 5, 3), (7, 12, 3), (1, 1, 3), (5, 2, 1), (3, 3, 3), (4, 30, 2)):
    name = f'{ev} event and {eco} economic rows, template of {used}'
    got = make(name, ev, eco, used)
    if not got: continue
    out, _, n, col, s = got
    ok(name + ': Write Up has every row, EN and AR', n == [ev, ev, eco, eco], n)
    ok(name + ': calendar file has every row in order', col('C') == [f'Company {i}' for i in range(ev)] and col('O') == [f'Release {i}' for i in range(eco)]
       and len(col('G')) == ev and len(col('U')) == eco, (col('C'), col('O')))
    ok(name + ': every date is a date', all(isinstance(v, dt.datetime) for c in 'BN' for v in col(c)), col('N'))
    ok(name + ': nothing left out', 'Economic calendar row' not in out and 'Event calendar row' not in out, out)

got = make('row with no Arabic', 3, 5, drop=4)
if got:
    ok('a row with no Arabic is named in the report, not dropped in silence', 'Economic calendar row r15c (Release 4)' in got[0] and got[2][2] == 4, got[0])

# no earlier files on the machine: the plain starter is filled
d = tempfile.mkdtemp(prefix='dmw-wa-'); page(f'{d}/index.html', 3, 5); w.WORKDRIVE = d; home = w.glob.glob; w.glob.glob = lambda *a, **k: []
pair = w.find_templates('20300102', None); w.glob.glob = home; sl = w.load_slots(f'{d}/index.html'); ev, eco = w.calendars(sl)
n = [dict(en='English. (Zawya)', ar='عربي. (زاوية)', url='https://example.com/a')]
w.build_docx(pair[0], f'{d}/o.docx', sl, ev, eco, dict(Economic=n, Corporate=n * 2)); w.build_xlsx(pair[1], f'{d}/o.xlsx', ev, eco)
txt = w.check(f'{d}/o.docx', f'{d}/o.xlsx'); w.check_rows(f'{d}/o.docx', f'{d}/o.xlsx', sl)
ok('no earlier files: the plain starter is filled, no leftovers', txt.count('English. (Zawya)') == 3 and '2000' not in txt, txt[:300])
AR_ = [p for t in w.docx.Document(f'{d}/o.docx').tables for r in t.rows for c in r.cells for p in c.paragraphs if w.ARABIC.search(p.text)]
ok('Arabic calendar cells run right to left', len(AR_) > 10 and all(r._r.find('.//' + w.qn('w:rtl')) is not None for p in AR_ for r in p.runs if w.ARABIC.search(r.text)))
par = w.docx.Document(); p = par.add_paragraph('x'); T_ = 'جددت شركة العرض (2P AB) تسهيلات بنسبة 5.8% (تداول)'; w.set_par_text(p, T_)
ok('Arabic runs right to left, the ticker left to right, text unchanged', p.text == T_ and [(r.text, r._r.find('.//' + w.qn('w:rtl')) is not None) for r in p.runs]
   == [('جددت شركة العرض (', True), ('2P AB', False), (') تسهيلات بنسبة 5.8% (تداول)', True)], [r.text for r in p.runs])
import names
os.makedirs(f'{d}/old'); open(f'{d}/old/Manual File-Calendar - 20300101.xlsx', 'w').close()
ok('a calendar file with the older name is still found', len(names.find(f'{d}/old', names.CALENDAR, 'xlsx')) == 1)

# the final check itself: a file one row short must stop the maker
d = tempfile.mkdtemp(prefix='dmw-wa-'); template(d, 3); page(f'{d}/i.html', 3, 5); sl = w.load_slots(f'{d}/i.html')
ev, eco = w.calendars(sl)
for short, e, k in (('Write Up', eco[:3], eco), ('calendar file', eco, eco[:3])):
    w.build_docx(f'{d}/DMW Write Up - 20300101.docx', f'{d}/o.docx', sl, ev, e, {})
    w.build_xlsx(f'{d}/Calendar - 20300101.xlsx', f'{d}/o.xlsx', ev, k)
    try: w.check_rows(f'{d}/o.docx', f'{d}/o.xlsx', sl); stopped = ''
    except SystemExit as x: stopped = str(x)
    ok(f'a {short} two rows short stops the maker', f'in the {short}' in stopped, stopped)
print('ALL PASS' if not fails else f'{fails} FAILED'); sys.exit(bool(fails))
