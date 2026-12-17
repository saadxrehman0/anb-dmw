"""One sweep for a DMW edition, EN and AR, slides 1-3, from the repo only. One set of scripts for every edition,
dates as arguments (Saad, 10 Dec 2026 6:44 PM PKT). Dates: dmw/lib/edition.py. Same steps on a Mac and on Windows.
Inputs: dmw/extracts/<market date>/ (saved source reads), dmw/data/ (CSVs, companies), dmw/templates/.
Output: <out>/index.html (EN + AR); fill logs in <out>/.
Global rows (Saad, 10 Dec 2026 9:13 PM PKT): the Bloomberg Excel, if saved as dmw/extracts/<market date>/dmw-data-bloomberg.xlsx,
is read by dmw/readers/bloomberg_excel.py (stops if its layout changed), then dmw/build/append_global.py adds the global
CSV rows from the saved extracts (fills blanks only, never overwrites). --live (a run machine only; the cloud can't
reach Yahoo) first runs dmw/readers/yahoo_pull.py (yfinance) for the global date.
A failed step stops the sweep with that step's exit code; a failed yfinance pull alerts and the sweep goes on.
Usage: python3 dmw/build/run.py <edition date YYYY-MM-DD> <market date YYYY-MM-DD> <out dir> [--live]
  e.g. python3 dmw/build/run.py 2026-12-13 2026-12-10 out/dmw-1213"""
import os, subprocess, sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'dmw', 'lib'))
import edition, machine                                                    # noqa: E402

machine.utf8_console()
if len(sys.argv) not in (4, 5):
    sys.exit(__doc__)
ED, M, OUT = sys.argv[1:4]
LIVE = sys.argv[4] if len(sys.argv) == 5 else ''
if LIVE not in ('', '--live'):
    print(f'unknown option {LIVE} (only --live)'); sys.exit(2)
os.chdir(REPO)
OUT = os.path.abspath(OUT) if not os.path.isabs(OUT) else OUT
os.makedirs(f'{OUT}/charts', exist_ok=True)
G = str(edition.dates(ED, M)['glob'])
D = f'dmw/extracts/{M}'
os.makedirs(D, exist_ok=True)


def step(label, *args, must=True):
    print(label, flush=True)
    rc = subprocess.run([machine.PY, *args], env=machine.env()).returncode
    if rc and must:
        sys.exit(rc)
    return rc


step('1/6 append market date rows (never overwrites)', 'dmw/build/append.py', M)
if LIVE:
    if step(f'1a yfinance pull, global date {G}', 'dmw/readers/yahoo_pull.py', G, '--out', f'{D}/yahoo-extract.json', must=False):
        print('ALERT yfinance pull failed, Yahoo rows skipped (TREE R3.3): rows stay as the CSV has them', flush=True)
    if M > G:                                                              # ISO dates compare as text
        if step(f'1a yfinance pull, market date {M} (Sunday Gulf closes)', 'dmw/readers/yahoo_pull.py', M, '--out',
                f'{D}/yahoo-extract-market.json', must=False):
            print('ALERT yfinance market-date pull failed: Gulf rows stay as the CSV has them', flush=True)
    if step(f'1a free commodity closes, global date {G} (cnyes, CNBC, Polymerupdate)', 'dmw/readers/commod_free.py', G,
            '--out', f'{D}/commod-free-extract.json', must=False):
        print('ALERT free commodity pull failed: Aluminium, Gold, Silver, Ethylene, Urea wait for the Bloomberg Excel', flush=True)
if os.path.isfile(f'{D}/dmw-data-bloomberg.xlsx'):
    step(f'1b Bloomberg Excel, global date {G}', 'dmw/readers/bloomberg_excel.py', f'{D}/dmw-data-bloomberg.xlsx', G,
         '--market', M, '--out', f'{D}/bloomberg-extract.json')
step('1c append global rows (fills blanks only)', 'dmw/build/append_global.py', M, G)
step("1d archive CSV of the day's reads", 'dmw/build/archive.py', M)
step('2/6 EN charts', 'dmw/build/charts.py', M, f'{OUT}/charts')
step('3/6 AR charts', 'dmw/build/charts.py', M, f'{OUT}/charts', 'ar')
step('4/6 EN build', 'dmw/build/build.py', 'dmw/templates/dmw-en-template.html', OUT, f'{OUT}/charts', ED, M)
step('5/6 AR build', 'dmw/build/build_ar.py', f'{OUT}/index.html', f'{OUT}/index.html', f'{OUT}/charts', ED, M)
step('6/6 tie-out', 'dmw/build/check_slots.py', f'{OUT}/index.html', M, ED)
