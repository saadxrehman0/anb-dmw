DMW run, edition {edition}, market date {market}. Stage: news every minute until {until} PKT (results day = {results}).
Results: on every check also look for results filings on Tadawul. Save each one found up to {until} as results-<code>.json; any result found by 10:15 makes it a results day (Saad, 10 Dec). A result filed after the end goes to the next edition.
Read dmw/news/WRITERS.md first. Loop until {until}:
1. Each minute: re-read the B2 source lists (Tadawul announcements first; for Argaam the feeds,
   as in news.md step 1a) and, on a results day, Tadawul results
   filings. Any new item: save the read, run dmw/news/sweep.py for this minute, then triage and write it in EN and
   AR at once (WRITERS.md), then the writing gate, python3 dmw/news/writing_gate.py {edition}, fixed until it prints
   "all pass" (TREE C9, mandatory), then python3 dmw/news/rank.py {edition} {market}.
2. Each minute also run python3 dmw/ops/dmw_run.py --edition {edition} --only inbox and read {work}/changes.txt.
   Each line of changes.txt not yet in dmw/news/{edition}/changes-done.txt is a change from Saad: make it (TREE G3:
   his wording wins; change only what he asks), then copy that line to changes-done.txt with " -- done HH:MM".
   Changes are made until {until}; later ones wait for his final check (Saad, 10 Dec 2026).
3. After any change or new item, run python3 dmw/ops/dmw_run.py --edition {edition} --only decks_now so the Desktop
   decks stay current.
Results day: save each results filing as results-<code>.json (dmw/news/results.py shape) and run
python3 dmw/news/results.py {edition} {market} "<now YYYY-MM-DD HH:MM>".
Stop at {until}. One line at the end: items added, changes made.
A page that will not open: try again each minute, 3 tries in all; still failing, skip that source and print
one line "ALERT <source> would not open, skipped" (TREE R3.3).
