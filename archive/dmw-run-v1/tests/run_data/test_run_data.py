"""Blocker fixes of 8 Dec 2026: Tadawul reader, tasi_fetch lists, run data, calendar store, and a
deck build that opens no team file."""
import json, os, sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(HERE))
import fixtures as F  # noqa: E402
import sx_reports as SX  # noqa: E402
import tasi_fetch  # noqa: E402
import run_data  # noqa: E402
import cal_store  # noqa: E402


def test_detailed_daily_and_summary_parse():
    r = SX.parse(F.pages())
    assert r["market_date"] == "2026-12-07"
    assert r["tasi"] == {"close": 10219.94, "change_pts": 29.91, "change_pct": pytest.approx(0.0029)}
    assert r["value_traded_sar"] == 3222186741.43
    assert [g[0] for g in r["gainers"]][:3] == ["3091", "2110", "2080"]
    assert r["gainers"][0][3] == pytest.approx(0.0842)
    assert len(r["losers"]) == 5 and all(x[3] < 0 for x in r["losers"])
    assert r["losers"][0][0] == "4013"
    assert r["volume_leaders"][0][0] == "2380" and r["value_leaders"][0][0] == "1120"
    assert len(r["sectors"]) == 22 and r["nomu"]["close"] == 21279.68
    assert r["missing"] == [] and all(c["ok"] for c in r["checks"])


def test_losers_need_the_tab_click():
    r = SX.parse(F.pages(losers_tab=False))
    assert r["losers"] is None and "losers" in r["missing"]


def test_tile_mismatch_fails_e1():
    r = SX.parse(F.pages(tile_close="10,220.94"))
    assert any(not c["ok"] for c in r["checks"])


def test_dd_text_missing_is_reported_not_guessed():
    r = SX.parse(F.pages(dd_text=False))
    assert "tasi" in r["missing"] and "value_traded_sar" in r["missing"]
    assert r["tasi"] == {}


def _write(tmp, obj, name):
    p = tmp / name
    p.write_text(json.dumps(obj), encoding="utf-8")
    return p


def test_tasi_fetch_lists_date_and_value_change(tmp_path):
    store = tmp_path / "store"
    prev = store / "tadawul" / "2026-12-06"
    prev.mkdir(parents=True)
    (prev / "sx.json").write_text(json.dumps({"market_date": "2026-12-06", "value_traded_sar": 1802056457.25}))
    out = tmp_path / "t.json"
    rc = tasi_fetch.main(["--out", str(out), "--store", str(store), "--expect-date", "2026-12-07",
                          "--from-pages", str(_write(tmp_path, F.pages(), "p.json"))])
    r = json.load(open(out))
    assert rc == 0, r["missing"]
    assert r["tasi"] == {"level": 10219.94, "change_pts": 29.91, "change_pct": 0.29}
    assert [g[2] for g in r["gainers"][:3]] == [8.42, 6.93, 5.41] and len(r["losers"]) == 5
    assert r["value_traded_change_pct"] == 78.8          # 3,222.2 mn vs 1,802.1 mn, the practice figure
    assert (store / "tadawul" / "2026-12-07" / "pages.json").exists()


def test_tasi_fetch_wrong_market_date_exit_2(tmp_path):
    out = tmp_path / "t.json"
    rc = tasi_fetch.main(["--out", str(out), "--expect-date", "2026-12-08",
                          "--from-pages", str(_write(tmp_path, F.pages(), "p.json"))])
    assert rc == 2
    assert any(c["check"].startswith("E1 market date") and not c["ok"] for c in json.load(open(out))["checks"])


def test_tasi_fetch_unreachable_exit_1(tmp_path):
    rc = tasi_fetch.main(["--out", str(tmp_path / "t.json"),
                          "--from-pages", str(_write(tmp_path, {"errors": ["dd: blocked"]}, "p.json"))])
    assert rc == 1


def test_archive_keeps_every_capture(tmp_path):
    sx = SX.parse(F.pages())
    SX.archive(str(tmp_path), sx, {"a": 1})
    SX.archive(str(tmp_path), sx, {"a": 2})
    files = os.listdir(tmp_path / "tadawul" / "2026-12-07")
    assert len([f for f in files if f.startswith("pages")]) == 2


LABELS = {"intl": ["MSCI (World)", "MSCI (EM)"], "reg": ["Saudi (TASI)", "Dubai (DFM)"],
          "comm": ["WTI (USD/bbl)"], "rates": ["KSA SAIBOR 3M"]}


def test_run_data_sources_and_tk():
    sx = SX.parse(F.pages())
    bb = {"intl": [["MSCI (World)", 1.0, 0.01, 18.0, 0.1], ["MSCI (EM)", 2.0, 0.02, 12.0, 0.2]],
          "reg": [["Saudi (TASI)", 10219.94, 0.0029, 15.1, -0.05], ["Dubai (DFM) X", 1, 1, 1, 1]],
          "comm": [["WTI (USD/bbl)", 60.1, 0.01, 0.02, 0.03]], "rates": [["KSA SAIBOR 3M", 5.1, 1, 2, 3]],
          "sector_pe": {}}
    d = run_data.build("2026-12-08", sx, {"value_traded_sar": 1802056457.25}, bb, [], None, LABELS)
    assert d["cards"]["TASI"]["ytd"] == -0.05 and d["cards"]["TASI"]["vt"] == pytest.approx(3.2222, abs=1e-4)
    assert d["index"]["TASI"]["vt_dod"] == pytest.approx(0.788, abs=1e-3)
    assert d["index"]["TASI"]["mtd"] is None and d["cards"]["NOMU"]["vt"] is None
    assert d["slide3"]["top_co"][0]["code"] == "3091"
    assert d["slide3"]["val_co"][0]["v"][3] == pytest.approx(576.6)
    assert d["slide3"]["reg"][1]["v"] == [None] * 4            # label mismatch -> TK row
    assert any("Dubai (DFM) X" in x for x in d["tk"])
    assert d["slide3"]["top_sec"][0]["label"] == "Software & Services"


def test_run_data_check(tmp_path):
    p = _write(tmp_path, {"date": "2026-12-08", "cards": {}, "index": {}, "slide3": {}}, "rd.json")
    assert run_data.check(str(p), "2026-12-08") is None
    assert "not 2026-12-09" in run_data.check(str(p), "2026-12-09")


ROWS = {"blank": "-", "events": [{"date": "2026-12-08", "company_en": "Saudi Aramco", "event_en": "Dividend distribution",
                                   "company_ar": "أرامكو السعودية", "event_ar": "توزيع أرباح"}],
        "economic": [{"date": "2026-12-08", "event_en": "US API Weekly Report on Crude Oil Inventories",
                      "prior": None, "estimate": None, "event_ar": "تقرير معهد البترول الأمريكي (API) الأسبوعي عن مخزونات النفط الخام"},
                     {"date": "2026-12-08", "event_en": "US 10-Year Note Auction", "prior": "5.020%", "estimate": None,
                      "event_ar": "TK"}]}


def test_cal_store_round_trip_and_prev_pairs(tmp_path):
    cal_store.save(str(tmp_path), "2026-12-08", ROWS)
    assert cal_store.main(["check", "--store", str(tmp_path), "--edition", "2026-12-08"]) == 0
    assert cal_store.main(["check", "--store", str(tmp_path), "--edition", "2026-12-09"]) == 1
    ev, ec, ev_ar, ec_ar = cal_store.deck_rows(cal_store.load_rows(str(tmp_path), "2026-12-08"))
    assert ec[0][2] == "-" and ec[1][2] == "5.020%" and ec_ar[1] == ""     # TK Arabic -> placeholder path
    pairs, blank = cal_store.prev_pairs(str(tmp_path), "2026-12-09")
    assert "US API Weekly Report on Crude Oil Inventories" in pairs and "US 10-Year Note Auction" not in pairs
    assert cal_store.prev_pairs(str(tmp_path), "2026-12-08")[0] == {}       # only earlier editions


def test_cal_store_refuses_bad_rows(tmp_path):
    with pytest.raises(ValueError):
        cal_store.save(str(tmp_path), "2026-12-08", {"events": [{"date": "8 Dec"}], "economic": []})


@pytest.mark.parametrize("lang", ["en", "ar"])
def test_deck_builds_with_no_team_file(tmp_path, lang, monkeypatch):
    """build_dmw --rundata --cal-store: slides 1-3, TK where nothing is sourced, no team file."""
    import build_dmw as B
    sx = SX.parse(F.pages())
    d = run_data.build("2026-12-08", sx, {"value_traded_sar": 1802056457.25}, None, ["no Bloomberg"],
                       str(REPO / "data" / "Mapping.xlsx"))
    rd = _write(tmp_path, d, "rd.json")
    cal_store.save(str(tmp_path / "store"), "2026-12-08", ROWS)
    out = tmp_path / f"deck_{lang}.pptx"
    opened = []
    real = B.openpyxl.load_workbook
    monkeypatch.setattr(B.openpyxl, "load_workbook", lambda p, *a, **k: (opened.append(str(p)), real(p, *a, **k))[1])
    monkeypatch.setattr(sys, "argv", ["build_dmw.py", "--lang", lang, "--date", "2026-12-08", "--rundata", str(rd),
                                      "--cal-store", str(tmp_path / "store"), "--out", str(out)])
    B.main(default_lang=lang)
    assert out.exists()
    assert all(os.path.basename(p) == "Mapping.xlsx" for p in opened), opened
    from pptx import Presentation
    s1 = Presentation(str(out)).slides[0]
    cards = next(s for s in s1.shapes if s.name == "s1.cards").table
    text = " ".join(c.text for r in cards.rows for c in r.cells)
    assert "10,219.94" in text and "TK" in text           # TASI close in; Nomu value traded TK
    assert any(s.name == "s1.chart1.tk" for s in s1.shapes)
