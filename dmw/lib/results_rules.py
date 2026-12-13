"""Which saved results filings count (TREE I1), shared by dmw/news/results.py and the run's results-day test
(dmw/ops/dmw_run.py), so both apply the same rule (audit B-09, B-10, 13 Dec 2026).
I1: Main Market companies only; Nomu, REIT and fund results are out. A Main Market company is a code in
dmw/data/companies.csv with Market Type "Main"; REITs are its "REITs" sector; funds are not in the file."""
import csv, glob, json, os


def companies(repo='.'):
    return {r['Code']: r for r in csv.DictReader(open(os.path.join(repo, 'dmw/data/companies.csv'), encoding='utf-8'))}


def out_reason(r, co):
    """None when the filing counts, else why it is left out (I1)."""
    c = co.get(str(r.get('code', '')).strip())
    if r.get('market') != 'Main' or c is None or c['Market Type'] != 'Main':
        return 'not a Main Market company: Nomu or fund (I1)'
    if c['Sector Name - English'].strip().lower() == 'reits':
        return 'REIT (I1)'
    return None


def counting(data_dir, cut, repo='.'):
    """Filings that count and were filed by `cut` ("YYYY-MM-DD HH:MM" PKT)."""
    co = companies(repo)
    rows = [r for f in sorted(glob.glob(os.path.join(data_dir, 'results-*.json'))) for r in json.load(open(f, encoding='utf-8'))['rows']]
    return [r for r in rows if out_reason(r, co) is None and r.get('filed', '') <= cut]
