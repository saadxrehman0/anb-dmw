# Lessons from the old dmw-run repo

Saved 9 Dec 2026, before Saad deleted saadxrehman0/dmw-run (main at d77a115; PR 26's branch was
the same commit). Knowledge only: no code was copied. Where this file and TREE.md differ,
TREE.md wins; this file records what the old run did and learned, not what the new run must do.

Also saved, because the rebuild cannot recreate them: dmw/lessons/old-files/ holds the CEO-approved
DMW Template v2 (EN and AR) and the old data/ files (Mapping.xlsx, TASI Mapping.xlsx, name
overrides, Arabic glossary, calendar wording, font widths, template spec, chart seed). Each
still has to pass review before the new run uses it.

Part 1 comes from scripts/, browser/ and tests/. Part 2 comes from rules/, docs/, orchestrator/,
templates/, data/ and tasks/.

---

# Part 1. Scripts: sources, PowerPoint, checks, failures


Repo /home/claude/dmw-run, main = d77a115. PR 26 branch (origin/claude/project-thread-sswqb4) points at the
same commit as main: `git diff --stat` is empty, so it adds nothing. Times below: PKT = UTC+5, AST (Riyadh) = UTC+3,
PKT = AST + 2 h. The edition runs Sun to Thu.

## 1. Source access

### saudiexchange.sa (Tadawul): general
- Behind Akamai. curl/requests get 403. Headless Chromium is turned away. It needs a Saudi route (Saad's home router VPN; an office server needs its own). What works: a visible browser window launched with `args=["--disable-blink-features=AutomationControlled", "--window-position=-2400,0"]`, so it sits off-screen. Minimised windows can be throttled, so put the window off-screen and don't minimise it. Env `DMW_BROWSER_SHOW=1` brings it back on screen. (tadawul_fetch.py: OFFSCREEN, Tadawul.__init__)
- Context: `locale="en-US", viewport 1280x900`; `goto(..., timeout=120000, wait_until="domcontentloaded")`, then `wait_for_timeout(5000)` (announcements) or 8000 to 9000 ms (other pages). Load check: `"saudiexchange.sa" in page.url`, plus a page-specific marker. (tadawul_fetch.py, cal_fetch.py: Browser.sx_tab)
- Pattern: open one real page, then call the site's own services with `fetch(..., {credentials:'include'})` from inside it (same origin). Return compact JSON only.
- Strip the bidi marks U+200E and U+200F from every cell: `.replace(/[\u200e\u200f]/g,'')`. (all DUMP/ROWS JS)

### Tadawul issuer announcements (tadawul_fetch.py)
- List page: `https://www.saudiexchange.sa/wps/portal/saudiexchange/newsandreports/issuer-news/issuer-announcements?locale=en`
- List service (portlet resource, POST, form-urlencoded) default URL:
  `p0/IZ7_5A602H80O0HTC060SG6UT81DI1=CZ6_5A602H80O0HTC060SG6UT81D26=NJgetAnnouncementListData=/`
  If the portal is rebuilt the IDs change. Recover the URL from the page function whose window key matches `/getAnnouncementList$/`: regex `url:\s*'([^']*NJgetAnnouncementListData[^']*)'` over its source. The page is ready when that window function exists.
- POST fields (note the site's misspelling `annoucmentType`): `annoucmentType=1_-1, symbol='', sectorDpId='', searchType='', fromDate='', toDate='', datePeriod='', productType='', advisorsList='', textSearch='', pageNumberDb=<n>, pageSize=50`.
- Response JSON: `totalCount`, `announcementList[]` with `PRESS_REL_ID` (id), `SYMBOL`, `TITLE` (company name), `SHORT_DESC` (headline), `newsDateStr` (format `%d/%m/%Y %H:%M:%S`, Riyadh time), `announcementUrl` (relative).
- Paging: newest first. Walk pages until a row is older than the window start, or its id is <= the last run's maxId. Dedupe by id, because a row can appear on two pages. Max 40 pages.
- Detail URL: `/wps/portal/saudiexchange/newsandreports/issuer-news/issuer-announcements/issuer-announcements-details/?anId={id}&anCat=1&cs={symbol}&locale={en|ar}`. `cs` (the symbol) is needed for the title.
- Detail parse: the main table is `table.stacktable` (else the first table), with "Element List / Explanation" rows as [label, value]. Skip the header rows `^element list$` and `^(ال)?بند$`. The title is the first h1/h2/h3 after the heading matching `/AnnouncementDetails.*Portlet/i`. Skip boilerplate headings (log in, forgot password, prices are delayed, previous announcements, add to watchlist, and the Arabic equivalents). Publish time: regex `\d{2}/\d{2}/\d{4} \d{2}:\d{2}:\d{2}`. Results filings carry extra tables: read figures cell by cell, never from run-together text. Fetch 6 details in parallel.
- Title-based kind tags (hint only): results, dividend, assembly, contract, fund, other (regexes in KINDS, EN and AR).

### Tadawul market data (tasi_fetch.py), still unproven
- Pages: `.../ourmarkets/main-market-watch/marketsummary?locale=en` and `.../ourmarkets/main-market-watch/indices-performance?locale=en`. It dumps every table cell by cell plus the body text, then regex-parses `TASI <level> <pts> <pct>%` (a level under 1000 is rejected), finds the gainers/losers tables by a heading containing "gainer"/"loser", and reads "Value Traded (SAR)".
- Written untested on 6 Dec 2026 (the cloud had no Saudi route). There is no market or session date field, the heading match is a guess, and there are no sectors. Known failure: empty gainers/losers and no market date on 8 Dec. Exit codes: 0 ok, 2 loaded but a figure was missing, 1 unreachable. A rebuild needs real selectors captured from a live page.
- No script reads the Tadawul Detailed Daily Report. It is only cited (build_dmw.py comment) as the reference for slide 3 company names, which are Tadawul trading names = Mapping "Short Name".

### Tadawul directory and ticker (browser/sx_names.js, run in a browser on any saudiexchange.sa page)
- `GET /tadawul.eportal.theme.helper/ThemeSearchUtilityServlet` returns the full directory: `symbol, market_type ('M' Main, 'S' Nomu), isin, tradingNameEn, companyNameEN, tradingNameAr, companyNameAR`.
- `GET /tadawul.eportal.theme.helper/TickerServlet` returns `stockData[].pk_rf_company`, the set of codes actually listed (it filters out delisted and suspended).
- Arabic normalisation before compare: `ی`->`ي`, `ک`->`ك`, a trailing `*` stripped, whitespace collapsed, lowercased.
- Sectors: on `ourmarkets/main-market-watch?locale=en` and `ourmarkets/nomuc-market-watch?locale=en`, DataTables group rows are `tr.dtrg-group` / `tr.dtrg-start`, and the sector name is that row's text.

### Tadawul issuer financial calendars (cal_fetch.py)
- Base `https://www.saudiexchange.sa/wps/portal/saudiexchange/newsandreports/issuer-financial-calendars/` + `""` (dividends), `general-assembly-meetings`, `corporate-actions`, + `?locale=en`. The table is `#issuerTable`.
- Filter by jQuery: `$('#drp_start').val(dd-mm-yyyy); $('#drp_end').val(...); $('#marketsList').val(M|S); $('#markethid').val(M|S); $('#marketsList').trigger('change')`, then CLICK the visible search/apply button. A bare change event did not refresh the table (4 Nov). Exclude ids matching `mobile|reset|searchButton`.
- DataTables hides other pages from the DOM. Read all rows with `$(t).DataTable().rows().nodes()`.
- The board switch silently fails sometimes (both boards returned Nomu rows on 4 Nov). Verify: Nomu codes start with 9. Retry once.
- Dividend range filters the ANNOUNCEMENT date, so go 183 days back to edition+1. Assemblies: after+1 to edition+14.
- Dividends cells: [symbol, name, announced ISO, eligibility ISO, method, distribution ISO, amount (may start with "^")].
- Assemblies: the header row (Symbol, Company Name, Type Of Assembly, Holding, Status, Date, Time, Site) does NOT match the cell order (symbol, name, type, date, time, site, status, 24 Nov). Find each field by its form, not its position.
- Corporate actions: [symbol, short name, recommended dd/mm/yyyy, type, eligibility dd/mm/yyyy, new capital, previous capital].
- Assembly agenda: fetch each `anId=` link. Regexes `capital after the (increase|reduction|decrease)` / `capital before the ...` with an optional million/billion unit. Buyback is a share count.

### Argaam (argaam_fetch.py, browser/argaam_news.js)
- Plain scripts get an empty 202 page. A Playwright browser works, and here headless worked (Argaam class default headless=True, unlike Tadawul).
- The home page `https://www.argaam.com/en` reloads itself every few minutes and kills in-page fetches ("Execution context was destroyed"). After loading home, park the tab on `https://www.argaam.com/en/rss/ho-main-news?sectionid=1524` (same origin, no scripts). Retry evaluate 3 times on that error.
- RSS: `/en/rss/ho-main-news?sectionid=1524` (main), `/en/rss/ho-company-disclosures?sectionid=244` (disclosures). Fields: item/link, title, pubDate (" GMT" suffix, unreliable), description (body HTML when > 50 chars).
- List pages: `/en/article/sectionarticles/sectionid/138/marketid/3/pageno/{n}/main-news-saudi` (about 50 items, 1.5 days per page) and `/en/article/sectionarticles/sectionid/244/marketid/3/pageno/1/disclosures`. Rows `div.article-tbl`, link `.title a[href*="articledetail/id/"]`, `.date` (dd/mm/yyyy), `.source`.
- Lock (paywall) detection on list rows: `r.classList.contains('locked-article') || r.querySelector('.lock, .fa-lock, [class*="lock"]')`. Chart (financial-report) rows: `.fr-chart-link, [class*="chart"]`. Skip both everywhere. RSS carries no icon, so flag feed items from the list pages. A feed item not seen on a list page is "unchecked".
- Article page: `/en/article/articledetail/id/{id}`. Headline `h1` ("Page Not Found" or 404 = missing). Body `div.ck-editor.article`. Publish time regex `\d{1,2}/\d{1,2}/\d{4} \d{1,2}:\d{2}:\d{2} [AP]M`, format `%m/%d/%Y %I:%M:%S %p`, Riyadh time. Page-level paywall: `.restricted-article, .subscription-package-article, .locked-article`. "Argaam Special" is only a byline, NOT a paywall (8 of 16 were free, 25 Nov).
- Article IDs rise with time and are shared with Arabic articles, so English IDs have gaps over 12. Use the max ID as the since-marker; feed times are unreliable. Publish time is NOT strictly monotonic in ID (1957258 sat among 29 Nov IDs but was dated 26/11). Keep items by their own page date.
- Throttling: after a few hundred quick fetches Argaam returns empty pages (h1 blank). Retry schedule: 0, 5 s, 20 s, fresh context, 5 s. A blank probe is never "before the window". Fetch 10 in parallel.
- Window by ID: binary search on IDs with a doubling widen step (400, 800...), then widen each edge in 50-ID steps until a step holds nothing in the window (the search alone lost 8 evening items). Dedupe on (headline, pub time): the same story appears under news and disclosures IDs. Reuse IDs already read in an earlier round (one round took 508 s re-reading).
- The ID sweep catches what feeds and lists miss: the Economic list and Arabic-only items (`/ar/article/articledetail/id/` tried for missing EN ids; Arabic layout unverified).

### Yahoo and other index quotes (index_quotes.py, stdlib HTTPS, no browser)
- Chain per index: Yahoo, then CNBC, then Google, then Eastmoney (CSI 300 only). UA = a Chrome 131 Windows string. Retry on 429/5xx with 2 s, 4 s sleeps. Verify the prior close against the next source (tolerance 0.05%). Max quote age 5 days.
- Yahoo: `https://{query1|query2}.finance.yahoo.com/v8/finance/chart/{sym}?interval=1d&range=1mo`. Uses `meta.regularMarketPrice`, `meta.regularMarketTime`, `meta.gmtoffset`, `timestamp[]`, `indicators.quote[0].close[]`. Prior close = the last non-null close dated before the quote's session date, NOT meta previousClose. 000300.SS sometimes returns one bar only: then use `meta.chartPreviousClose`, and only if at most one bar.
- Symbols: Dow `^DJI` / CNBC `.DJI` / Google `.DJI:INDEXDJX`; S&P `^GSPC` / `.SPX` / `.INX:INDEXSP`; Nasdaq `^IXIC` / `.IXIC` / `.IXIC:INDEXNASDAQ`; Nikkei `^N225` / `.N225` / `NI225:INDEXNIKKEI`; Hang Seng `^HSI` / `.HSI` / `HSI:INDEXHANGSENG`; CSI 300 `000300.SS` / none (CNBC has none) / `000300:SHA` / Eastmoney `1.000300`.
- CNBC: `https://quote.cnbc.com/quote-html-webservice/restQuote/symbolType/symbol?symbols={s}&requestMethod=itv&noform=1&partnerId=2&fund=1&exthrs=1&output=json` -> `FormattedQuoteResult.FormattedQuote[0]` `last, change, previous_day_closing, last_time, code`. Before the next US session previous_day_closing rolls to the last close, which reads as 0.0%. Use prev = last - change. `last_time` can be a bare date: stamp it 16:00 exchange time.
- Google: `https://www.google.com/finance/quote/{SYM:EXCH}?hl=en`. Data array in AF_initDataCallback: `[mid,[SYM,EXCH],name,1,null,[last,chg,pct..],null,prev_close,...,[epoch],tz,utc_offset]`. Match the symbol, because related quotes appear on the same page.
- Eastmoney: `https://push2.eastmoney.com/api/qt/stock/get?secid=1.000300&fields=f43,f59,f60,f86`. f43 = last, f60 = prior close, both scaled by 10^f59. f86 = epoch.
- MSCI Asia Pacific has no quote source. It comes from Reuters text.
- Moves math (global_calc.py): US pct = points_change / (close - points_change) * 100; Asia pct = (last / prev - 1) * 100. Half-up to 1 dp with Decimal.

### investing.com economic calendar (cal_fetch.py)
- Open `https://www.investing.com/economic-calendar/`, wait about 7 s, then POST in-page to `/economic-calendar/Service/getCalendarFilteredData` with headers `X-Requested-With: XMLHttpRequest`, `Content-Type: application/x-www-form-urlencoded`. Fields: `country[]=5` (US), `country[]=52` (KSA), `dateFrom`, `dateTo` (YYYY-MM-DD), `timeZone=77` (= PKT), `timeFilter=timeOnly`, `currentTab=custom`, `limit_from=0`. Response `{data: <html rows>, rows_num, bind_scroll_handler}`. A truthy bind_scroll_handler means more rows than one call holds.
- Row HTML: `data-event-datetime="YYYY/MM/DD HH:MM:SS"` (PKT because timeZone 77), `event_attr_ID="n"`, td classes `flagCur` (span title = country), `sentiment` (count of `grayFullBullishIcon` = stars), `event`, `act`, `fore`, `prev`. Revised prior is in the prev td's `title="Revised From X"`.
- Fallback: `#__NEXT_DATA__` -> `props.pageProps.state.economicCalendarStore.calendarEventsByDate` with `type=="event"`, `countryId`, `time` (Z), `currency`, `importance`, `event`, `suffix`, `period`, `actual`, `forecast`, `previous`, `revisedFrom`, `eventId`.
- Date rule: a US row takes its US Eastern date (DST coded by hand: 2nd Sunday of March to 1st Sunday of November, 02:00, with no tzdata needed). A KSA row (cur SAR or country contains "Saudi") takes its Riyadh date. Strip the period suffix "(Nov)", "(Q3)", "(2026)" from event names.

### Reuters via Gmail newsletters (newsletter_lede.py)
- Primary Global-lede source since 3 Dec: senders `tradingday@thomsonreuters.com` ("Trading Day") and `morningbid@thomsonreuters.com` ("Morning Bid"). Refuse any other sender.
- US lede = the first paragraph of 8 or more words matching `^(Wall Street|U\.S\. stocks|US stocks|Stocks on Wall Street|The S&P 500|The Dow|The Nasdaq|U\.S\. equities|Wall Street's)`. Asia = the first paragraph whose FIRST sentence matches `Asia|Asian|Nikkei|Hang Seng|Chinese stocks|China stocks|Japanese stocks|Japan's Nikkei|MSCI's broadest index of Asia`.
- Lift the text word for word. check_lede.py strips the dateline `^[A-Z][a-z]{2} \d{1,2} \(Reuters\) <hyphen, en or em dash>`.
- The scheduled Gmail read ran as `claude -p --model claude-opus-5-5 --permission-mode dontAsk --allowedTools mcp__claude_ai_Gmail` (run_edition.py).

### GASTAT / SAMA
- No fetcher exists. cal_fetch says they are "not covered": investing.com lacks them, and Argaam's calendar (earnings calls, listings, index events) was checked by hand.

## 2. PowerPoint facts
- Templates: `templates/DMW Template v2 - EN.pptx` and `- AR.pptx` (v2: EN 5.14 / AR 5.26, CEO approved 25 Nov 2026). Outputs: `ANB Daily Market Watch - EN.pptx` / `- AR.pptx` (+ .pdf). Inputs: data file `DMW - *.xlsx` found by its sheets (Face, PPT-ENG, PPT-AR; skip `DMW - Results.xlsx` and names containing "format"; newest wins); `DMW Graphs - EN.pptx` / `- AR.pptx`; `Technicals -ENG-*.pptx` / `Technicals -AR-*.pptx` with any spacing around the dashes, and since 3 Dec also `Daily Market Insights -ENG-*.pptx` / `Daily Market Insights-AR- *.pptx`; `Manual File-Calendar.xlsx`; `DMW - Results.xlsx`; skip `~$` lock files. (find_inputs.py, build_dmw.py)
- v2 shapes have fixed names: `s1.title, s1.cards, s1.index, s1.chart1, s1.chart2, s1.news, s2.flow, s3.tasi, s3.markets, s3.global, s3.chart1`. All are native tables. AR tables are exact left-right column mirrors: physical col = ncols - c - span. (build_dmw.py: Mirror)
- Slide 1 date: the master holds a `datetime2` field, which PowerPoint refreshes to the PC date on open/export. Replace the `a:fld` with a plain run (cell (1,3) of s1.title). EN `Monday, December 8, 2026` (no zero pad). AR `الأحد، ١٨ أكتوبر ٢٠٢٦` (Arabic comma, Arabic-Indic digits, house form since 15 Oct). AR calendar date `١٨- أكتوبر-٢٠٢٦`.
- Cards (s1.cards rows 2,3,4; TASI col 1, NOMU col 5): PPT-ENG C6 close, C8 DoD, F6 value traded (bn), E8 YTD; NOMU L6, L8, O6 (mn), N8. Close and DoD share one cell as two digit runs. EN `SAR 8.1 bn`; AR `8.1 مليار ريال` / `مليون ريال`.
- Index Performance: PPT-ENG row 8, C..T (18 values) -> s1.index row 5. PPT-AR row 7 cols `GHJKLMNOPQRTUVWXY` = the EN row reversed (I and S skipped). At most 6 characters ("446.2%") fit a cell.
- Slide 3 sources (cols, rows). EN: top_sec DEFGH 77-81, lag_sec KLMNO 77-81, top_co DEFGH 85-89, lag_co KLMNO 85-89, val_co DEFGH 93-97, vol_co KLMNO 93-97, intl DEFGH 109-118, reg JKLMN 109-118, comm DEFGH 122-133, rates JKLMN 122-125. AR (PPT-AR, label last): top_sec RSTUV 76-80, lag_sec JKLMN 76-80, top_co RSTUV 84-88, lag_co JKLMN 84-88, val_co RSTUV 92-96, vol_co JKLMN 92-96, intl RSTUV 102-111, reg JKLMN 102-111, comm JKLMN 115-126, rates RSTUV 115-118. s3.tasi block header rows 2/10/18/26, sides cols 0-4 and 6-10. Specs: sectors and markets [n1,pct,n1,pct]; companies [n1,pct,n1,n1]; commodities [n1,pct,pct,pct]; rates [n2,bps,bps,bps].
- Data-file sheet `TASI All Com` from row 3: A code, B symbol, W symbol, Y display name. It maps slide 3 display names to Tadawul codes and then to Mapping.xlsx.
- Charts come from the Graphs decks: cached EMF/PNG previews behind linked Excel OLE objects (slide 1: TASI Performance + Tadawul P/E & DY; slide 3: Sector YTD). Fit the image inside the frame with its aspect kept, centred across and top-aligned, so the frame never grows. Intrinsic EMF aspect comes from header rclFrame at offset 24. EMF text (EMR_EXTTEXTOUTW, record type 84) gives the staleness checks: the TASI chart's last month label `%b-%y` = session month; the P/E chart's last `Dec-yy` = previous year; sector values vs data rows 77-81. A SHA1 identical to the previous day's means the data team did not refresh. (dmw_common.py: ole_previews, emf_aspect, emf_text, chart_staleness)
- Graphs deck date check: its slide 1 text ending in a year must equal the report long date.
- Slides 4-5: copied from the Technicals deck onto a "blank" layout by deep-copying the spTree and re-linking every r:embed/r:link/r:id (images re-added as parts). AR fixes: dotted thousands `10.132.38` -> `10,132.38`, `التقرير.` gets a space, `هاتف: .800` loses the stray dot, `الإتصالات` -> `الاتصالات`. The AR slide 5 always lacks the navy header rule: add a line at off (365760, 658368), cx 7040880, w 15875 EMU, colour 002060. Rewrite the AR Technicals date to the house form if only punctuation differs. (dmw_common_ar.py)
- Slides 2-3: remove the navy rule under the logo header (it overlapped the band). (build_dmw.py: drop_header_rule)
- Fonts: EN news ArialNovaCond.ttf 9.5 pt. AR news and v2 tables anbApercu-Regular.otf 9.0 pt (anb Apercu carries the Arabic glyphs). Cards Segoe UI Bold (EN). The old AR deck forced complex-script `cs` typeface "Arial", because anb Apercu is missing on most PCs and PowerPoint garbles the Arabic. PowerPoint fakes Apercu Bold: +23/1000 em per glyph. Font search dirs include C:/Windows/Fonts, the user AppData fonts, ~/Library/Fonts, and `/Applications/Microsoft PowerPoint.app/Contents/Resources/DFonts`.
- Text measuring: HarfBuzz (uharfbuzz) shaping with kern+liga in the real font, rtl for AR. Cell room = width - marL - marR (default 91440) - 0.01 in. News height model (fitted on 16 CEO-final cells, within 0.5 pt): 11.0 pt per line + 4.0 pt between paragraphs, AR 0.5 pt less. Cells use exact 10.8 pt line spacing and 3.6 pt after. (news_text.py) For LibreOffice renders: Arial Nova Cond without kerning and with advances widened 0.25% matched PowerPoint line breaks on 43/43 boxes. (make_measure_font.py) font_widths.json holds widths and side bearings read from the team's PDFs (v1).
- Layout rules: nothing may end below 10.60 in (the page number starts at 10.66); section gap 0.10 in. Slide 1 news order: Global, TASI, Economic, then Corporate by rank while both decks fit. The rest of Corporate goes to the top of s2.flow; the calendars follow in the same table and move down. Overflow: use the short version of the LAST Economic item, then both; else exit 3. Slide 2: drop the lowest-ranked Corporate items, in EN and AR alike. EN and AR always carry the same items. (fill_commentary.py)
- Results days: the slide 1 Corporate band becomes "Results Announcements" (s1.news row 8). The overflow goes under "Results Announcements (cont.)" at the top of slide 2. The table is cloned from s2.flow's Economic Calendar rows (the master has no Results frame). Results cut-off is 10:30. (results_v2.py, place_results.py)
- v1 DoD box rule (EN 0.05 in from the close's last ink, top 1.67 in, no wrap) only applies to the v1 text-box cards.
- Arabic RTL: every Latin span inside Arabic text goes in its own run with `lang="en-US"`, the rest `ar-SA`. A single ar-SA run made PowerPoint show "(500S&P)", "(225NIKKEI)", "Q27.1". Regex `(?:\d+(?=[A-Za-z]))?[A-Za-z][A-Za-z0-9&.\-’ ]*` keeps leading digits with letters (1Q27). LibreOffice renders it fine either way, so test in PowerPoint. (news_text.py: LATIN, dmw_common_ar.py: set_ar_label)
- Writing a cell: keep the first run's rPr (or copy endParaRPr), delete the other runs and paragraphs, and strip `a:highlight` (the template's yellow placeholder). A txBody with zero `a:p` makes PowerPoint ask to repair the file. solidFill must sit before effectLst/latin/cs in rPr.
- PDF export: PowerPoint COM `Presentations.Open(path, -1, 0, 0)` (read-only, untitled no, no window), then `SaveAs(pdf, 32)` (ppSaveAsPDF). Quit only if no other presentations are open. (export_pdf.ps1) To measure real layout, open WITH a window (`Open(path,$true,$false,$true)`) so layout runs, and read `Table.Rows.Item(r).Height`/72 per row into ppt_layout.csv. (export_measure.ps1) Mac: AppleScript; PowerPoint is sandboxed, so copy the deck into Office's group container first to avoid a Grant File Access prompt.
- Number formats: Excel-style rounding, i.e. `Decimal(f"{x:.15g}")` then ROUND_HALF_UP (so -0.0055*100 is -0.55). Thousands separators. pct = x*100 to 1 dp + "%". bps: negative `(12) bps`. Colours: negative FF0000 (even -0.0%), positive 00B050 only if a non-zero digit shows, else scheme tx1. Calendar Prior/Estimate 1 dp half-up with the suffix kept (3.98M -> 4.0M). Blanks and "_" show as "-".
- Calendar file (Manual File-Calendar.xlsx): find the sheet by two "Date" headers in rows 1-6 (old: 'Calender' row 3; since 10 Oct: 'Sheet1' row 2). Columns by header. Usual: events EN B date, C company, D event; AR G event, H company, I date. Economic EN N date, O event, P prior, Q estimate; AR S estimate, T prior, U event, V date. Edit by raw XML, because openpyxl save drops its images and web extensions. AR date cells copy the previous file's type (number or Arabic-digit text). (build_cal.py, dmw_common.py: cal_columns)
- Client wording for standing economic rows: "US API Weekly Report on Crude Oil Inventories" (AR `تقرير معهد البترول الأمريكي (API) الأسبوعي عن مخزونات النفط الخام`); "US Crude Oil Inventories" -> "US EIA Crude Oil Inventories" (AR `مخزونات النفط الخام الأمريكية (EIA)`). The API row stands every Tuesday with no figures; crude rows carry Prior/Estimate "-".

## 3. Checks that encode business rules
- check_final.py (read-only, exit 1 on FLAG): EN/AR same paragraph count per section and the same numbers and tickers; calendars equal the calendar file (rows, dates, Prior/Estimate, EN wording); page bottom <= 10.60 (+0.005) on slides 1-2, from ppt_layout.csv when given; Results rows recomputed from DMW - Results.xlsx; Technicals EN/AR levels equal; no placeholder `\[[^\]]*(paste|لصق)[^\]]*\]`, no standalone `TK`, no bracketed note of 12+ characters, no leftover highlight on slides 1-3.
- check_house_format.py (exit 2): Global: sentence 1 opens "U.S. stocks", Asia opens "Asian stocks". Sunday edition = US + Asia "on Friday" with no "morning"; Monday = Asia only; Tue-Thu = US + Asia "... morning". Index line largest first. Allowed forms: followed3, followed3_tie (", each."), top_tie3, followed2, mixed3 ("while"), mixed2, mostly2 (US with one 0.0%), one. The list form "The A, B and C fell x%, y% and z%" is banned. Never 0.0% (Asia: swap in MSCI Asia Pacific). 1 dp. No "Japan's/China's/Hong Kong's". Ends with bare "(Reuters)" or "(Reuters, Bloomberg)" with no full stop. AR: `تلاه` for each "followed by", ends `(رويترز)`, no em-dash, no `مؤشرات A وB وC بنسبة x% وy% وz%` list. TASI: `^TASI (closed x% higher|fell x%|declined x%|closed x% lower|was flat) (pts points) to close at N.NN.`, a + on up-day points, a minus kept on down days; the sentence "Trading value increased/decreased by x% compared with/to the previous session."; exactly 3 `(TICKER AB)`; "Among the top gainers/decliners, ..."; "followed by ... which ... respectively"; largest first; tag "(Tadawul)"; AR tag `(تداول)`. Other items: tag in ("(Tadawul)", "(Argaam)", "(Zawya)", "(Arab News)", "(Reuters)", "(Reuters, Bloomberg)"); "%" never "percent"; lowercase mn/bn/tn (never million/Mn); currency code first ("SAR 301.2 mn", never $/riyals/SR); no em-dash; 1-3 sentences, a 4th only if needed, never 5.
- global_line.py: writes the index sentences word for word. EN verbs: US up rose/increased, US down declined/fell; Asia down fell/declined. AR names: داو جونز, ستاندرد آند بورز 500, ناسداك, نيكي 225, هانغ سنغ, CSI 300, إم إس سي آي آسيا والمحيط الهادئ. Two or more indices at 0.0% means write it by hand.
- check_lede.py: the Reuters clause may only drop words (drops of 4+ words are listed), swap to plain verbs, and use house words; any added word or new number is a FLAG.
- check_tickers.py: every `(XXX AB)` must be a "Bloomberg Ticker" in Mapping.xlsx, and the name before it must be that row's long or short EN name. Prove tickers from the file, never from memory or another deck.
- check_ar_text.py: Arabic may contain Latin only for tickers `TICKER (AB|US|LN|HK|JP|CH|GR|FP|NA|SW|IM|SM|KS|IN|SP|AU|CN|UH|DH|QD|KK|OM|BI|EY)` and the allowed list CSI 300, MSCI, S&P Global, PMI, ISM, API, EIA, ADP, JOLTS, FTSE Russell. Period labels go in Arabic (3Q26 -> `الربع الثالث 2026`, 1H -> `النصف الأول`, 9M -> `التسعة أشهر الأولى`). `يغلق عند` must be `ليغلق عند مستوى`; after `تلاه` two companies need `و` and the dual `سهما`. No double spaces or em-dashes.
- compare_ar.py: cell-by-cell diff vs the published deck, including +/- colour, treating tx1/000000/241F20/262626/404040 as default.
- news_text.numbers parity: drop period labels (Q3, 3Q, H1, 9M) before comparing; Arabic-Indic digits -> Latin; `ألف/آلاف` x1000; `دولارين/مليوني/ملياري` = 2; years compared separately.
- EMAIL MB (build_email_mb.py): heads "Markets Performance/News", "Major Economic/Sector News", "Major Corporate News", "Corporate Calendar". The calendar keeps every event except EGMs (`\bextraordinary\s+general\s+(meeting|assembly)\b|\bEGM\b`). Results sentence: recompute change, YoY % and variance and do not trust the table (rounding tolerance 0.15 or within the +/-0.05 input range). |var| <= 2% "was in line with", <= 5% "was broadly in line with", else "exceeded"/"fell short of"; then ", up x%"/"down x%" with no "by". Loss cases have their own wording. Flat = "reflecting no change". The tag is always "(Tadawul, Bloomberg)". Coverage paragraphs come from the DMU, matched by ticker, then by name.
- check_dmu.py: FAIL on em-dash, TK, a wrong cover date, an events line not `DD-Mon-YY: ...` with the date run bold, other than 2 commodity captions, or a chart not linked to today's data file. WARN when a caption is outside 6-15 words. DMU slides are found by title: GLOBAL MARKETS, COMMODITY MARKETS, SAUDI MARKET, RESULT ANNOUNCEMENTS, SUKUK, TASI TECHNICAL (6 to 8 slides).
- triage.py (rules from 88 published editions, first match wins). Exclude: TASI/Nomu market reports, estimated results, fund screens, foreign-only news, CEO/board changes, ALL dividend declarations, sukuk, lawsuits, capital changes/buybacks/restructuring, interviews, results-date notices. Include: foreign-ownership flows (opens Corporate), official macro data (PMI, GDP, inflation, GASTAT, budget, money supply, which goes to Economic rank 1), contracts/awards, M&A/stake, credit facilities (bottom filler), rebrands, insurance product approvals. Maybe: fines/zakat, rating actions, MoUs without a value.
- check_mapping.py: the RIC number must equal the code and be written `CODE.SE` (Armah moved 9590 -> 6022 but kept its old RIC). Flags duplicate codes and the same name with different codes across files. Blank RIC is fine for Nomu.

## 4. Known bugs and failure modes
- tasi_fetch.py was never validated live. It has no market-date field, gainers/losers depend on a guessed table heading (empty on 8 Dec), and there are no sector moves.
- No reader for the Tadawul Detailed Daily Report.
- `orchestrator/holidays.json` is EMPTY for 2026 and 2027 ("Fill from Tadawul's published holiday calendar"), so previous_edition() skips only Fri/Sat.
- Argaam: a range fetch died twice at ID 1957154 from throttling (30 Nov). A blank probe once moved the window 3 weeks early, giving 0 items (fixed). Non-monotonic IDs lose edge items unless widened. The Arabic article layout is unverified.
- Tadawul calendar: the board switch silently not taking; the assemblies header not matching the cell order; a bare change event not refreshing.
- CNBC prior-close roll-forward (fake 0.0%). Yahoo CSI 300 returning a single bar.
- investing.com: one service call can truncate (bind_scroll_handler).
- 6 Dec: a freehand Global line drifted to the banned list form, and "Nvidia led Wall Street..." went out instead of "U.S. stocks...". That is why lines are generated by script plus check_house_format.
- The v2 date field showed the PC date on replays and past midnight (fixed by replacing it with static text).
- Mapping.xlsx headers were renamed and reordered on 1 Nov: fixed column indexes loaded no names (email results fell back to short names). Always find columns by header with aliases (mapcols.py).
- Calendar columns moved C:E -> B:D on 28 Sep. The sheet was renamed and the header row moved on 10 Oct.
- Results table derived columns are stale and are not auto-updated by the team.
- Model pin: every headless session uses `claude-opus-5-5` ("no Fable", 2 Dec). preflight fails the run otherwise.
- Write guard: nothing the run makes is ever written on drive G: (the team folder), in any mode (6 Dec). This was enforced with a sitecustomize audit hook plus deny rules.

## 5. Data files
- `data/Mapping.xlsx`, sheet `mapping`, 397 companies. Headers: No, Code, Market Type (Main/Nomu), Long Name - English, Short Name - English (= Tadawul trading name, e.g. "ALBABTAIN FOOD"), Preferred Name, Long Name - Arabic, Short Name - Arabic, Sector Name - English, Sector Name - Arabic, Preferred Sector, Reuters (`9549.SE`), Bloomberg Ticker (`BABTAINF AB`), Bloomberg Name (`BABTAINF AB Equity`), ISIN, Saudi Exchange Last Check (date). Old header aliases: Long name English, Short Name English, Prefered Name, Long name arabic, Short name arabic, Sector - EN/AR, Prefered Sector, Bloomberg2 (= ticker), Bloomberg (= name), Saudi Exchange check, Market. Sheet `appendix`: Saudi Exchange sector -> Preferred sector.
- `data/TASI Mapping.xlsx`: Sectors (Sector Code e.g. `TENI:31`, EN name, label on the Market Summary heatmap, AR); Companies (417: Code, EN, Short Name, AR, Bloomberg, Reuters RIC, Status, Note, Arabic source, Market); Read me.
- Name choice (v2): use the long name if it fits the cell on one line in the deck font, else the short name. An overflow of the short name flags. `name_overrides.json` (EN long -> short, e.g. "Rabigh Refining & Petrochemical" -> "Petro Rabigh", "National Shipping of Saudi Arabia" -> "Bahri", "Saudi Pharma Ind & Medical App" -> "SPIMACO", "Arabian Agricultural & Industrial Invest." -> "ENTAJ"); `name_overrides_ar.json` (3 AR short names, e.g. `الدوائية`, `عزم`, `ميدغلف للتأمين`); `name_overrides_dmu.json` (the same list for the DMU).
- `data/cal_wording.json` key `economic`: 16 investing.com event names -> house {en, ar, nofig}, e.g. "S&P Global Services PMI" -> "US S&P Global Services PMI" / `الولايات المتحدة – مؤشر مديري المشتريات الخدمي لـ إس أند بي جلوبال`. Fallback: the previous calendar file's EN->AR pairs, else AR "TK" under review.
- `data/ar_glossary.json` (AR calendar/label fallback), `data/font_widths.json` (glyph widths and bearings: segoe, segoe_bold, calibri_bold, apercu, *_ink), `data/template_spec.json` (snap-to-spec frames from the templates), `data/chart_state.seed.json` (chart hashes for staleness).
- Calendar rules (cal_fetch.py): event days in (previous edition, edition], so Fri/Sat events roll into Sunday. If none, borrow the next day that has some (real dates kept). Dividend amount 2 dp half-up (0.3393 -> 0.34). Rows: distribution first, then eligibility, then EGMs. EN `Cash Dividend Distribution (SAR x/sh)` / `Eligibility for Cash Dividend (SAR x/sh)`; AR `صرف أرباح نقدية (ريال سعودي x/للسهم)` / `أحقية أرباح نقدية (ريال سعودي x/للسهم)`. EGM rows only for a capital hike/cut ("Extraordinary General Meeting (Capital Hike to SAR v mn|bn)") or a buyback ("... (Share Buyback of up to v mn shares)"); other assemblies are dropped. Economic: the highest star tier present on the day; if the edition date has none, the next day, skipping 1-star days with no figures. Prior = "revised from" if shown, else previous; Estimate = forecast.

---

# Part 2. Rules and docs: formats, templates, operations


Sources are repo-relative. "Saad, <date>" = the dated ruling as written in the file.

## 1. Fixed writing formats

### Global bullet (rules/global-tasi.md, tasks/task-05-global-writeup/SKILL.md, docs/rule-audit.md R33)
- Shape: one sentence of narrative lifted from the Reuters lede, then the index line. Tag `(Reuters)` or `(Reuters, Bloomberg)`. No full stop after the tag, EN or AR: `(Reuters)`, `(رويترز)` (settled 12 Oct 2026).
- Which sessions: Sunday = US Friday close + Asia Friday close; Monday = Asia only; Tue to Thu = prior US close + that morning's Asia.
- U.S. sentence opens "U.S. stocks" (HARD RULE, Saad 6 Dec 2026). Prefer the Reuters version whose lede starts "US stocks" (write "U.S."). Never rebuild a lede to force it; alert instead.
- Asia sentence opens "Asian stocks" and carries "morning": "Asian stocks slumped on Wednesday morning as...". Sunday: "Asian stocks ... on Friday", no "morning" (AR يوم الجمعة, not صباح الجمعة).
- Index line HARD RULE (Saad 6 Dec 2026), verbatim:
  - "The Nasdaq declined 2.4%, followed by the S&P 500 and Dow Jones, which fell 1.5% and 0.8%, respectively."
  - "The Nikkei 225 fell 2.7%, followed by the CSI 300 and Hang Seng, which declined 1.3% and 1.2%, respectively."
  - AR: "وانخفض مؤشر ناسداك بنسبة 2.4%، تلاه مؤشرا ستاندرد آند بورز 500 وداو جونز، اللذان تراجعا بنسبة 1.5% و0.8% على التوالي."
  - NEVER the list form "The Nasdaq, S&P 500 and Dow Jones fell 2.4%, 1.5% and 0.8%, respectively." (went out 6 Dec, fixed by hand).
- Mixed: group by direction, larger group first, then "while": "The Nasdaq and S&P 500 rose 1.1% and 0.4%, respectively, while the Dow Jones fell 0.1%." AR: "وارتفع مؤشرا ناسداك وستاندرد آند بورز 500 بنسبة 1.1% و0.4% على التوالي، فيما انخفض مؤشر داو جونز بنسبة 0.1%." Opener: "U.S. stocks closed mixed on Wednesday as..."; AR US أغلقت الأسهم الأمريكية على أداء متباين; Asia وتباين أداء الأسهم الآسيوية صباح + day.
- One US index rounds to 0.0% and the other two agree: "U.S. stocks closed mostly up on Tuesday, as ... The Dow Jones and S&P 500 rose 1.0% and 0.3%, respectively." AR: "أغلقت الأسهم الأمريكية على ارتفاع في معظمها يوم الثلاثاء، …" (mostly down: على انخفاض في معظمها). Client, 21 Oct 2026.
- Never print "0.0%". Asia: swap in MSCI Asia Pacific (figure from the article) or write "was flat".
- Ties: "followed by the Nikkei 225 and CSI 300, which declined 0.1%, each." AR لكل منهما after the %; or "ارتفع كل من مؤشري ستاندرد آند بورز 500 وناسداك بنسبة 0.5%".
- Plain verbs only: rose / increased / fell / declined. One decimal; 0.05% to 0.1% rounds to 0.1%.
- Index names: "Nikkei 225", "Hang Seng", "CSI 300", "MSCI Asia Pacific". Never "Japan's Nikkei". Exactly three Asia indices; MSCI Asia Pacific only as a swap, never a fourth.
- Fidelity: stick to the article's wording, add nothing, but keep cause/context clauses (incl. Saudi/Middle East geopolitics). Only trims: other asset classes out of a compound subject; figurative verb to plain verb. Reuters lets ANB use text "with minimal edits"; a breach is a legal issue (Saad 3 Dec 2026).
- Use the latest update of the Asia-session story (lede changes during the session; 19 Oct example: 05:38 vs 07:48 PKT).
- Figures come from live quotes, not the story (Saad 30 Nov 2026); quote wins if the story differs >0.2 pt. Round half-up from change / (price - change), not displayed 2dp. Check prior close vs daily series (Yahoo 1-day chart API once returned a two-day-old close). Closed market drops out.
- If no Reuters Asia story by 8:55/9:15: "Asian stocks rose / fell / were mixed on <day> morning" with no narrative clause.
- AR index names: داو جونز, ستاندرد آند بورز 500, ناسداك, نيكي 225, CSI 300 (Latin), MSCI آسيا والمحيط الهادئ, الاحتياطي الفيدرالي. Hang Seng AR not yet proofread. بنسبة before %; مؤشر per index, dual مؤشرا; followed by = تلاهما (dual) / يليه (single); morning = صباح + day (arabic-rules.md).

### TASI bullet (rules/global-tasi.md, rules/arabic-rules.md)
- Sources only saudiexchange.sa: Market summary (level, 1D, gainers/losers, sector heatmap), Indices Performance (Value Traded SAR), Historical Reports (previous session value traded). Today's row not posted by 6:00 PM Karachi.
- Up day, verbatim: "TASI closed 1.1% higher (112.9 points) to close at 10,505.84. Trading value decreased by 51.6% compared with the previous session. The Food & Beverages sector was the top gainer, rising 2.7%. Among the top gainers, Raydan Food Co. (RAYDAN AB) increased 10.0%, followed by … and … which closed higher by 7.7% and 6.7%, respectively. (Tadawul)"
- AR up: "ارتفع المؤشر العام بنسبة 1.1% (112.9 نقطة) ليغلق عند مستوى 10,505.84 نقطة. وانخفضت قيمة التداول بنسبة 51.6% مقارنة بالجلسة السابقة. وكان قطاع … الأكثر ارتفاعًا، مسجلًا مكاسب بنسبة 2.7%. ومن بين الأسهم الأكثر ارتفاعًا، صعد سهم … بنسبة 10.0%، تلاه سهما … و…، اللذان ارتفعا بنسبة 7.7% و6.7% على التوالي. (تداول)"
- Down day, verbatim: "TASI fell 0.7% (-76.8 points) to close at 10,283.96. Trading value increased by 29.8% compared to the previous session. The Media and Entertainment sector was the top laggard, declining 2.1%. Among the top decliners, … declined 4.8%, followed by … and …, which fell 4.7% and 4.3%, respectively. (Tadawul)"
- AR down: "انخفض المؤشر العام بنسبة 0.7% (-76.8 نقطة) ليغلق عند مستوى 10,283.96 نقطة. وارتفعت قيمة التداولات بنسبة 29.8% مقارنة بالجلسة السابقة. وكان قطاع … الأكثر تراجعاً بانخفاض 2.1%. ومن بين الأسهم الأكثر تراجعاً، انخفض سهم … بنسبة 4.8%، تلاه سهما … و… بانخفاض 4.7% و4.3% على التوالي. (تداول)"
- No "+" on points in an up day; down day keeps the minus. TASI in AR is المؤشر العام, never مؤشر تاسي.
- Exactly three Main Market companies: up = advancers, down = decliners, flat = advancers. Company % rounds half-up from the exchange's displayed 2dp (8.05 -> 8.1).
- Sector: top mover of the 22 true sectors (exclude TASI50, Large/Mid/Small Cap, IPO, MSCI Tadawul 30). Ties = both named, "sectors"; AR قطاعا ... بانخفاض X% لكل منهما. Household & Personal Products is an "Index".
- "each" trails the %: "surged 9.9% each, followed by…"; "declining 2.1%, each." Vary verbs (four "rose" was flagged).
- Sector map, code -> EN -> AR (exchange spellings, used everywhere): TENI Energy الطاقة; TMTI Materials المواد الأساسية; TCGI Capital Goods السلع الرأسمالية; TCPI Commercial & Professional Svc الخدمات التجارية والمهنية; TTNI Transportation النقل; TDAI Consumer Durables & Apparel السلع طويلة الاجل; TCSI Consumer Services الخدمات الإستهلاكية; TMDI Media and Entertainment الإعلام والترفيه; TRLI Consumer Discretionary Distribution & Retail تجزئة وتوزيع السلع الكمالية; TFSI Consumer Staples Distribution & Retail تجزئة وتوزيع السلع الاستهلاكية; TFBI Food & Beverages إنتاج الأغذية; THPI Household & Personal Products (Index) المنتجات المنزلية و الشخصية (with the space); THEI Health Care Equipment & Svc الرعاية الصحية; TPBI Pharma, Biotech & Life Science الادوية; TBNI Banks البنوك; TDFI Financial Services الخدمات المالية; TISI Insurance التأمين; TSSI Software & Services التطبيقات وخدمات التقنية; TTSI Telecommunication Services الإتصالات; TUTI Utilities المرافق العامة; TRTI REITs الصناديق العقارية المتداولة; TRMI Real Estate Mgmt & Dev't إدارة وتطوير العقارات.
- Never take AR sector names from `DMW - Results.xlsx` (its Sector-AR column is misaligned: 204 pairings for 22 sectors).

### Number and house style (rules/core-style.md)
- Currency code first, space, lowercase magnitude: `SAR 301.2 mn`, `USD 8.0 bn`, `EUR 135.3 mn`. Trillion `tn`. Never `$`, "riyals", "SR", `SAR 14.7mn`. (DMU agency items keep `$`.)
- One decimal on every figure, half-up from the exact value (never re-round a rounded figure: SAR 190,049,153 -> 190.0 mn, not 190.1). `USD 1 bn` -> `USD 1.0 bn`; `6%` -> `6.0%`; SAR 1,152.5 mn -> SAR 1.2 bn. Never add precision the source lacks.
- Whole-number targets/counts stay whole: `80% of properties registered by 2028`, `2 mn property records`.
- Carve-out: weekly ownership/market-share % take two decimals ("from 11.27% to 11.30%"); buy/sell shares in same bullet one decimal. Verbatim example: "Non-institutional foreign investors increased their ownership in Tadawul-listed equities, excluding Saudi Aramco (ARAMCO AB), from 11.27% to 11.30%, or SAR 353.1 bn, in the week ended Aug. 13. (Argaam)"
- When 1dp collapses a move (12.82 vs 12.81), do not print the same figure twice; flag.
- `%` never "percent". Past tense. American spelling. `pre-Zakat` (capital Z). `Brent` and `WTI` only.
- Quarters `3Q26`, halves `1H26`, ranges `3Q26 to 3Q29`. Dates `Aug. 27`, `Sept. 30, 2026`.
- Source tags exactly: `(Tadawul)` `(Argaam)` `(Zawya)` `(Arab News)` `(Reuters)` `(Reuters, Bloomberg)`, after the closing period. Source URL on its own line under each bullet (review doc only); second source labelled `Corroborating:` or `Conflicting figure:`.
- 1 to 3 sentences, 4th only if needed, never 5 (Sep/Oct decks: 83% of 358 items had 1 to 3). Stay in source words; delete whole sentences to shorten; never merge sentences or filings. One "X said" per bullet.
- Corporate contract template (news-selection.md): "Al Moammar Information Systems Co. (MIS AB) has received two purchase orders from the Ministry of Municipalities and Housing, with a total value of SAR 301.2 mn (including VAT). The contract duration is 3 years, with financial impact expected to start from 3Q26 to 3Q29. (Tadawul)". Fallback sentence 3: "There is no material immediate financial impact at this stage." VAT form `including VAT` / `excluding VAT`, one per edition. Keep conditionality words (subject to, non-binding, contingent upon...).
- Undisclosed value: "... at a value exceeding 30% of its total revenues for 2025 (VAT inclusive). MIS reported revenue of approximately SAR 1.3 bn for 2025, with 30% amounting to around SAR 381.7 mn. (Argaam)". Insurers use GWP.
- Red line: nothing critical of Saudi Arabia, its government, leadership or policies, in any output (team, 29 Oct 2026). Straight reporting of attacks is fine; drop unconfirmed damage claims and analyst blame of Saudi policy.

### Tickers (rules/core-style.md)
- Form `Long Name English (TICKER AB)` on first mention in each bullet, short name after. Nothing else in brackets. Debt-only issuer: TASI code alone, `Bidaya Finance Co. (5025)`. Unlisted = no ticker. Listed bank inside a product name takes no ticker ("Riyad Bank Saudi Arabia PMI").
- Source: Mapping.xlsx col "Bloomberg Ticker" keyed on code. Never infer: ALRAJHI is RJHI, ANB is ARNB, SENAAT is ZIIC, TASNEE is NIC, SECO AB = Saudi Energy Co. (formerly Saudi Electricity), Al-Jouf Agricultural (6070) is JADCO AB not ALJOUF AB. Blank cell: try TASI Mapping, then Bloomberg; else omit (no TK) and flag.
- Foreign: primary listing `CODE EXCH`: `Citigroup (C US)`, `JPMorgan Chase (JPM US)`, `HSBC (HSBA LN)`, `MUFG (8306 JP)`; Chinese banks use H-share `Bank of China (3988 HK)`, `ICBC (1398 HK)`. AR keeps the same Latin ticker after the Arabic name.
- Entity traps: Red Sea Global (unlisted) vs Red Sea International (REDSEA AB); Naseej for Technology (NASEEJTE AB) vs Naseej International Trading (NASEEJ AB); Al-Rashid Trading & Contracting (unlisted) vs Al Rashid Industrial. "...Ltd." often = subsidiary.
- Settled: 4014 = "Scientific and Medical Equipment House Co." (with "and"). Unsettled pairs (pick one per edition): Saudi Ceramic/Ceramics Co.; Arabian Centers/Centres Co.; Al Moammar/Al-Moammar Information Systems Co.; Axelerated Solutions ... naming; Middle East Pharmaceutical Industries Co(.)
- Watani Iron Steel moved from Nomu (9513, WATANI AB) to TASI as 1325 on 6 Oct 2026 (two files give different codes; reconfirm).

### Arabic rules (rules/arabic-rules.md)
- MSA, mirrors the English sentence for sentence. Translator proofreads, does not retranslate: drafted Arabic ships. Claude owns AR quality, never ask Saad to review AR (R28); S5 does a blind back-translation check.
- AR source tags, no full stop: `(أرقام)` `(تداول)` `(زاوية)` `(رويترز)` `(عرب نيوز)` `(بلومبرغ)` `(رويترز، بلومبرغ)`. Bloomberg house form بلومبرغ.
- No Latin names in AR text; foreign names transliterated, شركة prefix, legal suffixes dropped (`Yara International Ltd.` -> `يارا الدولية`). Only Latin allowed: the Bloomberg ticker after first mention (`الشركة العربية للأنابيب (APCO AB)`) and acronyms CSI 300, MSCI, PMI, S&P Global, ISM, API, EIA, ADP, JOLTS, FTSE Russell (plus TK and credit ratings per check_ar_text).
- Listed names: exchange-official Arabic, no diacritics (ملان not مُلان), no brand suffix (`الشركة السعودية للصناعات الأساسية`, not `... (سابك)`). The Saudi Exchange beats every file.
- 7205 Dar Albalad: exchange uses Persian kaf; normalize to `شركة دار البلد لحلول الأعمال`. Slide 3 data file Arabic carries Persian ک ی, "الإتصالات", "ارامكو", detached "و الشخصية": corrected on build.
- Period labels written out in Arabic, never Latin (25 Oct 2026; `Q27.1` RTL flip bug): 3Q26 = الربع الثالث 2026; 1H27 = النصف الأول 2027; 9M26 = التسعة أشهر الأولى 2026; 3Q26 to 3Q29 = من الربع الثالث 2026 إلى الربع الثالث 2029. No من عام, no م. Results footnote form: EN `*For 2Q27`, AR `* للربع الثاني من عام 2027` (place_results writes it).
- Numerals: Western digits with Arabic % in bullets (بنسبة 1.1%). Calendar file AR dates are Arabic-Indic text `١٣ أكتوبر ٢٠٢٦` (Gregorian month names, e.g. أكتوبر). Keep 1dp in AR (reject proofreader 800.0 -> 800).
- Values: `3.4 مليار ريال` (TASI bn) / `19.0 مليون ريال` (NOMU mn) on cards; magnitudes spelled مليون / مليار / تريليون.
- Proofreader edits that break house rules are not adopted; list them.
- Unlisted name close to a listed one: transliterate (ريد سي جلوبال) and flag.

### Calendar wording (rules/calendar.md, data/cal_wording.json, rules/deck-house-rules.md)
- EN events: `Cash Dividend Distribution (SAR 0.50/sh)`, `Eligibility for Cash Dividend (SAR 4.00/sh)`, `Eligibility for Bonus Shares (1:5)`, `Extraordinary General Meeting (Capital Hike to SAR 15.00 bn)`, `Extraordinary General Meeting (Capital Reduction to SAR 76.52 mn)`, bare `Earnings call`. Capital figures two decimals; per-share two decimals.
- AR events (fixed forms): `صرف أرباح نقدية (ريال سعودي 0.50/للسهم)`, `أحقية أرباح نقدية (ريال سعودي 4.00/للسهم)`, `أحقية أسهم المنحة (1:5)`, `جمعية عمومية غير عادية (زيادة رأس المال إلى 15.00 مليار ريال سعودي)`, `جمعية عمومية غير عادية (تخفيض رأس المال إلى 76.52 مليون ريال سعودي)`. Always ريال سعودي. Never توزيع / استحقاق / الأحقية في توزيع forms.
- EN economic: country prefix, drop trailing month (`US ISM Manufacturing PMI`, `KSA SAMA Monthly Report`, `OPEC Meeting`). AR: country first + en dash: `الولايات المتحدة – مبيعات المنازل القائمة`, `السعودية – النشرة الإحصائية الشهرية لساما`.
- Client-mandated: `US API Weekly Report on Crude Oil Inventories` (Tuesday, even if investing.com shows Wednesday or a US Monday holiday shifts it). EIA: deck-house-rules says `US EIA Crude Oil Inventories` / `مخزونات النفط الخام الأمريكية (EIA)` (Muryum via Saad 25 Nov), while calendar.md and cal_wording.json say `US Weekly EIA Report on Crude Oil Inventories` / `الولايات المتحدة – مخزونات النفط الخام الصادرة عن إدارة معلومات الطاقة (EIA) (أسبوعي)`. CONFLICT in repo: newest (25 Nov) is the short form; confirm. Crude rows carry no figures (`_` in file, `-` in deck) and are never cut for room.
- `KSA Real Estate Price Index` / `السعودية – الرقم القياسي لأسعار العقارات` top of block when GASTAT releases (Argaam-only KSA releases go on top).
- Prior/estimate 1dp half-up incl. K/M/B text (`3.98M` -> `4.0M`, `0.095M` -> `0.1M`); blanks `-`; EN dates `15-Sep-26`.
- Release date disputes: Bloomberg wins. US rows dated by US Eastern day (Claude default, not ruled).
- Inclusion: dividends eligibility+distribution, bonus eligibility, EGMs only with corporate-action agenda, rights issues, listing/index events, earnings calls; Nomu too. Empty-day rule: pull next day with items; skip borrowed 1-star no-figure days.
- 16 US economic wordings EN/AR are in data/cal_wording.json (copy that file's map verbatim).

### Deck house rules (rules/deck-house-rules.md, docs/v2-pipeline.md)
- Closes 1dp with commas; rates 2dp; headline closes 2dp; percent 1dp; half-up. Negative red `FF0000` keeps sign even at `-0.0%`; positive green `00B050`; `0.0%` default colour. bps integer, negatives `(13) bps` red.
- Headline DoD sits 0.05 in from the close ink-to-ink, top 1.67 in (Saad 5 Nov 2026). AR measure with anb Apercu + fake bold ~0.023 em.
- Card values: EN `SAR 3.4 bn` / `SAR 19.0 mn`; AR `3.4 مليار ريال` / `19.0 مليون ريال`.
- Calendar title bar and column-label row bold; commentary paragraphs justified (AR with rtl).
- Slide 1 order: Markets (Global, TASI), Economic (max 2, deck runs exactly 2), Corporate while it fits (no 1-item cap, Saad 30 Nov). Nothing below 10.60 in (page band from 10.66). Slide 2: Corporate continued, Event calendar, Economic calendar, top-down; spare space at bottom. Gaps: slide 1 0.10 in; slide 2 calendars 0.20 in.
- Overflow: slide 1 uses the short Economic text first; slide 2 drops lowest-ranked Corporate from both decks; EN and AR break at the same item.
- Results days: Results table replaces slide 1 Corporate; continues on slide 2 under same header; EN/AR split at same row. Row order: ANB-covered first by net profit desc, then uncovered by net profit desc (losses last), different-period rows last starred with footnote. Results only in the table, not as news sentences. Results source line `Source: Tadawul, Bloomberg`. Loss rows keep sign. Consensus "-" when none.
- Slide 3 names: Mapping long name if it fits one line, else short name/override; never reflow.
- AR slide 5 needs a navy rule under title (0.40, 0.72, 7.70 wide, 1.25 pt, `002060`); AR Technicals arrive without it.
- Technicals missing: drop slides 4-5, never leave old ones. Renamed Technicals ("Daily Market Insights -ENG-") accepted (3 Dec).
- Slide 3 carry-over (non-zero DoD at unchanged level, usually a foreign holiday): FLAG, do not change.
- Every CONFLICT between sources goes to Saad; never pick one silently.

### Deck safety (rules/deck-safety.md, rules/config.md)
- STANDING RULE (Saad 6 Dec 2026): nothing ever written to the team G: day folder in any mode. Read only. Outputs to run folder + Desktop only.
- Historical lessons if writing shared files: PowerPoint silently overwrites a file written while open; Drive does not always sync `~$` lock files; commits "succeeded" but were reverted by an open copy (20 Oct Results lost Mobily and Yamama rows; 5 Nov mtime new, content old). Verify by sha256/content, never mtime/size. Patch team-edited decks, never rebuild.

### EMAIL MB (rules/email-mb.md)
- Sections: Markets Performance/News; Major Economic/Sector News; Major Corporate News (results sentences first); Corporate Calendar (every event row from the final EN deck except EGMs).
- Results sentence: `<Full name> (<TICKER AB>) posted a net profit|loss of SAR X mn for <period>, <change clause>.  <consensus clause> (Tadawul, Bloomberg)` (two spaces before consensus; tag always).
- Change clauses: profit->profit "reflecting an increase / a decline of SAR X mn (Y%) from the net profit of SAR Z mn in the same period last year." (decline % carries minus: (-9.1%)); loss->loss "reflecting an increase in loss / a decrease in loss of SAR X mn from the net loss of SAR Z mn ..." (no %); loss->profit "reflecting a swing to profit of SAR X mn from the net loss of SAR Z mn ..."; profit->loss "reflecting a decrease of SAR X mn from the net profit of SAR Z mn ..."; equal: "reflecting no change from the net profit of SAR Z mn in the same period last year." Always the full clause.
- Consensus: variance = actual / consensus - 1. <=2%: "The result was in line with the consensus net profit of SAR X mn, up/down Y%." (no "by"); >2% to 5%: "broadly in line with"; >5%: "exceeded / fell short of". Loss vs loss: "The loss came in line with / came broadly in line with / came lower than / came higher than the consensus net loss of SAR X mn." Profit vs loss consensus: "The result exceeded the consensus net loss of SAR X mn."; loss vs profit: "The result fell short of the consensus net profit of SAR X mn." Consensus losses written positive.
- Coverage names: DMU analyst paragraph replaces the change clause, tag `(Tadawul, Bloomberg, anbc research)`.
- Recompute change/variance; flag gaps >0.15 vs the table. Period from the table header unless starred row (`*For 1Q27`, `**For FY26`). Estimated results never appear.
- When Saad edits the email: diff, fix the generator until it reproduces his version exactly.

## 2. Templates and layout facts
- templates/DMW Template v2 - EN.pptx (v2 EN 5.14) and - AR.pptx (v2 AR 5.26), CEO-approved 25 Nov 2026 (docs/v2-pipeline.md). 3 slides each, 8.5 x 11 in portrait. All native tables with fixed shape names: slide 1 `s1.header, s1.title, s1.cards (6x7), s1.index (6x18), s1.charts, s1.news (11x1), s1.page, s1.chart1, s1.chart2` (AR also `s1.title.icon`); slide 2 `s2.header, s2.flow (17x5: Corporate cont., Event Calendar Date/Company/Event, Source line, Economic Calendar Date/Event/Prior/Estimate), s2.page`; slide 3 `s3.header, s3.tasi (35x11: Top Performers Sectors and Companies), s3.markets (International Markets), s3.global (Commodity Prices: WTI, Brent, US Natural Gas, Gold, Silver, Naphtha, Ethylene, Urea, Sugar...), s3.notes ("† Source: Bloomberg. *Forward P/E..."), s3.page, s3.chart1`. Content frame left 0.40 in, width 7.70 in; slide 3 columns 0.40 and 4.40, 3.70 wide. Technicals appended as slides 4-5 at build.
- Headers seen in v2: "DAILY REPORT | SAUDI ARABIA", "Daily Market Watch", "Index Performance" (TASI and Nomu: Last Close, Value Traded (SAR bn), DoD/MTD/YTD, 3M/6M/1Y/3Y/5Y), "TASI Performance", "Historical Tadawul P/E & DY", "Markets Performance & News", "Major Economic/Sector News", "Major Corporate News".
- Fonts: EN tables Segoe UI (495 runs), news Arial Nova Cond 9.5 pt; AR all anb Apercu 9 pt (Apercu Arabic for AR glyphs). Fonts are licensed, not shipped (WORK/DMW Tools/fonts: ArialNovaCond.ttf, ArialNovaCond-Bold.ttf, anbApercu-Regular.otf, ApercuArabic-Regular-Pro.otf).
- Height model (news_text.py): 11.0 pt per line + 4.0 pt between paragraphs (AR 0.5 pt less), HarfBuzz on the plain Arial Nova Cond, kerning on; matched PowerPoint on 20 of 20 slide bottoms. LibreOffice needed a measuring copy (kerning off, +0.25% width; 43/43 boxes).
- EN date is plain text (master date field shows the PC's date).
- templates/v1/DMW Template - EN/AR.pptx: old 5-slide text-box decks (think-cell, slides 4-5 Technicals: TASI Technical View, Stock of the Day, disclaimer). Superseded.
- Final file names: `ANB Daily Market Watch - EN.pptx` / `- AR.pptx` + PDFs; `Daily Market Update - YYYYMMDD.pptx`; `EMAIL MB YYYYMMDD.docx`; `Manual File-Calendar.xlsx`; inputs `Technicals -ENG-YYYYMMDD.pptx` / `Technicals -AR- YYYYMMDD.pptx` (spacing varies), `DMW Graphs - EN/AR.pptx`, `DMW - Results.xlsx`. Data file found by sheets `Face`, `PPT-ENG`, `PPT-AR` (renamed DMW - Data / DMW - Main).
- Chart frames: EN slide 1 charts 3.68 x 2.341 in; AR 3.58/3.60 x 2.30; slide 3 sector chart 3.705 x 2.3 (data team image ~1.29:1 stretches ~20%, open item).

## 3. Operational lessons
### Stage timings (docs/replay-20261124.md, docs/replay-overnight-20261126.md)
- 24 Nov pilot: S0 46s, S1 13m50s, S2 1m31s, S3 4m15s, S4 6m56s (5 min Argaam ID walk), S5 3m45s, S6 13m44s. Critical path S1+S3+S5 21m50s.
- Overnight replays: S1 10.5 to 20 min, S4 7.5 to 14 min (both dominated by the Argaam ID walk); S2 1 to 2.5 min; S3 ~1 min; S5 2.5 to 3 min; S6 6 to 8 min. Argaam window with --reuse 308 s vs 356 to 540 s.
- Coverage: Argaam English alone found 4 of 13 published items; Tadawul filings are the backbone. After Tadawul fetcher: Corporate 12 of 16 on 18/23 Nov; overall 16 of 27 Corporate, 6 of 8 Economic, 33 of 38 Results rows.
- Tadawul filing time data (23 trading days, 26 Oct to 25 Nov 2026): 0 filings 9:00 to 10:00 PKT; pre-open batch lands 10:00 PKT (8:00 Riyadh); 4.7/day 10:00 to 10:05, 1.9 10:05 to 10:10, 3.9 10:10 to 10:30. Five of 11 published Corporate items (24 Nov) were filed 10:00 to 10:11. Saudi Azm acquisition filed 10:11:03, 63 s after the last round (hence S5 "last look").
- Schedule churn on S4 rounds: 9:00/9:30/10:05 -> 10:05 -> 10:10 -> 10:03/10:10 -> final in stages.json: S4 10:05 and 10:15, S5 10:15 (cut-off 10:30), S6 10:30 (Saad 30 Nov). Docs still mention 10:03/10:10: stages.json is current.
- Pick gate clock: card ~9:08, reminder 9:18, run's own pick at 9:25; Saad's Doc edits refill until 10:00 (a 9:56 re-rank once reached decks only by hand).
- Asia quotes re-read at ~9:30: HK and CSI 300 at lunch 8:30/9:00 to 10:00 PKT, so 9:30 gives final morning figures. Later read breaks "morning".
- Inputs: data file ~9:00 (alert at 9:10), Technicals ~9:30 (alert 9:40, give up 10:12), Results after 10:00, cut-off 10:30.
- Time zone: PKT (UTC+5); Riyadh = PKT - 2. Trading week Sun to Thu. TASI close 3:00 PM Riyadh.

### Scheduler / Windows (orchestrator/install_task.ps1, docs/orchestrator.md, rule-audit R27)
- Single weekly 8:55 trigger with "only while logged on" silently never fired on 30 Nov, 1 Dec, 6 Dec (Saad logged on late, or Google Drive H: not mounted). Fix: 8:55 Sun to Thu repeating every 5 min for 65 min, plus an at-logon trigger, StartWhenAvailable, WakeToRun, MultipleInstances IgnoreNew, 4 h limit; wrapper waits up to 4 min for the script on H:, logs every start; runner exits if another runner is live (lock + heartbeat), run already ended, or past 10:00 with no run begun.
- Interactive logon needed because PowerPoint needs a desktop session. PC clock must be PKT.
- Headless: `claude -p --output-format json --permission-mode dontAsk --allowedTools <list>` (dontAsk approved over bypassPermissions). Pin `--model claude-opus-5-5` on every call (CLI default was Fable on 2 Dec). Claude Docs connector visible headless as `mcp__claude_ai_Claude_Docs__*`. Install from cmd: `npm.cmd install -g --allow-scripts=@anthropic-ai/claude-code @anthropic-ai/claude-code` (PowerShell blocks npm.ps1; without allow-scripts no native binary); then `claude auth login`. Mac CLI was signed out once; `--prompts-only` fallback.
- Allow-list shell policy refused harmless commands 3 times; switched to full shell + deny list. PowerShell 5 writes JSON with BOM: read with or without.
- Retry once on failure; heartbeat every 15 s; restart counts interrupted attempt as failure; hard stop 12:30.
- Mode (practice/live) fixed at run_state creation; silent mode change was a gap (R29).

### Relay / gates (rules/dmw-ops-relay.md)
- Headless run cannot post into a Claude project: file mailbox `outbox/NNN-<gate>-<what>.json` -> relay posts and writes `.sent.json`; answers to `inbox/<gate>.json` `{"id","choice","by","at","text"?}`; first answer stands; run's default at deadline. If relay has not posted after 5 min, run emails it. Relay alerts if heartbeat >10 min old between 8:58 and 10:40 or no run folder by 9:00. Relay posts only what the run queued, writes only what Saad pressed. A Claude scheduled task cannot guarantee a desktop session, so Windows Task Scheduler starts the run. (No Telegram in this repo; the relay was a Claude "DMW Ops" project thread.)

### Fetching (docs/replay-*.md, rules/argaam.md, rules/calendar.md, S1 prompt)
- Saudi Exchange: hidden/headless browser gets "Access Denied"; needs a visible window and a Saudi route (home router VPN / UAE VPN server). List endpoint `NJgetAnnouncementListData` (POST from list page, pageSize up to 50) returns anId, symbol, title, filing time (Riyadh). 24 filings with bodies in 13 s. anId is sequential.
- Argaam: headless sessions have no WebFetch/browser and plain scripts get empty pages; used scripted Edge/Chrome. Lock = `i.ico.lock` / `.restricted-article`, NOT "Argaam Special" byline (wrongly skipping Special hid free items). RSS pubDate says GMT but is Riyadh; disclosures feed showed +1 h. Feeds miss many items; list page 2+ returns nothing to scripts. Article page date decides the window, not its ID (Al Rajhi 1957258 among 29 Nov IDs, dated 26/11). Stats-report links are never the source. Argaam numbers are often wrong; Tadawul rarely.
- Reuters: blocked from PC IP; never fetch reuters.com; primary = Reuters newsletters in Gmail (tradingday@ for US close, morningbid@ for Asia); backup = Reuters-credited copies (gvwire.com, virginiabusiness.com) with date-pinned searches (undated searches returned year-old stories). Never AP. Built-in browser hit "Access temporarily restricted" after 3 loads; Chrome worked.
- Index quotes chain: Yahoo chart API daily series -> CNBC (prior close = last minus change) -> Google Finance; CSI 300 via Google then Eastmoney (CNBC lacks it).
- investing.com calendar behind Cloudflare; read via its data service filtered US (5) and Saudi (52); Bloomberg web calendar blocks bots. Argaam calendar page text empty; read `div.row` DOM and `/en/calendar/calendardetail/<id>`.
- Saudi Exchange symbol directory: `/tadawul.eportal.theme.helper/ThemeSearchUtilityServlet` (~1,900 instruments, market_type M/S); keeps migrated companies (23 stale Nomu rows excluded 2 Sep).
- Mac/Google Drive: cloud-only files invisible to shell `ls`; python-pptx fails "Package not found"; use device listing/staging.
- Corrective Tadawul announcements: read the body, not title (Anmat: title SAR 113.7 mn, body SAR 98.9 mn). Read figures from table cells, cross-check against the source's own % (BCI 3 Nov split error).
- Results consensus: Bloomberg EEO, Net Income Adj+ (banks: Net Income GAAP), reported quarter's Est column. Fiscal-year quarters use company label (East Pipes, Abo Moati Apr-Mar: Sep quarter = 2Q27). Units line under each Tadawul table.

## 4. Data lists
- orchestrator/holidays.json: EMPTY for 2026 and 2027 (never filled; Saad was to send the yearly Tadawul list). Rebuild must source it. Asia closures noted: China/HK 1 Oct; Japan Sports Day (2nd Mon Oct); HK Chung Yeung.
- data/Mapping.xlsx (398 rows, sheet `mapping`): No, Code, Market Type, Long/Short Name EN, Preferred Name, Long/Short Name AR, Sector EN/AR, Preferred Sector, Reuters, Bloomberg Ticker, Bloomberg Name, ISIN, Saudi Exchange Last Check; `appendix` sheet maps exchange sector to preferred sector. The single names file since 29 Oct 2026; layout changed 1 Nov (find columns by header). Monthly check vs Saudi Exchange (Nov skipped; due first run of Dec).
- data/TASI Mapping.xlsx: `Sectors` (22, code, EN, heatmap label, AR), `Companies` (418: Code, EN, Short, AR, Bloomberg, RIC, Status, Note, Arabic source, Market), `Read me`. Dated Aug/Sep 2026; markets can be stale.
- data/name_overrides.json (EN slide 3 short names, 29 entries), e.g. Rabigh Refining & Petrochemical -> Petro Rabigh; Saudi Company for Hardware -> SACO; National Shipping of Saudi Arabia -> Bahri; Saudi Pharma Ind & Medical App -> SPIMACO; Yanbu National Petrochemical -> YANSAB; Arabian Agricultural & Industrial Invest. -> ENTAJ; Perfect Presentation Comm Svc -> 2P; Dar Albalad -> DBS; United International Hold. Co. -> Tasheel; Saudi Industrial Development -> SIDC; A.Saad Moh A.Moati Bookstores -> Abo Moati; Al Moammar Information Systems -> MIS; Arabian Contracting Services -> ALARABIA; Filing & Packing Materials Mnuf -> FIPCO; The Company for Cooperative Ins -> Tawuniya; Sahara International Petrochemical -> SIPCHEM; Power Water Utility Jubail & Yanbu -> MARAFIQ; National Learning & Education -> NCLE; National Gas & Industrialization -> GASCO Holding (Saad 5 Nov). Copy the file whole.
- data/name_overrides_ar.json: الشركة السعودية للصناعات الدوائية والمستلزمات الطبية -> الدوائية; شركة عزم السعودية للاتصالات وتقنية المعلومات -> عزم; شركة المتوسط والخليج للتأمين وإعادة التأمين التعاوني -> ميدغلف للتأمين; (rules) شركة الغاز والتصنيع الأهلية -> الغاز القابضة.
- data/name_overrides_dmu.json: separate DMU list (41 entries; DMU and DMW teams shorten differently).
- data/ar_glossary.json: `company` (58 EN->AR names), `event` (10 calendar forms incl. Earnings Call = مكالمة الأرباح, Closing Of Rights Issue = إغلاق الاكتتاب في حقوق الأولوية, Rump Offering), `economic` (~20 indicator names), `other` (East-West Pipeline خط أنابيب شرق-غرب, Safaniyah field حقل السفانية, King Salman International Airport مطار الملك سلمان الدولي). Copy whole.
- data/cal_wording.json: 16 investing.com event name -> EN/AR house wording, `nofig` for crude rows. Copy whole.
- data/template_spec.json: v1 template frame positions (EN/AR) for snap-to-spec; v1 only.
- data/font_widths.json: glyph advance tables (Segoe, Apercu) for the DoD gap measure.
- data/chart_state.seed.json: chart image hashes for stale-chart check.
- Calendar brand-vs-legal traps: AVALON PHARMA = Middle East Pharmaceutical Industries Co. (4016); BUDGET SAUDI = United International Transportation Co. (4260); SFICO = Saudi Fisheries Co. (6050); APICO = Arabian Plastic Industrial Co. (9548); MUNAWLA = Munawla Cargo Co. (9571); SABIC (2010) is not SABIC AGRI-NUTRIENTS (2020). Armah moved 9590 -> 6022. SOLUTION AB (not SOLUTIONS AB).
- Open flag: 8270 Buruj marked Listed but absent from the board 31 Aug 2026.
- Key IDs/paths (config.md): day folder `G:\.shortcut-targets-by-id\TEAM_DRIVE_FOLDER_ID\2026\03. Submission\<MM. Mon>\<YYYYMMDD>\`; runs root `H:\My Drive\Claude Outputs\DMW Tools\runs\<date>\`; ANB Coverage Universe file `ANB Coverage Universe Market Cap - <date>.xlsx` (sheets "ANB Universe", "Values"); runner PC OFFICE-PC; Python C:\Python315.

## 5. Mistakes not to repeat
1. Format rules that live only as examples get broken: Global list form and "Nvidia led Wall Street" opener shipped 6 Dec because only fidelity was checked (rule-audit R33; commits c02ad2c, cc5c828). Give every format rule a mechanical check, and generate index sentences from code, never freehand.
2. A rule written in rules/ but contradicted in prompts/code (day-folder writes, TASI from data file) is worse than no rule; trace each rule to its enforcing check and preflight it (f390d20, rule_trace.json).
3. Never write to the team folder; shared-file writes were silently reverted by open PowerPoint/Drive copies (deck-safety.md).
4. Single scheduled trigger with no retry missed 3 mornings (install_task.ps1 notes).
5. Unpinned model: CLI default switched to Fable (R03). Pin the model on every call.
6. Over-strict allow-list shell policy refused harmless commands; BOM JSON from PowerShell broke readers (02c1c63, f777068).
7. Treating Argaam "Special" as paywall hid free items; an unreadable probe ended the search; ID gaps >12 misread (replay docs, e9cb5f4, 865ce61). Use the article page's date, not the ID.
8. Replays overwrote shared live state (chart_state); keep shared state read-only in replays and hide later editions' folders (4629544).
9. TK and bracketed notes reached 5 Nov PDFs and email unflagged; checks must fail on TK (89a7051). Reasons belong in the Doc "why", never in brackets in the bullet.
10. Triage substring bugs: "fine" matched "Refineries" (bad6ac9). Match whole words.
11. Results workbook quirks: `=SUBSTITUTE(...)` Bloomberg codes dropped FLYNAS silently; unattended workbooks have no cached values (5c1ac3e, e9cb5f4). Workbook does not auto-update: recompute.
12. build_cal wiped the team's wording list (D14:G21); openpyxl saves drop images/charts from the calendar file; edit XML directly (aab55a2, calendar.md).
13. Estimated clock times ran 5 to 13 min fast; use a real clock (config.md).
14. Splitting run-together page text by eye gave wrong figures (BCI 3 Nov); read table cells and cross-check against the source's own %.
15. Desktop copy went to a stand-in folder in practice mode; Saad wanted his real Desktop, with the previous set archived, never overwritten (f0a7060, 0fa5623, b4babf2).
16. Late filings (10:00 to 10:15) are a big share of the news; a round schedule that ends before 10:10 misses them; plus a last look before PDFs (stages.json, S5 1b).
17. AR measurement with the wrong font (Calibri vs anb Apercu) misplaced the DoD box; measure with the fonts the final PC renders (deck-house-rules.md).
18. Undated Reuters searches returned year-old stories; always date-pin and take the latest update.
19. Hand-adding the Results footnote grew the table and overlapped news; always let the placer write it.
20. Holidays list never filled (holidays.json empty): the run would fire on Tadawul holidays.

## Notes for the main session
- No user-memory content was used. Repo owner handle in the relay doc appears as a GitHub URL; personal paths (C:\Users\Saad Rehman\...) appear in task-10.
- Repo conflict worth resolving with Saad: EIA calendar row wording (short 25 Nov client form vs `US Weekly EIA Report on Crude Oil Inventories`), and S4 round times (stages.json 10:05/10:15 is the latest).
- Open questions left in repo: capital increases rule (22 Oct) vs 5 Nov deck; Hang Seng Arabic unproofread; ANB licensed-agency fallback for Global lede not named; P/E <= 0 as N/A, long names with 0.05 in buffer, keep Contract Value and related-party, add monthly PMI (all awaiting OK, rule-audit.md).
