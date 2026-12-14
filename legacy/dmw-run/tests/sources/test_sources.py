import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "scripts"))
import newsletter_lede  # noqa: E402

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


# tasi_fetch.py was rewritten on 8 Dec 2026 over sx_reports.py; its tests are in tests/run_data.


