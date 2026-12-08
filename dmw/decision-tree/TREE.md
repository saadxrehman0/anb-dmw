# DMW decision tree (settled by Saad, 6 to 8 Dec 2026)

Status: all 51 branches settled by Saad (36 changed, 12 approved, 3 cut). Copied from DRAFT.md on 8 Dec 2026; DRAFT.md keeps the working history.

How the run uses the tree:
- Each branch is an if-else. The run follows it exactly and does nothing else.
- Every branch ends in a fixed action. Telegram questions are rare: only for exceptions
  Saad has agreed to by name (Saad, 6 Dec 2026). A gap found in a branch is fixed in the
  tree with Saad here, not asked live during the run.
- Every default below is copied from an existing written rule. "None written" means
  no rule existed and Saad sets the default.

Sources (read 6 Dec 2026, dmw-run main): rules/*.md, orchestrator/prompts/S0-S6 and
_common.md, orchestrator/stages.json, tasks/ (anb-dmw-daily skill copy), project memory
dmw-*.md. Each branch names its source.

Times are PKT.

---

## R. Rules over the whole run

### R1. The run does its own work (Saad, 6 Dec 2026)
- The run never opens any team-made file. There is no list of allowed team files.
- The run has no access to the team drive (G:).
- The run builds slides 1 to 3 only. Slides 4 and 5 (Technicals) are not part of the run;
  Saad pastes them in by hand.
- Why: every earlier build filled the slide 2 calendars from the team's
  Manual File-Calendar.xlsx instead of its own work.

### R2. Model and effort for every stage (Saad, 6 Dec 2026)
- Every run stage is pinned in code to Opus 5.5 (claude-opus-5-5) at low effort.
- A stage moves to Opus medium only after Saad approves that stage by name.
- Fable is never used.
- Each stage logs its model and effort. IF a stage would start on any other model or
  effort: the run refuses to start it and sends Saad a message.
- Why: the old run's deck stage ran on Fable on 26 Nov, 30 Nov, 1 Dec and 2 Dec.

---

## A. Before the run

### A1. Is today a run day?
- IF the edition date is a Friday or Saturday: no run.
- ELSE IF the date is in holidays.json: no run.
- ELSE: run.
- Gap: holidays.json is empty for 2026 and 2027 (no list was ever filled).
- Ask-default: run.
- Source: orchestrator/holidays.json, rules/config.md (trading week Sun to Thu).

### A2. Where slide 1 and slide 3 data come from (Saad, 6 Dec 2026)
- The data team's file is no longer used. The run makes the data and charts itself.
- From Tadawul: TASI and Nomu cards, Index Performance, TASI Performance chart, sector
  top performers and laggards, company top performers, laggards, value and volume leaders,
  and the Sector Performance YTD chart.
- Historical Tadawul P/E and DY chart: from Tadawul IF it can be pulled (being checked).
- From Yahoo Finance: whatever it covers of International Markets, Regional Markets,
  Commodity Prices and Interest Rates (being checked).
- From Saad's Bloomberg sheet (last close, forward P/E, daily change, MTD, YTD): sector
  forward P/E and every item Yahoo does not cover.
- Detailed IF-ELSE for each source still to be written once the checks are done.

### A2b. Schedule and Desktop copies (Saad, 7 Dec 2026: corrected timeline approved)
Tested in SCHEDULE_STRESS.md (schedule_stress.py, slowest replay stage times).
- Evening before: the calendar agent saves Argaam's calendar for the coming days.
- 9:10: the scheduler starts the run on its own (PC left on). Nothing needs Saad before 9:35.
- 9:10 to 9:27, agents in parallel: TASI, US and Asia, news, both calendars, data part 1
  (what the run reaches itself). Asia read once at 9:10, never re-read. News and results swept
  every 10 minutes from 9:10.
- 9:27: hard stop. Missing parts go in as yellow TK. 9:27 to 9:30: one builder fills EN and AR
  (each agent writes its own section file; only the builder writes the PPT).
- 9:30 to 9:35: copy 1 to the Desktop, with the TK list.
- 9:35 to 10:00: Saad reviews and makes or asks for changes. He gives the run the
  Technicals and the Bloomberg figures (data part 2); the run saves both to the database.
  Formats (Saad, 7 Dec 2026): Technicals as a PPT file (slides 4 and 5); Bloomberg figures as
  an Excel file exported from the Bloomberg terminal. These two are Saad's own files, named
  here under R1. Drop folder and file names: set at the first Mac test.
- 10:00 to 10:05: the run adds the Technicals, the Bloomberg figures, Saad's changes and its
  own news and results since 9:30 to the PPT: copy 2 to the Desktop. Anything Saad has not
  given by 10:00 stays yellow TK and is listed.
- 10:05: results-day test: one or more results filed since the last edition = results day.
- No results day (finish 10:30):
  - 10:00: last news sweep (done about 10:09). 10:09 to 10:15: insert, final checks (K1).
  - 10:15 to 10:20: final PPT, PDFs and sales email doc to the Desktop, with a list of what
    the checks could not fix.
  - 10:20 to 10:23: Saad's final review; fixes made or asked by 10:23.
  - 10:23 to 10:27: the run redoes PDFs and the email if anything changed.
  - 10:27 to 10:30: Saad saves to the work drive.
- Results day (finish 10:45):
  - 10:10: last sweep for news and results (done about 10:20). 10:20 to 10:30: insert, checks.
  - 10:30 to 10:35: final PPT, PDFs and sales email doc to the Desktop, with the check list.
  - 10:35 to 10:38: final review; fixes by 10:38. 10:38 to 10:42: PDFs and email redone.
  - 10:42 to 10:45: Saad saves to the work drive.
- Fixed actions:
  - News or a result filed after the last sweep goes to the next edition. The next edition's
    window starts at the exact time of this edition's last sweep (no gap, no double).
  - A stronger Economic item before the last sweep: D1 re-picks the 2, Arabic rewritten.
  - Tadawul down: retry every 5 minutes until the last sweep; still down = TK stays, the
    checks list it, files go out on time.
  - A stage crashes or the PC sleeps: heartbeat every 5 minutes, one automatic restart;
    still down = message Saad at once, other sections carry on.
  - Any change after the final checks: the run redoes PDFs and the sales email from the final PPT.
- Files always go to the Desktop root, never only to a Drive folder.
- First live week: log every stage's time; if a news sweep passes about 15 minutes, the 9:27
  stop is the first thing to slip.

### A3. A file arrives under a name the run does not know
- CUT by Saad, 6 Dec 2026: the run reads no team files, so there is nothing to recognise.

### A4. Calendar file missing at deck build
- CUT by Saad, 6 Dec 2026: the run never reads the team's Manual File-Calendar.xlsx.
  It builds its own calendars from scratch (see L1 to L3).

---

## B. Collecting the news (S1, 9:00)

### B1. Which items are in the window
- Window: previous edition 09:00 to this edition 09:00.
- IF the article's own page date is inside the window: in.
- ELSE: Left out, reason "dated dd/mm, outside the window". Never dropped silently.
- The page date decides, never the article ID or a list-page date.
- IF the page shows no date: Left out, reason "no date on page". Never dropped silently.
  (No example of an undated Argaam page was found in the rules, replays or run logs,
  6 Dec 2026. The old script skipped such pages without a record.)
- Source: S1 step 1.

### B2. Which news sources, in what order (rewritten 6 Dec 2026)
- Approved sources for Economic and Corporate news, and no others: Tadawul, Argaam, Zawya,
  Arab News, and the official Saudi sources SPA, GASTAT and SAMA.
1. Tadawul company announcements first. (Approved by Saad.)
2. Argaam next. Skip any item with a lock icon or a bar-chart icon. (Approved by Saad.)
3. Zawya and Arab News: use an article only IF the thing it reports (the deal, the data
   release, the announcement) happened after the previous edition's cut-off.
   Example: on 3 Dec Zawya writes about a contract Company X announced on Tadawul on 28 Nov.
   The article is new, but the contract is old news, so it is left out.
4. Official data Argaam has not reported yet: the run checks the SPA, GASTAT and SAMA
   websites directly for releases published inside the window.
   Example: GASTAT posts October inflation on its own site at 8:30 and Argaam has not written
   it up yet. The run takes it from GASTAT's page.
- IF Saudi Exchange cannot be reached: message Saad at once (he fixes it), and use Argaam
  for company news until it is back.
- Source: rules/news-selection.md, rules/argaam.md, S1 step 1; Saad, 6 Dec 2026.

### B3. The same news in two places (rewritten 6 Dec 2026)
- IF Tadawul and Argaam report the same event: it runs once, with Tadawul's figures and
  time, tagged (Tadawul).
  Example: Company X files a SAR 120 mn contract on Tadawul at 4:10 PM and Argaam writes it
  up at 4:30 PM. One bullet, Tadawul's figures, tag (Tadawul).
- IF both sides of one deal file on Tadawul (the company and its client): each filing is its
  own bullet, and the Doc notes that the two are the same deal.
  Example: Company X and Company Y both file the same supply contract.
- IF those two filings give different figures or dates: each bullet uses its own company's
  filing, and the Doc shows both figures side by side for Saad to see. No question is sent.
- Source: S1 step 1, news-selection.md overlap check; fixed action proposed 6 Dec 2026.

### B4. Where each number comes from (Saad, 6 Dec 2026: absolute rule)
- Every number is copied exactly as the bullet's own source publishes it (the Tadawul filing
  or the Argaam article). No recalculation, no fixing the source's mistakes, no correction
  notes, even where the source's own math is off.
- Only the house format is applied, to the source's own number: SAR first, mn or bn, one
  decimal. Example: Argaam's 190.05 mn is written SAR 190.1 mn.
- IF there is no source for a number: TK.
- No exception, ever (Saad, 6 Dec 2026).
- Source: Saad, 6 Dec 2026 (replaces the 30 Nov "recompute in code" rule).

### B5. News that already ran (approved, Saad 6 Dec 2026)
- IF the same event ran in one of the run's own past editions (its own archive only): it goes to the Doc's Left out list, reason "ran on dd/mm".
- Example: Company X's SAR 120 mn contract ran on 3 Dec. Argaam writes a follow-up on 4 Dec
  with the same contract and no new facts. It is left out on 4 Dec.
- Source: S1 step 2, news-selection.md triage row 1.

---

## C. Triage (first match decides)

### C1. News types that are always left out (rewritten 6 Dec 2026)
Each goes to the Doc's Left out list with its type as the reason.
- Market wrap-ups: index closes, 52-week lows, the daily negotiated-deals list, weekly market
  value or traded value, major shareholder stake changes, index weights, ex-dividend lists,
  commodity or crypto prices.
- Fund rankings and fund, ETF or REIT filings.
- Index weight-only changes. MSCI and FTSE Russell additions, removals and size moves of
  Saudi stocks RUN in Corporate (Saad, 7 Dec 2026). Example in: MSCI removes ADES from the
  Global Standard Index, 15 Nov.
- Foreign news with no Saudi link.
- Board, CEO or committee appointments and resignations.
- Dividend announcements and dividend policies, any company, Aramco and big banks included
  (confirmed by Saad 7 Dec 2026; the 3 bank dividends on 21 Jul were a one-off).
- Sukuk return-payment notices and missed-payment notices. Sukuk and bond issue plans,
  prospectuses, completed issues and securitizations RUN in Corporate (Saad, 7 Dec 2026).
  Example in: Al Rajhi Bank 7 Sep, USD 600.0 mn Tier 2 sukuk completed.
- Share buybacks, employee share plans.
- Interviews or outlook pieces with no new figure (Saad, 7 Dec 2026). A boss's comment that
  gives a new figure (backlog, guidance, capex, target) RUNS in Corporate. Example out:
  SABIC CEO 14 Oct on "the importance of new solutions". Example in: Arabian Drilling CFO
  9 Nov raising 2026 capex to SAR 750.0 mn to 800.0 mn.
- Notices of when a company will announce results.
- Results themselves (they go in the Results table, not the news).
- Bonus shares (not part of Saad's capital-change call; these go in the calendar).
- Routine exchange notices, broker notes, analyst views, correction notices on their own,
  routine invitations to shareholder meetings.
- A move from Nomu to the Main Market is NOT a routine notice: board approval, application
  and first trading day each RUN in Corporate (Saad, 7 Dec 2026). Example: Ladun 27 Aug,
  trading on TASI from 31 Aug. B5 still blocks a repeat of the same step.
- Credit ratings from rating agencies are NOT analyst views: new ratings, upgrades,
  downgrades, outlook changes and affirmations RUN in Corporate (Saad, 7 Dec 2026).
  Example: Moody's downgrades Al-Etihad Cooperative Insurance to B1, 23 Nov.
- Name changes (Saad, 7 Dec 2026): a listed company's own new name OR a subsidiary rename
  RUNS in Corporate. Examples: Al Kuzama to Ethrad Trading 15 Nov; Al-Babtain subsidiary to
  FERROSOL 14 Oct. Sharia compliance reports (Lazurde 20 Aug, Al Sagr 8 Sep) stay OUT.
- Example: "Al Rajhi Bank declares SAR 1.00 per share dividend" is left out.
- Court cases (Saad, 7 Dec 2026): a court ruling, or a claim with a SAR amount, RUNS in
  Corporate. A plain hearing or filing update with neither goes to Left out.
  Past examples that ran: Cenomi 22 Oct (ruling, SAR 523.0 mn claim dismissed),
  Saudi Cable 3 Dec (SAR 334.7 mn guarantees).
- Capital changes (Saad, 7 Dec 2026): a listed company's OWN capital increase, rights issue
  or capital cut RUNS as a normal Corporate item. Past examples: JADCO 28 Jul, SPPC 5 Nov,
  Retal 6 Dec (increases); Chemanol 20 Jul, Naseej 30 Nov (cuts).
  A capital item that is really about a deal or a subsidiary (Keir 23 Jul, SVCP 17 Sep,
  Retal 4 Nov) follows the deal rules in C2 instead.
- Source: news-selection.md triage table and "Also excluded".

### C2. Included types and their section (redrafted 7 Dec 2026 to match Saad's C1, C3, C5 calls)
Order inside each section is set in D, not here.
- Weekly foreign flows (Mon) and non-institutional foreign ownership (Tue, Wed): Corporate,
  slot 1. History: 36 ran, 35 of them in slot 1.
- Official macro data (PMI, GDP, CPI, budget, SAMA monthly, GASTAT) and ministry or
  authority sector statistics: Economic candidates, ranked by C5's topic order; extras go
  to Corporate.
- Contracts, awards and work orders: Corporate. History: 204 ran.
- Credit facilities and other financing: Corporate. History: 70 ran.
- M&A, stakes, asset sales and leases, PIF and giga-project companies: Corporate.
  History: 37 M&A and 39 asset sales or leases ran.
- Also Corporate, each of these ran in the history (count of bullets):
  business expansion, showrooms, branches and openings (46); tax, Zakat and tariff impact
  (42); projects (34); joint ventures and partnerships (23); updates on an earlier
  announcement (20); disposals (18); licenses and regulatory approvals (17);
  terminations or cancellations (16); oil and gas (13); PIF (7); board-approved strategy
  plans (5); IPO plans (2); incidents such as fires (1).
- Already settled elsewhere and not repeated here: boss comments with a new figure, credit
  ratings, MSCI and FTSE changes, sukuk issues, name changes, Nomu moves, court rulings,
  own capital changes (all C1); MoUs and penalties (C3).
- Example: "SAL Zones signs SAR 2.5 bn credit facility with SAB" runs in Corporate.
- Source: news-selection.md; history check 7 Dec 2026.

### C3. MoUs and penalties (changed by Saad, 7 Dec 2026)
- Tax or regulatory penalty, fine or suspension on a listed name: runs as a normal Corporate item.
- MoU, letter of intent or cooperation deal, with or without a value: runs as a normal Corporate item.
- No Maybe list and no question to Saad. History: 34 MoUs and 5 penalty items ran
  (e.g. SFDA fines 24 Aug, Insurance Authority suspends UCA 24 Sep).
- Source: news-selection.md rows 19, 20; Saad's card 7 Dec 2026.

### C4. Estimated results
- IF a filing is "estimated financial results": Left out with the reason "estimated results";
  the Doc notes the company reported. No message to Saad (Saad, 7 Dec 2026).
- Source: news-selection.md row 14.

### C5. Economic or Corporate
- Economic: macro and statistical data, regulator or ministry action, sector-wide statistics
  (incl. banks' pre-Zakat profit, cement sales), OPEC+ decisions. Ministry items stay
  Economic even when a ministry signs or awards.
- Corporate: any company or project story, listed or not.
- Never Economic: bilateral MoUs, royal calls and visits, foreign reserves, remittances,
  port throughput, weekly POS, OPEC / IEA forecasts.
- IF unsure whether a national-level statement is Economic (Saad, 7 Dec 2026): treat it as
  Economic. It competes for the 2 slots by the topic order; if it loses, it runs in Corporate.
- Economic holds exactly 2 items (true in all 100 past editions). Once it has 2, any further
  sector statistic or regulator statement runs in Corporate (Saad, 7 Dec 2026). Example: the
  team ran 14 sector statistics and 14 regulator statements in Corporate.
- Which 2 win Economic (Saad, 7 Dec 2026), fixed topic order:
  1 real economy (GDP, PMI, inflation, housing, energy), 2 budget and government debt,
  3 trade and foreign investment, 4 banking and money, 5 sector statistics.
  Same topic: the newer release wins. Example: GDP and a housing index beat a banking
  statistic; the banking statistic runs in Corporate.
- Saudi holdings of US Treasuries (Saad, 7 Dec 2026): Economic, topic 3 (trade and foreign
  investment), despite the "foreign reserves" line above. Example: 20 Sep, holdings fell
  USD 120.0 mn MoM to USD 142.4 bn.
- Source: news-selection.md "Economic or Corporate"; Saad's cards 7 Dec 2026.

### C6. The red line: criticism of Saudi Arabia
- ABSOLUTE rule, approved by Saad 7 Dec 2026. No exception, ever.
- IF an article, sentence or quote criticizes Saudi Arabia, its government, leadership or
  policies: leave it out.
- Straight reports of events that hit Saudi Arabia are not criticism.
- Unconfirmed claims of damage to Saudi facilities: out.
- IF in doubt: leave it out and tell Saad.
- Source: rules/core-style.md.

### C7. War and conflict
- War named only as backdrop to an economic or company story, attributed, neutral.
- Standalone war-event reports with no market or company angle: out.
- Source: news-selection.md.

---

## D. Ranking

### D1. Economic: which two run and in what order (Saad, 7 Dec 2026)
- Exactly 2 Economic items run (true in all 100 past editions).
- Which 2 and which goes first both follow C5's topic order: 1 real economy (GDP, PMI,
  inflation, housing, energy), 2 budget and government debt, 3 trade and foreign investment
  (incl. US Treasury holdings), 4 banking and money, 5 sector statistics.
- Same topic: the newer release goes first.
- Example (18 Aug 2026): construction PMI (topic 1) goes first, GASTAT crude output (topic 5)
  second. The team had run them the other way round.
- Extra macro items run in Corporate (C5, D2 group 5).
- Source: Saad's pick A, 7 Dec 2026; pages "D1 mock-up" and "D check by month".

### D2. Corporate order (approved by Saad 7 Dec 2026: reader-first redraft)
Groups, top to bottom:
1. Foreign flows and ownership.
2. MSCI and FTSE index changes.
3. News that can move earnings or value: contracts and awards, M&A and stake deals, asset
   sales and leases, guidance or bosses' comments with a figure, tax or tariff impact with a
   figure, suspensions and penalties, terminations, court rulings.
4. Capital events: own capital changes, rating upgrades, downgrades and new ratings, sukuk,
   IPO plans, Nomu moves.
5. Slow news: projects, JVs and partnerships, MoUs, strategy plans, business expansion and
   openings, licenses and approvals, ratings affirmed, sector stats that didn't fit in Economic.
6. Routine: updates on earlier news, name changes, other events, then financing last.
Within a group:
- Items with a SAR value first, ranked by value divided by the company's market cap
  (Tadawul close on the day before the edition), largest first.
- Company not listed in Saudi Arabia: use the listed counterparty's market cap; none, then the
  item goes after the valued ones.
- Items with no SAR value next, newest publish time first.
- Example (9 Nov 2026): ADES SAR 439.6 mn rig contracts vs Al Sagr about SAR 29.6 mn policy:
  whichever is larger against its own market cap goes first; the SIDC MoU sits below both.
- Source: Saad's approval 7 Dec 2026; page "D2 redraft" (D2_PROPOSAL.md).

---

## E. TASI bullet

### E1. TASI figures source (approved by Saad 7 Dec 2026, with no secondary source)
- Sources, all on saudiexchange.sa, saved by the run each day:
  1. Detailed Daily report (Reports-v2/DetailedDaily_en.html): TASI close, points, %,
     value traded, top gainers and losers, every company's % change and market cap.
  2. Daily Financial Indicators (Reports-v2/DailyFinancialIndicators_en.html): each
     company's sector, market P/E and P/B.
  3. Tadawul market summary page (Saad, 7 Dec 2026):
     saudiexchange.sa/wps/portal/saudiexchange/ourmarkets/main-market-watch/marketsummary?locale=en
     One page shows all 29 index tiles with Tadawul's own % change, so the run copies the
     figures and calculates nothing (B4). It uses the 22 sector tiles and skips 7: TASI,
     TASI50, Large, Medium and Small Cap, IPO, MSCI Tadawul 30. "Household & Personal
     Products Index" is the Household sector. Read at 9:00 PKT (7:00 Riyadh), before the
     open, so it still shows the previous session. The page shows no date, so the run checks
     the TASI tile against the Detailed Daily report (6 Dec: 10,190.03, -0.33% on both) and
     stops on a mismatch. The indices-performance dropdown page is not used.
  4. Company names (Saad, 7 Dec 2026): the "Key Constituents" table on the same market
     summary page lists every company's symbol, full name and sector. The run saves it each
     day, so new listings and renames come in by themselves. Never a team file.
     Arabic names: the same page with locale=ar, saved the same day and matched by symbol.
- Check the report's market date is the previous session before using it.
- Data history (Saad, 7 Dec 2026): every saved page is kept for good, by market date, so past
  work can be audited when a client asks or challenges a figure.
- Value traded change (Saad, 7 Dec 2026, the one calculation allowed besides house format):
  % change = today's Value Traded / previous session's Value Traded - 1, both copied from
  saved Detailed Daily reports. Previous value comes from the run's own archive. Seed: the
  6 Dec 2026 report (SAR 1,802,056,457.25), saved in dmw/archive/tadawul/2026-12-06. If the
  previous session's report is missing, the line gives the value only and the Doc says why.
- The bullet and slide 1 use the same fetched figures, so they can't disagree.
- IF Saudi Exchange can't be reached (Saad, 7 Dec 2026): message Saad at once. There is NO
  secondary source: the TASI figures stay TK, flagged, until Tadawul is reachable again.
- Source: S1 step 3; Saad's A2 (no team data file), B2, B4.

### E2. Which companies and sector
- IF TASI up: three top gainers. IF down: three top decliners.
- IF flat (TASI shows 0.0%) (Saad, 7 Dec 2026): follow the points change. Points up: gainers;
  points down: decliners; exactly 0.0 points: gainers. Example: 17 Sep, closed flat
  (-1.7 points), so decliners.
- Always exactly 3 stocks (Saad, 7 Dec 2026). If more than 3 tie, take the first 3 in
  Tadawul's table order. Example: 27 Oct, 5 stocks up 10.0%, bullet names 3.
- Main Market only; Tadawul's table decides, not a mapping file. REITs count like any stock
  (history: named both times one was in the top 3, 20 Sep and 1 Nov).
- Order: as in Tadawul's report (2 decimals). Shown at 1 decimal; "each" wording only when the
  shown figures are equal. Example: AMANA 9.92% then CGS 9.89%, both shown 9.9% each.
- Sector: top mover among the 22 true sectors (TASI50, cap indices, IPO, MSCI 30 excluded).
- IF two sectors tie on the displayed %: name both.
- Source: rules/global-tasi.md TASI rules.

---

## F. Global bullet

### F1. What each day covers
- Sunday: US Friday close + Asia Friday close (no "morning").
- Monday: Asia only.
- Tue to Thu: prior US close + that morning's Asia.
- IF US markets were closed the day before (holiday): Asia only, as on Mon (8 Sep 2026, Labor Day).
- Approved by Saad 7 Dec 2026 (99 of 100 past days match).
- Source: global-tasi.md.

### F2. Where the lede sentence comes from (Saad, 7 Dec 2026: Reuters only)
- Reuters is the only source. Never Bloomberg or any other agency. Credit is always "(Reuters)".
  History: 93 of 100 credited Reuters alone; 3 used Bloomberg (20 Jul, 19 and 20 Aug), 4 had no credit.
1. Reuters newsletters in Gmail (tradingday@, morningbid@ only).
2. IF none: alert, then a Reuters-credited copy (gvwire.com, virginiabusiness.com first),
   lede lifted word for word, fidelity check. Still Reuters text, credited "(Reuters)".
3. IF none: TK, FLAG.
- One retry at fill time (S3) for a TK lede.
- Source: S1 step 3, S3 step 0b.

### F3. Which Reuters version (Saad, 7 Dec 2026)
- Asia: the latest Asia-session update.
- US: the version whose lede opens "U.S. stocks", "U.S. stock indexes" or "Wall Street"
  (78 of 79 past days). IF none does: the newest version, noted in the Doc. No message.
- Source: global-tasi.md.

### F4. Index figures (Saad, 7 Dec 2026)
- The Reuters story does not always carry every index, so figures come from quote pages.
- Order (Saad, 7 Dec 2026): Yahoo first, then the Reuters quote page, then Investing.com. Copy the
  % as the page shows it. Yahoo was the only site a script could read on all 7 indices.
  Weak point: the bullet credits "(Reuters)" for its text while figures come from Yahoo; the
  saved page and time answer any client question.
- IF all three fail for an index: that index is TK, flagged.
- The run saves each quote page it used, with the time read, to the day's archive.

| Index | Yahoo (primary) | Reuters (secondary) | Investing.com (tertiary) |
|---|---|---|---|
| Nikkei 225 | finance.yahoo.com/quote/%5EN225/ | reuters.com/markets/quote/.N225/ | investing.com/indices/japan-ni225 |
| Hang Seng | finance.yahoo.com/quote/%5EHSI/ | reuters.com/markets/quote/.HSI/ | investing.com/indices/hang-sen-40 |
| CSI 300 | finance.yahoo.com/quote/000300.SS/ | reuters.com/markets/quote/.CSI000300/ | investing.com/indices/csi300 |
| MSCI AC Asia Pacific | finance.yahoo.com/quote/%5E302000-USD-STRD/ (Saad) | reuters.com/markets/quote/.dMIAP00000PUS/ (end of day only) | investing.com/indices/msci-ac-asia-pacific (Saad) |
| S&P 500 | finance.yahoo.com/quote/%5EGSPC/ | reuters.com/markets/quote/.SPX/ | investing.com/indices/us-spx-500 |
| Nasdaq | finance.yahoo.com/quote/%5EIXIC/ | reuters.com/markets/quote/.IXIC/ | investing.com/indices/nasdaq-composite |
| Dow Jones | finance.yahoo.com/quote/%5EDJI/ | reuters.com/markets/quote/.DJI/ | investing.com/indices/us-30 |

- Tested 7 Dec 2026 in Chrome (office PC). Yahoo and Investing.com: all pages open and show
  price and %. Reuters: all pages open with the right index name, but no price or % appeared
  in Claude's tab. Saad's own screen showed it (Nikkei 59,621.24, -0.54%, same as Yahoo), so the
  page works for a visible window. The run reads the % and the "Delayed quote as of" time;
  if the time is older than the session it needs, it moves to Yahoo. The first Mac test
  confirms the run's own window gets the figure.
- Saad's Reuters MSCI link (.dMIAPSHD0NHK) is the Select High Dividend index, not the broad
  index; replaced by .dMIAP00000PUS, which is end of day only (no morning figure). Index used:
  MSCI AC Asia Pacific (broad, Japan included). Yahoo ^302000-USD-STRD read 245.13, -1.22% at the
  same time Investing.com read 245.16, -1.21% (7 Dec 2026).
- Saved list: this table. The run uses only these links and reports any that break.
- IF a market is closed: it drops out of the line (F1 holiday rule).

- Asia: always exactly 3 indices (Saad, 7 Dec 2026). The 8 past days with 2 or fewer were
  errors and are marked "don't learn from this": 2026-08-18, 2026-09-27, 2026-10-01, 2026-10-12, 2026-10-15, 2026-10-27, 2026-11-04, 2026-11-09.

- Which 3 Asia indices (Saad, 7 Dec 2026):
  1. Default: Nikkei 225, Hang Seng, CSI 300.
  2. IF one of the three moves the other way from the other two AND MSCI Asia Pacific moves
     with the two: drop the odd one, use MSCI Asia Pacific. The line then reads one way.
  3. Otherwise: the default three ("mixed" if they differ, F6).
  History: 38 of 45 days with MSCI Asia Pacific read one way; 7 were mixed (16 Aug, 1 Oct,
  5 Oct, 12 Oct, 19 Oct, 27 Oct, 3 Nov), 3 of them already error days.

- More past errors (Saad, 7 Dec 2026), also "don't learn from this": MSCI used but still mixed
  on 16 Aug, 5 Oct, 19 Oct, 3 Nov; Dow left out with no index flat on 13 Aug, 25 Aug.
  Global error days in total: 14.

### F5. An index that moved less than 0.05% (Saad, 7 Dec 2026)
- Show it with 2 decimals (for example "Dow Jones rose 0.02%") and keep all 3 indices.
- Only an exact 0.00% reads "was flat". Never print 0.0%. No dropping, no "mostly".
- History: 2 decimals 12 days, "flat" 3, dropped with "mostly" 3 (28 Sep, 14 Oct, 21 Oct).

### F6. Order of indices (Saad, 7 Dec 2026)
- Fixed order by direction: up first, then down, then flat (exactly 0.00%). Never fails:
  tested on all 24 mixed up/down/flat cases (f6_stress.py).
- Within a direction: largest move first (98 of 100 past checks).
- IF the indices move in different directions: the line says "mixed".
- Example (3 Dec 2026): "Asian stocks were mixed. The Nikkei 225 rose 1.7%, while the Hang Seng
  and CSI 300 fell 0.8% and 0.2%, respectively."

---

## G. The pick

History (7 Dec 2026, G_HISTORY.md, g_history_check.py): in 6 practice runs (26 Nov, 30 Nov,
1, 2, 3, 6 Dec) Saad never answered the pick card; the run went with its own list each time.
Economic = 2 on 100/100 finals; Corporate 0 to 19 (median 8), set by room (median 4 on days
with 11+ results rows, 0 on 9 Aug and 8 Nov).

### G1. No pick card (Saad, 7 Dec 2026)
- No pick card goes out. The run decides which news runs, the order and every other choice
  on its own, by sections C and D. Saad is not asked.
- Saad's say comes in the 9:35 to 10:00 review (A2b) and the final review.
- Why: in 6 practice runs the card was never answered; the run's 9:25 default always decided.

### G2. The run's list (Saad, 7 Dec 2026)
- Economic: the 2 chosen by D1. Corporate: every item that passes C, in D2 order.
- Where the list stops is set by room on the page (H3), not by a fixed count.

### G3. Saad's changes
- 9:35 to 10:00 and the final review (A2b): Saad makes changes himself or asks the run;
  the run applies what he asks, and the next Desktop copy carries it.

---

## H. Decks

History (7 Dec 2026, H_HISTORY.md, h_history_check.py): all 20 Mondays repeat Sunday's slide 3
(Friday close and change); 8 Sep carried 10 rows (US holiday); other days 1 to 4 rows. Slide 1
held no Corporate on all 61 results days; 2 to 4 items on no-results days (1 item once, 30 Sep).

### H1. Two inputs disagree (approved with change by Saad, 7 Dec 2026)
- The only real overlap: a slide 3 row that both Yahoo and Saad's Bloomberg Excel give.
- IF they differ: Saad's Bloomberg file wins; the Doc notes the Yahoo value. No TK, no message.
- TASI tile vs Detailed Daily is not H1: E1 stops the run on that mismatch.
- Source: Saad's card, 7 Dec 2026 (old rule asked Saad and left a TK).

### H2. Technicals late or missing
- CUT by Saad, 6 Dec 2026: slides 4 and 5 are not built by the run.
- Updated 7 Dec 2026: Saad sends the Technicals PPT between 9:35 and 10:00; the run adds
  slides 4 and 5 in the 10:00 copy. Not sent by 10:00 = yellow TK, listed (A2b).

### H3. Not enough room (approved by Saad, 7 Dec 2026)
- Corporate fills slide 1 to the bottom margin, then slide 2 to its bottom margin, in D2 order.
  The next item always goes on if it fits, so no white space is left behind (the 30 Sep case).
- Economic always holds 2 (C5). IF an Economic item overflows slide 1: its short version.
- IF slide 2 is full: the lowest-ranked Corporate items go to Left out, reason "no room",
  noted in the Doc. No question.
- Calendar rows are never cut for room (old rule asked Saad on results days).
- Source: deck-house-rules.md, S5 step 0; Saad's G and D calls (no questions, D2 order).

### H4. Slide 3 carry-over (approved by Saad, 8 Dec 2026)
- A row whose market has not traded since the last edition (weekend, holiday, source not
  updated) shows the last close and last day change exactly as the source gives them (B4).
- Monday: all of slide 3 repeats Sunday's. This is standing practice (20 of 20 Mondays),
  not flagged.
- Other days: carried rows are kept, and the Doc lists them with "no new close since <date>".
  No flag on the slide, no question.
- Source: deck-house-rules.md (Saad, 10 Nov 2026); H history check.

### H5. Slide 3 name too wide (approved by Saad, 8 Dec 2026)
- Company names are Tadawul's trading names, copied as Tadawul publishes them (E1). Never a
  hand-made short name; the old name_overrides list is retired.
- IF a name is wider than its column: the text shrinks to fit that cell only, and the Doc
  notes it. No flag, no question.
- The first Mac test checks the longest names seen so far (29 characters, "A.Saad Moh A.Moati
  Bookstores") against the columns.
- Source: deck-house-rules.md; H history check.

---

## I. Results (S4, 10:05 and 10:10)

### I1. Which filings are results (approved by Saad, 8 Dec 2026)
- Every actual results filing on Tadawul: quarter, half-year or full year, including companies
  with off-calendar years. Never estimated results (C4).
- Cut-off: the last sweep (10:10 on a results day, A2b). Filed later: next edition.
- History (I_HISTORY.md): 613 rows; 494 quarters, 100 half-year, 6 full year, 9 off-calendar.
- Source: S4 step 2, stages.json; A2b.

### I2. Results figures (approved by Saad, 8 Dec 2026)
- Current and prior net profit and the % change are copied from the Tadawul filing's own
  table cells (B4). Units turned to SAR mn, 1 decimal (house format).
- Change column (SAR mn) = current - prior (Saad, 8 Dec 2026: allowed as the second B4
  exception; the first is value traded). Tied on all 613 history rows.
- Check: the filing's % must fit its own figures once rounding is allowed for (history: 426 of
  426 fit). IF it doesn't fit: the row runs as the filing publishes it, the Doc notes it.
  No question, no hold.
- Turned to loss / turned to profit: % cell blank, as the team did (91 rows).
- Source: S4 step 2, task-10; B4; I history check.

### I3. Consensus (approved by Saad, 8 Dec 2026)
- History: 269 of 613 rows had consensus (Beat 125, Miss 144); none on half-year filers.
- Consensus net profit comes from Saad's Bloomberg Excel (his own file, R1), which
  lists every company that may report that day. Variance % = current / consensus - 1, the
  team's way (negative consensus: divide by the signed figure). Beat if above, Miss if below.
  Variance is the third B4 exception (Saad, 8 Dec 2026).
- Company not in the Excel, or no Excel by 10:00: consensus and variance cells are "-".
- Old rule: always "-" (no source on the runner, 25 Nov 2026).

### I4. Results row order (approved by Saad, 8 Dec 2026)
- ANB-covered companies first: profits largest first, then covered losses, smallest loss first
  (Saad, 8 Dec 2026). Then the rest the same way: profits largest first, then losses. Rows for another period go at the end, starred, with a footnote.
- Coverage list: given by Saad 8 Dec 2026 (39 companies, dmw/coverage/anb_coverage.csv; his
  own list, R1); he sends changes when coverage changes. ANB itself sits with "the rest".
- Period labels are fixed: 3Q26, 1H26, FY26 (off-calendar years by the company's own fiscal
  year, e.g. 1Q27). No question.
- Coverage test (i4_coverage_check.py): exact order on 54 of 61 editions; breaks 29 Jul, 25 Aug,
  8 Nov. Earlier check: one or two largest-first runs on 43 of 45 editions; losses below profits 27 of 31;
  other periods at the end 17 of 19.
- Source: task-10 step 5; I history check.

---

## J. Late news

### J1. Filed during the run (settled by A2b, 7 Dec 2026)
- News or results found by any sweep up to the last one (10:00, or 10:10 on a results day)
  go through C and join at their D2 rank. No tiers, no Maybe, no question to Saad (G).
- Source: A2b schedule approved 7 Dec 2026; old S4 step 3.

### J2. Filed after the last sweep (approved by Saad, 8 Dec 2026)
- Goes to the next edition (A2b). No alert to Saad, nothing added to today's files.
- The final Desktop list names it ("filed 10:14, held for tomorrow") so Saad sees it.
- Old rule: alert Saad with a drafted bullet for Include-tier filings (S5 step 1b).
- History: the finals hold no filing times, so they can't show late filings.

---

## K. Finals (10:15, results day 10:30)

### K1. A final check fails (settled by A2b, 7 Dec 2026)
- Checks run at 10:09 (10:20 on a results day). What they fix goes in; what they can't fix goes
  on the list sent with the final files. Files go out on time. No alert before the PDFs.
- Source: A2b; old S5 steps 1, 1a.

### K2. Arabic does not match English (approved by Saad, 8 Dec 2026)
- History (K_HISTORY.md): 8 real Arabic figure errors in the finals (6 TASI, 1 Global,
  1 Corporate where the English was wrong).
- Every figure in the Arabic is checked against the English and the source, and every Arabic
  bullet is checked to be the twin of its English bullet.
- IF they differ: the run rewrites the Arabic from the English and the source figures, then
  checks again. Still off: the bullet goes on the final check list with both texts. No question.
- Source: S5 step 4; K history check.

### K3. Where the files go (approved by Saad, 8 Dec 2026)
- Each Desktop copy (A2b) goes to the Desktop root under fixed names. Before a new copy lands,
  the previous one moves to Desktop\Archive\<edition date>\<time>. Nothing is ever deleted.
- The run never writes to G: or any work drive; Saad saves the finals himself (A2b).
- The run also keeps its own copy of every final in its archive, by edition date.
- Source: S5 step 5, 5b; config.md; A2b.

### K4. Cut-off (settled by A2b, 7 Dec 2026)
- Final files on the Desktop at 10:15 (10:30 on a results day); Saad saves by 10:30 (10:45).
- Source: A2b.

### K5. Sales email (EMAIL MB) (approved by Saad, 8 Dec 2026)
- Built only from the final decks, after K2. A doc on the Desktop; Saad sends it himself (A2b).
- Calendar: every event row except extraordinary general meetings.
- Results: one sentence per row, worded by case (profit up / down, turned to profit / loss,
  loss narrowed / widened). Consensus clause from I3's variance: up to 2% "in line", 2% to 5%
  "broadly in line", over 5% "exceeded" / "fell short". No consensus: clause left out.
- History: no past sales emails in the database or in Saad's Gmail (checked 8 Dec 2026), so
  these old rules can't be tested.
- Source: rules/email-mb.md.

---

## L. Next edition prep (after 10:30)

### L1. Which dates the calendars cover (approved by Saad, 8 Dec 2026)
- The run builds both calendars itself from scratch, never from the team's file (A4).
- Each calendar shows the edition day only. IF the edition day has no items: the next day
  that has items, with its real date. Never a mix of days.
- History (L_HISTORY.md): edition day only on 95 event and 89 economic calendars; the rest
  showed the next day (all 11 economic ones on Sundays). No row ever dated Friday or Saturday.
- IF sources disagree on a date: the official publisher wins (Tadawul for company events,
  GASTAT or SAMA for Saudi data, investing.com for US data). No Bloomberg on the runner.
- Dropped: the "1-star with no figures, skip to a 3-star day" rule (history can't show stars).
- Source: rules/calendar.md; L history check.

### L2. Which events go in (approved by Saad, 8 Dec 2026)
- In: cash dividend eligibility and payment, bonus-share eligibility, rights issue steps,
  earnings calls and results dates, listing events (listing date, move to TASI, index
  events). Nomu alongside Main Market.
- General meetings only for a corporate action on the agenda (history: 20 of 21 were capital
  changes).
- Out: conferences, board meetings and other non-actions (history: 4 rows ran).
- IF Argaam and Tadawul disagree on an event: Tadawul wins (B2), the Doc notes it. No question.
- History (L_HISTORY.md): dividends 289, calls/results 52, GMs 21, bonus 12, rights 9, listing 4.
- Source: rules/calendar.md; L history check.

### L3. Which economic releases go in (approved by Saad, 8 Dec 2026)
- US from investing.com: the day's 3-star releases; IF none, 2-star; IF none, 1-star.
- Saudi from GASTAT and SAMA's own release calendars (B2: official sites directly), any tier.
- API crude report every Tuesday, EIA every Wednesday (moved a day by US holidays), no figures.
  History: API on 12 of 19 Tuesdays, EIA on 18 of 20 Wednesdays, so the team missed some.
- US rows carry the US Eastern date.
- History (L_HISTORY.md): US 207 rows, Saudi 43, other 13; 1 to 6 rows per edition.
- Source: rules/calendar.md, S6; L history check.

---

## Not branches: fixed writing rules

House style (one decimal, SAR first, tickers from Mapping.xlsx, bullet templates, Global and
TASI sentence frames, Arabic rules) are fixed formats, not choices. They stay in the style
files and are checked by scripts. They come over with the scripts, one at a time.
