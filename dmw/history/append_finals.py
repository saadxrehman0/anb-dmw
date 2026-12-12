"""Append new finals to the history database without touching what is already there.

import_finals.py rebuilds the whole database and renumbers items, which would break the hand labels
(item_types, item_flags, ... are keyed on item_id). This script imports the new editions into a
temporary database with the same reader, then copies their rows in under new ids.
Editions already in the database are refused. Hand labels are not added for the new editions.

Usage: python append_finals.py <folder_with_YYYYMMDD_subfolders> <dmw_history.sqlite>
"""
import os, sqlite3, sys, tempfile
import import_finals

# table -> (own id column or None, {column: table whose new ids it uses})
TABLES = {'editions': (None, {}), 'items': ('item_id', {}), 'figures': ('figure_id', {'item_id': 'items'}),
          'market_daily': (None, {}), 'market_data': (None, {}), 'calendar': ('cal_id', {'item_id': 'items'}),
          'date_mismatches': (None, {}), 'import_issues': (None, {}), 'printed_labels': (None, {})}


def main(src, db):
    with tempfile.TemporaryDirectory() as td:
        tmp = os.path.join(td, 'new.sqlite')
        import_finals.main(src, tmp)
        new = sqlite3.connect(tmp); con = sqlite3.connect(db)
        eds = [r[0] for r in new.execute('SELECT edition_date FROM editions ORDER BY 1')]
        old = {r[0] for r in con.execute('SELECT edition_date FROM editions')}
        if not eds or old & set(eds):
            sys.exit(f'nothing appended: found {eds}, already in database {sorted(old & set(eds))}')
        with con:
            shift = {t: con.execute(f'SELECT coalesce(max({pk}),0) FROM {t}').fetchone()[0]
                     for t, (pk, _) in TABLES.items() if pk}
            for t, (pk, refs) in TABLES.items():
                cols = [r[1] for r in new.execute(f'PRAGMA table_info({t})')]
                n = 0
                for row in new.execute(f'SELECT {",".join(chr(34)+c+chr(34) for c in cols)} FROM {t}'):
                    v = dict(zip(cols, row))
                    if pk:
                        v[pk] += shift[t]
                    for c, ref in refs.items():
                        if v[c] is not None:
                            v[c] += shift[ref]
                    con.execute(f'INSERT INTO {t} ({",".join(chr(34)+c+chr(34) for c in cols)}) VALUES ({",".join("?"*len(cols))})', list(v.values()))
                    n += 1
                print(t, n)
        print('appended', eds)
        new.close(); con.close()


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
