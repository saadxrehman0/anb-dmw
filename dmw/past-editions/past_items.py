"""B5 repeat test input: every news item of the past editions, optionally for one company code, newest first.
The run (Claude) reads this list and judges whether a candidate is the same event; a match goes to Left out, "ran on dd/mm".
dmw/news/history_check.py reads the same list and tests every item again in code.
Sources, the published final winning for a date found in both (what the team sent out is what ran):
  1. dmw/history/dmw_history.sqlite up to its last edition, 10 Dec 2026 (the one copy of those, Saad 15 Dec 2026);
  2. dmw/past-editions/editions/<edition>.csv after that (the team's finals, add_final.py);
  3. runs/<edition>/edition.csv on the dmw-runs branch (written by every live run's push step, K3.4).
Usage: python3 dmw/past-editions/past_items.py [<company code>]      no code: the last 10 editions; a code: every edition"""
import csv, glob, io, os, sqlite3, subprocess, sys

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


def db_editions():
    """{edition date: [item rows]} of the history database, in the columns of the edition files."""
    con = sqlite3.connect(f"file:{os.path.join(REPO, 'dmw', 'history', 'dmw_history.sqlite')}?mode=ro", uri=True); con.row_factory = sqlite3.Row
    eds = {}
    for r in con.execute("select edition_date, section, position, company_code, type, source, text_en, text_ar from items where text_en is not null and "
                         "section in ('Economic','Corporate','Results') order by edition_date, case section when 'Economic' then 1 when 'Corporate' then 2 else 3 end, position"):
        eds.setdefault(r['edition_date'], []).append({k: str(r[k]) if r[k] is not None else '' for k in r.keys() if k != 'edition_date'})
    con.close()
    return eds


def editions():
    """{edition date: [item rows]}, the published final winning."""
    eds = {**run_editions(), **db_editions()}
    for p in glob.glob(os.path.join(REPO, 'dmw', 'past-editions', 'editions', '*.csv')):
        with open(p, encoding='utf-8') as fh:
            eds[os.path.basename(p)[:-4]] = list(csv.DictReader(fh))
    return eds


if __name__ == '__main__':
    code = sys.argv[1].upper() if len(sys.argv) > 1 else None
    eds = editions()
    for ed in sorted(eds, reverse=True)[:None if code else 10]:
        for r in eds[ed]:
            if code and (r['company_code'] or '').upper() != code:
                continue
            print(f"ran on {ed[8:10]}/{ed[5:7]} | {r['section']} {r['position']} | {r['company_code'] or '-'} | {r['text_en']}")
