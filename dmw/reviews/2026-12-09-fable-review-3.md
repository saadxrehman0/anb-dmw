REVIEW 3: commit d49fb0c (Saad's answers to review 2) against 56d1f6e
Repo /home/claude/anb-capital, branch claude/project-thread-eahilx, head d49fb0c. Read-only review, 9 Dec 2026.
Files in the diff: dmw/decision-tree/TREE.md (+35/-17) and dmw/decision-tree/DECISION_LOG.md (+17). Nothing else changed.
Line numbers are TREE.md at d49fb0c unless marked "log" (DECISION_LOG.md).

COUNTS BY SEVERITY
Critical 0, High 1, Medium 5, Low 4. Total 10.

OVERALL
- Match to the approval: R01 order, the C2 item 2 additions, R02, R11, R13 to R16 are worded as approved. R03 is applied, but the way it is written breaks the source fallback (S01) and widens "two markets" to "two or more" while leaving "Always exactly 3 indices" in place (S02).
- Bonus-share sentence in C1 exception 8: faithful preservation, not a new decision. See the verdict after the findings.
- New side effects: the fixed order plus the C2 item 2 additions create overlaps inside C2 and make two C5 lines unreachable (S03). The "only adds" definition has no rule for a run item that Saad edited (S04).
- Log: the new entry is accurate on what was changed, but it quotes "go with suggested" while parts of the suggested R02 and R03 fixes were not applied, and it does not say so (S05). Six older log lines that now state the opposite of TREE.md were left in place (S06).

=====================================================================
HIGH
=====================================================================

S01. High. F4 rules 1 to 4, source fallback against the new TK rule. Lines 572-577, 591-594.
Evidence: line 575 "2. IF the date is not the session needed: go to the next source in the order." Line 576 "3. IF all three sources load and all show the same older date: that market had no session." Line 577 "4. IF a source cannot be read, or the sources show different dates: that index is TK." Removed line: "3. IF all three fail for an index: that index is TK." Line 593 "OPEN: whether the run's own browser window can read the price and % on the Reuters quote pages." Line 591 "Its Reuters page is end of day only (no morning figure)."
Why: the approved answer was about the case where no source shows the needed session. As written, rule 4 has no such limit. Read literally: (a) Yahoo cannot be read but Reuters shows the right date: rule 4 says TK, where the old rule used Reuters; rule 2 only covers a wrong date, so nothing now says "unreadable = go to the next source". (b) Yahoo shows the needed date and Reuters shows an older one (normal for MSCI AC Asia Pacific, line 591): "the sources show different dates" = TK, although rule 2 implies Yahoo is used. (c) No line states the positive case at all ("use the first source that shows the needed session"). (d) Rule 3 needs all three to load. If the Reuters pages cannot be read (still OPEN, line 593), no holiday can ever be detected, every Asian holiday becomes TK, and the MSCI rule at line 598 never fires.
Fix (wording, keeps the approved meaning and the old fallback; no owner OK needed for a to c): "1. Sources are tried in order. A source that cannot be read or shows a date other than the session needed is skipped. 2. The first source that shows the session needed is used. 3. IF no source shows the session needed AND all three loaded and show the same older date: that market had no session. 4. IF no source shows the session needed and rule 3 is not met: that index is TK." Point (d) needs the owner's OK: either accept TK until the Reuters OPEN item is settled, or say "all sources that load, at least two".

=====================================================================
MEDIUM
=====================================================================

S02. Medium. F4 Asia: "exactly 3" against the new two-or-more line. Lines 597-603; log 370-372.
Evidence: line 597 "Always exactly 3 indices." Line 598 "1. IF one of the 3 Asian markets had no session: MSCI Asia Pacific takes its place." Line 599 "IF two or more had no session: the line runs with the indices that traded." Line 601 "3. IF one of the three moves the other way from the other two ..." Log 370 "Asia: always exactly 3 indices (Saad, 7 Dec 2026). The 8 past days with 2 or fewer were errors".
Why: (a) line 599 produces a line with 1 index (or 2 if MSCI counts), which line 597 forbids and the log calls an error day. Line 597 was not changed. (b) It does not say whether MSCI Asia Pacific joins when two are closed. Review 2 suggested "MSCI Asia Pacific replaces one and the line runs with the indices that traded"; the commit dropped the first half. (c) "or more" goes beyond the approval ("two markets closed"): with all three closed, "the indices that traded" is none, and on a Monday (F1 rule 2 "Asia only", line 549) the Global bullet is empty with no action. (d) Rule 3 (odd one out) and the F6 "mixed" wording assume three indices; no rule for two or one.
Fix: line 597 "Always exactly 3 indices, except under rule 1 when two or more markets had no session" (wording, no owner OK). Needs owner OK: whether MSCI Asia Pacific joins the line when two are closed; the action when all three are closed (suggest: the Asia part is left out and the news Doc notes it; on a Monday the Global bullet is TK); "rule 3 is skipped when fewer than three of the default indices traded".

S03. Medium. C2 item 2 additions under the fixed order: overlaps inside C2 and unreachable C5 lines. Lines 310-319, 371-381, 399-407.
Evidence: line 310 "every item is tested in this order, and the first match decides"; lines 317-318 "7. C2 (included types). 8. C5 (Economic or Corporate placement)." Lines 371-374 "Official macro data (...), ministry or authority sector statistics, regulator or ministry action, OPEC+ decisions and Saudi holdings of US Treasuries: Economic candidates". Line 375 "3. Contracts, awards and work orders: Corporate." Lines 378-380 "tax, Zakat and tariff impact; ... licenses and regulatory approvals". Lines 403-404 "Never Economic: bilateral MoUs, royal calls and visits, foreign reserves, remittances, port throughput, weekly POS, OPEC / IEA forecasts. These go to the Left out list." Line 405 "SAMA monthly data: only money supply, credit and deposits count".
Why: before this commit "regulator or ministry action" was only a C5 placement description. It is now a C2 type test, and C2 is tested before C5 with first match. Two effects. (a) Inside C2 no order is given, and item 2 now overlaps item 6 ("licenses and regulatory approvals", "tax, Zakat and tariff impact") and item 3 ("awards"). A regulator approving a company's license, or a ministry awarding a contract to a listed company, matches both an Economic rule and a Corporate rule. (b) C5's "Never Economic" list and the SAMA line sit at step 8. Foreign reserves, remittances and weekly POS are official SAMA data and port throughput is an authority sector statistic, so they match C2 item 2 at step 7 and become Economic candidates (or "Extras go to Corporate") before C5 can leave them out. The overlap in (b) existed in the text before, but the old order was not stated; the explicit order now gives it a definite wrong answer.
Fix: add to C2 item 2 "except the types C5 lists as never Economic and the SAMA series C5 does not count; those are Left out" (wording, follows the H7 fix; no owner OK). Needs owner OK: one tie line for C2, for example "a regulator or ministry action about one named company (a license, an approval, a contract award to it) is Corporate under items 3 and 6; item 2 covers market-wide action".

S04. Medium. A2b "only adds": no rule for a run item Saad has edited. Lines 208-212, 222-223, 633-634, 653-658, 745-747.
Evidence: lines 209-211 "never changes or undoes an edit Saad made. It may still insert, reorder or remove its own items (D1, J1, H3, K2) and fill its own TKs." Line 212 "An item Saad deleted is never put back." Line 222 "D1 re-picks the 2, and the Arabic is rewritten." Line 745 "IF they differ: the run rewrites the Arabic from the English and the source figures". Line 657 "the lowest-ranked Corporate items go to the Left out list". Line 634 "The run applies what he asks".
Why: the definition is as approved, but it leaves the cases a coder meets first. (a) "Its own items" is not defined once Saad edits a bullet the run wrote: may D1 swap it out, H3 cut it for room, or D2 re-rank move it? (b) Saad edits an English bullet: K2 must rewrite the Arabic twin (allowed), but if Saad edited the Arabic by hand, K2 line 745 rewrites it, which line 209 forbids. (c) Saad reorders items: "reorder ... its own items" lets the next D2 insert undo his order. (d) "Never put back" has no scope (this edition only, or a repeat of the same event in the next edition) and no stated way to detect a deletion (compare with the last copy the run wrote). (e) G3 "applies what he asks" against "never changes ... an edit Saad made" when Saad asks the run to change his own edit.
Fix (needs owner OK): "A bullet Saad edited or moved counts as Saad's: the run does not reword, move or remove it, except that K2 rewrites its Arabic twin when Saad changed only the English. A change Saad asks for in the chat always applies. The run detects Saad's edits and deletions by comparing the Desktop file with the last copy it wrote. 'Never put back' covers this edition only; B5 covers later editions."

S05. Medium. Parts of the "suggested" R02 and R03 fixes were not applied, and the log does not say so. Lines 208-214, 548-553, 596-603, 750-753; log 596, 601-605.
Evidence: log 596 "Saad, 10:59 AM PKT: 'go with suggested for r01, 02 03, 13 to 16'". Review 2 R02 suggested, besides the definition: "the run opens the fixed-name file on the Desktop root, saves a copy of it to Desktop\Archive first, then edits it in place" and "after a '-run' save, later steps build on the '-run' file until Saad closes his". Review 2 R03 suggested, besides the closed-market test: "Rule 3 is skipped when MSCI Asia Pacific is already in the line" and "Sunday: the US part is the latest US session not yet reported". None of these four lines is in TREE.md. Line 751 still reads "Before a new copy lands, the previous one moves to Desktop\Archive\<edition date>\<time>".
Why: the task brief lists a narrower approval, and the commit matches that narrower list, so this is not an over-reach. But the log quotes the owner as approving "suggested" in full and then lists only part of it, with no line saying the rest was left out. A later reader will take the four lines as applied or as rejected. The K3 conflict (archive-then-replace against edit-in-place on the file Saad is working in) that R02 raised is still there.
Fix: confirm with the owner which is meant. If the narrow list: add to the log entry "Not applied from the suggested fixes: R02 archive-then-edit-in-place and the '-run' follow-on; R03 rule 3 skip and the Sunday US line. Still open." If the full suggestion: apply the four lines. Needs owner OK either way.

S06. Medium. Older log lines that now contradict TREE.md were left in place. Log lines 222-223, 311-312, 343, 380-381, 550, 562-563.
Evidence: log 343 "Wording only: 'alert' is now 'message Saad'"; TREE line 559 "IF none: the news Doc notes it (no message)". Log 380-381 "wrong date = next source in order; all fail = TK"; TREE lines 576-577 (new rules 3 and 4). Log 222-223 "a type named in neither C1 nor C2 goes to Left out with reason 'type not listed'" (filed under C2); TREE line 423 "named in none of C1 to C5" (now C5 item 5). Log 311 "Wording only: 'Read at 9:00 PKT (7:00 Riyadh)' is now 'Read from 9:10 PKT, before the Riyadh open'". Log 550 "Wording only (review F19): delivery times now match A2b". Log 563 "(review F20, wording only)".
Why: the new entry ends "These four were earlier filed as 'wording only'; they are owner-approved changes" (log 609-610), which is correct, but the four in-place lines still say "wording only", and 343 and 380-381 state a rule TREE.md no longer has. The previous commit fixed the same kind of problem in place (log 40, 112, 414); this one did not. There is no stale "OPEN" channel line in the log: the channel was only ever OPEN in TREE.md, and both TREE lines are fixed.
Fix (no owner OK): append to each line a pointer, for example log 343 "Changed 9 Dec 2026 (R16): the news Doc notes it, no message"; log 381 "Changed 9 Dec 2026 (R03), see F4 rules 3 and 4"; log 223 "Changed 9 Dec 2026 (R01): none of C1 to C5, now C5 item 5"; log 311, 550, 563 replace "Wording only" with "Owner-approved 9 Dec 2026 (R15 / R13 / R14)".

=====================================================================
LOW
=====================================================================

S07. Low. The fixed order now settles three review-2 R05 pairs without a line saying so. Lines 314-317, 325-326, 335, 341, 362, 377, 388.
Evidence: lines 314-317 "4. C1 exceptions ... 5. C1 out list. 6. C3 ... 7. C2". Line 341 out: "Routine exchange notices"; line 388 C3: "penalty, fine or suspension on a listed name". Line 326 out: "major shareholder stake changes"; line 377 C2: "M&A, stakes". Line 335 out: "Share buybacks, employee share plans"; line 362 exception: "capital increase, rights issue or capital cut".
Why: R05 said each pair needed the owner's OK. The approved order now decides them: an exchange suspension notice that reads as a routine exchange notice is left out before C3; a stake change by a major shareholder is left out before C2 item 5; a capital increase for an employee share plan, or a capital cut that cancels bought-back shares, runs under exception 8 before out item 8. These follow from the approved order, so they are not over-reach, but the owner approved an order, not these outcomes. R05 is made neither better nor worse in wording; it is now decided by position.
Fix: show the three outcomes to the owner once and add a tie line where he disagrees. Needs owner OK.

S08. Low. C6 and C7 both still say "Tested first"; C7 rule 1 under "first match decides". Lines 310-312, 427, 437-439.
Evidence: lines 311-312 "1. C6 (red line). 2. C7 (war)." Line 427 "Tested first on every item, before C1 to C5". Line 437 "Tested first on every item, before C1 to C5". Line 438 "the story may run".
Why: the header now numbers C7 second, while C7's own line says first. Small, but the two places can drift. Also the header now puts C6 and C7 inside the "first match decides" list (before, first match applied only "after that"). A backdrop war story matches C7 rule 1, so read literally the test stops at "may run" with no section. This makes review-2 R18 slightly worse.
Fix (wording, no owner OK): line 437 "Tested second, after C6 and before C1 to C5". Add to the header "A C7 rule 1 match does not end the test; the item goes on to step 3."

S09. Low. C5 Corporate line was narrowed; it is in review 2's suggested fix but not in the approval list given for this review. Line 402; log 599.
Evidence: old "Corporate: any company or project story, listed or not." New line 402 "Corporate: a company or project story, listed or not, of a type C1 to C3 include."
Why: it matches review 2's R01 suggested wording and the owner's "go with suggested", and the log records it, so I read it as covered. It is flagged only because the brief's "exactly this" list does not name it. Side effect: any such story already matched at steps 4, 6 or 7, so the line can never be the first match at step 8; it is now a description, not a rule. D2 group 6 "other events" (line 470) still has no type that can reach it.
Fix: none needed if the owner's "suggested" covers it. Optional: mark the line as a description ("Corporate holds ...").

S10. Low. Layout and wording slips in the new lines. Lines 423-424, 559, 598-599; log 607-608.
- Line 599: the second IF sits inside numbered item 1 with no number of its own, and item 1 (closed market) comes before item 2 ("Which 3: by default"). A reference to "F4 Asia rule 1" now means two rules.
- Line 559 is 115 characters; the file wraps at about 100.
- Lines 423-424: the catch-all is item 5 of the C5 list about the 2 Economic slots. It works, and the header points to "C5 end", but it is a file-wide rule filed under a placement rule. A short "C8. Type not listed" would be clearer (branch IDs are referenced from the log, so this needs the author's call, not the owner's).
- Log 607-608: "R13 to R16: approved as written ... R16 changed" contradicts itself. Suggest "R13 to R15 approved as written; R16 changed".
- Log 598 says "OPEC+" and "US Treasury holdings"; TREE says "OPEC+ decisions" and "Saudi holdings of US Treasuries". Same meaning.
Fix: wording only, no owner OK.

=====================================================================
VERDICT ON THE BONUS-SHARE SENTENCE (C1 exception 8, lines 363-364)
=====================================================================
Faithful preservation, not a new decision.
Evidence: the old tree (quoted at log 190) said "Bonus shares (not part of Saad's capital-change call; these go in the calendar)." Out item 12 at 56d1f6e already read "Bonus shares, including a capital increase by bonus shares (they go in the calendar)" (line 340, unchanged). Exception 8 reads "a listed company's own capital increase ... runs" (line 362). With exceptions now tested before the out list, a bonus-share capital increase would match exception 8 first and run, which reverses both the old sentence and item 12. The added sentence "A capital increase by bonus shares is not one of these; it stays out (out list item 12)" keeps the outcome the owner already had. It adds no new type and no new outcome, and the log records it (log 599-600). L2 line 782 "bonus-share eligibility" in the calendar is consistent with it.
One edge it does not cover, and did not cover before: one filing that carries both a bonus issue and a rights issue or cash increase. Not made worse by this commit.

=====================================================================
CHECKED AND CLEAN
=====================================================================
- R01 order: lines 310-319 list C6, C7, C4, C1 exceptions, C1 out list, C3, C2, C5, then type not listed, exactly as approved. "C6 and C7 override any include rule" kept (line 320).
- R01 C2 item 2: the three approved types are added and nothing else (lines 371-374). Old C2 item 8 is gone; no line in TREE.md still points to "C2 item 8" or to "neither C1 nor C2". C2 item 7's pointers (C1, C3) still resolve.
- No other line in TREE.md says "first match" with a different order (only line 310).
- R02: lines 208-212 match the approval word for word in meaning; the pointers D1, J1, H3, K2 all exist. Log 601-602 matches.
- R03 F1: line 552-553 now defers to F4 and repeats the same test; no second definition of "closed" remains. The F4 OPEN line is removed and nothing points to it.
- R11: glossary line 47 and A2b lines 216-217 both say the project chat with Claude; "not Telegram" is stated once. No "OPEN" channel line and no other "Telegram" remain in TREE.md. Intro line 8 and line 215 are consistent with it.
- R13: K4 line 757 and the K heading match A2b (10:15 to 10:20; 10:30 to 10:35) and Times line 117. Unchanged by this commit, now logged as owner-approved.
- R14: L heading "built 9:10 to 9:27, A2b" matches A2b step 2. Unchanged, now logged as owner-approved.
- R15: line 497 "(12:00 PKT)" is right: Tadawul opens 10:00 Riyadh and the glossary sets Riyadh at PKT minus 2 (line 92).
- R16: F2 line 559 notes the missing newsletters in the news Doc with no message, as approved. No other line says F2 messages Saad.
- Remaining OPEN lines (106, 155, 158, 161, 233, 593, 702, 750) are all still really open; none refers to an item this commit closed.
- Log entry (log 595-610): every change in the TREE diff is listed, including the bonus-share sentence, the C5 Corporate line and the removed OPEN line. The review file it cites exists at dmw/reviews/2026-12-09-fable-review-2.md.
- The diff touches only the two files.

=====================================================================
NOT CHECKED
=====================================================================
- The owner's actual messages. I used the approval list in the task brief and the quote in log 596; I could not see the chat, the 10:59 AM PKT time or the exact words.
- Whether the rules are right for the business or match past editions.
- Live sources (Tadawul, Yahoo, Reuters, Investing.com) and whether the Reuters quote pages load.
- The still-open review-2 findings R04 to R10, R12, R17 to R23, except where this commit changed them (R05 in S07, R18 in S08).
- The commit message text, DRAFT.md, scripts, style files and any file outside the two in the diff.
- The log beyond the lines that touch R01 to R03, R11 and R13 to R16; I did not re-read all 610 lines for other stale entries.
