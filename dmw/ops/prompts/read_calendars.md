DMW run, edition {edition}, market date {market}. Stage: calendar buttons (Economic calendar, Event calendar; must end by {until} PKT).
Repo: the current folder. Rules: dmw/decision-tree/TREE.md (L) and dmw/data/SOURCES.csv.

Read each page yourself with Claude in Chrome, one page at a time, and save what you read with
dmw/readers/save_extract.py (values exactly as printed; --machine Mac). Never type a value into a CSV or deck.
Copy the JSON shape of dmw/extracts/2026-12-10/calendar-extract.json (open it first).

Calendars (L): Tadawul issuer calendars Main + Nomu, Argaam, Investing.com economic calendar (US; and KSA option),
GASTAT statistical release calendar and the IMF advance release calendar for Saudi Arabia (TREE L3.2) ->
dmw/extracts/{market}/calendar-extract.json. If that file exists, add only rows not already in it (bookmark: never
drop or rewrite a saved row). A later read is its own file (-2, -3); the build joins them all.
- Put "event" in the saved rows only once the event sources are read, and "economic" only once its sources are read.
  An empty list means "read, nothing that day". A calendar you could not read is left out, never saved as empty.
- Cross-check the day the event calendar shows, not only the edition day: if it moves to a later day (L1.2), open that
  day on Argaam's calendar too, and every general meeting's agenda (L2.2). An eligibility or distribution on one
  source only goes in, with that source named in the row's "source" and in "sources_used".
- Run `date` before you decide the time is short. Values as printed; the build drops the period and rounds (L4).

A missing source gets a line in {work}/log.txt starting "MISSING". Do not report a site as blocked unless the same
tab still fails after one reload.
