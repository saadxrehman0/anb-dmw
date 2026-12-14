#!/usr/bin/env python3
"""The run's own calendar store (tree A4 cut, L1 to L3; 8 Dec 2026 blocker fix).

The run never writes or reads the team's Manual File-Calendar.xlsx. Each edition's calendar rows
(cal_fetch.py output, settled by S6) are kept here, one folder per edition:

    <store>/calendar/<YYYY-MM-DD>/rows.json   the rows build_dmw.py puts on slide 2
    <store>/calendar/<YYYY-MM-DD>/cal.json    sources, review items, dropped rows (audit)

  python cal_store.py save  --store STORE --edition 2026-12-09 --rows rows.json [--cal cal.json]
  python cal_store.py path  --store STORE --edition 2026-12-09      prints rows.json path, exit 1 if absent
  python cal_store.py check --store STORE --edition 2026-12-09      exit 0 when the rows are there and valid

Python use: load_rows(store, edition), prev_pairs(store, edition) (EN -> AR economic wording from
earlier editions, the store's stand-in for the old --prev-cal file), deck_rows(rows) (the tuples
build_dmw.fill_calendars takes).
"""
import argparse, json, os, shutil, sys
from datetime import date, datetime

EVENT_KEYS = ("date", "company_en", "event_en")
ECO_KEYS = ("date", "event_en")


def cal_dir(store, edition):
    return os.path.join(store, "calendar", str(edition))


def rows_path(store, edition):
    return os.path.join(cal_dir(store, edition), "rows.json")


def validate(rows):
    """List of problems with a rows.json dict; empty when it is usable."""
    bad = []
    if not isinstance(rows, dict):
        return ["rows is not an object"]
    for block, keys in (("events", EVENT_KEYS), ("economic", ECO_KEYS)):
        items = rows.get(block)
        if not isinstance(items, list):
            bad.append(f"'{block}' missing")
            continue
        for i, r in enumerate(items):
            for k in keys:
                if not r.get(k):
                    bad.append(f"{block}[{i}] has no {k}")
            try:
                date.fromisoformat(str(r.get("date")))
            except ValueError:
                bad.append(f"{block}[{i}] date '{r.get('date')}' is not YYYY-MM-DD")
    return bad


def save(store, edition, rows, cal=None):
    bad = validate(rows)
    if bad:
        raise ValueError("rows.json not saved: " + "; ".join(bad))
    d = cal_dir(store, edition)
    os.makedirs(d, exist_ok=True)
    tmp = rows_path(store, edition) + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
    os.replace(tmp, rows_path(store, edition))
    if cal:
        shutil.copyfile(cal, os.path.join(d, "cal.json"))
    return rows_path(store, edition)


def load_rows(store, edition):
    p = rows_path(store, edition)
    with open(p, encoding="utf-8-sig") as f:
        rows = json.load(f)
    bad = validate(rows)
    if bad:
        raise ValueError(f"{p}: " + "; ".join(bad))
    return rows


def editions(store):
    root = os.path.join(store, "calendar")
    out = []
    for n in os.listdir(root) if os.path.isdir(root) else []:
        try:
            out.append(date.fromisoformat(n))
        except ValueError:
            pass
    return sorted(out)


def prev_pairs(store, edition, keep=60):
    """EN -> AR economic wording from up to `keep` earlier stored editions, newest wins; and the
    store's blank marker. Only rows whose Arabic is real wording (not TK) count."""
    ed = date.fromisoformat(str(edition))
    pairs, blank = {}, None
    for e in [x for x in editions(store) if x < ed][-keep:]:
        try:
            rows = load_rows(store, e.isoformat())
        except (OSError, ValueError):
            continue
        blank = rows.get("blank") or blank
        for r in rows.get("economic", []):
            en, ar = (r.get("event_en") or "").strip(), (r.get("event_ar") or "").strip()
            if en and ar and ar.upper() != "TK":
                pairs[" ".join(en.split())] = " ".join(ar.split())
    return pairs, blank


def deck_rows(rows):
    """(events, econ, ar_events, ar_econ) in the shapes build_dmw.fill_calendars takes."""
    blank = rows.get("blank") or "-"
    d = lambda s: datetime.strptime(s, "%Y-%m-%d")
    fig = lambda v: blank if v in (None, "") else str(v)
    tk = lambda v: "" if not v or str(v).strip().upper() == "TK" else v
    ev = [(d(r["date"]), r["company_en"], r["event_en"]) for r in rows["events"]]
    ec = [(d(r["date"]), r["event_en"], fig(r.get("prior")), fig(r.get("estimate"))) for r in rows["economic"]]
    ev_ar = [(tk(r.get("event_ar")), tk(r.get("company_ar"))) for r in rows["events"]]
    ec_ar = [tk(r.get("event_ar")) for r in rows["economic"]]
    return ev, ec, ev_ar, ec_ar


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["save", "path", "check"])
    ap.add_argument("--store", required=True)
    ap.add_argument("--edition", required=True)
    ap.add_argument("--rows")
    ap.add_argument("--cal")
    a = ap.parse_args(argv)
    if a.cmd == "save":
        if not a.rows:
            ap.error("save needs --rows")
        with open(a.rows, encoding="utf-8-sig") as f:
            rows = json.load(f)
        try:
            print(save(a.store, a.edition, rows, a.cal))
        except ValueError as e:
            print(str(e), file=sys.stderr)
            return 2
        return 0
    p = rows_path(a.store, a.edition)
    if a.cmd == "path":
        print(p)
        return 0 if os.path.exists(p) else 1
    try:
        rows = load_rows(a.store, a.edition)
    except (OSError, ValueError) as e:
        print(f"NOT READY: {e}")
        return 1
    print(f"OK {p}: {len(rows['events'])} events, {len(rows['economic'])} economic")
    return 0


if __name__ == "__main__":
    sys.exit(main())
