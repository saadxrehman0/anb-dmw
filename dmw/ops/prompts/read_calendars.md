DMW run, edition {edition}, market date {market}. Stage: calendar buttons (Economic calendar, Event calendar; must end by {until} PKT).
Repo: the current folder. Rules: dmw/decision-tree/TREE.md (L) and dmw/data/SOURCES.csv.

Read each page yourself with Claude in Chrome, one page at a time, and save what you read with
dmw/readers/save_extract.py (values exactly as printed; --machine Mac). Never type a value into a CSV or deck.
Copy the JSON shape of dmw/audit/data/2026-12-10/calendar-extract.json (open it first).

Calendars (L): Tadawul issuer calendars Main + Nomu, Argaam, Investing.com economic calendar (US; and KSA option),
GASTAT statistical release calendar and the IMF advance release calendar for Saudi Arabia (TREE L3.2) ->
dmw/audit/data/{market}/calendar-extract.json. If that file exists, add only rows not already in it (bookmark: never
drop or rewrite a saved row).

A missing source gets a line in {work}/log.txt starting "MISSING". Do not report a site as blocked unless the same
tab still fails after one reload.
