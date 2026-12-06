#!/usr/bin/env python3
"""TASI figures for the TASI bullet from saudiexchange.sa, the default source (Saad, 6 Dec 2026:
"the TASI bullet comes from saudiexchange.sa, never TK while waiting for the team's data file";
rules/global-tasi.md, TASI bullet sources 1 to 3).

Opens the exchange's pages in the same visible, off-screen Edge window tadawul_fetch.py uses
(Akamai turns away scripts and headless browsers; needs the PC's Saudi route), and returns every
table cell by cell plus the page text, then picks out the figures the bullet needs:

  python tasi_fetch.py --out "<RUN>/news/tasi_sx.json" [--browser msedge] [--from-dump dump.json]

Output: {"source": "saudiexchange.sa", "read_at_pkt", "tasi": {"level", "change_pts", "change_pct"},
         "gainers": [[name, last, pct], ...], "losers": [...], "value_traded_sar",
         "sectors": [[name, pct], ...], "missing": [...], "pages": {...raw dump...}}
Exit 0: level, points and % all found. Exit 2: the pages loaded but a figure was not found
(see "missing"; the raw dump is in the file for the stage to read). Exit 1: not reachable.

UNTESTED against the live site when written (6 Dec 2026, from the cloud, which has no Saudi
route): the parsing works on the page's own tables and text, so the first PC run shows whether
the labels match. --from-dump re-parses a saved dump without a browser (tests, debugging).
"""
import argparse, json, os, re, sys
from datetime import datetime

SITE = "https://www.saudiexchange.sa"
PAGES = {
    "summary": SITE + "/wps/portal/saudiexchange/ourmarkets/main-market-watch/marketsummary?locale=en",
    "indices": SITE + "/wps/portal/saudiexchange/ourmarkets/main-market-watch/indices-performance?locale=en",
}

DUMP_JS = r"""
() => {
  const clean = s => (s || '').replace(/[‎‏]/g, '').replace(/\s+/g, ' ').trim();
  const tables = [...document.querySelectorAll('table')].map(t => ({
    head: clean((t.closest('section,div') || t).querySelector('h1,h2,h3,h4,h5,.title,caption')?.innerText),
    rows: [...t.querySelectorAll('tr')].map(r => [...r.querySelectorAll('th,td')].map(c => clean(c.innerText)))
      .filter(r => r.some(x => x))}));
  return {url: location.href, title: document.title, text: clean(document.body.innerText).slice(0, 60000), tables};
}
"""

NUM = r"[-+−]?\d{1,3}(?:,\d{3})*(?:\.\d+)?|[-+−]?\d+(?:\.\d+)?"


def num(s):
    if s is None:
        return None
    s = str(s).replace("−", "-").replace(",", "").replace("%", "").replace("+", "").strip()
    try:
        return float(s)
    except ValueError:
        return None


def parse_tasi(text):
    """TASI level, points and % from the summary text: 'TASI 10,234.56 -45.67 -0.44%' and the
    common variants (labels between the figures, brackets round the %)."""
    m = re.search(r"\bTASI\b[^0-9\-+−]{0,40}(" + NUM + r")\s*[^0-9\-+−]{0,20}(" + NUM + r")\s*[^0-9\-+−]{0,20}\(?(" + NUM + r")\s*%",
                  text or "")
    if not m:
        return {}
    level, pts, pct = num(m.group(1)), num(m.group(2)), num(m.group(3))
    if level is None or level < 1000:       # an index level, not a %, comes first
        return {}
    return {"level": level, "change_pts": pts, "change_pct": pct}


def find_table(tables, *words):
    """The first table whose heading or header row holds all the words (case-insensitive)."""
    for t in tables or []:
        hay = (t.get("head") or "") + " " + " ".join((t.get("rows") or [[]])[0])
        if all(w.lower() in hay.lower() for w in words):
            return t
    return None


def movers(t):
    """[[name, last, pct], ...] from a gainers/losers table: the name is the first non-numeric
    cell, the % the last cell that parses as a number."""
    out = []
    for r in (t or {}).get("rows", [])[1:]:
        name = next((c for c in r if c and num(c) is None), None)
        nums = [num(c) for c in r if num(c) is not None]
        if name and len(nums) >= 2:
            out.append([name, nums[0], nums[-1]])
    return out


def value_traded(text):
    m = re.search(r"Value Traded(?:\s*\(SAR\))?[^0-9]{0,30}(" + NUM + r")", text or "", re.I)
    return num(m.group(1)) if m else None


def parse(dump):
    s = dump.get("summary") or {}
    i = dump.get("indices") or {}
    res = {"source": "saudiexchange.sa", "tasi": parse_tasi(s.get("text", "")),
           "gainers": movers(find_table(s.get("tables"), "gainer")),
           "losers": movers(find_table(s.get("tables"), "loser")),
           "value_traded_sar": value_traded(i.get("text", "")) or value_traded(s.get("text", ""))}
    res["missing"] = [k for k in ("level", "change_pts", "change_pct") if res["tasi"].get(k) is None]
    res["missing"] += [k for k in ("gainers", "losers", "value_traded_sar") if not res[k]]
    return res


def fetch(channel=None):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from tadawul_fetch import OFFSCREEN, default_browser
    from playwright.sync_api import sync_playwright
    p = sync_playwright().start()
    b = p.chromium.launch(channel=channel or default_browser(), headless=False,
                          args=["--disable-blink-features=AutomationControlled"] + OFFSCREEN)
    try:
        pg = b.new_context(locale="en-US", viewport={"width": 1280, "height": 900}).new_page()
        out = {}
        for k, url in PAGES.items():
            pg.goto(url, timeout=120000, wait_until="domcontentloaded")
            pg.wait_for_timeout(8000)
            if "saudiexchange.sa" not in pg.url:
                raise RuntimeError(f"{k} page did not load ({pg.url}): blocked, or no Saudi route?")
            out[k] = pg.evaluate(DUMP_JS)
        return out
    finally:
        b.close()
        p.stop()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--browser")
    ap.add_argument("--from-dump", help="re-parse a saved dump (the 'pages' of an earlier output)")
    a = ap.parse_args(argv)
    try:
        dump = json.load(open(a.from_dump, encoding="utf-8")).get("pages") if a.from_dump else fetch(a.browser)
    except Exception as e:
        json.dump({"source": "saudiexchange.sa", "error": str(e)}, open(a.out, "w", encoding="utf-8"))
        print(f"UNREACHABLE saudiexchange.sa: {e}", file=sys.stderr)
        return 1
    res = parse(dump)
    res["read_at_pkt"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    res["pages"] = dump
    json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: res[k] for k in ("tasi", "value_traded_sar", "missing")}))
    return 2 if any(k in res["missing"] for k in ("level", "change_pts", "change_pct")) else 0


if __name__ == "__main__":
    sys.exit(main())
