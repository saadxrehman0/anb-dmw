# Draft to the team's Google Doc (Saad, 22 Dec 2026)

Puts new items, marked add / uncertain / reject, in the ANB Rough document. The 07:15 deck run is separate: never change its
files (dmw/news/<edition>/, dmw/extracts/, dmw/past-editions/), never commit or push. Python is `python` on this laptop.
D = the link in ~/dmw-work/draft-doc-link.txt (opens the document). It stays on this laptop: this repo is public, never write it here.
T = the edition's own tab, "Draft - Claude - <D Mon>", <D Mon> = the DMW edition date, not the date the fetch runs. One tab per edition (user, 23 Dec 2026):
an evening fetch on 23 Dec for the 24 Dec edition goes in "Draft - Claude - 24 Dec"; its label keeps the time and date it ran. Every fetch for that edition goes in it. T's own page holds the proposed deck: the approved items the deck has room for, in deck order (user, 23 Dec 2026).
The full lists go in its three sub-tabs, the layers:
"Approved - <D Mon>" (add: Economic, Corporate, TASI, Global), "Uncertain - <D Mon>" (Economic, Corporate, likeliest first) and
"Rejected - <D Mon>" (Economic, Corporate, one line each). Google Docs allows no two tabs with one name, so the date is part of each name.

1. Note the start time (PKT) and run `python dmw/news/draft_doc.py seen <edition>`. Each source's window starts at its WINDOW START
   line: a source that did not open last time goes back to its last good read. No time printed: it starts at the newest row marked yes in dmw/past-editions/sweeps.csv. It ends now.
2. Read the lists with Claude in Chrome, in your own new tabs. Approved sources only: Tadawul, Argaam, Zawya, Arab News.
   TADAWUL LIMIT: too many requests get this laptop blocked for a while. Open the announcements page once, read it with
   get_page_text (page 2 only if page 1 does not reach the window start), then open only the filings you will write (those that
   the tree lets in, step 4), one at a time, at least 10 seconds apart, at most 15 in a fetch. No script that calls its list or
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
4. The decision tree decides the list (user, 23 Dec 2026). Test each item with dmw/news/WRITERS.md and TREE C, in C's order, every rule to the end
   (the last one is C5 "type not listed"). A rule that puts it out goes in "why", with its number, e.g. "board appointment (C1.5)": Rejected.
   No rule puts it out: leave "why" out and choose "kind": Approved, or Uncertain when that kind rarely runs. Kinds: contract, contract_update, facility, facility_update, mou, branch_opening, operations_start,
   property_deal, property_update, auction, fund_reit, board, dividend, assembly, results_call, capital_change, court, other_filing,
   other_update, foreign_flows (weekly foreign net sales or purchases, group 1), project_state_company, economic. Do not choose a kind to get a mark.
   The deck runs two Economic items: `sequence` puts the first two in D1 order on the proposed page and marks the others "reserve" in Approved.
   Foreign news with no Saudi link and daily market wrap-ups are not listed at all; only count them.
5. Write every item that will be add or uncertain in English and Arabic as WRITERS.md steps 4 and 5 say, from the opened page. Every figure
   as the source prints it. Rejects need only the title, link and why.
   TASI: once a day, after the close, if not yet in "seen": the closing sentence as in the last editions (index change and close, trading value against the
   previous session, top sector, top movers), figures from the Tadawul pages. A figure you cannot read: leave the item out and say so.
   Global: only if dmw/news or ~/dmw-work/<edition>/ holds the run's own US and Asia text for this edition; copy it. Otherwise leave it out: the US has not closed.
6. Save the items as JSON (fields in the header of dmw/news/draft_doc.py) in ~/dmw-work/<edition>/draft-doc/items-<HHMM>.json, then
   `python dmw/news/draft_doc.py make <edition> "<label>" <that file>`. It marks, orders, splits the items into the three layers, tags each with
   the fetch time and says which layers have items. Nothing new at all: only `bullets` in 7b; "same": do not touch the document, go to step 8 with an empty list.
7. Open D in a new browser tab and take a screenshot of the document tabs on the left.
   a. T or a sub-tab missing: make it. T: "+" beside "Document tabs" once. Sub-tab: point at T, its three-dot menu, "Add subtab" (the menu can open
      upwards: find the entry in a screenshot). Rename: double-click the name and take a screenshot. ONLY when the name box is open: ctrl+a, type
      the name, Enter. Box not open: double-click again; typing without it goes into the page and replaces its text. A new T
      stays empty until b. Make all three sub-tabs, also one that stays empty.
   b. The proposed page (T itself), Approved and Uncertain are numbered in deck order (user, 23 Dec 2026), so a new item goes in its place, never just at the end. On every fetch, also one with nothing new, run
      `python dmw/news/draft_doc.py bullets <edition>` (takes over the deck's latest TASI and US/Asia text; "changed" counts as added), then
      `python dmw/news/draft_doc.py sequence <edition> "<label>"`: it rebuilds all three from every fetch of the edition and prints the numbers.
      Then for proposed (the page of T itself), approved and uncertain, one after the other, if this fetch added anything to Approved or Uncertain:
      - Click T or the sub-tab, take a screenshot: it must be the highlighted one, with the edition date. Empty page: go on to the paste.
      - Click in the page, ctrl+a, ctrl+c, wait 2 seconds, `python dmw/news/draft_doc.py check <edition> <layer>`.
      - "unchanged": `python dmw/news/draft_doc.py clip <edition> sequence <layer>`, wait for it to finish, screenshot (same tab still
        highlighted), click in the page, ctrl+a, Delete, ctrl+\ (clears old link and direction formatting), ctrl+v. Screenshot: English on the left,
        black, not all underlined. Check the numbers run 1, 2, 3 under each heading and every item is there once,
        then `python dmw/news/draft_doc.py placed <edition> <layer>`. Wrong: ctrl+z at once, then try once more.
      - "edited": people changed it. Never replace it. Type only the new items in, each at the place its number gives, and correct the
        numbers after it. Keep their wording, their order and what they moved or took out. Do not run "placed". Say so in the final line.
      - "Last sweep" only: the deck run can still change the US/Asia text until its finals. After step 8 wait until ~/dmw-work/<edition>/log.txt has the
        line "decks made (finals)", at most until 10:40, looking once every 2 minutes. Then run `bullets` again; "changed": `sequence` and place proposed and approved again as above.
      Rejected is not numbered: `clip <edition> "<label>" rejected`, click that sub-tab, screenshot, ctrl+End, Enter if not empty, ctrl+v, screenshot.
   c. You cannot tell which tab is open: stop. Except for the "unchanged" replace in b, never delete or change anything that was there before.
      Never type in the tab "Draft" or in another edition's tabs.
8. `python dmw/news/draft_doc.py done <edition> "<label>" "<start time>" [each source that did not open, e.g. Tadawul]`, close the tabs you opened, and end with one short line: how many add, uncertain, reject, and
   any source that did not open.
