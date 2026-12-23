# DMW decision log

This file keeps the history, reasons, dates, sources and past-edition evidence that were taken
out of TREE.md when it was rewritten as a plain rulebook on 9 Dec 2026. Text in quotes is
copied verbatim from the old TREE.md (commit e43639d, "DMW decision tree (settled by Saad,
6 to 8 Dec 2026)"). The rules themselves live only in TREE.md; this file explains where they
came from. Branch IDs match TREE.md.

The evidence files this log names (DRAFT.md, the *_HISTORY.md notes, SCHEDULE_STRESS.md,
D2_PROPOSAL.md and their check scripts) are not on main. They are kept under the git tag
archive/claude/project-thread-sgfiz5, in dmw/decision-tree/.

## Whole file

Old title: "DMW decision tree (settled by Saad, 6 to 8 Dec 2026)".

Old status line: "Status: all 51 branches settled by Saad (36 changed, 12 approved, 3 cut).
Copied from DRAFT.md on 8 Dec 2026; DRAFT.md keeps the working history."

Old "How the run uses the tree":
- "Each branch is an if-else. The run follows it exactly and does nothing else."
- "Every branch ends in a fixed action. Telegram questions are rare: only for exceptions Saad
  has agreed to by name (Saad, 6 Dec 2026). A gap found in a branch is fixed in the tree with
  Saad here, not asked live during the run."
- "Every default below is copied from an existing written rule. \"None written\" means no rule
  existed and Saad sets the default."

Old sources line: "Sources (read 6 Dec 2026, dmw-run main): rules/*.md,
orchestrator/prompts/S0-S6 and _common.md, orchestrator/stages.json, tasks/ (anb-dmw-daily
skill copy), project memory dmw-*.md. Each branch names its source."

Old stage names and the clock times that replace them in TREE.md (from A2b):
- S1 (news collection, "9:00"): sweeps from 9:10, last sweep 10:00 (10:10 on a results day).
- S3 (fill time): the builder fills the deck, 9:27 to 9:30.
- S4 (results, "10:05 and 10:10"): results-day test at 10:05, last results sweep 10:10.
- S5 (finals, "10:15, results day 10:30"): checks from 10:09 (10:20), files by 10:20 (10:35).
- S6 (calendar, "after 10:30"): calendars built 9:10 to 9:27, Argaam calendar saved the evening
  before.

Old closing section "Not branches: fixed writing rules": "House style (one decimal, SAR first,
tickers from Mapping.xlsx, bullet templates, Global and TASI sentence frames, Arabic rules) are
fixed formats, not choices. They stay in the style files and are checked by scripts. They come
over with the scripts, one at a time."
- 9 Dec 2026 (owner fix H13): whether Mapping.xlsx is the run's own file was OPEN;
  settled the same day by Saad: it is the run's own file.

Review: dmw/reviews/2026-12-08-fable-review-1.md (findings F01 to F40) reviewed the old tree on PR 3.

Owner-approved fixes, 9 Dec 2026 (labels are the fix card labels, not branch IDs): C1/A2,
C2/B1, H1 to H14. Each is listed under the branches it changed. Wording-only clean-ups from the
review's Medium and Low findings are also noted.

---

## R. Rules over the whole run

### R1. The run does its own work
- Heading date: "(Saad, 6 Dec 2026)".
- Reason: "Why: every earlier build filled the slide 2 calendars from the team's Manual
  File-Calendar.xlsx instead of its own work."
- Old line replaced: "The run builds slides 1 to 3 only. Slides 4 and 5 (Technicals) are not
  part of the run; Saad pastes them in by hand."
- 9 Dec 2026 (fix H2): the run inserts slides 4 and 5 unchanged from Saad's Technicals PPT in
  the 10:00 copy. R1 now lists Saad's own files the run may open: Technicals PPT, Bloomberg
  Excel, coverage list. Team files stay banned. (Review F04.)

### R2. Model and effort for every stage
- Heading date: "(Saad, 6 Dec 2026)".
- Reason: "Why: the old run's deck stage ran on Fable on 26 Nov, 30 Nov, 1 Dec and 2 Dec."
- Wording: "sends Saad a message" is now "messages Saad".

---

## A. Before the run

### A1. Is today a run day?
- Old lines: "ELSE IF the date is in holidays.json: no run."; "Gap: holidays.json is empty for
  2026 and 2027 (no list was ever filled)."; "Ask-default: run."
- Source: "orchestrator/holidays.json, rules/config.md (trading week Sun to Thu)." The trading
  week is now in the TREE.md glossary.
- 9 Dec 2026 (fix H4): the run keeps a holiday list filled from Tadawul's official holiday
  notices; Saad checks it once. The market-date check in E1 gets an ELSE. (Review F06.)

### A2. Where slide 1 and slide 3 data come from
- Heading date: "(Saad, 6 Dec 2026)".
- Old wording: "Historical Tadawul P/E and DY chart: from Tadawul IF it can be pulled (being
  checked)."; "From Yahoo Finance: whatever it covers of International Markets, Regional
  Markets, Commodity Prices and Interest Rates (being checked)."; "From Saad's Bloomberg sheet
  ..."; "Detailed IF-ELSE for each source still to be written once the checks are done."
- 9 Dec 2026 (fix C1/A2): A2 marked OPEN: each slide 1 and slide 3 element gets source, page,
  field and TK-if-missing once the data readers are built and approved. What A2 already decided
  is kept. (Review F01.)

### A2b. Schedule and Desktop copies
- Heading date: "(Saad, 7 Dec 2026: corrected timeline approved)".
- Evidence: "Tested in SCHEDULE_STRESS.md (schedule_stress.py, slowest replay stage times)."
- Old line: "Evening before: the calendar agent saves Argaam's calendar for the coming days."
  ("agent" is now "stage".)
- Old line: "Formats (Saad, 7 Dec 2026): Technicals as a PPT file (slides 4 and 5); Bloomberg
  figures as an Excel file exported from the Bloomberg terminal. These two are Saad's own
  files, named here under R1. Drop folder and file names: set at the first Mac test."
- Old line: "First live week: log every stage's time; if a news sweep passes about 15 minutes,
  the 9:27 stop is the first thing to slip."
- Old line: "10:15 to 10:20: final PPT, PDFs and sales email doc to the Desktop, with a list of
  what the checks could not fix." ("a list of what the checks could not fix" and "the check
  list" are now "the final check list".)
- From SCHEDULE_STRESS.md (not in the old tree): "From 10:00 the run builds on your file and
  only adds to it, never rebuilds."
- 9 Dec 2026 (fix H2): the Technicals rule from H2 moved here: slides 4 and 5 inserted
  unchanged from Saad's Technicals PPT in the 10:00 copy; not sent by 10:00 = yellow TK,
  listed.
- 9 Dec 2026 (fix H3): drop folder, file names, Bloomberg sheet and columns, output names are
  OPEN, set at the first office-PC test as a table for Saad's approval. (Review F05.)
- 9 Dec 2026 (fix H12): from 10:00 the run builds on Saad's Desktop file and only adds to it;
  IF the file is open or locked, it saves beside it with "-run" in the name and messages Saad.
  How Saad asks for changes: settled the same day by Saad: in the project chat. (Review F14.)
- Machine: the old tree said "first Mac test" here and in F4 and H5, and "office PC" in F4.
  TREE.md now says "first office-PC test" throughout, following fix H3.

### A3. A file arrives under a name the run does not know
- Old text: "CUT by Saad, 6 Dec 2026: the run reads no team files, so there is nothing to
  recognise."

### A4. Calendar file missing at deck build
- Old text: "CUT by Saad, 6 Dec 2026: the run never reads the team's Manual
  File-Calendar.xlsx. It builds its own calendars from scratch (see L1 to L3)."
- The live rule (own calendars from scratch, never a team file) is in L1.

---

## B. Collecting the news

Old section heading: "B. Collecting the news (S1, 9:00)". Now "(from 9:10)".

### B1. Which items are in the window
- Old window: "Window: previous edition 09:00 to this edition 09:00."
- Evidence: "(No example of an undated Argaam page was found in the rules, replays or run logs,
  6 Dec 2026. The old script skipped such pages without a record.)"
- Source: "S1 step 1."
- 9 Dec 2026 (fix C2/B1): window = from the previous edition's last sweep to this edition's
  last sweep; every "cut-off" in the tree means that time. (Review F02.)
- 9 Dec 2026 (fix H1): every source time (Tadawul and Argaam are Riyadh time, PKT minus 2 h) is
  converted to PKT before any window or cut-off test. (Review F03.)

### B2. Which news sources, in what order
- Heading date: "(rewritten 6 Dec 2026)".
- Approval notes: "(Approved by Saad.)" on Tadawul first and on Argaam next.
- Old example: "Example: on 3 Dec Zawya writes about a contract Company X announced on Tadawul
  on 28 Nov. The article is new, but the contract is old news, so it is left out."
- Old wording: "happened after the previous edition's cut-off".
- Source: "rules/news-selection.md, rules/argaam.md, S1 step 1; Saad, 6 Dec 2026."
- 9 Dec 2026 (fix C2/B1): "cut-off" now reads "the previous edition's last sweep".

### B3. The same news in two places
- Heading date: "(rewritten 6 Dec 2026)".
- Source: "S1 step 1, news-selection.md overlap check; fixed action proposed 6 Dec 2026."
- Wording: "the Doc" is now "the news Doc"; "No question is sent" is now "No message is sent".

### B4. Where each number comes from
- Heading: "(Saad, 6 Dec 2026: absolute rule)".
- Old line: "No exception, ever (Saad, 6 Dec 2026)."
- Source: "Saad, 6 Dec 2026 (replaces the 30 Nov \"recompute in code\" rule)."
- 9 Dec 2026 (fix H8): B4 names its only three calculations: value traded change (E1), results
  change column (I2), consensus variance (I3). Scaling to mn or bn is house format. (Review
  F10.)

### B5. News that already ran
- Heading: "(approved, Saad 6 Dec 2026)".
- Old example: "Company X's SAR 120 mn contract ran on 3 Dec. Argaam writes a follow-up on 4 Dec
  with the same contract and no new facts. It is left out on 4 Dec."
- Source: "S1 step 2, news-selection.md triage row 1."

---

## C. Triage

Old section heading: "C. Triage (first match decides)".
- 9 Dec 2026 (fix H5): C6 (red line) and C7 (war) are tested first on every item and override
  any include rule; a C6 hit removes the whole item, noted in the news Doc. (Review F07.)

### C1. News types that are always left out
- Heading date: "(rewritten 6 Dec 2026)".
- Dated rulings and examples, verbatim:
  - "MSCI and FTSE Russell additions, removals and size moves of Saudi stocks RUN in Corporate
    (Saad, 7 Dec 2026). Example in: MSCI removes ADES from the Global Standard Index, 15 Nov."
  - "Dividend announcements and dividend policies, any company, Aramco and big banks included
    (confirmed by Saad 7 Dec 2026; the 3 bank dividends on 21 Jul were a one-off)."
  - "Sukuk and bond issue plans, prospectuses, completed issues and securitizations RUN in
    Corporate (Saad, 7 Dec 2026). Example in: Al Rajhi Bank 7 Sep, USD 600.0 mn Tier 2 sukuk
    completed."
  - "Interviews or outlook pieces with no new figure (Saad, 7 Dec 2026). ... Example out: SABIC
    CEO 14 Oct on \"the importance of new solutions\". Example in: Arabian Drilling CFO 9 Nov
    raising 2026 capex to SAR 750.0 mn to 800.0 mn."
  - "Bonus shares (not part of Saad's capital-change call; these go in the calendar)."
  - "A move from Nomu to the Main Market is NOT a routine notice: board approval, application
    and first trading day each RUN in Corporate (Saad, 7 Dec 2026). Example: Ladun 27 Aug,
    trading on TASI from 31 Aug."
  - "Credit ratings ... RUN in Corporate (Saad, 7 Dec 2026). Example: Moody's downgrades
    Al-Etihad Cooperative Insurance to B1, 23 Nov."
  - "Name changes (Saad, 7 Dec 2026) ... Examples: Al Kuzama to Ethrad Trading 15 Nov;
    Al-Babtain subsidiary to FERROSOL 14 Oct. Sharia compliance reports (Lazurde 20 Aug, Al
    Sagr 8 Sep) stay OUT."
  - "Court cases (Saad, 7 Dec 2026) ... Past examples that ran: Cenomi 22 Oct (ruling, SAR
    523.0 mn claim dismissed), Saudi Cable 3 Dec (SAR 334.7 mn guarantees)."
  - "Capital changes (Saad, 7 Dec 2026) ... Past examples: JADCO 28 Jul, SPPC 5 Nov, Retal 6 Dec
    (increases); Chemanol 20 Jul, Naseej 30 Nov (cuts). A capital item that is really about a
    deal or a subsidiary (Keir 23 Jul, SVCP 17 Sep, Retal 4 Nov) follows the deal rules in C2
    instead."
- Source: "news-selection.md triage table and \"Also excluded\"."
- Wording only (review F22): "index weights" appeared twice (in market wrap-ups and as "Index
  weight-only changes"); TREE.md keeps it once. The dividend example, which sat under the
  name-change bullet, now sits under the dividend line. The out types and the RUN exceptions
  are now two lists; no rule changed.

### C2. Included types and their section
- Heading: "(redrafted 7 Dec 2026 to match Saad's C1, C3, C5 calls)".
- Past-edition counts, verbatim: "History: 36 ran, 35 of them in slot 1." (foreign flows);
  "History: 204 ran." (contracts); "History: 70 ran." (credit facilities); "History: 37 M&A
  and 39 asset sales or leases ran."; "Also Corporate, each of these ran in the history (count
  of bullets): business expansion, showrooms, branches and openings (46); tax, Zakat and tariff
  impact (42); projects (34); joint ventures and partnerships (23); updates on an earlier
  announcement (20); disposals (18); licenses and regulatory approvals (17); terminations or
  cancellations (16); oil and gas (13); PIF (7); board-approved strategy plans (5); IPO plans
  (2); incidents such as fires (1)."
- Source: "news-selection.md; history check 7 Dec 2026."
- 9 Dec 2026 (fix H6): a type named in neither C1 nor C2 goes to Left out with reason "type
  not listed", shown in the news Doc. (Review F08.) Changed 9 Dec 2026 (R01): now "none of
  C1 to C5", tested last (C5 item 5).
- 9 Dec 2026 (fix H7): SAMA monthly counts only for money supply, credit and deposits.

### C3. MoUs and penalties
- Heading: "(changed by Saad, 7 Dec 2026)".
- Old line: "No Maybe list and no question to Saad. History: 34 MoUs and 5 penalty items ran
  (e.g. SFDA fines 24 Aug, Insurance Authority suspends UCA 24 Sep)."
- Source: "news-selection.md rows 19, 20; Saad's card 7 Dec 2026."

### C4. Estimated results
- Old: "No message to Saad (Saad, 7 Dec 2026)."
- Source: "news-selection.md row 14."

### C5. Economic or Corporate
- Dated rulings, verbatim: "IF unsure whether a national-level statement is Economic (Saad, 7
  Dec 2026) ..."; "Economic holds exactly 2 items (true in all 100 past editions). Once it has
  2, any further sector statistic or regulator statement runs in Corporate (Saad, 7 Dec 2026).
  Example: the team ran 14 sector statistics and 14 regulator statements in Corporate."; "Which
  2 win Economic (Saad, 7 Dec 2026), fixed topic order"; "Saudi holdings of US Treasuries
  (Saad, 7 Dec 2026): Economic, topic 3 (trade and foreign investment), despite the \"foreign
  reserves\" line above. Example: 20 Sep, holdings fell USD 120.0 mn MoM to USD 142.4 bn."
- Source: "news-selection.md \"Economic or Corporate\"; Saad's cards 7 Dec 2026."
- 9 Dec 2026 (fix H7): fewer than 2 candidates = run only what exists, news Doc notes it; OPEC+
  decisions and regulator or ministry actions = topic 1; "never Economic" items go to Left
  out; SAMA monthly counts only for money supply, credit and deposits (topic 4); crude output =
  topic 1 (energy = oil and gas output and prices). (Review F09.) The whole "Never Economic"
  list now goes to Left out, read from the fix's "never Economic items (reserves, remittances,
  POS) = Left out".

### C6. The red line: criticism of Saudi Arabia
- Old line: "ABSOLUTE rule, approved by Saad 7 Dec 2026. No exception, ever."
- Old line: "IF in doubt: leave it out and tell Saad." ("tell" is now "message".)
- Source: "rules/core-style.md."
- 9 Dec 2026 (fix H5): tested first; a hit removes the whole item, noted in the news Doc.

### C7. War and conflict
- Old text: "War named only as backdrop to an economic or company story, attributed, neutral.";
  "Standalone war-event reports with no market or company angle: out."
- Source: "news-selection.md."
- 9 Dec 2026 (fix H5): tested first, overrides include rules. Wording only (review F39):
  reworded as IF / ELSE IF.

---

## D. Ranking

### D1. Economic: which two run and in what order
- Heading: "(Saad, 7 Dec 2026)".
- Evidence: "Exactly 2 Economic items run (true in all 100 past editions)."
- Old example: "Example (18 Aug 2026): construction PMI (topic 1) goes first, GASTAT crude
  output (topic 5) second. The team had run them the other way round."
- Source: "Saad's pick A, 7 Dec 2026; pages \"D1 mock-up\" and \"D check by month\"."
- 9 Dec 2026 (fix H7): fewer than 2 = run only what exists; regulator or ministry actions and
  OPEC+ decisions = topic 1; crude output = topic 1, so the example now ranks the two by the
  newer release.

### D2. Corporate order
- Heading: "(approved by Saad 7 Dec 2026: reader-first redraft)".
- Old example date: "Example (9 Nov 2026): ADES SAR 439.6 mn rig contracts vs Al Sagr about SAR
  29.6 mn policy ..."
- Source: "Saad's approval 7 Dec 2026; page \"D2 redraft\" (D2_PROPOSAL.md)."

---

## E. TASI bullet

### E1. TASI figures source
- Heading: "(approved by Saad 7 Dec 2026, with no secondary source)".
- Old lines: "Tadawul market summary page (Saad, 7 Dec 2026)"; "Read at 9:00 PKT (7:00 Riyadh),
  before the open, so it still shows the previous session. The page shows no date, so the run
  checks the TASI tile against the Detailed Daily report (6 Dec: 10,190.03, -0.33% on both) and
  stops on a mismatch."; "Company names (Saad, 7 Dec 2026)"; "Check the report's market date is
  the previous session before using it."; "Data history (Saad, 7 Dec 2026): every saved page is
  kept for good, by market date, so past work can be audited when a client asks or challenges a
  figure."; "Value traded change (Saad, 7 Dec 2026, the one calculation allowed besides house
  format): % change = today's Value Traded / previous session's Value Traded - 1 ... Seed: the 6
  Dec 2026 report (SAR 1,802,056,457.25) ... If the previous session's report is missing, the
  line gives the value only and the Doc says why."; "The bullet and slide 1 use the same
  fetched figures, so they can't disagree."; "IF Saudi Exchange can't be reached (Saad, 7 Dec
  2026): message Saad at once. There is NO secondary source: the TASI figures stay TK, flagged,
  until Tadawul is reachable again."
- Source: "S1 step 3; Saad's A2 (no team data file), B2, B4."
- 9 Dec 2026 (fix H4): IF the Tadawul report's market date is not the previous session: TASI
  figures stay TK and the run messages Saad. (Review F06.)
- 9 Dec 2026 (fix H8): value traded change is "one of three" calculations. (Review F10.)
- 9 Dec 2026 (fix H11): TASI tile against Detailed Daily mismatch: TASI and sector figures stay
  TK, the run messages Saad, other sections carry on; no run stop. (Review F13.)
- 9 Dec 2026 (fix H13): the seed report comes into main as the next piece.
- Owner-approved 9 Dec 2026 (R15): "Read at 9:00 PKT (7:00 Riyadh)" is now "Read from 9:10 PKT, before the Riyadh
  open" (review F26). "today's / previous session's Value Traded" is now "the latest session's
  / the session before it" (review F24, same meaning).

### E2. Which companies and sector
- Dated rulings and examples, verbatim: "IF flat (TASI shows 0.0%) (Saad, 7 Dec 2026) ...
  Example: 17 Sep, closed flat (-1.7 points), so decliners."; "Always exactly 3 stocks (Saad, 7
  Dec 2026). ... Example: 27 Oct, 5 stocks up 10.0%, bullet names 3."; "REITs count like any
  stock (history: named both times one was in the top 3, 20 Sep and 1 Nov)."
- Old wording: "the 22 true sectors".
- Source: "rules/global-tasi.md TASI rules."

---

## F. Global bullet

### F1. What each day covers
- Old line: "IF US markets were closed the day before (holiday): Asia only, as on Mon (8 Sep
  2026, Labor Day)."
- Evidence: "Approved by Saad 7 Dec 2026 (99 of 100 past days match)."
- Source: "global-tasi.md."
- 9 Dec 2026 (fix H9): IF the latest US session is the one the previous edition already
  reported: Asia only. "Closed" = the quote's date is not the expected session date. (Review
  F11.)

### F2. Where the lede sentence comes from
- Heading: "(Saad, 7 Dec 2026: Reuters only)".
- Evidence: "History: 93 of 100 credited Reuters alone; 3 used Bloomberg (20 Jul, 19 and 20
  Aug), 4 had no credit."
- Old lines: "IF none: alert, then a Reuters-credited copy ..."; "IF none: TK, FLAG."; "One
  retry at fill time (S3) for a TK lede."
- Source: "S1 step 3, S3 step 0b."
- "alert" became "message Saad" (changed 9 Dec 2026, R16: the news Doc notes it, no message); "TK, FLAG" is now "TK" (the glossary says a TK
  is always flagged); "fill time (S3)" is now "when the builder fills the deck (9:27 to
  9:30)" (review F28, stage names).

### F3. Which Reuters version
- Heading: "(Saad, 7 Dec 2026)".
- Evidence: "(78 of 79 past days)".
- Source: "global-tasi.md."

### F4. Index figures
- Heading: "(Saad, 7 Dec 2026)"; "Order (Saad, 7 Dec 2026)".
- Reason: "Yahoo was the only site a script could read on all 7 indices. Weak point: the
  bullet credits \"(Reuters)\" for its text while figures come from Yahoo; the saved page and
  time answer any client question."
- Table markers removed: "(Saad)" after the MSCI AC Asia Pacific Yahoo and Investing.com links.
- Test notes, verbatim: "Tested 7 Dec 2026 in Chrome (office PC). Yahoo and Investing.com: all
  pages open and show price and %. Reuters: all pages open with the right index name, but no
  price or % appeared in Claude's tab. Saad's own screen showed it (Nikkei 59,621.24, -0.54%,
  same as Yahoo), so the page works for a visible window. The run reads the % and the
  \"Delayed quote as of\" time; if the time is older than the session it needs, it moves to
  Yahoo. The first Mac test confirms the run's own window gets the figure."
- MSCI link note, verbatim: "Saad's Reuters MSCI link (.dMIAPSHD0NHK) is the Select High
  Dividend index, not the broad index; replaced by .dMIAP00000PUS, which is end of day only (no
  morning figure). Index used: MSCI AC Asia Pacific (broad, Japan included). Yahoo
  ^302000-USD-STRD read 245.13, -1.22% at the same time Investing.com read 245.16, -1.21% (7 Dec
  2026)."
- Old line: "IF a market is closed: it drops out of the line (F1 holiday rule)."
- Error days: "Asia: always exactly 3 indices (Saad, 7 Dec 2026). The 8 past days with 2 or
  fewer were errors and are marked \"don't learn from this\": 2026-08-18, 2026-09-27,
  2026-10-01, 2026-10-12, 2026-10-15, 2026-10-27, 2026-11-04, 2026-11-09."
- MSCI history: "History: 38 of 45 days with MSCI Asia Pacific read one way; 7 were mixed (16
  Aug, 1 Oct, 5 Oct, 12 Oct, 19 Oct, 27 Oct, 3 Nov), 3 of them already error days."
- More error days: "More past errors (Saad, 7 Dec 2026), also \"don't learn from this\": MSCI
  used but still mixed on 16 Aug, 5 Oct, 19 Oct, 3 Nov; Dow left out with no index flat on 13
  Aug, 25 Aug. Global error days in total: 14."
- 9 Dec 2026 (fix H9): IF one of the 3 Asian markets had no session: MSCI Asia Pacific takes its
  place. (Review F11.)
- 9 Dec 2026 (fix H10): every quote source's date is checked; wrong date = next source in order;
  all fail = TK. This replaces the Reuters-only "Delayed quote as of" check. (Review F12.)
  Changed 9 Dec 2026 (R03 and review 3 S01): see F4 rules 1 to 4.

### F5. An index that moved less than 0.05%
- Heading: "(Saad, 7 Dec 2026)".
- Evidence: "History: 2 decimals 12 days, \"flat\" 3, dropped with \"mostly\" 3 (28 Sep, 14
  Oct, 21 Oct)."

### F6. Order of indices
- Heading: "(Saad, 7 Dec 2026)".
- Evidence: "Never fails: tested on all 24 mixed up/down/flat cases (f6_stress.py)."; "(98 of
  100 past checks)".
- Old example date: "Example (3 Dec 2026)".

---

## G. The pick

Old section history, verbatim: "History (7 Dec 2026, G_HISTORY.md, g_history_check.py): in 6
practice runs (26 Nov, 30 Nov, 1, 2, 3, 6 Dec) Saad never answered the pick card; the run went
with its own list each time. Economic = 2 on 100/100 finals; Corporate 0 to 19 (median 8), set
by room (median 4 on days with 11+ results rows, 0 on 9 Aug and 8 Nov)."

### G1. No pick card
- Heading: "(Saad, 7 Dec 2026)".
- Reason: "Why: in 6 practice runs the card was never answered; the run's 9:25 default always
  decided."

### G2. The run's list
- Heading: "(Saad, 7 Dec 2026)".
- Old line: "Economic: the 2 chosen by D1." Now "the items chosen by D1" (fix H7: fewer than 2
  can run).

### G3. Saad's changes
- 9 Dec 2026 (fix H12): points to A2b for building on Saad's file; how Saad asks: settled 9 Dec by Saad, in the project chat.

---

## H. Decks

Old section history, verbatim: "History (7 Dec 2026, H_HISTORY.md, h_history_check.py): all
20 Mondays repeat Sunday's slide 3 (Friday close and change); 8 Sep carried 10 rows (US
holiday); other days 1 to 4 rows. Slide 1 held no Corporate on all 61 results days; 2 to 4 items
on no-results days (1 item once, 30 Sep)."

### H1. Two inputs disagree
- Heading: "(approved with change by Saad, 7 Dec 2026)".
- Old line: "TASI tile vs Detailed Daily is not H1: E1 stops the run on that mismatch."
- Source: "Saad's card, 7 Dec 2026 (old rule asked Saad and left a TK)."
- 9 Dec 2026 (fix H11): the TASI mismatch no longer stops the run (see E1).

### H2. Technicals late or missing
- Old text: "CUT by Saad, 6 Dec 2026: slides 4 and 5 are not built by the run."; "Updated 7 Dec
  2026: Saad sends the Technicals PPT between 9:35 and 10:00; the run adds slides 4 and 5 in the
  10:00 copy. Not sent by 10:00 = yellow TK, listed (A2b)."
- 9 Dec 2026 (fix H2): the live rule moved to A2b (and R1).

### H3. Not enough room
- Heading: "(approved by Saad, 7 Dec 2026)".
- Old lines: "so no white space is left behind (the 30 Sep case)."; "Economic always holds 2
  (C5)."; "Calendar rows are never cut for room (old rule asked Saad on results days)."
- Source: "deck-house-rules.md, S5 step 0; Saad's G and D calls (no questions, D2 order)."
- 9 Dec 2026 (fix H7): "Economic always holds 2" now reads "the items D1 picks (2, unless fewer
  exist)".

### H4. Slide 3 carry-over
- Heading: "(approved by Saad, 8 Dec 2026)".
- Old line: "Monday: all of slide 3 repeats Sunday's. This is standing practice (20 of 20
  Mondays), not flagged."
- Source: "deck-house-rules.md (Saad, 10 Nov 2026); H history check."

### H5. Slide 3 name too wide
- Heading: "(approved by Saad, 8 Dec 2026)".
- Old line: "Never a hand-made short name; the old name_overrides list is retired."
- Old line: "The first Mac test checks the longest names seen so far ..."
- Source: "deck-house-rules.md; H history check."

---

## I. Results

Old section heading: "I. Results (S4, 10:05 and 10:10)".

### I1. Which filings are results
- Heading: "(approved by Saad, 8 Dec 2026)".
- Evidence: "History (I_HISTORY.md): 613 rows; 494 quarters, 100 half-year, 6 full year, 9
  off-calendar."
- Source: "S4 step 2, stages.json; A2b."

### I2. Results figures
- Heading: "(approved by Saad, 8 Dec 2026)".
- Old lines: "Change column (SAR mn) = current - prior (Saad, 8 Dec 2026: allowed as the second
  B4 exception; the first is value traded). Tied on all 613 history rows."; "(history: 426 of
  426 fit)"; "Turned to loss / turned to profit: % cell blank, as the team did (91 rows)."
- Source: "S4 step 2, task-10; B4; I history check."
- 9 Dec 2026 (fix H14): results use the current quarter against the same quarter of the
  previous year; the change column is worked out from the rounded figures. (Review F16.)
- 9 Dec 2026 (fix H8): the change column is one of the three named B4 calculations.

### I3. Consensus
- Heading: "(approved by Saad, 8 Dec 2026)".
- Evidence: "History: 269 of 613 rows had consensus (Beat 125, Miss 144); none on half-year
  filers."
- Old lines: "Variance % = current / consensus - 1, the team's way (negative consensus: divide
  by the signed figure)."; "Variance is the third B4 exception (Saad, 8 Dec 2026)."; "Old rule:
  always \"-\" (no source on the runner, 25 Nov 2026)."
- 9 Dec 2026 (fix H8): variance is one of the three named B4 calculations. Fix H3: the
  Bloomberg sheet and columns are OPEN (A2b).

### I4. Results row order
- Heading: "(approved by Saad, 8 Dec 2026)".
- Old lines: "covered losses, smallest loss first (Saad, 8 Dec 2026)"; "Coverage list: given by
  Saad 8 Dec 2026 (39 companies, dmw/coverage/anb_coverage.csv; his own list, R1); he sends
  changes when coverage changes."; "Period labels are fixed: 3Q26, 1H26, FY26 ..."
- Evidence: "Coverage test (i4_coverage_check.py): exact order on 54 of 61 editions; breaks 29
  Jul, 25 Aug, 8 Nov. Earlier check: one or two largest-first runs on 43 of 45 editions; losses
  below profits 27 of 31; other periods at the end 17 of 19."
- Source: "task-10 step 5; I history check."
- 9 Dec 2026 (fix H13): the coverage list comes into main as the next piece.
- Wording only (review F40): "Period labels are fixed" is now "Period labels follow a fixed
  format, for example".

---

## J. Late news

### J1. Filed during the run
- Heading: "(settled by A2b, 7 Dec 2026)".
- Old line: "No tiers, no Maybe, no question to Saad (G)."
- Source: "A2b schedule approved 7 Dec 2026; old S4 step 3."

### J2. Filed after the last sweep
- Heading: "(approved by Saad, 8 Dec 2026)".
- Old lines: "No alert to Saad ..."; "The final Desktop list names it (\"filed 10:14, held for
  tomorrow\") so Saad sees it."; "Old rule: alert Saad with a drafted bullet for Include-tier
  filings (S5 step 1b)."; "History: the finals hold no filing times, so they can't show late
  filings."
- Wording only: "held for tomorrow" is now "held for the next edition" (review F21); "final
  Desktop list" is now "final check list".

---

## K. Finals

Old section heading: "K. Finals (10:15, results day 10:30)". Now "(checks from 10:09, results
day 10:20)".

### K1. A final check fails
- Heading: "(settled by A2b, 7 Dec 2026)".
- Old line: "No alert before the PDFs."
- Source: "A2b; old S5 steps 1, 1a."

### K2. Arabic does not match English
- Heading: "(approved by Saad, 8 Dec 2026)".
- Evidence: "History (K_HISTORY.md): 8 real Arabic figure errors in the finals (6 TASI, 1
  Global, 1 Corporate where the English was wrong)."
- Source: "S5 step 4; K history check."

### K3. Where the files go
- Heading: "(approved by Saad, 8 Dec 2026)".
- Source: "S5 step 5, 5b; config.md; A2b."
- 9 Dec 2026 (fix H3): output names are OPEN (A2b).

### K4. Cut-off
- Old title "Cut-off" is now "Delivery times" (fix C2/B1 gives "cut-off" one meaning: the last
  sweep).
- Heading: "(settled by A2b, 7 Dec 2026)".
- Old line: "Final files on the Desktop at 10:15 (10:30 on a results day); Saad saves by 10:30
  (10:45)."
- Source: "A2b."
- Owner-approved 9 Dec 2026 (R13, review F19): delivery times now match A2b: by 10:20 (10:35 on a results day).

### K5. Sales email (EMAIL MB)
- Heading: "(approved by Saad, 8 Dec 2026)".
- Evidence: "History: no past sales emails in the database or in Saad's Gmail (checked 8 Dec
  2026), so these old rules can't be tested."
- Source: "rules/email-mb.md."

---

## L. Calendars

Old section heading: "L. Next edition prep (after 10:30)". Now "Calendars (built 9:10 to 9:27,
A2b)" (review F20; owner-approved 9 Dec 2026, R14).

### L1. Which dates the calendars cover
- Heading: "(approved by Saad, 8 Dec 2026)".
- Old line: "The run builds both calendars itself from scratch, never from the team's file
  (A4)."
- Evidence: "History (L_HISTORY.md): edition day only on 95 event and 89 economic calendars; the
  rest showed the next day (all 11 economic ones on Sundays). No row ever dated Friday or
  Saturday."
- Old line: "No Bloomberg on the runner." Now "Bloomberg is not used."
- Dropped rule: "Dropped: the \"1-star with no figures, skip to a 3-star day\" rule (history
  can't show stars)."
- Source: "rules/calendar.md; L history check."

### L2. Which events go in
- Heading: "(approved by Saad, 8 Dec 2026)".
- Evidence: "General meetings only for a corporate action on the agenda (history: 20 of 21 were
  capital changes)."; "Out: conferences, board meetings and other non-actions (history: 4 rows
  ran)."; "History (L_HISTORY.md): dividends 289, calls/results 52, GMs 21, bonus 12, rights 9,
  listing 4."
- Source: "rules/calendar.md; L history check."

### L3. Which economic releases go in
- Heading: "(approved by Saad, 8 Dec 2026)".
- Evidence: "History: API on 12 of 19 Tuesdays, EIA on 18 of 20 Wednesdays, so the team missed
  some."; "History (L_HISTORY.md): US 207 rows, Saudi 43, other 13; 1 to 6 rows per edition."
- Source: "rules/calendar.md, S6; L history check."

## 9 Dec 2026, Saad's answers to the two open fix cards
- H12: Saad asks for changes during the run in this chat (the project chat with Claude).
- H13: Mapping.xlsx is the run's own file, not a team file.

## 9 Dec 2026, Saad's answers to Fable review 2 (dmw/reviews/2026-12-09-fable-review-2.md)
Saad, 10:59 AM PKT: "go with suggested for r01, 02 03, 13 to 16", "this chat r11".
- R01: C test order fixed (C6, C7, C4, C1 exceptions, C1 out list, C3, C2, C5, then "type not
  listed" last). Regulator or ministry action, OPEC+ and US Treasury holdings added to C2 item
  2. C5 Corporate line limited to types C1 to C3 include. C1 exception 8 now says a bonus-share
  capital increase stays out, so the new order keeps the old meaning of out item 12.
- R02: "only adds" defined in A2b: no rebuild, Saad's edits never changed or undone, the run may
  insert, reorder or remove its own items and fill its own TKs; a deleted item is never put back.
- R03: closed market = all three sources load and show the same older date; unreadable or
  disagreeing sources = TK; two or more Asian markets closed = the line runs with the indices
  that traded. The F4 OPEN line was removed.
- R11: the run messages Saad in the project chat with Claude, not Telegram.
- R13 to R15 approved as written, R16 changed (finals by 10:20, 10:35 on a results day; calendars built 9:10
  to 9:27; TASI read from 9:10, now with the Riyadh open as 12:00 PKT). R16: missing
  Reuters newsletters are noted in the news Doc, no message. These four were earlier filed as
  "wording only"; they are owner-approved changes.
- Not applied from review 2's suggested fixes, still open: R02 "archive, then edit in place"
  and the "-run" follow-on; R03 "rule 3 is skipped when MSCI Asia Pacific is already in the
  line" and "Sunday: the US part is the latest US session not yet reported".

## 9 Dec 2026, wording fixes from Fable review 3 (dmw/reviews/2026-12-09-fable-review-3.md)
No owner decision changed. S01: F4 rules rewritten so an unreadable source is skipped and the
first source with the needed session is used (the old fallback, kept with R03's closed-market
test). S02: "exactly 3" notes the R03 exception. S06: older log lines point to the 9 Dec
changes. S08: C7 is tested second; a backdrop war match continues to step 3.

## 9 Dec 2026, R3 browser rule (Saad, 11:10 AM PKT)
Saad: "I want claude in chrome and scripts used from chrome. no other browser use is allowed."
Claude had objected to moving every source to Claude in Chrome (the TKs came from the code:
no script read the Detailed Daily report, and tasi_fetch.py parsed the market summary page
badly; Claude in Chrome needs a live session and signs out daily). Saad heard the objection and
rejected it. Edge is removed from the run. Which step uses which tool is still open.
Saad, 11:11 AM PKT, approved the split: Reuters through Claude in Chrome, everything else
through a Chrome script (R3 item 3).

## 9 Dec 2026, Saad's answers to Fable review 3 (11:22 AM PKT)
- S03 approved: C2 item 2 excludes C5's never-Economic types and uncounted SAMA series; a
  regulator or ministry action about one named company is Corporate.
- S04 approved: Saad's edited or moved bullets are his; K2 still rewrites the Arabic twin when
  he changed only the English; chat requests always apply; deletions not put back this edition.
- S05: apply all: archive then edit in place (A2b, K3); build on the "-run" file until Saad
  closes his; odd-one-out swap skipped when MSCI Asia Pacific is in the line; Sunday US part is
  the latest US session not yet reported.
- S07: keep all three outcomes (written under the C order).
- S02: Saad: decide from history, no rules for cases that never happened. History (15 Jul to
  6 Dec): two Asian markets closed on 1 Oct 2026 (China and Hong Kong, National Day); the
  edition ran Nikkei 225 and MSCI Asia Pacific. Rule written to match. All three closed never
  happened in history; no rule. Note: 1 Oct and 27 Sep (China Mid-Autumn holiday, Nikkei and
  Hang Seng only) were earlier marked as Asia error days; both fall on Chinese holidays.
- S01: Saad asked for a holiday source for the index countries instead of the source-date test;
  OPEN until he picks one.
- S01 settled 11:27 AM PKT: Saad approved each exchange's own holiday calendar (JPX, HKEX,
  Shanghai SE, NYSE), saved once a year. This replaces the source-date closed-market test.

## 9 Dec 2026, Saad approved the review 2 Medium batch (11:30 AM PKT)
- R06: sweep time = start time, saved; no saved time = 10:00 previous run day; date-only pages
  in if after the previous edition's date or today and not in the archive; SPA, GASTAT, SAMA,
  Arab News are Riyadh time; Zawya OPEN (office-PC test).
- R07: pre-Zakat profit is the one extra SAMA series (topic 5); other SAMA series Left out;
  government-to-government MoUs Left out, company MoUs run (C3); energy = official output data,
  daily prices stay out.
- R08: "TASI figures" and "match" defined; both Tadawul reports date-checked; D2 uses latest
  saved market caps when TASI figures are TK.
- R10: headline-only check at 10:14 (10:29 results day) feeds the J2 held list only.
- R04, R05 bonus wording and R09 were already fixed in 56d1f6e.

## 9 Dec 2026, Saad approved all R12 items a to n as suggested (11:31 AM PKT)
Written into A2b, glossary, R1, R2, B3, B5, D2, E2, F2, F4, H3, H4, I1, I3, L1.

## 9 Dec 2026, final review (Fable review 4, dmw/reviews/2026-12-09-fable-review-4.md)
0 blockers, 8 should-fix wording findings (T01 to T08), all applied to match rules Saad already
approved: copy 2 holds no results; results-day test uses the previous edition's last sweep;
"another period" defined by the day's main period; K5 bands match I3; a ministry action about
one company is Corporate; return from the "-run" file; history database named as a run file;
C3 limited to company MoUs.


## 9 Dec 2026, live audit, TASI card (4:27 PM PKT)
The TASI card's DoD % and YTD % had no source in the tree, and B4.4 allowed no calculation for
them. Saad approved adding both to B4.4. Saad then set the repo CSVs (one per series, UTF-8) as
the only data store; the claude.ai Sheet "Market Database" was a temporary view. Both
calculations use the TASI CSV's Close column. Both are shown at one decimal (Saad, 4:30 PM). Check: the sheet's 8 Dec row matches
Tadawul's Detailed Daily report (close 10,182.37, value 2,444,284,739.65).
E1.3 tile check removed, with the "Match" definition and the H1 note: daily figures are
appended to the dated history CSVs, so the date is set at the pull (Saad, 4:34 PM).
TASI card close shown at 2 decimals (Saad, 4:32 PM).
Index Performance (Saad, 4:40 PM): MTD, Value DoD, 1Y, 3Y, 5Y added to B4.4. All tie to the
6 Dec deck and to the team file "DMW - Main.xlsx" (Formula sheet). Value 3M and 6M (Saad, 4:43 PM): the team file's
average-vs-previous-average method, with two fixes: no fake Fri/Sat rows (the file had copies of
3 Dec on 4 and 5 Dec) and the boundary date counted once. 8 Dec: 3M -18.2% (file -18.9%),
6M -17.5% (file -17.6%).
Nomu card (Saad, 4:54 PM): same rules as the TASI card, from the Nomu history; value in SAR mn.
Nomu Index Performance (Saad, 4:56 PM): same 9 rules as TASI Index Performance, from the Nomu history.
Sector tables (Saad, 5:21 PM): normal mornings copy Last Close, 1D % and YTD % from Tadawul's Indices Performance page per sector (E1.3 line "not used" replaced). When that session is no longer shown, B4.4 allows sector DoD and YTD from the sector history CSV, each close checked against Tadawul's Prev. Close.
No-wrap rule (Saad, 5:31 PM): no table row on slides 1 to 3 wraps; added at the top of H5.
H5.2 shrink-to-fit removed (Saad, 5:32 PM): text is never shrunk. Open: what to do when a name is wider than its column.
Sector short names (Saad, 5:42 PM): Tadawul names except Consumer Discretionary and Consumer Staples (the two that did not fit one line).
Slide 3 (Saad, 5:46-5:47 PM): every Last Close at one decimal (B4.2); EN template slide 3 name columns all 1.75 in, data columns 0.50/0.45/0.50/0.50 (s3.tasi both halves, s3.markets, s3.global).
Slide 3 (Saad, 5:59-6:00 PM): every %Δ column 0.50 in, taken from the gap between the halves (0.30 to 0.20 in); margins stay 0.40 in. s3.markets 3.75 in, s3.global moves to 4.35 in (3.75 in), s3.chart1 3.75 x 2.15 in.
Slide 3 (Saad, 6:03 PM): header "Fwd P/E*" shortened to "P/E*" (footnote "*Forward P/E" keeps the meaning).
E2 (Saad, 6:09 PM): the TASI bullet takes its 3 companies and its sector from the filled slide 3 Top Performers / Top Laggards tables, not a second read of the reports.
E3 (Saad, 6:17 PM): TASI trading value sentence uses "increased/decreased by X% compared with the previous session".
E3 (Saad, 6:19 PM): opening "TASI rose X% (N points)" / "TASI fell X% (-N points)", minus kept on down days.
E3 (Saad, 6:22-6:23 PM): verbs follow the size of the move in up/down pairs (under 1.0% edged up/down, 1.0-<5.0% rose/fell, 5.0-<9.5% jumped/slumped, 9.5-10.0% surged/plunged), for TASI opening, sector and companies. Replaces the fixed rose/fell opening.
E3 (Saad, 6:26 PM): when the 2nd and 3rd companies fall in different bands, the 2nd joins the 1st under its verb; the 3rd gets its own ("A and B surged 10.0% and 9.0%, respectively, followed by C, which rose 4.6%").
E3 (Saad, 6:30 PM): "which ..." verb column approved (inched up/down, increased/decreased, climbed/dropped, soared/tumbled) so no verb repeats; checked against Reuters/Yahoo headlines and style notes.
E3 (Saad, 6:32 PM): flat-day opening "TASI closed flat at N (N points)." (one verb; Argaam/Arab News form).
B4.4 (Saad, 6:34 PM): TASI points change allowed as a calculation (Close - previous Close, 1 decimal). 8 Dec: 10,182.37 - 10,219.94 = -37.57, shown -37.6 (cross-check: -0.37% = Tadawul). E3: exactly 0.0 points reads "TASI closed unchanged at N."
Mapping.xlsx (Saad, 6:40 PM): Preferred Name and Preferred Sector columns deleted; never used for names or sectors (EN or AR).
R1 (Saad, 6:41 PM): Bloomberg tickers come from a list the user pulls from Bloomberg once a month.
Still open from this audit: the TASI CSV's path (set by the Market Database import PR).
Charts (Saad, 6:56 PM): all three chart boxes 3.75 x 2.20 in. Slide 1: s1.chart2 moves to 4.35 in, middle gap 0.20 in (s1.charts columns 3.75/0.20/3.75); slide 3: s3.chart1 height 2.20 in.
A2c (Saad, 6:59 PM): chart designs learned from the team DMW Graphs - EN/AR.pptx (TASI Performance, P/E & DY, Sector YTD).
- 9 Dec 2026: A2c TASI Performance chart window start fixed at 1 Jan 2025 (Saad).
- 9 Dec 2026, 7:07 PM: A2c DY series left empty (Saad); open item to solve later.
Still open (Saad, 6:51 PM, due end of Dec 2026): re-pull Bloomberg list with ID_ISIN and LONG_COMP_NAME and Nomu included (9 Dec file: 270 Main Market tickers, ISIN/Long Name "#N/A Review", no Nomu; BURUJ, NAMA, UCA, WATANI in Mapping but not in the list).
Still open (Saad, 7:07 PM): DY series source for the P/E & DY chart; chart DY left empty until solved.
- 9 Dec 2026, 8:14 PM: A2c year-end P/E marked open item (Saad); DMW EN artifact font switched to Segoe UI (Saad: most real DMW uses it), charts drawn as SVG with Segoe UI text.
- 9 Dec 2026, 8:20 PM: slide 1 Index Performance header "Value Traded (SAR bn)" -> "Value Traded" (EN+AR), since DoD/3M/6M are % changes (Saad).
- 9 Dec 2026, 8:24 PM: TASI Performance chart value traded switched to SAR bn to match the TASI card; TASI card stays bn, Nomu card stays mn (Saad).
- 9 Dec 2026, 8:41 PM: Sector YTD chart uses the team short sector names (22, from DMW - Main.xlsx "Sector Index New") (Saad).
- 9 Dec 2026, 8:42 PM: correction: "our short sector names" = Mapping.xlsx sheet appendix, column Preferred sector (Saudi Exchange sector -> Preferred sector); chart uses that list.
- 9 Dec 2026, 8:46 PM: short sector names standardised (Saad approved Claude list): plain words, no periods, & for and, max 20 chars; written to Mapping.xlsx appendix Preferred sector + sorted list; sector chart uses them. No published standard found (S&P/MSCI full names; SAMA bulletin has none; CMA uses Tadawul names).
- 9 Dec 2026, 8:56 PM: A2c rewritten to the approved deck-theme designs (TASI Performance, Sector YTD: horizontal bars, green/red, % axis + vertical gridlines, no tags, short names). P/E & DY keeps team design until data solved.
- 9 Dec 2026, 9:04 PM: slide 3 global tables and sector forward P/E arrive on normal days in one Excel file from Saad (A2 item 4).
- 9 Dec 2026, 9:06 PM: double rounding found (Health Care YTD -19.5% -> -19.4%). New rule TREE B4.6: round once from full values via dmw/lib/fmt.py; no hand-typed calculated figures; tie-out dmw/audit/check_slots.py before every publish (56 slots checked, 0 mismatch after fix).
- 9 Dec 2026, 9:20 PM: calendar tables grow or shrink with the day's rows; every row L3 allows goes in (template row count is no limit).
- 9 Dec 2026, 9:21 PM: L3.3 "no figures" deleted (Saad: wrong); API and EIA rows carry Prior and Estimate like any other row.
- 9 Dec 2026, 9:24 PM: L3.2 deleted (Saad: GASTAT and SAMA calendars are not used for the economic calendar). L3 renumbered.
- 9 Dec 2026, 9:25 PM: new L3.2 (Saad): Saudi rows from the Argaam calendar and investing.com calendar with KSA selected.
- 9 Dec 2026, 9:37 PM: GASTAT statistical release calendar added back to L3.2 (Saad), after it alone had the right 9 Dec dates (BCI Nov; IPI on 10 Dec, Argaam showed 9 Dec).
- 9 Dec 2026, 9:39 PM: Saudi Arabia's IMF advance release calendar (DSBB) added to L3.2 (Saad); SAMA's own ARC PDFs return 404.
- 9 Dec 2026, 9:40 PM: L1.3 (Saad): on a Saudi date clash the official source wins (GASTAT, IMF advance release calendar), not Argaam or investing.com.
- 9 Dec 2026, 9:40 PM: Saudi row filter learned from history (Saad): only series seen in the history economic calendar (11 series, 15 Jul-6 Dec); no SAMA rate decision, weekly SAMA items or BCI ever shown.
- 9 Dec 2026, 9:41 PM: empty Event Calendar row was published. New TREE B4.7 (tables carry exactly the day's rows; empty template rows deleted); check_slots.py now fails on an empty row inside a filled table (tested on a blanked copy).
- 9 Dec 2026, 9:48 PM: L3.1 (Saad): each US release judged on its own against the history (series seen before goes in), not by matching past Fed days as a whole.
- 9 Dec 2026, 9:49 PM: new TREE B4.8 (Saad): Source lines name the sources actually used that day, not a static list (history printed "Argaam, Bloomberg" in all 101 editions, never updated).
- 9 Dec 2026, 9:50 PM: new L3.5 (Saad): economic calendar rows in release-time order, as investing.com lists them.
- 9 Dec 2026, 9:51 PM: one-decimal house style stays for policy rates too (4.25% shows 4.3%); Saad: known to be imprecise but fixed by client rules.
- 9 Dec 2026, 10:21 PM: new L3.6 (Saad): Saudi Prior = previous period's figure as GASTAT/SAMA first printed it (revisions ignored), Estimate "-". Verified vs history for IPI, Trade and Reserves (SAMA Reserve Assets xlsx).
Still open (Saad, 8:14 PM): year-end P/E source for the P/E & DY chart; chart left empty until solved.
- 9 Dec 2026, 11:00 PM: Saad asked to settle the 10 Dec audit's missing/conflicting rules from the history DB. Added: E3 sector sentence, bullet names (Long Name + ticker), "(Tadawul)" credit, sentence order; A2 slide 3 tables 5 rows sorted by 1D %; A2.5 slide 1 date line; L3.5 Saudi rows first; L3.7 US no-forecast "-"; new L4 calendar row format (date, event wording, econ names, one decimal). Glossary trading-name line narrowed to slide 3. Still open for Saad: value traded change source (E1 archive vs B4.4 CSV; same figure on 100 of 100 days) and E2 1-decimal vs B4.6 no re-rounding.
- 9 Dec 2026, 11:04 PM: E1 value traded change now comes from the TASI CSV (Saad: "csv"), not the Detailed Daily archive; the archive seed line removed. Gap 12 closed.
- 9 Dec 2026, 11:08 PM: company % change is computed from the two sessions' Detailed Daily closes and rounded once (Saad: "do not round twice"); Tadawul's printed 2-dp % is a tie check only. B4.4 and E2 updated. 9 Dec: ALRAJHI -0.3% to -0.2%, SAUDI ARAMCO -0.2% to -0.1%, LIVA 5.9% to 5.8%. Gap 10 closed.
- 9 Dec 2026, 11:13 PM: Regional Markets Saudi (TASI) row filled from the TASI card figures, not Bloomberg (Saad: TASI was TK although the data was there); P/E* stays Bloomberg. A2.1 updated.
- 9 Dec 2026, 11:39 PM: Regional Markets close sources set (Saad): Yahoo for DFM, ADX, KSE (Premier), QE, EGX (EGX100 EWI); Investing.com for MASI; msx.om for Oman; bahrainbourse.com home page for Bahrain; Lebanon from the Bloomberg Excel. Each tied to the CSV previous close. Excel STOCKHISTORY tested by Saad: did not work. Beirut SE daily bulletin has no BLOM index and is a day old.
- 9 Dec 2026, 11:49 PM: commodities (Saad): Gold, Silver, Wheat, Aluminum from the Bloomberg Excel (Investing/Yahoo differ over 30 days); Naphtha, Ethylene, Urea always Bloomberg; WTI, Brent, Nat Gas, Sugar from Yahoo. Cotton open.
- 9 Dec 2026, 11:52 PM: SOFR 3M/6M from FRED SOFR90DAYAVG/SOFR180DAYAVG (Saad sent the FRED file; matches the CSV on all 1,731 shared days). FRED is not reachable from the office PC or the built-in browser; Saad downloaded it. Note: the 6 Dec final printed SOFR 6M 3.89 / MTD 11 bps, which looks copied from SOFR 3M (180D avg was 3.79).

## 10 Dec 2026 00:08 PKT: Arabic company names (E1.4)
Saad: the daily report can be viewed in Arabic by switching Tadawul to Arabic first. Rule: AR company
table names come from the Arabic Detailed Daily, as printed, matched to the EN row by list and position
with a close and % tie check. 9 Dec: 20 of 20 rows tie.

## 10 Dec 2026 00:09 PKT: Arabic sector names (E1.3/E1.4)
Saad: same process as EN, with the website switched to Arabic. AR sector names = Indices Performance page
in Arabic, as printed, matched by index code. 9 Dec: 10 of 10 rows.

## 10 Dec 2026 00:13 PKT: Arabic deck wording
Saad: mimic the EN steps on Tadawul and Argaam in Arabic; slide 1 date changes daily like EN; calendar
dates are Claude's call; event/company wording from Argaam AR, else translate as history usually does and
test against it; charts translated; K figures yes. Written into TREE "Not branches" as the Arabic deck rule.

## 10 Dec 2026 09:08 PKT: built-in browser primary; tiny volumes
Saad: the built-in browser has been working fine, make it primary (R3 rewritten; Reuters stays on
Claude in Chrome; Chrome scripts become the fallback; Edge still never). Gap 22: confirmed from the
history DB that tiny volumes print 0.0 (13 rows, 25 Aug to 1 Dec 2026); written under B4.

## 10 Dec 2026 09:12 PKT: archive keeps values, not pages (gap 16)
Saad: "we don't need the page, just the values we care about in csv". Glossary Archive, E1 and F4
quote-page lines changed: the archive holds the values the deck uses as CSV (source, page, time
read, value); pages are not kept.

## 10 Dec 2026 10:04-10:05 PKT: Global bullet Asia sentence (F2)
Backtest of 100 EN finals: the Asia sentence opens "Asian ..." in 99, "on <day> morning" in 74;
0 of 45 MSCI Asia Pacific bullets show a "mixed" lede over one-way figures. Saad: TREE wrong, apply a
permanent fix. F2 now: house form "Asian stocks <direction> on <weekday> morning" (Sunday "on Friday") +
the Reuters reason clause; direction from the figures (F6), never from Reuters. Checks:
dmw/lib/global_bullet.py check_asia_sentence() and check_asia_direction(), before every publish.

## 10 Dec 2026 10:06 PKT: small index moves (F5)
Saad: add "marginally" and the 2-decimal rule. F5 now: a move of 0.05% or less (rounded once to 2 dp, not
0.00%) prints "<verb> marginally by x.xx%" in its own clause; 0.00% "was flat"; never 0.0%. History: 90 of
100 finals pass the new check (the 10 misses are older wordings). Check: check_small_moves().

## 10 Dec 2026 10:09 PKT: history DB, off-form Asia sentences
Saad: no looser check; correct the DB by flagging, text kept. dmw/history/apply_style_flags.py adds
item_flags 'asia_form_off' (wording only; never teaches the Asia sentence form).
10:09 PKT: Saad flagged US openings other than "U.S. stocks" (US stocks, U.S. stock indexes, Wall Street,
US equities): item_flags 'us_form_off'; F2 now says the US sentence opens "U.S. stocks" (check_us_opening()).
10:18 PKT: Saad: add the US rule. F2 US sentence = "U.S. stocks closed higher/lower/mixed on <US weekday>," from
the figures + Reuters reason clause (check_us_sentence()); bullet built by global_bullet.en()/ar() in the run.
10:21 PKT: Saad: Asia part must not repeat info from the US part; repeated part removed (F2, check_asia_repeat()).
10:23 PKT: Saad: flag the past Asia-repeats-US bullets: item_flags asia_repeats_us.
10:25 PKT: Saad: figure line must be a sequence the history supports. F5 refined: small move alone in its direction = "marginally by"; shared direction = in the respectively list, no marginally (23 Jul, 3 Dec).
11:03 PKT: Saad: flag 21 Jul and 6 Aug (index order off, same direction): item_flags order_off.

## 10 Dec 2026 6:40 PM PKT: mixed-day index order (F6)
Saad (decision card, 13 Dec edition thread): on a mixed line the direction holding the biggest move goes first
(was: up first). History: largest move first 32 of 42 mixed lines, up first 27 of 42
(dmw/audit/2026-12-10/global-bullet-study.md). Built in global_bullet.mixed_order() (EN and AR). A tie between the
biggest up and down move has no rule: the bullet is TK.

## 10 Dec 2026 8:48 PM PKT: Arabic dividend distribution wording and Investing.com in Arabic
- Dividend distribution rows in the Arabic event calendar read "توزيع أرباح نقدية (x ريال للسهم)", the form of the Nov-Dec 2026 finals (20 of 29 rows). The older "صرف أرباح نقدية (ريال سعودي x/للسهم)" rows are flagged ar_form_old in the history DB.
- Arabic source lines write Investing.com as "إنفستينغ.كوم", as every Arabic final does.
- Saad, 13 Dec edition backtest.

## 10 Dec 2026 8:50 PM PKT: sector tie in the TASI bullet (E3)
- Two sectors tie when they show the same figure at 1 dp, even if Tadawul's 2 dp figures differ. Both are named.
- History had no consistent rule (9 cases: 3 fit 2 dp, 2 fit 1 dp, 1 true tie, 3 named the smaller mover, now flagged sector_wrong). Saad took Claude's recommendation.

## 10 Dec 2026 9:20 PM PKT: health check fixes from Saad's earlier calls (architecture Doc, "work on each one until all have grey outline")
- C1: E1 and "Files the run may open" now follow the glossary: values kept as CSV in the archive, pages never kept (Saad's 10 Dec call).
- B1: Key Constituents is on the Indices Performance page, not the market summary page (10 Dec audit, gap 17). New glossary entry for the page.
- C7: companies.csv is the only ticker source; the monthly Bloomberg list updates it and logs to companies_history.csv (Saad, 9 Dec). Mapping.xlsx stays only for sector short names (A2c.3).
- K4: dmw/audit/archive.py writes data/<market date>/archive.csv (file, source, page, time_read, item, value) from the day's extracts; run.sh step 1d.
- F5: dmw/archive/seed_from_history.py seeds dmw/archive/editions/<edition>.csv from the history DB's last edition (B5); past_items.py lists them for the repeat test.
- K3: check_slots.py takes the edition date and recomputes every slide 3 global table figure from the market CSVs, plus each named Global bullet index figure.
- The Bloomberg Excel's S&P, Nasdaq, FTSE, STOXX, DAX, Nikkei, Shanghai and HSI rows are read as a cross-check: Yahoo's close is written when the Excel's same-day close matches it (Saad, 10 Dec 09:10 PKT).

## 10 Dec 2026 9:26 PM PKT: Saad's answers on the health check questions
- TASI P/E: the Excel's single TASI forward P/E (J35) goes to "TASI Fwd P/E 2Y"; 1Y is left blank. Finals matched 1Y until October and 2Y from mid-November (Nov 13 of 22, Dec 3 of 4), when Bloomberg rolled the forward year. Claude first recommended 1Y on the whole-history count (75 of 101), then corrected it; Saad picked 2Y on the card (9:27 PM). The 3 Dec 2026 CSV row looks swapped (1Y 13.0611, 2Y 13.6548): flagged, not changed.
- Technicals PPT: sent in the Claude app chat like the Excel, saved as dmw-technicals-en/-ar.pptx in the day's data folder.
- K7: companies.csv updated daily from Indices Performance Key Constituents (dmw/data/update_companies.py).
- K5: live templates in dmw/templates/; sector short names copied to dmw/data/sector_short_names.csv.
- Consensus (I3): from Saad's Bloomberg Excel; its layout waits for the first Excel that carries it.

## 10 Dec 2026 9:29 PM PKT: reads, Reuters, PDFs
- F6: Claude reads each page itself (option a); every read is saved with dmw/readers/save_extract.py (R3.5).
- F2: Reuters lede from Gmail: tradingday@thomsonreuters.com and morningbid@thomsonreuters.com (Saad allowed the Gmail search).
- U2: PowerPoint is on the office PC; dmw/output/finish_decks.py inserts the Technicals slides and saves PPTX + PDF (not yet run there).

## 10 Dec 2026 10:04 PM PKT: Mac does the whole run
- A2b: the Mac reads, builds, runs PowerPoint for Mac (slides 4 and 5, PDFs), writes the Desktop copies and pushes the finals; the office PC pulls them at 10:20 and copies them to its Desktop. PC finish script stays as backup. Replaces the 9:30 PM split.

## Scheduler and relative timeline (10 Dec 2026)
- Saad 10 Dec 2026 10:30 PM PKT: the run's timeline is to be relative, each step starting when the one before it ends, not
  at fixed clock times. A2b is being reworked in steps; the lines below are settled so far.
- A2b start: old "9:10: the scheduler starts the run". Now 7:15 AM PKT (Saad approved 10:34 PM PKT). Reason: the Mac is on
  from 7:00, Trading Day reaches Gmail at about 3:00 AM PKT (Gmail, 3 to 10 Dec), Tadawul pages are up the evening before.
- A2b Asia: old "Asia is read once at 9:10, never re-read." Now read once at 9:30 AM PKT, fixed (Saad 10:34 PM PKT: "by
  then reuters article is updated for asia").
- F2 Asia source: the Reuters Asia markets story on reuters.com, read in the browser at 9:30 (Saad 10:37 PM PKT). Morning
  Bid reaches Gmail at about 11:00 AM and 4:30 PM PKT, so it is not today's Asia at 9:30.
- B1 window needs no change: it already runs from the previous edition's last sweep to this edition's last sweep, so it
  is relative (Saad 10:32 PM PKT rejected a fixed cut-off and one tied to his "go").

- 10 Dec 2026 11:25 PM PKT (Saad, card): a source figure that differs from a filled CSV cell no longer stops the run. The cell is kept, the rest is written, and the difference is posted in the chat. Why: at 7:15 nobody can fix a stop (9 Dec Nasdaq 0.002 and FTSE 0.03 gaps stopped the Mac test).
- 10 Dec 2026 11:19 PM PKT (Saad): results day = any result found by any news check up to 10:15; a result filed after 10:15 goes to the next edition. Files and changes come through the project chat.
- 11 Dec 2026 12:03 AM PKT (Saad): paid press releases are not news (C1 out list item 16). Found in the first live news test (Alistithmar Capital rename, Argaam paid release).
- 11 Dec 2026 12:04 AM PKT, Saad "yes": when a source shows no publish time, page order breaks the tie (higher on the page goes first), in D1 and D2. Live test 13 Dec edition: HRSD labour rules stays ahead of October industrial production. rank.py uses items.csv row order, which news.md now says must follow page order.
- 11 Dec 2026 12:20 AM PKT, health check clean-up (Saad: "I need these resolved"): A2b, glossary and times now carry Saad's two timelines (7:15 start, his review 9:30-10:00, results by 10:15); R3 and B4.4 say Claude in Chrome on the Mac for the scheduled run (C8); H1 points to SOURCES.csv (C6); B4.4 lists the slide 3 calculations and E1/I2/I3 cite it (C2); E1.3 keeps the report date check (C9); A2 OPEN lines answered by SOURCES.csv (B2); blank pre-index closes mean no data (K8).
- 11 Dec 2026 12:11 AM PKT (Saad): C3 sector 1D and YTD computed from the sector CSVs, rounded once (E1.3, B4.4; build.py); C4 no font ever shrinks, Results room comes out of Corporate (H3.4); C5 YTD chart uses the table names (A2c.3; charts.py); K6 a page that will not open gets 3 tries a minute apart, then skipped with an alert (R3.3; prompts). 13 Dec build: 0 of 75 computed slots off.
- 11 Dec 2026 12:31 AM PKT (Saad, approved): Results table look: navy band, white group row with navy text, one light-blue column header row under a navy rule, grey row lines (dmw/output/insert_results.py).
- 11 Dec 2026 12:38 AM PKT (Saad, card): consensus variance = (current - consensus) / size of consensus, so a Beat is always plus (TREE I3; dmw/news/results.py). Replaces the signed divisor.

## 12 Dec 2026, SPA removed as a news source (10:33 PM PKT)
- Saad: SPA (spa.gov.sa) is not an allowed source. Removed from B2 (approved list and step 4),
  the Riyadh-time line, sweep.py's approved list and the AR source tag map. The 13 Dec Rabigh
  water-filter item drafted from SPA is out unless an approved source carries it.

- 12 Dec 2026, news sources (Saad, card 10:40 PM PKT): Economic and Corporate news come only from Tadawul, Argaam, Zawya and Arab News. GASTAT and SAMA websites are dropped as news sources (no past item credits them); GASTAT stays for the economic calendar. TREE B2 step 4 removed.

- 12 Dec 2026, B1 date-without-time (Saad, 10:48 PM PKT): an item dated the previous edition's day with no time is IN (unless already run, B5). The old rule (only dates after the previous edition's date) wrongly dropped afternoon news.

- 12 Dec 2026 11:12 PM PKT (Saad, card): the Market Database Claude Sheet is updated after every market CSV update (CSVs stay the master; replaces 'temporary view, no mirror' of 9 Dec).

- 13 Dec 2026, audit fixes settled from the history DB (Saad, 13 Dec 9:08 AM PKT "make all the fixes"): Arabic results names use Long Name - Arabic (history 542 of 604 rows; was Short Name, audit C-20). The results-day test and results.py share one I1 filter (Main Market, no REIT or fund, filed by the cut-off; audit B-09, B-10); results.py's cut-off is the last sweep, not the time of the call (B-11).

- 13 Dec 2026, audit text fixes (Saad, 13 Dec 9:08 AM PKT "make all the fixes"); each stale line now follows the later dated call already in this log: C-02 J1, J2, K times = the A2b last sweep (10:15 / 10:30) and finals; C-03 A2b fixed action 3, E1 and B2 follow R3.3 (3 tries a minute apart; 11 Dec 12:11 AM); C-04 the Asia lede is read once at 9:30, the F2 retry is for the US lede (10 Dec 10:34 PM); C-06 SOURCES.csv and docstrings say Claude in Chrome on the Mac (11 Dec 12:20 AM); C-07 E1.3 and B4.4 say sector 1D and YTD come from the CSVs (11 Dec 12:11 AM); C-08 A2.4: Yahoo and site rows take their SOURCES.csv source, the Excel cross-checks (10 Dec 09:10); C-09 rates Last Close at 2 decimals (history DB 424 of 424); C-10 I2.3 cites B4.4; C-11 G1 review 9:30; C-12 the Mac runs everything, the office PC pulls (10 Dec 10:04 PM); C-13 read.md reads the L3.2 Saudi calendars; C-18 SAMA and GASTAT data arrive through approved news sources (12 Dec); C-19 the paid press release test is in the triage order.

- 13 Dec 2026, B-03 (audit, Saad "make all the fixes" 9:08 AM PKT): A2b "Working on Saad's file" built in code. Saad's edits = Desktop deck minus the last copy the run wrote (as the run built it); they are laid onto each new run deck (cells, bullets per paragraph, deleted shapes). Locked file or changed slide count: "-run" copy + ALERT. Not built: K2 Arabic twin rewrite (ALERT only); a picture he changed is listed, not carried.

- 13 Dec 2026, Saad's calls on the audit (Doc "Audit fixes: calls only Saad can make", 9:56 AM PKT):
  - Effort (C-01, B-05, T-01): every stage at medium (R2.1; dmw_run.py passes --effort medium and refuses any other model or effort). Replaces low.
  - News (C-05): build.py's news-items.csv path is removed; items.csv, rank.py and insert_news.py are the only news path.
  - Calendars (C-14): no 9 PM evening stage; Argaam is read at 7:15 with the other calendars (A2b, L1).
  - yfinance (C-15): kept, written into R3.5 as the one exception to page reads.
  - Market summary page (C-16, C-07): kept only as a cross-check of the TASI close (E1.3); a difference is a message.
  - History DB (C-21): signed off as it is, no 5-date spot check.
  - TASI valuation (D-02): 3 Dec 1Y and 2Y swapped back (13.6548 / 13.0611). From the team's 13 Dec "DMW - Data.xlsx" (Best PE sheet, SASEIDX; Saad 10:05 AM PKT: use it): 9 Dec 1Y filled (13.4875, empty cell), 10 Dec added (13.54 / 12.909, 2Y = the deck's 12.909x). The team sheet's 8 Dec row repeats 7 Dec exactly and its 6 Dec row repeats the swapped 3 Dec, so neither is a real print: Saad (card, 10:08 AM PKT) left both dates out.
  - D-03 stale rate columns: left. L-16 old archive files: kept.
  - Corporate room (T-02): 1,300 characters on slide 1; 5,400 on slide 2 less 115 per calendar row; results day: slide 1 Corporate goes to the Results table (13 rows), 160 characters of slide 2 per extra results row (rank.py). Peaks unchanged on 15 Jul-10 Dec finals.
  - Bullet length and forms (T-03): WRITERS.md as built from Saad's 8 Dec marks (Corporate 36-93 words, EN opens Long Name + ticker, fixed source tags).
  - Reuters copies (T-04): removed; a Reuters lede that will not open is TK (F2.2).
  - ANB in results order (T-05): with the rest (I4).
  - Zawya time zone (T-07): Zawya's page source carries each article's time in UTC (article:published_time, GMT+0000; Cenomi Centers story 11 Dec 05:25Z). Saad (card, 10:03 AM PKT) chose to use that stated UTC time, converted to PKT, instead of the Riyadh guess. sweep.py treats Zawya as UTC.
  - Tolerances (T-08): written into B4.9 as coded.
  - One sweep at a time (T-10): kept (A2b).
  - Sector 1D tie check (T-11): computed 1D at 2 dp must equal Tadawul's printed %; a miss is a message, not a stop (E1.3; build.py).
  - TASI chart right axis 0 to 20 SAR bn (T-12): kept (A2c.1).
  - Heartbeat (T-13): built: dmw_run.py heartbeat + one self-restart after a crash; dmw/ops/watchdog.py (launchd every 5 minutes) restarts a stopped run once, then alerts.
  - T-06 sales email forms come from Saad's 234 past emails (10 Dec 10:20 PM PKT, G: submissions folder); T-09 more than 20 company changes in one update stops it and messages Saad (10 Dec).
- 13 Dec 2026 9:15 PM PKT, Saad: slide 3 Arabic company names fall back to companies.csv Short Name - Arabic (by code) when the Arabic Detailed Daily is missing or stale; never TK for that reason (TREE E, build_ar.py).

## 14 Dec 2026, Argaam lists GASTAT releases a day early
- Saad (chat): Argaam's calendar showed GASTAT's November CPI and Average Prices of Goods and Services report under 14 Dec, but both are 15 Dec releases. Added as an example under L1.3 (the official publisher wins on dates). Open: the Average Prices report has no row in the economic calendar history, so L3.2 keeps it out unless Saad adds the series.

## 14 Dec 2026, API row figures and ANB Rough item order
- Saad: follow the history for the API row: "-" as Prior and Estimate (13 of 13 API rows in the history DB). L3.3 changed; EIA unchanged (history mixed, 10 of 21 EIA rows printed a Prior).
- Saad: in the ANB Rough Draft tab each item is English, Arabic, then the link (the 15 Dec post had the link between them and was fixed). Added to the fixed writing rules; it matches the DMW Write Up template.
- Saad: ANB Rough Draft tab paragraphs use line spacing 1.5, 0 pt before, 10 pt after. Added to the fixed writing rules.
- Saad: D2 within-group order by value/market cap was added in error; the history was never ordered that way. Replaced with largest SAR value first (history DB counts in D2). rank.py still divides by market cap and needs the same change.
- Saad: D2 within a group puts coverage-list companies first, then largest SAR value, then no-value items newest first. TREE D2 and rank.py.
- Saad: all team file names end with " - YYYYMMDD" (names were inconsistent: "EN 20261215", "EMAIL MB 20261215", "20261215 Manual File-Calendar"). New dmw/lib/names.py used by desktop_copies, email_mb, whatsapp_files; old names still found when reading earlier files.

## 14 Dec 2026, scripted readers allowed as a fallback
- Saad (chat, 14 Dec): scripted fetchers may come back as a fallback. New TREE R3.6: after the 3 tries in R3.3, a source with a scripted reader may be read once by the script; the read is saved by save_extract.py, marked "scripted fallback", and alerts Saad. Never first, never in place of a Chrome read that worked. R3.5 now points to it. This replaces the 10 Dec position (no Chrome-script fallback, health check K6). Nothing is wired yet: the old Playwright readers are in legacy/dmw-run/scripts (kept from the dmw-run repo) and the Saudi Exchange site needs a visible browser on a Saudi route, so they run on the Mac only.

## 14 Dec 2026, missed market days are caught up from Tadawul
- Saad (chat, 14 Dec): the Mac was cleared on 13 Dec and no run happened; the missed days "can be fetched from the tadawul website". New TREE A1b: before the 7:15 read the run reads each missed session from Tadawul's index history (Claude in Chrome), oldest first, and dmw/build/catch_up.py adds the rows under the same checks as a normal day. Limit 10 days. Not yet proven on the live site: whether past days' sector rows carry open, high, low, volume, value and trades.

## 14 Dec 2026, the run works on any team MacBook or Windows laptop
- Saad (chat, 14 Dec): "I need this to fully run on any MacBook or Windows laptop for anyone on the team." TREE A2b gains "Any team laptop": the run machine may be either system; one machine has the run installed at a time; the clock stays PKT. Code: dmw/lib/machine.py (the differences), dmw/build/run.py (was run.sh), dmw/ops/schedule.py (was mac/install.sh and pc/install.ps1), dmw/ops/pull_finals.py (was pull_finals.ps1), dmw/output/finish_decks.py picks finish_decks_mac.py or finish_decks_windows.py, dmw/ops/preflight.py run|pull. Decided by Claude overnight, for Saad to confirm: the Windows PowerPoint step works on a staged copy like the Mac one; the two bash test runners became Python; guides merged into dmw/docs/SETUP.md and DAILY.md.

## 15 Dec 2026, no gaps in the past editions; every item checked against them
- Saad (chat, 15 Dec): the list of past editions "needs to be updated before or after each run, so there are no gaps"; without the day before, the run cannot tell what the team added or took out, and figures that need the day before go missing or wrong. He had asked for this in the two earlier repos and it never held.
- Why it never held: the first version loaded one edition and nothing added later ones (audit F5, B-06); the second saved the run's own list at the push step, so a run that stopped early left a gap, and the team's changes were never recorded; the rules kept the run off the drive that holds the published edition.
- Now: TREE B5.2 and B5.3. close_gaps.py fills every missing edition from the published finals, not only yesterday's, so one missed day is closed by the next run. test_history.py runs a fictional week through it. Reading the finals folder is new; nothing is written there.

## 15 Dec 2026, calendar faults of the 16 Dec edition
- Saad (chat): fix every fault found that evening. The WhatsApp files carry every calendar row of the deck page (they stopped at three) and the maker stops if one is missing. The build, the Arabic page and rank.py read all the saved calendar files through dmw/lib/calendars.py (they opened only the first). A calendar that was not read stays TK with an alert, never an empty day. A third Economic item sits under Corporate in the Write Up, as on the deck (D1.4). The calendar read cross-checks the day shown on Argaam.
- Saad (chat): the run data is pushed to main after every section and rerun, not only by the finals step.
- Saad (chat): whether a news type gets a leave-out rule is settled by what the team's sent decks contain (dmw/past-editions/changes/), not by the run's own view. Open case: a filing on how rights issue money was used (Naseej, 16 Dec edition) runs, with no rule.

## 15 Dec 2026, data habits (TREE A1c)
- Saad (chat): "Adopt these three data habits": (1) one check before any row is added to the market CSVs: right date, no duplicate, no gap, previous close matches; a failed row stays out and raises an alert; (2) never overwrite a saved reading, and log every correction (date, series, old value, new value, source, reason); (3) one master copy of each figure: audit dmw_history.sqlite first, read-only, and show the duplicates, overlaps with the CSVs and unused tables before changing anything.
- Why: on 15 Dec the afternoon Yahoo pull replaced the 14 Dec readings with that day's prices; Yahoo dated Abu Dhabi's 14 Dec close 15 Dec and it was marked OK; the Yahoo previous-close test looked at our own last date, so a missed day passed.
- Evidence: 18,226 figures of 2026 replayed through the check, 3 refused (forward P/E values dated Friday 9 Oct and Friday 13 Nov). They are left as they are.
- Habit 3: audit in dmw/docs/audits/2026-12-15-history-database.md. Saad, after seeing it: "yes, make those three changes on this branch": the market CSVs are the master for prices; one copy of the 6 to 10 Dec news, in the database (the five CSVs matched it item by item and were removed); the 3 empty tables removed.
- Saad, same evening: "There is also a lot of junk in the database, we need to fix that". Removed: 17 invisible characters, 2 source spellings, 1 "-" held as a company code, the unused type_rule column. Every other cell is identical to before. The copied 11 Aug edition was still read by the writers and the calendar lookup against the 6 Dec decision ("exclude from learning"); both now skip it.
- Kept: what the decks printed, even when wrong. Open for Saad: the 11 Nov English file that was saved over.

## 15 Dec 2026, the past editions are corrected, not flagged (TREE B5.2)
- Saad (chat): "We need to fix the historical errors in the csv, database on our repo. These issues have been causing conflicts despite leaving errors flagged." The plan, approved the same evening ("yes, approved, including step 4"): list every error with its source; correct the CSVs and the database; scripts see only the corrected text; the flags go; one way in; new decks are checked as they come in. This replaces "Kept: what the decks printed, even when wrong" above and the 6 Dec flags.
- The originals are in the GitHub history only (version 7903c04), so no script can read them (Saad asked whether keeping them would cause conflicts later).
- Sources: the published PDFs and sales emails of all 106 editions, the results and calendar workbooks, companies.csv, TASI.csv. 11 Aug was a copy of 10 Aug and is now the real edition. The English of 11 Nov was 12 Nov's draft and is now the published text. Every change is a line in dmw/history/fixes/register.csv.
- Why it mattered: the repeat check said four 12 Nov items "ran on 11/11"; they had not. The writers' examples carried about 140 Arabic items with brackets out of order and 28 wrong tickers.
- The database went from 16 tables and 7 views to 5 tables. Gone: printed labels, figures and prices (the market CSVs are the master), import notes, flags, sub-types: no daily script read them.
- 77 news types were not agreed. Saad approved the suggested list the same night ("approved"), with the Edarat purchase order (17 Sep, item 1245) kept as Contract signing: the company is the buyer. Each is a line in the register; the database no longer accepts an item without a type.
- Market CSVs: 21 false zeros blanked, the 8 Oct forward P/E moved to its day. Not proven wrong and left: WTI and Brent 1 Apr 2026, Hang Seng 25 Aug 2023, STOXX 600 3 Apr 2025, DAX 16 Feb 2022, forward P/E dated Friday 13 Nov 2026. On S&P 500 and Nasdaq the second source (FRED) agreed with our figures, not Yahoo's.

## 17 Dec 2026, extra Economic items stay Economic (TREE C5.1, C5.3, D1.4, D2 group 5)
- Saad (chat), on the 17 Dec drafts: "fix the rule which puts economic items in corporate when more than 2 have already done in the economic section. In the draft, economics news go in the economic section, and in the final we choose the top two out of them based on historical."
- Now: every Economic item is in the Economic section of the drafts (ANB Rough Draft tab, DMW Write Up), in D1 order. The deck runs the top two (D1); the rest are left out of the final and never run in Corporate. D2 group 5 no longer takes "sector stats that did not fit in Economic".
- Code: rank.py writes the extra items as Economic 3, 4 ... with slide "draft"; insert_news.py puts only the top two in the deck; write_edition.py records only what ran; whatsapp_files.py puts all of them under Economic.

## 17 Dec 2026, Argaam dividends confirmed against Tadawul announcements (TREE L2.5)

Saad (comment on the 17 Dec drafts, MESC row): "we need a better mechanism to confirm argaam div calendar; the item is
available on tadawul but it takes more steps; see if you can streamline this process", then "Build it".
MESC's SAR 0.60/sh distribution on 17 Dec was on Argaam's calendar but not on Tadawul's dividends calendar; Tadawul's
announcement 98958 (3 Nov 2026) carries it. Tadawul refuses plain downloads (HTTP 403), so the read runs inside the
announcements page: its own search for "dividend" plus each notice's table, one call. The register
(dmw/data/dividends.csv) keeps every notice read; dmw/lib/calendars.py confirms Argaam-only cash dividend rows from it.

## 17 Dec 2026, US calendar rows by history only, no star filter (TREE L3.1)

Saad, on the 17 Dec backtest: "this is a bad rule, leading to failure" (the 3-star-first filter). Backtest of 17 Dec
against the history DB (106 editions, 15 Jul to 10 Dec 2026): of 25 US items on investing.com, Philadelphia Fed
Manufacturing (4 editions) and Initial Jobless Claims (22) ran; Export Price Index (MoM) (2), Import Price Index (MoM)
(1), Pending Home Sales (MoM) (3) and Atlanta Fed GDPNow (5) were in the history but left out by stars; the other 19
never ran. Now every US release whose series is in the history goes in, checked by the build.

## 17 Dec 2026, writing gate on every drafted item, the run stops until it passes (TREE C9)

Saad: "The drafts is pretty much useless as of now, deviates too much from historical based on how it was drafted",
then "this need to be done for any item drafted; mandatory rule; if this rule fails, stop the entire dmw run and keeping
trying it until fixed". The first check built that day (dmw/news/check_writing.py, removed) passed 15 of the 18 15 Dec
drafts while 7 of those did not run and 5 lost about half their words in Saad's edit: it measured form, not his edits.
dmw/news/writing_gate.py replaces it with rules taken from the 15 Dec draft/final pairs and the finals, wired into
rank.py (refuses) and dmw_run.py (stops, rewrites, retries without limit). writers.py check stays as the house-form
part of the gate; its "keep the text and list it on final-check.txt" exit is gone.

## 17 Dec 2026, writing gate: a percentage keeps the source's decimals (TREE C9.6)

Saad, on the 17 Dec drafts: C4 had "35.0%" where the Miahona filing says "35%", and the wholesale price index item
"11.0%" where Zawya says "11 percent". Cause: WRITERS.md step 5's "one decimal" was applied to percentages; it is for
money and volumes only (WRITERS.md now says so). New gate rule pct_decimals in dmw/news/writing_gate.py: a whole
percentage written N.0% fails when the item's source text (candidates.csv, by url) prints N% / N percent / N per cent;
no source text, no check. Tests in dmw/tests/test_writing_gate.py (fail against "35%" and "35 percent", pass against
"35.0%", skipped without source). Replaying both 17 Dec errors fails the rule; the fixed 17 Dec drafts pass (19 of 19).

## 17 Dec 2026, writing gate learns from the filings behind the finals (TREE C9.7-8)

Saad: "I have provided literally a database since July 15th to learn from and test against", then "Go ahead" on
pairing the finals with their Tadawul filings. 476 filings read in the Tadawul page (one script run,
dmw/readers/tadawul_js/filings_for_finals.js; saved with Saad's yes); 340 of 344 Tadawul finals paired. Learned on the
pairs to 21 Oct, held out on 22 Oct-10 Dec: two new gate rules, cut (Hijri dates, related-party lines, the date of the
act: 1.2% held-out fails) and keep (bank facility value, contract award impact timing: 0%). Candidates kept in 90% of
the learning half but failing over 5% of the held-out half (counterparty, duration, impact timing) were not made rules.
Blind redraft of 30 held-out filings: 30 of 30 pass the gate, median 81% of the final's words, fact sets equal in 21.

## 17 Dec 2026, writing gate: pct_decimals withdrawn (TREE C9.6)

Saad: "does my correction conflict with historical? if so, then discard this comment". It does: the finals wrote whole
percentages as N.0% in 56 of 81 cases in November and 30 of 31 in December, and in 29 of 30 pairs where the filing printed
N%. pct_decimals removed from dmw/news/writing_gate.py and its tests; the WRITERS.md note removed; 17 Dec drafts back to
"35.0%" (Miahona) and "11.0%" (WPI).

## 17 Dec 2026, commodity closes from Yahoo, closing price only (TREE A2.1 commodity table)

Saad: "I want a pull of the commodity data from yfinance and/or investing.com; make a note to fetch the closing price,
not the live price". Checked against the CSV (Bloomberg) on 11, 14 and 15 Dec: Yahoo's settled daily bars equal it for
WTI, Brent, Nat Gas, Sugar and Cotton; Investing.com's do not (WTI 75.69 vs 76.08, Cotton 90.18 vs 90.27 on 15 Dec) and
its row dated today is the live price. Gold, Silver, Wheat and Aluminium match on neither (spot vs futures, contract
roll, LME vs COMEX). Yahoo's 16 Dec WTI bar read 79.68 at 02:57 UTC and 79.55 (the settle) by 03:15 UTC, so yahoo_pull
reads commodity bars only from 03:30 UTC the next day. append_global.py: these five columns now take Yahoo.
Correction, same day: the 03:30 UTC cutoff was wrong (the 16 Dec bar read 79.51 at 03:06 UTC, still moving). A commodity
bar now counts only once Yahoo shows a later bar ('final' in the extract); append_global.py ignores commodity rows
without it, which also keeps out the live prices that this morning's earlier pulls had marked OK.

## 17 Dec 2026, Wheat from Yahoo on Bloomberg's contract month

Saad: "yes" to switching Wheat to Yahoo's contract after working out Bloomberg's roll from the history CSV. Since
15 Jul 2026 the CSV equals one CBOT contract at a time: Sep 2026 to 5 Aug, Dec 2026 from 6 Aug, Mar 2027 from 11 Nov
(Yahoo's front month ZW=F only changes at expiry, hence the 25-28 point gaps on 11 and 14 Dec). The roll is not by
volume (the old contract traded more on both roll days). yahoo_pull.py picks the contract whose close equals the CSV's
last close and makes the row TK in the roll month; append_global.py takes Wheat from Yahoo. Backtest on the 109 days
15 Jul-15 Dec: 81 right, 0 wrong, 28 TK (roll months, holidays, and August, when Yahoo no longer has the Sep contract).

## 17 Dec 2026, Yahoo's stated close: test pending

Saad: "match them to the 15 close and if they match, add them". Yahoo states only its latest close (every chart window
returned the 16 Dec figure, e.g. WTI 78.34), and no read from 16 Dec saved it, so the 15 Dec test cannot be run. From now
yahoo_pull.py saves the stated close with each commodity row (stated_prev; first saved in
dmw/extracts/2026-12-16/yahoo-stated-close.json, 03:07 UTC). The test runs on the 16 Dec values once Bloomberg's
16 Dec closes are in; nothing is added until it passes.
Saad: "Add these values, run the match when I send over the data later". append_global.py now takes Yahoo's stated
close for the six Yahoo commodity rows when read the day after the market date before 18:00 UTC; 16 Dec written:
WTI 78.34, Brent 84.6, Nat Gas 3.897, Sugar 17.55, Cotton 89.38, Wheat 546.25. When the Bloomberg Excel is read, each
of these rows prints MATCH or ALERT NO MATCH (Excel close against the CSV); a row that does not match goes back to the
Excel.


## 2026-12-17: Brent off the stated close; free sources for five commodity rows; Arab Light discontinued
- Brent: Yahoo's stated previous close gave 84.60 for 16 Dec; ICE settled at 86.18 (Newsquawk crude wrap; Investing.com
  86.18). Corrected in Commodities.csv (corrections.csv). Saad: "sure" to never using the stated close for Brent;
  append_global.py now takes Brent from the settled bar only.
- Saad: "add" for Aluminium, Gold, Silver, Ethylene, Urea. New reader dmw/readers/commod_free.py (run.py step 1a):
  cnyes AD3M (119/119 equal), CNBC XAU=/XAG= (approximate), Polymerupdate weekly SE Asia high (9/9 weeks),
  CommodityScope ME Non-US weekly urea (approximate, browser read). 16 Dec written: Aluminium 2643.5, Gold 3657.4471,
  Silver 42.3538, Ethylene 1105, Urea 393.9. The Bloomberg Excel, when read, prints MATCH / ALERT NO MATCH for each.
- Saad: "discontinue series" for Arab Light (PGCRARLT): no free source, not on a slide. Column and old values kept.
- Wheat/Cotton note: Bloomberg CTA (cotton) rolls weeks before Yahoo CT=F; now equal only because both are on Mar 2027.
- Saad: "add the contract-following rule for cotton". yahoo_pull.py contract() now serves Wheat (ZW, CBT) and
  Cotton (CT, NYB: Mar, May, Jul, Oct, Dec). Backtest 2 Jul-15 Dec: 26 right, 0 wrong; the rest TK because expired
  contracts (CTV26, CTZ26) are no longer on Yahoo.
- Saad: "I want "?" instead of "TK" for missing values" / "make this rule". pptx_fill.py prints every TK on the slides
  as "?" (yellow highlight kept); charts.py's empty chart shows "?". Rule written in TREE.md under TK. 17 Dec decks:
  46 "?" each, 0 "TK" left.

## 17 Dec 2026, writing gate: listed counterparty ticker; strategy line measured, not a rule (TREE C9.9)

Saad: "Add the strategy line and counterparty ticker gaps to the gate". cp_ticker added to dmw/news/writing_gate.py: a
listed company (companies.csv) named without its ticker on first mention fails; finals tag 101 of 113 such mentions,
the rule fails 0.5% of all finals and 0.4% since 15 Nov; tests added; 17 Dec drafts 19 of 19 pass. The strategy line
was measured on the 340 pairs: kept in 20-26% of finals whose filing has one, so it is not made a rule (it would fail
about 75% of finals).

## 22 Dec 2026, MSCI World and EM from free sources (TREE A2.4)

Atif: "I identified free sources for MSCI World and EM" / "I need this fixed for the error does not repeat". The sources were
Yahoo (yahoo_pull.py) and Investing.com's historical data pages (corrections.csv, 17 Dec), but SOURCE named only the Bloomberg
Excel, so both rows stayed "?". Yahoo now fills them, with two guards. World's daily bar keeps moving until midnight in New
York: for 21 Dec it read 4,698.75 at 02:15 UTC and 4,697.40 from 05:00. EM has no daily bars on Yahoo; its 23:45 UTC
15-minute bar equalled the CSV on 17 of 17 full days (23 Nov-18 Dec), a short day has no such bar and stays TK.
Investing.com for 21 Dec: 4,697.38 and 1,483.39.

## 22 Dec 2026, Trading Day rule retired; calendar rows checked against history; Aluminium and Urea

- Atif: "depreciate this rule" (Reuters Trading Day newsletter). The US sentence now comes from the US close story on
  reuters.com, or its headline there; US index moves from Yahoo (TREE F2, read.md, read_us_lede.md).
- Atif: "this need to be made a rule similar to the news rule". calendar_check.py and TREE L5. First day: 7 rows, 6 pass, and
  Watani's missing dividend amount filled at SAR 0.05/sh (8 and 9 Dec editions; Tadawul announcement 98864).
- Aluminium was "?" because Python 3.15 refuses cnyes's certificate (no Subject Key Identifier); only that strict flag is
  off for so.cnyes.com, the chain, dates and host name are still checked. Urea was "?" because no prompt read it: now in
  read.md, weekly, CommodityScope. Naphtha on CommodityScope is up to about USD 25 from Bloomberg: not used.

## 22 Dec 2026, the daily run updates the DMW templates artifact (TREE A2b.6)

- Atif: "Make the daily run update the artifact automatically". New step after the finals are pushed (or
  dmw_run.py --edition YYYY-MM-DD --only artifact). The page (dmw/output/artifact/index.html) takes its date from the data.
- Page: the hover outline shows on all four sides; "Hide panel" gives the slides the whole window.
- Atif: "Writing like this was never authorized or approved", on slide 2's "GASTAT; IMF ARC unreadable, Investing.com (US + KSA)".
  The read wrote a note in its source field; calendars.load() split it at the commas and printed every piece. Now only the
  approved names in ORDER can print, and a day with US releases only prints Investing.com (TREE B4.8).
- Atif: "I want that code to be flagged as erroneous and depreciated". ERRONEOUS AND DEPRECATED: the two lines in
  dmw/lib/calendars.py load() from commit 2425bb2 (15 Dec 2026) that split the source text at commas and kept unknown names.
  Flagged in the code, no longer run; source_names() replaces them and test_calendars.py fails if a note prints again.
- Atif: "None besides the approved sources can be stated as sources. No LLM model has any authority to supersede this rule".
  MANDATORY, TREE B4.8. Enforced in code (dmw/lib/approved_sources.py) before the Desktop copy, the push and the artifact, not
  by a prompt. Checked on past decks: the 17 Dec finals (EN, AR) also printed "IMF ARC"; the other sent decks are clean.

## 22 Dec 2026, company list, backup browser, P/E and DY chart, consensus, three older tests

- Atif: "create a code to self update new listings/renames/add/removes on every Sunday run"; "the TASI and the NOMU index page
  along with the daily report file can provide all the updates"; "Align with Tadawul regarding names across the backend" (TREE E1.4).
  First update, 21 Dec pages: 396 companies. Al Kuzama is now Ethrad (9636); SAIB is now SIB (also in coverage.csv); Buruj (8270)
  is no longer listed. Five sector labels take Tadawul's spelling: "ENERGY" came from Mapping.xlsx when the list was first made (9 Dec).
- Atif: "fallback can be a headless edge or firefox browser if claude in chrome does not work" (TREE R3.4). Chrome alone has
  the VPN, so Tadawul cannot be read this way.
- Atif: "stop making this chart and depreciate this code" (P/E and DY, TREE A2c.2).
- Atif: consensus "will be provided by the team when you need it; though you'll need to ask the user" (TREE I3).
- Tests: check_slots.py now knows a missing value prints "?" (it called each one a DECK MISMATCH); test_history.py uses items
  that pass the writing gate; test_history_clean.py lists a new final's open mistake (MASHAAR AB, 21 Dec) instead of failing on it.
- Rehearsal of the scheduled start, 22 Dec: the artifact step failed there (claude -p has no artifact tool; Claude Code docs, "Artifacts"). The
  run now prepares the page and a scheduled task in the Claude app loads it (TREE A2b.6).
- Same rehearsal: Chrome's translator rewrote our own text on the Arabic page (dates turned round, spaces in check values); the check refused
  it. The four page scripts now mark their text as not for translation.
- run_fictional.py: its made-up news now passes the writing gate (it had been looping since the gate was tightened) and it stops after 25 minutes.

## 22 Dec 2026, news types decided in code

- Atif, on the 22 Dec edition: "The 3rd, 5th and 6th corp news would not be included; test against historical to prove/disprove";
  "It is also missing foreign institutions recorded net sales item for today"; "I need fixes made to the repo as to not make
  the same mistake again". The 22 Dec deck stays as made: Atif keeps it to track the run's errors.
- Test, 15 Jul to 13 Dec 2026 (Tadawul's own filings, keyword search, so approximate): about 22 court stories, the team ran 6;
  0 of 4 rulings against a company, 0 of the small wins. CMA rule news ran in Corporate up to 1 Oct, 0 of 3 since.
- TREE C1.15 replaces the 7 Dec court rule (Saad); C1.17 is new; C2.1 is mandatory. The 22 Dec run had left out the SAR 460.5 mn
  net sales as a "market wrap-up" and put a market-wide CMA action in Corporate, both against rules already written, so the
  rules now run in code: dmw/news/type_check.py, called by rank.py and writing_gate.py, tested by test_type_check.py.

## 23 Dec 2026: charts off, closes at 7:15, calendars (Atif)
- "I asked the chart on slide 1 to be perm depreciated ... This chart area will stay blank for some time"; slide 3's chart "too for the
  time being until I say otherwise": all three charts off with their headings (dmw/lib/stopped_charts.py, TREE A2c).
- "MSCI World, WTI and Brent are empty, why? I need perm fix". World: the 22:45 UTC bar equals the CSV on 19 of 19 days. Oil and gas: read
  the contract itself. Brent's 84.60 of 16 Dec, taken for a wrong settlement on 17 Dec, was the March contract's settlement; Bloomberg
  was on February (86.18). WTI 21 Dec in the CSV (81.67) is February; January was still the front contract that day (81.94).
- "why is event calendar blank?": the 7:15 read did not reach the event sources, saved an empty list, and nothing read them again. Now read
  again at 8:00 and 9:00; an empty list needs its sources named.
- Calendar wording: "US Cushing Crude Oil Inventories", "US Crude Oil Imports" and "US EIA Refinery Crude Runs" never ran (0 editions); the
  code took any name with "crude" for the EIA row. Fixed in calendars.series_key.
- The team's daily sheet (P/E, sector P/E, SAIBOR) is read by dmw/readers/team_pe_sheet.py; build.py takes P/E from dmw/data/pe.
- "I'm positive you are failing to follow the decison tree rules": every section checked. Fixed: old closes printed as the day's (build.py;
  H4.4); closes of a day Yahoo's daily bars skip are read from the close Yahoo states, checked against the day's last 5-minute bar
  (yahoo_pull.pick_close). Added dmw/news/wording_check.py: % similarity of each news item to past finals, reported, stops nothing.
- US/Asia bullet: whtc.com and wincountry.com approved as places to read the Reuters story word for word, "in all runs" (F2.2). Credit unchanged.
- Lebanon (BSX): Trading Economics approved for the daily close in all runs, whenever the Bloomberg file does not have it ("yes").
- E3: the TASI trading value sentence drops "by" ("Trading value decreased 31.1% compared with the previous session."), as in 27 of the last 30 finals (Atif: "approved"). Replaces Saad's "by" wording of E3. English only.
- E2, E3: on a down day the companies are "top laggards", not "top decliners", as in the last 9 down-day finals (Atif: "yes"). English only.
- B3.4: a reprinted story takes the text of the higher source but is ranked by its first publication on any approved source (Atif: "approved"). dmw/news/first_out.py, used by rank.py.
- B3.5: two approved sources with different figures for one story raise an ALERT showing both (Atif: "create this rule and add to daily workflow"). dmw/news/figure_check.py, run after each news check; the deck keeps the higher source's figure.
- Google Doc lists: the decision tree decides, not P alone. Tree in = Approved; tree in but the type rarely runs (P below 25%) = Uncertain; tree out = Rejected; Test on 245 Tadawul filings, 1 to 20 Dec 2026: 98 of the 102 published items land in Approved, against 60 before (user: "Switch the lists"). dmw/news/draft_doc.py.
- Google Doc: the edition tab's own page holds the proposed deck items in deck order (user: "the proposed items should sit in the sheet"); the sub-tabs keep the full lists. The deck runs two Economic items (C5): the others stay Approved, marked reserve, never Uncertain (user).
- Google Doc: TASI and US/Asia text follow the deck until its finals (draft_doc.py bullets; user, 23 Dec 2026: "why was this not updated?").
- Tests: the stand-in no longer counts a second calendar read as a news check; the backup browser also finds Edge and Firefox on Linux, so GitHub can test it (user, 23 Dec 2026). Code and rule changes go to a branch first and to main only when GitHub is green.
- Tests: text is measured at the right size when a deck font is missing (Windows and Mac without the fonts measured it 100 times too narrow); GitHub Linux sets up Edge so the backup browser is really tested (23 Dec 2026).
- Backup browser: waits up to 90 seconds for the first start (was 30). Measured on GitHub Linux: 10 to 29 seconds the first time, under 1 second after (23 Dec 2026).
- Backup browser: Firefox is used only once its tab has an id; right after the start it sometimes had none and the read failed (seen on this laptop, 23 Dec 2026).
- GitHub tests: the Mac test runs on macos-latest, Apple silicon (Saad, 23 Dec 2026); before, an Intel Mac.
- Safety patch, part 1 (Atif, 23 Dec 2026, "yes"): a morning can no longer hang. No news drafted: the news is read once more, then the run goes on and reads again at the next news check (22 Dec: the gate looped for almost 2 hours). A fault in the gate script: 3 tries, then the run goes on and nothing new is ranked. An item that really fails is still rewritten without limit (C9, unchanged). A restart goes back to its own step (`--from decks#2` = the second deck step); an unknown step starts nothing. Tadawul pages not read at 7:15 are tried again before the later steps: at least 25 minutes apart, none after 9:45; on Access Denied the read stops at once.
- Safety patch, part 2 (Atif, 23 Dec 2026, "yes"): each market shows its own right day, from the exchanges' holiday lists (dmw/data/exchange_holidays.csv, dmw/lib/exchange_days.py). Sunday 27 Dec: US, London, Hong Kong and commodities 24 Dec, Frankfurt 23 Dec, Tokyo and Shanghai 25 Dec. Global bullet after a Friday US holiday: Thursday's close (F1.1, not yet reported); after a Monday one: Asia only (F1.4, the 8 Sep 2026 final). An old close without a holiday behind it is "?". One half of the Global bullet without its Reuters sentence: its figures go in without a reason, and an alert. A bad row costs the bullet, never the deck. The year-to-date check uses the last close on or before 31 December.
- The run saves only its own data to main: with a code change waiting on the run machine it saves nothing there and says so (Atif, 23 Dec 2026).
- Safety patch, part 3 (Atif, 23 Dec 2026, answers to the review's questions 4, 5 and 7, "yes"): C9 stops after 3 rewrites and leaves out only the items that still fail (before: no limit). H4.1: only an exchange's own holiday list proves a holiday, otherwise "?". A Sunday edition uses Friday's settled commodity prices; Monday's pull reads the same day again and a different figure is an alert.
- The archive folder (the first build, dmw-run-v1) and its "Legacy tests" step are deleted (Atif, 23 Dec 2026: "the archive folder is perm depreciated"). The last version that holds them is under the tag before-rebuild.
- WhatsApp calendar file renamed to "Calendar - YYYYMMDD.xlsx" (Atif, 23 Dec 2026: 'Manual File-': "remove this from the name"); older names are still read. whatsapp_files.py works on a laptop without the work drive: with no earlier pair it fills a plain starter (same sections, tables and columns, no logo).
- GitHub tests a finished batch once, on Windows; no Linux, nothing on a save to main, everyday testing on the laptop (Atif, 23 Dec 2026: "you make one small commit and start the full testing on git", "Why even test on linux? no one uses it"). requirements-dev.txt went with it: nothing needs it.
