# Audit of dmw_history.sqlite, 15 Dec 2026 (read-only)

Asked for by Saad, 15 Dec 2026: duplicates, overlaps with the CSVs and unused tables, before anything is changed.
The file was opened read-only; its checksum is the same before and after (2a525013...7fadf8). Nothing was changed.

State: 106 editions, 15 Jul to 10 Dec 2026, 10.0 MB, SQLite integrity check ok.

## Overlaps with the CSVs

| Figure or text | In the database | Also in | Compared | Result |
|---|---|---|---|---|
| TASI and Nomu close and value | market_daily | TASI.csv, Nomu.csv | 424 | 420 equal. The 4 others are all the 11 Aug edition, which printed the day before (known, date_mismatches) |
| Slide 3 last closes: global, regional, commodities, rates | market_data | 6 market CSVs | 3,816 | 3,748 equal. 65 equal an older close: 34 Ethylene, 31 the 11 Aug edition. 3 differ (below) |
| News of 6 to 10 Dec editions | items | past-editions/editions/*.csv | 5 editions | every item is in both |
| Printed changes (%, MTD, YTD) | market_daily, market_data | computed from the CSVs | not compared | same figure in another form |

The 3 that differ: Bahrain, 10 Dec edition (printed 1,790.5, table 1,791.22); Wheat, 15 Jul edition (631.3, table 645.0);
SOFR 6M, 6 Dec edition (3.89, table 3.78526). The database holds what the deck printed, so these look like deck figures, not import errors.

Only in the database: forward P/E by sector and market as printed, the top company tables, Results tables, calendars, labels.

## Duplicates inside the database

| What | Count | Note |
|---|---|---|
| printed_labels, exact copies | 672 of 9,681 rows | repeated table headers and card text, needed by roundtrip_check.py to rebuild a deck |
| The same news text in two editions | 12 | 10/11 Aug and 11/12 Nov: one day's deck saved over another's (README, "Open") |
| The same calendar event in two or more editions | 40 | an event is printed again until its day; not an error |
| Calendar rows | 690 | each is also an items row (item_id links them) |
| Any other table | 0 exact copies | |

## Unused

- Empty, and read by no script: `templates`, `rules`, `rules_history` (left empty on purpose until approved).
- Read by the daily run: `items`, `item_types`, `item_flags`, `calendar` (history check, writers, Arabic names, sales email).
- Read only by the history import, label and check scripts: every other table. No daily script takes a market figure from the database.

## Proposal (1 to 3 approved and done the same evening; the checksum above is the file before that)

1. Market closes: the market CSVs are the master. The database stays a record of what the decks printed and is never a source for a figure.
2. News: the database is the master to 10 Dec 2026, past-editions from 13 Dec. The 5 editions held in both lose one copy (the CSVs of 6 to 10 Dec).
3. Drop the 3 empty tables.
4. Leave the 672 repeated labels, the 12 repeated news items and the calendar repeats: they are what the decks printed.

Superseded the same night: the database was corrected and rebuilt with 5 tables (dmw/history/README.md, decision log 15 Dec 2026).
