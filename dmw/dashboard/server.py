"""The DMW control dashboard on the run machine (Saad, 13 Dec 2026: buttons reach the run machine through a local page).
Each section button runs that section's job: python3 dmw/ops/dmw_run.py --edition <ED> --section <key>, which reads the
section, rebuilds the page and writes the EN/AR decks and Desktop copies the same way the 7:45 and 8:30 deck steps do.
The 7:15 run presses the same jobs in order; this page shows their state too. One job runs at a time.

Usage (on the run machine, from the repo folder):  python3 dmw/dashboard/server.py [--edition YYYY-MM-DD] [--port 8765]
Then open http://127.0.0.1:8765 in Chrome. Stop with Ctrl+C. Listens on this computer only (127.0.0.1).
Reads ~/dmw-work/<edition>/ (out/index.html, decks/, state/, log.txt). Needs no Claude app and no internet itself."""
import argparse, datetime as dt, html, json, os, subprocess, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'dmw', 'ops')); sys.path.insert(0, os.path.join(REPO, 'dmw', 'lib'))
sys.path.insert(0, os.path.join(REPO, 'dmw', 'dashboard'))
import sections, run_day, edition, build_dashboard, machine                        # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('--edition'); ap.add_argument('--port', type=int, default=8765)
a = ap.parse_args()
PKT = dt.timezone(dt.timedelta(hours=5))
ED = a.edition or dt.datetime.now(PKT).strftime('%Y-%m-%d')
M = run_day.market_date(dt.date.fromisoformat(ED), run_day.holidays()).isoformat()
D = edition.dates(ED, M)
LIVE = {'edition': ED, 'date': f"{D['edition']:%A} {D['edition'].day} {D['edition']:%b %Y}",       # no %-d: Windows has no such format
        'mkt': f"{D['market']:%a} {D['market'].day} {D['market']:%b}", 'glob': f"{D['glob']:%a} {D['glob'].day} {D['glob']:%b}"}
WORK = os.path.expanduser(f'~/dmw-work/{ED}')
INDEX, DECKS = f'{WORK}/out/index.html', f'{WORK}/decks'
os.makedirs(WORK, exist_ok=True)


def values():
    """Slot values now: the page's EDITION map plus the news bullets from the decks (insert_news writes those)."""
    v = sections.edition_values(INDEX)
    v.update({f'{c}.p{i}.0': t for c, ts in {**build_dashboard.news(f'{DECKS}/en.pptx', ''),
                                              **build_dashboard.news(f'{DECKS}/ar.pptx', 'ar.')}.items()
              for i, t in enumerate(ts)})
    return v


def stamp():
    """Changes whenever the page, the decks or the section state change: the page polls this to know when to reload values."""
    fs = [INDEX, f'{DECKS}/en.pptx', f'{DECKS}/ar.pptx', f'{WORK}/state/sections.json']
    return max([os.path.getmtime(f) for f in fs if os.path.exists(f)] or [0])


def log_tail(n=80):
    f = f'{WORK}/log.txt'
    return open(f, encoding='utf-8', errors='replace').read().splitlines()[-n:] if os.path.exists(f) else []


EMPTY = """<!doctype html><meta charset="utf-8"><title>DMW control</title>
<style>body{font:16px/1.5 system-ui,sans-serif;max-width:620px;margin:12vh auto;padding:0 20px;color:#14213d}
button{font:inherit;padding:10px 18px;border:0;border-radius:8px;background:#14213d;color:#fff;cursor:pointer}
pre{background:#f3f5f9;padding:10px;border-radius:8px;white-space:pre-wrap;font-size:13px}</style>
<h1>DMW control, {date}</h1><p>Nothing is built for this edition yet. Press <b>Tadawul Data</b> to read Tadawul and make
the first EN and AR decks. The page opens by itself when the build is done.</p>
<p><button id="go">Tadawul Data</button> <button id="bd">Build from saved reads</button> <span id="msg"></span></p>
<p style="font-size:14px;color:#5b6477">Build from saved reads makes the page and decks from what is already read for this edition (about 30 seconds, no page reading).</p><pre id="log">{log}</pre>
<script>
const run=async k=>{go.disabled=bd.disabled=true;const r=await fetch('/api/run/'+k,{method:'POST'});msg.textContent=(await r.json()).msg;if(!r.ok)go.disabled=bd.disabled=false};
go.onclick=()=>run('tasi');bd.onclick=()=>run('build');
setInterval(async()=>{const s=await (await fetch('/api/state')).json();if(s.built)location.reload();
 log.textContent=(await (await fetch('/api/log')).json()).lines.join('\\n')},3000);
</script>"""


class H(BaseHTTPRequestHandler):
    def send(self, code, body, kind='application/json; charset=utf-8'):
        b = body if isinstance(body, bytes) else (json.dumps(body, ensure_ascii=False) if kind.startswith('application/json') else body).encode()
        self.send_response(code); self.send_header('Content-Type', kind); self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)

    def do_GET(self):
        p = self.path.split('?')[0]
        if p == '/':
            if not os.path.exists(INDEX):
                return self.send(200, EMPTY.replace('{date}', LIVE['date']).replace('{log}', html.escape('\n'.join(log_tail()))),
                                 'text/html; charset=utf-8')
            return self.send(200, build_dashboard.main(INDEX, f'{DECKS}/en.pptx', f'{DECKS}/ar.pptx', None, 't-side', LIVE),
                             'text/html; charset=utf-8')
        if p == '/api/state':
            return self.send(200, {'edition': ED, 'built': os.path.exists(INDEX), 'stamp': stamp(),
                                   'running': sections.running(WORK), 'sections': sections.summary(WORK, INDEX)})
        if p == '/api/values':
            return self.send(200, values())
        if p == '/api/log':
            return self.send(200, {'lines': log_tail()})
        self.send(404, {'msg': 'not found'})

    def do_POST(self):
        p = self.path.split('?')[0]
        if not p.startswith('/api/run/'):
            return self.send(404, {'msg': 'not found'})
        if self.headers.get('Origin') not in (None, f'http://127.0.0.1:{a.port}', f'http://localhost:{a.port}'):
            return self.send(403, {'msg': 'only this page can start a job'})   # no other web page can press a button
        k = p.rsplit('/', 1)[1]
        if k == 'build':                                                   # no reading: page + decks from saved reads
            r = sections.running(WORK)
            if r:
                return self.send(409, {'msg': f'{sections.NAME.get(r["section"], r["section"])} is running (since {r["started"]}); press again when it is done'})
            job = subprocess.Popen([sys.executable, f'{REPO}/dmw/ops/dmw_run.py', '--edition', ED, '--only', 'decks_now'], cwd=REPO,
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=machine.env(), **machine.detached())
            sections.lock(WORK, 'build', job.pid); threading.Thread(target=job.wait, daemon=True).start()
            return self.send(202, {'msg': 'Build from saved reads started'})
        if k not in sections.NAME:
            return self.send(404, {'msg': f'no section {k}'})
        if k not in sections.WIRED:
            return self.send(501, {'msg': f'{sections.NAME[k]} is not wired to the run yet'})
        r = sections.running(WORK)
        if r:
            return self.send(409, {'msg': f'{sections.NAME.get(r["section"], "A build")} is running (since {r["started"]}); press again when it is done'})
        job = subprocess.Popen([sys.executable, f'{REPO}/dmw/ops/dmw_run.py', '--edition', ED, '--section', k], cwd=REPO,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=machine.env(), **machine.detached())
        sections.lock(WORK, k, job.pid)                                    # at once, so a second press is refused
        threading.Thread(target=job.wait, daemon=True).start()            # reap it, so a finished job never looks alive
        self.send(202, {'msg': f'{sections.NAME[k]} started'})

    def log_message(self, *x):
        pass


if __name__ == '__main__':
    print(f'DMW control for {ED} (market {M}): http://127.0.0.1:{a.port}  (Ctrl+C to stop)', flush=True)
    ThreadingHTTPServer(('127.0.0.1', a.port), H).serve_forever()
