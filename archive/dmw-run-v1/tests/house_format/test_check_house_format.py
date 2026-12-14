"""House format (Saad, 6 Dec 2026): the 6 Dec Global bullet as sent, and as it should read."""
import os, sys
from datetime import date
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "scripts"))
import check_house_format as H  # noqa: E402

SUN = date(2026, 12, 6)
SENT = ("Nvidia led Wall Street to end sharply lower on Friday after a report that the AI heavyweight was "
        "delaying its quarterly filing, while a weak November jobs report eased investors' concerns about "
        "potential future interest rate hikes. The Nasdaq, S&P 500 and Dow Jones fell 2.4%, 1.5% and 0.8%, "
        "respectively. Asian stocks fell on Friday. The Nikkei 225, CSI 300 and Hang Seng declined 2.7%, "
        "1.3% and 1.2%, respectively. (Reuters)")
GOOD = ("U.S. stocks dropped on Friday following a report that Nvidia was delaying its quarterly filing, while "
        "data showed the U.S. economy unexpectedly shed jobs in November, sending Treasury yields lower. The "
        "Nasdaq declined 2.4%, followed by the S&P 500 and Dow Jones, which fell 1.5% and 0.8%, respectively. "
        "Asian stocks closed lower on Friday. The Nikkei 225 fell 2.7%, followed by the CSI 300 and Hang Seng, "
        "which declined 1.3% and 1.2%, respectively. (Reuters)")
AR_BAD = "وانخفضت مؤشرات ناسداك وستاندرد آند بورز 500 وداو جونز بنسبة 2.4% و1.5% و0.8% على التوالي. (رويترز)"
AR_GOOD = ("وانخفض مؤشر ناسداك بنسبة 2.4%، تلاه مؤشرا ستاندرد آند بورز 500 وداو جونز، اللذان تراجعا بنسبة 1.5% و0.8% "
           "على التوالي. وانخفض مؤشر نيكي 225 بنسبة 2.7%، تلاه مؤشرا CSI 300 وهانغ سنغ، اللذان تراجعا بنسبة 1.3% "
           "و1.2% على التوالي. (رويترز)")


def test_the_6_dec_bullet_as_sent_is_flagged():
    f = " | ".join(H.check_global(SENT, AR_BAD, SUN))
    assert "opens 'U.S. stocks" in f and f.count("list") >= 3


def test_the_house_bullet_passes():
    assert H.check_global(GOOD, AR_GOOD, SUN) == []


def test_order_mixed_and_day_rules():
    worse = GOOD.replace("The Nasdaq declined 2.4%", "The Nasdaq declined 0.4%")
    assert any("largest move first" in x for x in H.check_global(worse, None, SUN))
    tue = date(2026, 12, 8)
    assert any("morning" in x for x in H.check_global(GOOD, None, tue))
    mixed = GOOD.replace("U.S. stocks dropped", "U.S. stocks closed mixed").replace(
        "The Nasdaq declined 2.4%, followed by the S&P 500 and Dow Jones, which fell 1.5% and 0.8%, respectively.",
        "The Nasdaq and S&P 500 rose 1.1% and 0.4%, respectively, while the Dow Jones fell 0.1%.")
    assert H.check_global(mixed, None, SUN) == []
    assert any("0.0%" in x for x in H.check_global(GOOD.replace("0.8%", "0.0%"), None, SUN))


TASI_OK = ("TASI closed 0.1% higher (15.2 points) to close at 10,223.76. Trading value decreased by 9.1% compared "
           "with the previous session. The Utilities sector was the top gainer, rising 1.7%. Among the top "
           "gainers, Tanmiah Food Co. (TANMIAH AB) increased 10.0%, followed by Arabian Company for Agricultural "
           "and Industrial Investment (ENTAJ AB) and Amana Cooperative Insurance Co. (AMANA AB), which closed "
           "higher by 9.0% and 4.6%, respectively. (Tadawul)")


def test_tasi_frame():
    assert H.check_tasi(TASI_OK) == []
    assert any("'+'" in x for x in H.check_tasi(TASI_OK.replace("(15.2 points)", "(+15.2 points)")))
    assert any("TK" in x for x in H.check_tasi("TASI closed TK. (Tadawul)"))


def test_core_style_items():
    assert H.check_item("Corporate", 1, "Arab Sea Information System Co. (ARABSEA AB) signed a contract at a value "
                        "of SAR 13.8 mn (including VAT). (Tadawul)") == []
    bad = H.check_item("Corporate", 1, "X Co. (X AB) won a 13.8 million SAR deal, up 5 percent")
    assert len(bad) >= 3
