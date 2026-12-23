"""Backup browser (Atif, 22 Dec 2026, TREE R3.4): headless Microsoft Edge, or Firefox when Edge will not start, for when Claude
in Chrome is not connected or does not answer. One call opens one fresh, signed-out browser, does its steps in order and closes it:
  python3 dmw/readers/backup_browser.py open <url> [js <file.js>] [wait <seconds>] [open <url> ...] [text [<file to save>]]
  open  opens a page and waits until it has loaded      js    runs a page script (the same files Claude in Chrome runs)
  wait  waits                                           text  prints the page's text, or saves it to the file
It is NOT a way round a site that refuses us. A page that says access is denied or asks for a robot check ends the call with
exit 3 and an ALERT, and is not opened again in the other browser. The browser says what it is (headless); nothing is disguised.
It has no VPN: the run laptop's VPN is in Chrome only, so Tadawul refuses it (22 Dec 2026) unless the VPN covers the whole laptop.
Standard library only. Exit 0 done, 1 failed, 2 no backup browser could start, 3 the site refused."""
import base64, json, os, re, shutil, socket, struct, subprocess, sys, tempfile, time, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import machine                                                              # noqa: E402

REFUSED = re.compile(r'access (is |has been )?(temporarily )?(denied|restricted|blocked)|requested url was rejected|you have been blocked|'
                     r'verify (that )?you are (a )?human|are you a robot|unusual (traffic|activity)|enable javascript and cookies to continue|'
                     r'checking your browser|performing security verification|captcha', re.I)
PF = [os.environ.get(k, '') for k in ('ProgramFiles', 'ProgramFiles(x86)', 'LOCALAPPDATA')]
EDGE = [f'{p}\\Microsoft\\Edge\\Application\\msedge.exe' for p in PF if p] + ['/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge', '/usr/bin/microsoft-edge']
FIREFOX = [f'{p}\\Mozilla Firefox\\firefox.exe' for p in PF if p] + ['/Applications/Firefox.app/Contents/MacOS/firefox', '/usr/bin/firefox']


class Refused(Exception):
    pass


class WS:
    """A small WebSocket client: text messages to a browser on this machine."""
    def __init__(self, host, port, path):
        self.s = socket.create_connection((host, port), 20); self.s.settimeout(120); self.n = 0; self.buf = b''
        key = base64.b64encode(os.urandom(16)).decode()
        self.s.sendall(f'GET {path} HTTP/1.1\r\nHost: {host}:{port}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n'
                       f'Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n'.encode())
        while b'\r\n\r\n' not in self.buf:
            self.buf += self._more()
        head, self.buf = self.buf.split(b'\r\n\r\n', 1)
        if b' 101 ' not in head.split(b'\r\n')[0]:
            raise OSError('browser refused the connection: ' + head[:80].decode('latin1'))

    def _more(self):
        b = self.s.recv(65536)
        if not b:
            raise OSError('browser closed')
        return b

    def _take(self, n):
        while len(self.buf) < n:
            self.buf += self._more()
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def _frame(self, op, d):
        m, n = os.urandom(4), len(d)
        h = bytes([0x80 | op]) + (bytes([0x80 | n]) if n < 126 else bytes([0xfe]) + struct.pack('>H', n) if n < 65536 else bytes([0xff]) + struct.pack('>Q', n))
        self.s.sendall(h + m + bytes(b ^ m[i % 4] for i, b in enumerate(d)))

    def recv(self):
        msg = b''
        while True:
            a, b = self._take(2); n = b & 127
            n = struct.unpack('>H', self._take(2))[0] if n == 126 else struct.unpack('>Q', self._take(8))[0] if n == 127 else n
            d = self._take(n); op = a & 15
            if op == 8:
                raise OSError('browser closed')
            if op == 9:
                self._frame(10, d); continue
            if op == 10:
                continue
            msg += d
            if a & 0x80:
                return json.loads(msg.decode('utf-8'))

    def call(self, method, params=None, **top):
        self.n += 1; me = self.n
        self._frame(1, json.dumps({'id': me, 'method': method, 'params': params or {}, **top}).encode('utf-8'))
        while True:
            r = self.recv()
            if r.get('id') == me:
                if r.get('error'):
                    raise RuntimeError(f"{method}: {r.get('message') or r['error']}")
                return r.get('result', {})


def free_port():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0)); return s.getsockname()[1]


class Browser:
    def __init__(self, exe, args):
        self.port, self.dir = free_port(), tempfile.mkdtemp(prefix='dmw-browser-')
        self.p = subprocess.Popen([exe] + [x.format(port=self.port, dir=self.dir) for x in args], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        end = time.time() + 90                                              # a first start after an install or restart took up to 30 s and more (GitHub, 23 Dec 2026)
        while True:
            try:
                self.connect(); return
            except Exception:                                               # noqa: BLE001  (not listening yet)
                if time.time() > end:
                    self.close(); raise
                time.sleep(0.4)

    def close(self):
        try:
            self.quit()
        except Exception:                                                   # noqa: BLE001
            pass
        try:
            self.p.wait(8)
        except subprocess.TimeoutExpired:
            machine.kill_tree(self.p)                                       # only the browser this call started
        for _ in range(5):
            shutil.rmtree(self.dir, ignore_errors=True)
            if not os.path.exists(self.dir):
                break
            time.sleep(1)


class Edge(Browser):
    name = 'Microsoft Edge'

    def __init__(self, exe):
        super().__init__(exe, ['--headless=new', '--remote-debugging-port={port}', '--user-data-dir={dir}', '--no-first-run',
                               '--no-default-browser-check', '--disable-gpu', '--window-size=1400,1000', 'about:blank'])

    def connect(self):
        with urllib.request.urlopen(f'http://127.0.0.1:{self.port}/json/list', timeout=5) as r:
            page = next(t for t in json.load(r) if t['type'] == 'page')
        self.ws = WS('127.0.0.1', self.port, page['webSocketDebuggerUrl'].split(str(self.port), 1)[1])

    def open(self, url):
        r = self.ws.call('Page.navigate', {'url': url})
        if r.get('errorText'):
            raise RuntimeError(f"{url} would not open: {r['errorText']}")

    def js(self, code):
        r = self.ws.call('Runtime.evaluate', {'expression': code, 'awaitPromise': True, 'returnByValue': True, 'replMode': True})
        if r.get('exceptionDetails'):
            e = r['exceptionDetails']; raise RuntimeError(e.get('exception', {}).get('description') or e.get('text'))
        return r['result'].get('value')

    def quit(self):
        self.ws.call('Browser.close')


class Firefox(Browser):
    name = 'Firefox'

    def __init__(self, exe):
        super().__init__(exe, ['--headless', '--no-remote', '--profile', '{dir}', '--remote-debugging-port={port}', 'about:blank'])

    def connect(self):
        self.ws = WS('127.0.0.1', self.port, '/session')
        self.ws.call('session.new', {'capabilities': {}})
        for _ in range(100):                                                # just after the start the tab has no id yet
            tabs = self.ws.call('browsingContext.getTree')['contexts']
            self.tab = tabs[0]['context'] if tabs else None
            if self.tab:
                return
            time.sleep(0.2)
        raise RuntimeError('Firefox opened no tab')

    def open(self, url):
        self.ws.call('browsingContext.navigate', {'context': self.tab, 'url': url, 'wait': 'none'})

    def js(self, code):
        # Firefox has no top-level await here: the script runs inside an async function and its last expression is returned
        code = code.rstrip().rstrip(';'); cut = max(code.rfind('\n'), code.rfind(';')) + 1
        last = re.sub(r'//[^\n]*$', '', code[cut:]).strip().rstrip(';')
        body = f'(async () => {{ {code[:cut]}\nreturn ({last}); }})()'
        r = self.ws.call('script.evaluate', {'expression': body, 'awaitPromise': True, 'target': {'context': self.tab}})
        if r['type'] == 'exception':
            raise RuntimeError(r['exceptionDetails']['text'])
        return r['result'].get('value')

    def quit(self):
        self.ws.call('browser.close')


def start():
    for cls, paths in ((Edge, EDGE), (Firefox, FIREFOX)):
        exe = next((p for p in paths if os.path.exists(p)), None)
        if exe and cls.name not in os.environ.get('DMW_NO_BROWSER', ''):    # tests: leave one out
            try:
                return cls(exe)
            except Exception as e:                                          # noqa: BLE001
                print(f'{cls.name} did not start: {e}', file=sys.stderr)
    return None


def loaded(b, secs=45):
    """Wait until the page has loaded and its text has stopped growing; then see whether the site refused us."""
    end, last = time.time() + secs, None
    time.sleep(1)
    while time.time() < end:
        try:
            state = json.loads(b.js("JSON.stringify([location.href, document.readyState, (document.body || {}).innerText || '', document.title])"))
        except RuntimeError:                                                # the page is changing
            time.sleep(1); continue
        if state[1] == 'complete' and state[0] != 'about:blank' and last == len(state[2]):
            break
        last = len(state[2]); time.sleep(1)
    else:
        raise RuntimeError('the page did not finish loading')
    if len(state[2].strip()) < 20:
        raise RuntimeError(f"{state[0].split('?')[0]} opened empty")
    if len(state[2]) < 3000 and REFUSED.search(state[3] + '\n' + state[2]):  # a refusal page is short; an article may mention these words
        raise Refused(f"{state[0].split('?')[0]}: {' '.join(state[2].split())[:120]}")


def main(a):
    if not a or a[0] != 'open' or len(a) < 2:
        print(__doc__); return 1
    b = start()
    if b is None:
        print('ALERT no backup browser: neither Microsoft Edge nor Firefox could be started'); return 2
    print(f'backup browser: {b.name}', file=sys.stderr)
    try:
        i = 0
        while i < len(a):
            cmd, arg = a[i], a[i + 1] if i + 1 < len(a) else None
            i += 2
            if cmd == 'open':
                b.open(arg); loaded(b)
            elif cmd == 'js':
                print(b.js(open(arg, encoding='utf-8').read())); time.sleep(1)
                loaded(b)                                                   # a script may open another page
            elif cmd == 'wait':
                time.sleep(min(float(arg), 60))
            elif cmd == 'text':
                t = b.js("document.body.innerText")
                if arg and arg not in ('open', 'js', 'wait', 'text'):
                    with open(arg, 'w', encoding='utf-8', newline='\n') as f:
                        f.write(t.strip() + '\n')
                    print(f'saved {len(t)} characters')
                else:
                    i -= 1; print(t)
            else:
                print(f'unknown step {cmd}'); return 1
        return 0
    except Refused as e:
        print(f'ALERT the site refused access, not tried another way: {e}'); return 3
    except Exception as e:                                                  # noqa: BLE001
        print(f'ALERT backup browser failed: {e}'); return 1
    finally:
        b.close()


if __name__ == '__main__':
    machine.utf8_console(); sys.exit(main(sys.argv[1:]))
