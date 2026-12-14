#!/usr/bin/env python3
"""The run's own data for slides 1 and 3 (tree A2, R1; 8 Dec 2026 blocker fix). Replaces the team's
data file (PPT-ENG / PPT-AR) and Graphs deck: build_dmw.py --rundata reads what this writes.

Sources (each cell carries its source in "sources"; a cell nobody can source is null = yellow TK):
  Tadawul      sx_reports.py output: TASI and Nomu cards, TASI value traded and its change (from
               the run's own saved previous report, E1), sector and company blocks of slide 3
  Bloomberg    Saad's own Excel export (approved by name under R1, A2b): slide 3 International,
               Regional, Commodities and Rates rows, TASI YTD, sector Fwd P/E when the sheet has it.
               Sheet layout as proven on 8 Dec (Sheet1: labels in column A from 'MSCI (World)' and
               'WTI (USD/bbl)', column G from 'Saudi (TASI)' and 'KSA SAIBOR 3M'; 4 value columns
               to the right of each label). Labels must equal the template's rows, else that row is TK.

  python run_data.py --date 2026-12-08 --sx RUN/data/sx.json [--prev-sx STORE/.../sx.json]
                     [--bloomberg "dmw data.xlsx"] [--mapping data/Mapping.xlsx] --out RUN/data/rundata.json
  python run_data.py --check RUN/data/rundata.json        exit 0 when it is there and for --date

Not yet sourced (stay TK, listed under "tk"): TASI MTD and 3M to 5Y, Nomu value traded and YTD,
sector Fwd P/E and YTD unless the Bloomberg sheet carries them, the three charts.
"""
import argparse, json, os, re, sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)

SIDE = {  # key: (column of the label, first label, rows) in the Bloomberg sheet
    "intl": (1, "MSCI (World)", 10), "reg": (7, "Saudi (TASI)", 10),
    "comm": (1, "WTI (USD/bbl)", 12), "rates": (7, "KSA SAIBOR 3M", 4)}
INDEX_KEYS = ("dod", "mtd", "ytd", "vt_dod", "3m", "6m", "1y", "3y", "5y")


def _num(v):
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip().replace(",", "")
    if s in ("", "-", "_", "#N/A", "N/A") or s.upper().startswith("#N/A"):
        return None
    try:
        return float(s.rstrip("%")) / (100 if s.endswith("%") else 1)
    except ValueError:
        return None


def read_bloomberg(path):
    """{key: [[label, v1, v2, v3, v4], ...]} plus {'sector_pe': {name: pe}} when a sheet has one."""
    import openpyxl
    wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
    ws = wb["Sheet1"] if "Sheet1" in wb.sheetnames else wb.worksheets[0]
    grid = [list(r) for r in ws.iter_rows(values_only=True)]
    out, notes = {}, []
    cell = lambda r, c: grid[r][c - 1] if r < len(grid) and c - 1 < len(grid[r]) else None
    for key, (col, first, n) in SIDE.items():
        r0 = next((r for r in range(len(grid)) if str(cell(r, col) or "").strip() == first), None)
        if r0 is None:
            notes.append(f"Bloomberg: '{first}' not found in column {col}; {key} rows TK")
            continue
        out[key] = [[str(cell(r, col) or "").strip()] + [_num(cell(r, col + k)) for k in range(1, 5)]
                    for r in range(r0, r0 + n)]
    pe = {}
    for name in wb.sheetnames:
        if re.search(r"sector", name, re.I) and re.search(r"p/?e", name, re.I):
            for row in wb[name].iter_rows(values_only=True):
                if row and row[0] and len(row) > 1 and _num(row[1]) is not None:
                    pe[str(row[0]).strip()] = _num(row[1])
    out["sector_pe"] = pe
    return out, notes


def template_labels():
    """Standing row labels of the four side blocks, from the EN template (the deck's own words)."""
    from pptx import Presentation
    prs = Presentation(os.path.join(REPO, "templates", "DMW Template v2 - EN.pptx"))
    s3 = prs.slides[2]
    t = {sh.name: sh.table for sh in s3.shapes if sh.has_table}
    spots = {"intl": ("s3.markets", 0, 10), "reg": ("s3.markets", 13, 10),
             "comm": ("s3.global", 0, 12), "rates": ("s3.global", 15, 4)}
    return {k: [t[n].cell(h + 2 + i, 0).text.strip() for i in range(c)] for k, (n, h, c) in spots.items()}


def sector_ar_names(mapping):
    import openpyxl
    try:
        ws = openpyxl.load_workbook(mapping, read_only=True)["mapping"]
    except (OSError, KeyError):
        return {}
    rows = ws.iter_rows(values_only=True)
    hdr = [str(x or "").strip() for x in next(rows)]
    if "Sector Name - English" not in hdr or "Sector Name - Arabic" not in hdr:
        return {}
    e, a = hdr.index("Sector Name - English"), hdr.index("Sector Name - Arabic")
    out = {}
    for r in rows:
        if r[e] and r[a]:
            out.setdefault(str(r[e]).strip().lower(), str(r[a]).strip())
    return out


def build(report_date, sx, prev_sx=None, bb=None, bb_notes=(), mapping=None, labels=None):
    src, tk = {}, []
    t, n = sx.get("tasi") or {}, sx.get("nomu") or {}
    vt, pvt = sx.get("value_traded_sar"), (prev_sx or {}).get("value_traded_sar")
    vt_dod = (vt / pvt - 1) if vt and pvt else None
    reg = {r[0]: r for r in (bb or {}).get("reg", [])}
    tasi_ytd = reg.get("Saudi (TASI)", [None] * 5)[4]
    cards = {"TASI": {"close": t.get("close"), "dod": t.get("change_pct"),
                      "vt": vt / 1e9 if vt else None, "ytd": tasi_ytd, "unit": "bn"},
             "NOMU": {"close": n.get("close"), "dod": n.get("change_pct"), "vt": None, "ytd": None, "unit": "mn"}}
    src["cards.TASI"] = "Tadawul Detailed Daily; YTD from Saad's Bloomberg file (Saudi (TASI) row)"
    src["cards.NOMU"] = "Tadawul market summary NomuC tile; value traded and YTD not sourced yet"
    index = {"TASI": dict.fromkeys(INDEX_KEYS), "NOMU": dict.fromkeys(INDEX_KEYS)}
    index["TASI"].update(dod=t.get("change_pct"), ytd=tasi_ytd, vt_dod=vt_dod)
    index["NOMU"].update(dod=n.get("change_pct"))
    if vt and not pvt:
        tk.append("TASI value traded DoD: no saved previous Detailed Daily (value only, note in the Doc)")
    tk += ["Index Performance MTD, 3M, 6M, 1Y, 3Y, 5Y (TASI and Nomu): no source built yet",
           "Nomu value traded and YTD: no source built yet"]
    # slide 3, Tadawul blocks
    cos = sx.get("companies") or {}
    sec_ar = sector_ar_names(mapping) if mapping else {}
    pe = (bb or {}).get("sector_pe") or {}
    secs = sx.get("sectors") or []

    def sec_rows(rows):
        out = []
        for name, level, p in rows:
            ar = sec_ar.get(name.lower()) or sec_ar.get(re.sub(r"\s+index$", "", name.lower()))
            out.append({"label": name, "label_ar": ar, "v": [level, p, pe.get(name), None]})
            if not ar:
                tk.append(f"Arabic sector name for '{name}' not in Mapping.xlsx")
        return out
    top_sec = sec_rows(sorted(secs, key=lambda s: -s[2])[:5]) if len(secs) == 22 else None
    lag_sec = sec_rows(sorted(secs, key=lambda s: s[2])[:5]) if len(secs) == 22 else None
    if secs and len(secs) != 22:
        tk.append(f"sector blocks: {len(secs)} sectors read, 22 expected")
    if not pe:
        tk.append("sector Fwd P/E: not in the Bloomberg file")
    tk.append("sector YTD: no source built yet")

    def co_rows(rows):
        if not rows:
            return None
        out = []
        for code, name, close, p in rows:
            c = cos.get(code) or {}
            vol, val = c.get("volume"), c.get("value")
            out.append({"label": name, "code": code,
                        "v": [close, p, vol / 1e6 if vol is not None else None, val / 1e6 if val is not None else None]})
        return out
    s3 = {"top_sec": top_sec, "lag_sec": lag_sec, "top_co": co_rows(sx.get("gainers")),
          "lag_co": co_rows(sx.get("losers")), "val_co": co_rows(sx.get("value_leaders")),
          "vol_co": co_rows(sx.get("volume_leaders"))}
    for k in ("top_co", "lag_co", "val_co", "vol_co"):
        src[f"slide3.{k}"] = "Tadawul (market summary / Detailed Daily)"
    # slide 3, Bloomberg blocks: the template's labels are the deck's; a label mismatch = TK row
    labels = labels or template_labels()
    for k in SIDE:
        rows = (bb or {}).get(k)
        want = labels[k]
        if not rows:
            s3[k] = [{"label": w, "v": [None] * 4} for w in want]
            tk.append(f"slide 3 {k}: Bloomberg file not given or block not found")
            continue
        out = []
        for w, r in zip(want, rows):
            if r[0] != w:
                tk.append(f"slide 3 {k}: Bloomberg row '{r[0]}' vs template row '{w}': row TK")
                out.append({"label": w, "v": [None] * 4})
            else:
                out.append({"label": w, "v": r[1:5]})
        s3[k] = out
        src[f"slide3.{k}"] = "Saad's Bloomberg file"
    tk.append("charts (slide 1 x2, slide 3 sector YTD): no chart builder yet")
    return {"date": report_date, "market_date": sx.get("market_date"), "cards": cards, "index": index,
            "slide3": s3, "charts": {}, "sources": src, "tk": tk + list(bb_notes),
            "sx_checks": sx.get("checks") or [], "sx_missing": sx.get("missing") or []}


def check(path, want_date=None):
    try:
        d = json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError) as e:
        return f"not ready: {e}"
    for k in ("date", "cards", "index", "slide3"):
        if k not in d:
            return f"not ready: '{k}' missing"
    if want_date and d["date"] != want_date:
        return f"not ready: rundata is for {d['date']}, not {want_date}"
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--date")
    ap.add_argument("--sx")
    ap.add_argument("--prev-sx", help="previous session's sx.json (default: latest earlier one in --store)")
    ap.add_argument("--store")
    ap.add_argument("--bloomberg")
    ap.add_argument("--mapping", default=os.path.join(REPO, "data", "Mapping.xlsx"))
    ap.add_argument("--out")
    ap.add_argument("--check")
    a = ap.parse_args(argv)
    if a.check:
        err = check(a.check, a.date)
        print(err or f"OK {a.check}")
        return 1 if err else 0
    if not (a.date and a.sx and a.out):
        ap.error("--date, --sx and --out are needed")
    date.fromisoformat(a.date)
    sx = json.load(open(a.sx, encoding="utf-8"))
    prev = None
    if a.prev_sx:
        prev = json.load(open(a.prev_sx, encoding="utf-8"))
    elif a.store:
        sys.path.insert(0, HERE)
        from sx_reports import previous
        prev = previous(a.store, sx.get("market_date"))
    bb, notes = (read_bloomberg(a.bloomberg) if a.bloomberg else (None, ["Bloomberg file not given: its rows TK"]))
    d = build(a.date, sx, prev, bb, notes, a.mapping)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(d, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"rundata {a.date} (market date {d['market_date']}): {len(d['tk'])} TK notes -> {a.out}")
    for x in d["tk"]:
        print("TK", x)
    return 0


if __name__ == "__main__":
    sys.exit(main())
