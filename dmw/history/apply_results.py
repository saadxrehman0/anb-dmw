"""Results labels (hand_types/results/computed.json, made by compute.py from each row's own printed figures).
Type = earnings direction, sub-type = result against Bloomberg consensus, period = table header or the row's footnote.
These are arithmetic, not reading, so no blind-judge test: every label is recomputed in code from the printed figures.
Arabic-only rows follow the approved Corporate rule (flag, no type, hidden). Rows whose printed change, % or variance
do not match their own figures are flagged and kept as printed (rule B4: never correct a figure).
Called from apply_unconfirmed.main() after apply_economic, so the usual chain keeps it. Never edits bullet text."""
import json, os, sqlite3
from decided import decided_at
H = os.path.dirname(os.path.abspath(__file__))
def main():
    import subprocess, sys; subprocess.run([sys.executable, os.path.join(H, 'hand_types', 'results', 'compute.py')], check=True, capture_output=True)
    R = json.load(open(os.path.join(H, 'hand_types', 'results', 'computed.json'), encoding='utf-8'))
    c = sqlite3.connect(os.path.join(H, 'dmw_history.sqlite'))
    if 'period' not in [r[1] for r in c.execute('pragma table_info(item_types)')]:
        c.execute('ALTER TABLE item_types ADD COLUMN period TEXT')
    ids = [int(i) for i in R]
    c.executemany('DELETE FROM item_types WHERE item_id=?', [(i,) for i in ids])
    c.executemany("DELETE FROM item_flags WHERE item_id=? AND flag IN ('arabic_only','figure_check')", [(i,) for i in ids])
    t = 'Computed from the row\'s printed figures; no judges needed (arithmetic, not reading)'
    for i, r in R.items():
        if r['ar_only']:
            c.execute('INSERT INTO item_flags VALUES (?,?,?,?,?)', (int(i), 'arabic_only', 'team error: Arabic only, no English', 'no type; hidden from agents; original kept', decided_at(i)))
            continue
        c.execute('INSERT INTO item_types (item_id,family,type_code,type_name,subtype,reason,test,method,decided_at,subtype_test,period) VALUES (?,?,?,?,?,?,?,?,?,?,?)',
                  (int(i), 'Results', r['type'].lower().replace(' ', '_'), r['type'], r['subtype'], f"period {r['period']} ({r['period_class']})", t,
                   'computed by hand_types/results/compute.py', decided_at(i), t, r['period']))
        if r['checks']:
            c.execute('INSERT INTO item_flags VALUES (?,?,?,?,?)', (int(i), 'figure_check', '; '.join(r['checks']), 'kept as printed; flagged, not corrected (B4)', decided_at(i)))
    c.execute('DROP VIEW IF EXISTS v_results')
    c.execute("""CREATE VIEW v_results AS SELECT i.edition_date, i.position, t.type_name AS direction, t.subtype AS vs_consensus, t.period,
      (SELECT detail FROM item_flags f WHERE f.item_id=i.item_id AND f.flag='figure_check') AS figure_flag,
      i.text_en, i.text_ar, i.company_code, i.source
      FROM items i LEFT JOIN item_types t USING (item_id) WHERE i.section='Results'
      AND i.edition_date NOT IN (SELECT edition_date FROM edition_flags WHERE decision LIKE 'exclude%')
      AND i.item_id NOT IN (SELECT item_id FROM item_flags WHERE decision LIKE '%hidden from agents%')""")
    c.commit()
    print('results', c.execute('select direction, count(*) from v_results group by 1').fetchall())
if __name__ == '__main__':
    main()
