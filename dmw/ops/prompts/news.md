DMW run, edition {edition}, market date {market}. Stage: news check (last = {last}).
Rules: TREE B1-B5, C, D, H3, J and the writing procedure in dmw/news/WRITERS.md. Read WRITERS.md first.

1. Sweep: with Claude in Chrome read the B2 sources in order (Tadawul announcements, Argaam, Zawya, Arab News;
   never SPA, GASTAT or SAMA). Save each list read with dmw/readers/save_extract.py as
   dmw/audit/data/{market}/news-<source>.json (row shape in dmw/news/sweep.py). Zawya: take page_date and
   page_time from each article's article:published_time in the page source (UTC, e.g. 2026-12-11T05:25:39Z ->
   "2026-12-11", "05:25") and set tz "UTC" (TREE "Every time in this file is PKT"). Then run
   python3 dmw/news/sweep.py {edition} {market} "{now}" --window-start "{window_start}" (add --last if last = yes;
   --window-start is used only when no earlier last sweep is saved, TREE B1).
2. Triage, section, group and value for every new candidate, then write it in EN and AR, exactly as WRITERS.md says.
   Add new rows to items.csv in source page order, top first (D1.3 tiebreak when no time is shown).
   Leave out paid press releases (Argaam "Ads - PR", sponsored), reason 'paid press release' (TREE C1.16),
   tested first, even when the item is a name change, rating, sukuk or capital change.
   Items already in dmw/news/{edition}/items.csv are not rewritten unless their source changed.
3. python3 dmw/news/rank.py {edition} {market}   (D1, D2, H3 order and room; writes picks.csv)
4. Results filings (TREE I1): if any company filed results since the previous edition's last sweep, read each
   filing's own table and save it as dmw/audit/data/{market}/results-<code>.json (shape in dmw/news/results.py).
One line at the end: new items, how many written, how many left out.
A page that will not open: try again each minute, 3 tries in all; still failing, skip that source and print
one line "ALERT <source> would not open, skipped" (TREE R3.3).
