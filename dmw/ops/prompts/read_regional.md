DMW run, edition {edition}, market date {market}. Stage: Regional Markets button (must end by {until} PKT).
Repo: the current folder. Rules: dmw/decision-tree/TREE.md (A2, R3) and dmw/data/SOURCES.csv.

Read each page yourself with Claude in Chrome, one page at a time, and save what you read with
dmw/readers/save_extract.py (values exactly as printed; --machine Mac). Never type a value into a CSV or deck.
Copy the JSON shape of dmw/extracts/2026-12-10/sites-extract.json.

Regional closes per SOURCES.csv: Oman MSM (msx.om home page, MSX 30 with the CLOSED stamp), Bahrain BHBX
(bahrainbourse.com home page, BHB Indices panel; wait about 6 s for it to load), Morocco MASI (Investing.com World
Indices page), and Lebanon BSX when the team's Bloomberg file has no close for it
(tradingeconomics.com/lebanon/stock-market, the Blom row: price, its date, and "Previous"; symbol "Trading Economics BLOM";
only a row dated the last session, never the Forecast) -> dmw/extracts/{market}/sites-extract.json {"rows": {COL: {symbol, close, prev, date}}}.
Yahoo rows (DFM, ADX, KSE, QE, EGX) are pulled by run.py --live; skip them.

A missing row stays TK (leave it out) and gets a line in {work}/log.txt starting "MISSING". Do not report a site as
blocked unless the same tab still fails after one reload.
