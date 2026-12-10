"""Global bullet checks (TREE F2)."""
import re, datetime as dt

def asia_day(edition_date):
    """Day phrase the Asia sentence must carry: Sunday edition -> 'on Friday', else 'on <weekday> morning'."""
    d = dt.date.fromisoformat(str(edition_date))
    return "on Friday" if d.weekday() == 6 else f"on {d.strftime('%A')} morning"

def asia_sentence(text):
    m = re.search(r'(?:^|\. )((?:However, )?Asian[^.]*|[^.]*\bAsia[^.]*)\.', text)
    return m.group(1) if m else None

def check_asia_sentence(text, edition_date):
    """Return a list of problems with the Asia sentence of a Global bullet (empty = pass)."""
    s = asia_sentence(text)
    if s is None:
        return ["no Asia sentence"]
    errs = []
    if not re.match(r'(However, )?Asian stocks\b', s):
        errs.append(f'does not open "Asian stocks": {s[:60]!r}')
    day = asia_day(edition_date)
    if day not in s:
        errs.append(f'missing "{day}": {s[:80]!r}')
    if day == "on Friday" and "morning" in s.split("on Friday", 1)[-1][:10]:
        errs.append('Sunday edition must not say "morning"')
    return errs

def asia_direction(pcts):
    """F6 direction word from the signed % moves printed in the Asia line."""
    up = any(p > 0 for p in pcts); dn = any(p < 0 for p in pcts)
    return "were mixed" if up and dn else "rose" if up else "fell" if dn else "were flat"

def check_asia_direction(text, pcts):
    s = asia_sentence(text) or ""
    want = asia_direction(pcts)
    return [] if s.startswith(f"Asian stocks {want} ") else [f'direction must be "Asian stocks {want}" for {pcts}']
