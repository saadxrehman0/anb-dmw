# readers: saving what was read

Claude reads each page in Chrome; these scripts are the only way a read is saved (TREE R3.5), so every
extract has the same form and nothing is typed by hand.

| File | Purpose |
|---|---|
| `save_extract.py` | Saves one page read as an extract file in `dmw/extracts/<market date>/` |
| `tadawul_js/1_start.js`, `2_pull.js` | Run inside the Tadawul page by Claude in Chrome: one call returns the day's tables |
| `tadawul_js/dividends.js` | Run inside Tadawul's announcements page: one call reads every dividend notice of the last 3 months |
| `tadawul_dividends_save.py` | Saves that read into the dividend register, dmw/data/dividends.csv (TREE L2.5) |
| `tadawul_save.py` | Saves that one-call Tadawul read in the usual extract files |
| `tadawul_js/company_list_1.js`, `company_list_2.js` | Run inside Tadawul's index pages on Sundays: every company's names and sector |
| `backup_browser.py` | Headless Edge or Firefox for when Claude in Chrome does not answer; never a way round a site that refuses us |
| `argaam_js/feeds.js` | Run inside Argaam's RSS page by Claude in Chrome: reads the two live news feeds |
| `argaam_save.py` | Saves that feeds read for the news check, with the times put right |
| `yahoo_pull.py` | Pulls the slide 3 rows Yahoo covers (no page read) and checks them |
| `fred_pull.py` | Pulls SOFR from FRED |
| `bloomberg_excel.py` | Reads the analyst's Bloomberg Excel into an extract; stops if its layout changed |
