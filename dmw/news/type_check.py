"""Type checks on every triaged news item, in code (TREE C1.1, C1.15, C2.1, C2.7; Atif, 22 Dec 2026: "I need fixes made to the
repo as to not make the same mistake again"). The 22 Dec edition ran a court order, a court ruling and new CMA rules in
Corporate, and left out the week's foreign net sales. The rules were only in the writers' instructions; these run in code:
  1. court      court, lawsuit, enforcement and liquidation news goes to Left out. The team ran 6 of about 22 such stories
                filed on Tadawul from 15 Jul to 13 Dec 2026; none of the 4 rulings against a company, none of the small wins.
  2. CMA rules  new or draft market-wide rules of the Capital Market Authority go to Left out: 0 of the 3 found after 5 Oct
                2026 ran, and none ever ran in Economic. CMA statistics, and approvals for one listed company, are not touched.
  3. regulator  any other market-wide regulator or ministry action drafted in Corporate moves to Economic, topic 1 (C2.2, C5.3).
  4. flows      the week's foreign net sales or purchases, and non-institutional foreign ownership, always run first in
                Corporate (D2 group 1). Left out without having run already = the writing gate fails until it is written.
The team can still add an item under 1 or 2: its words are in changes.txt (TREE G3) and the row's reason is "team: <those words>".
rank.py calls apply() and week_alert(); writing_gate.py calls flows().
Usage: python3 dmw/news/type_check.py backtest      what 1 to 3 would do to every past final"""
import csv, datetime as dt, os, re, sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'dmw', 'news')); import history_check  # noqa: E402

COURT = re.compile(r'(?<!Business )\bCourts?\b(?! project)|\bcourt (?:ruling|decision|order|judge?ment)|\blawsuit|\bjudge?ment\b|\blitigation\b|'
                   r'\barbitration\b|\benforcement (?:order|application)|\bletter of demand|\bliquidation proceedings|\b(?:preliminary|final) ruling', re.I)
CMA = re.compile(r"^(?:The |Saudi Arabia.s )*(?:Capital Market Authority|CMA)(?:.s)?(?: \(CMA\))?(?:.s)?(?: board)? "
                 r"(?:has |have |also )?(approv|requir|invit|call|urg|mandat|amend|issu|propos|circulat|seek|sought|launch|adopt|oblig)\w*", re.I)
REGULATOR = re.compile(r"^(?:The |Saudi Arabia.s |Saudi )*(?:[A-Z][\w&-]* |and |of |for |the |, )*?(?:Authority|Ministry|Minister|Cabinet|Central Bank)\b")
LISTED = re.compile(r'\([A-Z0-9]{2,10} AB\)')
FLOW = re.compile(r'foreign (?:institution|investor)\w*.*\bnet (?:sell|buy|sale|purchas)|\bnet (?:sell|buy|sale|purchas)\w*.*foreign (?:institution|investor)', re.I)
OWN = re.compile(r'non-institutional foreign', re.I)
AMOUNT = re.compile(r'SAR\s*([\d,]+(?:\.\d+)?)\s*(mn|bn|million|billion|M|B)\b')
NO_SOURCE = 'source would not open'                                         # the one way past flows(): it is an ALERT, not silence


def first(t):
    return re.split(r'(?<!Co)(?<!Ltd)(?<!Bros)\.\s', t or '')[0]


def court(r):
    """The item is about a case: its type, its source title, or its first sentence says so."""
    return r.get('type_code') == 'legal_dispute' or bool(COURT.search(r.get('title') or '') or COURT.search(first(r.get('text_en'))))


def cma_rules(r):
    t = r.get('text_en') or r.get('title') or ''
    return bool(CMA.search(t)) and not LISTED.search(first(t)) and not re.search(r'offer units|public offering|\bFund to the public', first(t))


def is_flow(t):
    return bool(FLOW.search(t or '') or OWN.search(t or '')) and not re.search(r'\bNomu\b', first(t))


def asked(r, words):
    """The team asked for this item: the reason quotes a line that is really in changes.txt."""
    m = re.match(r'team:\s*(.{8,})', r.get('reason') or '')
    return bool(m) and m.group(1).strip().lower() in (words or '').lower()


def changes(ed):
    p = os.path.expanduser(f'~/dmw-work/{ed}/changes.txt')
    return open(p, encoding='utf-8', errors='replace').read() if os.path.exists(p) else ''


def apply(items, words=''):
    """Corrects the triaged rows in place, 1 to 4 above. Returns one line per correction."""
    out = []
    for r in items:
        if r.get('triage') != 'in':
            continue
        head = (r.get('text_en') or r.get('title') or '')
        if is_flow(first(head)) and r['section'] == 'Corporate':
            r['group'] = '1'
        elif court(r) and r['section'] == 'Corporate' and not asked(r, words):
            r.update(triage='left out', reason='court or legal news: left out unless the team asks for it (C1.15)')
            out.append(f"type check: {r['id']} left out, court or legal news: {r['title'][:90]}")
        elif cma_rules(r) and not asked(r, words):
            r.update(triage='left out', reason='CMA market-wide rules: left out unless the team asks for it (C1.17)')
            out.append(f"type check: {r['id']} left out, CMA market-wide rules: {r['title'][:90]}")
        elif r['section'] == 'Corporate' and r.get('type_code') == 'regulator_action' and REGULATOR.search(head) and not LISTED.search(head[:200]):
            r.update(section='Economic', topic='1', group='')
            out.append(f"type check: {r['id']} moved to Economic, a market-wide regulator action (C2.2): {r['title'][:90]}")
    return out


def figures(t):
    """The figures that tell one week's item from another: SAR amounts in mn, and percentages."""
    big = {'bn': 1000, 'billion': 1000, 'B': 1000}
    return {('SAR', round(float(n.replace(',', '')) * big.get(u, 1), 1)) for n, u in AMOUNT.findall(t or '')} | \
           {('%', float(p)) for p in re.findall(r'(\d+\.\d+)%', t or '')}


def ran(title, past):
    """The edition this item ran in, by its figure, or None. past = history_check.history rows, oldest first."""
    f = figures(title); eds = sorted({p[0] for p in past})[-history_check.WINDOW:]
    return next((ed for ed, _, t in reversed(past) if ed in eds and is_flow(t) and f & figures(t)), None)


def flows(items, candidates, past):
    """(failures, alerts): a weekly foreign item the run found and neither wrote nor saw run before. One a day is enough:
    the team never ran net sales and ownership in one edition."""
    rows = [r for r in items if is_flow(r.get('title'))]
    known = {r.get('url') for r in items}
    rows += [dict(c, id='not in items.csv', triage='', reason='') for c in candidates or []
             if c.get('status') == 'in' and is_flow(c.get('title')) and c.get('url') not in known]
    if any(r.get('triage') == 'in' for r in rows) or any(r.get('triage') == 'in' and is_flow(first(r.get('text_en'))) for r in items):
        return [], []
    todo = [r for r in rows if not ran(r['title'], past)]
    alerts = [f"ALERT foreign flows item not written, its page would not open: {r['title'][:90]}" for r in todo if NO_SOURCE in (r.get('reason') or '')]
    if alerts or not todo:
        return [], alerts
    r = sorted(todo, key=lambda x: not FLOW.search(x['title']))[0]            # net sales before ownership
    return [f"{r['id']}: \"{r['title']}\" ({r.get('url')}) runs first in Corporate every week and has not run yet"
            + (f"; it was left out as \"{r['reason']}\"" if r.get('reason') else '')], []


def week_alert(ed, picks, past):
    """By Tuesday's edition the week's net sales or purchases has always run (every week from 26 Oct to 15 Dec 2026)."""
    if dt.date.fromisoformat(ed).weekday() != 1:
        return []
    two = [t for e, _, t in past if e >= (dt.date.fromisoformat(ed) - dt.timedelta(days=2)).isoformat()]
    if any(FLOW.search(t or '') for t in two + [p['text_en'] for p in picks]):
        return []
    return ["ALERT this week's foreign net sales or purchases item has not run and is not in this edition: check Argaam (C2.1)"]


def backtest():
    rows = history_check.history('9999'); n = {}
    import past_items
    for ed, rs in sorted(past_items.editions().items()):
        for x in rs:
            if x['section'] not in ('Economic', 'Corporate'):
                continue
            r = dict(id=f"{ed} {x['section']} {x['position']}", triage='in', reason='', title='', section=x['section'], type_code=x['type'],
                     text_en=x['text_en'], group='', topic='')
            for line in apply([r]):
                k = 'moved' if 'moved' in line else r['reason'].split(':')[0]
                n[k] = n.get(k, 0) + 1; print(k, '|', r['id'], '|', x['text_en'][:130])
    print(len(rows), 'finals;', n)


if __name__ == '__main__':
    if sys.argv[1:] != ['backtest']:
        sys.exit(__doc__)
    sys.stdout.reconfigure(encoding='utf-8'); backtest()
