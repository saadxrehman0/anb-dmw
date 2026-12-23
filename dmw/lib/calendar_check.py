"""History check on every calendar row before it reaches a deck (TREE L5; Atif, 22 Dec 2026: "this need to be made a rule
similar to the news rule"). calendars.load() runs it on every row, so no deck, page or ranking sees an unchecked one.
Past rows: the calendar table of the history database, then the run's own saved reads of the sessions after it.
Event rows:
  1. names     the company's Arabic and English names are ones printed before;
  2. wording   the event, without its amount, has run before;
  3. amount    a cash dividend carries SAR per share. Missing: filled when past editions and Tadawul's register give exactly
               one figure for that dividend. Different from the figure already printed for it: ALERT;
  4. date      the same company, event and amount already ran under another date: ALERT.
Economic rows:
  5. name      the wording last printed for that release;
  6. unit      Prior and Estimate carry the unit (K, M, B, %, none) they always had;
  7. size      Prior is not far outside every figure printed for that release (more than one full range beyond it).
Status: PASS, FILLED (an amount added, with its source) or CHECK (an ALERT; the row stays, a person decides).
Usage: python3 dmw/lib/calendar_check.py <market date>     today's rows and their results
       python3 dmw/lib/calendar_check.py backtest          every past row against only the editions before it"""
import datetime as dt, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
AMT = re.compile(r'\s*\(SAR ([\d,]*\.?\d+)/(?:sh|unit)\)')
DAYS = 60                                                                    # eligibility to distribution of one dividend
day = lambda s: dt.date.fromisoformat(s[:10])
norm = lambda s: re.sub(r'[\W_]+', ' ', str(s or '')).strip().lower()


def amount(text):
    m = AMT.search(text or '')
    return round(float(m[1].replace(',', '')), 4) if m else None


def base(text):
    return norm(re.sub(r'\([^)]*\)', '', text or ''))


def unit(v):
    m = re.fullmatch(r'[-+]?[\d,]*\.?\d+\s*([KMBT%]?)', str(v or '').strip())
    return m[1] if m else None


def value(v):
    m = re.match(r'[-+]?[\d,]*\.?\d+', str(v or '').strip())
    return float(m[0].replace(',', '')) if m else None


def past_rows(before=None, db=None):
    """Every calendar row printed, or read by the run after the database ends, before this market date."""
    import history
    out = [dict(r) for k in ('event', 'economic') for r in history.calendar(k, db=db)]
    last = max((r['edition_date'] for r in out), default='')
    root = os.path.join(HERE, '..', 'extracts')
    for p in sorted(glob.glob(os.path.join(root, '*', 'calendar-extract*.json'))):
        d = os.path.basename(os.path.dirname(p))
        if d < last or (before and d >= before):
            continue
        j = json.load(open(p, encoding='utf-8')); rows = j.get('rows') if isinstance(j.get('rows'), dict) else j
        for r in rows.get('event') or []:
            sar = str(r.get('sar_per_share') or '')
            out.append({'edition_date': d, 'kind': 'event', 'event_date': r['date'], 'company_en': r.get('company_en') or '', 'company_ar': r.get('company_ar') or '',
                        'event_en': r.get('event_en') or r.get('type', '') + (f' (SAR {float(sar):.2f}/sh)' if re.fullmatch(r'[\d.]+', sar) else ''), 'read': True})
    return [r for r in out if not before or r['edition_date'] <= before]


def check_event(r, past, register=()):
    """(status, notes); fills r's amount when history and the register agree on one figure."""
    ev = [p for p in past if p['kind'] == 'event']; bad, ok, filled = [], [], False
    en, ar = norm(r['company_en']), norm(r.get('company_ar'))
    mine = [p for p in ev if norm(p['company_en']) == en or (ar and norm(p['company_ar']) == ar)]
    shown = [p for p in mine if not p.get('read')]
    if shown:
        p = shown[-1]
        for k, name in (('company_en', 'English'), ('company_ar', 'Arabic')):
            if norm(r.get(k)) not in {norm(x[k]) for x in shown}:
                bad.append(f'{name} name was "{p[k]}" on {p["edition_date"]}, now "{r.get(k)}"')
        ok.append(f'{len(shown)} past row(s) for this company, last {p["edition_date"]}')
    else:
        ok.append('company not in a past calendar')
    b = base(r['event_en']); n = sum(base(p['event_en']) == b and not p.get('read') for p in ev)
    (ok if n else bad).append(f'wording ran {n} times' if n else f'wording never ran: "{r["event_en"]}"')
    if 'dividend' in b and ('cash' in b or 'eligib' in b or 'distribut' in b):
        now = amount(r['event_en'])
        near = [(p, amount(p['event_en'])) for p in mine if 'dividend' in base(p['event_en']) and amount(p['event_en']) is not None
                and 0 <= (day(r['date']) - day(p['event_date'])).days <= DAYS]
        reg = [x for x in register if r.get('code') and x['code'] == r['code'] and x.get('dps')
               and (r['date'] in (x.get('eligibility'), x.get('distribution')) or not (x.get('eligibility') or x.get('distribution')))]
        figs = {a for _, a in near} | {round(float(x['dps']), 4) for x in reg}
        src = [f'{p["edition_date"]} "{p["event_en"]}"' for p, _ in near[-2:]] + [f'Tadawul announcement {x["an_id"]}: SAR {x["dps"]}/sh' for x in reg[:1]]
        if now is None and len(figs) == 1:
            r['sar_per_share'] = f'{figs.pop():g}'; r['event_en'] += f' (SAR {float(r["sar_per_share"]):.2f}/sh)'; filled = True
            r['source'] = r.get('source', '') + '; amount from ' + '; '.join(src); ok.append(f'amount SAR {float(r["sar_per_share"]):.2f}/sh from ' + '; '.join(src))
        elif now is None:
            bad.append('no amount, and ' + (f'the sources differ: {sorted(figs)}' if figs else 'none in past editions or the register'))
        elif near and now not in {a for _, a in near}:
            bad.append(f'SAR {now:.2f}/sh now, but {src[0]} ran')
        elif near:
            ok.append(f'same amount as {near[-1][0]["edition_date"]}')
    for p in shown:
        if p['event_en'] == r['event_en'] and p['event_date'] != r['date'] and abs((day(p['event_date']) - day(r['date'])).days) <= 14:
            bad.append(f'ran on {p["edition_date"]} with the date {p["event_date"]}, now {r["date"]}')
    return ('CHECK' if bad else 'FILLED' if filled else 'PASS'), bad + ok


def check_economic(r, past, key):
    ksa = lambda n: n.startswith('KSA')                                      # 'KSA CPI' and 'US CPI' are two series
    k = key(r['name_en']); mine = [p for p in past if p['kind'] == 'economic' and key(p['event_en']) == k and ksa(p['event_en']) == ksa(r['name_en'])]; bad, ok = [], []
    if not mine:
        return 'CHECK', [f'release never ran: "{r["name_en"]}"']
    last = mine[-1]; names = {norm(p['event_en']) for p in mine}
    ok.append(f'ran {len(mine)} times, last {last["edition_date"]}')
    if norm(r['name_en']) not in names: bad.append(f'wording never ran, last "{last["event_en"]}"')
    for f in ('prior', 'estimate'):
        u = unit(r.get(f)); seen = {unit(p[f]) for p in mine} - {None}
        if u is not None and seen and u not in seen: bad.append(f'{f} {r[f]} has another unit than before ({last[f]})')
    v = value(r['prior']) if unit(r.get('prior')) is not None else None
    old = [value(p[f]) for p in mine for f in ('prior', 'estimate') if unit(p[f]) is not None and unit(p[f]) == unit(r['prior'])]
    if v is not None and len(old) >= 4:
        lo, hi = min(old), max(old); w = hi - lo
        if not lo - w <= v <= hi + w: bad.append(f'prior {r["prior"]} is far outside every figure printed for it ({lo:g} to {hi:g})')
        else: ok.append(f'prior {r["prior"]} against {lo:g} to {hi:g} before')
    return ('CHECK' if bad else 'PASS'), bad + ok


def house_wording(r, past, key):
    """A release that ran before under other words takes the words it last ran under (Atif, 23 Dec 2026: the wording must follow history)."""
    ksa = r['name_en'].startswith('KSA'); k = key(r['name_en'])
    mine = [p['event_en'] for p in past if p['kind'] == 'economic' and key(p['event_en']) == k and p['event_en'].startswith('KSA') == ksa]
    if mine and norm(r['name_en']) not in {norm(x) for x in mine}:
        r['rule'] = f"{r.get('rule', '')}; read as \"{r['name_en']}\", house wording used"; r['name_en'] = calendars_release(mine[-1])


def calendars_release(name):
    import calendars
    return calendars.release(name)


def run(cx, before=None, register=(), say=print, past=None):
    """Check every row of a loaded calendar; the result goes into the row ('check') and into cx['check']."""
    import calendars
    past = past_rows(before) if past is None else past; cx['check'] = []
    for kind in ('event', 'economic'):
        for r in cx[kind]:
            if kind == 'economic': house_wording(r, past, calendars.series_key)
            st, notes = check_event(r, past, register) if kind == 'event' else check_economic(r, past, calendars.series_key)
            name = f"{r['company_en']}: {r['event_en']}" if kind == 'event' else r['name_en']
            r['check'] = st; cx['check'].append(f'{st:6} {kind:8} {name} | ' + '; '.join(notes))
            if st == 'CHECK': say(f'Calendar history check, {name}: ' + '; '.join(notes))
    return cx


if __name__ == '__main__':
    import calendars
    if sys.argv[1:] == ['backtest']:
        rows = [r for r in past_rows() if not r.get('read')]; eds = sorted({r['edition_date'] for r in rows}); n = c = 0; why = {}
        for e in eds[len(eds) // 2:]:                                        # the first half is the history to compare with
            old = [r for r in rows if r['edition_date'] < e]
            for r in (x for x in rows if x['edition_date'] == e):
                x = dict(r, date=r['event_date'], name_en=r['event_en'], source='')
                st, notes = check_event(x, old) if r['kind'] == 'event' else check_economic(x, old, calendars.series_key)
                n += 1
                if st == 'CHECK':
                    c += 1; t = re.sub(r'[\d"].*', '', notes[0]).strip(); why.setdefault(t, []).append(f"{e} {r['company_en'] or ''} {r['event_en']}: {notes[0]}")
        print(f'{n} past rows checked, {c} flagged')
        for t, x in sorted(why.items(), key=lambda i: -len(i[1])): print(f'  {len(x):3} {t}\n        ' + '\n        '.join(x[-2:]))
    else:
        cx = calendars.load(os.path.join(HERE, '..', 'extracts', sys.argv[1]), lambda m: None)
        print('\n'.join(cx['check']))
