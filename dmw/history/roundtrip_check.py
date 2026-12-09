"""Round-trip check. Independent of the reader: it opens each original deck with its own
code, lists every piece of printed text on slides 1-3 (each paragraph of each text box,
each table cell), rebuilds the same list from the database, and compares them exactly.

Reports per edition and language:
  missing  = printed in the deck but not in the database (excluding the fixed template text list)
  extra    = in the database but not printed in the deck (should always be 0)
Usage: python roundtrip_check.py <decks_folder> <db.sqlite> <out.json>
"""
import glob, json, os, re, sqlite3, sys, difflib
from collections import Counter
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

# Fixed template text that the database deliberately does not store (page furniture).
TEMPLATE_TEXT = [
    r'^DAILY REPORT \| SAUDI ARABIA$', r'^المملكة العربية السعودية \| التقرير اليومي$', r'^\d$',
    r'^Daily Market Watch$', r'^المتابعة اليومية للسوق$',
    r'^MARKETS PERFORMANCE & NEWS$', r'^MAJOR ECONOMIC/SECTOR NEWS$', r'^MAJOR CORPORATE NEWS$',
    r'^أداء الأسواق/الأخبار$', r'^أخبار اقتصادية/قطاعية رئيسية$', r'^أهم أخبار الشركات$',
    r'^Index Performance$', r'^أداء المؤشرات$', r'^TASI Performance$', r'^Historical Tadawul P/E & DY$',
    r'^أداء مؤشر السوق الرئيسي ?[—-] ?تاسي$', r'^مكرر الأرباح والعائد على التوزيع التاريخي لتداول$',
    r'^SECTOR PERFORMANCE YTD', r'^TASI PERFORMANCE$', r'^GLOBAL DATA SNAPSHOT$', r'^EVENT CALENDAR$',
    r'^أداء مؤشر تاسي$', r'^أداء القطاعات منذ بداية العام', r'^لمحة موجزة عن البيانات العالمية$',
    r'^\*Forward P/E', r'^\*مضاعف السعر', r'^Source: [A-Za-z ,.]+$', r'^المصدر: [^|]+$',
]
TPL = [re.compile(p) for p in TEMPLATE_TEXT]


def clean(t):
    return re.sub(r'\s+', ' ', (t or '').replace('‏', '').replace('‎', '').replace('​', '').replace('﻿', '')).strip()


def walk(shapes):
    for sh in shapes:
        if sh.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from walk(sh.shapes)
        else:
            yield sh


def deck_fragments(path):
    out = []
    for si, s in enumerate(list(Presentation(path).slides)[:3], 1):
        for sh in walk(s.shapes):
            if getattr(sh, 'has_table', False) and sh.has_table:
                for r in sh.table.rows:
                    for c in r.cells:
                        t = clean(c.text)
                        if t:
                            out.append((si, t, f'slide {si} table'))
            elif sh.has_text_frame:
                for p in sh.text_frame.paragraphs:
                    t = clean(p.text.replace('\v', ' '))
                    if t:
                        out.append((si, t, f'slide {si} text box at {(sh.top or 0)/914400:.2f} in'))
    return out


def db_fragments(con, ed, lang):
    col = 'text_en' if lang == 'EN' else 'text_ar'
    out = []
    for sec, txt in con.execute(f'SELECT section,{col} FROM items WHERE edition_date=? AND {col} IS NOT NULL', (ed,)):
        if sec in ('Results', 'Event calendar', 'Economic calendar'):
            out += [c for c in txt.split(' | ') if c]
        else:
            out.append(txt)
    for ref, txt in con.execute('SELECT ref,text FROM printed_labels WHERE edition_date=? AND lang=?', (ed, lang)):
        if ref in ('printed_date', 'card', 'block'):
            out.append(txt)
        else:
            out += [c for c in txt.split(' | ') if c]
    lab = 'row_label' if lang == 'EN' else 'row_label_ar'
    seen = set()
    for block, ro, label, raw in con.execute(f'SELECT block,row_ord,{lab},raw FROM market_data WHERE edition_date=? ORDER BY block,row_ord', (ed,)):
        if (block, ro) not in seen and label:
            out.append(label); seen.add((block, ro))
        if raw and (lang == 'EN' or label):
            out.append(raw)
    return out


def main(src, dbp, outp):
    con = sqlite3.connect(dbp)
    report = {'editions': [], 'template_text_ignored': Counter()}
    for ed, fen, far in con.execute('SELECT edition_date,file_en,file_ar FROM editions ORDER BY 1').fetchall():
        d = ed.replace('-', '')
        for lang, fn in (('EN', fen), ('AR', far)):
            p = glob.glob(os.path.join(src, '**', d, fn), recursive=True)[0]
            frags = deck_fragments(p)
            where = {t: w for _, t, w in frags}
            deck = Counter(t for _, t, _ in frags)
            db = Counter(db_fragments(con, ed, lang))
            missing = deck - db
            extra = db - deck
            real_missing = Counter()
            for t, n in missing.items():
                if any(r.search(t) for r in TPL):
                    report['template_text_ignored'][t] += n
                else:
                    real_missing[t] += n
            def near(t, pool):
                m = difflib.get_close_matches(t, list(pool), n=1, cutoff=0.6)
                return m[0] if m else None
            report['editions'].append({
                'edition': ed, 'lang': lang, 'deck_pieces': sum(deck.values()), 'db_pieces': sum(db.values()),
                'missing': [{'text': t, 'times': n, 'where': where.get(t), 'closest_in_db': near(t, extra)} for t, n in real_missing.items()],
                'extra': [{'text': t, 'times': n, 'closest_in_deck': near(t, missing)} for t, n in extra.items()],
                'match': not real_missing and not extra})
    report['template_text_ignored'] = dict(report['template_text_ignored'].most_common())
    eds = {}
    for e in report['editions']:
        eds.setdefault(e['edition'], []).append(e['match'])
    report['summary'] = {'editions': len(eds), 'editions_full_match': sum(all(v) for v in eds.values()),
                         'decks': len(report['editions']), 'decks_full_match': sum(e['match'] for e in report['editions'])}
    json.dump(report, open(outp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(report['summary'])


if __name__ == '__main__':
    main(*sys.argv[1:4])
