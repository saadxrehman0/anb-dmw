# DMW rulebook

This file is the rulebook for the ANB Capital Daily Market Watch run. On each run day an
automated run builds the Daily Market Watch, a PowerPoint report on the Saudi market in
English (EN) and Arabic (AR), puts copies on Saad's Desktop for review, and delivers the final
decks, PDFs and a sales email doc. The run follows the branches below exactly and does nothing
else. Each branch is a short list of IF / ELSE IF / ELSE lines that ends in a fixed action. The
run messages Saad only where a branch says so. A gap found in a branch is fixed in this file
with Saad, never asked live during a run. Lines marked OPEN are not settled yet. The history,
reasons and evidence behind each branch are in DECISION_LOG.md.

## Glossary

- Edition: one day's report: the EN and AR decks, their PDFs and the sales email doc. The
  edition date is the day it is published.
- Run: everything the automated system does for one edition, from 7:15 to the final files.
- Run day: a day the run works (A1).
- Trading week: Sunday to Thursday.
- Stage: one job inside the run, done by one agent (for example the news sweep, the TASI
  section or the builder).
- Builder: the one stage that writes the PowerPoint files. Every other stage writes its own
  section file.
- Session: one trading day of a market. The previous session is the latest trading day before
  the edition date.
- Market date: the trading day a Tadawul report covers.
- Sweep (news check): one pass over the news and results sources to find new items: 8:00, 9:00,
  then every minute from 10:00 (A2b).
- Last sweep: the final sweep of an edition, at 10:15, or 10:30 on a results day (A2b).
- Results day: an edition where a news check up to 10:15 finds a result filed since the previous
  edition's last sweep (A2b).
- Window: the period an item must fall in to be used in this edition: from the previous
  edition's last sweep to this edition's last sweep (B1).
- Cut-off: wherever this file says cut-off, it means the end of the window, the time of this
  edition's last sweep.
- TK: a placeholder for a figure or text the run does not have. It is shown in yellow on the
  slide and listed on the TK list. "Flagged" in this file means the same.
  RULE (Saad, 17 Dec 2026): on the slides a TK prints as "?" (still highlighted yellow), never the
  letters TK; empty charts show "?" too. The run, the page and the TK list keep calling it TK.
- TK list: the list of every TK in a Desktop copy. It goes with each set of decks on the Desktop.
- News Doc (also "the Doc"): the run's working document for each edition. It holds every
  candidate item, what ran, the Left out list, and every note a branch asks for.
- Left out list: the part of the news Doc that lists every item not used, with its reason. No
  item is dropped without a line here.
- Final check list: the list that goes with the final files. It holds what the final checks
  could not fix (K1), Arabic bullets that still differ (K2) and items held for the next edition
  (J2).
- Desktop copy: the decks the run puts in the root of Saad's Desktop: at 7:45, 8:30 and 10:00,
  then the final files (A2b).
- Message Saad: the run sends Saad a short message in the project chat with Claude (A2b).
- Saad: the report's owner. He receives the run's messages and owns his own input files
  (Files the run may open).
- Pick card: a list of candidate news sent to Saad to choose from. The run does not send one
  (G1).
- Team file: any file made by the research or data team. The run never opens one (R1),
  except the published finals (B5.2).
- Team drive (G:) and work drive: the team's shared drives. The run never writes to them, and
  reads one thing there: the published finals (B5.2). Saad saves the finals himself.
- Tadawul, Saudi Exchange: the same thing, the Saudi stock exchange and its website,
  saudiexchange.sa.
- Main Market: Tadawul's main market. TASI (Tadawul All Share Index) is its index.
- Nomu: Tadawul's parallel market.
- Sector: one of the 22 Tadawul sector indices (E1). TASI50, the cap indices, IPO and MSCI
  Tadawul 30 are not sectors.
- Detailed Daily: Tadawul's daily report at
  saudiexchange.sa Reports-v2/DetailedDaily_en.html: TASI close, points, %, value traded,
  top gainers and losers, every company's % change and market cap.
- Daily Financial Indicators: Tadawul's daily report at
  saudiexchange.sa Reports-v2/DailyFinancialIndicators_en.html: each company's sector,
  market P/E and P/B.
- Market summary page: Tadawul's page
  saudiexchange.sa/wps/portal/saudiexchange/ourmarkets/main-market-watch/marketsummary?locale=en.
  It shows all 29 index tiles (E1).
- Indices Performance page: Tadawul's page
  saudiexchange.sa/wps/portal/saudiexchange/ourmarkets/main-market-watch/indices-performance.
  It shows each sector's level, 1D and YTD, and the Key Constituents table (E1).
- Code: Tadawul's number for a listed company.
- Trading name: the company name Tadawul publishes in its tables, copied exactly. Slide 3 tables
  use trading names (H5); the TASI bullet uses Long Name + Bloomberg ticker (E3).
- House format: the fixed number style: SAR first, mn or bn, one decimal (B4). Scaling a
  number to mn or bn is house format, not a calculation.
- Economic, Corporate: the deck's two news sections (C5).
- Results table: the table of company results (I).
- Slides 1 to 3: built by the run. Slides 4 and 5: the Technicals, taken from Saad's
  Technicals PPT.
- Technicals PPT: Saad's own PowerPoint file holding slides 4 and 5.
- Bloomberg Excel: Saad's own Excel file exported from the Bloomberg terminal (last close,
  forward P/E, daily change, MTD, YTD, consensus net profit).
- Coverage list: Saad's own list of ANB-covered companies, dmw/data/coverage.csv.
- Holiday list: the run's own list of Tadawul holidays (A1).
- Archive: the run's own store of the values it read, kept by market date or edition date.
  It keeps only the values the deck uses, as CSV files (source, page, time read, value), never
  the pages themselves (Saad, 10 Dec 2026).
- Database: where the run saves the inputs Saad gives it (A2b).
- Reuters lede: the opening sentence of the Global bullet, taken from Reuters (F2).
- Mixed: the word the Global line uses when its indices move in different directions (F6).
- First live run: the first scheduled run on the Mac (the run machine since 10 Dec 2026, A2b). Items
  marked "set at the first live run" are fixed then.
- PKT: Pakistan time (UTC+5). Every time in this file is PKT.
- Riyadh time: Saudi time, PKT minus 2 hours.

## Files the run may open

- The run's own files: its archive, its database, the history database
  (dmw/history/dmw_history.sqlite), its holiday list, the saved Argaam
  calendar, and the quote link table in F4. Pages are never saved, only their values as CSV
  in the archive (glossary "Archive", Saad, 10 Dec 2026).
- Saad's own files: the Technicals PPT, the Bloomberg Excel and the
  coverage list (dmw/data/coverage.csv).
- dmw/data/companies.csv and companies_history.csv: the run's company master (names, codes,
  Bloomberg tickers). The only ticker source (Saad, 9 Dec 2026).
- Mapping.xlsx and its short sector names are no longer used (the YTD chart uses the table names,
  H5.3; Saad, 11 Dec 2026). The old file is in archive/dmw-run-v1/data (archive).
- dmw/templates/: the run's live deck templates (DMW Template v2 - EN/AR.pptx, the HTML template)
  (Saad, 10 Dec 2026).
- The published finals (EN and AR PPTX) in the finals folder, read only (B5.2; Saad, 15 Dec 2026).
- Never: any other team file, or anything else on the team drive (G:) or the work drive.
- Where the run writes: the Desktop root, Desktop\Archive, and its own archive (K3).
- Saad's files arrive in the Claude app chat (Saad, 10 Dec 2026). The run saves them in
  dmw/extracts/<market date>/: dmw-data-bloomberg.xlsx (read by dmw/readers/bloomberg_excel.py,
  layout of 9 Dec 2026), dmw-technicals-en.pptx and dmw-technicals-ar.pptx (slides 4 and 5).

## Times

- Every time in this file is PKT.
- Tadawul, Argaam, GASTAT, SAMA and Arab News stamp their times in Riyadh time (PKT minus
  2 hours). Every source time is converted to PKT before any window or cut-off test.
- Zawya: each article's own published time in its page source (article:published_time, UTC, e.g.
  2026-12-11T05:25:39Z) is used, converted to PKT (UTC plus 5 hours). Its time is never read as
  Riyadh time (Saad, 13 Dec 2026).
- US calendar rows carry the US Eastern date (L3).
- The full schedule is in A2b. Key times: 7:15 run starts; 9:30 to 10:00 Saad's review; 10:00
  decks with his files; final files 10:15 to 10:20 (10:30 to 10:35 on a results day).

---

## R. Rules over the whole run

### R1. The run does its own work
- Identifiers: "Code" and "Trading name" (glossary) are used everywhere. The coverage list is
  keyed by Code. Tickers come from dmw/data/companies.csv, the run's company master, and from
  nowhere else (Saad, 9 Dec 2026). Bloomberg tickers: the user gives a list from Bloomberg once
  a month; it updates the Bloomberg Ticker column of companies.csv and logs each change in
  companies_history.csv (Saad, 9 Dec 2026).
1. The run never opens any team file. There is no list of allowed team files.
2. The run has no access to the team drive (G:).
3. Saad's own files the run may open: the Technicals PPT, the Bloomberg Excel and the coverage
   list (dmw/data/coverage.csv).
4. The run builds slides 1 to 3. It inserts slides 4 and 5 unchanged from Saad's Technicals
   PPT, in the 10:00 copy (A2b).

### R2. Model and effort for every stage
1. Every stage is pinned in code to Opus 5.5 (claude-opus-5-5) at medium effort (Saad,
   13 Dec 2026; dmw_run.py passes --effort medium).
2. A stage moves to another effort only after Saad approves that stage by name.
3. Fable is never used.
4. Each stage logs its model and effort.
5. IF a stage would start on any other model or effort: the run refuses to start it and
   messages Saad. The other stages carry on; that stage's section is TK and listed.

### R3. Browser: Claude in Chrome on the run machine
1. The scheduled run (A2b) reads every page with Claude in Chrome on the Mac (Browser 1, macOS),
   one page at a time. The Mac's claude CLI cannot drive the built-in browser (Saad approved
   launchd + claude CLI + Claude in Chrome, 10 Dec 2026). Tadawul, Argaam, Yahoo, Investing.com,
   Reuters and the official sites are all read there.
2. Hand work outside the run (audits, tests) may use the Claude app's built-in browser.
3. IF a page will not open: try again each minute, 3 tries in all. Still failing: skip that source
   for this check and alert Saad in the chat (Saad, 11 Dec 2026 12:11 AM PKT).
4. Backup browser (Atif, 22 Dec 2026; replaces "no other browser is ever used"). IF Claude in Chrome is not connected or does
   not answer after 3 tries: the stage reads the rest of its pages with a headless Microsoft Edge, or Firefox when Edge will
   not start (dmw/readers/backup_browser.py), and the run posts an ALERT. ONLY for that. A page that opened and refused
   access or asked for a robot check is not opened again in another browser: it is skipped as R3.3 says.
   - Tadawul needs Chrome: the VPN is in Chrome only, so Tadawul refuses the backup browser (tested 22 Dec 2026).
   - Tested and readable in Edge on 22 Dec 2026: Argaam, Zawya, Arab News, SAMA, GASTAT, Yahoo. Investing.com opened empty.
5. Claude reads each page itself (no unattended page scripts, except the fallback in 6; Saad, 10 Dec 2026 9:29 PM PKT) and
   saves what it read with dmw/readers/save_extract.py: values as printed, source, page URL, time
   read, machine. The scripts read only these extracts; nothing is typed into a CSV or deck by hand.
   One exception (Saad, 13 Dec 2026): the Yahoo rows in SOURCES.csv are pulled by yfinance in
   run.py --live (A2.6), with no page read; their previous-close check (A2.6) still applies.
6. Scripted fallback (Saad, 14 Dec 2026). IF a source is still failing after the 3 tries in R3.3
   and a scripted reader exists for it: the run may read that source once with the script before
   skipping it. The read is saved with dmw/readers/save_extract.py like any other, its source
   says "scripted fallback", and the run alerts Saad in the chat with the source's name. A
   scripted read is never tried first and never replaces a Chrome read that worked.
   Not built yet: the old readers (Tadawul, calendars, Argaam, index quotes) are in
   archive/dmw-run-v1/scripts for reference. Until one is moved into dmw/readers and tested, a
   failing source is skipped as R3.3 says.

---

## A. Before the run

### A1. Is today a run day?
1. IF the edition date is a Friday or Saturday: no run.
2. ELSE IF the edition date is on the holiday list: no run.
3. ELSE: run.
- Holiday list: kept by the run, filled from Tadawul's official holiday notices. Saad checks
  it once.

### A1b. Missed market days (Saad, 14 Dec 2026)
- A market day with no run (the Mac was off) leaves the market CSVs without that day's rows, and
  the next read's previous-close checks (E1) then fail.
1. Before the 7:15 read the run lists the Tadawul sessions after the last TASI row and before
   the market date, and catches each up, oldest first (dmw/ops/dmw_run.py catchup(), also
   `--only catchup`).
2. Each missed day is read from Tadawul's own index history in Claude in Chrome (R3; prompt
   dmw/ops/prompts/catch_up.md): TASI, Nomu and the 22 sectors. Nothing is estimated or carried
   forward.
3. dmw/build/catch_up.py adds the rows: only the next missing day, never over a saved date,
   high/low must bracket open and close, and the row passes the one check of A1c (the page must
   show the day's change or the close before it). A row that fails is skipped with an ALERT and its
   figures stay TK. The next day's read checks the close again (its Prev. Close must match).
4. Yahoo rows for the missed day are pulled the same way as on a run day; Bloomberg-only cells
   for a missed day stay blank.
5. More than 10 missed days: no catch-up, one ALERT; Saad decides how the rows are added.
6. IF a missed day's company closes cannot be read: company % changes are TK on the next
   edition (B4.6 needs the previous session's Detailed Daily closes).

### A1c. Data habits (Saad, 15 Dec 2026)
1. One check before any row or cell goes into a market CSV (dmw/lib/market_csv.py, used by append.py,
   append_global.py and catch_up.py): right date, no duplicate, no gap, previous close matches. A row
   that fails stays out, its figures are TK, and it is one ALERT.
   - Gap: Tadawul tables follow holidays.csv. For the other series the source proves it: its previous
     close is our last close and it shows no session in between. A day a run missed is filled first,
     from Yahoo's daily bars or FRED's list. A missed Bloomberg day needs the correction command below.
2. A saved reading is never overwritten (dmw/lib/readings.py). The same figures again save nothing; other
   figures are saved beside the first as -2, -3. Tadawul: the first read is used until
   `readings.py use <file> --reason "..."` says otherwise. Bloomberg Excel: the newest one sent is used.
3. Every correction is one line in dmw/data/corrections.csv: date, series, old value, new value, source,
   reason. Made with `python3 dmw/lib/market_csv.py correct <table> <date> <column> <value> --source "..."
   --reason "..."`. A figure changed any other way is an ALERT and its file is left out of the push.
4. One master copy (Saad, 15 Dec 2026). Market figures: the market CSVs; the history database
   holds none. Past news: the database to 10 Dec 2026 (corrected, read only through dmw/lib/history.py), then
   dmw/past-editions/editions/.

### A2. Where slide 1 and slide 3 data come from
- The one list of every row and its source is dmw/data/SOURCES.csv; this section and that file
  change together (Saad, 10 Dec 2026). International: S&P 500, Nasdaq, FTSE, STOXX, DAX, Nikkei,
  Shanghai, Hang Seng from Yahoo; MSCI World and EM from Yahoo too, final figures only (Atif, 22 Dec 2026):
  World the 22:45 UTC bar (equal to the CSV on 19 of 19 days, 23 Nov-21 Dec 2026; Atif, 23 Dec 2026), EM the 23:45 UTC bar. The Bloomberg Excel still fills a blank.
- The data team's file is not used. The run makes the data and charts itself.
1. From Tadawul: TASI and Nomu cards, Index Performance, TASI Performance chart, sector top
   performers and laggards, company top performers, laggards, value and volume leaders, and the
   Sector Performance YTD chart. The Saudi (TASI) row of Regional Markets uses the TASI card
   figures (Last Close at 1 decimal, %∆ = DoD, YTD); only its P/E* comes from Saad's Bloomberg
   Excel (Saad, 9 Dec 2026).
   Other Regional Markets closes (Saad, 9 Dec 2026). Each source's previous close must equal the
   CSV's last close; %∆ and YTD are computed from the CSV (B4.4 style, rounded once):
   | Row | Source |
   |---|---|
   | Dubai (DFM) | Yahoo DFMGI.AE |
   | Abu Dhabi (ADX) | Yahoo FADGI.FGI |
   | Kuwait (KSE) | Yahoo ^BKP.KW (Premier Market) |
   | Qatar (QE) | Yahoo ^GNRI.QA |
   | Egypt (EGX) | Yahoo ^EGX100EWI.CA (EGX100 EWI) |
   | Morocco (MASI) | Investing.com World Indices page |
   | Oman (MSM) | msx.om home page (MSX 30, "CLOSED" stamp) |
   | Bahrain (BHBX) | bahrainbourse.com home page, BHB Indices panel |
   | Lebanon (BSX) | The team's Bloomberg file; without it, Trading Economics (tradingeconomics.com/lebanon/stock-market), the Blom row dated that session (Atif, 23 Dec 2026, all runs) |
   Excel STOCKHISTORY was tested and does not work for these (Saad, 9 Dec 2026).
   Commodity Prices closes (Saad, 9 Dec 2026), same previous-close check:
   | Row | Source |
   |---|---|
   | WTI, Brent, US Natural Gas | Yahoo, the futures contract itself (CLG27.NYM, BZG27.NYM), never the front-month symbols CL=F, BZ=F, NG=F, which move to the next contract early (Atif, 23 Dec 2026: "I need perm fix"). Contract = the nearest one, up to and including its expiry day. Close = the previous close Yahoo states for that contract once it trades in the next session, so it is there at 7:15 PKT on a weekday; on a Sunday it is Friday's daily bar, final from 06:00 UTC on Saturday while the market rests (Atif, 23 Dec 2026: "yes"). |
   | Sugar | Yahoo daily bar, the settlement (Saad, 17 Dec 2026). Closing price, never the live price: only the bar dated the market date, and only once Yahoo shows a later bar: until then the bar keeps trading (WTI 16 Dec read 79.68, 79.55 and 79.51 between 02:57 and 03:06 UTC on 17 Dec). Equal to the CSV on 11, 14 and 15 Dec. Investing.com is not used: its closes differ from the CSV and its row dated today is live. |
   | Wheat | Yahoo, the CBOT contract Bloomberg is on, not the front month (Saad, 17 Dec 2026): the contract whose close equals the CSV's last close (ZWH27.CBT on 16 Dec), same closing-price rule. Bloomberg moves to the next contract in the month before delivery (6 Aug Sep to Dec, 11 Nov Dec to Mar; not by volume), on a day not known in advance, so in Feb, Apr, Jun, Aug and Nov the row is TK for the Excel. Backtest 15 Jul-15 Dec: 81 right, 0 wrong, 28 TK. |
   | Cotton | Yahoo, on the ICE contract Bloomberg CTA is on (the one whose close equals the CSV's last close), not CT=F; TK in the month before a delivery month. Backtest 5 Nov-15 Dec: 26 right, 0 wrong (Saad, 17 Dec 2026) |
   | Aluminum | cnyes "Aluminum 3 Month" (AD3M) close, dmw/readers/commod_free.py: equal to Bloomberg on 119 of 119 days (Saad, 17 Dec 2026) |
   | Gold, Silver | CNBC XAU= / XAG= daily bar, commod_free.py. Approximate (gold median gap $0.99, largest $10.97); the Excel is compared when it comes (Saad, 17 Dec 2026) |
   | Ethylene | Polymerupdate weekly "Asian ethylene" report, high end of the CFR Southeast Asia range, held until the next weekly report: 9 of 9 weeks equal (Saad, 17 Dec 2026) |
   | Urea | CommodityScope Granular Urea Middle East Non-US weekly, read in the browser (the site refuses scripts). Approximate; the Excel is compared when it comes (Saad, 17 Dec 2026) |
   | Naphtha | Saad's Bloomberg Excel (no free source equal) |
   | Arab Light | Discontinued (Saad, 17 Dec 2026): not read, not on a slide; old values kept |
   Interest Rates: SOFR 3M = FRED SOFR90DAYAVG, SOFR 6M = FRED SOFR180DAYAVG (the NY Fed SOFR
   averages; equal to the CSV on all 1,731 shared days). SAIBOR 3M/6M: Saad's Bloomberg Excel.
   Format as history: Last Close 2 decimals; DoD, MTD, YTD in whole bps, negatives in brackets,
   e.g. "(12) bps" (Saad, 9 Dec 2026).
   Sector and company tables on slide 3 always carry 5 rows each. Top Performers run from the
   highest 1D % down, Top Laggards from the lowest up, whatever the sign (a down day still shows
   5 "top performers"). History DB: 100 of 100 editions (9 Dec 2026, from history at Saad's request).
2. Historical Tadawul P/E and DY chart: DEPRECATED (Atif, 22 Dec 2026), see A2c.2.
3. From Yahoo Finance: whatever it covers of International Markets, Regional Markets,
   Commodity Prices and Interest Rates. Which rows: dmw/data/SOURCES.csv (10 Dec 2026).
4. From Saad's Bloomberg Excel (last close, forward P/E, daily change, MTD, YTD): sector
   forward P/E and every item Yahoo does not cover.
   On normal days Saad sends ONE Excel file (Saad, 9 Dec 2026) with International Markets, Regional
   Markets, Commodity Prices, Interest Rates and sector forward P/E. Rows SOURCES.csv gives to Yahoo or
   an exchange site take that source; the Excel is their cross-check (Saad, 10 Dec 2026 09:10 PKT).
   Saad sends it in the Claude app chat; the run saves it as dmw/extracts/<market date>/dmw-data-bloomberg.xlsx
   (Saad, 10 Dec 2026 9:13 PM PKT). dmw/readers/bloomberg_excel.py reads it. IF any label differs from the
   9 Dec 2026 layout: the reader stops and names the cell; nothing from that file is used.
6. Global history CSVs (Global indices, Regional indices, Commodities, FX, US rates, KSA rates): each column takes
   only the source dmw/data/SOURCES.csv names for it, after the source's previous close equals the CSV's last
   value. dmw/build/append_global.py writes them (Saad, 10 Dec 2026 9:13 PM PKT):
   - A new date adds a row. An existing date gets only its empty cells filled; a filled cell is never changed.
   - IF a filled cell differs from its source: that cell is kept as it is, the other cells are written, the run
     carries on and posts the difference in the project chat (Saad, 10 Dec 2026 11:25 PM PKT).
   - yfinance (dmw/readers/yahoo_pull.py) runs only on the Mac or the office PC (run.py --live); the cloud
     cannot reach Yahoo.
5. Slide 1 date line: the edition date written "Thursday, December 10, 2026" (weekday, month
   day, year). History DB printed dates, 100 of 100.
- Each slide 1 and slide 3 element's source, page and field: dmw/data/SOURCES.csv. A missing
  value is TK (B4.3).
- A blank Close before an index existed (Household & Personal Products before Oct 2024) means no
  data: never filled, never read (K8).

### A2c. Chart designs (9 Dec 2026, redesigned to the deck theme with Saad)
Every chart box is 3.75 x 2.20 in and the run draws each chart at that size. Font Segoe UI.
Deck colors: navy #002060, text #241F20, rules #D9D9D9, light blue #BDD6EE, grey labels #7F7F7F,
green #00B050, red #FF0000. No chart borders. Script: dmw/build/charts.py.
1. TASI Performance (slide 1, left): STOPPED (Atif, 23 Dec 2026: "perm depreciated ... This chart area will stay blank for some
   time"). Not drawn; box and heading come off both decks. Switch: dmw/lib/stopped_charts.py; only a person turns it back on. Design kept:
   - TASI close: navy line, left axis "#,##0", from the nearest 1,000 below the low to the nearest
     1,000 above the high, a label every 1,000. Navy tag with the last close at the line's end.
   - Value traded in SAR bn (Saad, 9 Dec 2026: matches the TASI card), light-blue area, right axis
     0 to 20. Cards keep their own units: TASI bn, Nomu mn.
   - 52W High and 52W Low: dashed green and dashed red lines across the chart; highest and lowest
     close in the 52 weeks to the latest session.
   - Light grey horizontal gridlines. Date axis "mmm-yy", a label each quarter, horizontal.
   - Legend on one line, centered on top, title case: "TASI", "Value Traded, SAR bn (RHS)",
     "52W High", "52W Low" (no values). Labels 6 pt grey.
   - Window start is fixed at 1 Jan 2025 (Saad, 9 Dec 2026).
2. Historical Tadawul P/E & DY (slide 1, right): DEPRECATED (Atif, 22 Dec 2026: "stop making this chart and depreciate this
   code"). Never drawn. pptx_fill.py takes its box, heading and rule off slide 1 in both decks; nothing else moves.
3. Sector Performance YTD (slide 3): STOPPED (Atif, 23 Dec 2026: "until I say otherwise"), same switch. Design kept:
   - Horizontal bars for the 5 best and 5 worst of the 22 sectors by YTD %, best at the top.
   - YTD % = latest close / last close of the previous year - 1, from each sector's history.
   - Green when YTD is up, red when down. A dashed light rule between the two groups; no tags.
   - % axis along the bottom with light vertical gridlines; no value labels at the bar ends.
   - Sector names = the same names as the slide 3 tables: Tadawul's names with the two H5.3 short
     forms (Saad, 11 Dec 2026 12:11 AM PKT).
   - Labels 6 pt. No legend. Names column sized each day to that day's longest name; axis from
     the nearest 10% below the lowest bar to the nearest 10% above the highest (Saad, 9 Dec 2026).
- Arabic deck: the same three charts with Arabic labels.

### A2b. Schedule and Desktop copies
Morning (no evening stage: every calendar, Argaam included, is read at 7:15 (L1); Saad, 13 Dec 2026):
1. 7:15 AM PKT: the scheduler starts the run on its own on Saad's Mac (Saad, 10 Dec 2026 10:34 PM
   PKT; on from 7:00; reaches Tadawul
   through the home VPN). Nothing needs Saad before 9:30. Machines (Saad, 10 Dec 2026 9:30 PM PKT):
   the Mac does everything (Saad, 10 Dec 2026 10:04 PM PKT): reads, builds, runs PowerPoint for Mac
   (dmw/output/finish_decks.py: slides 4 and 5, PDFs), writes the Desktop copies and pushes
   the finals to the repo. The office PC pulls the finals from 10:15 and copies them
   to its Desktop, where Saad saves them to G:. Backup only: IF the Mac fails, the office PC
   finishes with dmw/output/finish_decks.py (Windows needs the .ttf fonts in dmw/fonts/).
   Any team laptop (Saad, 14 Dec 2026): the run machine may be any team MacBook or Windows laptop,
   set up with dmw/docs/SETUP.md. "The Mac" in these rules means the run machine; "the office PC"
   means a machine that only pulls the finals. One code path for both systems (dmw/lib/machine.py
   holds the differences); dmw/output/finish_decks.py picks the PowerPoint step for the machine
   (finish_decks_mac.py or finish_decks_windows.py); dmw/ops/schedule.py installs the 7:15 PKT
   start on either. Only ONE machine has the run installed at a time. The clock stays PKT on
   every machine.
2. Clock (Saad, 10 Dec 2026 11:05-11:10 PM PKT; code: dmw/ops/timeline.py, dmw/ops/dmw_run.py).
   Same on both days until 10:00:
   - 7:15 to 7:35: read markets, fill slides 1 to 3. No deck.
   - 7:45: decks made (EN and AR to the Desktop).
   - 8:00: news check.
   - 8:30: decks made.
   - 9:00: news check.
   - 9:30: Asia sentence, read once from the Reuters Asia markets story on reuters.com; never
     re-read. No deck.
   - 9:30 to 10:00: Saad reviews. He sends his files (Technicals EN and AR, Bloomberg Excel) and
     changes in the project chat by 10:00; they are saved to the dmw-runs branch,
     runs/<edition>/inbox/, and the Mac pulls them (Saad, 10 Dec 2026 11:19 PM PKT).
   - 10:00: decks made with his files and changes. Anything he has not sent stays yellow TK.
3. Results day (Saad, 10 Dec 2026 11:19 PM PKT): IF any news check up to 10:15 finds a result
   filed since the previous edition's last check: results day. ELSE: no-results day. On a
   no-results day a result filed after 10:15 goes to the next edition.
4. Changes Saad asks for after 10:00 are made until 10:15 (10:30 on a results day); later ones
   wait for his final check (Saad, 10 Dec 2026 11:10 PM PKT).
5. Alerts: the run writes ALERT lines to its log; the run's Remote Control session posts them in
   the project chat.
6. After the finals are pushed, they go into the "DMW templates" artifact (Atif, 22 Dec 2026), in two parts, because Claude started
   by a script (claude -p) has no artifact tool: dmw_run.py artifact() leaves the page in ~/dmw-work/artifact/ with ready.json, and a
   scheduled task in the Claude app, "dmw-artifact" (dmw/ops/prompts/artifact.md), loads it and writes done.txt. The app must be open.
   Page and extractor in dmw/output/artifact/. Which artifact is in ~/dmw-work/artifact.json on the run machine; without it the step
   is skipped. An edition that was never loaded is an ALERT on the next run; it never holds up or changes the finals.

No-results day (sent by 10:30):
1. 10:00 to 10:15: news checked every minute; each item written in EN and AR as found.
2. 10:15 to 10:20: late news, finals, PDFs, sales email doc, push to dmw-runs; the office PC
   copies them to its Desktop.
3. 10:20 to 10:25: Saad checks.
4. 10:25 to 10:30: Saad sends.

Results day (sent by 10:45):
1. 10:00 to 10:30: news and results checked every minute, written as found.
2. 10:30 to 10:35: late news, results, finals, PDFs, sales email doc, push.
3. 10:35 to 10:40: Saad checks.
4. 10:40 to 10:45: Saad sends.

Working on Saad's file:
1. From 10:00 the run builds on Saad's Desktop file and only adds to it. "Only adds" means:
   the run never rebuilds the deck from scratch and never changes or undoes an edit Saad
   made. It may still insert, reorder or remove its own items (D1, J1, H3, K2) and fill its
   own TKs.
   - A bullet Saad edited or moved counts as Saad's: the run does not reword, move or remove
     it. One exception: IF Saad changed only the English, K2 rewrites its Arabic twin.
   - A change Saad asks for in the chat always applies, even to his own edits.
   - The run finds Saad's edits and deletions by comparing the Desktop file with the last copy
     the run wrote (kept as the run built it, in Desktop\Archive\<edition date>\last-run-copy).
     Code: dmw/output/desktop_copies.py with keep_edits.py. IF Saad added or removed slides,
     the run cannot merge: it saves its copy as "-run" and messages Saad.
   - An item Saad deleted is not put back in this edition. Later editions: B5 blocks repeats.
2. Before each edit, the run saves a copy of the fixed-name Desktop file to
   Desktop\Archive\<edition date>\<time> (K3), then edits the file in place.
3. IF that file is open or locked: the run saves its copy beside it with "-run" in the name
   and messages Saad. Later steps build on the "-run" file until Saad closes his. When he
   closes it, the run adds its "-run" additions to his file and works on his file again. An
   item missing only because it was added in "-run" is not a deletion.
- Saad asks the run for changes in the run's chat thread (the project chat with Claude).
- The run messages Saad in the same project chat with Claude. No other channel (not
  Telegram).

Fixed actions:
1. News or a result filed after the last sweep goes to the next edition. The next edition's
   window starts at the exact time of this edition's last sweep (no gap, no double).
2. A stronger Economic item found before the last sweep: D1 re-picks the 2, and the Arabic is
   rewritten.
3. A page will not open (Tadawul included): R3.3 applies (3 tries a minute apart, then skip that
   source and alert Saad in the chat). The TK stays, the final checks list it, and the files go
   out on time (Saad, 11 Dec 2026 12:11 AM PKT).
4. A stage crashes or the Mac sleeps: heartbeat every 5 minutes, one automatic restart. Still
   down: message Saad at once; other sections carry on.
   Code: dmw_run.py writes the heartbeat and restarts itself once after a crash;
   dmw/ops/watchdog.py (launchd, every 5 minutes) restarts a run whose heartbeat stopped, once.
5. Any change after the final checks: the run redoes the PDFs and the sales email from the
   final PPT.

Files:
- Files always go to the Desktop root, never only to a Drive folder.
- Saad's input files come in the Claude app chat; names and the Bloomberg layout are in "Files the
  run may open" (Saad, 10 Dec 2026). Output file names: K3.1 (Saad, 10 Dec 2026).

First live week:
- The run logs every stage's time.
- A sweep does not start until the previous one ends. Each set of decks uses whatever sweeps
  have finished.

### A3. A file arrives under a name the run does not know
Cut: the run does not do this.

### A4. Calendar file missing at deck build
Cut: the run does not do this.

---

## B. Collecting the news (from 8:00)

### B1. Which items are in the window
- Window: from the previous edition's last sweep to this edition's last sweep (A2b). Every
  "cut-off" in this file means that time.
- A sweep's time is the time it starts. The run saves it to its archive.
- IF there is no saved last-sweep time (first live edition, or after a missed run day): the
  window starts at 10:00 on the previous run day.
- The page time is converted to PKT before the test (Times).
1. IF the page shows no date: Left out, reason "no date on page".
2. ELSE IF the article's own page date and time is inside the window: in.
   ELSE IF the page shows a date but no time: in IF the date is on or after the previous
   edition's date, AND the item is not in the archive (B5). Most news is posted the afternoon
   of a market day, after that day's edition went out (Saad, 12 Dec 2026).
3. ELSE: Left out, reason "dated dd/mm, outside the window".
- The page date decides, never the article ID or a list-page date.
- No item is dropped without a line on the Left out list.
- Code: dmw/news/sweep.py applies B1, B2 and the locked rule to the saved news extracts and writes
  dmw/news/<edition>/candidates.csv; it logs each sweep in dmw/past-editions/sweeps.csv (10 Dec 2026).

### B2. Which news sources, in what order
- Approved sources for Economic and Corporate news, and no others: Tadawul, Argaam, Zawya and Arab
  News. SPA, GASTAT and SAMA are not news sources (Saad, 12 Dec 2026). GASTAT stays a source
  for the economic calendar only (L3.2).
1. Tadawul company announcements first.
2. Argaam next. Skip any item with a lock icon or a bar-chart icon. Read at every news check (Saad, 15 Dec 2026):
   its two live RSS feeds, "Latest news" and "Disclosures" (full text and time), then its page list, which reaches
   further back. The feeds' times are labelled GMT but are Riyadh time, Disclosures one hour ahead; argaam_save.py
   corrects and checks them. The Companies and Crowdfunding feeds stopped in 2024 and are not read.
3. Zawya and Arab News: use an article only IF the thing it reports (the deal, the data
   release, the announcement) happened after the previous edition's last sweep.
   Example: Zawya writes today about a contract Company X announced on Tadawul before the
   window opened. The article is new, but the contract is old news, so it is left out.
4. IF Saudi Exchange cannot be reached after the R3.3 tries: message Saad at once (he fixes it), and use Argaam for
   company news until it is back.

### B3. The same news in two places
- The same event on two sources: the one higher in the B2 order is used.
- A locked Argaam item gets a Left out line, reason "locked".
1. IF Tadawul and Argaam report the same event: it runs once, with Tadawul's figures and time,
   tagged (Tadawul).
   Example: Company X files a SAR 120 mn contract on Tadawul at 4:10 PM and Argaam writes it
   up at 4:30 PM. One bullet, Tadawul's figures, tag (Tadawul).
2. IF both sides of one deal file on Tadawul (the company and its client): each filing is its
   own bullet, and the news Doc notes that the two are the same deal.
   Example: Company X and Company Y both file the same supply contract.
3. IF those two filings give different figures or dates: each bullet uses its own company's
   filing, and the news Doc shows both figures side by side for Saad to see. No message is
   sent.
4. A reprinted story is written and credited from the higher source, but takes its place in the order (D1.3, D2) by the time
   any approved source first published it (Atif, 23 Dec 2026). Its other copies stay in items.csv as left out, reason
   "same event on <source> (B3): <id of the row that runs>"; dmw/news/first_out.py reads the times from them. A Tadawul filing
   keeps its own time (B3.1). New figures or a new development make it a new story, not a copy.
   Example: construction costs, Arab News 22 Dec 1:39 PM, Zawya 23 Dec 8:04 AM: Zawya's text, ranked as 22 Dec 1:39 PM.
5. IF two approved sources give different figures for the same story: the run raises an ALERT with both figures and both sources,
   and a person checks the original release before the deck goes out (Atif, 23 Dec 2026). The deck prints the higher source's figure
   until then. IF one source says the figure was revised: it is a new story (rule 4). Rounding, and riyals against dollars, are not a
   difference. Check: dmw/news/figure_check.py after each news check (figure-check.csv). It compares the text the run saved, so a copy
   saved as a headline only is checked on its headline.
   Example: Zawya says construction costs rose 2.5%, Arab News 2.3%: the deck prints 2.5%, and the alert shows both.

### B4. Where each number comes from
1. Every number is copied exactly as the bullet's own source publishes it (the Tadawul filing
   or the Argaam article). No recalculation, no fixing the source's mistakes, no correction
   notes, even where the source's own math is off.
2. Only the house format is applied, to the source's own number: SAR first, mn or bn, one
   decimal. Example: Argaam's 190.05 mn is written SAR 190.1 mn.
   Every Last Close on slide 3 is shown at one decimal (Saad, 9 Dec 2026), except Interest Rates
   (SAIBOR, SOFR), shown at 2 decimals as in every past edition (history DB: 424 of 424 rows).
   Vol (mn) and Val (SAR mn) on slide 3 are one decimal too, so a volume under 50,000 shares
   shows 0.0 (history DB: 13 company rows printed 0.0, none printed more decimals; Saad, 10 Dec 2026).
3. IF there is no source for a number: TK.
4. The only calculations allowed are: value traded change (E1), results change column (I2),
   consensus variance (I3), company % change (below), the TASI, Nomu and sector figures below, and
   the slide 3 regional, global and commodity %, MTD and YTD and the rate bps changes (A2.1).
   Scaling to mn or bn is house format. No other exception.
   - Company % change (TASI bullet and the slide 3 company tables) = the company's Close in the
     latest Detailed Daily / its Close in the previous session's Detailed Daily - 1, at full
     precision, rounded once to 1 decimal. It must tie to Tadawul's printed 2-decimal % Change;
     IF it does not (for example an ex-dividend day): TK and message Saad. Tadawul's printed %
     is never rounded again (B4.6). Example 9 Dec 2026: LIVA printed 5.85%, true 5.8488%, shows
     5.8% (Saad, 9 Dec 2026).
   - TASI DoD % = the latest session's Close / the Close of the session before it - 1.
   - Sector 1D % = the sector's Close / its Close the session before - 1; sector YTD % = Close / last
     Close of the previous year - 1; full precision, rounded once to 1 dp (Saad, 11 Dec 2026).
   - TASI points change = the latest session's Close - the Close of the session before it, from
     the TASI history CSV, shown at 1 decimal (Saad, 9 Dec 2026).
   - TASI YTD % = the latest session's Close / the last Close of the previous year - 1.
   - TASI MTD % = the latest session's Close / the last Close of the previous month - 1.
   - TASI Value Traded DoD % = the latest session's Value / the previous session's Value - 1.
   - TASI 1Y, 3Y, 5Y % = the latest session's Close / the Close on the same date 1, 3 or 5
     years earlier (or the last session before that date) - 1.
   - TASI Value Traded 3M % = average daily Value over the last 3 months / average daily Value
     over the 3 months before that - 1. 6M: the same with 6-month windows. Windows by
     calendar date (for 8 Dec 2026: 3M = after 8 Sep to 8 Dec, compared with 8 Jun to 8 Sep).
     The boundary date counts in the earlier window only. Only real sessions count: no
     Friday, Saturday or holiday rows.
   - Every input comes from the Close or Value column of the run's TASI history CSV in this
     repo (one UTF-8 CSV per series; TASI rows come from Tadawul read in Claude in Chrome, A2.1, R3).
     The claude.ai Sheet "Market Database" (https://claude.ai/artifact/WPH2hRnqNs37SUsfB7sPYB) is a
     view of the CSVs: after every CSV update the run copies the new rows and filled cells into it,
     with the number formats of the rows above. The CSVs stay the master (Saad, 12 Dec 2026).
   - Every % is shown at one decimal (house style), for example -0.37% is shown -0.4%.
   - The TASI close on the card is shown at 2 decimals, as Tadawul prints it (10,182.37).
   - Nomu card: the same Close, DoD %, Value Traded and YTD % rules, from the run's Nomu
     history CSV. Value Traded shown in SAR mn, one decimal (for example SAR 11.0 mn).
   - Nomu Index Performance: the same DoD, MTD, YTD, Value Traded DoD, 3M, 6M, 1Y, 3Y and 5Y
     rules as TASI, from the run's Nomu history CSV. Every % at one decimal.
   - Sector % and YTD %, every day (E1.3; Saad, 11 Dec 2026 12:11 AM PKT): the same DoD and YTD
     rules as TASI, from the sector's history CSV. Each
     close is checked against Tadawul's "Prev. Close" first. Every % at one decimal.
6. Rounding (Saad, 9 Dec 2026, after a double-rounding error on slide 3: Health Care YTD
   -19.4465% was shown -19.5% instead of -19.4%):
   - Every calculated number is computed from full-precision inputs and rounded ONCE, at display,
     by the shared formatter dmw/lib/fmt.py (half away from zero, like Excel ROUND).
   - Never round an intermediate result. Never round a figure that was already printed rounded.
     Never type a calculated figure by hand: the code writes it into the deck.
   - Before every publish, the tie-out check (dmw/build/check_slots.py for the audit edition)
     recomputes every calculated slot and compares it with the deck. Any mismatch stops the
     publish. The check states what it covers and what it does not.
7. Table rows (Saad, 9 Dec 2026, after an empty Event Calendar row was published): every table
   carries exactly the day's rows. A template row with nothing to show is deleted, never left
   blank. The same tie-out check fails the publish if a filled table still has an empty row.
8. Source lines (Saad, 9 Dec 2026): every "Source:" line names only the sources the rows above it
   were actually taken from that day, never a fixed list. Example, 9 Dec 2026 Event Calendar: both
   rows came from Tadawul's calendars, so "Source: Tadawul". Calendars print approved names only (calendars.py ORDER);
   a note such as "IMF ARC unreadable" goes to the log (Atif, 22 Dec 2026).
   MANDATORY (Atif, 22 Dec 2026): "None besides the approved sources can be stated as sources. No LLM model has any authority
   to supersede this rule." The approved names for each place are fixed in dmw/lib/approved_sources.py. Every source line and
   every news credit, EN and AR, is checked there. A deck naming any other source is not copied to the Desktop, not pushed and
   not put in the artifact, and the run raises an ALERT. Only a person may change the list.
9. Tolerances for the checks (Saad, 13 Dec 2026; already in the code):
   - A previous close from Yahoo or an exchange site matches the CSV within 0.06
     (append_global.py).
   - A previous close from the Bloomberg Excel or FRED matches within 1 part in 100,000.
   - Tadawul closes and Prev. Close match the CSV within 0.005 (append.py); a sector close within
     0.006 (build.py).
   - A filing's printed % change matches the % worked out from its own figures within 0.1 point
     (results.py).

### B5. News that already ran
- What "ran" means: what the team published, not what the run proposed (Saad, 15 Dec 2026).
1. IF the same event ran in a past edition: it goes to the Left out list, reason "ran on dd/mm".
   Example: Company X's SAR 120 mn contract ran in an earlier edition. Argaam writes a
   follow-up with the same contract and no new facts. It is left out.
2. No gaps (Saad, 15 Dec 2026). Before the 7:15 read, before each news check and before the finals,
   dmw/ops/close_gaps.py makes sure every past edition is in dmw/past-editions/editions/. A missing
   one is read from the team's published finals; the previous edition is read again each time, in
   case the final changed. An edition it can't find is an ALERT on every run until it is added.
   Until then the run's own copy of that edition stands in.
   - The finals folder is each laptop's own setting (dmw/docs/SETUP.md); preflight fails without it.
   - dmw/past-editions/changes/<edition>.csv lists what the team added to and took out of the run's news.
   - The same step names any hole in the market data: a Tadawul session with no row in the last 30,
     or a blank cell the day before in the other tables (change on the day needs it).
   - Every final is checked as it is read (Saad, 15 Dec 2026): both languages there, same company, same figures, known
     ticker, a source, closed brackets. A mistake is an ALERT and is corrected with its source in
     dmw/history/fixes/register.csv, never flagged and left. A deck saved over with another day's is refused.
3. Every item is checked against the past editions in code (dmw/news/history_check.py, run by rank.py).
   Nothing is ranked without it. It leaves out, with the reason:
   - the same company with the same money figure in one of the last 5 editions: "ran on dd/mm";
   - a second item on one deal in the same edition: "same deal as <id>", the higher-ranked one runs;
   - a Corporate item with no Saudi-listed company, no state body or state company, and a company the
     team has never run: "no past item on this company".
   Test on the history, 15 Dec 2026: of 980 published items it would have left out 35 (3.6%).

---

## C. Triage

- Order: every item is tested in this order, and the first match decides:
  1. C6 (red line).
  2. C7 (war).
  3. C4 (estimated results).
  4. C1.16 paid press release (tested first among the C1 items, as WRITERS.md runs it).
  5. C1 exceptions (the list that runs).
  6. C1 out list.
  7. C3 (MoUs and penalties).
  8. C2 (included types).
  9. C5 (Economic or Corporate placement).
  10. Type not listed (C5 end).
- C6 and C7 override any include rule.
- Outcomes of this order Saad confirmed (9 Dec 2026): an exchange suspension filed as a routine
  exchange notice is left out; a major shareholder's stake change is left out; a capital cut
  that cancels bought-back shares runs. A C7 rule 1 match (war only as backdrop) does not end
  the test; the item goes on to step 3.
- A C6 hit removes the whole item; the news Doc notes it.

### C1. News types that are left out, and the exceptions that run
Left out, each with its type as the reason on the Left out list:
1. Market wrap-ups: index closes, 52-week lows, the daily negotiated-deals list, weekly market
   value or traded value, major shareholder stake changes, ex-dividend lists, commodity or
   crypto prices.
2. Fund rankings and fund, ETF or REIT filings.
3. Index weight-only changes.
4. Foreign news with no Saudi link.
5. Board, CEO or committee appointments and resignations.
6. Dividend announcements and dividend policies, any company, Aramco and big banks included.
   Example: "Al Rajhi Bank declares SAR 1.00 per share dividend" is left out.
7. Sukuk return-payment notices and missed-payment notices.
8. Share buybacks, employee share plans.
9. Interviews or outlook pieces with no new figure. Example: a SABIC CEO interview on "the
   importance of new solutions" is left out.
10. Notices of when a company will announce results.
11. Results themselves (they go in the Results table, not the news).
12. Bonus shares, including a capital increase by bonus shares (they go in the calendar).
13. Routine exchange notices, broker notes, analyst views, correction notices on their own,
    routine invitations to shareholder meetings.
14. Sharia compliance reports.
15. Court and legal news: rulings, lawsuits, claims, enforcement orders, liquidation cases, with or without a SAR amount
    (Atif, 22 Dec 2026; replaces the 7 Dec rule that ran rulings and claims). The team ran 6 of about 22 such stories
    filed on Tadawul from 15 Jul to 13 Dec 2026. Listed on the Left out list; runs only when the team asks (G3).
16. Paid press releases (marked as paid or sponsored content on the source), whatever they announce
    (Saad, 11 Dec 2026 12:03 AM PKT). Reason on the Left out list: "paid press release". Tested
    first, before the exceptions below: a paid name change, rating, sukuk or capital item is still out.
17. New or draft market-wide rules of the Capital Market Authority (Atif, 22 Dec 2026): none of the 3 found after 5 Oct
    2026 ran. CMA statistics and approvals for one listed company are not in this item. Runs only when the team asks (G3).
Items 15 and 17, C2 items 1 and 2: checked in code by dmw/news/type_check.py, whatever the triage says.
The weekly foreign flows and ownership items are never a market wrap-up (item 1): C2 item 1 decides.

These run in Corporate, as exceptions to the list above:
1. MSCI and FTSE Russell additions, removals and size moves of Saudi stocks. Example: MSCI
   removes ADES from the Global Standard Index.
2. Sukuk and bond issue plans, prospectuses, completed issues and securitizations. Example: Al
   Rajhi Bank completes a USD 600.0 mn Tier 2 sukuk.
3. A boss's comment that gives a new figure (backlog, guidance, capex, target). Example:
   Arabian Drilling's CFO raises 2026 capex to SAR 750.0 mn to 800.0 mn.
4. A move from Nomu to the Main Market: board approval, application and first trading day each
   run. B5 still blocks a repeat of the same step. Example: Ladun moves to TASI.
5. Credit ratings from rating agencies (these are not analyst views): new ratings, upgrades,
   downgrades, outlook changes and affirmations. Example: Moody's downgrades Al-Etihad
   Cooperative Insurance to B1.
6. Name changes: a listed company's own new name or a subsidiary rename. Examples: Al Kuzama to
   Ethrad Trading; an Al-Babtain subsidiary to FERROSOL.
7. (Retired 22 Dec 2026: court cases are out list item 15.)
8. Capital changes: a listed company's own capital increase, rights issue or capital cut runs
   as a normal Corporate item. A capital increase by bonus shares is not one of these; it stays
   out (out list item 12). A capital item that is really about a deal or a subsidiary
   follows the deal rules in C2 instead.

### C2. Included types and their section
Order inside each section is set in D, not here.
1. Weekly foreign flows (Monday) and non-institutional foreign ownership (Tuesday, Wednesday):
   Corporate, slot 1 (the first Corporate item). Mandatory: found and not run yet, the writing gate fails until it is
   written (22 Dec 2026: it was left out as a market wrap-up). By Tuesday with none run, the run raises an alert.
2. Official macro data (PMI, GDP, CPI, budget, SAMA monthly money supply, credit and deposits,
   GASTAT), ministry or authority sector statistics, regulator or ministry action, OPEC+
   decisions and Saudi holdings of US Treasuries: Economic candidates, ranked by C5's topic
   order. Extras go to Corporate. SAMA and GASTAT data reach the run only as Argaam, Zawya or Arab
   News items (B2; Saad, 12 Dec 2026). Not included: the types C5 lists as never Economic and the
   SAMA series C5 does not count; those are Left out.
   - A regulator or ministry action about one named company (a license, an approval, a
     contract award to it) is Corporate under items 3 and 6. Item 2 covers market-wide action
     only.
3. Contracts, awards and work orders: Corporate.
4. Credit facilities and other financing: Corporate.
5. M&A, stakes, asset sales and leases, PIF and giga-project companies: Corporate.
6. Also Corporate: business expansion, showrooms, branches and openings; tax, Zakat and tariff
   impact; projects; joint ventures and partnerships; updates on an earlier announcement;
   disposals; licenses and regulatory approvals; terminations or cancellations; oil and gas;
   PIF; board-approved strategy plans; IPO plans; incidents such as fires.
7. Also Corporate, set in other branches: boss comments with a new figure, credit ratings, MSCI
   and FTSE changes, sukuk issues, name changes, Nomu moves, own capital changes
   (all C1); MoUs and penalties (C3).
- Example: "SAL Zones signs SAR 2.5 bn credit facility with SAB" runs in Corporate.

### C3. MoUs and penalties
1. Tax or regulatory penalty, fine or suspension on a listed name: runs as a normal Corporate
   item.
2. A company's MoU, letter of intent or cooperation deal, with or without a value: runs as a
   normal Corporate item. An MoU between governments is Left out (C5).
3. No question to Saad.

### C4. Estimated results
1. IF a filing is "estimated financial results": Left out, reason "estimated results"; the
   news Doc notes the company reported. No message to Saad.

### C5. Economic or Corporate
- Economic: macro and statistical data, regulator or ministry action, sector-wide statistics
  (incl. banks' pre-Zakat profit, cement sales), OPEC+ decisions. Ministry items (except an action about one
  named company, which is Corporate, C2 item 2) stay Economic
  even when a ministry signs or awards.
- Corporate: a company or project story, listed or not, of a type C1 to C3 include.
- Never Economic: MoUs between governments, royal calls and visits, foreign reserves, remittances, port
  throughput, weekly POS, OPEC / IEA forecasts. These go to the Left out list.
- SAMA monthly data: only money supply, credit and deposits count (topic 4, banking and money).
  One exception: banks' pre-Zakat profit counts (topic 5, sector statistics). Every other SAMA
  monthly series is Left out, reason "SAMA series not used".
- Company MoUs run under C3. An MoU between governments is Left out.
- Saudi holdings of US Treasuries: Economic, topic 3 (trade and foreign investment), even though
  foreign reserves are never Economic. Example: holdings fell USD 120.0 mn MoM to USD 142.4 bn.
- Topic order for the 2 Economic slots:
  1. Real economy (GDP, PMI, inflation, housing, energy), regulator or ministry actions, OPEC+
     decisions. Energy means official oil and gas output data; crude output is topic 1. Daily oil
     prices stay out (C1).
  2. Budget and government debt.
  3. Trade and foreign investment.
  4. Banking and money.
  5. Sector statistics.
1. IF unsure whether a national-level statement is Economic: treat it as Economic. It competes
   for the 2 slots by the topic order; IF it loses: it stays in Economic in the drafts only (rule 3).
2. Economic holds exactly 2 items. IF there are fewer than 2 candidates: run only what exists;
   the news Doc notes it.
3. Every Economic item goes in the Economic section of the drafts (ANB Rough Draft tab, DMW Write
   Up), in D1 order. The final (the deck) runs only the top two; the rest are left out of the final.
   An Economic item never runs in Corporate (Saad, 17 Dec 2026).
4. Which 2 win: the topic order above. Same topic: the newer release wins.
   Example: GDP and a housing index beat a banking statistic; the banking statistic runs in
   Corporate.
5. IF an item's type is named in none of C1 to C5: Left out, reason "type not listed", shown
   in the news Doc. This test comes last.

### C6. The red line: criticism of Saudi Arabia
- Tested first on every item, before C1 to C5, and overrides any include rule. Absolute rule,
  no exception.
1. IF an article, sentence or quote criticizes Saudi Arabia, its government, leadership or
   policies: the whole item is left out; the news Doc notes it.
2. Straight reports of events that hit Saudi Arabia are not criticism.
3. IF an item makes unconfirmed claims of damage to Saudi facilities: the whole item is left
   out; the news Doc notes it.
4. IF in doubt: leave it out and message Saad.

### C7. War and conflict
- Tested second, after C6 and before C1 to C5, and overrides any include rule.
1. IF war is named only as backdrop to an economic or company story: the story may run; the war
   is mentioned attributed and neutral.
2. ELSE IF the item is a standalone war-event report with no market or company angle: out.

---

### C9. Writing gate: every drafted item, mandatory (Saad, 17 Dec 2026)

"this need to be done for any item drafted; mandatory rule; if this rule fails, stop the entire dmw run and keeping
trying it until fixed".
1. Every item marked "in" in items.csv is checked by dmw/news/writing_gate.py against the published finals (history DB,
   example=1) and Saad's own edits to past drafts. Rules and their measured rates are in the script's header; run
   `python3 dmw/news/writing_gate.py backtest` for the numbers.
2. One failing item stops the run. dmw_run.py writing_gate(): rank.py is not run (and refuses to run, exit 3), the
   rewrite stage (dmw/ops/prompts/rewrite.md) fixes the items in writing-gate.txt, the gate runs again; at most
   3 rewrites, an alert on each one, then only the items that still fail are left out (triage "left out", reason "held: ...") and the
   rest goes on (Atif, 23 Dec 2026: "yes"; before: no limit). No item passes by going to final-check.txt.
3. Why (backtest, 17 Dec 2026): the 15 Dec drafts kept a median of about 55% of their words after Saad's edit; 9 of 18
   ran. His edits: date of the act cut (4 of 5), Argaam replaced by the company's Tadawul filing (4 of 9; no Tadawul
   announcement had been read that day), figures to one decimal, background cut. The gate fails 18 of the 24 items
   drafted that day and 4 of 20 on 17 Dec (two twins on the Arana signing, two act dates).
4. Measured cost: 10.5% of the finals published since 15 Nov 2026 would fail it (length 4.0%, house form 3.2%,
   opening 2.8%, date 1.2%); those finals broke the house form or the type's range. A rule whose rate on recent
   finals rises above 5% is reviewed with Saad, not loosened by the run.
5. Every draft/final pair Saad sends adds to the rules: a new edit he makes twice is proposed as a rule.
6. Percentages: no rule against N.0%. Saad asked for "35%" (17 Dec 2026), then withdrew it because the finals write N.0%
   (56 of 81 whole percentages in November, 30 of 31 in December); WRITERS.md step 5 "one decimal" applies to percentages.
7. Learned from the filings (dmw/news/learn_pairs.py, 17 Dec 2026): 476 Tadawul filings read for the 344 Tadawul-sourced
   finals since 15 Jul 2026; 340 paired (checked by hand), 4 unpaired (3 without a company code). Rules learned on the
   pairs to 21 Oct and held out on the 171 from 22 Oct; a rule stays only if it fails at most 5% of the held-out finals.
   - cut (filing had it, finals cut it): Hijri dates (339 filings, kept 2), "no related parties" (179, kept 0), a
     related party (88, kept 4), the date of the act (339, kept 14). Held out: 2 of 171 fail (1.2%).
   - keep (when the source has it): bank_facility value (31 of 31), contract_award impact timing (16 of 16). Held out: 0.
   - Not rules (failed the hold-out): contract_signed counterparty (93% kept, 8% held-out fails), duration (17%),
     impact timing (21%); contract_award value (29%).
   - What a final keeps of its filing: a median 12% of its words and 9% of its figures; 90 of 340 finals carry a figure
     not in the filing (sums, conversions, rounding).
8. Drafting backtest (17 Dec 2026): 30 held-out filings across 9 Corporate types redrafted blind (filing, WRITERS.md and 4
   pre-22 Oct finals of the type only), scored against the published finals: gate 30 of 30 pass; facts agreement median
   1.00 (21 of 30 identical fact sets); the final's figures kept median 100% (22 of 28 all); the final's content words
   in the draft median 81% (15 Dec run drafts: about 55%); drafts 17% longer. Gaps: finals keep the company's stated
   reason or strategy line (MoU, tariff/tax items: 54-64% word overlap), tag a listed counterparty's ticker, and write
   tariff/tax items as "X announced the expected impact ..."; drafts add duration or VAT the final cut.
9. The two drafting gaps, measured (17 Dec 2026, Saad: "Add the strategy line and counterparty ticker gaps to the gate"):
   - cp_ticker (rule): a listed company named as the other party is tagged with its ticker on first mention in 101 of 113
     mentions in the finals; the rule fails 6 of 1,113 finals (0.5%) and 1 of 248 since 15 Nov. It catches the Meyar
     redraft above. "Riyad Bank Saudi Arabia PMI" (a series name) is exempt.
   - Strategy line (not a rule): when the filing states a strategy or reason ("as part of its strategy", "aims to", "in
     line with"), the final keeps it in 19 of 74 pairs to 21 Oct and 15 of 74 from 22 Oct (20-26%). Requiring it would
     fail about three in four finals; the three redrafts that missed it were the exception.

## D. Ranking

### D1. Economic: which two run and in what order
1. Exactly 2 Economic items run. IF there are fewer than 2 candidates: run only what exists;
   the news Doc notes it.
2. Which 2 and which goes first both follow C5's topic order: 1 real economy (GDP, PMI,
   inflation, housing, energy), regulator or ministry actions, OPEC+ decisions; 2 budget and
   government debt; 3 trade and foreign investment (incl. US Treasury holdings); 4 banking and
   money; 5 sector statistics.
3. Same topic: the newer release goes first (a reprint counts from its first publication, B3.4). IF the source shows no publish time (date only), the
   one higher on the source page goes first (Saad, 11 Dec 2026 12:04 AM PKT). Same in D2.
4. Economic items after the top two stay in Economic in the drafts and are left out of the final
   deck; they never move to Corporate (C5.3; Saad, 17 Dec 2026).
- Example: a construction PMI and GASTAT crude output are both topic 1 (crude output is
  energy), so the newer release goes first.

### D2. Corporate order
- Rating outlook changes go in the ratings group; a court item the team asks for goes in group 3. An item that fits two groups goes in the higher group.
- USD values are ranked at USD 1 = SAR 3.75, for ordering only; never printed.
- "The day before the edition" means the previous session.
Groups, top to bottom:
1. Foreign flows and ownership.
2. MSCI and FTSE index changes.
3. News that can move earnings or value: contracts and awards, M&A and stake deals, asset sales
   and leases, guidance or bosses' comments with a figure, tax or tariff impact with a figure,
   suspensions and penalties, terminations.
4. Capital events: own capital changes, rating upgrades, downgrades and new ratings, sukuk, IPO
   plans, Nomu moves.
5. Slow news: projects, JVs and partnerships, MoUs, strategy plans, business expansion and
   openings, licenses and approvals, ratings affirmed.
6. Routine: updates on earlier news, name changes, other events, then financing last.

Within a group:
0. Companies on the coverage list (dmw/data/coverage.csv) first (Saad, 14 Dec 2026). History
   DB: a covered company ran ahead of an uncovered one in 70% of pairs, 81% of same-type pairs, and
   63% even when the covered item had the smaller value. Scored on all 104 editions, "group, then
   coverage, then size" matches 65.4% of published pairs against 63.8% for "group, then size".
   Then, among covered and among uncovered items separately:
1. Items with a SAR value first, largest SAR value first (USD at 3.75). Market cap is NOT used: the
   earlier "value divided by market cap" rule was added in error (Saad, 14 Dec 2026). History DB
   check, 104 editions: within contracts the larger value ran first in 121 of 172 pairs, within bank
   facilities 25 of 32, contract against land/asset sale 63 of 91.
2. Items with no SAR value next, newest publish time first.
- Across groups the history agrees with the group order: contracts before bank facilities 166 to 17,
  MoUs before bank facilities 32 to 4; SIDF financing ran last or second to last in 4 of 5 editions.
- Example, 15 Dec 2026 edition: flows, KEC land sale SAR 692.3 mn, Saleh Al Rashed SAR 350.0 mn,
  Shalfa SAR 24.9 mn (group 3), Taiba MoU with SAR 152.0 mn sales value, then PIF framework
  agreements with no value (group 5), SIIG SIDF financing (group 6).

---

## E. TASI bullet

### E1. TASI figures: sources
Sources, all on saudiexchange.sa; the values used are saved each day as CSV in the archive:
1. Detailed Daily report (Reports-v2/DetailedDaily_en.html): TASI close, points, %, value
   traded, top gainers and losers, every company's % change and market cap.
2. Daily Financial Indicators (Reports-v2/DailyFinancialIndicators_en.html): each company's
   sector, market P/E and P/B.
3. Market summary page:
   saudiexchange.sa/wps/portal/saudiexchange/ourmarkets/main-market-watch/marketsummary?locale=en
   - Used only to cross-check the TASI close (Saad, 13 Dec 2026): the run saves the TASI tile's
     close and compares it with the Detailed Daily close. A difference over 0.005 is a message to
     Saad, not a stop; the Detailed Daily figure stays. Nothing else is copied from this page:
     sector 1D and YTD come from the sector CSVs (below; Saad, 11 Dec 2026 12:11 AM PKT).
   - Read from 7:15 PKT, before the Riyadh open (12:00 PKT), so it still shows the previous
     session.
   - Sector tables (Top Performers and Top Laggards, Sectors): Tadawul's Indices Performance
     page (main-market-watch/indices-performance), one sector at a time from its dropdown,
     read before the open. Its Index Level (Last Close) goes into the sector CSV. 1D and YTD
     are worked out from the sector CSV and rounded once to 1 dp, like companies (B4.4; Saad,
     11 Dec 2026 12:11 AM PKT). The page's own % figures are not used.
   - No tile check against the Detailed Daily report: each day's figures are appended to the
     dated history CSVs, so the date is set at the pull (Saad, 9 Dec 2026). The market date
     check on the two reports (items 1 and 2, below) still applies.
4. Company list (Atif, 22 Dec 2026): dmw/data/companies.csv updates itself every Sunday run, after the finals are out (or on
   the next run when a Sunday was missed). Source: the Key Constituents table of the TASI and Nomu index pages (symbol, full
   name, sector) and the Detailed Daily report of both markets (trading name), EN and AR. Code: dmw/data/update_companies.py;
   stage dmw/ops/prompts/company_list.md; by hand dmw_run.py --only companies.
   - Names are Tadawul's exact spelling, across the backend ("Align with Tadawul regarding names across the backend"). Two
     exceptions: the "*" flag after a trading name is dropped, and a Persian kaf or yeh is typed as the Arabic letter.
   - New code: added, ALERT for its Bloomberg ticker. Changed name, sector or market: updated. A changed trading name also
     changes dmw/data/coverage.csv. Tickers and ISINs are never touched.
   - Code gone: logged, ALERT; still gone at the next weekly read: Market Type "Delisted". The row is never deleted.
   - Every change is a line in companies_history.csv. A page not loaded, a report of another date, a copy that differs from
     the page, or more than 20 changes: nothing is written, ALERT. Never a team file.
   - Arabic company names in the slide 3 company tables (Top Performers, Top Laggards, Value
     and Volume Leaders): Tadawul's Arabic Detailed Daily report (DetailedDaily_ar.html, from
     the Market Reports page opened in Arabic), names copied as printed. Each row is matched
     to its English Detailed Daily row by list and position; the printed close and % must be
     the same in both, else TK (Saad, 10 Dec 2026). If that report is missing or not yet on the market
     date, the name comes from dmw/data/companies.csv "Short Name - Arabic" by company code, never TK
     (Saad, 13 Dec 2026).
   - Arabic sector names in the slide 3 sector tables: the same Indices Performance page with
     the site switched to Arabic, names as printed, matched to the English row by index code
     (Saad, 10 Dec 2026).

- "TASI figures" means everything read from the Detailed Daily report and the market summary
  page: the TASI bullet, sectors, top gainers and losers, and the Tadawul parts of slide 1.
  (D2 does not use market caps, so a TK day does not affect the news order.)

Market date check (both Tadawul reports, items 1 and 2):
1. IF either report's market date is not the previous session: TASI figures stay TK and the
   run messages Saad.
2. ELSE: use the report.

Value traded change (a calculation B4.4 lists):
- % change = the latest session's Value Traded / the Value Traded of the session before it
  - 1, both from the TASI CSV (dmw/data/market/TASI.csv, B4.4). Matches the history DB on 100
  of 100 editions (Saad, 9 Dec 2026).

Other rules:
- Every value read is kept for good in the archive as CSV (source, page, time read, value), by
  market date. Pages are not kept (glossary "Archive", Saad, 10 Dec 2026).
- The TASI bullet and slide 1 use the same fetched figures.
1. IF Saudi Exchange cannot be reached after the R3.3 tries: message Saad at once. There is no secondary source: the
   TASI figures stay TK until Tadawul is reachable again.

### E2. Which companies and sector
- Source: the slide 3 tables the run has already filled. Companies from "Top Performers -
  Companies" (up day) or "Top Laggards - Companies" (down day); sector from "Top Performers -
  Sectors" or "Top Laggards - Sectors". Never a second read of the reports (Saad, 9 Dec 2026).
1. IF TASI is up: three top gainers.
2. ELSE IF TASI is down: three top laggards.
3. ELSE IF TASI is flat (shows 0.0%): follow the points change. Points up: gainers. Points
   down: laggards. Exactly 0.0 points: gainers.
   Example: TASI shows 0.0% and -1.7 points: laggards.
- Always exactly 3 stocks. IF more than 3 tie: take the first 3 in Tadawul's table order.
- Main Market only. Tadawul's table decides, not a team mapping file. REITs count like any stock.
- Order: as in Tadawul's report. The % shown is the B4.4 company % change, rounded once. "Each"
  wording only when the shown figures are equal. Example: AMANA 9.92% then CGS 9.89%, both shown
  9.9% each.

Sector:
1. The top mover among the 22 sectors (TASI50, cap indices, IPO, MSCI 30 excluded): the top
   gainer on an up day, the top decliner on a down day. "0.0%" means it rounds to 0.0 at 1
   decimal.
2. IF two sectors tie on the displayed %: name both.

### E3. TASI bullet wording
- Verbs follow the size of the move, in up/down pairs, using the figure as shown (1 decimal).
  The same bands apply to the TASI opening, the sector and the companies (Saad, 9 Dec 2026):
  | Move | First verb (TASI, 1st company) | "which ..." verb (2nd/3rd company) | Sector form |
  |---|---|---|---|
  | under 1.0% | edged up / edged down | inched up / inched down | edging up / edging down |
  | 1.0% to under 5.0% | rose / fell | increased / decreased | rising / falling |
  | 5.0% to under 9.5% | jumped / slumped | climbed / dropped | jumping / slumping |
  | 9.5% to 10.0% | surged / plunged | soared / tumbled | surging / plunging |
  The "which ..." verb differs from the first verb so no verb repeats in one sentence.
- Companies: "Among the top gainers/laggards, A [verb] X%, followed by B and C, which [verb]
  Y% and Z%, respectively." IF B and C fall in different bands: B joins A under A's verb and C
  gets its own: "A and B surged 10.0% and 9.0%, respectively, followed by C, which increased 4.6%."
  (6 Dec 2026 figures; Saad, 9 Dec 2026).
- Opening: "TASI [verb] X% (N points) to close at N." The down day keeps the minus on points,
  e.g. "TASI edged down 0.7% (-76.8 points) to close at 10,283.96." (Saad, 9 Dec 2026).
- Flat day (TASI shows 0.0%): "TASI closed flat at N (N points)." with the minus kept, e.g.
  "TASI closed flat at 10,779.96 (-1.7 points)." No % and no band verb (Saad, 9 Dec 2026).
- Exactly 0.0 points: "TASI closed unchanged at N." (Saad, 9 Dec 2026).
- Trading value sentence: "Trading value increased X% compared with the previous session." /
  "Trading value decreased X% compared with the previous session." No "by" (Atif, 23 Dec 2026: 27 of the last 30 finals leave it out), always
  "compared with" (Saad, 9 Dec 2026).
- Sector sentence (after the trading value sentence): "The [sector] sector was the top gainer,
  [sector verb] X%." on an up day, "... was the top laggard, [sector verb] X%." on a down day.
  The sector is Tadawul's full sector name. Two tied sectors: "The A and B sectors were the top
  laggards, falling X%." A tie means the same figure as shown (1 dp), not as Tadawul prints it
  (2 dp): 13 Dec 2026 edition, Consumer Services 1.54% and Household & Personal Products 1.47% both
  show 1.5%, so both are named (Saad, 10 Dec 2026 8:50 PM PKT). Example, 9 Dec 2026: "The Food & Beverages sector was the top laggard,
  falling 2.1%." History DB: last 30 editions all use this frame.
- Company names in the bullet: Long Name - English + Bloomberg ticker from dmw/data/companies.csv,
  e.g. "Saudi Cable Co. (SCACO AB)". History DB: 100 of 100 (Saad, 9 Dec 2026).
- The bullet ends with the credit "(Tadawul)". History DB: 99 of 100.
- Sentence order: opening, trading value, sector, companies, credit.

---

## F. Global bullet

### F1. What each day covers
1. Sunday: the latest US session not yet reported (normally Friday's close) + Asia Friday close
   (no "morning").
2. Monday: Asia only.
3. Tuesday to Thursday: prior US close + that morning's Asia.
4. IF the latest US session is the one the previous edition already reported: Asia only.
- A market had no session (is closed) when the date is on that exchange's own holiday list (F4).

### F2. Where the lede sentence comes from
- Reuters is the only source, on reuters.com or, when it refuses the page, word for word on whtc.com or wincountry.com (2 below). Never Bloomberg or any other agency. Credit is always
  "(Reuters)".
1. The Reuters stories on reuters.com, read in the browser: the US close story (from reuters.com/markets/us/) for the US
   sentence, and the Asia markets story at 9:30 AM PKT (A2b) for the Asia sentence. The lede is copied word for word and
   saved with dmw/readers/save_extract.py. The US index moves come from Yahoo (F4).
   The Reuters "Trading Day" newsletter in Gmail is no longer used (Atif, 22 Dec 2026: "depreciate this rule").
   Pages that refuse the browser are not worked around.
2. IF the story does not open there: the same Reuters story on whtc.com, then wincountry.com, the only two other sites approved (Atif, 23 Dec
   2026: "approved", for the US/Asia bullet in all runs). It must open with a Reuters dateline, "CITY, Mon DD (Reuters)", of the session needed;
   the lede is copied from it word for word. Their addresses keep an old headline, so go by the dateline and lede, not the address.
   The credit stays "(Reuters)". No other copy is used (Saad, 13 Dec 2026: gvwire.com and virginiabusiness.com are removed).
3. IF none of them can be read, US story only: its headline on reuters.com/markets/us/ is the saved sentence. Else TK.
- A TK US lede gets one retry at the next set of decks. The Asia lede is read once at 9:30 and
  never re-read (A2b; Saad, 10 Dec 2026 10:34 PM PKT).

- The Asia sentence keeps the house form (history: 99 of 100 finals open "Asian ..."): it opens
  "Asian stocks", then the direction, then "on <edition weekday> morning" (Sunday edition: "on
  Friday", no "morning"), then the reason clause from the Reuters lede. Only the reason clause is
  Reuters wording. Check: dmw/lib/global_bullet.py check_asia_sentence() runs before every publish.
- The US sentence opens "U.S. stocks" (history: 58 of 79; Saad 10 Dec flagged the other openings),
  then "closed higher" / "closed lower" / "closed mixed" from the US figures (all up / all down /
  different), then "on <US session weekday>,", then the reason clause from the Reuters lede.
  Example: Reuters "Wall Street ended a choppy session on Wednesday broadly flat, after ..." with
  Nasdaq and S&P 500 up, Dow down -> "U.S. stocks closed mixed on Wednesday, after ...".
  Checks: check_us_opening(), check_us_sentence(). Built by global_bullet.en().
- The reason clause may drop words from the saved Reuters lede; it adds none, moves none, and has
  no number the lede lacks. Check: check_reuters_clause() at every build; a miss is an ALERT to
  Saad and the bullet still fills (ported from the old run's check, 14 Dec 2026).
- IF the Asia reason clause repeats a fact already in the US sentence: that part is removed (only
  the new part stays; nothing new = no reason clause). Example 10 Dec: "after the US Federal Reserve
  hiked interest rates as expected and AI chipmaker Nvidia released a delayed quarterly report" ->
  "after AI chipmaker Nvidia released a delayed quarterly report". Check: check_asia_repeat().
- The direction word comes from the index figures in the line (after F4 swaps), never from the
  Reuters wording: all up = "rose", all down = "fell", different directions = "were mixed" (F6).
  History: 0 of 45 MSCI Asia Pacific bullets put a "mixed" lede over one-way figures.
  Example: Reuters "Stocks were mixed in Asian trading on Thursday after ...", figures CSI 300,
  Nikkei 225, MSCI Asia Pacific all up -> "Asian stocks rose on Thursday morning after ...".

### F3. Which Reuters version
1. Asia: the latest Asia-session update.
2. US: the version whose lede opens "U.S. stocks", "U.S. stock indexes" or "Wall Street".
3. IF no US version does: the newest version, noted in the news Doc. No message.

### F4. Index figures
- The Global bullet and slide 3 each keep their own source. IF the same index differs by more
  than 0.05 points between them: the news Doc notes it.
- The Reuters story does not always carry every index, so figures come from quote pages.
- Source order for each index: Yahoo first, then the Reuters quote page, then Investing.com.
  Copy the % as the page shows it.
1. Sources are tried in order. A source that cannot be read, or shows a date other than the
   session needed, is skipped.
2. The first source that shows the session needed is used.
3. IF the session date is on the exchange's holiday list: that market had no session.
4. IF it is not a holiday and no source shows the session needed: that index is TK.
- Holiday lists: each exchange's own published calendar, saved by the run once a year, like the
  Tadawul list (A1): JPX (jpx.co.jp/english/corporate/about-jpx/calendar/) for Nikkei 225, HKEX
  (hkex.com.hk trading calendar and holiday schedule) for Hang Seng, Shanghai Stock Exchange
  (english.sse.com.cn/start/trading/schedule/) for CSI 300, NYSE for the US indices. Exchange
  closures are used, not national holidays. Saved in dmw/data/exchange_holidays.csv (exchange, date, name,
  source); an exchange with no rows for the year closes nothing, so a missing figure is TK (13 Dec 2026, audit B-13).
- The run saves each quote value it used, with the source and time read, to the day's archive as CSV.

| Index | Yahoo (primary) | Reuters (secondary) | Investing.com (tertiary) |
|---|---|---|---|
| Nikkei 225 | finance.yahoo.com/quote/%5EN225/ | reuters.com/markets/quote/.N225/ | investing.com/indices/japan-ni225 |
| Hang Seng | finance.yahoo.com/quote/%5EHSI/ | reuters.com/markets/quote/.HSI/ | investing.com/indices/hang-sen-40 |
| CSI 300 | finance.yahoo.com/quote/000300.SS/ | reuters.com/markets/quote/.CSI000300/ | investing.com/indices/csi300 |
| MSCI AC Asia Pacific | finance.yahoo.com/quote/%5E302000-USD-STRD/ | reuters.com/markets/quote/.dMIAP00000PUS/ (end of day only) | investing.com/indices/msci-ac-asia-pacific |
| S&P 500 | finance.yahoo.com/quote/%5EGSPC/ | reuters.com/markets/quote/.SPX/ | investing.com/indices/us-spx-500 |
| Nasdaq | finance.yahoo.com/quote/%5EIXIC/ | reuters.com/markets/quote/.IXIC/ | investing.com/indices/nasdaq-composite |
| Dow Jones | finance.yahoo.com/quote/%5EDJI/ | reuters.com/markets/quote/.DJI/ | investing.com/indices/us-30 |

- MSCI Asia Pacific in this file means MSCI AC Asia Pacific (broad, Japan included). Its
  Reuters page is end of day only (no morning figure).
- Saved list: this table. The run uses only these links and reports any that break.
- OPEN: whether the run's own browser window can read the price and % on the Reuters quote
  pages. Confirmed at the first live run.

Asia:
- Always exactly 3 indices, except when two markets had no session (rule 1).
1. IF one of the 3 Asian markets had no session: MSCI Asia Pacific takes its place.
   IF two had no session: MSCI Asia Pacific joins the one that traded (2 indices). Example: 1
   Oct, China and Hong Kong closed: Nikkei 225 and MSCI Asia Pacific.
2. Which 3: by default Nikkei 225, Hang Seng, CSI 300.
3. IF one of the three moves the other way from the other two AND MSCI Asia Pacific moves with
   the two: drop the odd one and use MSCI Asia Pacific. The line then reads one way. Skipped
   when MSCI Asia Pacific is already in the line.
4. ELSE: the default three ("mixed" if they differ, F6).

### F5. An index that moved 0.05% or less
1. IF an index's move, rounded once to 2 decimals, is 0.05% or less and not 0.00%: show it with 2
   decimals. IF it is the only index in its direction: "<verb> marginally by 0.01%" (history 23 Jul:
   "while the Dow Jones dropped marginally by 0.01%"). IF it shares its direction with others: it
   stays in the shared list, no "marginally" (history 3 Dec: "fell 0.4% and 0.04%, respectively").
   Keep all indices.
2. IF it moved exactly 0.00%: it "was flat".
- Never print 0.0%. No dropping, no "mostly".
- History: 12 finals print a 2-decimal move (3 of them 0.05%); 5 use "marginally".
- Check: dmw/lib/global_bullet.py check_small_moves() runs before every publish.

### F6. Order of indices
1. IF the indices move in different directions: the direction holding the biggest single move goes
   first, then the other direction, then flat (exactly 0.00%) (Saad, 10 Dec 2026; history: largest
   move first fits 32 of 42 mixed lines, up first 27 of 42).
2. Within a direction: largest move first.
3. IF the indices move in different directions: the line says "mixed".
- Examples: "Asian stocks were mixed. The Nikkei 225 rose 1.7%, while the Hang Seng and CSI 300
  fell 0.8% and 0.2%, respectively." / "... The Hang Seng fell 1.2%, while the Nikkei 225 and CSI 300
  rose 0.3% and 0.1%, respectively."
- Check: dmw/lib/global_bullet.py mixed_order(), used by en() and ar().

---

## G. The pick

### G1. No pick card
1. No pick card goes out. The run decides which news runs, the order and every other choice on
   its own, by sections C and D. Saad is not asked.
- Saad's say comes in the 9:30 to 10:00 review and the final review (A2b).

### G2. The run's list
1. Economic: the items chosen by D1.
2. Corporate: every item that passes C, in D2 order.
- Where the list stops is set by room on the page (H3), not by a fixed count.

### G3. Saad's changes
1. In the 9:35 to 10:00 review and the final review (A2b): Saad makes changes himself or asks
   the run. The run applies what he asks, and the next Desktop copy carries it.
- The run builds on Saad's Desktop file from 10:00 (A2b).
- Saad asks for changes in the run's chat thread (A2b).
- A court or CMA rules item (C1 items 15, 17) the team asks for: triage "in", reason "team: " and the exact words of its line in
  changes.txt. The code checks those words are there.

---

## H. Decks

### H1. Two inputs disagree
- Each row has one source, named in dmw/data/SOURCES.csv (Saad's calls, 10 Dec 2026: Bloomberg Excel
  for commodities, MSCI, P/E, SAIBOR and Lebanon; the Bahrain exchange site over Bloomberg; Yahoo
  only where it matches the Excel).
1. IF a second source differs: the SOURCES.csv source wins; the log notes the other value. No TK,
   no message.

### H2. Technicals late or missing
Cut: the run does not do this.

### H3. Not enough room
1. Corporate fills slide 1 to the bottom margin, then slide 2 to its bottom margin, in D2
   order, so no white space is left behind.
2. Economic always holds the items D1 picks (2, unless fewer exist).
3. IF slide 2 is full: the lowest-ranked Corporate items go to the Left out list, reason "no
   room". No question.
4. Calendar rows and Results table rows are never cut for room, and no font is ever shrunk
   (Saad, 11 Dec 2026 12:11 AM PKT). Room for them comes out of Corporate (rule 3).

### H4. Slide 3 carry-over
1. IF a row's market has not traded since the last edition (weekend, holiday), and that is proved by the exchange's own holiday
   list, nothing else (Atif, 23 Dec 2026: "yes"; without a list the row is "?"): the row shows the last close and last day change exactly as the source gives
   them (B4).
2. Monday: only rows for markets that did not trade repeat. Gulf rows update (they trade on
   Sunday). Not flagged.
3. Other days: carried rows are kept, and the news Doc lists them with "no new close since
   <date>". No flag on the slide, no question.
4. A row that was not read, or whose read was refused, is TK. It never shows the older close and its old change (Atif, 23 Dec
   2026: FTSE, DAX, Nikkei, Shanghai, Hang Seng, KSE and BHBX showed closes of 21 or 17 Dec as the day's).

### H5. Slide 3 name too wide
- No row in any table on slides 1 to 3 ever wraps to a second line (Saad, 9 Dec 2026).
1. Company names are Tadawul's trading names, copied as Tadawul publishes them (E1). Never a
   hand-made short name.
2. Text is never shrunk to fit (Saad, 9 Dec 2026).
3. Sector names are Tadawul's names (E1.3), except two short names (Saad, 9 Dec 2026):
   "Consumer Discretionary Distribution & Retail" is written "Consumer Discretionary";
   "Consumer Staples Distribution & Retail" is written "Consumer Staples".
- The first live run checks the longest names seen so far (29 characters, "A.Saad Moh
  A.Moati Bookstores") against the columns.

---

## I. Results (found up to 10:15, written until 10:30)

### I1. Which filings are results
- Main Market companies only: Nomu, REIT and fund results are out (code: dmw/lib/results_rules.py, used by
  results.py and by the results-day test, so a Nomu, REIT, fund or late filing never makes a results day). The main period is the most
  common period label that day (tie: the later period); a row with any other label is
  "another period".
1. Every actual results filing on Tadawul: quarter, half-year or full year, including companies
   with off-calendar years.
2. Never estimated results (C4).
3. Cut-off: the last sweep (10:15 on a no-results day, 10:30 on a results day, A2b). IF filed
   later: next edition.
- Code: dmw/news/results.py applies I1 to I3 to the saved results extracts and writes
  dmw/news/<edition>/results.csv (10 Dec 2026).

### I2. Results figures
1. Results use the current quarter against the same quarter of the previous year. A half-year
   or full-year filing uses its own period against the same period of the previous year. In a
   quarterly filing the quarter columns are used, never the year-to-date columns.
2. Current and prior net profit and the % change are copied from the Tadawul filing's own
   table cells (B4). Units turned to SAR mn, 1 decimal (house format).
3. Change column (SAR mn) = current - prior, worked out from the rounded figures. This is one
   of the calculations B4.4 allows.
4. Check: the filing's % must fit its own figures once rounding is allowed for. IF it does not
   fit: the row runs as the filing publishes it, and the news Doc notes it. No question, no
   hold.
5. IF the company turned to loss or turned to profit: the % cell is blank.

### I3. Consensus
- Actual above consensus = Beat, below = Miss, whatever the sign; equal = "in line". Bands:
  under 2%, 2% up to under 5%, 5% and over.
- Consensus net profit is given by the team when it is needed, and the run asks for it (Atif, 22 Dec 2026): on a results day
  an ALERT "NEEDED FROM YOU" names the companies, again only when a new one reports. The figures are saved with
  dmw/news/consensus.py set <market date> <code>=<SAR mn>. The Bloomberg Excel's consensus rows are used when it has them.
- Variance % = (current - consensus) / size of consensus, so a Beat is always plus and a Miss
  always minus, also when consensus is a loss (Saad, 11 Dec 2026). This is a calculation B4.4 lists.
1. IF current is above consensus: Beat. IF below: Miss.
2. IF no figure was given for the company: the consensus and
   variance cells are "-".

### I4. Results row order
1. ANB-covered companies first: profits largest first, then covered losses, smallest loss
   first.
2. Then the rest the same way: profits largest first, then losses.
3. Rows for another period go at the end, starred, with a footnote.
- Deck: dmw/output/insert_results.py (Saad's design, 25 Nov 2026): a "Results Announcements" band takes the place
  of Major Corporate News on slide 1; rows that do not fit carry to the top of slide 2 under "(cont.)", then Major
  Corporate News and the calendars. Table look from Saad's results templates (dmw/templates/results/). Names: Tadawul
  trading name and Bloomberg ticker. Arabic deck: companies.csv Long Name - Arabic (history DB: 542 of 604 Arabic
  results rows; audit C-20, 13 Dec 2026).
- Code: dmw/news/results.py writes results.csv in this order (Saad, 11 Dec 2026). History: 40 of 62
  results-day finals follow it exactly.
- Coverage list: dmw/data/coverage.csv, Saad's own list (R1). He sends changes when
  coverage changes. ANB itself sits with "the rest".
- Period labels follow a fixed format, for example 3Q26, 1H26, FY26 (off-calendar years by the
  company's own fiscal year, for example 1Q27). No question.

---

## J. Late news

### J1. Filed during the run
1. News or results found by any sweep up to the last one (10:15, or 10:30 on a results day) go
   through C and join at their D2 rank. No question to Saad (G1).

### J2. Filed after the last sweep
1. It goes to the next edition (A2b). No message to Saad, nothing added to today's files.
2. The final check list names it ("filed 10:14, held for the next edition") so Saad sees it.
   These items are found by the late check at finals, after the last sweep (10:15, or 10:30 on a
   results day; A2b).

---

## K. Finals (checks 10:15 to 10:20, results day 10:30 to 10:35)

### K1. A final check fails
1. Checks run after the last sweep: 10:15 to 10:20 (10:30 to 10:35 on a results day; A2b).
2. What they fix goes in. What they cannot fix goes on the final check list sent with the
   final files.
3. Files go out on time. No message to Saad before the PDFs.

### K2. Arabic does not match English
- Every figure in the Arabic is checked against the English and the source, and every Arabic
  bullet is checked to be the twin of its English bullet.
1. IF they differ: the run rewrites the Arabic from the English and the source figures, then
   checks again.
2. IF it is still off: the bullet goes on the final check list with both texts. No question.

### K3. Where the files go
1. Each Desktop copy (A2b) goes to the Desktop root under fixed names (Saad, 10 Dec 2026),
   YYYYMMDD = edition date: "ANB Daily Market Watch - EN - YYYYMMDD.pptx" and ".pdf", the same
   with AR, and "EMAIL MB - YYYYMMDD.docx". Script: dmw/output/desktop_copies.py. Names from
   dmw/lib/names.py (file names rule, fixed writing rules).
2. Before the run edits or replaces a Desktop copy, it saves the current one to
   Desktop\Archive\<edition date>\<time>, then edits in place (A2b). Nothing is ever deleted.
3. The run never writes to G: or any work drive. Saad saves the finals himself (A2b).
4. The run also keeps its own copy of every final in its archive, by edition date.

### K4. Delivery times
1. Final files on the Desktop by 10:20 (10:35 on a results day).
2. Saad saves by 10:30 (10:45 on a results day).

### K5. Sales email (EMAIL MB)
1. Built only from the final decks, after K2. A Word file, "EMAIL MB - YYYYMMDD.docx", on the
   Desktop beside the finals (Saad, 10 Dec 2026: Word, not a Gmail draft); Saad sends it himself
   (A2b). Script: dmw/output/email_mb.py, layout from dmw/templates/email-mb-template.docx (the
   10 Dec 2026 email). Bullets are the deck's text unchanged; results sentences go first in
   Major Corporate News, in the Results table order.
   Results sentence forms (most used in the 234 past emails, 1,244 sentences, Jan-Dec 2026):
   "reflecting an increase of SAR x mn (y%)" / "a decline of SAR x mn (-y%)" / "a decrease in
   loss" or "an increase in loss of SAR x mn" (no %) / "a swing to profit of SAR x mn" / profit
   to loss "a decrease of SAR x mn from the net profit"; tag "(Tadawul, Bloomberg)".
   Consensus clause (Saad, 10 Dec 2026): "The result came in line with / was broadly in line
   with / exceeded / fell short of the consensus net profit of SAR x mn, up by x% / down by x%."
2. Calendar: every event row except extraordinary general meetings.
3. Results: one sentence per row, worded by case (profit up / down, turned to profit / loss,
   loss narrowed / widened).
4. Consensus clause: direction from I3's Beat or Miss; size from the absolute variance, in
   I3's bands: under 2% "in line", 2% up to under 5% "broadly in line", 5% and over
   "exceeded" / "fell short". IF there is no consensus: the clause is left out.

---

## L. Calendars (built 7:15 to 7:35, A2b)

### L1. Which dates the calendars cover
- The Argaam calendar is read at 7:15 PKT on the run day with the other calendars (Saad,
  13 Dec 2026; replaces the 9 PM save the night before).
- The run builds both calendars itself from scratch, never from a team file.
1. Each calendar shows the edition day only.
2. IF the edition day has no items: the next day that has items, with its real date. Never a
   mix of days.
3. IF sources disagree on a date: the official publisher wins (Tadawul for company events,
   the official calendars for Saudi data, GASTAT and Saudi Arabia's IMF advance release calendar,
   investing.com for US data). Bloomberg is not used.
   Example, 14 Dec 2026 run: Argaam's calendar listed GASTAT's November CPI and Average Prices
   of Goods and Services report under 14 Dec; GASTAT releases them on 15 Dec, so they go in the
   15 Dec edition. Argaam can list GASTAT releases a day early: always check the date against
   GASTAT's own calendar (Saad, 14 Dec 2026).

### L2. Which events go in
1. In: cash dividend eligibility and payment, bonus-share eligibility, rights issue steps,
   earnings calls and results dates, listing events (listing date, move to TASI, index
   events). Nomu alongside the Main Market.
2. General meetings: only for a corporate action on the agenda.
3. Out: conferences, board meetings and other non-actions.
4. IF Argaam and Tadawul disagree on an event: Tadawul wins (B2), and the news Doc notes it. No
   question.
5. Cash dividends on Argaam only (Saad, 17 Dec 2026): Tadawul's dividends calendar can miss a dividend that
   Tadawul's own announcements carry (17 Dec 2026: MESC, SAR 0.60/sh, distributed 17 Dec, announcement 98958, not on
   the dividends calendar). The calendar read saves Tadawul's dividend announcements of the last 3 months in one call
   into the register dmw/data/dividends.csv (dmw/readers/tadawul_js/dividends.js, tadawul_dividends_save.py). The build
   checks every cash dividend row read from Argaam only against the register by company code and date (distribution or
   eligibility, by the row's type): found, the row is confirmed and its source names the announcement, and Tadawul's
   dividend per share wins (rule 4); not found, the row stays with an ALERT to check it on Tadawul.

### L3. Which economic releases go in
1. US from investing.com: every US release of the day goes in if its series appears in the economic
   calendar history (dmw/history/dmw_history.sqlite, table calendar); stars are not used (Saad, 17 Dec
   2026: "this is a bad rule, leading to failure"; the 3-star filter left out Export and Import Price,
   Pending Home Sales and GDPNow on 17 Dec although the history has them, 1 to 5 editions each).
   The reader saves every US release of the day; the build keeps those whose series ran before
   (dmw/lib/calendars.py series_key: wording variants count as one series, MoM and YoY stay apart)
   and lists the rest as left out, "not in the calendar history". Each kept row's spec names its
   history count. FOMC Statement ran once (29 Jul, an error) and does not count as a series.
   Example, 9 Dec 2026 Fed day: Existing Home Sales, EIA Crude Oil Inventories and Fed Interest Rate
   Decision go in; FOMC Statement, Economic Projections and Press Conference stay out.
2. Saudi from GASTAT's statistical release calendar (stats.gov.sa/en/statistical-calendar-releases),
   Saudi Arabia's IMF advance release calendar
   (dsbb.imf.org/sdds/country/SAU/advance-release-calendar-base), the Argaam calendar, and the
   investing.com calendar with the KSA option selected.
   No star filter for Saudi rows: a Saudi release goes in only if its series appears in the
   economic calendar history (dmw/history/dmw_history.sqlite, table calendar). As of 9 Dec 2026:
   CPI, Trade Balance, Industrial Production, Official Reserve Assets, GDP, S&P Global PMI,
   SAMA Monthly Statistical Bulletin, Real Estate Price Index, Budget Balance, Unemployment Rate,
   Current Account Balance.
3. API crude report every Tuesday, EIA every Wednesday (moved a day by US holidays). The API row
   always shows "-" as Prior and Estimate, whatever investing.com prints (history DB: 13 of 13 API
   rows, all Tuesdays; Saad, 14 Dec 2026). EIA rows carry Prior and Estimate like any other row.
4. US rows carry the US Eastern date.
5. Saudi rows come first, then US rows in release-time order, as investing.com lists them
   (Saad, 9 Dec 2026; Saudi first: history DB, 28 of 28 editions with both).
6. Saudi rows: Prior = the previous period's figure as the official publisher FIRST printed it
   (GASTAT release for CPI, Trade, Industrial Production, GDP and the rest; SAMA's Reserve Assets
   file, sama.gov.sa reserve_assets page, for Official Reserve Assets). Later revisions are ignored.
   Estimate shows "-". Example: 10 Dec 2026 Industrial Production (Oct) Prior = Sep first print
   -10.9%. Checked against history: IPI Jun -16.3, Jul -8.1, Aug -23.5; Trade Aug 15,598.1M;
   Reserves Jun-Oct 2026 all match (Saad, 9 Dec 2026).
7. A US row with no forecast on investing.com shows "-" as Estimate (history DB: all 42 auction
   rows).

### L4. How calendar rows are written (from the history DB, 9 Dec 2026, at Saad's request)
1. Date column: dd-Mmm-yy, e.g. 10-Dec-26 (652 of 654 rows).
2. Event wording, e.g. "Eligibility for Cash Dividend (SAR 2.00/sh)" and "Cash Dividend
   Distribution (SAR 2.00/sh)"; SAR per share always at 2 decimals (285 of 286).
3. Economic event names: "US " or "KSA " before the release name, with the period dropped,
   e.g. "US CPI (YoY)", "KSA Industrial Production YoY" (259 of 265).
4. Prior and Estimate at one decimal, units kept: 181K shows 181.0K, 5.441% shows 5.4% (115 of 117
   K/M/B figures).

### L5. Every calendar row is checked against past editions (Atif, 22 Dec 2026)
- Every row, event and economic, is compared with the past editions before it reaches a deck, as news items are.
  dmw/lib/calendar_check.py, run by calendars.load(), so EN, AR and the ranking all use checked rows.
1. Event rows: English and Arabic company name as printed before; wording that has run before; the dividend amount equal to
   the one printed for that company in the last 60 days; not the same event under another date.
2. Economic rows: wording that has run before; Prior and Estimate in their usual unit; Prior not far outside every figure
   printed for that release. US and KSA releases of the same name are separate.
3. IF a cash dividend has no amount and past editions and Tadawul's register agree on one: it is filled, source noted.
4. An economic row whose release never ran is left out (L3.1); one that ran under other words takes the last printed words
   (Atif, 23 Dec 2026). "EIA Crude Oil Inventories" is the headline stock figure only: Cushing, imports and refinery runs are other
   series and never ran.
5. A calendar the 7:15 read did not reach is read again before the 8:00 and 9:00 news checks. An empty list counts as "nothing
   that day" only when the sources read are named.
6. Anything else that fails: an ALERT with the reason; the row stays for a person to decide.
- Backtest on the later half of the history: 47 of 314 rows flagged, among them two dividend amounts that disagreed with
  an earlier edition (Munawla 0.27/0.70, Mulkia Gulf REIT 0.08/0.80). Most others are first-time wordings.

---

## Not branches: fixed writing rules

Arabic deck (Saad, 10 Dec 2026): mimic every EN step with the source site switched to Arabic
(Tadawul, Argaam). Figures are the English figures (K2), K/M/B figures as in EN. Where no Arabic
source prints the words, Claude translates the way the history DB's Arabic finals usually do it and
tests against them: slide 1 date = edition date as "weekday، D Month YYYY"; calendar dates
like "٩- ديسمبر-٢٠٢٦" (Arabic-Indic digits, day without leading zero, 4-digit year; Saad's sample); event wording from the Argaam Arabic calendar, amount as
"(ريال سعودي x/للسهم)" (history 60 of 73), except dividend distribution rows: "توزيع أرباح نقدية (x ريال للسهم)"
(Saad, 10 Dec 2026 8:48 PM PKT; the form of the Nov-Dec 2026 finals); economic names in the history's "country – name (period)"
form; source lines translated ("تداول", "الهيئة العامة للإحصاء", Investing.com = "إنفستينغ.كوم" as in every AR
final; Saad, 10 Dec 2026 8:48 PM PKT); TASI bullet learned from the
history's Arabic bullets, credit "(تداول)" (100 of 101); charts the same with Arabic labels.

File names (Saad, 14 Dec 2026): every file the run hands to the team ends with " - YYYYMMDD" (edition
date) before the extension: "ANB Daily Market Watch - EN - YYYYMMDD.pptx" / ".pdf" (AR the same),
"ANB Daily Market Watch - EN run copy - YYYYMMDD.pptx" when Saad's deck is open, "EMAIL MB - YYYYMMDD.docx",
"DMW Write Up - YYYYMMDD.docx", "Calendar - YYYYMMDD.xlsx" (Atif, 23 Dec 2026). Scripts take the names from
dmw/lib/names.py only; readers of earlier files also accept the older names (names.find).

ANB Rough Google Doc, Draft tab, and the DMW Write Up (Saad, 14 Dec 2026): each news item is
three paragraphs in this order: English (ending with its source tag), Arabic (right-to-left),
then the source link on its own line. Exactly one blank paragraph after each item's link, so
items are visibly separated; no blank paragraph inside an item (English, Arabic and link stay together). The TASI and Global
write-ups have no link line. Never put the link between the English and the Arabic.
Every paragraph posted to the Draft tab (items, blank separators, TASI and Global write-ups)
gets line spacing 1.5, paragraph spacing 0 pt before and 10 pt after (Docs API: lineSpacing 150,
spaceAbove 0 PT, spaceBelow 10 PT; Saad, 14 Dec 2026). Check it on the read-back.
Every posted paragraph is justified: English left-to-right, Arabic right-to-left (justified from
the right). The DMW Write Up (Word) has the same item order, blank paragraph after each item,
justification, direction and paragraph spacing on its body paragraphs (tables unchanged);
whatsapp_files.py sets and checks them.

House style (one decimal, SAR first, tickers, bullet templates, Global and TASI sentence frames,
Arabic rules) is a fixed format, not a choice. It stays in the style files and is checked by
scripts (dmw/lib/fmt.py, tasi_bullet.py, global_bullet.py, ar_calendar.py, dmw/news/WRITERS.md). Tickers come only from
dmw/data/companies.csv (R1).
