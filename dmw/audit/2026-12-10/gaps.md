# 10 Dec 2026 audit edition: gaps (no fixes)

Edition Thu 10 Dec 2026, market date 9 Dec 2026. Rulebook: TREE.md on main (c5eb0f3).
Artifact: https://claude.ai/artifact/GrNTmBmWwNJ6VTGFycHM5X (fresh copy of the empty EN template, then filled).
Per-slot log: fill-log.md. Tie-out: check_slots.py, 57 computed slots, 0 mismatch, 0 empty rows.
Result: 348 slots set, 167 of them TK: 144 slide 3 global tables, 10 sector P/E*, 13 calendar slots; plus 2 TKs inside the TASI bullet.

## Rules missing or in conflict (slot shows TK unless noted)
1. TASI bullet sector sentence: E2 picks the sector (Food & Beverages, -2.1%) and E3 gives the verb ("falling"), but TREE has no sentence frame. TK.
2. TASI bullet closing credit "(Tadawul)": no TREE rule. TK.
3. TASI bullet company names: the glossary and H5.1 say trading names (SAUDI CABLE, CHEMANOL, FLYNAS), and the bullet was filled that way. Saad's 9 Dec decision in project memory (Long Name - English + Bloomberg ticker, used in the 9 Dec bullet) is not in TREE. Conflict.
4. Calendar date format (9 Dec used dd-Mmm-yy): no TREE rule. TK on all 6 calendar rows.
5. Event calendar wording ("Eligibility for Cash Dividend (SAR x/sh)" in history): no TREE rule. TK.
6. Economic calendar event names (history adds "US"/"KSA" and drops the period): no TREE rule. TK on all 5 rows.
7. L3.5 orders rows "as investing.com lists them", but the Saudi IPI row is not on investing.com. Placed first by release time (9:00 Riyadh = 01:00 US Eastern).
8. US row with no forecast (30-Year Bond Auction): L3.6's "-" covers Saudi rows only, so B4.3 makes it TK. History prints "-".
9. Calendar figure format: B4.2's one decimal turns 181K into 181.0K and 5.441% into 5.4%. History prints both "200K" and "189.0K".
10. B4.2 vs B4.6: Tadawul prints % at 2 decimals; B4.2 shows them at 1 decimal, and B4.6 forbids re-rounding a printed rounded figure. Case today: CHEMANOL -3.15% shows -3.2% (the true move could round to -3.1%). The sector figures all matched a full-precision recalculation from the CSVs.
11. Sector tables: how many rows (5) and the ranking come from the template and the history DB, not TREE (history has negative "Top Performers" on 67 rows, so a down day still shows 5).
12. Value traded change: E1 says to take the earlier session from the run's archive of Detailed Daily reports, but the repo archive holds only the 6 Dec seed. B4.4 gives the same figure from the TASI CSV, so the bullet used that (+0.4%). The two rules name different sources.
13. Slide 1 date line (s1.title): not part of the 9 Dec area order. Not filled.

## Sources and data
14. Slide 3 global tables (International, Regional, Commodities, Interest Rates; 144 slots) and sector P/E* (10 slots): A2.4 says they come from Saad's Bloomberg Excel on the edition morning. A2.3 Yahoo coverage is OPEN. All TK. The matching CSVs (Global indices, Regional indices, Commodities, FX, US rates, KSA rates, TASI valuation) got no 9 Dec row.
15. P/E & DY chart: A2c.2 OPEN, left empty.
16. Archive: E1 and L1 say every saved page is kept by market date. The built-in browser can't hand a page file to the repo, so only extracts were saved (dmw/audit/data/2026-12-09). A local receiver and a clipboard hand-off were tried; the auto-mode check blocked the clipboard route. The full Tadawul, Argaam, GASTAT, IMF and investing.com pages are not archived.
17. companies.csv daily update: no source chosen (open since 9 Dec). The Tadawul Indices Performance page has a "Key Constituents" section, but the TREE E1.4 page (market summary) has none.
18. Browser: TREE R3 says scripts that drive Chrome. Saad's prompt set the built-in browser for Tadawul and was silent on the other sites, so Argaam, GASTAT, the IMF ARC and investing.com were also read in the built-in browser, as on 9 Dec. One page at a time; the 22 sector reads were one page load each. SAMA was not needed (no reserves row on 10 Dec).
19. Read time: E1.3 says to read from 9:10 PKT, before the Riyadh open. This overnight audit read on 9 Dec at about 10:40 PM PKT. The page showed the same 9 Dec session.
20. Template: the glossary says TK shows in yellow, but the template had no TK style. This copy adds a yellow background to TK slots.
21. check_slots.py was hard-coded to 8 Dec inputs. It was generalised to read the CSVs for any market date so it could run; on the 9 Dec artifact it gives the same results (0 mismatch).
22. Vol (mn) shows 0.0 for small volumes (SAUDI CABLE 28,490, MRNA 47,189 shares): no rule below 0.05 mn.
23. Household & Personal Products CSV has 59 rows with a blank Close (before the index existed). It does not affect this edition.

## Update 9 Dec 2026, 11 PM PKT: settled from the history DB (Saad's request)
Gaps 1-11 and 13 were settled from the history DB (100 editions, 15 Jul-6 Dec 2026), written into TREE (E3, A2, A2.5, L3.5, L3.7, new L4) and filled in the artifact. Calendar and bullet TKs are now 0; 154 TK remain (144 global tables + 10 sector P/E, gap 14).
Still open for Saad:
- 12: value traded change source, E1 archive vs B4.4 CSV. The CSV matches history on 100 of 100 days.
- 10: whether E2 (show at 1 decimal) overrides B4.6 (never re-round a printed figure). History is 1 decimal on 571 of 571 figures.
