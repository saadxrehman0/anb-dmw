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
- Investing.com (TREE L3.1, Saad 17 Dec 2026): save EVERY US release of the day, whatever its stars, as printed
  (name with its period, Prior, Cons). Do not choose rows by stars and do not drop any yourself: the build keeps the
  releases whose series is in the DMW calendar history and lists the rest as left out.
- Run `date` before you decide the time is short. Values as printed; the build drops the period and rounds (L4).

Tadawul dividend register (TREE L2.5; do this first, before the Argaam calendar):
1. Open https://www.saudiexchange.sa/wps/portal/saudiexchange/newsandreports/issuer-news/issuer-announcements?locale=en
   in a Claude in Chrome tab and wait until it lists announcements.
2. Run dmw/readers/tadawul_js/dividends.js with javascript_tool (paste the file's text exactly). It searches Tadawul's own
   announcements for dividends over the last 3 months and reads each one's table (dividend per share, eligibility and
   distribution dates) in one call, then puts the result in the page and returns a short status. Print that status.
3. get_page_text on that tab returns one JSON line. Write it, exactly as returned, to {work}/tadawul-dividends.json with
   the Write tool, then run python3 dmw/readers/tadawul_dividends_save.py {work}/tadawul-dividends.json --log {work}/log.txt
   and print its lines. A refused copy: copy again.
The build then checks every cash dividend row you save from Argaam only against that register by company code and date,
and names the Tadawul announcement in the row's source. So do not search Tadawul by hand for an Argaam-only dividend: save
it with source "Argaam ..." and the build confirms it. Only if the build prints "not in the Tadawul dividend register",
run steps 2-3 again with the first line set to `const PERIOD = '1 year';` (older notices), then build again.

A missing source gets a line in {work}/log.txt starting "MISSING". Do not report a site as blocked unless the same
tab still fails after one reload.
