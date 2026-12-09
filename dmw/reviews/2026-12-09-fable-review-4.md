REVIEW 4: TREE.md at d413fbb against d49fb0c (read-only, 9 Dec 2026)
Scope: only contradictions, dangling references and rules the edits broke. Line numbers are TREE.md at d413fbb.

COUNTS: Blocker 0, Should-fix 8.
No finding stops the build outright. T01, T02, T03 and T06 are the ones a coder hits on a normal day; fix those first. All eight are one-line wording fixes that follow rules already approved.

T01. Should-fix. Results in copy 2: glossary against A2b step 7. Lines 29-30, 192-194.
Evidence: line 30 "Results appear from the 10:05 test on, never in copies 1 and 2." Lines 193-194 "its own news and results since 9:30: copy 2 to the Desktop."
Why: copy 2 is built 10:00 to 10:05, before the test. One line puts results in it, the other forbids it. R12 b added line 30 and left step 7.
Fix: line 193 "its own news since 9:30" (drop "and results").

T02. Should-fix. Results-day test is circular. Lines 28-32, 197-198.
Evidence: line 197 "IF one or more results were filed inside the window: results day." Lines 31-32 "Window: ... to this edition's last sweep". Line 28 "Last sweep: ... 10:00, or 10:10 on a results day".
Why: the window's end depends on whether it is a results day, and the results-day test depends on the window. At 10:05 a result filed at 10:02 is inside the window only if the day is already a results day. Review 1 F18 (the approved R12 b wording) said "since the previous edition's last sweep"; "inside the window" was written instead.
Fix: lines 29 and 197 "one or more results filed since the previous edition's last sweep, as found at 10:05".

T03. Should-fix. I1 definition of "another period" makes I4 rule 3 unbuildable. Lines 746-747, 781.
Evidence: line 746 "'Another period' means the same period last year." Line 781 "Rows for another period go at the end, starred, with a footnote."
Why: every row is compared with the same period last year (I2 rule 1), so the definition names no row. The approved R12 l fix (review 1 F33) was a different sentence: the main period is the most common period label that day.
Fix: "The main period is the most common period label that day (tie: the later period); a row with any other label is 'another period'."

T04. Should-fix. K5 item 4 was not updated to match the new I3 line. Lines 767-768, 771-773, 835-836.
Evidence: line 767 "Actual above consensus = Beat, below = Miss, whatever the sign; equal = 'in line'. Bands: under 2%, 2% up to under 5%, 5% and over." Line 835 "Consensus clause from I3's variance: up to 2% 'in line', 2% to 5% 'broadly in line', over 5% 'exceeded' / 'fell short'."
Why: exactly 2% and exactly 5% land in different bands in the two rules. K5 also picks "exceeded" or "fell short" from the variance sign, which flips with a negative consensus (line 771), against "whatever the sign".
Fix: K5 item 4 "Direction from I3's Beat or Miss; size from the absolute variance, in I3's bands: under 2% 'in line', 2% up to under 5% 'broadly in line', 5% and over 'exceeded' / 'fell short'."

T05. Should-fix. Ministry award to one company: C2 item 2 against C5. Lines 409-411, 437-438.
Evidence: lines 409-410 "A regulator or ministry action about one named company (a license, an approval, a contract award to it) is Corporate under items 3 and 6." Lines 437-438 "Ministry items stay Economic even when a ministry signs or awards."
Why: the S03 line and the older C5 line give opposite sections for the same item (a ministry awards a contract to a named company).
Fix: line 438 add "except an action about one named company, which is Corporate (C2 item 2)".

T06. Should-fix. "-run" file against the deletion test. Lines 228-234.
Evidence: lines 228-230 "The run finds Saad's edits and deletions by comparing the Desktop file with the last copy the run wrote. An item Saad deleted is not put back in this edition." Line 234 "Later steps build on the '-run' file until Saad closes his."
Why: Saad normally has the deck open at 10:00, so this is the usual path. Once he closes it, his file lacks everything the run added to "-run" (Technicals, Bloomberg figures, late news). Compared with the last copy the run wrote, those read as Saad's deletions and are never put back. No line says how the run returns to his file.
Fix: add to item 3 "When Saad closes his file, the run adds its '-run' additions to Saad's file and works on it again; an item missing only because it was added in '-run' is not a deletion."

T07. Should-fix. Dangling reference: "history database". Lines 329, 96-104.
Evidence: line 329 "At launch the archive is seeded from the history database's last edition."
Why: the term is in no glossary line, not in "Files the run may open" and not in the repo. The glossary's "Database" is a different thing (Saad's inputs). R1 lets the run open only listed files, so the seed cannot be read as written.
Fix: name the file and add it to "Files the run may open" as the run's own file, or mark the line OPEN.

T08. Should-fix. Government MoU: C3 is tested before the C5 line that leaves it out. Lines 345-347, 427-428, 440-441, 445.
Evidence: line 427 "MoU, letter of intent or cooperation deal, with or without a value: runs as a normal Corporate item." Line 445 "Company MoUs run under C3. An MoU between governments is Left out." Line 339 "the first match decides" (C3 is step 6, C5 step 8).
Why: C3 rule 2 has no company limit, so an MoU between governments matches at step 6 and runs before the R07 line at step 8 is reached. Same pattern as review 3 S03.
Fix: C3 rule 2 "A company's MoU, letter of intent or cooperation deal ..."; add "An MoU between governments is Left out (C5)."

CHECKED AND CLEAN (no finding)
S01 holiday calendars (F1 line 605, F4 rules 1 to 4, no leftover "older date" test), S02 two markets closed, S03 never-Economic exclusion, S04, S05 archive-then-edit (A2b item 2 and K3 item 2 agree), S07, R3, R06, R08, R10 (10:14 and 10:29 in A2b and J2 agree), R12 a, c to j, m, n. DECISION_LOG tail matches the TREE diff.
