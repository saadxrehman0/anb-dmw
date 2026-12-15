"""Remove what is an import or typing fault and not what the deck says (Saad, 15 Dec 2026). Re-runnable.
Invisible characters in the text; one spelling per news source; a "-" that was read as a company code.
Anything the deck visibly printed stays as printed. import_finals.py calls apply(), so new editions come in clean too.
Usage: python tidy.py <dmw_history.sqlite>"""
import sqlite3, sys

INVISIBLE = [0x200b, 0x200c, 0x200e, 0x200f, 0xfeff]
SOURCES = {'ZAWYA': 'Zawya', 'ArabNews': 'Arab News'}


def apply(con):
    n = {'invisible characters': 0, 'source names': 0, 'company codes': 0}
    for col in ('text_en', 'text_ar'):
        for code in INVISIBLE:
            n['invisible characters'] += con.execute(f'UPDATE items SET {col}=replace({col},char({code}),\'\') WHERE instr({col},char({code}))>0').rowcount
    for old, new in SOURCES.items():
        n['source names'] += con.execute('UPDATE items SET source=? WHERE source=?', (new, old)).rowcount
    n['company codes'] += con.execute("UPDATE items SET company_code=NULL WHERE company_code='-'").rowcount
    return n


if __name__ == '__main__':
    c = sqlite3.connect(sys.argv[1])
    with c:
        print(apply(c))
    c.close()
