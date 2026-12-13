DMW run, edition {edition}, market date {market}. Stage: read Tadawul (dashboard button "Tadawul Data", or the first part of the 7:15 read; must end by {until} PKT).
Repo: the current folder. Rules: dmw/decision-tree/TREE.md (A2, B4, E1, L, R3) and dmw/data/SOURCES.csv.

Read each page yourself with Claude in Chrome, one page at a time, and save what you read with
dmw/readers/save_extract.py (values exactly as printed; --machine Mac). Never type a value into a CSV or deck.
Save each extract under the SAME file name and JSON shape as the 10 Dec example in dmw/audit/data/2026-12-10/
(and 2026-12-09/ for the global files). Open the example first and copy its shape.

1. Tadawul Detailed Daily EN and AR, Detailed Daily SME (Nomu), Indices Performance (one load per sector, EN names
   and AR names), full close list -> detailed-daily-extract.json, detailed-daily-ar-extract.json,
   nomu-detailed-daily-sme.txt, indices-performance-extract.json, indices-performance-ar-names.json,
   detailed-daily-close-extract.csv with THREE columns Code,Close,Market Cap (every company in the Detailed Daily
   list, Market Cap as printed; D2 ranks Corporate news by value / market cap). The 10 Dec example has only two
   columns: add the third.
   Also open Daily Financial Indicators EN (Reports-v2/DailyFinancialIndicators_en.html) and save only its report date
   -> daily-financial-indicators-extract.json {"source": "<url, time read>", "date": "YYYY/MM/DD"} (TREE E1 market
   date check: both reports must carry the market date).
   Also open the market summary page (main-market-watch/marketsummary?locale=en) and save only the TASI tile's close
   -> market-summary-extract.json {"source": "<url, time read>", "tasi_close": "<as printed>"} (TREE E1.3: a
   cross-check of the Detailed Daily close, nothing else is taken from that page).
2. Company list (K7): python3 dmw/data/update_companies.py with the Key Constituents read, as its usage says.

A missing part stays TK (leave its extract out) and gets a line in {work}/log.txt starting "MISSING".
Stop at {until} whatever is left. Do not build decks; the run does that.
Finish with one line: what was saved, what is missing.
A page that will not open: try again each minute, 3 tries in all; still failing, skip that source and print
one line "ALERT <source> would not open, skipped" (TREE R3.3).
