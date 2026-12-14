"""Write the Economic labels (hand_types/economic/final.json) into item_types and item_unconfirmed, and rebuild v_economic.
Called at the end of apply_unconfirmed.py, so the chain apply_hand.py -> apply_subtypes.py -> apply_unconfirmed.py keeps it.
Type list: hand_types/economic/defs.md (families = IMF SDDS sectors as on Saudi Arabia's National Summary Data Page,
type names = Bloomberg ECOF sectors where ECOF has one, else Trading Economics / GASTAT topic names). Never edits bullet text."""
import json, os, re, sqlite3
from decided import decided_at
H = os.path.dirname(os.path.abspath(__file__)); E = os.path.join(H, 'hand_types', 'economic')
def parse_defs():
    fam, T, S, FAM = None, {}, {}, {}
    for l in open(os.path.join(E, 'defs.md'), encoding='utf-8'):
        m = re.match(r'FAMILY (.+?)(?: \(.*\))?$', l.strip())
        if m: fam = m.group(1); continue
        m = re.match(r'([A-Z]{2}) (.+?): (.*)$', l.strip())
        if m and fam:
            t = m.group(1); T[t] = m.group(2).split(' (')[0]; FAM[t] = fam
            for part in m.group(3).split(' | '):
                s, _, d = part.partition(' = '); S[(t, s.strip())] = SUBNAME[(t, s.strip())]
    return FAM, T, S
SUBNAME = {('NA','E'):'GDP data', ('NA','F'):'GDP forecast', ('CP','I'):'CPI release', ('CP','C'):'Inflation comment',
  ('PP','P'):'Producer Price Index', ('PP','C'):'Construction Cost Index', ('LM','U'):'Unemployment and labor force',
  ('LM','S'):'Saudization rules', ('LM','J'):'Jobs data or targets', ('EA','I'):'Industrial Production Index',
  ('EA','L'):'Industrial licenses and factories', ('EA','M'):'Mining', ('EA','D'):'Localization deals',
  ('EA','R'):'Short-term business revenue index', ('EA','C'):'Company formation and SMEs', ('EA','G'):'Competition decisions',
  ('BC','P'):'PMI', ('BC','K'):'Construction PMI', ('BC','B'):'Business Confidence Index', ('RS','R'):'Retail and e-commerce',
  ('HM','P'):'Real estate price index', ('HM','O'):'Homeownership and housing support', ('HM','B'):'Building permits',
  ('HM','T'):'Transactions and rents', ('HM','W'):'White land', ('HM','R'):'Real estate registration', ('HM','U'):'Urban planning and land',
  ('EN','Q'):'OPEC+ production policy', ('EN','X'):'Oil output and exports', ('EN','O'):'Oil market outlook',
  ('EN','P'):'Power and renewables', ('EN','A'):'Energy agreements', ('CN','P'):'Contracting projects', ('CN','M'):'Building materials',
  ('TO','S'):'Spending and visitors', ('TO','H'):'Hotels and hospitality', ('TL','P'):'Ports and shipping',
  ('TL','R'):'Rail and public transport', ('TL','L'):'Logistics, delivery and rental', ('TE','D'):'Digital and AI',
  ('GB','R'):'Budget results', ('GB','P'):'Budget plan', ('GB','C'):'Budget comment', ('GB','L'):'Public finance law',
  ('GD','S'):'Sukuk and bonds', ('GD','L'):'Government loans', ('GD','V'):'Sah savings sukuk', ('TX','T'):'Taxes',
  ('GP','S'):'Support measures', ('GP','F'):'Development fund lending', ('GP','P'):'Privatization and PPP', ('SR','R'):'Sovereign rating',
  ('MP','R'):'Policy rates', ('BK','P'):'Bank profits and balance sheet', ('BK','M'):'Mortgage lending',
  ('BK','G'):'Bank holdings of government bonds', ('BK','I'):'Islamic finance', ('CM','F'):'Investment funds',
  ('CM','T'):'Market trading and structure', ('CM','V'):'Venture capital', ('IN','D'):'Insurance market data', ('IN','R'):'Insurance rules',
  ('TR','M'):'Merchandise trade', ('TR','S'):'Services trade', ('TR','P'):'Trade policy and export support', ('FI','D'):'FDI data',
  ('FI','L'):'Investment licenses and registrations', ('FI','S'):'Investment strategy and targets', ('RF','U'):'US securities holdings',
  ('PO','L'):'Laws and government decisions', ('PO','K'):'Rankings', ('PO','O'):'Other'}
TEST = {'confirmed': 'Type and sub-type: 5 of 5 blind judges chose this exact label (p=0.031)',
        'switched_unanimous': 'Type and sub-type: all 5 blind judges chose this label over mine; switched',
        'unconfirmed_type': 'Type: judges split ({a} of 5 on this label); held back',
        'unconfirmed_subtype': 'Sub-type: type 5 of 5, sub-type split ({a} of 5); sub-type held back'}
def main():
    FAM, T, S = parse_defs(); F = json.load(open(os.path.join(E, 'final.json'), encoding='utf-8'))
    c = sqlite3.connect(os.path.join(H, 'dmw_history.sqlite'))
    ids = [r[0] for r in c.execute("select item_id from items where section='Economic'")]
    c.executemany('DELETE FROM item_types WHERE item_id=?', [(i,) for i in ids])
    c.executemany('DELETE FROM item_unconfirmed WHERE item_id=?', [(i,) for i in ids])
    for i, f in F.items():
        t, s = f['final'].split('/'); txt = TEST[f['status']].format(a=f['agree'])
        c.execute('INSERT INTO item_types (item_id,family,type_code,type_name,subtype,reason,test,method,decided_at,subtype_test) VALUES (?,?,?,?,?,?,?,?,?,?)',
                  (int(i), FAM[t], t, T[t], S.get((t, s)), f['reason'], txt, 'read by Claude + 5 blind judges (types and sub-types together)', decided_at(i), txt))
        if f['status'].startswith('unconfirmed'):
            lvl = 'type' if f['status'] == 'unconfirmed_type' else 'sub-type'
            c.execute('INSERT INTO item_unconfirmed VALUES (?,?,?,?,?,?,?,?,?,?)', (int(i), lvl, f['final'], f['mine'], ' '.join(f['votes']),
                      f['agree'], 'open', None, None, 'wording only; never teaches categories'))
    c.execute('DROP VIEW IF EXISTS v_economic')
    c.execute("""CREATE VIEW v_economic AS SELECT i.edition_date, i.position,
      CASE WHEN ut.item_id IS NULL THEN t.family END AS family,
      CASE WHEN ut.item_id IS NULL THEN t.type_name END AS type,
      CASE WHEN ut.item_id IS NULL AND us.item_id IS NULL THEN t.subtype END AS subtype,
      CASE WHEN t.item_id IS NULL THEN 'not typed yet' WHEN ut.item_id IS NOT NULL THEN 'unconfirmed type' WHEN us.item_id IS NOT NULL THEN 'unconfirmed sub-type' ELSE 'confirmed' END AS label_status,
      i.text_en, i.text_ar, i.source
      FROM items i LEFT JOIN item_types t USING (item_id)
      LEFT JOIN item_unconfirmed ut ON ut.item_id=i.item_id AND ut.level='type' AND ut.status='open'
      LEFT JOIN item_unconfirmed us ON us.item_id=i.item_id AND us.level='sub-type' AND us.status='open'
      WHERE i.section='Economic'
      AND i.edition_date NOT IN (SELECT edition_date FROM edition_flags WHERE decision LIKE 'exclude%')""")
    c.commit()
    print('economic', c.execute('select label_status,count(*) from v_economic group by 1').fetchall())
if __name__ == '__main__':
    main()
