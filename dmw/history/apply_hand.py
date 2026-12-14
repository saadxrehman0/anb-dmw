"""Write the hand-read Corporate types (hand_types/final.json) into item_types, replacing the keyword tags.
Each row keeps a reason and the 5-judge test result. Never edits bullet text. Re-runnable."""
import sqlite3, json, os, sys
from decided import decided_at
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, 'type_page'))
from tree import FAM
from approved import final_name
CODE = dict(MF='market_flows', IX='index_change', SS='sector_stats', CR='credit_rating', DV='dividend', MT='market_transfer',
  IPO='ipo_listing', CC='capital_change', TM='termination', MOU='mou', JV='jv_partnership', RE='real_estate_deal', DI='divestment',
  MA='acquisition', BF='bank_facility', DB='debt_issue', CA='contract_award', CS='contract_signed', GA='general_assembly',
  BM='board_mgmt', LD='legal_dispute', TX='tax_tariff_impact', RA='regulator_action', LA='license_approval', OIL='oil_energy_market',
  AL='accumulated_losses', EM='emergency_event', RS='results', FI='financial_impact', EX='expansion', PO='project_operations',
  PIF='pif_sovereign', ON='company_notice')
SUB = {('CA','G'):'Government or state client', ('CA','P'):'Private client', ('CS','G'):'Government or state client', ('CS','P'):'Private client',
  ('BF','R'):'Renewal or amendment', ('BF','N'):'New facility', ('MA','C'):'Completed', ('MA','A'):'Agreed or planned',
  ('RE','L'):'Lease', ('RE','S'):'Sale', ('RE','P'):'Purchase', ('MF','O'):'Ownership levels', ('MF','F'):'Weekly or monthly flows',
  ('BM','A'):'Appointment or resignation', ('BM','D'):'Board decision'}
TEST = {'pass': 'Type: 5 of 5 blind judges agree (p=0.031)', 'switched': 'Type: switched to the blind judges\' majority',
  'kept_majority': 'Type: 3 or 4 of 5 judges agree (not proven at p<=0.05)', 'kept_against': 'Type: kept against the judges; on Saad\'s review list',
  'kept_split': 'Type: judges split; on Saad\'s review list'}
FAMOF = {t: f for f, ts in FAM for t in ts}
F = json.load(open(os.path.join(H, 'hand_types', 'final.json'), encoding='utf-8'))
c = sqlite3.connect(os.path.join(H, 'dmw_history.sqlite'))
c.execute('DROP TABLE IF EXISTS item_types')
c.execute("""CREATE TABLE item_types (item_id INTEGER PRIMARY KEY REFERENCES items(item_id), family TEXT, type_code TEXT,
  type_name TEXT, subtype TEXT, reason TEXT, test TEXT, method TEXT, decided_at TEXT)""")
for i, (code, reason, st) in F.items():
    t, _, s = code.partition('/'); tc = CODE[t]
    c.execute('INSERT INTO item_types VALUES (?,?,?,?,?,?,?,?,?)', (int(i), FAMOF[tc], tc, final_name(tc), SUB.get((t, s)),
              reason, TEST[st], 'read by Claude + 5 blind judges', decided_at(i)))
c.commit()
print(c.execute('select count(*) from item_types').fetchone(), c.execute('select count(*) from v_corporate where type is not null').fetchone())
import subprocess, sys; subprocess.run([sys.executable, os.path.join(H, 'apply_subtypes.py')], check=True)
