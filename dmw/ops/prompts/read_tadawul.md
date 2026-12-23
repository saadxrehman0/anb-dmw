DMW run, edition {edition}, market date {market}. Stage: read Tadawul (dashboard button "Tadawul Data", or the first part of the 7:15 read; must end by {until} PKT).
Repo: the current folder. Rules: dmw/decision-tree/TREE.md (A2, B4, E1, L, R3) and dmw/data/SOURCES.csv.

Fast read (Saad 13 Dec 2026): two JavaScript calls in Claude in Chrome read every Tadawul table at once, and
dmw/readers/tadawul_save.py writes the extracts in the 10 Dec file names and shapes. Do not read pages one at a
time and do not use get_page_text on the report pages. Claude in Chrome only (TREE R3): Tadawul opens
through Chrome's VPN, so the backup browser cannot read it.
Parts still to read: {left}. If this says "all", read all of them. If it names parts, read only those: set the first line of
2_pull.js to `const ONLY = ['<part>', ...];` in step 2.
If the site answers "Access Denied" or a robot check, stop at once: no second try, no other way in. The run tries again later.
Print one short progress line after each step below (it goes to the run log Saad watches).

1. Open a new Claude in Chrome tab at
   https://www.saudiexchange.sa/wps/portal/saudiexchange/ourmarkets/main-market-watch/marketsummary?locale=en
   Run the code of dmw/readers/tadawul_js/1_start.js with javascript_tool (paste the file's text exactly).
   It reads the TASI tile and opens the Indices Performance page on Energy (a "navigated" message is expected).
   Print: "1/4 TASI tile <value>".
2. On that tab (now Indices Performance), run dmw/readers/tadawul_js/2_pull.js the same way. It reads the
   Detailed Daily EN and AR, Nomu, Daily Financial Indicators, 22 sectors and the AR sector names, puts the
   result in the page and returns a short status (dates, counts, hash). Print: "2/4 read: <the status>".
3. get_page_text on that tab returns one JSON line. Write it, exactly as returned and nothing else, to
   {work}/tadawul-raw.json with the Write tool. Never change, round or retype a value: the next step checks
   the copy against the page's hash and refuses a copy that differs by one character (then copy it again).
4. Run: python3 dmw/readers/tadawul_save.py {market} {work}/tadawul-raw.json --log {work}/log.txt
   It prints one line per file saved, and "ALERT <page> shows <date>, not <market date>; skipped" or
   "ALERT <part> would not open, skipped" for a part it skipped (that slot stays TK; it also logs MISSING).
   Print its lines, then "4/4 saved".
   Retry a skipped part (TREE R3.3): wait one minute, set the first line of 2_pull.js to
   `const ONLY = ['<part>'];` in the text you paste (parts: dd_en, dd_ar, nomu, dfi, ip_en, ip_ar; for ms
   redo step 1), run steps 2 to 4 again on the same tab; 3 tries in all. Files already saved are kept.

Stop at {until} whatever is left. Do not build decks; the run does that.
Finish with one line: what was saved, what is missing, and the time steps 1-4 took.
