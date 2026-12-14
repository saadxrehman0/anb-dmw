#!/usr/bin/env python3
"""TASI figures for the TASI bullet from saudiexchange.sa (tree E1, E2; Tadawul only, never a
second source: if Tadawul is down the figures stay TK and Saad is messaged).

Rewritten 8 Dec 2026 on top of sx_reports.py. The first version read the market summary only and
came back with empty gainer and loser lists and no market date on the office PC (it never clicked
the Top Losers tab and the tables have no headings). Now:
  1. the Detailed Daily report gives the market date, TASI close, points, % and value traded;
  2. the market summary gives the gainers, then the Top Losers tab is clicked for the losers;
  3. E1 check: the TASI tile must match the Detailed Daily, and --expect-date must equal the
     report's market date (the previous session), else exit 2 and the figures are not used;
  4. value-traded change = today's / previous session's value - 1, both from the run's own saved
     reports (E1, the one allowed calculation); no saved previous report = value only.

  python tasi_fetch.py --out "<RUN>/news/tasi_sx.json" [--store STORE] [--expect-date 2026-12-07]
                       [--browser chrome|msedge] [--from-pages pages.json]

Output (percent figures in percent, as printed): {"source", "market_date", "read_at",
  "tasi": {"level", "change_pts", "change_pct"}, "value_traded_sar", "value_traded_change_pct",
  "gainers": [[name, last, pct], ...], "losers": [...], "gainers_codes", "losers_codes",
  "sectors": [[name, pct], ...], "missing": [...], "checks": [...], "sx": <sx_reports output>}
Exit 0: all found and checked. Exit 2: something missing or a check failed (see missing/checks).
Exit 1: not reachable.
"""
import argparse, json, os, sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sx_reports as SX  # noqa: E402


def r2(x):
    return None if x is None else round(x * 100, 2)


def from_sx(sx, prev=None, expect_date=None):
    t = sx.get("tasi") or {}
    res = {"source": "saudiexchange.sa", "market_date": sx.get("market_date"),
           "tasi": {"level": t.get("close"), "change_pts": t.get("change_pts"), "change_pct": r2(t.get("change_pct"))},
           "value_traded_sar": sx.get("value_traded_sar"), "value_traded_change_pct": None,
           "gainers": [[n, c, r2(p)] for _, n, c, p in sx.get("gainers") or []],
           "losers": [[n, c, r2(p)] for _, n, c, p in sx.get("losers") or []],
           "gainers_codes": [x[0] for x in sx.get("gainers") or []],
           "losers_codes": [x[0] for x in sx.get("losers") or []],
           "sectors": [[n, r2(p)] for n, _, p in sx.get("sectors") or []],
           "checks": list(sx.get("checks") or []), "missing": list(sx.get("missing") or [])}
    if expect_date:
        ok = sx.get("market_date") == expect_date
        res["checks"].append({"check": "E1 market date is the previous session", "want": expect_date,
                              "got": sx.get("market_date"), "ok": ok})
    pv = (prev or {}).get("value_traded_sar")
    if res["value_traded_sar"] and pv:
        res["value_traded_change_pct"] = round((res["value_traded_sar"] / pv - 1) * 100, 1)
        res["value_traded_base"] = {"market_date": prev.get("market_date"), "value_traded_sar": pv}
    elif res["value_traded_sar"]:
        res["checks"].append({"check": "E1 value-traded change", "ok": True,
                              "why": "no saved previous report: value only, note it in the Doc"})
    return res


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--store", help="the run's archive root; every capture is kept there")
    ap.add_argument("--expect-date", help="YYYY-MM-DD the report must carry (the previous session)")
    ap.add_argument("--browser")
    ap.add_argument("--from-pages", help="re-parse a saved pages.json (sx_reports capture), no browser")
    a = ap.parse_args(argv)
    if a.from_pages:
        pages = json.load(open(a.from_pages, encoding="utf-8"))
    else:
        try:
            pages = SX.fetch(a.browser)
        except Exception as e:  # noqa: BLE001
            json.dump({"source": "saudiexchange.sa", "error": str(e)}, open(a.out, "w", encoding="utf-8"))
            print(f"UNREACHABLE saudiexchange.sa: {e}", file=sys.stderr)
            return 1
    if not any(k in pages for k in ("dd", "sum_en")):
        err = "; ".join(pages.get("errors", [])) or "no page read"
        json.dump({"source": "saudiexchange.sa", "error": err}, open(a.out, "w", encoding="utf-8"))
        print(f"UNREACHABLE saudiexchange.sa: {err}", file=sys.stderr)
        return 1
    sx = SX.parse(pages)
    prev = SX.previous(a.store, sx.get("market_date")) if a.store else None
    if a.store:
        sx["archive"] = SX.archive(a.store, sx, pages)
    res = from_sx(sx, prev, a.expect_date)
    res["read_at"] = pages.get("read_at") or datetime.now().strftime("%Y-%m-%d %H:%M")
    res["errors"] = pages.get("errors", [])
    res["sx"] = sx
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    bad = [c for c in res["checks"] if not c.get("ok")]
    print(json.dumps({k: res[k] for k in ("market_date", "tasi", "value_traded_sar", "missing")} | {"failed_checks": bad},
                     ensure_ascii=False))
    return 2 if res["missing"] or bad else 0


if __name__ == "__main__":
    sys.exit(main())
