#!/usr/bin/env python3
"""The Global bullet's Reuters lede from Reuters' own newsletters in Saad's Gmail, the PRIMARY
source (Saad, 3 Dec 2026: he signed up for "Trading Day" and "Morning Bid"; Reuters-credited
copies on other sites are the backup). The stage reads the emails with the Gmail connector and
saves each body as plain text; this script picks the lede passage deterministically so the
lift is word for word, and writes the input check_lede.py takes.

  python newsletter_lede.py --mail "<RUN>/news/mail_tradingday.txt" --kind us \
      --meta '{"from": "tradingday@thomsonreuters.com", "date": "...", "id": "<gmail id>"}' \
      --out "<RUN>/news/lede_us.src.json"

--kind us: the first paragraph that opens on the U.S. close ("Wall Street ...", "U.S. stocks ...",
"Stocks on Wall Street ...", "The S&P 500 ...", "The Dow ..."). --kind asia: the first paragraph
whose first sentence is about Asian shares (Asia/Asian/Nikkei/Hang Seng/Chinese stocks).
Output {"source": <paragraph>, "site": "Reuters <newsletter> newsletter (Gmail)", "url":
"gmail:<id>", "time": <date>, "sender": ...}. The stage adds "clause" and runs check_lede.py.
Exit 0 found, 2 no matching paragraph, 3 the sender is not a Reuters newsletter address.
"""
import argparse, json, re, sys

SENDERS = {"tradingday@thomsonreuters.com": "Trading Day", "morningbid@thomsonreuters.com": "Morning Bid"}
US = re.compile(r"^(Wall Street|U\.S\. stocks|US stocks|Stocks on Wall Street|The S&P 500|The Dow|"
                r"The Nasdaq|U\.S\. equities|Wall Street's)", re.I)
ASIA = re.compile(r"\b(Asia|Asian|Nikkei|Hang Seng|Chinese stocks|China stocks|Japanese stocks|"
                  r"Japan's Nikkei|MSCI's broadest index of Asia)", re.I)


def paragraphs(text):
    text = text.replace("\r\n", "\n")
    paras = [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n\s*\n", text)]
    return [p for p in paras if len(p.split()) >= 8]


def first_sentence(p):
    return re.split(r"(?<=[.!?])\s+(?=[A-Z])", p, maxsplit=1)[0]


def pick(text, kind):
    for p in paragraphs(text):
        if kind == "us" and US.search(p):
            return p
        if kind == "asia" and ASIA.search(first_sentence(p)):
            return p
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mail", required=True)
    ap.add_argument("--kind", choices=("us", "asia"), required=True)
    ap.add_argument("--meta", default="{}")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    meta = json.loads(a.meta)
    sender = (meta.get("from") or "").lower()
    m = re.search(r"[\w.+-]+@[\w.-]+", sender)
    sender = m.group(0) if m else sender
    if sender not in SENDERS:
        print(f"NOT A REUTERS NEWSLETTER: {sender or '(no sender)'}; only {', '.join(SENDERS)}", file=sys.stderr)
        return 3
    p = pick(open(a.mail, encoding="utf-8").read(), a.kind)
    if not p:
        print(f"NO {a.kind.upper()} LEDE in the {SENDERS[sender]} email", file=sys.stderr)
        return 2
    out = {"source": p, "site": f"Reuters {SENDERS[sender]} newsletter (Gmail)",
           "url": f"gmail:{meta.get('id', '')}", "time": meta.get("date"), "sender": sender}
    json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
