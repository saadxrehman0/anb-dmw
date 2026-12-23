"""Global bullet checks (TREE F2)."""
import difflib
import os, re, sys, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exchange_days                                                        # noqa: E402

def asia_day(edition_date):
    """Day phrase the Asia sentence must carry: Sunday edition -> 'on Friday' (or the last day Asia traded), else 'on <weekday> morning'."""
    d = dt.date.fromisoformat(str(edition_date))
    return f"on {exchange_days.asia_session(d, d - dt.timedelta(days=2)):%A}" if d.weekday() == 6 else f"on {d.strftime('%A')} morning"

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
    if not day.endswith("morning") and "morning" in s.split(day, 1)[-1][:10]:
        errs.append('Sunday edition must not say "morning"')
    return errs

EXCHANGE = {'Nikkei 225': 'JPX', 'Hang Seng': 'HKEX', 'CSI 300': 'SSE'}

def closed(day, path='dmw/data/exchange_holidays.csv'):
    """Indices whose exchange is closed on `day` by the exchange's own holiday list (TREE F4.3)."""
    import csv, os
    if not os.path.exists(path):
        return set()
    hol = {(r['exchange'], r['date']) for r in csv.DictReader(open(path, encoding='utf-8'))}
    return {n for n, x in EXCHANGE.items() if (x, str(day)) in hol}

def asia_pick(values, shut=None):
    """F4 Asia indices from the day's values {index: full-precision %}. An index missing from the values counts as
    "no session" only when its exchange's holiday list closes that day (`shut`, from closed()); missing on a trading
    day, or MSCI missing when it is needed, returns None: the Asia figures are TK (F4.4; audit B-13).
    Default Nikkei 225, Hang Seng, CSI 300. One closed: MSCI AC Asia Pacific takes its place. Two closed: the one
    that traded + MSCI. F4.3: one of the three moves against the other two and MSCI moves with the two -> MSCI
    replaces the odd one. Returns [(name as printed, %)]."""
    MS = 'MSCI AC Asia Pacific'; out = lambda ns: [('MSCI Asia Pacific' if n == MS else n, values[n]) for n in ns]
    if shut is not None and any(n not in values and n not in shut for n in EXCHANGE):
        return None
    three = [n for n in ('Nikkei 225', 'Hang Seng', 'CSI 300') if n in values]
    if len(three) < 3:
        return out(three + [MS]) if MS in values else None
    sg = lambda x: (x > 0) - (x < 0)
    for odd in three:
        two = [n for n in three if n != odd]
        if sg(values[two[0]]) == sg(values[two[1]]) != 0 and sg(values[odd]) == -sg(values[two[0]]) and sg(values[MS]) == sg(values[two[0]]):
            return out(two + [MS])
    return out(three)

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
        elif not pre.endswith("marginally by ") and "respectively" not in text[m.end():m.end()+40]:
            errs.append(f"{m.group(0)} lacks 'marginally by' (only a shared 'respectively' list may omit it)")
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

V1 = {"U": "rose", "D": "fell"}          # first verb of a direction (history: rose/fell lead)
V2 = {"U": "increased", "D": "declined"} # second verb in the same line (history: "which increased"/"which declined")

def mixed_order(ups, dns):
    """F6 (Saad 10 Dec 2026 6:40 PM PKT): on a mixed line the direction holding the biggest move goes first.
    A tie between the biggest up and biggest down move is not covered by TREE: raises, so the bullet is TK."""
    if ups and dns:
        a, b = _q(abs(ups[0][1]), 2), _q(abs(dns[0][1]), 2)
        if a == b: raise ValueError(f'F6 tie: biggest up {ups[0]} and biggest down {dns[0]} move the same; TREE silent')
        return ((ups, "U"), (dns, "D")) if a > b else ((dns, "D"), (ups, "U"))
    return ((ups, "U"), (dns, "D"))

def figures(items):
    """Figure line from the study of all past finals (dmw/audit/2026-12-10/global-bullet-study.md, on branch pre-prune-2026-12).
    One direction, 3 indices: "The A rose x%, followed by the B and C, which increased y% and z%, respectively"
    (equal pair: "which increased y%, each"). One direction, 2: "The A rose x%, followed by the B, which increased y%".
    Mixed: the direction holding the biggest move first, then the other, then flat (F6, Saad 10 Dec 2026), joined by ", while": a direction with 2 indices is
    "the A and B rose x% and y%, respectively"; with 1: "the A rose x%" (0.05% or less alone: "marginally by x.xx%").
    Flat: "the C ended flat"."""
    ups = sorted([i for i in items if i[1] > 0], key=lambda x: -x[1])
    dns = sorted([i for i in items if i[1] < 0], key=lambda x: x[1])
    flat = [i for i in items if i[1] == 0]
    def one(n, p, verb):
        v, small = _fig(p)
        return f"the {n} {verb} marginally by {v}" if small else f"the {n} {verb} {v}"
    if not flat and (not ups or not dns):             # one direction
        g, d = (ups, "U") if ups else (dns, "D")
        head = one(g[0][0], g[0][1], V1[d])
        if len(g) == 1: s = head
        else:
            rest = g[1:]; vals = [_fig(p)[0] for _, p in rest]
            if len(rest) == 1: tail = f"which {V2[d]} {vals[0]}"
            elif len(set(vals)) == 1: tail = f"which {V2[d]} {vals[0]}, each"
            else: tail = f"which {V2[d]} {_names(vals)}, respectively"
            s = f"{head}, followed by the {_names([n for n, _ in rest])}, {tail}"
    else:
        parts = []
        for g, d in mixed_order(ups, dns):
            if not g: continue
            verb = V1[d] if not parts else ("fell" if d == "D" else "rose")
            if len(g) == 1: parts.append(one(g[0][0], g[0][1], verb))
            else:
                vals = [_fig(p)[0] for _, p in g]
                tail = f"{vals[0]} each" if len(set(vals)) == 1 else f"{_names(vals)}, respectively"
                parts.append(f"the {_names([n for n, _ in g])} {verb} {tail}")
        if flat: parts.append(f"the {_names([n for n, _ in flat])} ended flat")
        s = ", while ".join(parts)
    s += "."
    return s[0].upper() + s[1:]

def _reason(sep, text):
    """The reason clause with what joins it to the sentence; no clause (Reuters gave none, or it repeats the US one) leaves no stray space or comma."""
    text = (text or '').strip()
    return sep + text if text else ''

def en(us_reason, us_day, us_items, asia_reason, asia_day_phrase, asia_items):
    """Whole EN Global bullet (Tue-Thu form, F1.3). Reasons are the Reuters lede's reason clauses."""
    parts = []
    if us_items:
        parts.append(f"U.S. stocks {us_word([p for _, p in us_items])} on {us_day}{_reason(', ', us_reason)}. " + figures(us_items))
    parts.append(f"Asian stocks {asia_direction([p for _, p in asia_items])} {asia_day_phrase}{_reason(' ', asia_reason)}. " + figures(asia_items))
    return " ".join(parts) + " (Reuters)"

# ---------- Arabic twin (K2 figures; history-mode frames, credit (رويترز)) ----------
AR_NAME = {"S&P 500": "S&P 500", "Nasdaq": "ناسداك", "Dow Jones": "داو جونز", "Nikkei 225": "نيكي 225",
           "Hang Seng": "هانغ سنغ", "CSI 300": "CSI 300", "MSCI Asia Pacific": "MSCI آسيا والمحيط الهادئ"}
AR_DAY = {"Monday": "الإثنين", "Tuesday": "الثلاثاء", "Wednesday": "الأربعاء", "Thursday": "الخميس",
          "Friday": "الجمعة", "Saturday": "السبت", "Sunday": "الأحد"}

def _ar_join(xs):
    return xs[0] if len(xs) == 1 else " و".join(xs)

def figures_ar(items):
    ups = sorted([i for i in items if i[1] > 0], key=lambda x: -x[1]); dns = sorted([i for i in items if i[1] < 0], key=lambda x: x[1])
    if len(items) == 3 and (len(ups) == 3 or len(dns) == 3):     # history AR (2 Dec, 6 Dec): "وارتفع مؤشر X بنسبة a%، تلاه مؤشرا Y وZ بارتفاع نسبته b% وc% على التوالي"
        g = ups or dns; v1, noun = ("ارتفع", "بارتفاع نسبته") if ups else ("تراجع", "بتراجع نسبته")
        vals = [_fig(p)[0] for _, p in g[1:]]
        tail = f"{noun} {vals[0]} لكل منهما" if vals[0] == vals[1] else f"{noun} {_ar_join(vals)} على التوالي"
        return f"و{v1} مؤشر {AR_NAME[g[0][0]]} بنسبة {_fig(g[0][1])[0]}، تلاه مؤشرا {_ar_join([AR_NAME[n] for n, _ in g[1:]])} {tail}."
    return _figures_ar_mixed(items)

def _figures_ar_mixed(items):
    """History AR (3 Dec): "وارتفع مؤشر داو جونز بنسبة 0.6%، بينما تراجع مؤشرا ناسداك و S&P 500 بنسبة 0.4% و0.04% على التوالي". Same order as EN (F6)."""
    ups = sorted([i for i in items if i[1] > 0], key=lambda x: -x[1]); dns = sorted([i for i in items if i[1] < 0], key=lambda x: x[1])
    parts = []
    for g, v in ((g, "ارتفع" if d == "U" else "تراجع") for g, d in mixed_order(ups, dns)):
        if not g: continue
        if len(g) == 1:
            val, small = _fig(g[0][1])
            parts.append(f"{v} مؤشر {AR_NAME[g[0][0]]} {'بشكل طفيف ' if small else ''}بنسبة {val}")
        else:
            vals = [_fig(p)[0] for _, p in g]
            head = f"{v} مؤشرا" if len(g) == 2 else ("ارتفعت مؤشرات" if v == "ارتفع" else "تراجعت مؤشرات")
            parts.append(f"{head} {_ar_join([AR_NAME[n] for n, _ in g])} بنسبة {_ar_join(vals)} على التوالي")
    flat = [AR_NAME[n] for n, p in items if p == 0]
    if flat: parts.append(f"استقر مؤشر {_ar_join(flat)}")
    return "و" + "، بينما ".join(parts) + "."

def ar(us_reason_ar, us_day, us_items, asia_reason_ar, asia_day_en, asia_items):
    parts = []
    if us_items:
        w = {"closed higher": "على ارتفاع", "closed lower": "على انخفاض", "closed mixed": "على أداء متباين"}[us_word([p for _, p in us_items])]
        parts.append(f"أغلقت الأسهم الأمريكية {w} يوم {AR_DAY[us_day]}{_reason('، ', us_reason_ar)}. " + figures_ar(us_items))
    d = asia_direction([p for _, p in asia_items])
    head = {"rose": "ارتفعت الأسهم الآسيوية", "fell": "تراجعت الأسهم الآسيوية", "were mixed": "تباين أداء الأسهم الآسيوية"}[d]
    when = ('صباح ' if asia_day_en.endswith('morning') else '') + f"يوم {AR_DAY[asia_day_en.split()[1]]}"
    parts.append(f"{head} {when}{_reason('، ', asia_reason_ar)}. " + figures_ar(asia_items))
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


def _words(t):
    t = t.replace('\u2019', "'").replace('\u2018', "'")
    t = re.sub(r'^\s*[A-Z][a-z]{2} \d{1,2} \(Reuters\)\s*[-\u2013\u2014]\s*', '', t)   # dateline
    return [w if w == 'u.s.' else w.rstrip('.') for w in re.findall(r"[a-z0-9][a-z0-9.'%$-]*", t.lower())]


def check_reuters_clause(part, reason, lede):
    """F2: the reason clause is Reuters wording, so every word and number in it must be in the saved
    Reuters lede, in the same order. Words may be dropped (F2 Asia repeat rule); none may be added or
    moved. Ported from the old run's check_lede.py (Saad, 3 Dec 2026)."""
    c, s = _words(reason), _words(lede)
    if not c:
        return []
    added = []
    for op, _, _, j1, j2 in difflib.SequenceMatcher(a=s, b=c, autojunk=False).get_opcodes():
        if op in ('insert', 'replace'):
            added += c[j1:j2]
    out = []
    if added:
        out.append(f"{part} reason clause has words not in the saved Reuters lede: {' '.join(added)}")
    nums = sorted(set(re.findall(r'\d+(?:[.,]\d+)?', reason)) - set(re.findall(r'\d+(?:[.,]\d+)?', lede)))
    if nums:
        out.append(f"{part} reason clause has numbers not in the saved Reuters lede: {', '.join(nums)}")
    return out
