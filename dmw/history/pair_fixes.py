"""Apply hand_types/pair_fixes.json: put each Arabic text next to its own English item. Safe to run again.
import_finals.py runs it at the end of a rebuild. Only the pairing changes; no printed text is added, lost or edited.
Usage: python pair_fixes.py <dmw_history.sqlite>"""
import json, os, re, sqlite3, sys
CODE = re.compile(r'\(\s*\(?([A-Z0-9][A-Z0-9&.\-]*)\s+AB')


def apply(con):
    F = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hand_types', 'pair_fixes.json'), encoding='utf-8'))
    has = {r[0] for r in con.execute('SELECT edition_date FROM editions')}

    def row(ed, key):
        sec, pos = key.rsplit(' ', 1)
        r = con.execute('SELECT item_id,text_en,text_ar FROM items WHERE edition_date=? AND section=? AND position=?', (ed, sec, int(pos))).fetchall()
        assert len(r) == 1, (ed, key, len(r))
        return r[0]
    n = 0
    for ed, want in F['move']:
        if ed not in has:
            continue
        rows = {k: row(ed, k) for k in want}
        pool = [r[2] for r in rows.values() if r[2]]
        new = {}
        for k, start in want.items():
            hit = [t for t in pool if start and t.startswith(start)]
            assert len(hit) == (1 if start else 0), (ed, k, start, len(hit))
            new[k] = hit[0] if hit else None
        assert sorted(t for t in new.values() if t) == sorted(pool), (ed, 'an Arabic text would be lost')
        for k, (iid, ten, old) in rows.items():
            tar = new[k]
            if tar == old:
                continue
            status = 'paired' if ten and tar else 'en_only' if ten else 'ar_only'
            con.execute('UPDATE items SET text_ar=?, pair_status=? WHERE item_id=?', (tar, status, iid))
            if not k.startswith('Event'):
                m = CODE.search(ten or '') or CODE.search(tar or '')
                con.execute('UPDATE items SET company_code=? WHERE item_id=?', (m and m.group(1), iid))
            else:
                ev, comp = ((tar or '').split(' | ') + ['', ''])[:2]
                con.execute('UPDATE calendar SET event_ar=?, company_ar=? WHERE item_id=?', (ev, comp, iid))
            n += 1
    for ed, key in F['different_story']:
        if ed in has:
            n += con.execute("UPDATE items SET pair_status='different_story' WHERE item_id=? AND pair_status<>'different_story'", (row(ed, key)[0],)).rowcount
    return n


if __name__ == '__main__':
    c = sqlite3.connect(sys.argv[1])
    with c:
        print('rows changed', apply(c))
