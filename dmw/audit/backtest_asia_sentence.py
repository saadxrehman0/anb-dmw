"""Run check_asia_sentence over past EN finals and the 10 Dec draft."""
import sqlite3, sys
sys.path.insert(0, 'dmw/lib')
from global_bullet import check_asia_sentence
c = sqlite3.connect('dmw/history/dmw_history.sqlite')
rows = c.execute("select edition_date,text_en from v_global where text_en is not null order by 1").fetchall()
fail = [(d, check_asia_sentence(t, d)) for d, t in rows if check_asia_sentence(t, d)]
print(f"history: {len(rows)-len(fail)} of {len(rows)} pass")
for d, e in fail: print(" ", d, "; ".join(e))
draft = ("Asian stocks rose on Thursday morning after the US Federal Reserve hiked interest rates "
         "as expected and AI chipmaker Nvidia released a delayed quarterly report.")
print("10 Dec draft:", check_asia_sentence(draft, "2026-12-10") or "pass")
old = "Stocks were mixed in Asian trading on Thursday after the US Federal Reserve hiked interest rates."
print("old word-for-word draft:", check_asia_sentence(old, "2026-12-10"))
