"""Export every table of the history database to one .xlsx (one sheet per table) plus a
'counts' sheet: bullets per section per edition. Usage: python export_xlsx.py db.sqlite out.xlsx"""
import sqlite3, sys
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment

SECTIONS = ['TASI', 'Global', 'Economic', 'Corporate', 'Results', 'Event calendar', 'Economic calendar']


def main(dbp, outp):
    con = sqlite3.connect(dbp)
    wb = Workbook(); ws = wb.active; ws.title = 'counts'
    ws.append(['edition_date'] + SECTIONS + ['total'])
    for ed, in con.execute('SELECT edition_date FROM editions ORDER BY 1'):
        row = [con.execute('SELECT count(*) FROM items WHERE edition_date=? AND section=?', (ed, s)).fetchone()[0] for s in SECTIONS]
        ws.append([ed] + row + [sum(row)])
    tables = [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
    for t in tables:
        cur = con.execute(f'SELECT * FROM {t}')
        sh = wb.create_sheet(t[:31])
        sh.append([d[0] for d in cur.description])
        for r in cur:
            sh.append(list(r))
    for sh in wb.worksheets:
        for c in sh[1]:
            c.font = Font(bold=True)
        sh.freeze_panes = 'A2'
        for col in sh.columns:
            letter = col[0].column_letter
            w = max(len(str(c.value or '')) for c in col[:200])
            sh.column_dimensions[letter].width = min(max(10, w + 2), 80)
    wb.save(outp)


if __name__ == '__main__':
    main(*sys.argv[1:3])
