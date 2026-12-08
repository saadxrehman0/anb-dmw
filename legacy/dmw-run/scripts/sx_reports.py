#!/usr/bin/env python3
"""Tadawul's own pages for slide 1, slide 3 and the TASI bullet (tree E1, E2, A2; 8 Dec 2026).

Reads, in one visible off-screen browser window (Akamai turns away headless and scripted clients):
  dd       Detailed Daily report      Reports-v2/DetailedDaily_en.html  market date, TASI, value
                                      traded, volume and value leaders, every Main Market company
  dfi      Daily Financial Indicators Reports-v2/DailyFinancialIndicators_en.html  (saved for audit)
  sum_en   Market summary, English    all index tiles (22 sectors, TASI, NomuC), top gainers, then
                                      the Top Losers tab is clicked and the tables read again
  sum_ar   Market summary, Arabic     the same page with locale=ar (Arabic names, saved for audit)

Every raw capture is kept for audits (Saad, 7 Dec 2026: keep ALL saved Tadawul pages):
  <store>/tadawul/<market date>/pages.json and sx.json

  python sx_reports.py --store STORE --out RUN/data/sx.json [--browser chrome|msedge]
  python sx_reports.py --from-pages pages.json --out sx.json [--store STORE]     no browser

sx.json: {"market_date", "tasi": {close, change_pts, change_pct}, "tasi_tile": {...},
          "value_traded_sar", "nomu": {close, change_pts, change_pct}, "sectors": [[name, level, pct]],
          "gainers"/"losers": [[code, name, close, pct]], "volume_leaders"/"value_leaders":
          [[code, name, close, pct]], "companies": {code: {name, close, pct, volume, value}},
          "missing": [...], "checks": [...]}
pct values are fractions (0.0029 = 0.29%), copied from Tadawul's own % (no recalculation, B4).

Exit 0: all found and the E1 check passed. Exit 2: pages read but something missing or the TASI
tile disagrees with the Detailed Daily (E1: stop, message Saad, TASI figures TK). Exit 1: not reachable.

The table layout was proven on the office PC on 8 Dec 2026 (practice build, market date
2026/12/07): Detailed Daily tables 3 and 4 hold the volume and value leaders as [name, close, %],
table 5 every company as [code, name, ..., close (5), % (6), volume (7), value (8)]; the summary's
gainer and loser tables hold [code, name, close, change, %]. Tables are found by content first,
those positions second.
"""
import argparse, json, os, re, sys
from datetime import datetime

SITE = "https://www.saudiexchange.sa"
PAGES = {
    "dd": SITE + "/Resources/Reports-v2/DetailedDaily_en.html",
    "dfi": SITE + "/Resources/Reports-v2/DailyFinancialIndicators_en.html",
    "sum_en": SITE + "/wps/portal/saudiexchange/ourmarkets/main-market-watch/marketsummary?locale=en",
    "sum_ar": SITE + "/wps/portal/saudiexchange/ourmarkets/main-market-watch/marketsummary?locale=ar",
}
LOSER_TABS = ("Top Losers", "Losers", "Top Decliners", "Decliners")
# The 7 index tiles on the market summary that are not sectors (tree E1: 22 sectors, skip 7)
NOT_SECTORS = {"Tadawul All Share Index (TASI)", "MSCI Tadawul 30 Index", "Tadawul Large Cap Index",
               "Tadawul Medium Cap Index", "Tadawul Small Cap Index", "Tadawul IPO Index", "TASI50 Index"}
HEATMAP = "Today's Indices Heatmap -10% +10%"

DUMP_JS = r"""
() => {
  const clean = s => (s || '').replace(/[‎‏]/g, '').replace(/\s+/g, ' ').trim();
  const tables = [...document.querySelectorAll('table')].map(t =>
    [...t.querySelectorAll('tr')].map(r => [...r.querySelectorAll('th,td')].map(c => clean(c.innerText)))
      .filter(r => r.some(x => x)));
  return {url: location.href, title: document.title, text: clean(document.body.innerText).slice(0, 200000), tables};
}
"""

NUM = r"[-+−]?\d{1,3}(?:,\d{3})*(?:\.\d+)?|[-+−]?\d+(?:\.\d+)?"


def num(s):
    if s is None:
        return None
    s = str(s).replace("−", "-").replace(",", "").replace("%", "").replace("+", "")
    s = s.replace("(", "").replace(")", "").strip()
    try:
        return float(s)
    except ValueError:
        return None


def is_code(s):
    return bool(re.fullmatch(r"\d{4}", str(s or "").strip()))


# ------------------------------------------------------------------ parsing
def market_date(dd):
    """'2026/12/07' (or 07/12/2026) from the Detailed Daily text -> '2026-12-07'."""
    t = (dd or {}).get("text", "")
    m = re.search(r"Market Date\D{0,20}(\d{4})/(\d{2})/(\d{2})", t) or re.search(r"\b(20\d{2})/(\d{2})/(\d{2})\b", t)
    if m:
        return f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
    m = re.search(r"\b(\d{2})/(\d{2})/(20\d{2})\b", t)
    return f"{m.group(3)}-{m.group(2)}-{m.group(1)}" if m else None


def companies_table(tables):
    """The table with the most rows that start with a 4-digit code and carry 9+ cells."""
    best = None
    for t in tables or []:
        n = sum(1 for r in t if len(r) >= 9 and is_code(r[0]))
        if n and (best is None or n > best[0]):
            best = (n, t)
    return best[1] if best else None


def companies(tables):
    out = {}
    for r in companies_table(tables) or []:
        if len(r) >= 9 and is_code(r[0]):
            close, pct, vol, val = num(r[5]), num(r[6]), num(r[7]), num(r[8])
            if None in (close, pct):
                continue
            out[r[0]] = {"name": r[1], "close": close, "pct": pct / 100, "volume": vol, "value": val}
    return out


def leader_tables(tables, cos):
    """Volume and value leaders: 3-cell [name, close, %] tables of 5 rows whose names are companies.
    The first such table is the volume leaders, the second the value leaders (8 Dec layout); the
    order is then checked against the companies' own volume and value."""
    names = {v["name"]: k for k, v in cos.items()}
    found = []
    for t in tables or []:
        rows = [r for r in t if len(r) >= 3 and r[0] in names and num(r[1]) is not None]
        if len(rows) >= 5 and len(rows) == len([r for r in t if len(r) >= 3 and num(r[1]) is not None]):
            found.append([[names[r[0]], r[0], num(r[1]), num(r[2]) / 100] for r in rows[:5]])
    vol = val = None
    for rows in found:
        vols = [cos[r[0]]["volume"] for r in rows]
        vals = [cos[r[0]]["value"] for r in rows]
        if vol is None and None not in vols and vols == sorted(vols, reverse=True) and max(vols) == max(v["volume"] or 0 for v in cos.values()):
            vol = rows
        elif val is None and None not in vals and vals == sorted(vals, reverse=True) and max(vals) == max(v["value"] or 0 for v in cos.values()):
            val = rows
    return vol, val


def movers(tables):
    """Gainers and losers from the summary: [code, name, close, change, %] rows, 5 each."""
    out = []
    for t in tables or []:
        rows = [r for r in t if len(r) >= 5 and is_code(r[0]) and num(r[2]) is not None and num(r[4]) is not None]
        if len(rows) >= 5:
            out.append([[r[0], r[1], num(r[2]), num(r[4]) / 100] for r in rows[:5]])
    gain = next((x for x in out if all(r[3] > 0 for r in x)), None)
    lose = next((x for x in out if all(r[3] < 0 for r in x)), None)
    return gain, lose


def sectors(text):
    """22 sector tiles and the TASI tile: '<name> <level> <pct>%' after the heatmap heading."""
    h0 = (text or "").find(HEATMAP)
    if h0 < 0:
        return [], None
    h1 = text.find("Frequently Asked Questions", h0)
    seg = text[h0 + len(HEATMAP): h1 if h1 > 0 else None]
    secs, tasi = [], None
    for m in re.finditer(r"\s*(.+?) ([\d,]+\.\d+) (-?[\d.]+)%", seg):
        name, level, p = m.group(1).strip(), num(m.group(2)), num(m.group(3)) / 100
        if name == "Tadawul All Share Index (TASI)":
            tasi = {"close": level, "change_pct": p}
        elif name not in NOT_SECTORS:
            secs.append([name, level, p])
    return secs, tasi


def tile(text, label):
    """'<label> 21,279.68 105.21 (0.50%)' -> close, points, %."""
    m = re.search(re.escape(label) + r"\s+(" + NUM + r")\s+(" + NUM + r")\s+\((" + NUM + r")%\)", text or "")
    if not m:
        return None
    return {"close": num(m.group(1)), "change_pts": num(m.group(2)), "change_pct": num(m.group(3)) / 100}


def dd_tasi(text):
    """TASI close, points and % from the Detailed Daily text, and the market value traded."""
    out = {}
    m = re.search(r"(?:TASI|Tadawul All Share Index)\D{0,60}?(" + NUM + r")\s+(" + NUM + r")\s+\(?(" + NUM + r")\s*%", text or "")
    if m and (num(m.group(1)) or 0) > 1000:
        out = {"close": num(m.group(1)), "change_pts": num(m.group(2)), "change_pct": num(m.group(3)) / 100}
    v = re.search(r"Value Traded\s*(?:\(SAR\))?\D{0,30}?(" + NUM + r")", text or "", re.I)
    return out, (num(v.group(1)) if v else None)


def parse(pages):
    dd, se = pages.get("dd") or {}, pages.get("sum_en") or {}
    res = {"source": "saudiexchange.sa", "market_date": market_date(dd), "checks": []}
    cos = companies(dd.get("tables"))
    res["companies"] = cos
    vol, val = leader_tables(dd.get("tables"), cos)
    res["volume_leaders"] = [[c, n, cl, p] for c, n, cl, p in vol] if vol else None
    res["value_leaders"] = [[c, n, cl, p] for c, n, cl, p in val] if val else None
    g1, _ = movers(se.get("tables"))
    _, l2 = movers(se.get("tables_after_losers"))
    g2, _ = movers(se.get("tables_after_losers"))
    res["gainers"], res["losers"] = g1 or g2, l2
    secs, tasi_tile = sectors(se.get("text"))
    res["sectors"] = secs
    t = tile(se.get("text"), "TASI") or {}
    if tasi_tile:
        t = dict(t, **{k: v for k, v in tasi_tile.items() if k not in t})
    res["tasi_tile"] = t or None
    res["nomu"] = tile(se.get("text"), "NomuC")
    res["tasi"], res["value_traded_sar"] = dd_tasi(dd.get("text"))
    # E1: the TASI tile (no date on it) must match the Detailed Daily, else stop
    a, b = res["tasi"].get("close"), (res["tasi_tile"] or {}).get("close")
    if a is not None and b is not None:
        ok = abs(a - b) < 0.005
        res["checks"].append({"check": "E1 TASI tile vs Detailed Daily", "dd": a, "tile": b, "ok": ok})
    if not res["tasi"] and res["tasi_tile"] and res["tasi_tile"].get("change_pts") is not None:
        res["checks"].append({"check": "E1 TASI from tile only", "ok": False,
                              "why": "Detailed Daily TASI figures not found; tile has no date"})
    need = {"market_date": res["market_date"], "tasi": res["tasi"], "value_traded_sar": res["value_traded_sar"],
            "gainers": res["gainers"], "losers": res["losers"], "sectors": len(secs) == 22 or None,
            "companies": cos or None, "volume_leaders": res["volume_leaders"], "value_leaders": res["value_leaders"],
            "nomu": res["nomu"]}
    res["missing"] = [k for k, v in need.items() if not v]
    if secs and len(secs) != 22:
        res["missing"].append(f"sectors: {len(secs)} read, 22 expected")
    return res


# ------------------------------------------------------------------ fetch
def default_browser():
    return "msedge" if os.name == "nt" else "chrome"


def fetch(channel=None):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    try:
        from tadawul_fetch import OFFSCREEN
    except ImportError:
        OFFSCREEN = ["--window-position=-2400,0"]
    from playwright.sync_api import sync_playwright
    p = sync_playwright().start()
    b = p.chromium.launch(channel=channel or default_browser(), headless=False,
                          args=["--disable-blink-features=AutomationControlled"] + list(OFFSCREEN))
    out = {"read_at": datetime.now().strftime("%Y-%m-%d %H:%M"), "errors": []}
    try:
        pg = b.new_context(locale="en-US", viewport={"width": 1280, "height": 900}).new_page()
        for k, url in PAGES.items():
            try:
                pg.goto(url, timeout=120000, wait_until="domcontentloaded")
                pg.wait_for_timeout(8000)
                if "saudiexchange.sa" not in pg.url or "Access Denied" in (pg.title() or ""):
                    raise RuntimeError(f"blocked ({pg.url}): no Saudi route?")
                out[k] = pg.evaluate(DUMP_JS)
                if k == "sum_en":
                    out[k]["loser_tab"] = None
                    for label in LOSER_TABS:
                        loc = pg.get_by_text(label, exact=True)
                        if loc.count():
                            loc.first.click()
                            pg.wait_for_timeout(3000)
                            out[k]["loser_tab"] = label
                            out[k]["tables_after_losers"] = pg.evaluate(DUMP_JS)["tables"]
                            break
            except Exception as e:  # noqa: BLE001  (one page down: keep the others)
                out["errors"].append(f"{k}: {e}")
        return out
    finally:
        b.close()
        p.stop()


def archive(store, res, pages):
    d = os.path.join(store, "tadawul", res.get("market_date") or "unknown-date")
    os.makedirs(d, exist_ok=True)
    stamp = datetime.now().strftime("%H%M%S")
    for name, obj in (("pages.json", pages), ("sx.json", res)):
        p = os.path.join(d, name)
        if os.path.exists(p):                       # keep every capture: older ones get a time suffix
            os.replace(p, os.path.join(d, f"{name[:-5]}.{stamp}.json"))
        with open(p, "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, indent=1)
    return d


def previous(store, market_date):
    """The latest archived sx.json before market_date, or None (E1 value-change base)."""
    root = os.path.join(store, "tadawul")
    days = sorted(n for n in (os.listdir(root) if os.path.isdir(root) else [])
                  if re.fullmatch(r"\d{4}-\d{2}-\d{2}", n) and (market_date is None or n < market_date))
    for n in reversed(days):
        p = os.path.join(root, n, "sx.json")
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                return json.load(f)
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--store", help="archive root (keeps every capture)")
    ap.add_argument("--browser")
    ap.add_argument("--from-pages", help="re-parse a saved pages.json, no browser")
    a = ap.parse_args(argv)
    if a.from_pages:
        with open(a.from_pages, encoding="utf-8") as f:
            pages = json.load(f)
    else:
        try:
            pages = fetch(a.browser)
        except Exception as e:  # noqa: BLE001
            json.dump({"source": "saudiexchange.sa", "error": str(e)}, open(a.out, "w", encoding="utf-8"))
            print(f"UNREACHABLE saudiexchange.sa: {e}", file=sys.stderr)
            return 1
    if not any(k in pages for k in ("dd", "sum_en")):
        json.dump({"source": "saudiexchange.sa", "error": "; ".join(pages.get("errors", []))}, open(a.out, "w", encoding="utf-8"))
        print("UNREACHABLE saudiexchange.sa: " + "; ".join(pages.get("errors", [])), file=sys.stderr)
        return 1
    res = parse(pages)
    res["errors"] = pages.get("errors", [])
    res["read_at"] = pages.get("read_at")
    if a.store:
        res["archive"] = archive(a.store, res, pages)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    bad_check = [c for c in res["checks"] if not c["ok"]]
    print(json.dumps({"market_date": res["market_date"], "tasi": res["tasi"], "missing": res["missing"],
                      "failed_checks": bad_check}, ensure_ascii=False))
    return 2 if res["missing"] or bad_check else 0


if __name__ == "__main__":
    sys.exit(main())
