"""Write approved Corporate types (family > type > sub-type) into item_types, and the Arabic-only
flag into item_flags. Never edits items.text_en/text_ar. Re-runnable."""
import sqlite3, sys, os
sys.exit("Superseded 6 Dec 2026: keyword typing rejected by Saad. Use apply_hand.py.")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'type_page'))
from corp_v2 import tag, first_sentence
from tree import FAM, sub
from approved import final_name, DEPTH
FAMOF = {t: f for f, ts in FAM for t in ts}
c = sqlite3.connect(os.path.join(os.path.dirname(__file__), 'dmw_history.sqlite'))
c.execute("""CREATE TABLE IF NOT EXISTS item_types (item_id INTEGER PRIMARY KEY REFERENCES items(item_id),
  family TEXT, type_code TEXT, type_name TEXT, subtype TEXT, rule TEXT, decided_at TEXT)""")
c.execute("""CREATE TABLE IF NOT EXISTS item_flags (item_id INTEGER REFERENCES items(item_id), flag TEXT,
  detail TEXT, decision TEXT, decided_at TEXT, PRIMARY KEY (item_id, flag))""")
c.execute("DELETE FROM item_types WHERE item_id IN (SELECT item_id FROM items WHERE section='Corporate')")
rows = c.execute("SELECT item_id, text_en FROM items WHERE section='Corporate'").fetchall()
n = 0
for iid, t in rows:
    if not t or not t.strip():
        c.execute("INSERT OR REPLACE INTO item_flags VALUES (?,?,?,?,?)", (iid, 'arabic_only',
                  'team error: Arabic only, no English', 'no type; hidden from agents; original kept', '2026-12-06'))
        continue
    code = tag(t)
    st = sub(code, first_sentence(t)) if DEPTH >= 3 else None
    c.execute("INSERT INTO item_types VALUES (?,?,?,?,?,?,?)",
              (iid, FAMOF.get(code), code, final_name(code) if code else None, st, 'corp_v2 first sentence', '2026-12-06'))
    n += 1
HIDE = "item_id NOT IN (SELECT item_id FROM item_flags WHERE decision LIKE '%hidden from agents%')"
EXCL = "edition_date NOT IN (SELECT edition_date FROM edition_flags WHERE decision LIKE 'exclude%')"
c.execute("DROP VIEW IF EXISTS v_corporate")
c.execute(f"""CREATE VIEW v_corporate AS SELECT i.edition_date, i.position, i.section, t.family, t.type_name AS type,
  t.subtype, i.text_en, i.text_ar, i.company_code, i.source FROM items i LEFT JOIN item_types t USING (item_id)
  WHERE i.section IN ('Corporate','Results') AND {EXCL} AND {HIDE}""")
c.commit()
print('typed', n, 'untyped', c.execute("SELECT count(*) FROM item_types WHERE type_code IS NULL").fetchone()[0],
      'arabic_only', c.execute("SELECT count(*) FROM item_flags WHERE flag='arabic_only'").fetchone()[0],
      'v_corporate rows', c.execute("SELECT count(*) FROM v_corporate").fetchone()[0])
