DMW run, edition {edition}, market date {market}. Stage: company list (every Sunday run, TREE E1.4).
Repo: the current folder. You read Tadawul's company list; the run itself updates dmw/data/companies.csv after you finish.
Never edit companies.csv or companies_history.csv, and never type a name from memory.

1. In one new browser tab open these four pages one after the other, and on each run the exact text of
   dmw/readers/tadawul_js/company_list_1.js. Each must answer with a number of companies (Main about 273, Nomu about 123).
   https://www.saudiexchange.sa/wps/portal/saudiexchange/ourmarkets/main-market-watch/indices-performance?locale=en
   https://www.saudiexchange.sa/wps/portal/saudiexchange/ourmarkets/main-market-watch/indices-performance?locale=ar
   https://www.saudiexchange.sa/wps/portal/saudiexchange/ourmarkets/nomuc-market-watch/nomu-indices-performance?locale=en
   https://www.saudiexchange.sa/wps/portal/saudiexchange/ourmarkets/nomuc-market-watch/nomu-indices-performance?locale=ar
   "NOT LOADED": wait a minute, run it again; 3 tries in all.
2. On the same tab run the exact text of dmw/readers/tadawul_js/company_list_2.js, then read the page text (get_page_text).
   Write the JSON line, exactly as returned, to {work}/companies.json.
3. Run: python3 dmw/data/update_companies.py {market} check {work}/companies.json
   "NO CHANGE" or "CODES []": finished. "CODES [...]": open the last of the four pages again, run company_list_2.js with its
   first code line changed to `const WANT = [...];` (those codes), read the page text and write the JSON line over
   {work}/companies.json. A check value proves the copy: one wrong character is refused.
4. Close the tab. Finish with one line: how many companies were read and how many codes changed.
A page that refuses access or shows a robot check: stop there and say so. Do not try another way in.
