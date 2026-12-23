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


def source_names(text):
    """(approved names, what else was written) from a read's "sources used". Only a name in ORDER may be printed on a slide; a
    note such as "IMF ARC unreadable" is not a source (Atif, 22 Dec 2026: such wording was never approved)."""
    ok, rest = set(), []
    for part in re.split(r'[,;|]', re.sub(r'\([^)]*\)', '', text or '')):
        part = part.strip()
        name = next((s for s in ORDER if part.lower() in (s.lower(), s.lower() + ' arc')), None)
        if name: ok.add(name)
        elif part and part != 'TK': rest.append(part)
    return ok, rest


def files(folder):
    n = lambda p: int((re.search(r'-(\d+)\.json$', p) or [0, 1])[1])
    return sorted((p for p in glob.glob(os.path.join(glob.escape(folder), 'calendar-extract*.json'))
                   if re.search(r'calendar-extract(-\d+)?\.json$', p)), key=n)


NOT_SERIES = {'fomc statement'}                     # TREE L3.1: ran once (29 Jul 2026), an error, not a series


def series_key(name):
    """One key per release series, whatever wording a past edition or investing.com used: 'US EIA Weekly Report on Crude
    Oil Inventories', 'US Crude Oil Inventories' -> 'eia crude oil inventories'; 'US Atlanta Fed GDPNow (Q4)',
    '(3Q26)' -> 'atlanta fed gdpnow'. MoM and YoY stay apart (Import Price Index (MoM) is not (YoY))."""
    n = re.sub(r'\s*\((?:\dQ\d{2}|Q[1-4])\)\s*$', '', release(name)).lower()
    n = re.sub(r'^(us|ksa)\s+', '', n)
    # only the headline stock figure: Cushing stocks, imports and refinery runs are other series and never ran (Atif, 23 Dec 2026:
    # any name with "crude" counted as this one, so three rows that never ran reached the 23 Dec decks)
    if 'crude' in n and re.search(r'inventor|stock', n) and 'cushing' not in n:
        return ('api' if 'api' in n else 'eia') + ' crude oil inventories'
    n = re.sub(r'\b(weekly|report|on)\b', ' ', n)
    return re.sub(r'\s+', ' ', n).strip()


def history_series(db=None):
    """{series key: (editions, last edition, the name it ran under last)} for every US release in the calendar history."""
    import history
    out = {}
    for r in history.calendar('economic', db=db):
        k = series_key(r['event_en'])
        if r['event_en'].startswith('KSA') or k in NOT_SERIES: continue
        n, _, _ = out.get(k, (0, '', ''))
        out[k] = (n + 1, r['edition_date'], r['event_en'])
    return out


def dividends(path=None):
    """The Tadawul dividend register (dmw/data/dividends.csv, saved by dmw/readers/tadawul_dividends_save.py)."""
    path = path or os.path.join(HERE, 'data', 'dividends.csv')
    return list(csv.DictReader(open(path, encoding='utf-8'))) if os.path.exists(path) else []


def confirm_dividends(events, register=None, say=print):
    """TREE L2.5 (Saad, 17 Dec 2026): a cash dividend row read from Argaam only is checked against Tadawul's own dividend
    announcement in the register, by company code and the row's date (eligibility or distribution, by its type).
    Found: the row is confirmed, its source names the announcement, and Tadawul's dividend per share wins (L2.4).
    Not found: the row stays, with an ALERT to check it on Tadawul. Returns True when a row was confirmed this way."""
    reg = dividends() if register is None else register
    hit = False
    for e in events:
        t = e['type'].lower()
        if 'dividend' not in t or 'cash' not in t or re.match(r'\s*Tadawul', e['source']):
            continue                                                   # not a cash dividend, or read from Tadawul already
        col = 'distribution' if 'distribut' in t else 'eligibility' if 'eligib' in t else ''
        found = [r for r in reg if col and r['code'] == e['code'] and r[col] == e['date']]
        if not found:
            say(f"Event calendar: {e['company_en']} ({e['code']}) {e['type']} on {e['date']} is not in the Tadawul dividend "
                f"register (dmw/data/dividends.csv): check it on Tadawul before it runs")
            continue
        r = next((r for r in found if r['dps'] and e['sar_per_share'] and float(r['dps']) == float(e['sar_per_share'])), found[0])
        if r['dps'] and e['sar_per_share'] and float(r['dps']) != float(e['sar_per_share']):
            say(f"Event calendar: {e['company_en']} ({e['code']}) SAR {e['sar_per_share']}/sh as read, Tadawul announcement "
                f"{r['an_id']} says SAR {r['dps']}/sh: Tadawul's figure is used (L2.4)")
            e['event_en'] = e['event_en'].replace(f"(SAR {fmt.num(float(e['sar_per_share']), 2)}/sh)", f"(SAR {fmt.num(float(r['dps']), 2)}/sh)")
            e['sar_per_share'] = r['dps']
        e['source'] += (f"; confirmed by Tadawul announcement {r['an_id']} ({r['listed']}): SAR {r['dps']}/sh, eligibility "
                        f"{r['eligibility'] or '-'}, distribution {r['distribution'] or '-'} {r['url']}")
        hit = True
    return hit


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
            # an empty list counts as "nothing that day" only with the sources that were read named; otherwise it is "not read" (23 Dec
            # 2026: the event sources were not read, the list was saved empty, and the calendar went out blank with no retry)
            if src in ('', 'TK') and not d[kind]: continue
            cx['read'][kind] = True
            cx[kind] += [dict(r) for r in d[kind]]
            if src in ('', 'TK') and d[kind]:
                src = ', '.join(s for s in ORDER if s.lower() in (str(d.get('source', '')) + json.dumps(d[kind])).lower())
            # ERRONEOUS AND DEPRECATED (Atif, 22 Dec 2026), from commit 2425bb2, 15 Dec 2026. Do not bring back:
            #     used[kind] |= {s.strip() for s in src.split(',') if s.strip()}
            #     sorted(used[kind], key=lambda s: (ORDER.index(s) if s in ORDER else 99, s))
            # It took every piece between commas as a source name and kept unknown ones (the 99), so a reader's note was
            # printed on slide 2 of the 22 Dec decks: "GASTAT; IMF ARC unreadable, Investing.com (US + KSA)".
            # Use source_names(): approved names only.
            names, rest = source_names(src)
            used[kind] |= names
            if rest: left.append(f'{kind} calendar, note in the source field, not printed: ' + '; '.join(rest))
    co = {r['Code']: r for r in csv.DictReader(open(os.path.join(HERE, 'data', 'companies.csv'), encoding='utf-8'))}
    for e in cx['event']:
        for k in ('code', 'market', 'type', 'sar_per_share', 'source'): e[k] = str(e.get(k) or '')
        for k, col in (('company_en', 'Long Name - English'), ('company_ar', 'Long Name - Arabic')):
            if not e.get(k):
                e[k] = co.get(e['code'], {}).get(col) or 'TK'
                if e[k] == 'TK': say(f"Event calendar: no {'Arabic' if k.endswith('ar') else 'English'} name for code {e['code'] or '(none)'} ({e['type']}); it stays TK")
        if not e.get('event_en'): e['event_en'] = e['type'] + (f" (SAR {e['sar_per_share']}/sh)" if e['sar_per_share'] else '')
        e['event_en'] = re.sub(r'\(SAR ([\d,]*\.?\d+)/sh\)', lambda m: f"(SAR {fmt.num(float(m[1].replace(',', '')), 2)}/sh)", e['event_en'])
    if confirm_dividends(cx['event'], say=say):
        used['event'].add('Tadawul')
    for r in cx['economic']:
        r['name_en'] = release(r['name_en']); r.setdefault('time', ''); r.setdefault('rule', '')
        api = r['name_en'].startswith('US API Weekly')                         # L3.3: always "-"
        r['prior'] = '-' if api else figure(r.get('prior')) or '-'; r['estimate'] = '-' if api else figure(r.get('estimate')) or '-'   # L3.7
    hist, kept = history_series(), []
    for r in cx['economic']:                                                   # L3.1: a US release goes in only if its
        if r['name_en'].startswith('KSA'):                                     # series ran before; stars are not used
            kept.append(r); continue
        h = hist.get(series_key(r['name_en']))
        if not h:
            left.append(f"{r['name_en']} ({r['date']}): not in the calendar history (L3.1)"); continue
        r['rule'] = f"L3.1 in the calendar history: {h[0]} editions, last {h[1]} as {h[2]}" + (f"; {r['rule']}" if r['rule'] else '')
        kept.append(r)
    cx['economic'] = kept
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
        if kind == 'economic' and cx[kind] and 'Investing.com' in used[kind] and not any(r['name_en'].startswith('KSA') for r in cx[kind]):
            used[kind] = {'Investing.com'}                                     # B4.8: US rows only; the Saudi sources had nothing that day
        cx['sources_used'][kind] = ', '.join(sorted(used[kind], key=ORDER.index)) or 'TK'
        if not cx['read'][kind]: say(f"{'Event' if kind == 'event' else 'Economic'} calendar not read yet: its rows stay TK")
    cx['economic'].sort(key=lambda r: not r['name_en'].startswith('KSA'))      # L3.5: Saudi first, then as read
    import calendar_check                                                      # L5: every row against past editions
    m = re.search(r'\d{4}-\d{2}-\d{2}', os.path.basename(os.path.normpath(folder)))
    calendar_check.run(cx, m[0] if m else None, dividends(), say)
    cx['source'], cx['left_out'] = ' | '.join(filter(None, text)), ' | '.join(left)
    return cx
