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

def check_small_moves(text):
    """F5: 2-decimal moves must be <= 0.05% and read 'marginally by x.xx%'; never 0.0%."""
    errs = []
    if re.search(r'(?<![\d.])0\.0%', text):
        errs.append("prints 0.0%")
    for m in re.finditer(r'(\d+\.\d\d)%', text):
        v = float(m.group(1)); pre = text[max(0, m.start()-15):m.start()]
        if v > 0.05: errs.append(f"{m.group(0)} has 2 decimals but is above 0.05%")
        elif v == 0: errs.append("0.00% must read 'was flat'")
        elif not pre.endswith("marginally by "): errs.append(f"{m.group(0)} lacks 'marginally by'")
    for m in re.finditer(r'(?<![\d.])(\d+\.\d)%', text):
        if float(m.group(1)) < 0.1: errs.append(f"{m.group(0)} should be 2 decimals")
    return errs

def check_us_opening(text):
    """F2: a bullet with a US sentence opens 'U.S. stocks'. Asia-only bullets pass."""
    if text.startswith(('Asia', 'However, Asia')):
        return []
    return [] if text.startswith('U.S. stocks ') else [f'US sentence does not open "U.S. stocks": {text[:40]!r}']

# ---------- US sentence (F2) and composition ----------
def us_word(pcts):
    """F2 US direction from the printed US figures: closed higher / lower / mixed."""
    up = any(p > 0 for p in pcts); dn = any(p < 0 for p in pcts)
    return "closed mixed" if up and dn else "closed higher" if up else "closed lower" if dn else "closed flat"

def check_us_sentence(text, pcts, us_day):
    if text.startswith(('Asia', 'However, Asia')):
        return []
    want = f"U.S. stocks {us_word(pcts)} on {us_day}"
    return [] if text.startswith(want) else [f'US sentence must open "{want}"']

import sys as _s, os as _o
_s.path.insert(0, _o.path.dirname(__file__))
from fmt import _q

def _fig(p):
    a = abs(p); r2 = _q(a, 2)
    if 0 < r2 <= Decimal("0.05"):
        return f"{r2:.2f}%", True
    return f"{_q(a, 1):.1f}%", False

from decimal import Decimal

def _names(ns):
    return ns[0] if len(ns) == 1 else ", ".join(ns[:-1]) + " and " + ns[-1]

def figures(items):
    """F5/F6 figure sentence. items = [(name, full pct)]. Up first, then down, then flat; largest first.
    Moves of 0.05% or less: own clause, 'marginally by x.xx%'."""
    groups = [("rose", sorted([i for i in items if i[1] > 0], key=lambda x: -x[1])),
              ("fell", sorted([i for i in items if i[1] < 0], key=lambda x: x[1])),
              ("was flat", [i for i in items if i[1] == 0])]
    dirs = []
    for verb, g in groups:
        if not g: continue
        cl = []
        if verb == "was flat":
            cl.append(f"the {_names([n for n, _ in g])} {'was' if len(g) == 1 else 'were'} flat")
        else:
            big = [(n, _fig(p)[0]) for n, p in g if not _fig(p)[1]]
            small = [(n, _fig(p)[0]) for n, p in g if _fig(p)[1]]
            if big:
                vals = [v for _, v in big]
                if len(big) == 1: cl.append(f"the {big[0][0]} {verb} {vals[0]}")
                elif len(set(vals)) == 1: cl.append(f"the {_names([n for n, _ in big])} {verb} {vals[0]} each")
                else: cl.append(f"the {_names([n for n, _ in big])} {verb} {_names(vals)}, respectively")
            for n, v in small:
                cl.append(f"the {n} {verb} marginally by {v}")
        # same direction, later clauses: "followed by the X, which <verb> ..." (history frame, 45 of 100 finals)
        out = cl[0]
        for c2 in cl[1:]:
            m = re.match(r"the (.+?) ((?:rose|fell) .*)", c2)
            out += f", followed by the {m.group(1)}, which {m.group(2)}" if m else f", and {c2}"
        dirs.append(out)
    s = ", while ".join(dirs) + "."
    return s[0].upper() + s[1:]

def en(us_reason, us_day, us_items, asia_reason, asia_day_phrase, asia_items):
    """Whole EN Global bullet (Tue-Thu form, F1.3). Reasons are the Reuters lede's reason clauses."""
    parts = []
    if us_items:
        parts.append(f"U.S. stocks {us_word([p for _, p in us_items])} on {us_day}, {us_reason}. " + figures(us_items))
    parts.append(f"Asian stocks {asia_direction([p for _, p in asia_items])} {asia_day_phrase} {asia_reason}. " + figures(asia_items))
    return " ".join(parts) + " (Reuters)"

# ---------- Arabic twin (K2 figures; history-mode frames, credit (رويترز)) ----------
AR_NAME = {"S&P 500": "S&P 500", "Nasdaq": "ناسداك", "Dow Jones": "داو جونز", "Nikkei 225": "نيكي 225",
           "Hang Seng": "هانغ سنغ", "CSI 300": "CSI 300", "MSCI Asia Pacific": "MSCI آسيا والمحيط الهادئ"}
AR_DAY = {"Monday": "الإثنين", "Tuesday": "الثلاثاء", "Wednesday": "الأربعاء", "Thursday": "الخميس",
          "Friday": "الجمعة", "Saturday": "السبت", "Sunday": "الأحد"}

def _ar_join(xs):
    return xs[0] if len(xs) == 1 else " و".join(xs)

def figures_ar(items):
    groups = [(("ارتفع", "ارتفع مؤشرا", "ارتفعت مؤشرات"), sorted([i for i in items if i[1] > 0], key=lambda x: -x[1])),
              (("تراجع", "تراجع مؤشرا", "تراجعت مؤشرات"), sorted([i for i in items if i[1] < 0], key=lambda x: x[1]))]
    cl = []
    for (v1, v2, v3), g in groups:
        big = [(AR_NAME[n], _fig(p)[0]) for n, p in g if not _fig(p)[1]]
        small = [(AR_NAME[n], _fig(p)[0]) for n, p in g if _fig(p)[1]]
        if len(big) == 1: cl.append(f"{v1} مؤشر {big[0][0]} بنسبة {big[0][1]}")
        elif big:
            vals = [v for _, v in big]
            head = v2 if len(big) == 2 else v3
            tail = f"بنسبة {vals[0]} لكل منها" if len(set(vals)) == 1 else f"بنسبة {_ar_join(vals)} على التوالي"
            cl.append(f"{head} {_ar_join([n for n, _ in big])} {tail}")
        for n, v in small:
            cl.append(f"{v1} مؤشر {n} بشكل طفيف بنسبة {v}")
    flat = [AR_NAME[n] for n, p in items if p == 0]
    if flat: cl.append(f"واستقر مؤشر {_ar_join(flat)}")
    out = "و" + cl[0]
    for i, c in enumerate(cl[1:], 1):
        sep = "، بينما " if (c.startswith("تراجع") and not cl[i-1].startswith("تراجع")) else "، و"
        out += sep + c
    return out + "."

def ar(us_reason_ar, us_day, us_items, asia_reason_ar, asia_day_en, asia_items):
    parts = []
    if us_items:
        w = {"closed higher": "على ارتفاع", "closed lower": "على انخفاض", "closed mixed": "على أداء متباين"}[us_word([p for _, p in us_items])]
        parts.append(f"أغلقت الأسهم الأمريكية {w} يوم {AR_DAY[us_day]}، {us_reason_ar}. " + figures_ar(us_items))
    d = asia_direction([p for _, p in asia_items])
    head = {"rose": "ارتفعت الأسهم الآسيوية", "fell": "تراجعت الأسهم الآسيوية", "were mixed": "تباين أداء الأسهم الآسيوية"}[d]
    when = f"يوم {AR_DAY['Friday']}" if asia_day_en == "on Friday" else f"صباح يوم {AR_DAY[asia_day_en.split()[1]]}"
    parts.append(f"{head} {when}، {asia_reason_ar}. " + figures_ar(asia_items))
    return " ".join(parts) + " (رويترز)"

_STOP = {"the", "a", "an", "and", "of", "to", "as", "in", "on", "after", "its", "it", "for", "by", "with", "us", "u.s.", "that", "will", "which",
         "stocks", "stock", "shares", "markets", "market", "asian", "asia's", "u.s", "were", "was", "closed", "ended", "rose", "fell", "up",
         "down", "higher", "lower", "mixed", "trend", "showed", "morning", "while", "monday", "tuesday", "wednesday", "thursday", "friday",
         "investors", "s", "300", "csi"}
def check_asia_repeat(us_reason, asia_reason):
    """F2: the Asia reason clause must not repeat a fact already in the US sentence.
    Flags any shared content word pair (e.g. 'interest rates', 'Federal Reserve')."""
    def pairs(t):
        w = [x for x in re.findall(r"[a-z0-9.\-']+", t.lower()) if x not in _STOP]
        return {(w[i], w[i+1]) for i in range(len(w) - 1)}
    rep = pairs(us_reason) & pairs(asia_reason)
    return [f"Asia reason repeats the US sentence: {sorted(' '.join(p) for p in rep)}"] if rep else []
