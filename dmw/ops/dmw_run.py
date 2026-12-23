"""The DMW run on the run machine, start to finish, on the fixed clock in dmw/ops/timeline.py (TREE A2b).
Started by the machine's scheduler at 7:15 PKT Sun-Thu (dmw/ops/schedule.py; a Mac or a Windows laptop). Steps that need page reading or writing run
`claude -p` with a stage prompt from dmw/ops/prompts/; everything else is a script.
Usage: python3 dmw/ops/dmw_run.py [--edition YYYY-MM-DD] [--from STEP] [--only STEP] [--section KEY] [--no-wait] [--dry]
  --no-wait runs the steps back to back, each timed step for its usual length from now (trial, tests); --dry prints what would run.
  --section KEY runs one dashboard button's job (dmw/ops/sections.py) and writes the decks, then stops.
Work folder: ~/dmw-work/<edition>/ (out/, decks/, final/, log.txt). Finals are pushed to branch dmw-runs, runs/<edition>/."""
import argparse, csv, datetime as dt, glob, json, os, shutil, subprocess, sys, time

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')).replace('\\', '/')
sys.path.insert(0, os.path.join(REPO, 'dmw', 'ops')); sys.path.insert(0, os.path.join(REPO, 'dmw', 'lib'))
import approved_sources, timeline, run_day, results_rules, runs_tree, sections, machine, market_csv, readings   # noqa: E402
os.chdir(REPO)                                                             # the data paths are relative to the repo
PY = machine.PY; machine.utf8_console()
PKT = dt.timezone(dt.timedelta(hours=5))
MODEL, EFFORT = 'claude-opus-5-5', 'medium'                              # TREE R2.1 (Saad, 13 Dec 2026: every stage medium)
APPROVED = {('claude-opus-5-5', 'medium')}                                # R2.5: anything else is refused

ap = argparse.ArgumentParser()
ap.add_argument('--edition'); ap.add_argument('--from', dest='frm'); ap.add_argument('--only')
ap.add_argument('--section'); ap.add_argument('--no-wait', action='store_true'); ap.add_argument('--dry', action='store_true')
a = ap.parse_args()

now = lambda: (dt.datetime.fromisoformat(os.environ['DMW_NOW']).replace(tzinfo=PKT) if os.environ.get('DMW_NOW')  # tests only
               else dt.datetime.now(PKT))
ED = a.edition or now().strftime('%Y-%m-%d')
hol = run_day.holidays()
code, msg = run_day.check(dt.date.fromisoformat(ED), hol)
if code == 3:
    print(msg); sys.exit(0)                                               # Fri, Sat or a holiday: no run
M = run_day.market_date(dt.date.fromisoformat(ED), hol).isoformat()
import edition as _edn; G = str(_edn.dates(ED, M)['glob'])   # global date: after M on a Sunday edition
WORK = machine.slash(os.path.expanduser(f'~/dmw-work/{ED}')); OUT = f'{WORK}/out'
for d in (OUT, f'{WORK}/decks', f'{WORK}/final'):
    os.makedirs(d, exist_ok=True)
LOG = open(f'{WORK}/log.txt', 'a', encoding='utf-8')
DATA = f'{REPO}/dmw/extracts/{M}'
NEWS = f'{REPO}/dmw/news/{ED}'


def log(s):
    line = f"{now():%H:%M:%S} {s}"; print(line, flush=True); LOG.write(line + '\n'); LOG.flush()


def alert(s):
    """Failure alert (A2b): an ALERT line in the log; the run companion posts it in the project chat (Saad, 10 Dec)."""
    log('ALERT ' + s)
    if not a.dry:
        machine.notify(s)


STEP = {'now': 'read', 'doing': ''}                                       # now: the step a restart goes back to; doing: what it is at
BEAT = {'on': True}


def heartbeat():
    """A2b fixed action 4: every 5 minutes write ~/dmw-work/<edition>/heartbeat.json (pid, step, time).
    dmw/ops/watchdog.py (the scheduler, every 5 minutes) restarts a run whose heartbeat stopped, once."""
    import threading
    def beat():
        while BEAT['on']:
            json.dump({'pid': os.getpid(), 'step': STEP['now'], 'doing': STEP['doing'], 'time': now().isoformat()},
                      open(f'{WORK}/heartbeat.json', 'w', encoding='utf-8'))
            time.sleep(300)
    threading.Thread(target=beat, daemon=True).start()


def sh(*cmd, ok=(0,), timeout=1800):
    log('$ ' + ' '.join('python3' if c == PY else c for c in cmd))
    if a.dry:
        return 0
    r = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=timeout, env=machine.env())
    LOG.write(r.stdout[-4000:] + r.stderr[-4000:]); LOG.flush()
    for line in r.stdout.splitlines():
        if line.lstrip().startswith('ALERT'):                                                # a script's own alert line (append_global)
            alert(line.split('ALERT', 1)[1].strip())
    if r.returncode not in ok:
        alert(f"{cmd[0]} {cmd[1] if len(cmd) > 1 else ''} failed ({r.returncode}): {(r.stderr.strip() or r.stdout.strip())[-300:]}")
    return r.returncode


def claude(stage, until=None, **kw):
    """Run one stage prompt with Claude Code on this machine (Claude in Chrome reads the pages)."""
    p = (f'Browser: Claude in Chrome on this machine, "{machine.browser_label()}". If more than one browser is connected, select '
         'that one yourself (select_browser); never ask a question, nobody is at the keyboard.\n'
         'If Claude in Chrome is not connected or does not answer after 3 tries a minute apart, use the backup browser for the rest of '
         'this stage and print "ALERT Claude in Chrome did not answer, backup browser used": python3 dmw/readers/backup_browser.py open <url> '
         '[js <file>] [open <url> js <file> ...] text [<file>]  (one call = one fresh browser, so put steps that share a tab in one '
         'call; save a changed copy of a script in the work folder). The backup is never for a page that opened and refused access or asked for a robot check: '
         'skip that page and say so.\n'
         f'Python: where a stage note says python3, run "{machine.slash(PY)}" (this machine\'s Python). Paths use forward slashes.\n\n'
         + open(f'{REPO}/dmw/ops/prompts/{stage}.md', encoding='utf-8').read())
    prev = dt.date.fromisoformat(ED) - dt.timedelta(days=1)                # B1: first live sweep's window start
    while run_day.check(prev, hol)[0] == 3:
        prev -= dt.timedelta(days=1)
    vals = dict(edition=ED, market=M, global_date=G, out=OUT, work=WORK, until=until or '', now=now().strftime('%Y-%m-%d %H:%M'),
                window_start=f'{prev.isoformat()} 10:00', **kw)
    for k, v in vals.items():
        p = p.replace('{' + k + '}', str(v))
    secs = 1500 if not until else max(60, int((hm(until) - now()).total_seconds()) + 120)
    if (MODEL, EFFORT) not in APPROVED:                                    # R2.5
        alert(f'stage {stage} refused: {MODEL} at {EFFORT} effort is not the approved model and effort (TREE R2); its section stays TK')
        return 1
    log(f'stage {stage}: model {MODEL}, effort {EFFORT}' + (f', until {until}' if until else ''))   # R2.4
    exe, on_stdin = machine.claude_cmd()
    flags = ['--model', MODEL, '--effort', EFFORT, '--chrome', '--permission-mode', 'acceptEdits',
             '--allowedTools', 'Bash,Read,Write,Edit,Glob,Grep,mcp__claude-in-chrome', '--output-format', 'stream-json', '--verbose']
    label = p[p.find('Stage:'):][:60]
    if a.dry:
        log(f'$ claude -p <{label}...>'); return 0
    if not exe:
        alert(f'stage {stage} not run: Claude Code (claude) is not installed or not on PATH; its section stays TK'); return 1
    # a .cmd launcher on Windows cannot carry the prompt as an argument: it goes on stdin (dmw/lib/machine.py)
    return stream_claude(exe + ['-p'] + ([] if on_stdin else [p]) + flags, secs, label, p if on_stdin else None)


def step_line(ev):
    """One short log line per page opened or file saved, so the log shows the stage moving (Saad, 13 Dec 2026)."""
    if ev.get('type') != 'assistant':
        return None
    out = []
    for c in ev.get('message', {}).get('content', []):
        if c.get('type') != 'tool_use':
            continue
        n, i = c.get('name', ''), c.get('input', {})
        if n.endswith('__navigate') and i.get('url'):
            out.append('opens ' + str(i['url'])[:120])
        elif n in ('Write', 'Edit') and i.get('file_path'):
            out.append('saves ' + os.path.basename(i['file_path']))
        elif n == 'Bash' and i.get('command'):
            cm = str(i['command']).split('\n')[0]
            if 'backup_browser' in cm or 'save_extract' in cm or 'update_companies' in cm or 'dmw_run.py' in cm:
                out.append('runs ' + cm[:120])
    return '; '.join(out) or None


def stream_claude(cmd, timeout, label, prompt=None, cwd=None):
    """Run claude -p and log its steps as they happen (pages opened, files saved), then its final text."""
    log(f'$ claude -p <{label}...>')
    import tempfile, threading
    errf = tempfile.TemporaryFile(mode='w+', encoding='utf-8', errors='replace')       # a file, so a full pipe never blocks claude
    pr = subprocess.Popen(cmd, cwd=cwd or REPO, stdin=subprocess.PIPE if prompt is not None else subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=errf, text=True, encoding='utf-8', errors='replace', env=machine.env())
    if prompt is not None:
        threading.Thread(target=lambda: (pr.stdin.write(prompt), pr.stdin.close()), daemon=True).start()
    timed_out = []
    timer = threading.Timer(timeout, lambda: (timed_out.append(1), machine.kill_tree(pr))); timer.start()
    text = []
    try:
        for raw in pr.stdout:
            raw = raw.strip()
            if not raw:
                continue
            try:
                ev = json.loads(raw)
            except ValueError:
                text.append(raw); continue                                 # plain text (older claude, or tests)
            if not isinstance(ev, dict):
                continue
            ln = step_line(ev)
            if ln:
                log('  claude ' + ln)
            if ev.get('type') == 'result' and ev.get('result'):
                text += str(ev['result']).splitlines()
        pr.wait()
    finally:
        timer.cancel()
    errf.seek(0); err = errf.read(); errf.close()
    LOG.write('\n'.join(text)[-4000:] + '\n' + err[-4000:]); LOG.flush()
    for line in text:
        if line.lstrip().lstrip('-*> ').startswith('ALERT'):              # a line that starts with ALERT, not one that mentions it
            alert(line.split('ALERT', 1)[1].strip())
    if pr.returncode:
        alert(f"claude {'timed out' if timed_out or pr.returncode < 0 else 'failed'} ({pr.returncode}): {err.strip()[-300:]}")
    return pr.returncode


def hm(s):
    h, m = map(int, s.split(':')); return now().replace(hour=h, minute=m, second=0, microsecond=0)


def deadline(start, end):
    """When a timed step must end: its clock time, or with --no-wait its usual length from now. The clock time may be
    long past when a trial starts late, which left the stage 60 seconds (15 Dec 2026)."""
    return (now() + (hm(end) - hm(start))).strftime('%H:%M') if a.no_wait else end


def wait_until(s):
    if a.no_wait or a.dry:
        return
    t = hm(s)
    while now() < t:
        time.sleep(min(20, (t - now()).total_seconds()))


# ---------------------------------------------------------------- steps
def catchup():
    """Missed market days (the Mac was off, no run): read each past day from Tadawul, oldest first, and append its rows
    before today's read, so today's previous-close checks tie (TREE A1 catch-up; Saad, 14 Dec 2026)."""
    import csv as _csv
    last = max(r[0] for r in list(_csv.reader(open(f'{REPO}/dmw/data/market/TASI.csv', encoding='utf-8')))[1:] if r and r[4])
    days = run_day.missed_sessions(dt.date.fromisoformat(last), dt.date.fromisoformat(M), hol)
    if not days:
        return 0
    if len(days) > 10:
        alert(f'{len(days)} market days missing since {last}: too many for the catch-up (limit 10); TASI and sector figures stay TK until the rows are added')
        return 1
    log('catch-up: missing market days ' + ', '.join(map(str, days)))
    for d in days:
        g = _edn.dates(run_day.next_edition(d, hol), d)['glob']
        claude('catch_up', until=_until(15), day=d.isoformat())
        if sh(PY, 'dmw/build/catch_up.py', d.isoformat()):
            alert(f'catch-up stopped at {d}: later days not read; TASI and sector figures stay TK today'); return 1
        os.makedirs(f'{REPO}/dmw/extracts/{d}', exist_ok=True)
        sh(PY, 'dmw/readers/yahoo_pull.py', str(g), '--out', f'dmw/extracts/{d}/yahoo-extract.json', ok=(0, 1, 2))
        if d > g:
            sh(PY, 'dmw/readers/yahoo_pull.py', str(d), '--out', f'dmw/extracts/{d}/yahoo-extract-market.json', ok=(0, 1, 2))
        sh(PY, 'dmw/build/append_global.py', d.isoformat(), str(g))
    return 0


def build():
    """Slides 1-3 from the repo (append, charts, EN, AR, tie-out). --live pulls yfinance here."""
    return sh(PY, 'dmw/build/run.py', ED, M, OUT, '--live')


def decks(tag):
    """EN + AR decks with the news so far, to the Desktop under the day's names (K3)."""
    if build():
        return 1
    d = f'{WORK}/decks'
    for lang in ('en', 'ar'):
        args = [PY, 'dmw/build/pptx_fill.py', f'{OUT}/index.html', f'{OUT}/charts', f'{d}/{lang}.pptx'] + (['ar'] if lang == 'ar' else [])
        if sh(*args):
            return 1
        if os.path.exists(f'{NEWS}/picks.csv'):
            sh(PY, 'dmw/news/insert_news.py', f'{d}/{lang}.pptx', ED, lang)
        if os.path.exists(f'{NEWS}/results.csv'):                          # results day: Results table (I, H3)
            sh(PY, 'dmw/output/insert_results.py', f'{d}/{lang}.pptx', ED, lang)
    log(f'decks made ({tag})')
    en, ar = f'{d}/en.pptx', f'{d}/ar.pptx'
    tech = {lang: f'{DATA}/dmw-technicals-{lang}.pptx' for lang in ('en', 'ar')}
    if tag != 'finals' and any(os.path.exists(t) for t in tech.values()):
        # R1.4, A2b: once Saad's Technicals are in, every Desktop copy carries slides 4 and 5 (audit B-04)
        t = f'{WORK}/with-technicals'; shutil.rmtree(t, ignore_errors=True)
        for lang in ('en', 'ar'):
            sh(PY, 'dmw/output/finish_decks.py', f'{d}/{lang}.pptx', tech[lang] if os.path.exists(tech[lang]) else '-', t)
        en = (sorted(glob.glob(f'{t}/*en*.pptx')) or [en])[0]; ar = (sorted(glob.glob(f'{t}/*ar*.pptx')) or [ar])[0]
    sh(PY, 'dmw/output/desktop_copies.py', ED, en, ar)   # a failed copy alerts, never stops finals
    return 0


PAUSE = 0 if os.environ.get('DMW_NOW') else 120                              # seconds between tries; the tests' clock stands still


def drafted():
    f = f'{NEWS}/items.csv'
    return sum(1 for r in csv.DictReader(open(f, encoding='utf-8')) if r.get('triage') == 'in' and r.get('text_en')) if os.path.exists(f) else 0


def writing_gate(why):
    """TREE C9 (Saad, 17 Dec 2026: "mandatory rule; if this rule fails, stop the entire dmw run and keep trying it until
    fixed"; Atif, 23 Dec 2026: at most 3 rewrites, then only the failing items stay out). Every drafted item must pass
    dmw/news/writing_gate.py before anything is ranked. On a failure the rewrite stage fixes the items named in writing-gate.txt and the
    gate runs again; each failed attempt is an alert. Returns True when every item that is left passes. A fault in the script itself is no
    failing item (Atif, 23 Dec 2026): three tries, then False, and rank() leaves the news as it was."""
    n = broken = 0
    while True:
        STEP['doing'] = f'writing gate ({why})'
        rc = sh(PY, 'dmw/news/writing_gate.py', ED, ok=(0, 1))
        if rc == 0:
            if n: log(f'writing gate passed after {n} rewrite(s)')
            STEP['doing'] = ''; return True
        if rc != 1:
            broken += 1
            if broken < 3:
                time.sleep(PAUSE); continue
            alert('writing gate could not run (3 tries): nothing new is ranked, the decks go on with the news ranked before; needs you')
            STEP['doing'] = ''; return False
        if n == 3:                                                         # Atif, 23 Dec 2026: "yes": 3 rewrites, then only the failing items stay out
            STEP['doing'] = ''
            ok_ = sh(PY, 'dmw/news/writing_gate.py', ED, '--hold', ok=(0,)) == 0
            out = [r['id'] for r in csv.DictReader(open(f'{NEWS}/items.csv', encoding='utf-8')) if r['reason'].startswith('held:')] if os.path.exists(f'{NEWS}/items.csv') else []
            alert(f'writing gate: still failing after 3 rewrites, left out of the deck: {", ".join(out) or "see writing-gate.txt"}; the rest goes on')
            return ok_
        n += 1
        alert(f'writing gate failed ({why}), attempt {n} of 3: rewriting '
              f'(dmw/news/{ED}/writing-gate.txt)')
        if claude('rewrite', attempt=str(n)) != 0:
            time.sleep(PAUSE)                                              # the stage itself failed: wait, then try again


def rank():
    if not a.dry and not writing_gate('before ranking'):
        return
    sh(PY, 'dmw/news/rank.py', ED, M)
    sh(PY, 'dmw/news/wording_check.py', ED, ok=(0, 1))                   # similarity to past finals; reports, stops nothing
    sh(PY, 'dmw/news/figure_check.py', ED)                                # B3.5: two sources, one story, different figures; reports, stops nothing


def news(last=False):
    sh(PY, 'dmw/ops/close_gaps.py', ED, ok=(0, 1))                       # again before each news check: a final saved late still counts
    rc = claude('news', last='yes' if last else 'no')
    if not a.dry and not drafted():                                      # 22 Dec 2026: no item drafted, and the gate looped for almost 2 hours
        alert('news check wrote no item: reading the news once more')
        time.sleep(PAUSE); rc = claude('news', last='yes' if last else 'no')
        if not drafted():
            alert('still no news item: the run goes on without news and reads again at the next news check')
    rank()
    return rc


def calendar_again(start):
    """A calendar the 7:15 read did not reach is read again before each news check, on its own (Atif, 23 Dec 2026: the event
    calendar went out blank after one try). Nothing is read when both calendars are in."""
    import calendars
    left = [k for k, v in calendars.load(DATA, lambda m: None)['read'].items() if not v]
    if not left: return 0
    alert(f'{" and ".join(left)} calendar not read yet: reading it again now')
    rc = claude('read_calendars', until=_until(12)); build()
    left = [k for k, v in calendars.load(DATA, lambda m: None)['read'].items() if not v]
    if left: alert(f'{" and ".join(left)} calendar still not read')
    return rc


TASI_PARTS = {'dd_en': 'detailed-daily-extract.json', 'dd_ar': 'detailed-daily-ar-extract.json', 'nomu': 'nomu-detailed-daily-sme.txt',
              'ip_en': 'indices-performance-extract.json', 'ip_ar': 'indices-performance-ar-names.json'}


def tadawul_again():
    """Tadawul pages the 7:15 read did not get are read again before the later steps (Atif, 23 Dec 2026: it refused at 7:15 and
    nothing read it again). Few and spaced: one try a step, at least 25 minutes after the last one, none after 9:45."""
    left = [p for p, f in TASI_PARTS.items() if not os.path.exists(f'{DATA}/{f}')]
    if not left or now() > hm('09:45'):
        return 0
    last = (sections.load(WORK).get('tasi') or {}).get('last')
    if last and (now() - hm(last)).total_seconds() < 25 * 60:
        return 0
    alert(f'Tadawul not read yet ({", ".join(left)}): trying again now')
    rc = run_section('tasi', make_decks=False, by='run, again')
    left = [p for p, f in TASI_PARTS.items() if not os.path.exists(f'{DATA}/{f}')]
    if left: alert(f'Tadawul still not read: {", ".join(left)}')
    return rc


def inbox():
    """Saad's files and changes (inbox on the office PC, pushed to dmw-runs runs/<edition>/inbox/)."""
    sh('git', 'fetch', 'origin', 'dmw-runs', ok=(0, 128))
    for name, to in [('dmw-data-bloomberg.xlsx', DATA), ('dmw-technicals-en.pptx', DATA), ('dmw-technicals-ar.pptx', DATA),
                     ('changes.txt', WORK)]:
        r = subprocess.run(['git', 'show', f'origin/dmw-runs:runs/{ED}/inbox/{name}'], cwd=REPO, capture_output=True)
        if r.returncode == 0:
            p = f'{to}/{name}'
            if name.endswith('.xlsx') and os.path.exists(p):                # a corrected Excel takes the name, the old one is kept and logged
                with open(p, 'rb') as fh:
                    if fh.read() == r.stdout:
                        continue
                old = readings.keep_old(p)
                market_csv.log(M, f'reading dmw/extracts/{M}/{name}', os.path.basename(old), name, 'the inbox, dmw-runs', 'a new Excel was sent for this day')
                alert(f'a second {name} was sent for {M}: it is used from now on, the first is kept as {os.path.basename(old)}')
            open(p, 'wb').write(r.stdout); log(f'inbox: {name}')


def results_day():
    """Saad, 10 Dec 2026 11:19 PM PKT: any result found by any news check up to 10:15 makes it a results day
    (checks go on to 10:30, send 10:45). None by 10:15: no-results day; a result filed after 10:15 goes to the
    next edition. The news checks save each result found as results-<code>.json. Only filings that count under I1
    (Main Market, not REIT or fund) and were filed by 10:15 make a results day (audit B-09)."""
    return bool(results_rules.counting(DATA, f'{ED} 10:15', REPO))


def finals(results):
    sh(PY, 'dmw/ops/close_gaps.py', ED, ok=(0, 1))
    claude('late', results='yes' if results else 'no')                   # last headline check + late items (J)
    rank()
    if results:
        last = [e for _, e, n in timeline.steps(True) if n == 'news_live'][0]          # I1.3: cut-off = the last sweep
        ask_consensus(last)
        sh(PY, 'dmw/news/results.py', ED, M, f'{ED} {last}')
    if decks('finals'):
        return 1
    d, f = f'{WORK}/decks', f'{WORK}/final'
    for lang in ('en', 'ar'):
        tech = f'{DATA}/dmw-technicals-{lang}.pptx'
        sh(PY, 'dmw/output/finish_decks.py', f'{d}/{lang}.pptx', tech if os.path.exists(tech) else '-', f)
    en = sorted(glob.glob(f'{f}/*en*.pptx')) or [f'{d}/en.pptx']; ar = sorted(glob.glob(f'{f}/*ar*.pptx')) or [f'{d}/ar.pptx']
    for lang, deck in (('en', en[0]), ('ar', ar[0])):                     # the slot map travels with the finished deck
        if not os.path.exists(deck + '.slots.json') and os.path.exists(f'{d}/{lang}.pptx.slots.json'):
            shutil.copy2(f'{d}/{lang}.pptx.slots.json', deck + '.slots.json')
    rs = ['--results', f'{NEWS}/results.csv'] if results and os.path.exists(f'{NEWS}/results.csv') else []
    rc = sh(PY, 'dmw/build/check_slots.py', f'{OUT}/index.html', M, ED, '--pptx', en[0], '--pptx', ar[0], *rs)   # B4.6 on the decks that go out (audit B-15)
    em = ['--results', f'{NEWS}/results.csv'] if results and os.path.exists(f'{NEWS}/results.csv') else []
    sh(PY, 'dmw/output/email_mb.py', en[0], ED, f, *em)
    emails = glob.glob(f'{f}/EMAIL MB *.docx')   # "EMAIL MB - YYYYMMDD.docx" (dmw/lib/names.py)
    sh(PY, 'dmw/output/desktop_copies.py', ED, en[0], ar[0], *emails[:1])
    e = push()
    artifact()                                                           # after the finals are out: it can never hold them up
    company_list()
    return e or rc


def company_list():
    """New listings, renames and removals (Atif, 22 Dec 2026, TREE E1.4): every Sunday run, after the finals are out so it can
    never hold them up, or on the next run when a Sunday was missed. The stage reads the pages; this code updates the list."""
    due = subprocess.run([PY, 'dmw/data/update_companies.py', 'due', ED], cwd=REPO, capture_output=True, text=True, encoding='utf-8', env=machine.env())
    if a.only != 'companies' and due.stdout.strip() != 'yes':
        return 0
    f = f'{WORK}/companies.json'
    if os.path.exists(f) and not a.dry:
        os.remove(f)
    claude('company_list')
    if not a.dry and not os.path.exists(f):
        alert('company list not updated: Tadawul\'s company pages were not read; the next run tries again'); return 1
    rc = sh(PY, 'dmw/data/update_companies.py', M, 'apply', f, ok=(0, 1))    # its own ALERT line says why it stopped
    save_after('the company list')
    return rc


def ask_consensus(until='10:15'):
    """A results day needs consensus net profit from the team (Atif, 22 Dec 2026, TREE I3.3): ask for it by company name, each
    time a new company turns up. dmw/news/consensus.py saves the team's figures; the cells stay "-" until then."""
    r = subprocess.run([PY, 'dmw/news/consensus.py', 'ask', M, f'{ED} {until}'], cwd=REPO, capture_output=True, text=True, encoding='utf-8', env=machine.env())
    want = r.stdout.strip()
    if r.returncode or not want:
        return
    seen = f'{WORK}/consensus-asked.txt'
    if not os.path.exists(seen) or open(seen, encoding='utf-8').read() != want:
        open(seen, 'w', encoding='utf-8').write(want)
        alert('NEEDED FROM YOU, consensus net profit (SAR mn) for: ' + want + '. Until it is given these cells show "-"')


def unapproved_sources(decks_):
    """TREE B4.8 (Atif, 22 Dec 2026): a deck that states a source outside dmw/lib/approved_sources.py does not go out. The
    check is code, not a prompt: no model can pass it by saying so."""
    bad = [f'{os.path.basename(p)}: {b}' for p in decks_ if os.path.exists(p) for b in approved_sources.check_deck(p)]
    for b in bad:
        alert(f'unapproved source, {b}')
    return bool(bad)


def push():
    """Finals and the day's reads to branch dmw-runs, runs/<edition>/ (never main)."""
    if a.dry:
        log('(dry) push finals to dmw-runs'); return 0
    tmp = f'{WORK}/dmw-runs'
    # One run machine at a time (TREE A2b, any team laptop): if another machine already pushed this edition, stop here.
    me = machine.host()
    subprocess.run(['git', 'fetch', '-q', 'origin', 'dmw-runs'], cwd=REPO, capture_output=True)
    r = subprocess.run(['git', 'show', f'origin/dmw-runs:runs/{ED}/host.txt'], cwd=REPO, capture_output=True, text=True, encoding='utf-8', errors='replace')
    other = r.stdout.strip() if r.returncode == 0 else ''
    if other and other != me and not os.environ.get('DMW_TAKE_OVER'):
        alert(f'another machine ({other}) already pushed edition {ED}: nothing pushed from this one ({me}). Only one machine may have the run '
              'installed (dmw/docs/SETUP.md). To take over on purpose, run again with DMW_TAKE_OVER=1 set')
        return 1
    if unapproved_sources([p for p in glob.glob(f'{machine.desktop()}/ANB Daily Market Watch - *.pptx') if ED.replace('-', '') in p]):
        alert('finals not pushed: only approved sources may be stated (TREE B4.8)'); save_data(); return 1
    e = runs_tree.open_tree(REPO, tmp)
    if e:
        alert('push to dmw-runs failed: ' + e); save_data(); return 1
    dst = f'{tmp}/runs/{ED}'; os.makedirs(dst, exist_ok=True)
    sh(PY, 'dmw/past-editions/write_edition.py', ED, dst)                # K3.4 the run's own copy, for B5 (audit B-06)
    open(f'{dst}/host.txt', 'w', encoding='utf-8', newline='\n').write(me + '\n')   # which machine made this edition
    desk = machine.desktop()
    for p in glob.glob(f'{desk}/ANB Daily Market Watch - *') + glob.glob(f'{desk}/EMAIL MB *'):
        if ED.replace('-', '') in p:
            shutil.copy2(p, dst)
    for p in [f'{NEWS}/{x}' for x in ('items.csv', 'picks.csv', 'candidates.csv', 'results.csv')] + [f'{WORK}/log.txt']:
        if os.path.exists(p):
            shutil.copy2(p, dst)
    e = runs_tree.send(tmp, f'runs/{ED}', f'DMW finals {ED} {now():%H:%M}')
    if e:
        alert('push to dmw-runs failed: ' + e); save_data(); return 1
    log('finals pushed to dmw-runs'); return save_data()


def artifact():
    """Today's finals made ready for the "DMW templates" artifact (Atif, 22 Dec 2026, TREE A2b.6). Claude Code started by a script
    (claude -p) has no artifact tool, so the run only prepares ~/dmw-work/artifact/ and the Claude app's scheduled task
    "dmw-artifact" (dmw/ops/prompts/artifact.md) loads it and writes done.txt. Which artifact: ~/dmw-work/artifact.json {"url": ...};
    without that file the step is skipped. A failure is an ALERT only: the finals are already saved."""
    home = os.path.expanduser('~/dmw-work'); cfg = f'{home}/artifact.json'
    if not os.path.exists(cfg):
        log('artifact step skipped: no ~/dmw-work/artifact.json on this machine'); return 0
    try:
        url = json.load(open(cfg, encoding='utf-8'))['url']
        folder = f'{home}/artifact'; ready, done = f'{folder}/ready.json', f'{folder}/done.txt'
        decks_ = [f'{WORK}/final/{lang}.pptx' for lang in ('en', 'ar')]
        if a.dry:
            log('(dry) prepare the DMW templates artifact'); return 0
        if os.path.exists(ready):                                        # did the app load the last one?
            last = json.load(open(ready, encoding='utf-8'))['edition']
            got = open(done, encoding='utf-8').read().strip() if os.path.exists(done) else ''
            if last != ED and got != last:
                alert(f'the {last} edition never reached the DMW templates artifact: check the task dmw-artifact in the Claude app')
        if unapproved_sources(decks_):
            alert('artifact not updated: only approved sources may be stated (TREE B4.8)'); return 1
        os.makedirs(folder, exist_ok=True)
        for f in (ready, done):                                          # never half a page marked ready
            if os.path.exists(f):
                os.remove(f)
        shutil.copy2(f'{REPO}/dmw/output/artifact/index.html', folder)
        if sh(PY, 'dmw/output/artifact/extract.py', *decks_, ED, M, folder):
            return 1                                                     # sh() has raised the ALERT
        with open(ready, 'w', encoding='utf-8') as fh:
            json.dump({'edition': ED, 'url': url}, fh)
        log('artifact ready: the Claude app task dmw-artifact loads it'); return 0
    except Exception as e:  # noqa: BLE001
        alert(f'artifact not updated: {e!r}')
    return 1


RUN_DATA = ('dmw/data/market', 'dmw/data/corrections.csv', 'dmw/data/companies.csv', 'dmw/data/companies_history.csv', 'dmw/data/coverage.csv', 'dmw/extracts',
            'dmw/news', 'dmw/past-editions')


def save_data():
    """The run's own data to main (Saad, 14 Dec 2026): the market CSV rows, the company list, the day's reads, the
    news files and the archive, as one commit. Until now they stayed on the run machine only. The run is the only writer of
    these files, so the commit goes straight to main; Technicals decks and .raw pulls are not committed (.gitignore)."""
    g = lambda *c: subprocess.run(['git', *c], cwd=REPO, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if g('rev-parse', '--abbrev-ref', 'HEAD').stdout.strip() != 'main':
        alert('run data not saved to main: the clone is not on branch main'); return 1
    held = market_csv.guard()                              # a figure changed without the correction log does not go out
    for p, why in held:
        alert(f'{p} not pushed: {why}')
    g('add', '-A', '--', *[p for p in RUN_DATA if os.path.exists(f'{REPO}/{p}')])
    if held:
        g('reset', '-q', '--', *{p for p, _ in held})
    if g('diff', '--cached', '--quiet').returncode == 0:
        log('run data: nothing new to save'); return 0
    r = g('commit', '-m', f'Run data {ED} (market {M})')
    if r.returncode:
        alert('run data not saved to main: commit failed: ' + (r.stderr or r.stdout)[-300:]); return 1
    r = g('pull', '--rebase', '--autostash', 'origin', 'main')
    if r.returncode:
        g('rebase', '--abort')
        alert('run data committed on this machine but not pushed: main changed the same files: ' + r.stderr[-300:]); return 1
    # Only the run's own data: a code or rule change saved on this machine and not tested yet never rides along (Atif, 23 Dec 2026)
    ours = lambda f: not f.endswith('.py') and any(f == p or f.startswith(p.rstrip('/') + '/') for p in RUN_DATA)
    code = sorted({f for f in g('log', '--format=', '--name-only', 'origin/main..HEAD').stdout.split('\n') if f and not ours(f)})
    if code:
        alert(f'run data committed on this machine but not pushed: this machine also holds changes that are not on main yet ({", ".join(code[:3])})'); return 1
    r = g('push', 'origin', 'HEAD:main')
    if r.returncode:
        alert('run data committed on this machine but not pushed: ' + r.stderr[-300:]); return 1
    log('run data saved to main'); return 0


def save_after(what):
    """Work done outside a full run (a section button, one step, a catch-up, a run that stopped) goes to main as well
    (Saad, 15 Dec 2026): until now only the finals step saved, so it stayed on this laptop. Never stops the job."""
    if a.dry:
        return
    try:
        log(f'saving the data of {what}'); save_data()
    except Exception as e:  # noqa: BLE001
        alert(f'run data not saved to main after {what}: {e!r}')


# ---------------------------------------------------------------- dashboard sections
def _excel():
    """Commodity Prices (and the Bloomberg cells of every table): Saad's Excel saved as data/<market>/dmw-data-bloomberg.xlsx.
    A Monday edition reuses Friday's Excel for rows shut on Sunday (build.py). No Excel at all: ALERT, cells stay TK."""
    if os.path.exists(f'dmw/extracts/{M}/dmw-data-bloomberg.xlsx') or dt.date.fromisoformat(ED).weekday() == 0:
        return 0
    alert(f'Bloomberg Excel not in dmw/extracts/{M}/: Commodity Prices and the other Bloomberg cells stay TK'); return 0


_until = lambda m=25: (now() + dt.timedelta(minutes=m)).strftime('%H:%M')
SECTION_JOB = {
    'tasi': lambda: claude('read_tadawul', until=_until(), left=', '.join(p for p, f in TASI_PARTS.items() if not os.path.exists(f'{DATA}/{f}')) or 'all'),                        # 25-minute limit
    'intl': lambda: 0,                                                            # Yahoo rows: run.py --live in the build
    'regl': lambda: claude('read_regional', until=_until(10)),                     # MSM, BHBX, MASI pages; Yahoo rows in the build
    'comm': _excel,
    'rate': lambda: sh(PY, 'dmw/readers/fred_pull.py', M, '--upto', G),            # SOFR from FRED; SAIBOR from the Excel
    'xcal': lambda: claude('read_calendars', until=_until(15)),                    # one read fills both calendars
    'ecal': lambda: claude('read_calendars', until=_until(15)),
    'enews': lambda: news(),                                                       # news step (sweep, write, rank); fills both news tiles
    'cnews': lambda: news(),
    'res': lambda: news(),                                                         # the news step also saves results filings (step 4)
    'tbul': lambda: 0,                                                             # built from Tadawul Data in the build
    'gbul': lambda: claude('read_us_lede', until=_until(10)) or claude('asia', until=_until(10)),  # US lede (skipped Monday), then Asia
}


def run_section(key, make_decks=True, by='button'):
    """One dashboard button (Saad, 13 Dec 2026): read that section, rebuild the page, write the EN/AR decks and the
    Desktop copies the same way the 7:45 and 8:30 deck steps do (his Desktop edits kept). One job at a time."""
    if key not in SECTION_JOB:
        log(f'section {key}: not wired yet'); return 2
    r = None if a.dry else sections.running(WORK)
    if r and r['pid'] != os.getpid():                                      # the dashboard writes the lock with this pid
        log(f'section {key}: another job is running ({r["section"]}); not started'); return 3
    if not a.dry:
        sections.lock(WORK, key, os.getpid())
    t0 = now(); rc = 1; log(f'section {key} ({sections.NAME[key]}) started by {by}')
    try:
        rc = SECTION_JOB[key]() or 0
        rc = (decks(f'section {key}') if make_decks else build()) or rc
    finally:
        if not a.dry:
            if by == 'button':                                             # inside the 7:15 run the finals step saves it all
                save_after(f'section {key}')
            st = sections.load(WORK)
            st[key] = {'last': t0.strftime('%H:%M'), 'secs': int((now() - t0).total_seconds()), 'rc': rc, 'by': by}
            sections.save(WORK, st); sections.unlock(WORK)
    log(f'section {key} done ({"ok" if not rc else "with errors, see the log"})')
    return rc


# ---------------------------------------------------------------- the day
def main():
    log(f'run {ED} market {M} ({msg})')
    if not a.dry and not a.only and not a.section:
        sh('git', 'pull', '--ff-only', 'origin', 'main')
    if a.section:                                                        # a dashboard button (dmw/dashboard/server.py)
        return run_section(a.section)
    if a.only in ('decks_now', 'inbox', 'push', 'catchup', 'gaps', 'artifact', 'companies'):           # helpers the stage prompts call
        try:
            return {'decks_now': lambda: decks('refresh'), 'inbox': inbox, 'push': push, 'catchup': catchup, 'artifact': artifact, 'companies': company_list,
                    'gaps': lambda: sh(PY, 'dmw/ops/close_gaps.py', ED, ok=(0, 1))}[a.only]()
        finally:
            button = a.only == 'decks_now' and not a.dry and (sections.running(WORK) or {}).get('section') == 'build'
            if button or a.only in ('catchup', 'gaps'):                    # the live news step also calls decks_now: saved by finals
                save_after(a.only)
            if button:
                sections.unlock(WORK)                                      # the dashboard's "Build from saved reads" lock
    frm, _, nth = (a.frm or '').partition('#')                            # 'decks#2' = the second deck step: a restart goes back to that one
    results = results_day() if frm in ('news_live', 'finals') else False
    plan = timeline.steps(results)
    if frm and not (nth or '1').isdigit() or frm and sum(n == frm for _, _, n in plan) < int(nth or 1):
        alert(f'--from {a.frm} is no step of the run, nothing started; steps: ' + ', '.join(dict.fromkeys(n for _, _, n in plan if n not in timeline.SAAD)))
        return 2
    first = [k for k, (_, _, n) in enumerate(plan) if n == frm][int(nth or 1) - 1] if frm else 0
    i = 0
    while i < len(plan):
        start, end, step = plan[i]; at = i; i += 1
        if step in timeline.SAAD:
            continue
        if at < first or (a.only and step != a.only):
            continue
        k = sum(n == step for _, _, n in plan[:at + 1])
        STEP['now'], STEP['doing'] = step + (f'#{k}' if k > 1 else ''), ''
        wait_until(start)
        log(f'step {step} ({start}{"-" + end if end else ""})')
        if step in ('decks', 'news', 'asia') and not a.dry and not a.only:
            tadawul_again()
        if step == 'read':
            sh(PY, 'dmw/ops/close_gaps.py', ED, ok=(0, 1))                # past editions and market days: no gaps (B5, A1b)
            catchup()                                                    # missed market days first, oldest first
            run_section('tasi', make_decks=False, by='7:15 run')         # same job as the Tadawul Data button
            claude('read', until=deadline(start, end))
            sh(PY, 'dmw/readers/fred_pull.py', M, '--upto', G)              # SOFR: same job as the Interest Rates button; a failed pull alerts, rows stay TK
            build()
        elif step == 'decks':
            decks(start)
        elif step == 'news':
            calendar_again(end or start); news(); ask_consensus()
        elif step == 'asia':
            claude('asia'); build()
        elif step == 'decks_files':
            inbox(); results = results_day()
            if results:
                plan = timeline.steps(True); i = [n for _, _, n in plan].index('decks_files') + 1
                log('results found in the morning checks: results day, finish 10:45'); ask_consensus()
            decks('with Saad files')
        elif step == 'news_live':
            claude('news_live', until=deadline(start, end), results='yes' if results else 'no')
            rank()
            if not results and results_day():                              # a result came in by 10:15
                results = True; plan = timeline.steps(True)
                i = [n for _, _, n in plan].index('news_live') + 1
                log('result found by 10:15: results day, news checks to 10:30, finish 10:45')
                ask_consensus()
                claude('news_live', until=deadline(end, '10:30'), results='yes')
                rank()
        elif step == 'finals':
            if finals(results):
                alert('finals step had errors: check the log')
    if a.only and a.only != 'finals':                                      # one step on its own: finals() saves its own
        save_after(f'step {a.only}')
    log('run done')


if not a.dry and not a.only and not a.section:
    machine.keep_awake()                                # the laptop must not sleep mid-run (Mac caffeinate, Windows power request)
    heartbeat()
try:
    sys.exit(main() or 0)
except Exception as e:  # noqa: BLE001
    if os.environ.get('DMW_RESTARTED') or a.dry or a.only or a.section:               # A2b fixed action 4: one restart only
        alert(f'run stopped again at step {STEP["now"]}: {e!r}; no more restarts, other sections need you')
        if not a.section:                                  # a section saved its data before this
            save_after('the stopped run')
        raise
    log(f'run stopped at step {STEP["now"]}: {e!r}; restarting once from that step')
    os.environ['DMW_RESTARTED'] = '1'
    open(f'{WORK}/restarted', 'w', encoding='utf-8').write(now().isoformat())
    again = [PY, os.path.abspath(__file__), '--edition', ED, '--from', STEP['now']] + (['--no-wait'] if a.no_wait else [])
    if machine.IS_WIN:                                  # os.execv on Windows starts a child and does not quote the path
        BEAT['on'] = False                              # the restarted run writes the heartbeat from here on
        sys.exit(subprocess.run(again, cwd=REPO, env=machine.env()).returncode)
    os.execv(PY, again)
