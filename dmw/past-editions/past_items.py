"""B5 repeat test input: every news item of the past editions, optionally for one company code, newest first.
The run (Claude) reads this list and judges whether a candidate is the same event; a match goes to Left out, "ran on dd/mm".
dmw/news/history_check.py reads the same list and tests every item again in code.
Sources, the published final winning for a date found in both (what the team sent out is what ran):
  1. dmw/past-editions/editions/<edition>.csv in this repo (the team's finals: history DB seed, then add_final.py);
  2. runs/<edition>/edition.csv on the dmw-runs branch (written by every live run's push step, K3.4).
Usage: python3 dmw/past-editions/past_items.py [<company code>]"""
import csv, glob, io, os, subprocess, sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))


def run_editions():
    """{edition date: [item rows]} as the run itself made them (dmw-runs)."""
    git = lambda *a: subprocess.run(['git', *a], cwd=REPO, capture_output=True, text=True, encoding='utf-8', errors='replace').stdout
    eds = {}
    git('fetch', '-q', 'origin', 'dmw-runs')
    for p in git('ls-tree', '-r', '--name-only', 'origin/dmw-runs', 'runs/').splitlines():
        if p.endswith('/edition.csv'):
            eds[p.split('/')[1]] = list(csv.DictReader(io.StringIO(git('show', f'origin/dmw-runs:{p}'))))
    return eds


def editions():
    """{edition date: [item rows]}, the published final winning."""
    eds = run_editions()
    for p in glob.glob(os.path.join(REPO, 'dmw', 'past-editions', 'editions', '*.csv')):
        with open(p, encoding='utf-8') as fh:
            eds[os.path.basename(p)[:-4]] = list(csv.DictReader(fh))
    return eds


if __name__ == '__main__':
    code = sys.argv[1].upper() if len(sys.argv) > 1 else None
    eds = editions()
    for ed in sorted(eds, reverse=True):
        for r in eds[ed]:
            if code and (r['company_code'] or '').upper() != code:
                continue
            print(f"ran on {ed[8:10]}/{ed[5:7]} | {r['section']} {r['position']} | {r['company_code'] or '-'} | {r['text_en']}")
