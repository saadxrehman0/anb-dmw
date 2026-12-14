"""Calendar labels. Each distinct printed event name (146) was labeled by hand and tested with 5 blind judges
(hand_types/calendar). Every calendar row takes the label of its own printed event name (exact text; dividend amounts
in brackets dropped). Same 5-of-5 rule: held-back names put their rows in item_unconfirmed. Called from apply_unconfirmed.main()."""
import json, os, re, sqlite3
from decided import decided_at
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, 'hand_types', 'calendar')
TY = {'DV': 'Cash dividend', 'BO': 'Bonus shares', 'RI': 'Rights issue', 'GM': 'General meeting', 'RS': 'Results', 'LS': 'Listing', 'OT': 'Other',
      'NA': 'National Accounts', 'CP': 'Consumer Prices', 'PP': 'Producer Prices', 'LM': 'Labor Market', 'EA': 'Economic Activity',
      'BC': 'Business Conditions', 'LI': 'Leading Indicators', 'HM': 'Housing Market', 'RS_': 'Retail Sector', 'CC': 'Consumer Confidence',
      'ES': 'External Sector', 'GS': 'Government Sector', 'MS': 'Monetary Sector', 'FS': 'Financial Sector', 'EN': 'Energy'}
EV = {('DV', 'E'): 'Eligibility', ('DV', 'P'): 'Payment', ('BO', 'E'): 'Eligibility', ('RI', 'E'): 'Eligibility', ('RI', 'S'): 'Subscription period',
      ('RI', 'R'): 'Rump offering or compensation', ('GM', 'I'): 'EGM capital increase', ('GM', 'R'): 'EGM capital reduction', ('GM', 'N'): 'EGM, purpose not stated',
      ('RS', 'C'): 'Earnings call', ('RS', 'D'): 'Results disclosure', ('LS', 'L'): 'Listing date', ('LS', 'T'): 'Upgrade to TASI',
      ('OT', 'C'): 'Conference', ('OT', 'B'): 'Board meeting', ('OT', 'X'): 'Blank'}
CTRY = {'U': 'United States', 'K': 'Saudi Arabia', 'G': 'Global body', 'N': 'Country not stated'}
TEST = {'confirmed': 'Type and sub-type: 5 of 5 blind judges chose this exact label for this event name (p=0.031)',
        'unconfirmed_subtype': 'Sub-type: split ({a} of 5) for this event name; held back', 'unconfirmed_type': 'Type: split ({a} of 5); held back',
        'switched_unanimous': 'All 5 judges chose this label over mine; switched'}
def key_ev(s): return re.sub(r'\s*\(SAR [^)]*\)', '', (s or '')).strip()
def main():
    U = json.load(open(os.path.join(D, 'unique.json'), encoding='utf-8')); F = json.load(open(os.path.join(D, 'final.json'), encoding='utf-8'))
    lab = {(kind, s): (k, F[k]) for k, (kind, s) in U.items()}
    c = sqlite3.connect(os.path.join(H, 'dmw_history.sqlite')); n = 0
    for iid, kind, ev in c.execute('select item_id, kind, event_en from calendar').fetchall():
        k, f = lab[(kind, key_ev(ev) if kind == 'event' else (ev or '').strip())]
        t, s = f['final'].split('/')
        tn = TY['RS_'] if (kind == 'economic' and t == 'RS') else TY[t]
        sn = EV[(t, s)] if kind == 'event' else CTRY[s]
        txt = TEST[f['status']].format(a=f['agree'])
        c.execute('DELETE FROM item_types WHERE item_id=?', (iid,)); c.execute('DELETE FROM item_unconfirmed WHERE item_id=?', (iid,))
        c.execute('INSERT INTO item_types (item_id,family,type_code,type_name,subtype,reason,test,method,decided_at,subtype_test) VALUES (?,?,?,?,?,?,?,?,?,?)',
                  (iid, 'Event calendar' if kind == 'event' else 'Economic calendar', t, tn, sn, f'event name {k}: {f["reason"]}', txt,
                   'event name read by Claude + 5 blind judges', decided_at(iid), txt))
        if f['status'].startswith('unconfirmed'):
            c.execute('INSERT INTO item_unconfirmed VALUES (?,?,?,?,?,?,?,?,?,?)', (iid, 'sub-type', f['final'], f['mine'], ' '.join(f['votes']),
                      f['agree'], 'open', None, None, 'wording only; never teaches categories'))
        n += 1
    c.execute('DROP VIEW IF EXISTS v_calendars')
    c.execute("""CREATE VIEW v_calendars AS SELECT k.*, CASE WHEN u.item_id IS NULL OR u.level='sub-type' THEN t.type_name END AS type,
      CASE WHEN u.item_id IS NULL THEN t.subtype END AS subtype,
      CASE WHEN t.item_id IS NULL THEN 'not typed yet' WHEN u.item_id IS NOT NULL THEN 'unconfirmed ' || u.level ELSE 'confirmed' END AS label_status
      FROM calendar k LEFT JOIN item_types t ON t.item_id=k.item_id LEFT JOIN item_unconfirmed u ON u.item_id=k.item_id AND u.status='open'
      WHERE k.edition_date NOT IN (SELECT edition_date FROM edition_flags WHERE decision LIKE 'exclude%')""")
    c.commit()
    print('calendar rows', n, c.execute('select kind, label_status, count(*) from v_calendars group by 1,2').fetchall())
if __name__ == '__main__':
    main()
