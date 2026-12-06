#!/usr/bin/env python3
"""House-format check for the DMW bullets (Saad, 6 Dec 2026). It runs beside check_lede.py, and
both must pass.

check_lede.py proves the Global clause is faithful to Reuters. It does not check the house format,
and on 6 Dec the run sent "Nvidia led Wall Street to end sharply lower..." and "The Nasdaq, S&P 500
and Dow Jones fell 2.4%, 1.5% and 0.8%, respectively." Both break the core format (task-05 step 3,
rules/global-tasi.md, every published deck):
  U.S. stocks dropped on Friday ... The Nasdaq declined 2.4%, followed by the S&P 500 and Dow
  Jones, which fell 1.5% and 0.8%, respectively. Asian stocks closed lower on Friday. The Nikkei
  225 fell 2.7%, followed by the CSI 300 and Hang Seng, which declined 1.3% and 1.2%, respectively.
  (Reuters)

  python check_house_format.py --news NEWS.json [--edition 2026-12-06] [--out check.json]
  python check_house_format.py --global-en "<text>" [--global-ar "<text>"] [--edition ...]
Exit 0 clean, 2 with FLAG lines.

Checked:
- Global: the U.S. sentence opens "U.S. stocks" and the Asia sentence opens "Asian stocks".
  Sunday: U.S. plus Asia "on Friday" with no "morning". Monday: Asia only. Tuesday to Thursday:
  U.S. plus Asia "... morning". Index lines take the largest move first, in the "followed by ...,
  which ..., respectively" form, or the "mixed" form with "while". The "The A, B and C fell x%, y%
  and z%, respectively" list is never allowed. House index names, one decimal, never 0.0%, plain
  verbs, and the bare "(Reuters)" tag at the end. The AR keeps the same structure: "تلاه" and no
  "مؤشرات A وB وC بنسبة x% وy% وz%" list.
- TASI: the up-day and down-day frames, points with no "+" (up) or with the "-" (down), trading
  value against the previous session, three companies with tickers, "followed by", largest first,
  and the "(Tadawul)" tag.
- Economic and Corporate (core-style.md): "%" never "percent", currency code first, lowercase
  mn/bn/tn, no em-dash, an allowed source tag, at most 4 sentences.
"""
import argparse, json, re, sys
from datetime import date

IDX = r"(?:Dow Jones|S&P 500|Nasdaq|Nikkei 225|Hang Seng|CSI 300|MSCI Asia Pacific)"
UP = ("rose", "increased")
DOWN = ("fell", "declined")
V = r"(?:rose|increased|fell|declined)"
P = r"(\d+\.\d)%"
FORMS = {
    "followed3": rf"^The ({IDX}) ({V}) {P}, followed by the ({IDX}) and ({IDX}), which ({V}) {P} and {P}, respectively\.$",
    "followed3_tie": rf"^The ({IDX}) ({V}) {P}, followed by the ({IDX}) and ({IDX}), which ({V}) {P},? each\.$",
    "top_tie3": rf"^The ({IDX}) and ({IDX}) ({V}) {P} each, followed by the ({IDX}), which ({V}) {P}\.$",
    "followed2": rf"^The ({IDX}) ({V}) {P}, followed by the ({IDX}), which ({V}) {P}\.$",
    "mixed3": rf"^The ({IDX}) and ({IDX}) ({V}) {P} and {P}, respectively, while the ({IDX}) ({V}) {P}\.$",
    "mixed2": rf"^The ({IDX}) ({V}) {P}, while the ({IDX}) ({V}) {P}\.$",
    "mostly2": rf"^The ({IDX}) and ({IDX}) ({V}) {P} and {P}, respectively\.$",
    "one": rf"^The ({IDX}) ({V}) {P}\.$",
}
LIST_FORM = re.compile(rf"\bThe {IDX}, {IDX},? and {IDX} {V} \d+\.\d%, \d+\.\d% and \d+\.\d%", re.I)
AR_LIST = re.compile(r"مؤشرات\s+[^،.]+?\s+و[^،.]+?\s+و[^،.]+?\s+بنسبة\s+[\d.]+%\s+و[\d.]+%\s+و[\d.]+%")
TAGS = ("(Tadawul)", "(Argaam)", "(Zawya)", "(Arab News)", "(Reuters)", "(Reuters, Bloomberg)")


def sentences(text):
    t = text.replace("U.S.", "U_S_").replace("S&P 500", "S_P_500")
    t = re.sub(r"\b(Co|Inc|Ltd|Corp|Bhd|No|Dr|Mr|Jr|St|vs|e\.g|i\.e)\.", lambda m: m.group(1).replace(".", "~") + "~", t)
    out = re.split(r"(?<=[.!?])\s+(?=[A-Z(])", t.strip())
    return [re.sub("~", ".", s.replace("U_S_", "U.S.").replace("S_P_500", "S&P 500")) for s in out if s]


def direction(v):
    return "up" if v in UP else "down"


def check_index_line(line, block, opener, flags):
    if LIST_FORM.search(line):
        flags.append(f"{block}: index line uses the 'The A, B and C fell x%, y% and z%, respectively' list; "
                     f"house form is 'The A fell x%, followed by the B and C, which fell y% and z%, respectively.': {line}")
        return
    form = next((k for k, rx in FORMS.items() if re.match(rx, line)), None)
    if not form:
        flags.append(f"{block}: index line is not in a house form (largest first, 'followed by ..., which ..., "
                     f"respectively', or 'mixed' with 'while'; house names; plain verbs): {line}")
        return
    groups = re.match(FORMS[form], line).groups()
    verbs = [g for g in groups if g in UP + DOWN]
    pcts = [float(g) for g in re.findall(r"(\d+\.\d)%", line)]
    dirs = [direction(v) for v in verbs]
    mixed = form.startswith("mixed")
    if mixed and len(set(dirs)) != 2:
        flags.append(f"{block}: 'while' form but both sides move the same way: {line}")
    if not mixed and len(set(dirs)) != 1:
        flags.append(f"{block}: indices split but the line is not in the 'mixed' form: {line}")
    if mixed and "mixed" not in opener.lower():
        flags.append(f"{block}: indices split, so the opener says 'mixed' (global-tasi.md): {opener}")
    if not mixed and "mixed" in opener.lower():
        flags.append(f"{block}: opener says 'mixed' but every index moved the same way: {opener}")
    if form == "mostly2" and "mostly" not in opener.lower():
        flags.append(f"{block}: two-index U.S. line needs the 'mostly up/down' opener: {opener}")
    if form == "mixed3":
        lead = pcts[:2]
        if lead != sorted(lead, reverse=True):
            flags.append(f"{block}: largest move first within the group: {line}")
    elif not mixed and pcts != sorted(pcts, reverse=True):
        flags.append(f"{block}: largest move first: {line}")


def check_global(en, ar=None, edition=None):
    flags = []
    wd = edition.weekday() if edition else None     # Mon 0 ... Sun 6
    body = en.strip()
    if not re.search(r"\((Reuters|Reuters, Bloomberg)\)$", body):
        flags.append("Global: ends with the bare tag '(Reuters)' (no full stop after it)")
    body = re.sub(r"\s*\((Reuters|Reuters, Bloomberg)\)\.?$", "", body)
    if re.search(r"\bTK\b", body):
        flags.append("Global: TK left in the bullet")
    if "0.0%" in body:
        flags.append("Global: never print 0.0% (swap for MSCI Asia Pacific, 'was flat', or 'mostly up/down')")
    if re.search(r"\d\.\d\d+%|(?<![\d.])\d+%", body):
        flags.append("Global: one decimal on every percentage")
    if re.search(r"Japan's|China's|Hong Kong's", body):
        flags.append("Global: house index names, never a country possessive (\"Japan's Nikkei\")")
    i = body.find("Asian stocks")
    us, asia = (body[:i].strip(), body[i:].strip()) if i >= 0 else (body, "")
    want_us = wd is None or wd != 0
    if i < 0:
        flags.append("Global: no Asia sentence opening 'Asian stocks'")
    if want_us and not us:
        flags.append("Global: no U.S. sentence (Sunday and Tuesday to Thursday carry the U.S. close)")
    if wd == 0 and us:
        flags.append("Global: Monday carries Asia only (Sunday already ran Friday's U.S. close)")
    for block, text, opener_word in (("U.S.", us, "U.S. stocks"), ("Asia", asia, "Asian stocks")):
        if not text:
            continue
        ss = sentences(text)
        opener = ss[0]
        if not opener.startswith(opener_word + " "):
            flags.append(f"{block}: the sentence opens '{opener_word} ...' (house format; take the Reuters "
                         f"version whose lede opens that way): {opener[:90]}")
        lines = [s for s in ss[1:] if "%" in s]
        if "%" in opener:
            flags.append(f"{block}: figures belong in the index line, not the opener: {opener[:90]}")
        if len(lines) != 1:
            flags.append(f"{block}: expected one index line after the opener, found {len(lines)}")
        for ln in lines:
            check_index_line(ln, block, opener, flags)
        if block == "Asia" and wd is not None:
            if wd == 6 and ("morning" in opener or "on Friday" not in opener):
                flags.append(f"Asia: Sunday edition reads 'Asian stocks ... on Friday' with no 'morning': {opener[:90]}")
            if wd in (0, 1, 2, 3) and "morning" not in opener:
                flags.append(f"Asia: weekday edition carries '... morning': {opener[:90]}")
    if ar:
        a = ar.strip()
        if AR_LIST.search(a):
            flags.append("Global AR: the 'مؤشرات A وB وC بنسبة x% وy% وz%' list; house form is 'وانخفض مؤشر A بنسبة x%، تلاه مؤشرا B وC، اللذان ...'")
        n_followed = len(re.findall(r"followed by", en))
        if n_followed and len(re.findall(r"تلاه", a)) < n_followed:
            flags.append("Global AR: EN uses 'followed by' but the AR lacks the matching 'تلاه'")
        if not re.search(r"\(رويترز\)$", a):
            flags.append("Global AR: ends with the bare tag '(رويترز)'")
        if "—" in a:
            flags.append("Global AR: em-dash")
    return flags


TASI_OPEN = re.compile(r"^TASI (?:(closed|rose|increased|gained) (\d+\.\d)% higher|(closed) (\d+\.\d)% higher|"
                       r"(fell|declined|closed) (\d+\.\d)%(?: lower)?) \((?P<pts>[+-]?[\d,]+\.\d) points\) to close at [\d,]+\.\d\d\.$")


def check_tasi(en, ar=None):
    flags = []
    s = en.strip()
    if not s.endswith("(Tadawul)"):
        flags.append("TASI: ends with the '(Tadawul)' tag")
    s = re.sub(r"\s*\(Tadawul\)\.?$", "", s)
    if re.search(r"\bTK\b", s):
        flags.append("TASI: TK left in the bullet (saudiexchange.sa is the source; Saad, 6 Dec 2026)")
        return flags
    ss = sentences(s)
    m = re.match(r"^TASI (closed (\d+\.\d)% higher|fell (\d+\.\d)%|declined (\d+\.\d)%|closed (\d+\.\d)% lower|was flat)"
                 r"(?: \((?P<pts>[+-]?[\d,]+\.\d) points\))? to close at [\d,]+\.\d\d\.$", ss[0]) if ss else None
    if not m:
        flags.append(f"TASI: first sentence is not in the published frame ('TASI closed x% higher (p points) to close "
                     f"at L.' / 'TASI fell x% (-p points) to close at L.'): {ss[0] if ss else ''}")
    else:
        up = "higher" in m.group(1)
        pts = m.group("pts") or ""
        if up and pts.startswith("+"):
            flags.append("TASI: no '+' on the points on an up day")
        if not up and m.group(1) != "was flat" and not pts.startswith("-"):
            flags.append("TASI: the points keep the minus on a down day")
    if not any(re.match(r"^Trading value (increased|decreased) by \d+\.\d% compared (with|to) the previous session\.$", x) for x in ss):
        flags.append("TASI: no 'Trading value increased/decreased by x% compared with the previous session.' sentence")
    tick = re.findall(r"\(([A-Z0-9]+) AB\)", s)
    if len(tick) != 3:
        flags.append(f"TASI: exactly three companies with (TICKER AB), found {len(tick)}")
    last = next((x for x in ss if x.startswith("Among the top")), "")
    if not last:
        flags.append("TASI: no 'Among the top gainers/decliners, ...' sentence")
    else:
        if LIST_FORM.search(last) or not re.search(r", followed by .+ (which|each)", last):
            flags.append(f"TASI: companies take the 'A rose x%, followed by B and C, which ... y% and z%, respectively' form: {last[:100]}")
        pc = [float(x) for x in re.findall(r"(\d+\.\d)%", last)]
        if pc != sorted(pc, reverse=True):
            flags.append(f"TASI: largest move first: {last[:100]}")
    if re.search(r"\d\.\d\d+%|(?<![\d.])\d+%", s):
        flags.append("TASI: one decimal on every percentage")
    if ar and not ar.strip().endswith("(تداول)"):
        flags.append("TASI AR: ends with the bare tag '(تداول)'")
    return flags


def check_item(sec, i, en):
    flags = []
    t = en.strip()
    tag = next((x for x in TAGS if t.endswith(x)), None)
    if not tag:
        flags.append(f"{sec} {i}: ends with one of the source tags {', '.join(TAGS)}")
    body = t[: -len(tag)] if tag else t
    if re.search(r"\bpercent\b", body, re.I):
        flags.append(f"{sec} {i}: '%', never 'percent'")
    if re.search(r"\d\s*(million|billion|trillion)\b", body, re.I):
        flags.append(f"{sec} {i}: magnitudes are mn / bn / tn in English")
    if re.search(r"\d\s*(Mn|MN|Bn|BN|Tn|TN)\b", body):
        flags.append(f"{sec} {i}: magnitudes lowercase (mn, bn, tn)")
    if re.search(r"\d[\d,.]*\s*(mn|bn|tn)?\s*(SAR|USD|riyals?|SR)\b|\$\s?\d|\bSAR\d|\d(mn|bn)\b", body):
        flags.append(f"{sec} {i}: currency code first with a space ('SAR 301.2 mn'), never '$', 'riyals', 'SR'")
    if "—" in body:
        flags.append(f"{sec} {i}: em-dash")
    n = len(sentences(body))
    if n > 4:
        flags.append(f"{sec} {i}: {n} sentences (house: 1 to 3, a 4th only when needed, never 5)")
    return flags


def check_news(news, edition=None):
    flags = []
    m = news.get("markets", {})
    en, ar = m.get("en", []), m.get("ar", [])
    if en:
        flags += check_global(en[0], ar[0] if ar else None, edition)
    if len(en) > 1:
        flags += check_tasi(en[1], ar[1] if len(ar) > 1 else None)
    for sec in ("economic", "corporate"):
        for i, it in enumerate(news.get(sec, []), 1):
            text = it.get("en") if isinstance(it, dict) else it
            if text:
                flags += check_item(sec.capitalize(), i, text)
    return flags


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--news")
    ap.add_argument("--global-en")
    ap.add_argument("--global-ar")
    ap.add_argument("--edition", help="YYYY-MM-DD (decides U.S./Asia and 'morning')")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    ed = date.fromisoformat(a.edition) if a.edition else None
    if a.news:
        flags = check_news(json.load(open(a.news, encoding="utf-8")), ed)
    elif a.global_en:
        flags = check_global(a.global_en, a.global_ar, ed)
    else:
        ap.error("--news or --global-en")
    for f in flags:
        print(f"FLAG {f}")
    if not flags:
        print("OK house format")
    if a.out:
        json.dump({"ok": not flags, "flags": flags}, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return 2 if flags else 0


if __name__ == "__main__":
    sys.exit(main())
