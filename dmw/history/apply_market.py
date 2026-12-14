"""TASI bullet and Global write-up labels (hand_types/market/final.json: my frozen labels + 5 blind judges).
TASI: type 'TASI daily close', sub-type Up / Down / Flat. Global: type = US session, sub-type = Asian session.
Same rule as Economic: only 5 of 5 on the exact label counts; anything else goes to item_unconfirmed.
Called from apply_unconfirmed.main(). Never edits bullet text."""
import json, os, sqlite3
from decided import decided_at
H = os.path.dirname(os.path.abspath(__file__))
TYPE = {'TA': ('TASI', 'TASI daily close'), 'GU': ('Global', 'US stocks up'), 'GD': ('Global', 'US stocks down'),
        'GM': ('Global', 'US stocks mixed'), 'GN': ('Global', 'US session not covered')}
SUB = {('TA', 'U'): 'Up', ('TA', 'D'): 'Down', ('TA', 'F'): 'Flat', 'U': 'Asia up', 'D': 'Asia down', 'M': 'Asia mixed'}
TEST = {'confirmed': 'Type and sub-type: 5 of 5 blind judges chose this exact label (p=0.031)',
        'switched_unanimous': 'Type and sub-type: all 5 blind judges chose this label over mine; switched',
        'unconfirmed_type': 'Type: judges split ({a} of 5); held back', 'unconfirmed_subtype': 'Sub-type: split ({a} of 5); held back'}
def main():
    F = json.load(open(os.path.join(H, 'hand_types', 'market', 'final.json'), encoding='utf-8'))
    c = sqlite3.connect(os.path.join(H, 'dmw_history.sqlite'))
    for i, f in F.items():
        t, s = f['final'].split('/'); fam, tn = TYPE[t]; sn = SUB.get((t, s)) or SUB[s]; txt = TEST[f['status']].format(a=f['agree'])
        c.execute('DELETE FROM item_types WHERE item_id=?', (int(i),)); c.execute('DELETE FROM item_unconfirmed WHERE item_id=?', (int(i),))
        c.execute('INSERT INTO item_types (item_id,family,type_code,type_name,subtype,reason,test,method,decided_at,subtype_test) VALUES (?,?,?,?,?,?,?,?,?,?)',
                  (int(i), fam, t, tn, sn, f['reason'], txt, 'read by Claude + 5 blind judges (types and sub-types together)', decided_at(i), txt))
        if f['status'].startswith('unconfirmed'):
            c.execute('INSERT INTO item_unconfirmed VALUES (?,?,?,?,?,?,?,?,?,?)', (int(i), 'type' if f['status'] == 'unconfirmed_type' else 'sub-type',
                      f['final'], f['mine'], ' '.join(f['votes']), f['agree'], 'open', None, None, 'wording only; never teaches categories'))
    for v, sec in (('v_tasi', 'TASI'), ('v_global', 'Global')):
        c.execute(f'DROP VIEW IF EXISTS {v}')
        c.execute(f"""CREATE VIEW {v} AS SELECT i.edition_date, i.position,
          CASE WHEN u.item_id IS NULL THEN t.type_name END AS type, CASE WHEN u.item_id IS NULL THEN t.subtype END AS subtype,
          CASE WHEN t.item_id IS NULL THEN 'not typed yet' WHEN u.item_id IS NOT NULL THEN 'unconfirmed' ELSE 'confirmed' END AS label_status,
          i.text_en, i.text_ar FROM items i LEFT JOIN item_types t USING (item_id)
          LEFT JOIN item_unconfirmed u ON u.item_id=i.item_id AND u.status='open'
          WHERE i.section='{sec}' AND i.edition_date NOT IN (SELECT edition_date FROM edition_flags WHERE decision LIKE 'exclude%')""")
    c.commit()
    print('market', c.execute('select type, subtype, count(*) from v_global group by 1,2').fetchall(), c.execute('select subtype,count(*) from v_tasi group by 1').fetchall())
if __name__ == '__main__':
    main()
