"""Read the team's daily Bloomberg sheet (forward P/E, sector P/E, SAIBOR) and file it (Atif, 21 and 23 Dec 2026: the team sends it each day).
Usage: python dmw/readers/team_pe_sheet.py <market date YYYY-MM-DD> <xlsx>
Columns are found by Bloomberg ticker in the header rows, never by position. The row must be dated the market date (dd-mm-yy).
Writes dmw/data/pe/Market PE.csv, dmw/data/pe/Sector PE.csv (a new date only, never over a filled one) and SAIBOR in KSA rates
(market_csv.correct, logged). build.py takes the P/E cells from those files."""
import csv, datetime as dt, os, re, sys
import openpyxl
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import market_csv                                                            # noqa: E402

MARKET = {'MXWO': 'MSCI World', 'MXEF': 'MSCI EM', 'SPX': 'S&P 500', 'CCMP': 'Nasdaq', 'UKX': 'FTSE 100', 'SXXP': 'STOXX 600', 'DAX': 'DAX',
          'NKY': 'Nikkei 225', 'SHCOMP': 'Shanghai', 'HSI': 'Hang Seng', 'SASEIDX': 'TASI', 'DFMGI': 'DFM', 'ADSMI': 'ADX', 'KWSEPM': 'KSE',
          'DSM': 'QE', 'MSM30': 'MSM', 'BHSEASI': 'BHBX', 'EGX100EW': 'EGX', 'BLOM': 'BSX', 'MOSENEW': 'MASI'}
SECTOR = {'SASETCGI': 'Capital Goods', 'SASETCPI': 'Commercial and Prof Svc', 'SASETTNI': 'Transportation', 'SASETDAI': 'Consumer Durables and Apparel',
          'SASETCSI': 'Consumer Services', 'SASETMDI': 'Media and Entertainment', 'SASETRLI': 'Cons Disc Dist and Retail',
          'SASETFSI': 'Cons Staples Dist and Retail', 'SASETFBI': 'Food and Beverages', 'SASETPBI': 'Pharma Biotech and Life Sci', 'SASETBNI': 'Banks',
          'SASETDFI': 'Financial Services', 'SASETISI': 'Insurance', 'SASETTSI': 'Telecom Services', 'SASETUTI': 'Utilities', 'SASETRTI': 'REITs',
          'SASETRMI': 'Real Estate Mgmt and Dev', 'SASESER': 'Software and Services', 'SASETENI': 'Energy',
          'SASETHEI': 'Health Care Equip and Svc', 'SASETMTI': 'Materials', 'SASETHPI': 'Household and Personal Products'}
SAIBOR = {'SAIB3M': 'SAIBOR 3M', 'SAIB6M': 'SAIBOR 6M'}


def day(x):
    if isinstance(x, dt.datetime): return x.date()
    m = re.fullmatch(r'(\d\d)-(\d\d)-(\d\d)', str(x or '').strip())
    return dt.date(2000 + int(m[3]), int(m[2]), int(m[1])) if m else None


def read(path, md):
    """{ticker: value or None} of the rows dated md; every ticker the sheet lists is a key. Unknown tickers stop the read."""
    rows = [list(r) for w in openpyxl.load_workbook(path, data_only=True) for r in w.iter_rows(values_only=True)]
    out, head = {}, None
    for r in rows:
        k = next((i for i, x in enumerate(r) if x == 'Date'), None)
        if k is not None:
            head = {i: str(x).split()[0] for i, x in enumerate(r) if i > k and re.search(r'\bIndex\b', str(x or ''))}; col = k; continue
        if head and day(r[col] if col < len(r) else None) == md:
            for i, t in head.items():
                if t not in {**MARKET, **SECTOR, **SAIBOR}: sys.exit(f'ALERT team sheet: unknown ticker {t}, nothing filed')
                v = r[i]; out[t] = float(v) if isinstance(v, (int, float)) and v > 0 else None
    return out


def file_pe(path, md, got, names, src):
    rows = list(csv.reader(open(path, encoding='utf-8'))); hdr = rows[0]
    if any(r[0] == str(md) for r in rows[1:]): print(f'{path} already holds {md}: kept'); return
    row = {'Date': str(md), 'Basis': rows[-1][hdr.index('Basis')], 'Source': src}
    row.update({c: f'{got[t]:.4f}' for t, c in names.items() if got.get(t) is not None})
    row['Source'] += '; n.a.: ' + (', '.join(c for t, c in names.items() if t in got and got[t] is None) or 'none')
    row['Source'] += '; not on the sheet: ' + (', '.join(c for t, c in names.items() if t not in got) or 'none')
    body = sorted(rows[1:] + [[row.get(c, '') for c in hdr]])
    with open(path, 'w', encoding='utf-8', newline='') as f: csv.writer(f, lineterminator='\n').writerows([hdr] + body)
    print(f'{path} {md}: {len([1 for t in names if got.get(t) is not None])} values')


if __name__ == '__main__':
    md = dt.date.fromisoformat(sys.argv[1]); got = read(sys.argv[2], md); src = f"Bloomberg sheet from the team ({os.path.basename(sys.argv[2])})"
    if not got: sys.exit(f'ALERT team sheet: no row dated {md}, nothing filed')
    file_pe('dmw/data/pe/Market PE.csv', md, got, MARKET, src); file_pe('dmw/data/pe/Sector PE.csv', md, got, SECTOR, src)
    hdr, body = market_csv.load('KSA rates'); have = next((r for r in body if r[0] == str(md)), None)
    for t, c in SAIBOR.items():
        if got.get(t) is None or (have and have[hdr.index(c)]): print(f'{c}: not on the sheet or already filled'); continue
        market_csv.correct('KSA rates', str(md), c, repr(got[t]), src, 'Bloomberg value from the sheet the team sends; replaces a blank')
