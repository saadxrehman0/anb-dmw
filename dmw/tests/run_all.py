"""All DMW tests, one pass/fail result. Works the same on macOS, Windows and Linux.
Usage: python3 dmw/tests/run_all.py [test dir] [--quick]     (--quick: the unit steps and one whole run, about 2 minutes)
Nothing reaches GitHub, the real Desktop or ~/dmw-work (see run_fictional.py). The whole set takes about 12 minutes."""
import os, subprocess, sys, tempfile

PY = sys.executable
args = [x for x in sys.argv[1:] if x != '--quick']; QUICK = '--quick' in sys.argv
REPO = subprocess.run(['git', 'rev-parse', '--show-toplevel'], capture_output=True, text=True, encoding='utf-8').stdout.strip()
os.chdir(REPO)
T = os.path.abspath(args[0] if args else os.path.join(tempfile.gettempdir(), 'dmw-tests')).replace('\\', '/')
os.makedirs(T, exist_ok=True)
ENV = dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8')
fail = []


def result(ok, name, log):
    print(f'PASS {name}' if ok else f'FAIL {name} (log: {log})', flush=True)
    if not ok:
        fail.append(name)
        print('  ---- last lines of the log ----'); print('\n'.join('  ' + l for l in text(log).splitlines()[-25:]), flush=True)


def step(name, *cmd):
    log = f'{T}/{name}.log'
    with open(log, 'w', encoding='utf-8') as f:
        rc = subprocess.run([PY, *cmd], stdout=f, stderr=subprocess.STDOUT, env=ENV).returncode
    result(rc == 0, name, log)


def text(p):
    return open(p, encoding='utf-8', errors='replace').read() if os.path.exists(p) else ''


def run(label, scen, sub, edition=None, env=None):
    """One whole fictional run. Returns (its printed summary, the run's own output, the test folder)."""
    log = f'{T}/run-{label}.log'
    with open(log, 'w', encoding='utf-8') as f:
        subprocess.run([PY, 'dmw/tests/run_fictional.py', scen, f'{T}/{sub}'] + ([edition] if edition else []),
                       stdout=f, stderr=subprocess.STDOUT, env=dict(ENV, **(env or {})))
    out = text(f'{T}/{sub}/{scen}/run.out')
    if 'Traceback' in out:                                         # the crash itself, into the log that is shown on a failure
        with open(log, 'a', encoding='utf-8') as f:
            f.write('---- crash in the run ----\n' + out[out.index('Traceback') - 600:][:3000] + '\n')
    return text(log), out, f'{T}/{sub}/{scen}'


def has(s, line):
    return line in s.splitlines()


def clean_run(summary, out):
    """Run ended with exit 0, nothing crashed, the build did not fail, and the clone is left clean."""
    return (has(summary, 'exit 0') and 'Traceback' not in out and 'run.py failed' not in out and 'build failed' not in out
            and has(summary, '  uncommitted: 0'))


step('keep_edits', 'dmw/tests/test_keep_edits.py')
step('ar_text', 'dmw/tests/test_ar_text.py')
step('names', 'dmw/lib/names.py')
step('calendars', 'dmw/tests/test_calendars.py')
step('calendar check', 'dmw/tests/test_calendar_check.py')
step('approved sources', 'dmw/tests/test_approved_sources.py')
step('company list', 'dmw/tests/test_company_list.py')
step('safety net', 'dmw/tests/test_safety_net.py')
step('right day', 'dmw/tests/test_right_day.py')
step('type check', 'dmw/tests/test_type_check.py')
step('whatsapp_rows', 'dmw/tests/test_whatsapp_rows.py')
step('catch_up', 'dmw/tests/test_catch_up.py')
step('reuters_clause', 'dmw/tests/test_reuters_clause.py')
step('global_reason', 'dmw/tests/test_global_reason.py')
step('machine', 'dmw/tests/test_machine.py')
step('fmt', 'dmw/lib/fmt.py')
step('tasi_bullet', 'dmw/lib/tasi_bullet.py')
step('deck_faults', 'dmw/tests/test_deck_faults.py')
step('history', 'dmw/tests/test_history.py')
step('argaam_feeds', 'dmw/tests/test_argaam_feeds.py')
step('sectors', 'dmw/lib/sectors.py')
step('msci', 'dmw/tests/test_msci.py')
step('energy_settlement', 'dmw/tests/test_energy_settlement.py')
step('stopped_charts', 'dmw/tests/test_stopped_charts.py')
step('missing_day_bar', 'dmw/tests/test_missing_day_bar.py')
step('lebanon', 'dmw/tests/test_lebanon.py')
step('first_out', 'dmw/tests/test_first_out.py')
step('figure_check', 'dmw/tests/test_figure_check.py')
step('draft_lists', 'dmw/tests/test_draft_lists.py')
step('runs_tree', 'dmw/tests/test_runs_tree.py')
step('data_habits', 'dmw/tests/test_data_habits.py')
step('history_clean', 'dmw/tests/test_history_clean.py', T)
step('save_after', 'dmw/tests/test_save_after.py')
for s in (['noresults'] if QUICK else ['noresults', 'results', 'morning', 'sitedown', 'inbox']):
    summary, out, _ = run(s, s, 'e2e')
    ok = (clean_run(summary, out) and any(l.startswith('  Run data ') for l in summary.splitlines())    # run data on main
          and has(summary, '  branch: main'))
    result(ok, f'run {s}', f'{T}/run-{s}.log')
    # --no-wait, started at 10:30 (DMW_NOW): timed steps get their usual length from now, not a clock time already past.
    want = ['stage read: model claude-opus-5-5, effort medium, until 10:50', 'stage news_live: model claude-opus-5-5, effort medium, until ' + ('11:00' if s == 'morning' else '10:45')]   # results known by 10:00: live news runs 30 min
    result(all(w in out for w in want), f'run {s}: time limits with --no-wait', f'{T}/run-{s}.log')
    if s in ('results', 'morning'):                                # the made-up filing must really switch the run to a results day
        line = {'results': 'result found by 10:15: results day', 'morning': 'results found in the morning checks: results day'}[s]
        result(line in out, f'run {s}: results day', f'{T}/run-{s}.log')
# Results day in depth: made-up filings through results.py and insert_results.py, on the decks the first run made.
_d = f'{T}/e2e/noresults/home/dmw-work/2026-12-13/decks'
step('results_table', 'dmw/tests/results_fictional.py', f'{_d}/en.pptx', f'{_d}/ar.pptx', f'{T}/results-table')
if not QUICK:
    # The prompt sent to claude on stdin (the Windows .cmd launcher path), same run.
    summary, out, _ = run('stdin', 'noresults', 'e2e-stdin', env={'DMW_CLAUDE_STDIN': '1'})
    result(clean_run(summary, out) and 'EN - 20261213.pptx' in summary, 'run stdin (prompt on stdin)', f'{T}/run-stdin.log')
    # A Monday edition with no saved reads at all (every page failed, K6): the decks still go out, gaps TK, nothing crashes.
    summary, out, _ = run('noread', 'noresults', 'e2e-noread', '2026-12-14')
    result(clean_run(summary, out) and 'EN - 20261214.pptx' in summary and 'AR - 20261214.pptx' in summary,
           'run noread (Monday, nothing read)', f'{T}/run-noread.log')
    # Two missed market days (13 and 14 Dec, no run): the Wednesday edition catches both up, oldest first, before its own read.
    summary, out, G = run('gap', 'noresults', 'e2e-gap', '2026-12-16')
    show = lambda f: subprocess.run(['git', '-C', f'{G}/origin.git', 'show', f'main:{f}'], capture_output=True, text=True, encoding='utf-8').stdout
    ok = (clean_run(summary, out) and any(l.startswith('2026-12-13,') for l in show('dmw/data/market/TASI.csv').splitlines())
          and any(l.startswith('2026-12-14,') for l in show('dmw/data/market/Banks.csv').splitlines()) and 'EN - 20261216.pptx' in summary)
    result(ok, 'run gap (two missed days caught up)', f'{T}/run-gap.log')
print('FAILED: ' + ', '.join(fail) if fail else 'ALL PASS')
sys.exit(1 if fail else 0)
