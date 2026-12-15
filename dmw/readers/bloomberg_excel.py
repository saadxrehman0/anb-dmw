"""Read Saad's Bloomberg Excel (his Terminal export, TREE A2.4) into a JSON extract for the global CSVs.

Usage (from the repo root):
    python dmw/readers/bloomberg_excel.py <xlsx> <close date YYYY-MM-DD> [--out x.json]
    e.g. python dmw/readers/bloomberg_excel.py dmw/extracts/2026-12-09/dmw-data-bloomberg.xlsx 2026-12-09
Default out: dmw/extracts/<close date>/bloomberg-extract.json

Layout: the 9 Dec 2026 file (one sheet, slide 3 tables at fixed cells). Before reading a value the reader checks
every label it relies on (table titles, column headers, row names). IF any label differs: it stops (exit 2) and
names the cell, so a changed export is never read by guess (Saad, 10 Dec 2026).

Rows read: only the rows SOURCES.csv gives to the Bloomberg Excel (MSCI World, MSCI EM, Lebanon (BSX), every
commodity, SAIBOR 3M and 6M, FX). Each row gets close, the Excel's own change and the previous close implied by
it (close / (1 + %) for prices, close - bps / 100 for rates), so the append step can test it against the CSV.
Sector P/E and the TASI P/E stay with build.py (no CSV column holds them). Writes JSON only; never touches a CSV.
"""
import sys, json, argparse, os
import openpyxl
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import bbg_sheet, readings

# label cell -> exact text the 9 Dec 2026 layout carries there
LABELS = {
    'J34': 'Forward P/E (x)', 'G35': 'Saudi (TASI)',
    'A33': 'International Markets', 'G33': 'Regional Markets', 'B34': 'Last Close', 'C34': '%∆', 'H34': 'Last Close', 'I34': '%∆',
    'A46': 'Commodity Price', 'G46': 'Interest Rates', 'B47': 'Last Close', 'C47': '%∆', 'H47': 'Last Close', 'I47': 'DoD ∆',
    'G53': 'Currency (Per USD)', 'H54': 'Last Close', 'I54': '%∆',
}
# (label cell, row name, csv file, csv column, kind) ; value in the next column, change one further
ROWS = [
    ('A35', 'MSCI (World)', 'Global indices', 'MSCI World', 'pct'),
    ('A36', 'MSCI (EM)', 'Global indices', 'MSCI EM', 'pct'),
    # A37-A44: read as a cross-check only. SOURCES.csv gives these rows to Yahoo; append_global.py writes Yahoo's
    # close when the Excel's close for the same day matches it (Saad, 10 Dec 2026 09:10 PKT: where Yahoo and the
    # Excel match or are super close, use Yahoo).
    ('A37', 'US (S&P500)', 'Global indices', 'S&P 500', 'pct'),
    ('A38', 'Nasdaq (CCMP Index)', 'Global indices', 'Nasdaq', 'pct'),
    ('A39', 'UK (FTSE 100)', 'Global indices', 'FTSE 100', 'pct'),
    ('A40', 'EURO (STOXX 600)', 'Global indices', 'STOXX 600', 'pct'),
    ('A41', 'GER (DAX)', 'Global indices', 'DAX', 'pct'),
    ('A42', 'JAP (NIKKEI 225)', 'Global indices', 'Nikkei 225', 'pct'),
    ('A43', 'CHN (SHCOMP)', 'Global indices', 'Shanghai Comp', 'pct'),
    ('A44', 'Hong Kong (HSI)', 'Global indices', 'Hang Seng', 'pct'),
    ('G43', 'Lebanon (BSX)', 'Regional indices', 'BSX', 'pct'),
    ('A48', 'WTI (USD/bbl)', 'Commodities', 'WTI', 'pct'),
    ('A49', 'Brent (USD/bbl)', 'Commodities', 'Brent', 'pct'),
    ('A50', 'US Natural Gas (USD/mmbtu)', 'Commodities', 'Nat Gas', 'pct'),
    ('A51', 'Gold (USD/oz)', 'Commodities', 'Gold', 'pct'),
    ('A52', 'Silver (USD/oz)', 'Commodities', 'Silver', 'pct'),
    ('A53', 'Naphtha (USD/ton)', 'Commodities', 'Naphtha', 'pct'),
    ('A54', 'Ethylene (USD/ton)', 'Commodities', 'Ethylene', 'pct'),
    ('A55', 'Urea (USD/ton)', 'Commodities', 'Urea', 'pct'),
    ('A56', 'Sugar (USD/ton)', 'Commodities', 'Sugar', 'pct'),
    ('A57', 'Wheat (USD/ton)', 'Commodities', 'Wheat', 'pct'),
    ('A58', 'Cotton (USD/lb)', 'Commodities', 'Cotton', 'pct'),
    ('A59', 'Aluminum (USD/ton)', 'Commodities', 'Aluminium', 'pct'),
    ('G48', 'KSA SAIBOR 3M', 'KSA rates', 'SAIBOR 3M', 'bps'),
    ('G49', 'KSA SAIBOR 6M', 'KSA rates', 'SAIBOR 6M', 'bps'),
    ('G55', 'SAR', 'FX', 'USDSAR', 'pct'),
    ('G56', 'GBP', 'FX', 'USDGBP', 'pct'),
    ('G57', 'EUR', 'FX', 'USDEUR', 'pct'),
    ('G58', 'JPY', 'FX', 'USDJPY', 'pct'),
    ('G59', 'CHF', 'FX', 'USDCHF', 'pct'),
    ('G60', 'CNY', 'FX', 'USDCNY', 'pct'),
]


def shift(cell, n):
    col, row = cell[0], cell[1:]
    return chr(ord(col) + n) + row


def check_layout(ws):
    """Return a list of (cell, expected, found) for every label that differs. Empty = layout as on 9 Dec 2026."""
    bad = []
    for cell, want in list(LABELS.items()) + [(c, n) for c, n, *_ in ROWS]:
        got = ws[cell].value
        if str(got).strip() != want:
            bad.append((cell, want, got))
    return bad


def read(path, date, market=None):
    ws = bbg_sheet.locate(path, check_layout)          # one-sheet export or the team's full workbook (13 Dec 2026)
    if isinstance(ws, list):
        first = openpyxl.load_workbook(path, data_only=True).active
        for cell, want, got in check_layout(first):
            print(f'LAYOUT CHANGED: {cell} expected {want!r}, found {got!r}', file=sys.stderr)
        for t in ws:
            print(f'LAYOUT CHANGED: sheet {t[0]} title at {t[1]}: {t[2]} labels differ', file=sys.stderr)
        sys.exit(2)
    print(f'layout found on sheet {ws.title!r} (A33 -> {ws.where("A33")})', file=sys.stderr)
    out = {'source': f"Saad's Bloomberg Excel {os.path.basename(path)}", 'date': date, 'rows': {}}
    for cell, name, f, col, kind in ROWS:
        close, chg = ws[shift(cell, 1)].value, ws[shift(cell, 2)].value
        rec = {'csv': f, 'column': col, 'excel_row': name, 'cell': ws.where(shift(cell, 1)), 'date': date}
        if not isinstance(close, (int, float)) or not isinstance(chg, (int, float)):
            rec['status'] = f'TK: not a number ({close!r}, {chg!r})'
        else:
            prev = close / (1 + chg) if kind == 'pct' else close - chg / 100
            rec.update(close=close, change=chg, change_kind=kind, prev=prev, status='OK')
        out['rows'][f'{f}|{col}'] = rec
    # TASI forward P/E (J35, Saudi (TASI) row) = the CSV's "TASI Fwd P/E 2Y": every final since mid-Nov 2026 printed
    # the 2Y column (Saad, 10 Dec 2026 9:27 PM PKT). It is a level with no change column, so no previous-close test;
    # its date is the Tadawul market date (the Excel's TASI row is the last Tadawul session).
    pe = ws['J35'].value
    rec = {'csv': 'TASI valuation', 'column': 'TASI Fwd P/E 2Y', 'excel_row': 'Saudi (TASI) Forward P/E', 'cell': ws.where('J35'),
           'date': market or date, 'change_kind': 'level'}
    rec.update(close=pe, prev=None, status='OK') if isinstance(pe, (int, float)) else rec.update(status=f'TK: not a number ({pe!r})')
    out['rows']['TASI valuation|TASI Fwd P/E 2Y'] = rec
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('xlsx'); ap.add_argument('date'); ap.add_argument('--out'); ap.add_argument('--market')
    a = ap.parse_args()
    out = read(a.xlsx, a.date, a.market)
    path = a.out or f'dmw/extracts/{a.date}/bloomberg-extract.json'
    path, state = readings.save(path, json.dumps(out, indent=1, ensure_ascii=False), against='latest')
    if state == 'differs':
        print(f'ALERT the Bloomberg Excel has other figures than the one read before: the new read is saved as {os.path.basename(path)} and used; the first is kept')
    ok = sum(r['status'] == 'OK' for r in out['rows'].values())
    print(f'layout OK; {ok} of {len(out["rows"])} rows read -> {path}')


if __name__ == '__main__':
    main()
