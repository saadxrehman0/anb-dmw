"""Sub-type test (approved by Saad 6 Dec 2026: split govt/state-owned, Not stated, no override).
Sets item_types.subtype and subtype_test from hand_types/subtype/sub_res.json. Run after apply_hand.py (it calls this)."""
import json, os, sqlite3
H = os.path.dirname(os.path.abspath(__file__))
N = {'contract_signed': {'G': 'Government body', 'S': 'State-owned company', 'N': 'Non-state client', 'P': 'Non-state client', 'U': 'Not stated'},
     'bank_facility': {'N': 'New', 'R': 'Renewal or amendment', 'U': 'Not stated'},
     'acquisition': {'C': 'Completed', 'A': 'Agreed or planned', 'U': 'Not stated'},
     'real_estate_deal': {'S': 'Sale', 'P': 'Purchase', 'L': 'Lease', 'U': 'Not stated'},
     'market_flows': {'O': 'Ownership levels', 'F': 'Weekly or monthly flows', 'U': 'Not stated'},
     'board_mgmt': {'A': 'Appointment or resignation', 'D': 'Board decision', 'U': 'Not stated'}}
N['contract_award'] = N['contract_signed']
T = {'pass': 'Sub-type: 5 of 5 blind judges agree (p=0.031)', 'not_proven': 'Sub-type: {a} of 5 judges agree (not proven at p<=0.05)',
     'switched': "Sub-type: switched to the judges' majority ({n} of 5)", 'split': 'Sub-type: judges split; set to Not stated',
     'switched_unanimous': "Sub-type: all 5 judges chose this over mine", 'unconfirmed': 'Sub-type: unconfirmed (judges not 5 of 5); held back', 'unverified_client': 'Sub-type: unconfirmed (client ownership not verifiable); held back'}
def main():
    R = json.load(open(os.path.join(H, 'hand_types', 'subtype', 'sub_res.json'), encoding='utf-8'))
    c = sqlite3.connect(os.path.join(H, 'dmw_history.sqlite'))
    cols = [r[1] for r in c.execute('pragma table_info(item_types)')]
    if 'subtype_test' not in cols: c.execute('ALTER TABLE item_types ADD COLUMN subtype_test TEXT')
    c.execute("UPDATE item_types SET subtype=NULL, subtype_test='Sub-type: none for this type'")
    n = 0
    for i, r in R.items():
        tc = c.execute('select type_code from item_types where item_id=?', (int(i),)).fetchone()[0]
        assert tc == r['type'], (i, tc, r['type'])
        txt = T[r['outcome']].format(a=r['agree'], n=r['votes'].count(r['final']) if r['final'] else 0)
        n += c.execute('UPDATE item_types SET subtype=?, subtype_test=? WHERE item_id=?', (N[tc][r['final']] if r['final'] else None, txt, int(i))).rowcount
    c.commit(); print('sub-types written', n)

if __name__ == '__main__':
    main()
    import apply_unconfirmed; apply_unconfirmed.main()
