DMW run, edition {edition}, market date {market}. Stage: Asia sentence (9:30 PKT, once, never re-read).
Rules: TREE F1-F6 (F2 Asia sentence form), dmw/lib/global_bullet.py.

0. Run `python3 -c "import sys; sys.path.insert(0,'dmw/lib'); import edition; print(edition.dates('{edition}','{market}')['asia'])"`: the Asian
   session to read. On a Sunday it is the last day Asia traded, not today; the session column then holds that date without "live".
1. With Claude in Chrome open reuters.com and find the Reuters Asia markets story updated for today's Asian
   session (the "Global markets wrapup" / Asia stocks story). Read its lede and the reason it gives.
   If reuters.com refuses the story, open the same Reuters story on whtc.com, then wincountry.com (TREE F2.2): it must carry a
   "(Reuters)" dateline of the session needed. No other site.
2. Read the Asia index values the F4 rule needs (Nikkei 225, Hang Seng, CSI 300, MSCI AC Asia Pacific swap rule)
   from Yahoo, as in dmw/extracts/2026-12-09/global-bullet-values.csv, and add those rows to this market date's
   global-bullet-values.csv (session = today, "live").
3. Add the Asia row to dmw/extracts/{market}/global-bullet-ledes.csv (same columns as 2026-12-09): source,
   url, read_at_pkt, reuters_lede (the Reuters sentence word for word, never a note), reason_clause (EN, words
   from that sentence only, in its order), reason_clause_ar. The reason must not repeat the US theme
   (Saad's 8 Dec mark): if the story gives no Asia-specific reason, use the clause the story gives for Asia only.
4. Check: python3 -c "import sys; sys.path.insert(0,'dmw/lib'); import global_bullet" then build and read the
   Asia sentence in {out}/index.html after the run rebuilds.
Save every read with dmw/readers/save_extract.py too (archive). One line at the end: the sentence's reason clause.
A page that will not open: try again each minute, 3 tries in all; still failing, skip that source and print
one line "ALERT <source> would not open, skipped" (TREE R3.3).
