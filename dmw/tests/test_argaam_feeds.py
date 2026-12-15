"""Argaam feeds (TREE B2.2) and an unchanged sector (E1.3), in a throwaway folder through the real scripts.
Run: python3 dmw/tests/test_argaam_feeds.py"""
import csv, json, os, shutil, subprocess, sys, tempfile

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
T = tempfile.mkdtemp(prefix='dmw-feeds-'); ENV = dict(os.environ, PYTHONUTF8='1')
X = f'{T}/dmw/extracts/2026-12-15'; os.makedirs(X); os.makedirs(f'{T}/dmw/past-editions')
with open(f'{T}/dmw/past-editions/sweeps.csv', 'w', encoding='utf-8') as fh:
    fh.write('edition,start_pkt,last\n2026-12-15,2026-12-15 11:58,yes\n')


def py(*a):
    return subprocess.run([sys.executable, *a], cwd=T, env=ENV, capture_output=True, text=True, encoding='utf-8')


def save(rows, shared, err=None, spoil=False):
    d = {'rows': [dict(feed=f, id=i, stamped=s, title=f'Item {i}', text='Fictional – نص') for f, i, s in rows], 'shared_minutes': shared}
    h = 0x811c9dc5
    for b in json.dumps(d, ensure_ascii=False, separators=(',', ':')).encode('utf-8'): h = ((h ^ b) * 0x01000193) & 0xffffffff
    if spoil: d['rows'][0]['title'] = 'Item l'
    with open(f'{T}/raw.json', 'w', encoding='utf-8') as fh: json.dump({'hash': h, 'err': err or {}, 'data': d}, fh, ensure_ascii=False)
    r = py(f'{REPO}/dmw/readers/argaam_save.py', '2026-12-15', 'raw.json', '--now', '2026-12-15 19:40')
    fs = sorted((f for f in os.listdir(X) if 'rss' in f), key=lambda f: os.path.getmtime(f'{X}/{f}'))
    rows = json.load(open(f'{X}/{fs[-1]}', encoding='utf-8'))['rows'] if fs else []
    for f in fs: os.remove(f'{X}/{f}')
    return r, {x['url'].split('/')[-1]: (x['page_date'], x['page_time']) for x in rows}, rows


R = [('main', '1', '2026-12-15 17:11'), ('disclosures', '2', '2026-12-15 17:47'), ('disclosures', '3', '2026-12-15 00:30')]
r, got, rows = save(R, [60, 60])                                            # Disclosures is one hour ahead, also over midnight
assert r.returncode == 0 and 'ALERT' not in r.stdout and got == {'1': ('2026-12-15', '17:11'), '2': ('2026-12-15', '16:47'), '3': ('2026-12-14', '23:30')}, (r, got)
r, got, _ = save(R, [0, 0])                                                 # Argaam mends the hour: never a wrong time, say so
assert 'ALERT Argaam feed times changed' in r.stdout and all(t == '' for _, t in got.values()), r.stdout
r, got, _ = save([('main', '1', '2026-12-15 18:30')], [60])                 # 18:30 Riyadh = 20:30 PKT, after the read
assert 'stamped in the future' in r.stdout and got['1'][1] == '', r.stdout
r, got, _ = save(R, [])                                                     # no shared item: the Disclosures hour is not proven
assert got['1'][1] == '17:11' and got['2'][1] == '', got
r, got, _ = save(R, [60], spoil=True); assert r.returncode and 'nothing saved' in r.stderr and not got, r
r, got, _ = save(R[:1], [], err={'disclosures': 'status 500'}); assert 'ALERT Argaam feed "disclosures"' in r.stdout and got, r.stdout

# the sweep: the timed feed copy replaces the page list's date-only copy, so an item from before the last sweep is out
url = 'https://www.argaam.com/en/article/articledetail/id/'
row = lambda i, t, **k: {'source': 'Argaam', 'title': f'Item {i}', 'url': url + i, 'page_date': '2026-12-15', 'page_time': t, 'tz': 'Riyadh', 'locked': False, 'company_code': '', 'text': 'x', **k}
for n, rs in (('news-argaam', [row('1', '', company_code='1111'), row('2', ''), row('3', ''), row('4', '', locked=True)]),
              ('news-argaam-rss', [row('1', '17:11'), row('2', '09:20'), row('4', '12:00')])):
    with open(f'{X}/{n}.json', 'w', encoding='utf-8') as fh: json.dump({'rows': rs}, fh)
r = py(f'{REPO}/dmw/news/sweep.py', '2026-12-16', '2026-12-15', '2026-12-15 19:40'); assert r.returncode == 0, r.stderr
c = {x['url'].split('/')[-1]: x for x in csv.DictReader(open(f'{T}/dmw/news/2026-12-16/candidates.csv', encoding='utf-8'))}
assert len(c) == 4 and c['1']['status'] == 'in' and c['1']['page_time'] == '17:11' and c['1']['company_code'] == '1111', c['1']
assert 'outside the window' in c['2']['reason'] and c['3']['status'] == 'in' and c['4']['reason'] in ('locked',), c

# an unchanged sector: Tadawul prints "-" for the change; append.py writes its row
shutil.copytree(f'{REPO}/dmw/data', f'{T}/dmw/data'); shutil.copytree(f'{REPO}/dmw/lib', f'{T}/dmw/lib')
os.makedirs(f'{T}/dmw/ops', exist_ok=True); shutil.copy(f'{REPO}/dmw/ops/run_day.py', f'{T}/dmw/ops/')
D = '2026-12-10'; shutil.copytree(f'{REPO}/dmw/extracts/{D}', f'{T}/dmw/extracts/{D}')
f = f'{T}/dmw/extracts/{D}/indices-performance-extract.json'; s = json.load(open(f, encoding='utf-8'))
t = s['THPI']; head, rest = t.split(' || ', 1); name, last, _ = head.rsplit(' ', 2)
s['THPI'] = f'{name} {last} - || ' + rest
with open(f, 'w', encoding='utf-8') as fh: json.dump(s, fh)
sys.path.insert(0, f'{REPO}/dmw/lib'); import sectors                       # noqa: E402
prev = rest.split('Prev. Close ')[1].split(' ')[0]; said = []
assert ('THPI' in sectors.load(f, say=said.append)) == (prev == last) and bool(said) == (prev != last), said
s['THPI'] = s['THPI'].replace(f'Prev. Close {prev}', f'Prev. Close {last}')
with open(f, 'w', encoding='utf-8') as fh: json.dump(s, fh)
assert sectors.load(f)['THPI'].startswith(f'{name} {last} 0.00% ||')
r = py('-c', 'import runpy,sys; sys.argv=["append.py","2026-12-10"]; runpy.run_path(r"%s/dmw/build/append.py")' % REPO)
assert 'Traceback' not in r.stderr, r.stderr[-600:]
print('ALL PASS')
