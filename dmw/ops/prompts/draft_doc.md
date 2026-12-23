# Draft to the team's Google Doc (Saad, 22 Dec 2026)

Puts new items, marked add / uncertain / reject, in the ANB Rough document. The 07:15 deck run is separate: never change its
files (dmw/news/<edition>/, dmw/extracts/, dmw/past-editions/), never commit or push. Python is `python` on this laptop.
D = the link in ~/dmw-work/draft-doc-link.txt (opens the tab "Draft - Claude"). It stays on this laptop: this repo is public, never write it here.

1. Note the start time (PKT) and run `python dmw/news/draft_doc.py seen <edition>`. Each source's window starts at its WINDOW START
   line: a source that did not open last time goes back to its last good read. No time printed: it starts at the newest row marked yes in dmw/past-editions/sweeps.csv. It ends now.
2. Read the lists with Claude in Chrome, in your own new tabs. Approved sources only: Tadawul, Argaam, Zawya, Arab News.
   TADAWUL LIMIT: too many requests get this laptop blocked for a while. Open the announcements page once, read it with
   get_page_text (page 2 only if page 1 does not reach the window start), then open only the filings you will write (those that
   the kinds below could mark add or uncertain), one at a time, at least 10 seconds apart, at most 15 in a fetch. No script that calls its list or
   detail service, no reload loops. An error or refusal: stop Tadawul for this fetch and say so.
   - Tadawul: https://www.saudiexchange.sa/wps/portal/saudiexchange/newsandreports/issuer-news/issuer-announcements?locale=en (Riyadh time = PKT - 2 h)
   - Argaam: https://www.argaam.com/en/article/sectionarticles/sectionid/138/marketid/3/pageno/1/main-news-saudi and the feeds at
     https://www.argaam.com/en/rss with dmw/readers/argaam_js/feeds.js (Riyadh time)
   - Zawya: https://www.zawya.com/en/topic/saudi-arabia (article:published_time in the page source is UTC = PKT - 5 h)
   - Arab News: https://www.arabnews.com/business (UTC)
   A page that will not open: 3 tries a minute apart, then skip it and say so. Never get round a block, a login or a robot check.
3. Drop items outside the window, items already in "seen", and a second report of the same event (one item per story; a listed company's own news
   comes from its Tadawul filing). Test for repeats: `python dmw/past-editions/past_items.py <company code>`.
   If dmw/news/<edition>/items.csv has the same URL with text, use that text as it is.
4. Judge each item with dmw/news/WRITERS.md and TREE C. A rule that puts it out (C1, C4, C7 ...) goes in "why". Otherwise leave "why" out and
   choose "kind"; history then decides. Kinds: contract, contract_update, facility, facility_update, mou, branch_opening, operations_start,
   property_deal, property_update, auction, fund_reit, board, dividend, assembly, results_call, capital_change, court, other_filing,
   other_update, foreign_flows (weekly foreign net sales or purchases, group 1), project_state_company, economic. Do not choose a kind to get a mark.
   Foreign news with no Saudi link and daily market wrap-ups are not listed at all; only count them.
5. Write every item that will be add or uncertain in English and Arabic as WRITERS.md steps 4 and 5 say, from the opened page. Every figure
   as the source prints it. Rejects need only the title, link and why.
   TASI: once a day, after the close, if not yet in "seen": the closing sentence as in the last editions (index change and close, trading value against the
   previous session, top sector, top movers), figures from the Tadawul pages. A figure you cannot read: leave the item out and say so.
   Global: only if dmw/news or ~/dmw-work/<edition>/ holds the run's own US and Asia text for this edition; copy it. Otherwise leave it out: the US has not closed.
6. Save the items as JSON (fields in the header of dmw/news/draft_doc.py) in ~/dmw-work/<edition>/draft-doc/items-<HHMM>.json, then
   `python dmw/news/draft_doc.py make <edition> "<label>" <that file>`. It marks, orders (Economic, Corporate, TASI, Global) and copies to the clipboard.
   Nothing new: do not touch the document; go to step 8 with an empty list.
7. Open D in a new tab. Take a screenshot: the highlighted tab on the left must be "Draft - Claude". If it is not, or you cannot tell, click it and look
   again; still not: stop. Click in the page, press ctrl+End, press Enter if the page is not empty, press ctrl+v. Then read the page or take a
   screenshot: your label and items are there once, and the tab is still "Draft - Claude". Pasted wrong: ctrl+z at once, then try once more.
   Never delete or change anything that was there before. Never type in the tab "Draft".
8. `python dmw/news/draft_doc.py done <edition> "<label>" "<start time>" [each source that did not open, e.g. Tadawul]`, close the tabs you opened, and end with one short line: how many add, uncertain, reject, and
   any source that did not open.
