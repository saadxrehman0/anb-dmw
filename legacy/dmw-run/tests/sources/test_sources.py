import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "scripts"))
import newsletter_lede, tasi_fetch  # noqa: E402

MAIL = """Trading Day: Tech wobble

By Jamie McGeever

Some intro line that is a header only.

Wall Street ended lower on Friday as investors weighed a hotter-than-expected jobs report and rising Treasury yields, while chip stocks slipped.

In Asia, Japan's Nikkei rose 0.5% as exporters gained on a weaker yen and investors looked ahead to the BOJ meeting.
"""


def test_newsletter_us_and_asia_ledes(tmp_path):
    f = tmp_path / "m.txt"; f.write_text(MAIL, encoding="utf-8")
    meta = json.dumps({"from": "Reuters <tradingday@thomsonreuters.com>", "date": "Sat, 5 Dec 2026", "id": "abc"})
    assert newsletter_lede.main(["--mail", str(f), "--kind", "us", "--meta", meta, "--out", str(tmp_path / "us.json")]) == 0
    us = json.load(open(tmp_path / "us.json"))
    assert us["source"].startswith("Wall Street ended lower on Friday") and us["url"] == "gmail:abc"
    assert newsletter_lede.main(["--mail", str(f), "--kind", "asia", "--meta", meta, "--out", str(tmp_path / "a.json")]) == 0
    assert json.load(open(tmp_path / "a.json"))["source"].startswith("In Asia, Japan's Nikkei")


def test_newsletter_refuses_other_senders_and_says_when_nothing_matches(tmp_path):
    f = tmp_path / "m.txt"; f.write_text("Nothing about markets here at all, just a long enough line of text.", encoding="utf-8")
    other = json.dumps({"from": "news@apnews.com"})
    assert newsletter_lede.main(["--mail", str(f), "--kind", "us", "--meta", other, "--out", str(tmp_path / "x.json")]) == 3
    ok = json.dumps({"from": "tradingday@thomsonreuters.com"})
    assert newsletter_lede.main(["--mail", str(f), "--kind", "us", "--meta", ok, "--out", str(tmp_path / "x.json")]) == 2


def test_tasi_parse_from_a_dump(tmp_path):
    dump = {"pages": {
        "summary": {"text": "Market Summary TASI 10,812.34 -45.67 (-0.42%) Volume 210,000,000",
                    "tables": [{"head": "Top Gainers", "rows": [["Company", "Last", "Change %"],
                                                                ["Saudi Cable", "88.10", "9.95"],
                                                                ["Watani Steel", "3.12", "6.12"]]},
                               {"head": "Top Losers", "rows": [["Company", "Last", "Change %"],
                                                               ["Example Co", "21.00", "-5.10"]]}]},
        "indices": {"text": "TASI Key Parameters Value Traded (SAR) 5,432,100,000", "tables": []}}}
    p = tmp_path / "d.json"; p.write_text(json.dumps(dump))
    out = tmp_path / "o.json"
    assert tasi_fetch.main(["--out", str(out), "--from-dump", str(p)]) == 0
    r = json.load(open(out))
    assert r["tasi"] == {"level": 10812.34, "change_pts": -45.67, "change_pct": -0.42}
    assert r["gainers"][0] == ["Saudi Cable", 88.1, 9.95] and r["losers"][0][2] == -5.1
    assert r["value_traded_sar"] == 5432100000 and r["missing"] == []


def test_tasi_missing_figures_exit_2(tmp_path):
    p = tmp_path / "d.json"; p.write_text(json.dumps({"pages": {"summary": {"text": "loading", "tables": []}}}))
    assert tasi_fetch.main(["--out", str(tmp_path / "o.json"), "--from-dump", str(p)]) == 2
