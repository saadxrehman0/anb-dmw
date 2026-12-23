"""When the news first came out (TREE B3.4, D1.3, D2; Atif, 23 Dec 2026: "approved"). A story that a second approved source
reprints is written from the higher source (B2) but keeps its place by the first publication: 23 Dec 2026, a Zawya copy at
08:04 of Arab News' 22 Dec 13:39 construction cost story had counted as the newest item and pushed another out of the deck.

times(items) -> ({id of a running item: (minutes, source, "YYYY-MM-DD HH:MM")}, [notes]) for each one with an earlier copy.
The copies are the left-out rows with a reason "same event on <source> (B3): <id of the row that runs>". A row without
the id is matched by its words; one that cannot be matched prints an ALERT.
A Tadawul filing keeps its own time (B3.1). New figures or a new development are their own story, never a "same event" row."""
import datetime as dt, re

APPROVED = ('Tadawul', 'Argaam', 'Zawya', 'Arab News')
SAME = re.compile(r'same event (?:on (Tadawul|Argaam|Zawya|Arab News)|as)\b', re.I)
COMMON = {'saudi', 'arabi', 'kingd', 'milli', 'billi', 'riyal', 'year', 'novem', 'octob', 'decem', 'septe', 'compa', 'accor', 'gener',
          'autho', 'from', 'with', 'that', 'this', 'which', 'same', 'event', 'argaa', 'zawya', 'tadaw', 'news', 'arab', 'after', '2026'}


def minutes(s, latest=False):
    """Publish time in minutes, or None. A date with no time: that day's 00:00, or its last minute with latest=True."""
    s = (s or '').strip()
    try:
        return dt.datetime.strptime(s[:16] if len(s) > 10 else s + (' 23:59' if latest else ' 00:00'), '%Y-%m-%d %H:%M').timestamp() / 60
    except ValueError:
        return None


def words(s):
    return {w[:5] for w in re.findall(r'[a-z]{4,}|\d+(?:\.\d+)?', (s or '').lower())} - COMMON


def runs_as(row, running):
    """The running item that a left-out copy belongs to: by id, by Tadawul's anId, else by words. None when unsure."""
    why = row.get('reason') or ''
    m = re.search(r'\d{4}-\d{2}-\d{2}-\d+', why)
    if m: return next((r for r in running if r['id'] == m.group(0)), None)
    m = re.search(r'anId (\d+)', why)
    if m: return next((r for r in running if f'anId={m.group(1)}&' in (r.get('url') or '') + '&'), None)
    on = SAME.search(why).group(1); mine = words((row.get('title') or '') + ' ' + why)
    score = sorted(((len(mine & words((r.get('title') or '') + ' ' + (r.get('text_en') or ''))), i) for i, r in enumerate(running)
                    if not on or (r.get('source') or '').lower() == on.lower()), reverse=True)
    if not score or score[0][0] < 3 or (len(score) > 1 and score[0][0] - score[1][0] < 2): return None
    return running[score[0][1]]


def times(items):
    running = [r for r in items if r.get('triage') == 'in']; first, notes = {}, []
    for row in items:
        why = row.get('reason') or ''
        if row.get('triage') == 'in' or row.get('source') not in APPROVED or not SAME.search(why): continue
        r = runs_as(row, running)
        if r is None:
            on = SAME.search(why).group(1)
            if on != 'Tadawul' and not re.search(r'\d{4}-\d{2}-\d{2}-\d+|anId \d+', why) and any(x.get('source') == on and x.get('section') == 'Economic' for x in running):
                notes.append(f"ALERT {row['id']} ({row['source']}) is a copy of a story on {on}, but its reason does not name the row that runs: first publication time not used")
            continue
        if r.get('source') == 'Tadawul': continue
        t, own = minutes(row.get('published_pkt'), latest=True), minutes(r.get('published_pkt'))
        if t is None or own is None or t >= own or (r['id'] in first and first[r['id']][0] <= t): continue
        first[r['id']] = (t, row['source'], row['published_pkt'])
    for i, (_, src, when) in first.items():
        r = next(x for x in running if x['id'] == i)
        notes.append(f"first out: {i} ({r['source']} {r['published_pkt']}) ranked by {src}'s copy of {when} (B3.4)")
    return first, notes
