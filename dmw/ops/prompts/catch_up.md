DMW run, edition {edition}, market date {market}. Stage: catch up missed day {day} (must end by {until} PKT).
Repo: the current folder. Rules: dmw/decision-tree/TREE.md (A1 catch-up, E1, R3) and dmw/data/SOURCES.csv.

No run happened for market day {day}, so the market CSVs have no row for it. Read that day's figures from
Tadawul's own history, with Claude in Chrome only (TREE R3), and save them. Never estimate, round or carry a
figure forward; a figure the site does not show stays out.

1. For TASI, Nomu (NomuC, the parallel market index) and each of the 22 sector indices, open the index's page on
   https://www.saudiexchange.sa (Our Markets > Main Market Watch > Indices Performance; pick the index, then its
   historical data / performance table) and find the row dated {day}. Read as printed: open, high, low, close,
   volume traded, value traded (SAR), number of trades, the day's change in points if the row prints it, and the close
   on the row before it (the previous session). Without the change or that previous close the row is refused.
2. Write dmw/extracts/{day}/catch-up.csv with this header and one row per index you could read:
   name,open,high,low,close,volume,value,trades,change,prev_close,source
   name is exactly one of: TASI, Nomu, Energy, Materials, Capital Goods, Commercial and Prof Svc, Transportation,
   Consumer Durables and Apparel, Consumer Services, Media and Entertainment, Cons Disc Dist and Retail,
   Cons Staples Dist and Retail, Food and Beverages, Household and Personal Products, Health Care Equip and Svc,
   Pharma Biotech and Life Sci, Banks, Financial Services, Insurance, Software and Services, Telecom Services,
   Utilities, REITs, Real Estate Mgmt and Dev. source = the page address. Leave change blank if not printed.
   Quote any figure that has a comma.
3. Company closes for {day}: if Tadawul's Market Reports page offers the Detailed Daily report dated {day}, save
   every Main Market company's close as dmw/extracts/{day}/detailed-daily-close-extract.csv (header Code,Close).
   If only the latest report is offered, skip this and print "ALERT no dated Detailed Daily for {day}: company %
   changes TK on the next edition".
4. Do not run any other script; the run checks and appends the rows itself (dmw/build/catch_up.py).

A page that will not open: try again each minute, 3 tries in all; still failing, leave that index out and print
one line "ALERT <index> history would not open, skipped" (TREE R3.3).
Stop at {until} whatever is left. Finish with one line: how many of the 24 indices were saved for {day}.
