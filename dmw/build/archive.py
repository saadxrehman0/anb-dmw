"""Archive CSV for one market date (TREE glossary "Archive", E1 Other rules; Saad, 10 Dec 2026):
every value the run read that day, one row per value, as dmw/extracts/<market date>/archive.csv with
columns file, source, page, time_read, item, value. Pages are never kept, only their values.

Reads every saved extract in the day's folder (.json, .csv, .txt; the Bloomberg .xlsx is read through
its extract). source = the extract's own "source"/"read" note; page = the first URL or file name in it;
time_read = the first clock time in it (blank when the note has none). item = the key path of the value.
Rewritten each run from the extracts, so it always matches them.
Usage: python3 dmw/build/archive.py <market date YYYY-MM-DD>"""
import csv, json, os, re, sys

M = sys.argv[1]
D = f'dmw/extracts/{M}'
OUT = f'{D}/archive.csv'
NOTE_KEYS = ('source', 'read', 'note', 'sources_used')
URL = re.compile(r'(https?://\S+?|[\w.-]+\.(?:html|xlsx|csv|aspx))(?=[\s,;)]|$)')
TIME = re.compile(r'(\d{1,2}:\d{2}(?:\s*[AP]M)?(?:\s*PKT)?|\d{1,2}\s*[AP]M\s*PKT)')


def meta(note):
    note = ' '.join(str(note).split())
    u, t = URL.search(note), TIME.search(note)
    return note, (u.group(1) if u else ''), (t.group(1) if t else '')


def leaves(x, path=''):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, f'{path}.{k}' if path else str(k))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from leaves(v, f'{path}[{i}]')
    else:
        yield path, x


rows = []
for f in sorted(os.listdir(D)):
    p = f'{D}/{f}'
    if f == 'archive.csv' or not os.path.isfile(p) or f.endswith(('.xlsx', '.pptx')):
        continue
    if f.endswith('.json'):
        d = json.load(open(p, encoding='utf-8'))
        note = ' '.join(str(d.get(k, '')) for k in NOTE_KEYS if isinstance(d, dict) and k in d) if isinstance(d, dict) else ''
        src, page, t = meta(note or f)
        if isinstance(d, dict) and d.get('page'):       # saved by dmw/readers/save_extract.py: explicit fields
            page, t = d['page'], d.get('time_read', t)
        for item, v in leaves(d):
            if item.split('.')[0].split('[')[0] in NOTE_KEYS + ('page', 'time_read', 'machine'):
                continue
            rows.append((f, src, page, t, item, '' if v is None else v))
    elif f.endswith('.csv'):
        side = f'{p[:-4]}.source.txt'
        src, page, t = meta(open(side, encoding='utf-8').read() if os.path.exists(side) else f)
        for i, r in enumerate(csv.reader(open(p, encoding='utf-8-sig'))):
            if i == 0:
                head = r
                continue
            key = r[0] if r else str(i)
            for h, v in zip(head[1:], r[1:]):
                rows.append((f, src, page, t, f'{key}.{h}', v))
    else:   # .txt notes and page-text extracts, and extensionless files: first line is the note
        if f.endswith('.source.txt'):
            continue
        lines = open(p, encoding='utf-8').read().splitlines()
        src, page, t = meta(lines[0] if lines else f)
        for i, line in enumerate(lines[1:] if len(lines) > 1 else lines, 1):
            if line.strip():
                rows.append((f, src, page, t, f'line {i}', line.strip()))

# A refreshed read of the same page is saved as <name>-2, -3 ... (save_extract.py). Keep a value once, at its first
# read: the same item with the same value in a later read of that page is not written again (audit B-17).
import re as _re
_seen, _rows = set(), []
_files = {r[0] for r in rows}
for r in rows:
    b = _re.sub(r'-\d+(\.\w+)$', r'\1', r[0])
    k = (b if b in _files else r[0], r[4], str(r[5]))             # only a true refresh: the first read's file exists
    if k not in _seen:
        _seen.add(k); _rows.append(r)
rows = _rows
with open(OUT, 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\r\n')
    w.writerow(('file', 'source', 'page', 'time_read', 'item', 'value'))
    w.writerows(rows)
print(f'archive {OUT}: {len(rows)} values from {len({r[0] for r in rows})} extracts')
