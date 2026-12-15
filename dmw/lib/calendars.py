"""The day's two calendars, from everything the run saved (TREE L). One loader for build.py, build_ar.py and rank.py.

save_extract.py never overwrites: each read is its own file (calendar-extract.json, -2, -3 ...), the rows inside "rows".
On 15 Dec 2026 the US releases were in the first file and the events in the second; the build opened only the first and
stopped with KeyError 'event'. load() joins them all:
  - a row read twice is kept once (the first read; a different figure in a later read is an ALERT);
  - each calendar shows one day, the earliest read (L1.2);
  - release names without their period, EIA and API under their usual names, K/M/B and % at one decimal (L3.3, L4.3, L4.4);
  - a company name that was not read comes from companies.csv by code; no name at all is TK, with an ALERT;
  - a calendar that no file holds is "not read": its rows stay TK, with an ALERT. It is never shown as an empty day.
Usage: cx = calendars.load('dmw/extracts/<market date>/', alert)"""
import csv, glob, json, os, re
import fmt

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PERIOD = r'\s*\((?:(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*|Q[1-4])\.?(?:\s*\d{2,4})?\)\s*(?:[PFR]|Prel\.?|Final|Flash)?\s*$'
SAME = {'US Crude Oil Inventories': 'US EIA Crude Oil Inventories',          # investing.com's name -> the history's
        'US API Weekly Crude Oil Stock': 'US API Weekly Report on Crude Oil Inventories'}
ORDER = ['Tadawul', 'GASTAT', 'SAMA', 'IMF', 'Argaam', 'Investing.com']
SRC_AR = {'Tadawul': 'تداول', 'Argaam': 'أرقام', 'GASTAT': 'الهيئة العامة للإحصاء', 'Investing.com': 'إنفستينغ.كوم',
          'SAMA': 'البنك المركزي السعودي', 'IMF': 'صندوق النقد الدولي', 'GASTAT, Investing.com': 'الهيئة العامة للإحصاء، وإنفستينغ.كوم'}


def release(name):
    n = re.sub(PERIOD, '', re.sub(r'\s+', ' ', str(name)).strip())
    return SAME.get(n, n)


def figure(v):
    """'2.360M' -> '2.4M', '-0.700M' -> '-0.7M', '181K' -> '181.0K', '5.441%' -> '5.4%'. Anything else as read."""
    v = str(v or '').strip().replace('−', '-')
    m = re.fullmatch(r'([-+]?[\d,]*\.?\d+)([KMBT%]?)', v)
    if not m or not (m.group(2) or re.search(r'\.\d\d', v)):
        return v
    return fmt.num(float(m.group(1).replace(',', '')), 1) + m.group(2)


def source_ar(en):
    return SRC_AR.get(en) or '، '.join(SRC_AR.get(p, p) for p in en.split(', '))


def files(folder):
    n = lambda p: int((re.search(r'-(\d+)\.json$', p) or [0, 1])[1])
    return sorted((p for p in glob.glob(os.path.join(glob.escape(folder), 'calendar-extract*.json'))
                   if re.search(r'calendar-extract(-\d+)?\.json$', p)), key=n)


def load(folder, say=print):
    cx = {'source': '', 'event': [], 'economic': [], 'left_out': '', 'sources_used': {}, 'read': {'event': False, 'economic': False}}
    used, text, left = {'event': set(), 'economic': set()}, [], []
    for p in files(folder):
        d = json.load(open(p, encoding='utf-8'))
        rows = d.get('rows') if isinstance(d.get('rows'), dict) else {}
        d = {**d, **rows}
        text.append(str(d.get('source', '')))
        if d.get('left_out'): left.append(str(d['left_out']))
        for kind in used:
            if not isinstance(d.get(kind), list): continue
            src = str((d.get('sources_used') or {}).get(kind, '')).strip()
            if src == 'TK' and not d[kind]: continue                          # "could not be read", not "nothing that day"
            cx['read'][kind] = True
            cx[kind] += [dict(r) for r in d[kind]]
            if src in ('', 'TK') and d[kind]:
                src = ', '.join(s for s in ORDER if s.lower() in (str(d.get('source', '')) + json.dumps(d[kind])).lower())
            used[kind] |= {s.strip() for s in src.split(',') if s.strip()}
    co = {r['Code']: r for r in csv.DictReader(open(os.path.join(HERE, 'data', 'companies.csv'), encoding='utf-8'))}
    for e in cx['event']:
        for k in ('code', 'market', 'type', 'sar_per_share', 'source'): e[k] = str(e.get(k) or '')
        for k, col in (('company_en', 'Long Name - English'), ('company_ar', 'Long Name - Arabic')):
            if not e.get(k):
                e[k] = co.get(e['code'], {}).get(col) or 'TK'
                if e[k] == 'TK': say(f"Event calendar: no {'Arabic' if k.endswith('ar') else 'English'} name for code {e['code'] or '(none)'} ({e['type']}); it stays TK")
        if not e.get('event_en'): e['event_en'] = e['type'] + (f" (SAR {e['sar_per_share']}/sh)" if e['sar_per_share'] else '')
        e['event_en'] = re.sub(r'\(SAR ([\d,]*\.?\d+)/sh\)', lambda m: f"(SAR {fmt.num(float(m[1].replace(',', '')), 2)}/sh)", e['event_en'])
    for r in cx['economic']:
        r['name_en'] = release(r['name_en']); r.setdefault('time', ''); r.setdefault('rule', '')
        api = r['name_en'].startswith('US API Weekly')                         # L3.3: always "-"
        r['prior'] = '-' if api else figure(r.get('prior')); r['estimate'] = '-' if api else figure(r.get('estimate')) or '-'   # L3.7
    for kind, key, show in (('event', lambda r: (r['date'], r['code'] or r['company_en'], r['event_en']), ()),
                            ('economic', lambda r: (r['date'], r['name_en'].lower()), ('prior', 'estimate'))):
        kept = {}
        for r in cx[kind]:
            o = kept.setdefault(key(r), r)
            for f in show:
                if o is not r and o[f] != r[f]: say(f"{r['name_en']} read twice with a different {f}: {o[f]!r} kept, then {r[f]!r}; check it")
        day = min((r['date'] for r in kept.values()), default='')
        cx[kind] = [r for r in kept.values() if r['date'] == day]
        later = len(kept) - len(cx[kind])
        if later: left.append(f'{later} {kind} rows after {day} (L1.2: one day per calendar)')
        cx['sources_used'][kind] = ', '.join(sorted(used[kind], key=lambda s: (ORDER.index(s) if s in ORDER else 99, s))) or 'TK'
        if not cx['read'][kind]: say(f"{'Event' if kind == 'event' else 'Economic'} calendar not read yet: its rows stay TK")
    cx['economic'].sort(key=lambda r: not r['name_en'].startswith('KSA'))      # L3.5: Saudi first, then as read
    cx['source'], cx['left_out'] = ' | '.join(filter(None, text)), ' | '.join(left)
    return cx
