"""The Sunday company-list update (TREE E1.4), the consensus question (I3.3) and the backup browser's refusal rule (R3.4), on
made-up data in a throwaway folder. Nothing online except a page served from this machine. Run: python3 dmw/tests/test_company_list.py"""
import csv, http.server, json, os, shutil, subprocess, sys, tempfile, threading

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); sys.path[:0] = [f'{REPO}/dmw/data', f'{REPO}/dmw/readers']
import update_companies as u                                               # noqa: E402
T = tempfile.mkdtemp(prefix='dmw-companies-'); os.makedirs(f'{T}/dmw/data')
for f in ('companies.csv', 'coverage.csv'):
    shutil.copy2(f'{REPO}/dmw/data/{f}', f'{T}/dmw/data')
open(f'{T}/dmw/data/companies_history.csv', 'w', encoding='utf-8').write('Date,Code,Field,Old Value,New Value,Source\n')
ENV = dict(os.environ, PYTHONUTF8='1')
rows = lambda: list(csv.DictReader(open(f'{T}/dmw/data/companies.csv', encoding='utf-8')))
live = [r for r in rows() if r['Market Type'] != 'Delisted' and r['Code'] != '8270']
page = [[u.clean(r[c]) for c in u.COL] for r in live]


def status(pg, day, want=(), late=False):
    """What company_list_2.js would return for these page rows."""
    n = {m: sum(r[1] == m for r in pg) for m in ('Main', 'Nomu')}; bl = {}
    for r in sorted(pg):
        bl.setdefault(r[0][:2], []).append('|'.join(r))
    some = [list(r) for r in sorted(pg) if r[0] in want]
    d = {'n': {f'{p}_{m}_{l}': n[m] for p in ('index', 'report') for m in n for l in ('en', 'ar')}, 'err': {}, 'blank': [],
         'date': {'Main_en': '2026/01/01' if late else day.replace('-', '/')}, 'check': {k: u.fnv('\n'.join(v)) for k, v in bl.items()},
         'marks': ' '.join(f"{r[0]}:{u.fnv('|'.join(r))[-3:]}" for r in sorted(pg)), 'rows': some}
    d['hash'] = u.fnv(json.dumps(some, ensure_ascii=False, separators=(',', ':')))
    return d


def tool(day, what, d):
    json.dump(d, open(f'{T}/s.json', 'w', encoding='utf-8'), ensure_ascii=False)
    r = subprocess.run([sys.executable, f'{REPO}/dmw/data/update_companies.py', day, what, f'{T}/s.json'], cwd=T, env=ENV, capture_output=True, text=True, encoding='utf-8')
    assert 'Traceback' not in r.stderr, r.stderr
    return r.returncode, r.stdout


by = lambda c: next((r for r in rows() if r['Code'] == c), None)
W1, W2, W3 = '2027-01-03', '2027-01-10', '2027-01-17'
# week 1: a new listing on Nomu, a bank renamed (it is in the coverage list), a company gone, one sector spelled differently
pg = [list(r) for r in page if r[0] != '9655']
bank = next(r for r in pg if r[0] == '1010'); old_short = bank[3]; bank[2], bank[3] = 'Fictional Bank', 'FICTBANK'
for r in pg:
    if r[6] == 'Materials': r[6] = 'Materials X'
pg.append(['9999', 'Nomu', 'Invented Trading Co.', 'INVENTED', 'شركة خيالية للتجارة', 'خيالية', 'Consumer Services', 'الخدمات الإستهلاكية'])
rc, out = tool(W1, 'check', status(pg, W1)); codes = json.loads(out.split('CODES ')[1]); assert {'1010', '9999'} <= set(codes)
before = open(f'{T}/dmw/data/companies.csv', encoding='utf-8').read()
s = status(pg, W1, codes); s['rows'][0][2] += '.'                            # one wrong character in the copy
rc, out = tool(W1, 'apply', s); assert rc == 1 and 'differ from the page' in out
rc, out = tool(W1, 'apply', status(pg, W1, [c for c in codes if c != '9999'])); assert rc == 1 and 'still differ' in out, out
rc, out = tool(W1, 'apply', status(pg, W1, codes, late=True)); assert rc == 1 and 'are dated' in out
rc, out = tool(W1, 'apply', dict(status(pg, W1, codes), err={'index_Nomu_en': 'not read in step 1'})); assert rc == 1
rc, out = tool(W1, 'apply', status(pg[:200], W1, codes)); assert rc == 1 and 'incomplete' in out
assert open(f'{T}/dmw/data/companies.csv', encoding='utf-8').read() == before, 'a refused read changed the list'
rc, out = tool(W1, 'apply', status(pg, W1, codes)); assert rc == 0, out
assert by('9999')['Bloomberg Ticker'] == '' and 'ALERT new listing 9999' in out and by('1010')['Long Name - English'] == 'Fictional Bank'
assert by('1010')['Bloomberg Ticker'] == 'RIBL AB' and by('9655')['Market Type'] == 'Nomu' and 'ALERT 9655' in out
assert by('1210')['Sector Name - English'] == 'Materials X'
cov = [r['symbol'] for r in csv.DictReader(open(f'{T}/dmw/data/coverage.csv', encoding='utf-8'))]
assert ('FICTBANK' in cov) == (old_short in [r['symbol'] for r in csv.DictReader(open(f'{REPO}/dmw/data/coverage.csv', encoding='utf-8'))])
# the same week again changes nothing more; week 2 still without 9655: delisted, the row stays; week 3 it is back
n = len(rows()); rc, out = tool(W1, 'apply', status(pg, W1)); assert rc == 0 and by('9655')['Market Type'] == 'Nomu', out
rc, out = tool(W2, 'apply', status(pg, W2)); assert rc == 0 and by('9655')['Market Type'] == 'Delisted' and len(rows()) == n, out
rc, out = tool(W2, 'check', status(pg, W2)); assert 'NO CHANGE' in out, out
back = pg + [r for r in page if r[0] == '9655']
rc, out = tool(W3, 'apply', status(back, W3, ['9655'])); assert rc == 0 and by('9655')['Market Type'] == 'Nomu', out
# more than 20 changes: nothing written
many = [list(r) for r in back]
for r in many[:25]: r[2] += ' Z'
rc, out = tool(W3, 'apply', status(many, W3, [r[0] for r in many[:25]])); assert rc == 1 and 'over the limit' in out and by('1010')['Long Name - English'] == 'Fictional Bank'
R = [{'Saudi Exchange Last Check': W3}]
assert u.due('2027-01-17', R) and not u.due('2027-01-18', R) and u.due('2027-01-25', R), 'Sundays, and the next run after a missed Sunday'
print('company list: ok')

# consensus: asked by name for companies that count, not again once given; the figure reaches the results table's input
M = '2027-01-04'; X = f'{T}/dmw/extracts/{M}'; os.makedirs(X)
json.dump({'rows': [{'code': c, 'market': m, 'filed': f'2027-01-05 {t}'} for c, m, t in (('2222', 'Main', '08:00'), ('9514', 'Nomu', '08:00'), ('2010', 'Main', '11:00'))]},
          open(f'{X}/results-a.json', 'w'))
def cons(*a):
    r = subprocess.run([sys.executable, f'{REPO}/dmw/news/consensus.py', *a], cwd=T, env=ENV, capture_output=True, text=True, encoding='utf-8')
    assert 'Traceback' not in r.stderr, r.stderr
    return r.returncode, r.stdout.strip()
assert cons('ask', M, '2027-01-05 10:15') == (0, '2222 Saudi Arabian Oil Co.')
assert cons('set', M, '0000=5')[0] == 1 and cons('set', M, '2222=-1,234.5')[0] == 0 and cons('ask', M, '2027-01-05 10:15') == (0, '')
assert json.load(open(f'{X}/consensus.json', encoding='utf-8'))['rows']['2222']['sar'] == -1234500000
print('consensus: ok')

# backup browser: reads a page and runs a script; a page that refuses us ends the call and is never tried in the other browser
PAGES = {'/ok': '<title>t</title><p id=a>A made-up page with enough text to read.</p>', '/no': '<title>Access Denied</title>Access is temporarily restricted. Made-up refusal.',
         '/empty': '<title>x</title>'}
hits = []
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        hits.append(self.path); b = PAGES.get(self.path, '').encode(); self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
url = f'http://127.0.0.1:{srv.server_port}'
open(f'{T}/p.js', 'w', encoding='utf-8').write("const v = await Promise.resolve(7);\nJSON.stringify({v, a: document.querySelector('#a').textContent.length});")
def browse(*a, **e):
    r = subprocess.run([sys.executable, f'{REPO}/dmw/readers/backup_browser.py', *a], env=dict(ENV, **e), capture_output=True, text=True, encoding='utf-8', timeout=120)
    return r.returncode, r.stdout, r.stderr
import backup_browser as bb                                                # noqa: E402
have = [n for n, ps in (('Microsoft Edge', bb.EDGE), ('Firefox', bb.FIREFOX)) if any(os.path.exists(p) for p in ps)]
for n in have:
    rc, out, err = browse('open', url + '/ok', 'js', f'{T}/p.js', 'text', DMW_NO_BROWSER=','.join(x for x in ('Microsoft Edge', 'Firefox') if x != n))
    assert rc == 0 and '"v":7' in out and 'made-up page' in out and n in err, (n, rc, out, err)
rc, out, _ = browse('open', url + '/no', 'text'); assert (rc, hits.count('/no')) == (3, 1) and 'the site refused access' in out and 'Made-up refusal' not in out.split('ALERT')[0], (rc, out)
rc, out, _ = browse('open', url + '/empty', 'text'); assert rc == 1 and 'opened empty' in out, (rc, out)
assert browse('open', url + '/ok', DMW_NO_BROWSER='Microsoft Edge,Firefox')[0] == 2
srv.shutdown(); shutil.rmtree(T, ignore_errors=True)
print('backup browser: ok (' + ', '.join(have) + ')'); print('ALL PASS')
