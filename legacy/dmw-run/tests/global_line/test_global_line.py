"""House pattern for the Global index sentences (Saad, 6 Dec 2026).  python3 -m pytest tests/global_line -q"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../scripts"))
from global_line import line  # noqa: E402


def test_us_all_down_6_dec_2026():
    r = line("us", [("Dow Jones", -0.77), ("S&P 500", -1.47), ("Nasdaq", -2.37)])
    assert r["en"] == ("The Nasdaq declined 2.4%, followed by the S&P 500 and Dow Jones, "
                       "which fell 1.5% and 0.8%, respectively.")
    assert r["direction"] == "down"
    assert "تلاه مؤشرا ستاندرد آند بورز 500 وداو جونز" in r["ar"] and "على التوالي" in r["ar"]


def test_asia_all_down_6_dec_2026():
    r = line("asia", [("Hang Seng", -1.2), ("Nikkei 225", -2.7), ("CSI 300", -1.3)])
    assert r["en"] == ("The Nikkei 225 fell 2.7%, followed by the CSI 300 and Hang Seng, "
                       "which declined 1.3% and 1.2%, respectively.")


def test_never_the_list_pattern():
    r = line("us", [("Nasdaq", 1.2), ("S&P 500", 0.6), ("Dow Jones", 0.3)])
    assert ", followed by the " in r["en"] and not r["en"].startswith("The Nasdaq, S&P 500 and")
    assert r["en"].startswith("The Nasdaq rose 1.2%")


def test_tie_uses_each():
    r = line("asia", [("Nikkei 225", -0.5), ("CSI 300", -0.1), ("Hang Seng", -0.08)])
    assert r["en"].endswith("which declined 0.1%, each.")


def test_mixed_larger_group_first():
    r = line("us", [("Nasdaq", 1.1), ("S&P 500", 0.4), ("Dow Jones", -0.1)])
    assert r["en"] == "The Nasdaq and S&P 500 rose 1.1% and 0.4%, respectively, while the Dow Jones fell 0.1%."
    assert r["direction"] == "mixed"


def test_us_flat_index_dropped_mostly_up():
    r = line("us", [("Dow Jones", 1.0), ("S&P 500", 0.3), ("Nasdaq", 0.02)])
    assert r["en"] == "The Dow Jones and S&P 500 rose 1.0% and 0.3%, respectively."
    assert r["direction"] == "mostly_up"


def test_asia_flat_index_stops():
    import pytest
    with pytest.raises(ValueError):
        line("asia", [("Nikkei 225", 0.5), ("CSI 300", 0.02), ("Hang Seng", 0.3)])


GOOD = ("U.S. stocks dropped on Friday on a report that Nvidia was delaying its quarterly filing, while data "
        "showing that the U.S. economy unexpectedly shed jobs in November sent Treasury yields lower. "
        "The Nasdaq declined 2.4%, followed by the S&P 500 and Dow Jones, which fell 1.5% and 0.8%, respectively. "
        "Asian stocks fell on Friday. The Nikkei 225 fell 2.7%, followed by the CSI 300 and Hang Seng, "
        "which declined 1.3% and 1.2%, respectively. (Reuters)")


def test_check_bullet_clean():
    from global_line import check_bullet
    assert check_bullet(GOOD) == []


def test_check_bullet_wall_street_opener_flags():
    from global_line import check_bullet
    bad = GOOD.replace("U.S. stocks dropped on Friday on a report that Nvidia",
                       "Nvidia led Wall Street to end sharply lower on Friday after a report that the AI heavyweight", 1)
    assert any("U.S. stocks" in p for p in check_bullet(bad))


def test_check_bullet_list_form_flags():
    from global_line import check_bullet
    bad = GOOD.replace("The Nasdaq declined 2.4%, followed by the S&P 500 and Dow Jones, which fell 1.5% and 0.8%, respectively.",
                       "The Nasdaq, S&P 500 and Dow Jones fell 2.4%, 1.5% and 0.8%, respectively.")
    assert any("list form" in p for p in check_bullet(bad))
