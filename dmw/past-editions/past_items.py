"""B5 repeat test input: every news item in the run's own archive of past editions, optionally for one company
code, newest first. The run (Claude) reads this list and judges whether a candidate is the same event; a match goes
to Left out, "ran on dd/mm".
Sources, the run's own copy winning for a date found in both (audit B-06, 13 Dec 2026):
  1. runs/<edition>/edition.csv on the dmw-runs branch (written by every live run's push step, K3.4);
  2. dmw/past-editions/editions/<edition>.csv in this repo (seeded from the history DB finals).
Usage: python3 dmw/past-editions/past_items.py [<company code>]"""
import csv, glob, io, os, subprocess, sys

code = sys.argv[1].upper() if len(sys.argv) > 1 else None
eds = {os.path.basename(p)[:-4]: (lambda p=p: open(p, encoding='utf-8').read()) for p in glob.glob('dmw/past-editions/editions/*.csv')}
subprocess.run(['git', 'fetch', '-q', 'origin', 'dmw-runs'], capture_output=True)
ls = subprocess.run(['git', 'ls-tree', '-r', '--name-only', 'origin/dmw-runs', 'runs/'], capture_output=True, text=True, encoding='utf-8', errors='replace')
for p in ls.stdout.split():
    if p.endswith('/edition.csv'):
        eds[p.split('/')[1]] = (lambda p=p: subprocess.run(['git', 'show', f'origin/dmw-runs:{p}'], capture_output=True,
                                                           text=True, encoding='utf-8').stdout)
for ed in sorted(eds, reverse=True):
    for r in csv.DictReader(io.StringIO(eds[ed]())):
        if code and (r['company_code'] or '').upper() != code:
            continue
        print(f"ran on {ed[8:10]}/{ed[5:7]} | {r['section']} {r['position']} | {r['company_code'] or '-'} | {r['text_en']}")
