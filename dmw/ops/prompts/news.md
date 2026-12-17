DMW run, edition {edition}, market date {market}. Stage: news check (last = {last}).
Rules: TREE B1-B5, C, D, H3, J and the writing procedure in dmw/news/WRITERS.md. Read WRITERS.md first.

1. Sweep: with Claude in Chrome read the B2 sources in order (Tadawul announcements, Argaam, Zawya, Arab News;
   never SPA, GASTAT or SAMA). Save each list read with dmw/readers/save_extract.py as
   dmw/extracts/{market}/news-<source>.json (row shape in dmw/news/sweep.py). Zawya: take page_date and
   page_time from each article's article:published_time in the page source (UTC, e.g. 2026-12-11T05:25:39Z ->
   "2026-12-11", "05:25") and set tz "UTC" (TREE "Every time in this file is PKT"). Then run
   python3 dmw/news/sweep.py {edition} {market} "{now}" --window-start "{window_start}" (add --last if last = yes;
   --window-start is used only when no earlier last sweep is saved, TREE B1).
   Argaam is read twice, and both reads are saved (TREE B2.2):
   a. The feeds: open https://www.argaam.com/en/rss, run dmw/readers/argaam_js/feeds.js with javascript_tool (paste the
      file's text exactly; set SINCE to the window start in Riyadh time, PKT minus 2 hours), read the page with
      get_page_text, write it exactly as returned to {work}/argaam-feeds.json, then run
      python3 dmw/readers/argaam_save.py {market} {work}/argaam-feeds.json. Print its ALERT lines. A refused copy: copy again.
   b. The page list, as before: the feeds hold only about 15 items each, so older ones drop off them. Open page 2 as well
      when page 1 does not reach back to the window start.
   Write an Argaam item from its full text: the feed's, or the opened article when the item is only on the page list.
2. Triage, section, group and value for every new candidate, then write it in EN and AR, exactly as WRITERS.md says.
   Add new rows to items.csv in source page order, top first (D1.3 tiebreak when no time is shown).
   Leave out paid press releases (Argaam "Ads - PR", sponsored), reason 'paid press release' (TREE C1.16),
   tested first, even when the item is a name change, rating, sukuk or capital change.
   Items already in dmw/news/{edition}/items.csv are not rewritten unless their source changed.
2b. Writing gate (TREE C9, mandatory): python3 dmw/news/writing_gate.py {edition}. Fix every failing item in items.csv as
   its "fix:" line says and run it again until it prints "all pass". Do not go to step 3 before it does.
3. python3 dmw/news/rank.py {edition} {market}   (D1, D2, H3 order and room; writes picks.csv)
4. Results filings (TREE I1): if any company filed results since the previous edition's last sweep, read each
   filing's own table and save it as dmw/extracts/{market}/results-<code>.json (shape in dmw/news/results.py).
One line at the end: new items, how many written, how many left out.
A page that will not open: try again each minute, 3 tries in all; still failing, skip that source and print
one line "ALERT <source> would not open, skipped" (TREE R3.3).
