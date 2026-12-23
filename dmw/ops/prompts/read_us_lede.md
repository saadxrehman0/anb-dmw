DMW run, edition {edition}, market date {market}. Stage: US/Asia Commentary button, US part (must end by {until} PKT).
Repo: the current folder. Rules: dmw/decision-tree/TREE.md (F1-F6) and dmw/data/SOURCES.csv.

1. Run `python3 -c "import sys; sys.path.insert(0,'dmw/lib'); import edition; print(edition.dates('{edition}','{market}')['us'])"`.
   If it prints None (Monday edition, or the US was shut: Asia only, TREE F1), print "US part skipped: no US session to report" and stop.
   Otherwise the date it prints is the US session to read, also when it is not yesterday (after a US holiday).
2. Do read.md step 2 exactly: the Reuters US close story on reuters.com for the US lede (if it does not open: the same Reuters story on whtc.com, then wincountry.com, TREE F2.2, with a "(Reuters)" dateline of the session; its headline only if none opens; never Gmail),
   plus US index values -> dmw/extracts/{market}/global-bullet-ledes.csv (part US) and global-bullet-values.csv,
   same columns as 2026-12-09. Keep rows already saved; replace only the US row.
   The reuters_lede column holds the Reuters sentence word for word, never a note; reason_clause uses words from that
   sentence only, in its order.
3. If a Reuters clause would have to be cut (quote limit), do not trim it: print
   "ALERT US lede clause cut, Saad must paste it" and leave the reason clause empty.
Save every read with dmw/readers/save_extract.py too (archive). One line at the end: the US lede you saved.
A page that will not open: try again each minute, 3 tries in all; still failing, print "ALERT <source> would not open, skipped".
