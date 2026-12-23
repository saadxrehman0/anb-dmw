DMW run, edition {edition}, market date {market}. Stage: read markets, all but Tadawul (7:15, after read_tadawul; must end by {until} PKT).
Repo: the current folder. Rules: dmw/decision-tree/TREE.md (A2, B4, E1, L, R3) and dmw/data/SOURCES.csv.

Read each page yourself with Claude in Chrome, one page at a time, and save what you read with
dmw/readers/save_extract.py (values exactly as printed; --machine Mac). Never type a value into a CSV or deck.
Save each extract under the SAME file name and JSON shape as the 10 Dec example in dmw/extracts/2026-12-10/
(and 2026-12-09/ for the global files). Open the example first and copy its shape.

1. Regional closes per SOURCES.csv (msx.om, bahrainbourse.com home page, Investing.com MASI; Lebanon BSX from Trading Economics when the Bloomberg file lacks it, see read_regional.md) ->
   sites-extract.json {"rows": {COL: {symbol, close, prev, date}}}. Yahoo rows are pulled by run.py --live; skip them.
   Urea, once a day: commodityscope.com/markets/urea-middle-east-fob, the row "CS Granular Urea — Middle East Non-US",
   code CS-W-UREA-ME-NONUS, weekly (NOT the large daily figure at the top of the page, which is another series). Then run
   python3 dmw/readers/commod_free.py {global_date} --urea VALUE DATE with the value and the date printed in that row (DATE as YYYY-MM-DD).
2. Global US session (SKIP on a Monday edition: Monday is Asia only, TREE F1 and every Monday final in the history DB;
   run `python3 -c "import sys; sys.path.insert(0,'dmw/lib'); import edition; print(edition.dates('{edition}','{market}')['us'])"`
   and skip this step when it prints None): the Reuters US close story on reuters.com (open it from reuters.com/markets/us/ in Claude in Chrome)
   for the US lede (if the story does not open: the same Reuters story on whtc.com, then wincountry.com, TREE F2.2, with a "(Reuters)" dateline of that session;
   only if none opens, its headline on reuters.com, word for word; no other site; never Gmail),
   plus US index values from Yahoo (^GSPC, ^IXIC, ^DJI: close and previous close of the US session) -> global-bullet-ledes.csv (part US) and global-bullet-values.csv, same columns as 2026-12-09.
   The reuters_lede column holds the Reuters sentence word for word, never a note; reason_clause uses words from that
   sentence only, in its order.
   Asia is NOT read now (9:30 stage).
3. Calendars (L): Tadawul issuer calendars Main + Nomu, Argaam, Investing.com economic calendar (US; and KSA option),
   GASTAT statistical release calendar and the IMF advance release calendar for Saudi Arabia (TREE L3.2) ->
   calendar-extract.json. Leave "event" or "economic" out when its sources were not read; an empty list means "read, nothing
   that day" and needs "sources_used" to name what was read. The run reads a missing calendar again at 8:00 and 9:00.

A missing part stays TK (leave its extract out) and gets a line in {work}/log.txt starting "MISSING".
Stop at {until} whatever is left. Do not build decks; the run does that.
Finish with one line: what was saved, what is missing.
A page that will not open: try again each minute, 3 tries in all; still failing, skip that source and print
one line "ALERT <source> would not open, skipped" (TREE R3.3).
