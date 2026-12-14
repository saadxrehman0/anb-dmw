"""Page captures shaped like the office-PC capture of 8 Dec 2026 (market date 2026/12/07).

Layout proven that day by build_practice.py: Detailed Daily tables 3-4 hold the volume and value
leaders as [name, close, %], table 5 every company as [code, name, ..., close, %, volume, value];
the summary's gainer and loser tables hold [code, name, close, change, %]; the heatmap text reads
'<name> <level> <pct>%'. TASI, value traded and the four leaders/movers are the real 7 Dec figures
from the run log. The Detailed Daily's own TASI and Value Traded text wording is ASSUMED (not
captured): the first live run confirms it, and sx_reports.py reports it under "missing" if not.
"""
SECTORS = [("Energy", 4860.11, -0.31), ("Materials", 5402.50, 0.62), ("Capital Goods", 13120.42, 0.88),
           ("Commercial & Professional Svc", 3998.07, -0.12), ("Transportation", 5320.40, 0.21),
           ("Consumer Durables & Apparel", 4810.66, -0.45), ("Consumer Services", 4300.25, 0.15),
           ("Media and Entertainment", 21011.90, -1.02), ("Consumer Discretionary Distribution & Retail", 7300.33, 0.40),
           ("Consumer Staples Distribution & Retail", 8900.10, 0.05), ("Food & Beverages", 5100.64, 0.71),
           ("Health Care Equipment & Svc", 11050.21, -0.66), ("Pharma, Biotech & Life Science", 4810.02, 1.12),
           ("Banks", 12100.55, 0.33), ("Financial Services", 6620.48, -0.20), ("Insurance", 9300.71, 0.58),
           ("Telecommunication Services", 8200.12, 0.09), ("Utilities", 9900.84, -0.77), ("REITs", 3120.06, -0.02),
           ("Real Estate Mgmt & Dev't", 3400.29, 0.47), ("Software & Services", 70120.15, 2.10),
           ("Household & Personal Products Index", 5100.38, -0.95)]
COS = [  # code, name, close, pct, volume, value
    ("3091", "AL JOUF CEMENT", 11.20, 8.42, 9_100_000, 99_500_000.0),
    ("2110", "SAUDI CABLE", 152.40, 6.93, 1_200_000, 180_400_000.0),
    ("2080", "GAS", 26.65, 5.41, 800_000, 21_200_000.0),
    ("4013", "SULAIMAN ALHABIB", 270.00, -3.10, 400_000, 108_000_000.0),
    ("1120", "ALRAJHI", 96.10, 0.52, 6_000_000, 576_600_000.0),
    ("2222", "SAUDI ARAMCO", 24.86, -0.40, 22_000_000, 546_900_000.0),
    ("1150", "ALINMA", 25.80, 0.78, 12_000_000, 309_600_000.0),
    ("2010", "SABIC", 60.20, 1.18, 3_000_000, 180_600_000.0),
    ("7010", "STC", 41.50, -0.24, 4_500_000, 186_750_000.0),
    ("4030", "BAHRI", 28.05, -2.95, 2_600_000, 72_930_000.0),
    ("2380", "PETRO RABIGH", 7.12, -2.60, 30_000_000, 213_600_000.0),
    ("1211", "MAADEN", 55.30, -2.40, 2_200_000, 121_660_000.0),
    ("4220", "EMAAR EC", 12.40, -2.20, 3_100_000, 38_440_000.0),
]


def _co_rows():
    return [[c, n, "x", "x", "x", f"{cl:,.2f}", f"{p:.2f}", f"{v:,}", f"{val:,.2f}"] for c, n, cl, p, v, val in COS]


def pages(dd_date="2026/12/07", tile_close="10,219.94", dd_text=True, losers_tab=True):
    by = {c[0]: c for c in COS}
    vol = sorted(COS, key=lambda c: -c[4])[:5]
    val = sorted(COS, key=lambda c: -c[5])[:5]
    gain = [by[c] for c in ("3091", "2110", "2080", "1211", "1150")]
    gain = sorted([g for g in COS if g[3] > 0], key=lambda c: -c[3])[:5]
    lose = sorted([g for g in COS if g[3] < 0], key=lambda c: c[3])[:5]
    mv = lambda rows: [["Symbol", "Company", "Last", "Change", "Change %"]] + \
        [[c, n, f"{cl:.2f}", f"{cl * p / 100:.2f}", f"{p:.2f}%"] for c, n, cl, p, _, _ in rows]
    heat = " ".join(f"{n} {lvl:,.2f} {p:.2f}%" for n, lvl, p in SECTORS)
    sum_text = (f"Market Summary TASI {tile_close} 29.91 (0.29%) NomuC 21,279.68 105.21 (0.50%) "
                f"Today's Indices Heatmap -10% +10% Tadawul All Share Index (TASI) {tile_close} 0.29% "
                f"MSCI Tadawul 30 Index 1,402.11 0.31% {heat} TASI50 Index 1,000.00 0.10% "
                "Frequently Asked Questions")
    dd = {"text": (f"Detailed Daily Report Market Date {dd_date} " +
                   ("Tadawul All Share Index (TASI) 10,219.94 29.91 0.29% Value Traded (SAR) 3,222,186,741.43 "
                    if dd_text else "")),
          "tables": [[["a", "b"]], [["x"]], [["y"]],
                     [["Company", "Close", "%"]] + [[n, f"{cl:.2f}", f"{p:.2f}"] for _, n, cl, p, _, _ in vol],
                     [["Company", "Close", "%"]] + [[n, f"{cl:.2f}", f"{p:.2f}"] for _, n, cl, p, _, _ in val],
                     [["Code", "Company", "a", "b", "c", "Close", "%", "Volume", "Value"]] + _co_rows()]}
    se = {"text": sum_text, "tables": [[["x"]], mv(gain)],
          "tables_after_losers": [[["x"]], mv(gain), mv(lose)] if losers_tab else [[["x"]], mv(gain)],
          "loser_tab": "Top Losers" if losers_tab else None}
    return {"read_at": "2026-12-08 09:10", "errors": [], "dd": dd, "sum_en": se, "dfi": {"text": "", "tables": []}}
