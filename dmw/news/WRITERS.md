# News writers: procedure (Saad, 10 Dec 2026 11:12 PM PKT, on his 8 Dec marks)

For every candidate with status "in" in dmw/news/<edition>/candidates.csv that is not yet in items.csv.
Saad's 8 Dec marks this procedure fixes: a full Economic candidate list (not just two), every left-out item
still listed with its reason, Corporate bullets as long as the finals (median 59 words), every draft checked
against the history, and a backtest.

1. Read the full item on its source page (the filing or article, not the list line). Save it with save_extract.py.
2. Triage in TREE C order: paid press release first (C1.16, out whatever it announces, even a name change,
   rating, sukuk or capital item), then C6, C7, C4, C1 exceptions, C1 out list, C3, C2, C5, type not listed.
   First match decides.
   Repeat test B5: `python3 dmw/past-editions/past_items.py` as its usage says.
3. For an item that runs: section (C5), D2 group 1-6 (Corporate) or C5 topic 1-5 (Economic), and value in SAR
   as the source prints it (USD x 3.75 for ranking only, never printed).
4. Pick the nearest history type: `python3 dmw/news/writers.py types`, then read 4 finals of it:
   `python3 dmw/news/writers.py examples <type_code>`. Copy their structure: opening, order of facts, closing
   impact sentence, source tag. Never invent a frame (lesson, 10 Dec).
5. Write EN, then AR as its twin:
   - EN opens with the Long Name - English from dmw/data/companies.csv and its Bloomberg ticker in brackets.
   - Every figure exactly as the source prints it, house format only (SAR first, mn or bn, one decimal; B4).
   - Length: as the finals of that type (Corporate 5th-95th percentile 36-93 words, median 59). No padding:
     use the source's own facts (counterparty, scope, duration, financial impact, timing).
   - Ends with the source tag: EN "(Tadawul)", AR "(تداول)"; Argaam "(أرقام)"; Zawya "(زاوية)"; Arab News "(عرب نيوز)".
   - AR: company names from the Arabic source page or companies.csv Long Name - Arabic; same figures (K2).
   - No em dashes.
6. Add the row to dmw/news/<edition>/items.csv (columns in dmw/news/writers.py). Left-out items get a row too,
   with triage "left out" and the TREE reason; no text needed. Paid press releases (Argaam "Ads - PR") are left
   out, reason "paid press release" (C1.16). Add rows in source page order, top first: rank.py uses that order
   when no publish time is shown (D1.3).
7. `python3 dmw/news/writers.py check <edition>`. Fix every failing row and check again. A row that still fails
   after one rewrite keeps its text and goes on final-check.txt with the problem.
8. `python3 dmw/news/rank.py <edition> <market date>` (order and room; writes picks.csv).
