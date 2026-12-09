PR 3 REVIEW 2: dmw/decision-tree/TREE.md rewrite (32b8f95) against the old tree (e43639d)
Repo saadxrehman0/anb-capital, head claude/project-thread-eahilx = 32b8f95, base main. Read-only review, 9 Dec 2026.
Line numbers are the new TREE.md unless marked "old" or "log" (DECISION_LOG.md).

COUNTS BY SEVERITY
Critical 0, High 3, Medium 9, Low 11. Total 23.

OVERALL
- Meaning drift: every branch R1 to L3 compared old against new. All 16 listed fixes are present and worded as approved. I found no changed threshold, URL, source order or exception outside the fix list. The 7 quote-table rows and all Tadawul URLs are identical. What I did find is 8 small changes that are not on the fix list (R05, R11, R13 to R19); the log files most of them as "wording only", but each alters a time, an action or a tie rule.
- Lost content: nothing of substance. Every number, date, name and file name in the old file is in the new TREE.md or DECISION_LOG.md (token check, zero misses). Two things are in the log only and no longer act as rules: the bonus-share tie note (R05) and "Ask-default: run" (R19).
- As a spec: 3 remaining places where a coder must guess on a core path (R01 to R03), and the log contradicts the rulebook in two places (R04).
- Readability: good. The glossary, Times and Files sections make it readable cold. Gaps listed in R22.

Type tags: [Drift] = meaning changed outside the fix list. [Spec] = contradiction, gap or ambiguity in the new file. [Log] = DECISION_LOG.md problem. [Read] = readability.

=====================================================================
HIGH
=====================================================================

R01. High. [Spec] C heading, C2 item 8, C3, C4, C5. Lines 305-306, 369-370, 380-390.
Evidence: line 305 "C6 (red line) and C7 (war) are tested first ... After that, the first match decides." Line 369 "IF an item's type is named in neither C1 nor C2: Left out, reason 'type not listed'". Line 385 "Economic: macro and statistical data, regulator or ministry action, sector-wide statistics (incl. banks' pre-Zakat profit, cement sales), OPEC+ decisions." Line 388 "Corporate: any company or project story, listed or not." Line 392 "Saudi holdings of US Treasuries: Economic, topic 3".
Why: the new catch-all tests only C1 and C2 and sits before C3, C4 and C5. Types that C5 includes but C2 does not name (regulator or ministry action, OPEC+ decisions, US Treasury holdings, national-level statements under C5 rule 1) are "type not listed" and get left out before C5 is reached. C2 item 2 names only "Official macro data ... and ministry or authority sector statistics". Line 388 "any company or project story" also reads as an include rule that the catch-all cancels. C4 (estimated results) is reached only through C1 item 11 "Results themselves", which gives the wrong reason and skips "the news Doc notes the company reported". D2 group 6 "other events" (line 454) has no type left to hold.
Fix (wording, follows the approved fix's intent): move the catch-all to the end of C as its own line: "IF an item's type is named in none of C1 to C5: Left out, reason 'type not listed'." Add to C2 item 2 the C5 types (regulator or ministry action, OPEC+ decisions, US Treasury holdings). Change line 388 to "Corporate: a company or project story of a type C1 to C3 include". State the test order: C6, C7, C4, C1 exceptions, C1 out list, C3, C2, C5 placement, catch-all. Needs owner OK only for the order.

R02. High. [Spec] A2b "Working on Saad's file" against A2b fixed actions, J1, H3, K2, K3, G3. Lines 208-211, 217-218, 615-616, 635-640, 705-706, 725, 730-732.
Evidence: line 208 "From 10:00 the run builds on Saad's Desktop file and only adds to it. It never rebuilds it." Line 217 "A stronger Economic item found before the last sweep: D1 re-picks the 2, and the Arabic is rewritten." Line 705 "go through C and join at their D2 rank". Line 639 "IF slide 2 is full: the lowest-ranked Corporate items go to the Left out list". Line 725 "the run rewrites the Arabic". Line 616 "The run applies what he asks". Line 731 "Before a new copy lands, the previous one moves to Desktop\Archive\<edition date>\<time>". Line 209 "IF that file is open or locked: the run saves its copy beside it with '-run' in the name".
Why: the fix settled the policy, but "only adds" is not defined against five rules that replace, reorder or remove content after 10:00 (re-pick, insert at rank, cut for room, Arabic rewrite, Saad's requested changes, filling a TK). K3 moves the previous copy to Archive before the new one lands, which is the same file Saad is editing; in-place edit and archive-then-replace are different builds. Not said: which file is "Saad's Desktop file" (EN, AR or both; the fixed-name copy 1), whether Saad's manual deletions survive a re-rank, and which file later steps build on once a "-run" copy exists.
Fix (needs owner OK): define "only adds" as "never rebuilds the deck from scratch and never changes or undoes an edit Saad made; the run may still insert, reorder and remove its own items under D1, J1, H3, K2 and fill its own TKs". Add: "the run opens the fixed-name file on the Desktop root, saves a copy of it to Desktop\Archive first, then edits it in place"; "an item Saad deleted is not put back"; "after a '-run' save, later steps build on the '-run' file until Saad closes his".

R03. High. [Spec] F1 and F4, closed market against TK. Lines 531-535, 556-558, 578-585.
Evidence: line 535 "A market had no session (is closed) when the quote's date is not the expected session date." Line 557 "IF the date is not the session needed: go to the next source in the order." Line 558 "IF all three fail for an index: that index is TK." Line 579 "IF one of the 3 Asian markets had no session: MSCI Asia Pacific takes its place." Line 584 "OPEN: when all three sources show an older date for an Asian index, the rules do not say whether that market had no session ... or the index is TK."
Why: one condition (older date on a quote) has three answers: closed (535), try the next source then TK (557-558), and not decided (584). Line 535 states as settled what line 584 says is open. Every Asian holiday hits this. Also no action for: two or three Asian markets closed the same day (Lunar New Year: Hang Seng and CSI 300), so "Always exactly 3" (578) cannot be met; whether rule 3 (odd one out) still applies once MSCI has replaced a closed market; a source that cannot be reached at all (not the same as an older date); Sunday when the US was closed on Friday (line 531 "US Friday close" does not exist, and rule 4 does not fire because Thursday's US close was never reported); which time zone "the quote's date" is read in.
Fix (needs owner OK): "IF all three sources load and all show the same older date: the market had no session. IF a source cannot be read or the sources disagree: TK." "IF two or more of the three Asian markets had no session: MSCI Asia Pacific replaces one and the line runs with the indices that traded" (or TK, owner's pick). "Rule 3 is skipped when MSCI Asia Pacific is already in the line." "Sunday: the US part is the latest US session not yet reported." Then delete the OPEN line.

=====================================================================
MEDIUM
=====================================================================

R04. Medium. [Log] DECISION_LOG.md contradicts TREE.md. Log lines 40-41, 112, 414, 591-593; TREE lines 102-103, 211, 618, 782-783.
Evidence: log line 40 "9 Dec 2026 (owner fix H13): whether Mapping.xlsx is the run's own file is OPEN; until settled, the run does not open it." TREE line 102 "Mapping.xlsx: the run's own file (source of tickers)." Log line 112 "How Saad asks for changes is OPEN." and line 414 "how Saad asks is OPEN". TREE line 211 "Saad asks the run for changes in the run's chat thread (the project chat with Claude)." Log lines 592-593 give Saad's later answers, at the very end.
Why: a reader of the log's Whole file, A2b and G3 entries gets the opposite of the rulebook and of the approved fix. Line 40 is an instruction ("the run does not open it").
Fix: edit log lines 40, 112 and 414 to carry the answer ("settled 9 Dec 2026: ...") in place of OPEN. No owner OK needed.

R05. Medium. [Drift] [Spec] C1 order and the bonus-share note. Lines 305-306, 310-350.
Evidence, old line 200: "Bonus shares (not part of Saad's capital-change call; these go in the calendar)." New line 326: "Bonus shares (they go in the calendar)." New line 332: "These run in Corporate, as exceptions to the list above". New line 348: "a listed company's own capital increase, rights issue or capital cut runs". Line 306 "the first match decides."
Why: the dropped words were the only tie rule for the most common Saudi capital increase (by bonus shares): they said it is out. Now it matches out item 12 and exception 8 with no winner. The split into two lists also makes "first match" wrong as written: read top down, a Nomu move or a name change matches item 13 "Routine exchange notices" before its exception is reached. The log (line 190) keeps the old sentence but the log is not a rule. Other pairs with no winner, unchanged from the old file: "major shareholder stake changes" (out) against "M&A, stakes" (C2 item 5); "Share buybacks" (out) against "capital cut" (in); "Routine exchange notices" (out) against "suspension on a listed name" (C3).
Fix: restore "Bonus shares, including a capital increase by bonus shares" in item 12 (restores old meaning, no owner OK). Add "The exceptions are tested before the out list." One tie line for each other pair needs owner OK.

R06. Medium. [Spec] B1 window mechanics after the fix. Lines 26-34, 112-113, 215-216, 247-253, 257-258.
Evidence: line 251 "ELSE IF the article's own page date and time is inside the window: in." Line 250 "IF the page shows no date". Line 216 "the exact time of this edition's last sweep". Line 190 "10:00: last news sweep (done about 10:09)". Line 112 "Tadawul and Argaam stamp their times in Riyadh time".
Why: the window is now a clock time, so four cases need an action the file does not give. (a) A page with a date but no time (common on Zawya, Arab News, official sites) dated on a boundary day. (b) "The time of the last sweep": its start (10:00) or its end (about 10:09)? An item stamped 10:04 is in or out depending on the guess, and the next edition's window start moves with it. (c) The first live edition has no previous edition, and an edition after a missed run day has no last-sweep time on record. (d) Time zone of Zawya, Arab News, SPA, GASTAT and SAMA page times is not stated; only Tadawul and Argaam are.
Fix (needs owner OK for a and c): "(a) date with no time: in IF the date is after the previous edition's date or equal to this edition's date and the item is not in the archive (B5)"; "(b) the last sweep time is the sweep's start time, saved to the archive"; "(c) no saved time: use 10:00 on the previous run day"; "(d) SPA, GASTAT, SAMA and Arab News are Riyadh time; Zawya is [zone]".

R07. Medium. [Spec] C5 SAMA line and "Never Economic" against C3. Lines 356-357, 373-377, 385-391.
Evidence: line 391 "SAMA monthly data: only money supply, credit and deposits count (topic 4, banking and money)." Line 385 "sector-wide statistics (incl. banks' pre-Zakat profit, cement sales)". Line 389 "Never Economic: bilateral MoUs ... These go to the Left out list." Line 376 "MoU, letter of intent or cooperation deal, with or without a value: runs as a normal Corporate item." Line 396 "Energy means oil and gas output and prices"; line 312 out: "commodity or crypto prices".
Why: banks' pre-Zakat profit is a SAMA monthly figure, so line 385 includes what line 391 excludes. "Count" has no action for the other SAMA monthly series (Left out, or Corporate?). A bilateral MoU is Left out under C5 and runs under C3; with first match, C3 wins and the C5 line never applies. Oil prices are topic 1 in C5 and out in C1 item 1.
Fix (needs owner OK): "Other SAMA monthly series: Left out, reason 'SAMA series not used'; banks' pre-Zakat profit is the one exception (topic 5)" or drop it from line 385. "C3 covers company MoUs; an MoU between governments is Left out." "Energy means official oil and gas output data; daily prices stay out (C1)."

R08. Medium. [Spec] E1 TK scope and the match test. Lines 483-485, 491-494, 505-509, 628-629; A2 lines 152-154.
Evidence: line 484 "IF they do not match: TASI and sector figures stay TK". Line 492 "IF the Tadawul report's market date is not the previous session: TASI figures stay TK and the run messages Saad." Line 508 "the TASI figures stay TK". Old line 349 had "(6 Dec: 10,190.03, -0.33% on both)".
Why: three failure cases use two scopes ("TASI figures", "TASI and sector figures") and neither is defined. A stale Detailed Daily also feeds the top gainers (E2), every market cap used in D2 ranking, the value traded line and all Tadawul parts of slide 1 (A2 item 1); none of these has an action. "Match" lost its only hint: which fields (close, %, both) and whether exact. "The Tadawul report" (492) does not say which of the two reports, or both.
Fix: define once: "TASI figures = everything read from the Detailed Daily and market summary page: the TASI bullet, sector, gainers and losers, and the Tadawul parts of slide 1. D2 then ranks with the latest saved market caps." "Match = TASI close equal to 2 decimals and % equal to 2 decimals." "Both Tadawul reports are date-checked." Scope wording needs owner OK.

R09. Medium. [Spec] I2 rule 1 covers quarters only. Lines 664-665, 670, 697.
Evidence: line 670 "Results use the current quarter against the same quarter of the previous year." Line 664 "Every actual results filing on Tadawul: quarter, half-year or full year".
Why: the approved wording fixes quarterly filings but a half-year or full-year filing has no stated comparison, and a quarterly filing also carries year-to-date columns (6M, 9M). A coder can pick the wrong column for 1H26 and FY26 rows.
Fix (wording, same intent): "Each row uses the filing's own period (quarter, half-year or full year) against the same period of the previous year. In a quarterly filing the quarter columns are used, never the year-to-date columns."

R10. Medium. [Spec] J2 cannot be produced (old review F21, still stands). Lines 215, 709-710.
Evidence: line 710 "The final check list names it ('filed 10:14, held for the next edition') so Saad sees it."
Why: no step after the last sweep looks for new filings, so the run cannot know about a 10:14 filing. A2b has no such check.
Fix (needs owner OK): add to A2b "one headline-only check at 10:14 (10:29 on a results day), used only for the held list", or delete line 710.

R11. Medium. [Drift] [Spec] The message channel. Lines 8, 47, 211-212.
Evidence, old line 7: "Telegram questions are rare: only for exceptions Saad has agreed to by name". New line 8: "The run messages Saad only where a branch says so." New line 47: "OPEN: the channel is not set (A2b)."
Why: the old file named Telegram; the new file makes the channel OPEN. That is not on the fix list (the list settles only how Saad asks the run, not how the run reaches Saad). Nine rules end in "message Saad" (R2, A2b x2, B2, C6, E1 x3, F2), three of them "at once", and none can be built until this is set. Also not stated: which stage reads Saad's chat requests and how often between 9:35 and 10:23.
Fix (needs owner OK): either restore "Channel: Telegram" or keep OPEN and list it with the other OPEN items as blocking. Add "the run reads the project chat every [n] minutes from 9:35 until the finals".

R12. Medium. [Spec] Earlier Medium findings that still cause ambiguity in the new text (bundle of 14; each unchanged in meaning from the old file, so not drift).
a. Sweep overlap (old F17). Lines 171-173, 233-234: sweeps "every 10 minutes" but one sweep takes about 9 to 20 minutes; no rule for overlap or for copy 1 if the first sweep is unfinished at 9:27. Line 233 "the 9:27 stop is the first thing to slip" is an IF with no action and contradicts "hard stop".
b. Results-day test (F18). Lines 29, 186: "since the last edition" should be "inside the window"; a result filed 10:00 to 10:05; whether results appear in copy 1 and 2 (line 182 says yes, section I heading says 10:05 and 10:10).
c. Evening calendar save (F20). Line 166: no clock time, no rule for the evening before Sunday, no action if the saved Argaam calendar is missing at 9:10.
d. D2 groups (F23). Lines 443-463: no group for rating outlook changes, claims with a SAR amount, disposals, PIF, oil and gas, incidents, regulator statements and macro items that lost Economic; no rule for an item in two groups; USD-valued items; "the day before the edition" is not a session on Sundays.
e. Identifiers (F25). Lines 70-72, 486-489: the glossary defines "Code" and "Trading name" but E1 still says "symbol, full name and sector" and "matched by symbol"; the coverage list key is not stated; tickers come from Mapping.xlsx (782) while E2 says "not a mapping file" (518).
f. E2 (F27). Lines 514, 523: "shows 0.0%" needs the rounding rule; "top mover" does not say gainer, decliner or largest either way.
g. F2 (F28). Lines 540-542: "tradingday@, morningbid@" have no domain or mailbox; "first" implies an open site list; "fidelity check" is undefined.
h. Global bullet against slide 3 (F29). Lines 554, 625-626: the bullet uses Yahoo, slide 3 may use Bloomberg for the same index; no rule on a difference inside one deck.
i. H3 (F30). Lines 635-641: "next item always goes on if it fits" against "lowest-ranked go"; "short version" undefined; no overflow action for the Results table or calendars.
j. H4 (F31). Lines 644-647: rule 1 (carry only rows that have not traded) against rule 2 "Monday: all of slide 3 repeats Sunday's"; Gulf markets trade on Sunday.
k. I3 and K5 (F32). Lines 683-685, 746-747: negative consensus flips Beat and Miss against the variance sign; equal to consensus has no label; exactly 2% and 5% sit in two bands.
l. I1 and I4 (F33). Lines 664, 693: Nomu, REIT and fund results not ruled in or out; "another period" has no base period.
m. B2, B3, B5 (F34). Lines 260, 273, 296: same event in Argaam and Zawya or an official site; locked Argaam items get no Left out line although line 254 says none is dropped without one; B5's archive is empty at launch.
n. R2 (F37). Lines 136-137: after a refused stage, no action for the rest of the run.
Fix: as proposed in the first review; d, f, h, j, k, l need owner OK.

=====================================================================
LOW
=====================================================================

R13. Low. [Drift] K4 delivery time. Lines 736-738, heading 714.
Evidence, old line 624: "Final files on the Desktop at 10:15 (10:30 on a results day)". New line 737: "Final files on the Desktop by 10:20 (10:35 on a results day)." Old heading "K. Finals (10:15, results day 10:30)", new "(checks from 10:09, results day 10:20)".
Why: a number changed and it is not on the fix list. The log (line 550) calls it wording only. It does remove a conflict with A2b (10:15 to 10:20), so it is likely right.
Fix: keep; add it to the owner-approved list. Needs owner OK.

R14. Low. [Drift] Section L timing. Line 751.
Evidence, old line 639: "## L. Next edition prep (after 10:30)". New: "## L. Calendars (built 9:10 to 9:27, A2b)".
Why: when the calendars are built changed in the heading; not on the fix list; the log (line 562) calls it wording only. It matches A2b, so likely right.
Fix: keep; add to the owner-approved list. Needs owner OK.

R15. Low. [Drift] E1 read time and B heading. Lines 244, 481.
Evidence, old line 347: "Read at 9:00 PKT (7:00 Riyadh), before the open". New line 481: "Read from 9:10 PKT, before the Riyadh open". Old "B. Collecting the news (S1, 9:00)", new "(from 9:10)".
Why: a time changed outside the fix list (logged as wording, review F26). Matches the 9:10 start. Line 481 could also give the Riyadh open in PKT (12:00) so "before the open" can be tested.
Fix: keep; add to the owner-approved list; add "(12:00 PKT)".

R16. Low. [Drift] F2 "alert" became "message Saad". Line 541.
Evidence, old line 399: "IF none: alert, then a Reuters-credited copy". New: "IF none: message Saad, then use a Reuters-credited copy".
Why: "alert" had no recipient; the rewrite picked Saad. That adds a message on every day the newsletters are missing. Logged as wording only.
Fix: confirm with owner, or make it "the news Doc notes it". Needs owner OK.

R17. Low. [Drift] [Read] H2 and the other cut branches. Lines 184-185, 236-240, 631-632.
Evidence, old lines 508-511: "Updated 7 Dec 2026: Saad sends the Technicals PPT between 9:35 and 10:00 ... Not sent by 10:00 = yellow TK, listed (A2b)." New line 632: "Cut: the run does not do this." New line 184: "Technicals not sent by 10:00: slides 4 and 5 are yellow TK, listed."
Why: the rule survived (moved to A2b), but H2 now reads as if late Technicals are never handled. "The run does not do this" under a heading that names a situation (A3, A4, H2) is not a sentence an outsider can parse. "Slides 4 and 5 are yellow TK" is not defined: two placeholder slides, or no slides?
Fix: H2 "Cut as a branch. The live rule is A2b step 8." A3 and A4: "Cut: cannot happen, the run reads no team files." Define the TK slide ("two blank slides with a yellow TK box").

R18. Low. [Drift] [Spec] C7 and C6 outcomes. Lines 413-424.
Evidence, old line 291: "War named only as backdrop to an economic or company story, attributed, neutral." New line 422: "the story may run; the war is mentioned attributed and neutral."
Why: "may run" is not a fixed action (should be "the item goes on to C1 to C5"). There is no ELSE for a war report that has a market or company angle but is not backdrop-only. C6 and C7 "out" give no Left out reason text, though every other out rule does.
Fix: "IF ... backdrop: the item continues to C1 to C5 ... ELSE IF standalone ...: Left out, reason 'war report'. ELSE: continues to C1 to C5." C6 reason "red line". The ELSE needs owner OK.

R19. Low. [Drift] [Spec] A1 holiday list. Lines 144-148.
Evidence, old lines 47-48: "Gap: holidays.json is empty for 2026 and 2027"; "Ask-default: run." New: "Holiday list: kept by the run, filled from Tadawul's official holiday notices. Saad checks it once."
Why: the fix is in, but the old default for an unfilled list ("run") is gone from the rules and nothing replaces it: no action if the list has no entries for the current year or Tadawul's notice page cannot be read; "Saad checks it once" does not say when or what happens before he has. Note the E1 date check does not catch a missed holiday (the previous session is still the latest report).
Fix (needs owner OK): "IF the list has no entry for the current year: run, and message Saad once."

R20. Low. [Spec] Files and writes lists; stray source lines. Lines 96-105, 227, 759.
Evidence: line 105 "Where the run writes: the Desktop root, Desktop\Archive, and its own archive (K3)." Line 227 "never only to a Drive folder". Line 759 "Bloomberg is not used." (old: "No Bloomberg on the runner.")
Why: the write list leaves out the database (86), the news Doc, section files and the "-run" file; the read list leaves out Gmail (540) and the websites. Read as complete lists they conflict with those rules. "A Drive folder" hints at a second destination that K3 does not have. "Bloomberg is not used" in L1 reads as file-wide and clashes with the Bloomberg Excel.
Fix: complete both lists or say "local files only"; line 227 "always to the Desktop root"; line 759 "Bloomberg is not used for calendar dates".

R21. Low. [Spec] B4 "only three calculations" against internal maths. Lines 291-293, 457, 675, 746, 588.
Evidence: line 291 "The only calculations allowed are these three". Line 457 "ranked by value divided by the company's market cap". Line 675 "the filing's % must fit its own figures". Line 588 "moved less than 0.05%".
Why: D2 ranking, the I2 fit check, K5 bands and F5 rounding all compute something. A literal reader sees a conflict.
Fix: "B4 covers numbers printed in the deck. Ranking, checks and rounding to house format are not printed calculations."

R22. Low. [Read] Readability for an outsider.
- No slide map. The file never says what sits on slides 1, 2 and 3 (news, calendars, Results table, market tables). The old R1 reason line was the only place that put the calendars on slide 2; it is now in the log only. H3, H4, H5 and A2 cannot be followed without it. Add four lines to the glossary.
- Undefined or half-defined terms: "Fable", "Opus medium" (R2, 132-134); "EMAIL MB" (740); "short version" (638); "fidelity check" (542); "heartbeat" (221); "data part 1 / part 2" (170, 178); "seed" (500); "lock icon or bar-chart icon" (260); "slot" (355, 402); "ANB-covered"; finance abbreviations (PIF, POS, MoU, REIT, DY, MoM, API, EIA, SPA, GASTAT, SAMA) have no gloss.
- Numbering restarts inside a branch (A2b has five lists that each start at 1; E1 has four; some "lists" are a single item numbered 1, lines 296, 381, 502, 508). "A2b step 3" is not a unique reference. Number each branch straight through or name the sub-lists.
- The convention "numbered = IF/ELSE rule, dash = note" is used but never stated in the intro.
- 11 OPEN lines are spread over the file (47, 106, 155, 158, 161, 212, 228, 574, 584, 682, 730). Add one "Open items" table so a coder can see what blocks the build.
- Rules stated twice can drift apart: the topic order (394-400 and 433-436), "fewer than 2" (403, 431), the C6 and C7 order (305-307, 411, 421), R1 item 3 and the Files section.
- Glossary "Run: ... from 9:10 to the final files" leaves out the evening calendar save (166).
- Line 388 and the glossary do not say that Economic and Corporate sit on slides 1 and 2.

R23. Low. [Log] DECISION_LOG.md references. Log lines 43-47 and throughout.
Evidence: "Review: /tmp/fable-review/pr3-review.md (findings F01 to F40)"; "Owner-approved fixes ... C1/A2, C2/B1, H1 to H14".
Why: the review file is a temp path outside the repo, so every "(Review Fnn)" pointer is dead for a later reader. Fix labels H1 to H14, C1 and C2 look like branch IDs (H1 to H5, C1, C2 exist); the log warns once but then writes "fix H2" under branch R1 and "fix H7" under branch H3. The log also files R13 to R16 as "wording only" although each changes a time or an action.
Fix: commit the review beside the log or drop the pointers; rename fix labels (for example FX01 to FX16); move R13 to R16 out of "wording only".

=====================================================================
CHECKED AND CLEAN (no finding)
=====================================================================
- R1, R2, A2, B2 to B5, C2 to C4, D2, E2, F3, F5, F6, G1 to G3, H1, H4, H5, I1, I3, I4, K1 to K3, K5, L1 to L3: same meaning as old apart from the listed fixes.
- C1 "index weights" removed from the wrap-up line: it is still out under item 3; logged; no change.
- "No Maybe list", "No tiers, no Maybe" removed (C3, J1): these named retired mechanisms; logged; no change.
- D1 example now ranks PMI and crude output by release time: follows from the approved "crude output topic 1" fix; logged.
- "first Mac test" became "first office-PC test" everywhere: covered by the drop-folder fix; logged.
- All examples lost their dates in TREE.md; every date is in the log.
- F4 table: 7 rows, 21 links, identical. E1 URLs identical. All thresholds (0.05%, 2%, 5%, 3 stocks, 22 sectors, 29 tiles, 15 minutes, 5-minute retry) identical.
- The diff touches only TREE.md and DECISION_LOG.md.

=====================================================================
WHAT I DID NOT CHECK
=====================================================================
- Whether the rules are right for the business, or match past editions. I compared texts only.
- Any live source: Tadawul, Argaam, Yahoo, Reuters, Investing.com pages and the quote links were not opened.
- Files named but not in the repo: anb_coverage.csv, the 6 Dec seed report, Mapping.xlsx, SCHEDULE_STRESS.md, the history files, style files, scripts.
- The owner's fix cards themselves. I used the fix list in the task brief as the source of what was approved; I could not verify the wording against the cards or the chat.
- DRAFT.md and the old dmw-run repo.
- The Arabic side: no Arabic rules are in the file.
- The lost-content check was by token (every number, date, capitalised name and file name in the old file) plus a branch-by-branch read; I did not diff every sentence of the 593-line log against the old file word for word.
- The slide 3 content behind R12j (that Gulf rows are on slide 3) is taken from the first review, not seen by me.
