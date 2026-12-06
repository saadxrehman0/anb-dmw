#!/usr/bin/env python3
"""Index sentences of the Global bullet, EN and AR, in the house pattern (Saad, 6 Dec 2026).

The run writes these two sentences from this script's output, word for word. It never writes them
freehand, because a freehand line drifted from the house pattern on 6 Dec 2026 ("The Nasdaq,
S&P 500 and Dow Jones fell 2.4%, 1.5% and 0.8%, respectively." went out instead of the pattern).

House pattern (rules/global-tasi.md, "Index line"):
  all three the same way:  "The Nasdaq declined 2.4%, followed by the S&P 500 and Dow Jones,
                            which fell 1.5% and 0.8%, respectively."
  tie after rounding:      "..., followed by the S&P 500 and Dow Jones, which fell 0.8%, each."
  mixed (2 vs 1):          "The Nasdaq and S&P 500 rose 1.1% and 0.4%, respectively, while the
                            Dow Jones fell 0.1%."
  U.S. with one 0.0%:      "The Dow Jones and S&P 500 rose 1.0% and 0.3%, respectively." (the lede
                            says "closed mostly up"); an Asia index at 0.0% is swapped for MSCI
                            Asia Pacific by hand, so the script stops (exit 2).
Largest move first; one decimal, rounded half-up from the underlying figures (global_calc.py).

  python global_line.py moves.json [--out line.json]
  python global_line.py --check-bullet "<finished EN Global bullet>"   (exit 2 on a broken hard rule:
        U.S. sentence must open "U.S. stocks", Asia sentence "Asian stocks", no list-form index line)
moves.json is global_calc.py's input: {"us": {"Nasdaq": [points_change, close], ...},
                                       "asia": {"Nikkei 225": [last, previous_close], ...}}
Prints {"us": {"en", "ar", "direction"}, "asia": {...}}; "direction" (up, down, mixed, mostly_up,
mostly_down) tells the lede writer which opener fits. Exit 2 when a block cannot be written.
"""
import argparse, json, sys
from decimal import Decimal as D, ROUND_HALF_UP

EN_NAME = {"dow": "Dow Jones", "dow jones": "Dow Jones", "s&p 500": "S&P 500", "s&p": "S&P 500",
           "nasdaq": "Nasdaq", "nikkei 225": "Nikkei 225", "nikkei": "Nikkei 225",
           "hang seng": "Hang Seng", "csi 300": "CSI 300", "msci asia pacific": "MSCI Asia Pacific"}
AR_NAME = {"Dow Jones": "داو جونز", "S&P 500": "ستاندرد آند بورز 500", "Nasdaq": "ناسداك",
           "Nikkei 225": "نيكي 225", "Hang Seng": "هانغ سنغ", "CSI 300": "CSI 300",
           "MSCI Asia Pacific": "إم إس سي آي آسيا والمحيط الهادئ"}
# first verb, verb in the "which" clause (varied, as in the published decks)
EN_VERB = {("us", 1): ("rose", "increased"), ("us", -1): ("declined", "fell"),
           ("asia", 1): ("rose", "increased"), ("asia", -1): ("fell", "declined")}
AR_ONE = {1: "وارتفع مؤشر", -1: "وانخفض مؤشر"}
AR_TWO = {1: "ارتفعا", -1: "تراجعا"}
AR_PAIR = {1: "وارتفع مؤشرا", -1: "وانخفض مؤشرا"}


def r1(x):
    return D(str(x)).quantize(D("0.1"), ROUND_HALF_UP)


def pct(block, a, b):
    return a / (b - a) * 100 if block == "us" else (a / b - 1) * 100


def fmt(d):
    return f"{abs(d)}%"


def ar_num(d):
    return f"{abs(d)}%"


def line(block, moves):
    """moves: [(name, exact pct)] -> dict(en, ar, direction) or raise ValueError."""
    rows = sorted(((EN_NAME.get(k.lower(), k), p) for k, p in moves), key=lambda kv: -abs(kv[1]))
    rows = [(n, p, r1(p)) for n, p in rows]
    flat = [n for n, _, r in rows if r == 0]
    live = [(n, p, r) for n, p, r in rows if r != 0]
    if flat and block == "asia":
        raise ValueError(f"{', '.join(flat)} rounds to 0.0%: swap in MSCI Asia Pacific (global-tasi.md)")
    if len(flat) > 1 or not live:
        raise ValueError("two or more indices round to 0.0%: write the line by hand and flag it")
    signs = {1 if r > 0 else -1 for _, _, r in live}
    if len(signs) == 1:
        s = signs.pop()
        if len(live) == 2:  # U.S. with one flat index: "mostly up/down", flat index dropped
            (a, _, ra), (b, _, rb) = live
            v = EN_VERB[(block, s)][0]
            return {"direction": "mostly_up" if s > 0 else "mostly_down",
                    "en": f"The {a} and {b} {v} {fmt(ra)} and {fmt(rb)}, respectively.",
                    "ar": f"{AR_PAIR[s]} {AR_NAME[a]} و{AR_NAME[b]} بنسبة {ar_num(ra)} و{ar_num(rb)} على التوالي."}
        if len(live) != 3:
            raise ValueError(f"expected 3 indices, got {len(live)}")
        (a, _, ra), (b, _, rb), (c, _, rc) = live
        v1, v2 = EN_VERB[(block, s)]
        if rb == rc:
            en_tail = f"which {v2} {fmt(rb)}, each."
            ar_tail = f"اللذان {AR_TWO[s]} بنسبة {ar_num(rb)} لكل منهما."
        else:
            en_tail = f"which {v2} {fmt(rb)} and {fmt(rc)}, respectively."
            ar_tail = f"اللذان {AR_TWO[s]} بنسبة {ar_num(rb)} و{ar_num(rc)} على التوالي."
        return {"direction": "up" if s > 0 else "down",
                "en": f"The {a} {v1} {fmt(ra)}, followed by the {b} and {c}, {en_tail}",
                "ar": f"{AR_ONE[s]} {AR_NAME[a]} بنسبة {ar_num(ra)}، تلاه مؤشرا {AR_NAME[b]} و{AR_NAME[c]}، {ar_tail}"}
    # mixed: the larger group first, "while" for the other
    if flat:
        raise ValueError("mixed line with a 0.0% index: write it by hand and flag it")
    ups = [x for x in live if x[2] > 0]
    downs = [x for x in live if x[2] < 0]
    big, small = (ups, downs) if len(ups) >= len(downs) else (downs, ups)
    sb = 1 if big[0][2] > 0 else -1
    vb, vs = EN_VERB[(block, sb)][0], ("fell" if sb > 0 else "rose")
    (a, _, ra), (b, _, rb) = big
    (c, _, rc), = small
    return {"direction": "mixed",
            "en": f"The {a} and {b} {vb} {fmt(ra)} and {fmt(rb)}, respectively, while the {c} {vs} {fmt(rc)}.",
            "ar": (f"{AR_PAIR[sb]} {AR_NAME[a]} و{AR_NAME[b]} بنسبة {ar_num(ra)} و{ar_num(rb)} على التوالي، "
                   f"فيما {'ارتفع' if sb < 0 else 'انخفض'} مؤشر {AR_NAME[c]} بنسبة {ar_num(rc)}.")}


OPENERS = ("U.S. stocks", "Asian stocks")


def check_bullet(en):
    """Hard rules on a finished EN Global bullet (Saad, 6 Dec 2026): the U.S. sentence opens
    "U.S. stocks", the Asia sentence opens "Asian stocks", and no index sentence uses the list form.
    Returns a list of problems (empty when clean)."""
    import re
    probs = []
    sents = [x.strip() for x in re.split(r"(?<=[.])\s+(?=[A-Z])", en.strip()) if x.strip()]
    if not sents or not sents[0].startswith("U.S. stocks"):
        probs.append('U.S. sentence must open "U.S. stocks": take the Reuters version whose lede starts '
                     '"US stocks"; if none does, ALERT Saad')
    if "Asian stocks" in en and not any(x.startswith("Asian stocks") for x in sents):
        probs.append('Asia sentence must open "Asian stocks"')
    if re.search(r"The [A-Z][\w&. ]+, [A-Z][\w&. ]+ and [A-Z][\w&. ]+ (?:rose|fell|declined|increased) "
                 r"[\d.]+%, [\d.]+% and [\d.]+%", en):
        probs.append("index line in the list form: use global_line.py's 'followed by' sentence")
    return probs


def build(m):
    out, bad = {}, []
    for block in ("us", "asia"):
        if not m.get(block):
            continue
        try:
            out[block] = line(block, [(k, pct(block, *v)) for k, v in m[block].items()])
        except ValueError as e:
            out[block] = {"error": str(e)}
            bad.append(block)
    return out, bad


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("moves", nargs="?")
    ap.add_argument("--out")
    ap.add_argument("--check-bullet", help="a finished EN Global bullet to check against the hard rules")
    a = ap.parse_args(argv)
    if a.check_bullet:
        probs = check_bullet(a.check_bullet)
        print(json.dumps({"ok": not probs, "problems": probs}, indent=1))
        return 2 if probs else 0
    with open(a.moves, encoding="utf-8") as f:
        out, bad = build(json.load(f))
    txt = json.dumps(out, ensure_ascii=False, indent=1)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(txt)
    print(txt)
    return 2 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
