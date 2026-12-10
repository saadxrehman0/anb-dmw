"""Flag past Global bullets whose Asia sentence is off the house form (TREE F2). Text is never edited.
Saad 10 Dec 2026 10:09 PKT: flag them, keep text. Re-runnable."""
import sqlite3, sys
sys.path.insert(0, 'dmw/lib')
from global_bullet import check_asia_sentence, check_us_opening, check_asia_repeat, asia_sentence
import re
c = sqlite3.connect('dmw/history/dmw_history.sqlite')
c.execute("delete from item_flags where flag='asia_form_off'")
n = 0
for iid, d, t in c.execute("select item_id,edition_date,text_en from items where section='Global' and text_en is not null").fetchall():
    e = check_asia_sentence(t, d)
    if e:
        c.execute("insert into item_flags values (?,?,?,?,?)", (iid, 'asia_form_off', '; '.join(e),
                  'wording only; never teaches the Asia sentence form', '2026-12-10T10:09+05:00'))
        n += 1
c.execute("delete from item_flags where flag='us_form_off'")
m = 0
for iid, t in c.execute("select item_id,text_en from items where section='Global' and text_en is not null").fetchall():
    e = check_us_opening(t)
    if e:
        c.execute("insert into item_flags values (?,?,?,?,?)", (iid, 'us_form_off', '; '.join(e),
                  'wording only; never teaches the US sentence form', '2026-12-10T10:09+05:00'))
        m += 1
c.execute("delete from item_flags where flag='asia_repeats_us'")
k = 0
for iid, t in c.execute("select item_id,text_en from items where section='Global' and text_en is not null").fetchall():
    a = asia_sentence(t)
    if not a or t.startswith(('Asia', 'However, Asia')): continue
    us = re.split(r'(?<=[a-z])\. (?=The |Nasdaq|S&P|Dow)', t)[0]
    e = check_asia_repeat(us, a)
    if e:
        c.execute("insert into item_flags values (?,?,?,?,?)", (iid, 'asia_repeats_us', e[0],
                  'wording only; never teaches the Asia reason clause', '2026-12-10T10:23+05:00'))
        k += 1
c.execute("delete from item_flags where flag='order_off'")
ORDER_OFF = {'2026-07-21': 'Asia line: MSCI 2.3% named after CSI 1.8% (all up)',
             '2026-08-06': 'Asia line: Nikkei 1.7% named after Hang Seng 1.2% (all down); US line: Nasdaq -0.8% named after S&P 500 -0.2%'}   # Saad 10 Dec 11:03 PKT
for d, why in ORDER_OFF.items():
    for (iid,) in c.execute("select item_id from items where section='Global' and edition_date=?", (d,)).fetchall():
        c.execute("insert into item_flags values (?,?,?,?,?)", (iid, 'order_off', why, 'wording only; never teaches index order', '2026-12-10T11:03+05:00'))
c.commit(); print('order_off:', len(ORDER_OFF), '|', 'asia_form_off flags:', n, '| us_form_off flags:', m, '| asia_repeats_us flags:', k)
