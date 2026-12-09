# PR 3 review: dmw/decision-tree/TREE.md (saadxrehman0/anb-capital)

Reviewed: PR head e43639d (branch claude/project-thread-eahilx), base main 1e03bf2, against a2635fb (tip of claude/project-thread-sgfiz5). Read-only. All 678 lines of TREE.md read.

## Counts by severity
- Critical: 2
- High: 14
- Medium: 21
- Low: 3
- Total: 40

## Part 1. Integrity (all four claims hold)
- Byte identity: TRUE. PR file and a2635fb file have the same git blob (3b026f1) and the same SHA-256 (d2676cecf8ddfd0278fbb5cd96e060b65e0346a151f3b7e8dd9fa21edec109ad). `cmp` reports no difference. 678 lines.
- PR scope: TRUE. One file added, 678 additions, 0 deletions (git diff and the GitHub files API agree). Main's tree is empty, so after merge main holds TREE.md only.
- Match with DRAFT.md at a2635fb: TRUE. Whole-file diff differs only in the title (line 1) and the status paragraph (DRAFT lines 3 to 4, TREE line 3). Split by "### " heading, both files have the same 51 branch IDs in the same order and every branch body is identical.
- Status counts: TRUE. status.json has 51 keys, the same 51 IDs as the tree: 36 changed, 12 approved, 3 cut (A3, A4, H2). The header line 3 says the same.
- Caveats, not failures: status.json, DRAFT.md and every helper file the tree cites are on sgfiz5 only, not in the PR (see F15). The words "approved" and "changed" in status.json do not line up with the heading text (see F38).

## Part 2. Findings on the tree as a spec

### Critical

F01. Critical. A2, lines 51 to 61.
Evidence: "Historical Tadawul P/E and DY chart: from Tadawul IF it can be pulled (being checked)"; "whatever it covers ... (being checked)"; "Detailed IF-ELSE for each source still to be written once the checks are done."
Why: the branch that says where slide 1 and slide 3 data come from is not a rule yet. Nomu cards, Index Performance, the TASI Performance chart, Sector YTD chart, value and volume leaders, P/E and DY chart, and the Yahoo versus Bloomberg split per row have no source rule (E1 covers only TASI, sectors and company names). A literal run cannot build slide 3 or most of slide 1. The header (line 7) says "Every branch ends in a fixed action"; this one does not, yet it is counted as settled.
Fix (owner approval needed): either mark A2 as open in the header and status.json, or add one line per slide element: source, page, field, and the action when missing (TK).

F02. Critical. B1 lines 116 to 119, A2b lines 66 to 69 and 95 to 96, B2 line 134, J1 lines 588 to 589.
Evidence: B heading "Collecting the news (S1, 9:00)"; B1 "Window: previous edition 09:00 to this edition 09:00"; A2b "9:10: the scheduler starts the run"; "News and results swept every 10 minutes from 9:10"; "The next edition's window starts at the exact time of this edition's last sweep (no gap, no double)"; J1 "found by any sweep up to the last one (10:00, or 10:10 on a results day) ... join".
Why: two different windows. Under B1 an item filed at 9:40 is outside today's window (Left out, "outside the window") while J1 says it joins today. Tomorrow B1 puts it in and A2b puts it out. The result is a dropped item or a double, the exact fault A2b's rule was written to stop. B2 step 3 "the previous edition's cut-off" inherits the same doubt.
Fix (owner approval needed): change B1 to "Window: from the previous edition's last sweep to this edition's last sweep (A2b)", change the B heading to "(from 9:10)", and say B2's "cut-off" is that same time.

### High

F03. High. Whole file; line 17, B1, B3 line 148, E1 line 347, J2 line 594.
Evidence: "Times are PKT."; "files ... on Tadawul at 4:10 PM"; "filed 10:14, held for tomorrow"; "9:00 PKT (7:00 Riyadh)".
Why: Tadawul and Argaam stamp times in Riyadh time, 2 hours behind PKT. The tree never says filing times must be converted before the window test. A coder who compares a Tadawul stamp of 08:05 to a 10:00 PKT cut-off puts it in the wrong edition. US calendar rows use a third zone (L3).
Fix: add under line 17 "Source times (Tadawul, Argaam: Riyadh time) are converted to PKT before any window or cut-off test."

F04. High. R1 lines 24 to 27, A2b lines 73 to 79, H2 lines 508 to 511.
Evidence: R1 "The run builds slides 1 to 3 only. Slides 4 and 5 (Technicals) are not part of the run; Saad pastes them in by hand." A2b "the run adds the Technicals". H2 "CUT ..." then "Updated 7 Dec 2026: ... the run adds slides 4 and 5 in the 10:00 copy."
Why: direct contradiction on who adds slides 4 and 5. R1 also says "There is no list of allowed team files" while A2b, I3 and I4 name three allowed files "under R1" (Technicals PPT, Bloomberg Excel, coverage list). H2 is status "cut" but holds a live rule, so a coder who skips cut branches loses it.
Fix (owner approval needed): in R1 replace the sentence with "The run writes slides 1 to 3. It inserts slides 4 and 5 unchanged from Saad's Technicals PPT (A2b)." and add to R1 "Saad's own files the run may open: Technicals PPT, Bloomberg Excel, anb_coverage.csv." Move H2's live line into A2b only.

F05. High. A2b line 77, K3 line 617, A2 line 59, I3 lines 564 to 565.
Evidence: "Drop folder and file names: set at the first Mac test."; "goes to the Desktop root under fixed names" (no names given); I3 says the Bloomberg Excel "lists every company that may report that day" while A2 describes it as "(last close, forward P/E, daily change, MTD, YTD)".
Why: the run cannot find Saad's two input files or name its outputs. The Bloomberg file's sheets and columns (market rows, sector forward P/E, consensus net profit, units) are undefined, so nothing can be read from it by rule.
Fix: add a small table: drop folder path, file name pattern, sheet and column per field, output file names. Until then mark as open.

F06. High. A1 lines 43 to 49, E1 line 355.
Evidence: "Gap: holidays.json is empty for 2026 and 2027 (no list was ever filled)."; "Ask-default: run."; E1 "Check the report's market date is the previous session before using it."
Why: an unresolved "Gap:" in a settled branch (the header says gaps are fixed in the tree). On Eid or National Day the run will run. holidays.json is not in this repo. "Ask-default" is undefined and G1 says nobody is asked. E1's date check has no ELSE, and without a holiday list the run cannot know which date "the previous session" is.
Fix (owner approval needed): fill the list or define the test as "IF Tadawul's latest Detailed Daily market date equals the previous edition's market date: no run"; give E1's check an ELSE (TK and list it, or stop and message).

F07. High. C heading line 175, C6 lines 281 to 288.
Evidence: "## C. Triage (first match decides)"; C6 "ABSOLUTE rule ... No exception, ever."
Why: C6 is sixth in the file. With "first match decides", a contract story that matches C2 is included before C6 is ever tested. status.json lists C6 second, so the intended order is not the file order. C6 also says "article, sentence or quote ... leave it out" without saying whether the whole item or only the sentence goes. "IF in doubt: leave it out and tell Saad" does not say how he is told.
Fix: add to the C heading "C6 and C7 are tested first on every item and override any include rule"; in C6 say "the whole item is left out" (or the sentence, owner's call) and "noted in the Doc".

F08. High. C1 and C2, lines 177 to 245; G2 line 487; D2 line 321.
Evidence: G2 "Corporate: every item that passes C"; D2 group 6 "other events".
Why: no fixed action for an item type that matches neither C1 (out) nor C2 (in). Tadawul files many such types daily: general meeting results, board meeting results, prospectus addenda, insider-period notices. "Passes C" plus "other events" reads as include by default, which would flood Corporate; exclude by default would drop real news. A coder must guess.
Fix (owner approval needed): add one line at the end of C2: "A type named in neither C1 nor C2: [Left out, reason 'type not listed' / runs in D2 group 6]."

F09. High. C5 lines 260 to 278, C2 lines 228 to 230, D1 lines 300 to 306.
Evidence: "Economic holds exactly 2 items"; topic order "1 real economy ... 5 sector statistics"; Economic includes "regulator or ministry action ... OPEC+ decisions"; "Never Economic: ... foreign reserves, remittances ... weekly POS"; C2 "SAMA monthly" is an Economic candidate; D1 example "GASTAT crude output (topic 5)" while topic 1 lists "energy".
Why: (a) no action when the window holds fewer than 2 Economic candidates, so "exactly 2" cannot be met; (b) regulator or ministry actions and OPEC+ decisions have no place in the 5-topic order, so they cannot be ranked; (c) "Never Economic" items have no destination (Corporate or Left out); (d) SAMA monthly data is mostly reserves, remittances and POS, which C5 bars; (e) crude output is called topic 5 in the example but "energy" is topic 1.
Fix (owner approval needed): add a topic number for regulator and OPEC+ items; add "IF fewer than 2: [action]"; add "Never Economic items go to [Corporate group 5 / Left out]"; say which SAMA series count; define "energy".

F10. High. B4 lines 157 to 165, E1 line 358, I2 lines 554 to 555, I3 lines 565 to 567.
Evidence: B4 "No recalculation ... No exception, ever"; E1 "the one calculation allowed besides house format"; I2 "allowed as the second B4 exception"; I3 "Variance is the third B4 exception".
Why: B4 as written forbids three calculations other branches require, and E1's "the one calculation" is false now there are three. A literal check built from B4 would reject the Results change column and the consensus variance. Unit conversion in I2 ("Units turned to SAR mn") and the D2 value to market cap ratio are further calculations.
Fix: in B4 replace "No exception, ever" with "No exception other than the three named here: value traded change (E1), results change column (I2), consensus variance (I3). Unit scaling to mn or bn is house format." Change E1 to "one of three".

F11. High. F1 lines 388 to 391, F4 lines 441 to 444.
Evidence: F4 "IF a market is closed: it drops out of the line (F1 holiday rule)"; "Asia: always exactly 3 indices ... 2 or fewer were errors"; F1 "IF US markets were closed the day before (holiday): Asia only"; "Sunday: US Friday close + Asia Friday close".
Why: (a) if Tokyo, Hong Kong or Shanghai is closed, "drops out" gives 2 indices, which the next bullet calls an error; no substitute rule. (b) F1's holiday rule covers the US only; there is no rule for Asian holidays. (c) "closed the day before" is always true on Sunday (Saturday), so read literally Sunday becomes Asia only. (d) no rule for a Sunday when Friday was a US holiday; 25 Dec 2026 and 1 Jan 2027 are both Fridays. (e) no rule for the first edition after a skipped run day. (f) nothing says how the run knows a market was closed.
Fix (owner approval needed): reword to "IF the latest US session is the one the previous edition already reported: Asia only", and "IF one of the 3 Asian markets has no session: use MSCI Asia Pacific in its place" (or the owner's choice); name the closed test as "quote date is not the expected session date".

F12. High. F4 lines 413 to 414 and 433 to 435.
Evidence: "Order: Yahoo first, then the Reuters quote page, then Investing.com"; "The run reads the % and the 'Delayed quote as of' time; if the time is older than the session it needs, it moves to Yahoo."; "no price or % appeared in Claude's tab"; "The first Mac test confirms".
Why: the only stale-quote check is on the secondary source and its fallback points back to the primary. Yahoo, the page actually used, has no date check, so a closed market's old % can be printed as today's move. The Reuters page is also not proven readable by the run (open item).
Fix: "For every source: read the quote date. IF it is not the session needed, go to the next source in the order; if all three fail, TK."

F13. High. E1 lines 348 to 350, H1 line 505, A2b lines 98 to 101.
Evidence: "stops on a mismatch"; H1 "E1 stops the run on that mismatch"; A2b "still down = TK stays ... files go out on time"; "other sections carry on".
Why: a full run stop is the opposite of every other failure rule, and it has no message to Saad and no next step. One stale tile would mean no edition and silence.
Fix (owner approval needed): "On a mismatch: TASI and sector figures stay TK, the run messages Saad, other sections carry on" or state plainly that the whole run halts and Saad is messaged.

F14. High. A2b lines 73 to 80, K3 lines 617 to 618, G3 lines 491 to 492.
Evidence: "Saad reviews and makes or asks for changes"; "the run adds ... Saad's changes ... to the PPT: copy 2"; K3 "Before a new copy lands, the previous one moves to Desktop\Archive".
Why: the tree does not say whether copy 2 and the finals are built on Saad's hand-edited Desktop file or on the run's own copy. SCHEDULE_STRESS.md has the rule ("From 10:00 the run builds on your file and only adds to it, never rebuilds") but it was not carried into the tree. As written, K3 archives the edited file and a fresh build replaces it, so his hand edits vanish from the live copy. Also undefined: how Saad "asks" (channel), how the run detects a hand edit in final review, and what happens when the file is open and cannot be moved.
Fix: copy the stress-test line into A2b; name the request channel; add "IF the Desktop file is locked: [action]".

F15. High. Lines 13 to 15, 49, 361, 574, 676 to 678, and every "Source:" line.
Evidence: "Sources (read 6 Dec 2026, dmw-run main): rules/*.md, orchestrator/prompts/S0-S6 ..."; "dmw/archive/tadawul/2026-12-06"; "dmw/coverage/anb_coverage.csv"; "tickers from Mapping.xlsx"; "They stay in the style files and are checked by scripts. They come over with the scripts, one at a time."
Why: checked with git ls-tree. The seed report and the 39-row coverage list exist at a2635fb on sgfiz5 but are not on main or in this PR; after merge main has a rulebook whose two operational inputs are absent. holidays.json, rules/*.md, deck-house-rules.md, email-mb.md, calendar.md, task-10, stages.json, Mapping.xlsx and the "style files" are in no branch of this repo. Bullet templates, sentence frames, Arabic rules and slide layout are therefore not specified anywhere the rebuild can read. Mapping.xlsx may also be a team file, which R1 and E1 ("Never a team file", "not a mapping file") forbid.
Fix: bring anb_coverage.csv and the seed archive to main with the tree (separate PR is fine); list which external rule files are still binding and where they will live; say whether Mapping.xlsx is the run's own file.

F16. High. I2 lines 552 to 555.
Evidence: "Current and prior net profit and the % change are copied from the Tadawul filing's own table cells".
Why: a Tadawul results filing carries several pairs: the quarter against the same quarter last year, against the previous quarter, and the year-to-date period against last year's. The tree does not say which pair is "current and prior". Every results row depends on it. The change column also does not say whether it is computed from rounded or unrounded figures (10.04 minus 9.96 can print 0.1 or 0.0), and the "fit" tolerance is not given.
Fix (owner approval needed): name the pair (for example "current quarter and the same quarter of the previous year"), and "change = rounded current minus rounded prior".

### Medium

F17. Medium. A2b lines 67 to 70, 104 to 105; SCHEDULE_STRESS.md inputs.
Evidence: "News and results swept every 10 minutes from 9:10"; "9:27: hard stop"; "if a news sweep passes about 15 minutes, the 9:27 stop is the first thing to slip"; stress inputs "News sweep (S1) 10.5 to 20.1 min".
Why: a sweep can take longer than the 10-minute interval and longer than the 17 minutes to the hard stop (9:10 plus 20.1 is 9:30). No rule says whether sweeps overlap, queue or skip, or what copy 1 shows if the first sweep is unfinished (all news TK?).
Fix: "A sweep starts only when the previous one has ended. At 9:27 copy 1 takes whatever the sweep has finished."

F18. Medium. A2b lines 81 to 90, I heading line 542.
Evidence: "10:05: results-day test: one or more results filed since the last edition"; "10:00: last news sweep" (no-results path, starts before the test); "## I. Results (S4, 10:05 and 10:10)".
Why: the path is chosen at 10:05 but the no-results path's last sweep begins at 10:00, so the 10:00 sweep must run on both paths; the tree does not say so. "Since the last edition" should be "since the previous edition's last sweep". A result first filed between 10:00 and 10:05 has no stated handling. Estimated results (C4) presumably do not make a results day; not stated.
Fix: "The 10:00 sweep always runs. At 10:05 the run checks Tadawul for actual results filed since the previous edition's last sweep; one or more = results day, and a 10:10 sweep is added."

F19. Medium. K heading line 600, K4 line 624, A2b lines 84 and 91.
Evidence: K4 "Final files on the Desktop at 10:15 (10:30 on a results day)"; A2b "10:15 to 10:20: final PPT, PDFs and sales email doc to the Desktop" and "10:30 to 10:35".
Why: K4 gives the start of the 5-minute slot as the delivery time; A2b has Saad's review start at 10:20 and 10:35. A deadline check coded from K4 fires 5 minutes early.
Fix: K4 "on the Desktop by 10:20 (10:35 on a results day)".

F20. Medium. L heading line 639, A2b lines 65 and 67, L1 line 643.
Evidence: "## L. Next edition prep (after 10:30)"; A2b "9:10 to 9:27 ... both calendars"; "Evening before: the calendar agent saves Argaam's calendar"; L1 "Each calendar shows the edition day only".
Why: the heading says calendars are built after 10:30 for the next edition; A2b builds them at 9:10 for today. The evening job has no clock time, no run-day rule (the evening before Sunday is Saturday) and no failure action if the saved calendar is missing at 9:10.
Fix: rename L "Calendars (built 9:10, A2b)"; give the evening save a time, the days it runs, and "IF no saved calendar: [action]".

F21. Medium. J2 line 594.
Evidence: "The final Desktop list names it ('filed 10:14, held for tomorrow')".
Why: nothing after the last sweep looks for new filings, so the run cannot know about a 10:14 filing. Either a late check exists (not in A2b) or the line cannot be produced. "Tomorrow" is wrong on Thursdays.
Fix: add to A2b "one headline-only check at 10:15 (10:30) for the held list", or drop the line; say "next edition".

F22. Medium. C1 lines 179 to 221, C2 line 233, D2 line 314.
Evidence: C1 out: "major shareholder stake changes"; C2 in: "M&A, stakes"; C1 out: "Bonus shares" and "Share buybacks"; C1 in: "OWN capital increase ... or capital cut RUNS"; C1 out "Routine exchange notices"; C3 in "suspension on a listed name".
Why: one filing can match an out line and an in line: a capital increase by bonus shares (the usual Saudi form), a buyback that cancels shares, a large holder selling a stake, an exchange trading suspension. It is not stated whether bullet order inside C1 is the "first match" order. "Index weights" appears twice (lines 180 and 183). The dividend example at line 212 sits under the name-change bullet.
Fix (owner approval needed): add one tie line per pair, for example "A capital increase by bonus shares counts as bonus shares (out)", and state "inside C1 the RUNS exceptions are tested before the out types".

F23. Medium. D2 lines 311 to 327 against C1 to C3.
Evidence: group lists; "6. Routine: updates on earlier news, name changes, other events, then financing last."
Why: included types with no named group: rating outlook changes, court claims with a SAR amount (group 3 says "court rulings" only), disposals, PIF and giga-project items, oil and gas, incidents, tax or tariff impact without a figure, regulator statements and macro items that lost Economic. They fall to "other events" in group 6, probably not intended. An item matching two groups (an MoU with a contract, an update about a contract) has no tie rule. "SAR value" leaves USD-valued items (the Al Rajhi USD 600.0 mn sukuk) unvalued because B4 bars conversion. "Tadawul close on the day before the edition" is not a trading day on Sundays. Which value is used when an item has several figures or a range is not said.
Fix: add the missing types to groups; "an item in two groups takes the higher group"; "market cap from the latest saved Detailed Daily"; state how USD values rank.

F24. Medium. E1 lines 358 to 362.
Evidence: "% change = today's Value Traded / previous session's Value Traded - 1"; line 355 "the report's market date is the previous session".
Why: "previous session" means the latest report in one sentence and the one before it in another. A coder can divide a report by itself. The rounding of the result is also not given.
Fix: "latest session's Value Traded / the session before it - 1, shown at one decimal".

F25. Medium. E1 lines 351 to 354, H5 lines 532 to 533, I4 line 574, final section line 676.
Evidence: E1 "symbol, full name and sector"; H5 "Company names are Tadawul's trading names"; coverage CSV column "symbol" holds trading names (ALRAJHI, RIYADH CABLES); "tickers from Mapping.xlsx".
Why: three identifiers are in play (numeric code, trading name, full name) and "symbol" is used for two of them. Which name prints in bullets, slide 3 and the Results table is not fixed. The coverage list is keyed by trading name, so a rename ("renames come in by themselves") silently drops a company from "covered" and reorders I4.
Fix: define "code = Tadawul number, name = trading name"; key anb_coverage.csv by code; say which name each output uses.

F26. Medium. E1 line 347 and A2b line 66.
Evidence: "Read at 9:00 PKT (7:00 Riyadh), before the open"; "9:10: the scheduler starts the run".
Why: nothing runs at 9:00. With A2b's retries the page may be read as late as 10:10 PKT. That is still before the Riyadh open, so the logic holds, but the stated time is wrong.
Fix: "Read from 9:10 PKT, always before the Riyadh open."

F27. Medium. E2 lines 369 to 380.
Evidence: "IF flat (TASI shows 0.0%)"; "Sector: top mover among the 22 true sectors".
Why: Tadawul shows two decimals (-0.33 %), so "shows 0.0%" needs the rounding rule spelled out (under 0.05% in size). "Top mover" can mean the biggest riser, the biggest faller, or the biggest move either way; it is not tied to the day's direction. F5 forbids printing 0.0% for global indices; whether the TASI line may print it is not said.
Fix: "flat = the % rounds to 0.0 at one decimal"; "sector = largest gainer on an up day, largest decliner on a down day" (owner to confirm).

F28. Medium. F2 lines 398 to 402, B section and I section headings, many Source lines.
Evidence: "tradingday@, morningbid@ only" (no domain, no mailbox named); "IF none: alert"; "(gvwire.com, virginiabusiness.com first)"; "fidelity check"; "One retry at fill time (S3)".
Why: the sender addresses are incomplete; "alert" has no recipient or channel and sits badly with "Telegram questions are rare"; "first" implies an open list of other sites, against "Reuters is the only source"; "fidelity check" is undefined; stage names S1 to S6 belong to the old orchestrator and have no meaning in A2b's clock-based schedule.
Fix: give full addresses and mailbox; "the Doc notes it" in place of "alert" (or name the channel); close the site list; replace "S3" with a clock time.

F29. Medium. H1 lines 503 to 504, F4 lines 412 to 416.
Evidence: "The only real overlap: a slide 3 row that both Yahoo and Saad's Bloomberg Excel give ... Bloomberg file wins."
Why: the Global bullet takes US index moves from Yahoo while slide 3 can show the same index from Bloomberg, so the bullet and slide 3 can disagree in one deck. E1 guards this for TASI ("so they can't disagree"); nothing guards it for Global.
Fix (owner approval needed): state which one wins, or that the difference is accepted and noted in the Doc.

F30. Medium. H3 lines 514 to 519, L3 line 664.
Evidence: "The next item always goes on if it fits"; "the lowest-ranked Corporate items go to Left out"; "IF an Economic item overflows slide 1: its short version"; "Calendar rows are never cut for room".
Why: "next item if it fits" can skip a long high-ranked item and place a short lower one, which conflicts with "lowest-ranked go". "Short version" is undefined (who writes it, what if it still overflows). No rule for the Results table or the calendars overflowing (46 results rows on 8 Nov; a heavy 3-star day). The slide layout itself (what sits on slides 1, 2, 3) is not in the tree.
Fix: say whether filling stops at the first item that does not fit; define the short version; add an overflow action for Results and calendars.

F31. Medium. H4 lines 523 to 528.
Evidence: "Monday: all of slide 3 repeats Sunday's."
Why: Gulf markets trade on Sunday, so on Monday the Regional rows have a new close, and bullet 1 of H4 (carry only rows that have not traded) disagrees with "all". H_HISTORY.md itself notes 158 cases of "level moved but the day change printed 0 ... most in regional markets". Also no rule when Sunday had no edition, and it conflicts with H1 if Saad gives a fresh Bloomberg file on Monday.
Fix (owner approval needed): "Monday: rows whose market has not traded since Friday repeat Sunday's, with no Doc note" and let bullet 1 govern the rest.

F32. Medium. I3 lines 565 to 568, K5 lines 631 to 632.
Evidence: "Variance % = current / consensus - 1 ... (negative consensus: divide by the signed figure). Beat if above, Miss if below."; K5 "up to 2% 'in line', 2% to 5% 'broadly in line', over 5% 'exceeded' / 'fell short'".
Why: with a negative consensus the signed formula flips: a loss of 50 against a consensus loss of 100 is above consensus (Beat) but the variance is -50%, which K5 words as "fell short". Equal to consensus has no label. Exactly 2% falls in two bands. Units and rounding of the consensus figure are not given.
Fix: "Beat or Miss by current minus consensus; K5 wording follows Beat or Miss, size by the absolute variance; 2.0% is 'in line'; equal = '-'" (owner to confirm).

F33. Medium. I1 line 545, I4 lines 572 to 577.
Evidence: "Every actual results filing on Tadawul"; "Rows for another period go at the end".
Why: Nomu, REIT and fund results are not ruled in or out (E2 is Main Market only, L2 includes Nomu, C1 drops REIT filings). "Another period" has no base: the script uses the most common period that day, and a tie is undefined. "The same way" for uncovered losses should say smallest loss first.
Fix: one line on Nomu and REITs; "main period = the most common period label that day; tie: the later period".

F34. Medium. B2 lines 131 to 142, B3, B5 line 168.
Evidence: "Which news sources, in what order"; B3 covers only "Tadawul and Argaam"; B5 "its own archive only"; B2 "Skip any item with a lock icon".
Why: no rule for the same event in Argaam and Zawya, Arab News or an official site (which text, which tag). At launch the run's own archive is empty, so B5 cannot stop repeats of what the team already ran. Skipped lock-icon items have no Left out record, against B1's "Never dropped silently". The tag for a company item taken from Argaam during a Tadawul outage is not given. B5 "same event" against C2 "updates on an earlier announcement" is a judgement with no test.
Fix: "Same event in two sources: the earlier source in B2's order wins"; say whether the history database seeds B5; add a Left out reason for locked items.

F35. Medium. B4 lines 161 to 162, F4 line 413, F5.
Evidence: "SAR first, mn or bn, one decimal"; "Copy the % as the page shows it".
Why: the mn or bn threshold, amounts under SAR 1 mn, non-SAR amounts, share counts and percentages are not covered here; they live in style files that are not in the repo (F15). Yahoo shows two decimals and the bullet prints one, so rounding is applied but never stated.
Fix: one line of house format for each number type, or a pointer to a file that exists.

F36. Medium. Undefined terms across the file.
Evidence: "the Doc", "Left out list", "TK list", "the check list", "the final Desktop list", "FLAG" / "flagged" (F2, E1, F4) against "No flag" (H4, H5), "the database" (line 74), "slot 1" (line 227), "message Saad" (channel), "first Mac test" against "PC left on", "office PC" and the Windows path "Desktop\Archive" (K3), "a Drive folder" (line 103).
Why: these are outputs and channels the code must create, and the target machine is unclear (Mac or Windows). None is defined in the tree.
Fix: a short glossary at the top: what each list is, where it is written, what a flag is, the message channel, the target machine.

F37. Medium. R2 lines 32 to 36.
Evidence: "the run refuses to start it and sends Saad a message".
Why: no action for the rest of the run after a refusal (halt, or TK that section and carry on as A2b does for a crash).
Fix: "that stage's section stays TK and is listed; other stages carry on" (owner to confirm).

### Low

F38. Low. Header line 3 against headings and status.json.
Evidence: status "changed" on branches headed "approved by Saad" (D2, E1, H3, H4, H5, I1 to I4, J2, K2, K3, L1, L2); status "approved" on B3 "rewritten" and C2 "redrafted"; A1 "approved" with an open Gap; H2 "cut" with a live rule.
Why: the counts are right but the labels cannot be checked from the tree text, and status.json is not in the PR.
Fix: state in the header that "changed" means "settled, differs from the old rule"; ship status.json with the tree.

F39. Low. Header lines 7 and 15.
Evidence: "Every branch ends in a fixed action"; "Each branch names its source."
Why: not true for A2 (open), A1 (gap), C7 (no action verb: "War named only as backdrop ... attributed, neutral"), and R1, R2, A2b, F5, F6, G1 to G3, I3 have no Source line.
Fix: reword C7 as IF and ELSE; soften the two header claims or add the lines.

F40. Low. Small wording points.
- E2 line 373 "If more than 3 tie": a tie across third place (2 clear, 2 tied) is not "more than 3"; say "ties are broken by Tadawul's table order".
- E2 line 380 "IF two sectors tie ... name both": three or more not covered.
- F6 line 467 "move in different directions": is up plus flat "mixed"?
- F4 to F6: the US line is never said to always carry S&P 500, Nasdaq and Dow; only implied by line 455.
- C5 line 274 "Same topic: the newer release wins": no tie-break for equal times.
- I4 line 576 "Period labels are fixed: 3Q26, 1H26, FY26" reads as fixed values; means fixed format.
- L3 line 666 "moved a day by US holidays": no US holiday source; calendar time zone and columns not stated; L3's history has 13 "other" rows the rule now excludes without saying so.
- "Saudi Exchange" and "Tadawul" are used for the same site.
- E1 lists two sources for a company's sector (items 2 and 4) with no winner.
- A2b line 103 "never only to a Drive folder" hints at a second destination that K3 does not have.

## What I did not check
- Whether each branch matches the decision card Saad answered in chat (not in the repo).
- The history counts quoted in the tree (100 editions, 613 rows, 54 of 61 and so on); no database in the repo. Note i4_coverage_check.py has two ordering variants and I could not confirm which one gave "54 of 61".
- Live behaviour of any URL in E1 or F4, the Yahoo MSCI symbol, the Reuters newsletter addresses, or that the model id in R2 (claude-opus-5-5) exists.
- The external dmw-run repo and its rules, prompts, holidays.json and Mapping.xlsx (not reachable from this repo).
- That SCHEDULE_STRESS.md's timings are right; I only compared its timeline to A2b (they agree except the file-ownership rule in F14).
- The Arabic side, slide templates and PDF or email output, which the tree leaves to style files.
- Other helper files on sgfiz5 beyond DRAFT.md, status.json, render.py, SCHEDULE_STRESS.md, anb_coverage.csv, the 6 Dec archive (seed value 1,802,056,457.25 and TASI 10,190.03 confirmed present) and a skim of i4_coverage_check.py, H_HISTORY.md and I_HISTORY.md.
