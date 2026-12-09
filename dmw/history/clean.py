"""Apply Saad's cleaning decisions. Adds labels and flags only; never edits imported text.
Re-runnable: each step replaces its own rows."""
import sqlite3, sys
DB = sys.argv[1] if len(sys.argv) > 1 else 'dmw_history.sqlite'
c = sqlite3.connect(DB)
c.executescript('''
CREATE TABLE IF NOT EXISTS edition_flags(
  edition_date TEXT, lang TEXT, flag TEXT, detail TEXT, decision TEXT, decided_at TEXT,
  PRIMARY KEY(edition_date, lang, flag));
''')
# Step 1a (Saad, 6 Dec 2026 08:12 UTC): wrong printed date -> rows keep the folder date, typo flagged.
for d, lang, printed in c.execute("select edition_date, lang, printed_date from date_mismatches where edition_date in ('2026-09-01','2026-09-02','2026-11-11')").fetchall():
    c.execute("insert or replace into edition_flags values (?,?,?,?,?,?)",
              (d, lang, 'printed_date_typo', f'deck prints {printed}; content matches folder date {d}',
               'keep folder date, flag typo', '2026-12-06'))
c.commit()
print(c.execute('select * from edition_flags').fetchall())

# Step 1b (Saad, 6 Dec 2026 08:13 UTC): 11 Aug folder is an exact copy of 10 Aug -> keep rows, flag, exclude from learning.
for lang in ('EN', 'AR'):
    c.execute("insert or replace into edition_flags values (?,?,?,?,?,?)",
              ('2026-08-11', lang, 'duplicate_edition', 'exact copy of 2026-08-10 (all 37 bullets and slide 1 numbers); real 11 Aug edition missing',
               'exclude from learning', '2026-12-06'))
# Agent views hide any edition whose decision starts with 'exclude'.
EXCL = "edition_date NOT IN (SELECT edition_date FROM edition_flags WHERE decision LIKE 'exclude%')"
VIEWS = {
 'v_tasi':      "SELECT edition_date, position, type, text_en, text_ar FROM items WHERE section='TASI'",
 'v_global':    "SELECT edition_date, position, type, text_en, text_ar FROM items WHERE section='Global'",
 'v_economic':  "SELECT edition_date, position, type, text_en, text_ar, source FROM items WHERE section='Economic'",
 'v_corporate': "SELECT edition_date, position, type, text_en, text_ar, company_code, source FROM items WHERE section IN ('Corporate','Results')",
 'v_calendars': "SELECT * FROM calendar WHERE 1=1",
 'v_market':    "SELECT * FROM market_daily WHERE 1=1",
}
for name, sql in VIEWS.items():
    c.execute(f'DROP VIEW IF EXISTS {name}')
    c.execute(f'CREATE VIEW {name} AS {sql} AND {EXCL}')
c.commit()
print('excluded:', c.execute("select count(*) from items where "+EXCL.replace('NOT IN','IN')).fetchone()[0], 'items;',
      'v_tasi rows', c.execute('select count(*) from v_tasi').fetchone()[0])
