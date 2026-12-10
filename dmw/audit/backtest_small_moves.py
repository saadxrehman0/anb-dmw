import sqlite3, sys
sys.path.insert(0, 'dmw/lib')
from global_bullet import check_small_moves
c = sqlite3.connect('dmw/history/dmw_history.sqlite')
rows = c.execute("select edition_date,text_en from v_global where text_en is not null order by 1").fetchall()
hit = [(d, check_small_moves(t)) for d, t in rows if check_small_moves(t)]
print(f"history: {len(rows)-len(hit)} of {len(rows)} pass")
for d, e in hit: print(" ", d, "; ".join(e))
us = ("The Nasdaq was up 0.2%, followed by the S&P 500, which rose marginally by 0.01%, "
      "while the Dow Jones fell marginally by 0.01%.")
print("10 Dec US line:", check_small_moves(us) or "pass")
