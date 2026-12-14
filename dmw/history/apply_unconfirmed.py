"""Saad 6 Dec 2026: never force a bullet into a category the test did not confirm.
A label is confirmed only if all 5 blind judges chose that exact final label.
Type not confirmed -> family, type and sub-type hidden (label_status 'unconfirmed type').
Type confirmed but sub-type not -> sub-type hidden (label_status 'unconfirmed sub-type').
Candidates and votes are kept in item_unconfirmed; bullet text is never changed. Re-runnable."""
import json, os, sqlite3
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(H, 'hand_types')
def main():
    F = json.load(open(os.path.join(T, 'final.json'), encoding='utf-8')); J = json.load(open(os.path.join(T, 'judge_res.json'), encoding='utf-8'))
    S = json.load(open(os.path.join(T, 'subtype', 'sub_res.json'), encoding='utf-8'))
    c = sqlite3.connect(os.path.join(H, 'dmw_history.sqlite'))
    c.execute('DROP TABLE IF EXISTS item_unconfirmed')
    c.execute("""CREATE TABLE item_unconfirmed (item_id INTEGER REFERENCES items(item_id), level TEXT, candidate TEXT,
      claude_label TEXT, judge_votes TEXT, agree INTEGER, status TEXT DEFAULT 'open', resolved_by TEXT, resolved_at TEXT, PRIMARY KEY(item_id, level))""")
    nt = ns = 0
    for i, (code, reason, st) in F.items():
        t = code.split('/')[0]; v = J[i]['votes']; n = v.count(t)
        if n < 5:
            c.execute('INSERT INTO item_unconfirmed VALUES (?,?,?,?,?,?,?,?,?)', (int(i), 'type', t, J[i]['mine'], ' '.join(v), n, 'open', None, None)); nt += 1
    for i, r in S.items():
        n = r['votes'].count(r['final'])
        if n < 5 and not c.execute("select 1 from item_unconfirmed where item_id=? and level='type'", (int(i),)).fetchone():
            c.execute('INSERT INTO item_unconfirmed VALUES (?,?,?,?,?,?,?,?,?)', (int(i), 'sub-type', r['final'] or r['mine'], r['mine'], ' '.join(r['votes']), n, 'open', None, None)); ns += 1
    # Policy (Claude's call 6 Dec 2026, Saad delegated): held-back items stay held permanently.
    # Usable as wording examples only, never as category examples. No manual review asked of Saad.
    # A new type is proposed only if 5+ held items share one clear theme (checked monthly).
    c.execute("ALTER TABLE item_unconfirmed ADD COLUMN use_rule TEXT")
    c.execute("UPDATE item_unconfirmed SET use_rule='wording only; never teaches categories'")
    c.execute('DROP VIEW IF EXISTS v_corporate')
    c.execute("""CREATE VIEW v_corporate AS SELECT i.edition_date, i.position, i.section,
      CASE WHEN ut.item_id IS NULL THEN t.family END AS family,
      CASE WHEN ut.item_id IS NULL THEN t.type_name END AS type,
      CASE WHEN ut.item_id IS NULL AND us.item_id IS NULL THEN t.subtype END AS subtype,
      CASE WHEN t.item_id IS NULL THEN 'not typed yet' WHEN t.method LIKE 'computed%' THEN 'computed from figures' WHEN ut.item_id IS NOT NULL THEN 'unconfirmed type' WHEN us.item_id IS NOT NULL THEN 'unconfirmed sub-type' ELSE 'confirmed' END AS label_status,
      i.text_en, i.text_ar, i.company_code, i.source
      FROM items i LEFT JOIN item_types t USING (item_id)
      LEFT JOIN item_unconfirmed ut ON ut.item_id=i.item_id AND ut.level='type' AND ut.status='open'
      LEFT JOIN item_unconfirmed us ON us.item_id=i.item_id AND us.level='sub-type' AND us.status='open'
      WHERE i.section IN ('Corporate','Results')
      AND i.edition_date NOT IN (SELECT edition_date FROM edition_flags WHERE decision LIKE 'exclude%')
      AND i.item_id NOT IN (SELECT item_id FROM item_flags WHERE decision LIKE '%hidden from agents%')""")
    c.commit()
    import apply_economic; apply_economic.main()  # Economic labels live in the same tables (runs after the drop above)
    import apply_results; apply_results.main()  # Results labels, computed from the printed figures
    import apply_market; apply_market.main()  # TASI and Global labels
    import apply_calendar; apply_calendar.main()  # calendar labels
    print('unconfirmed: type', nt, 'sub-type', ns, c.execute('select label_status,count(*) from v_corporate group by 1').fetchall())
if __name__ == '__main__':
    main()
