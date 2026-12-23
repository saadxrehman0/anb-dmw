"""append_global.py: Lebanon (BSX) comes from the team's Bloomberg file, and from Trading Economics when that has none (Atif, 23 Dec 2026)."""
import csv, json, os, shutil, subprocess, sys, tempfile
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); f = 0
D = '2026-12-22'


def run(name, want, site=None, xl=None):
    global f
    t = tempfile.mkdtemp(prefix='dmw-bsx-')
    for d in ('build', 'lib', 'ops', 'data'): shutil.copytree(f'{REPO}/dmw/{d}', f'{t}/dmw/{d}', ignore=shutil.ignore_patterns('__pycache__'))
    p = f'{t}/dmw/data/market/Regional indices.csv'; R = list(csv.reader(open(p, encoding='utf-8'))); i = R[0].index('BSX')
    R = [r for r in R if r[0] <= D or r[0] == 'Date']
    for r in R:
        if r[0] == D: r[i] = ''
        if r[0] == '2026-12-21': r[i] = '1594.59'
    with open(p, 'w', newline='', encoding='utf-8') as fh: csv.writer(fh, lineterminator='\n').writerows(R)
    a = f'{t}/dmw/extracts/{D}'; os.makedirs(a)
    if site: json.dump({'rows': {'BSX': dict(symbol='Trading Economics BLOM', close=site[0], prev=site[1], date=D)}}, open(f'{a}/sites-extract.json', 'w'))
    if xl: json.dump({'rows': {'x': dict(status='OK', csv='Regional indices', column='BSX', date=D, close=xl, prev=1594.59, cell='G43', excel_row='Lebanon (BSX)')}}, open(f'{a}/bloomberg-extract.json', 'w'))
    o = subprocess.run([sys.executable, 'dmw/build/append_global.py', D, D], cwd=t, capture_output=True, text=True, encoding='utf-8', env=dict(os.environ, PYTHONIOENCODING='utf-8'))
    got = next((r[i] for r in csv.reader(open(p, encoding='utf-8')) if r[0] == D), '')
    ok = got == want and o.returncode == 0; f += not ok
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else f': {got!r}, want {want!r}\n{o.stdout[-600:]}{o.stderr[-600:]}')); shutil.rmtree(t, ignore_errors=True)


run('no Bloomberg figure: Trading Economics fills it', '1639.49', site=(1639.49, 1594.59))
run('both: the Bloomberg figure is used', '1639.5', site=(1700.0, 1594.59), xl=1639.5)
run('a previous close that does not match ours is refused', '', site=(1639.49, 1610.0))
run('neither: blank', '')
print('ALL PASS' if not f else f'{f} FAILED'); sys.exit(bool(f))
