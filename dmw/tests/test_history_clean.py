"""The past editions stay corrected (Saad, 15 Dec 2026): one way in, nothing wrong left standing, every change on record,
and a new final is checked as it comes in. Usage: python3 dmw/tests/test_history_clean.py [test dir]"""
import csv, glob, os, re, shutil, sqlite3, subprocess, sys, tempfile

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); os.chdir(REPO)
sys.path.insert(0, 'dmw/lib'); sys.path.insert(0, 'dmw/past-editions'); sys.path.insert(0, 'dmw/news')
import history as h, past_items, writers, ar_calendar                       # noqa: E402
text = lambda p: open(p, encoding='utf-8').read()

# 1. one way in: no other script opens the database
for f in glob.glob('dmw/**/*.py', recursive=True):
    g = f.replace(os.sep, '/')
    if '/tests/' not in g and g != 'dmw/lib/history.py':
        assert 'sqlite3' not in text(f), f'{g} opens a database itself: read it through dmw/lib/history.py'
assert set(os.listdir('dmw/history')) - {'__pycache__'} == {'README.md', 'schema.sql', 'dmw_history.sqlite', 'fixes'}, 'a second copy or an old script in dmw/history'
assert ar_calendar.DB == h.DB
print('1. every script reads the past editions through dmw/lib/history.py')

# 2. the database has the layout of schema.sql, and every row obeys it
con = sqlite3.connect(f'file:{h.DB}?mode=ro', uri=True); mem = sqlite3.connect(':memory:'); mem.executescript(text('dmw/history/schema.sql'))
layout = lambda c: sorted(r[0] for r in c.execute('select sql from sqlite_master where sql is not null'))
assert layout(con) == layout(mem) and con.execute('pragma integrity_check').fetchone()[0] == 'ok' and not con.execute('pragma foreign_key_check').fetchall()
eds = h.editions(); assert len(eds) == 106 and (eds[0], eds[-1]) == ('2026-07-15', '2026-12-10')
assert not set(eds) & {os.path.basename(f)[:-4] for f in glob.glob(h.EDS + '/*.csv')}, 'an edition is held twice'
for e in eds:
    assert {r['section'] for r in h.news(tuple(h.ORDER), edition=e)} >= {'Global', 'TASI'}, e
print('2. the layout and the links between tables hold; each edition is held once')

# 3. nothing is wrong and unsettled
bad = h.unsettled(); late = [b for b in bad if b[0] > eds[-1]]                # a new final's mistake is the run's ALERT until the team settles it (part 7)
assert len(bad) == len(late), '\n'.join(f'{b[0]} {b[1]} {b[2]}: {b[4]}' for b in bad)
for b in late: print(f'   OPEN, for the team to settle: {b[0]} {b[1]} {b[2]}: {b[4]}')
def fits(a, b, pct):                                                        # printed as a / b - 1; the figures themselves are rounded to 0.1
    if pct is None or not a or not b:
        return True
    return abs((a / b - 1) * 100 - pct) < 0.11 + (0.051 / abs(a) + 0.051 / abs(b)) * abs(a / b) * 130
for r in h.results():
    assert abs(r['profit'] - r['prior'] - r['change']) < 0.151, r
    assert fits(r['profit'], r['prior'], r['pct']) and (r['variance'] is None or fits(r['profit'], r['consensus'], r['variance'])), r
for k in ('event', 'economic'):
    for r in h.calendar(k):
        ar = r['event_ar'] + (r['company_ar'] or '')
        assert ar.count('(') == ar.count(')') and not re.search('[کی]|صباحًا', ar) and not (r['company_ar'] or '').startswith('ركة'), r
print('3. no item fails a rule without being settled in the register')

# 4. every correction on record is what the files say now
now = {(r['edition_date'], str(r['item_id'])): r for rs in (h.news(tuple(h.ORDER)), h.results(), h.calendar('event'), h.calendar('economic')) for r in rs}
for ed, sec, pos, en, ar in h.edition_items():                              # an edition file's items go by section and position
    now[(ed, sec, pos)] = {'text_en': en, 'text_ar': ar}
last = {}
for r in h.register():
    assert r['outcome'] in ('corrected', 'removed', 'not an error', 'old wording') and r['problem'] and (r['source'] or r['outcome'] == 'not an error'), r
    k = (r['edition'], r['item']) if r['edition'] <= eds[-1] else (r['edition'], r['section'], r['item'])
    if r['outcome'] == 'corrected' and k in now:
        last[(k, r['field'])] = r['new_value']
    assert not (r['outcome'] == 'removed' and k in now), r
n = 0
for (i, f), v in last.items():
    if f not in now[i]:                                                     # a results row corrected as printed text
        continue
    assert ('' if now[i][f] is None else str(now[i][f])) == v, (i, f, now[i][f], v); n += 1
assert n > 250
print(f'4. the register and the files agree ({n} corrected values)')

# 5. old wording and the run's own translations are never an example
ids = {r['item_id'] for r in h.news(examples=True)}; assert not ids & {182, 1367, 2087, 2116} and all(r['example'] for r in h.news(examples=True))
assert len(writers.finals()) == len(ids) and len(past_items.db_editions()) == 106
print('5. writers copy only from current wording')

# 6. the rules catch each kind of mistake, and a sound item passes
EN = 'SARCO Co. (SARCO AB) signed a SAR 34.0 mn contract, up 5.5% YoY. (Tadawul)'; AR = 'وقعت شركة سارکو (SARCO AB) عقداً بقيمة 34.0 مليون ريال، بارتفاع 5.5%. (تداول)'.replace('ک', 'ك')
assert h.problems(EN, AR) == []
for en, ar, want in ((EN, '', 'no Arabic'), ('', AR, 'no English'), (EN.replace('34.0', '34.'), AR, 'broken figure'), (EN.replace('34.0', '35.7'), AR, 'figures differ'),
                     (EN.replace('(SARCO AB)', '(SARKO AB)'), AR, 'not in companies.csv'), (EN.replace('SARCO AB', 'NCLE AB'), AR, 'different companies'),
                     (EN.replace(' (Tadawul)', ''), AR, 'no source'), (EN, AR.replace('شركة', 'شركة شركة'), 'repeated'), (EN, AR.replace('ك', 'ک'), 'Persian'),
                     (EN, AR + ' وقال', 'after its source'), (EN, AR.replace('AB)', 'AB'), 'brackets')):
    assert any(want in p for p in h.problems(en, ar)), (want, h.problems(en, ar))
assert h.fix_brackets('أعلنت شركة سارك ( (SARCO ABأن العقد (تداول(') == 'أعلنت شركة سارك (SARCO AB) أن العقد (تداول)' and h.fix_brackets(AR) == AR
for r in h.news(tuple(h.ORDER)):
    assert h.fix_brackets(r['text_ar']) == r['text_ar'], r['item_id']
print('6. each rule catches its mistake; sound text is left alone')

# 7. a new final: brackets set right, a mistake is one ALERT, a settled one stays settled, a saved-over deck is refused
T = tempfile.mkdtemp(dir=sys.argv[1] if len(sys.argv) > 1 else None); R = f'{T}/repo'
shutil.copytree('dmw', f'{R}/dmw', ignore=shutil.ignore_patterns('__pycache__', 'extracts', 'runs'))
for f in glob.glob(f'{R}/dmw/past-editions/editions/*.csv'):                  # the copy holds settled editions only, so "check" answers for the item added here
    if os.path.basename(f)[:-4] > eds[-1]: os.remove(f)
open(f'{R}/dmw/past-editions/deck_reader.py', 'a', encoding='utf-8').write('''
import json
def read_deck(p, lang): return dict(json.load(open(p, encoding='utf-8')), lang=lang)
def printed_date(d): return (d['date'],)
''')
import json                                                                 # noqa: E402
def add(ed, items):
    for k, lang in enumerate(('EN', 'AR')):
        json.dump({'date': ed, 'boxes': [{'slide': 1, 'box': 'CORP', 'paras': [i[k] for i in items]}]}, open(f'{T}/{lang}.json', 'w', encoding='utf-8'))
    return subprocess.run([sys.executable, f'{R}/dmw/past-editions/add_final.py', ed, f'{T}/EN.json', f'{T}/AR.json'], capture_output=True, text=True, encoding='utf-8', env=dict(os.environ, PYTHONUTF8='1'))
tool = lambda *a: subprocess.run([sys.executable, f'{R}/dmw/lib/history.py', *a], capture_output=True, text=True, encoding='utf-8', env=dict(os.environ, PYTHONUTF8='1'))
get = lambda ed: list(csv.DictReader(open(f'{R}/dmw/past-editions/editions/{ed}.csv', encoding='utf-8')))
D = '2027-01-04'; broken = AR.replace(' (SARCO AB) ', ' ( (SARCO AB'); wrong = EN.replace('34.0', '35.7')
r = add(D, [(EN, broken)]); assert r.returncode == 0 and 'ALERT' not in r.stdout and get(D)[0]['text_ar'] == AR, r
r = add(D, [(wrong, AR)]); assert 'figures differ' in r.stdout and tool('check').returncode == 1, r
assert tool('correct', D, 'Corporate', '1', 'text_en', EN).returncode != 0, 'a correction without a source went through'
assert tool('correct', D, 'Corporate', '1', 'text_en', ' ', '--source', 'the PDF', '--reason', 'misprint').returncode != 0, 'a text was blanked'
assert tool('correct', D, 'Corporate', '1', 'text_en', EN, '--source', 'the PDF', '--reason', 'misprint').returncode == 0
assert get(D)[0]['text_en'] == EN and tool('check').returncode == 0
r = add(D, [(wrong, AR)]); assert 'ALERT' not in r.stdout and get(D)[0]['text_en'] == EN, r
old = [(x['text_en'], x['text_ar']) for x in h.news(('Corporate',), edition='2026-12-10')]
r = add('2027-01-05', old); assert r.returncode and 'saved over with the 2026-12-10' in r.stderr and not os.path.exists(f'{R}/dmw/past-editions/editions/2027-01-05.csv'), r
shutil.rmtree(T, ignore_errors=True)
print('7. a new final is checked on the way in, and a settled mistake stays settled')
print('ALL PASS')
