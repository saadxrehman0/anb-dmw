# DMW history database

One-time import of the final published DMW decks (EN and AR PPTX only), editions 15 Jul 2026 to 6 Dec 2026 (101 editions). Older-layout finals (Jan to 14 Jul) were left out on purpose.

- `dmw_history.sqlite`: the database (UTF-8, EN and AR side by side). Tables: editions, items, figures, market_daily, market_data, calendar, printed_labels, date_mismatches, import_issues. `templates`, `rules` and `rules_history` are empty on purpose.
- Section views for the specialist agents: v_tasi, v_global, v_economic, v_corporate, v_calendars, v_market.
- `reader.py` reads each slide by fixed position. `tagging.py` sets item types by fixed keyword rules only. `import_finals.py` builds the database. `roundtrip_check.py` rebuilds every printed fragment from the database and compares it with the deck (result: 202 of 202 decks match, see `roundtrip_report.json`). `export_xlsx.py` writes the Excel copy.

No PDFs and no other team files are stored here. The daily run has no access to the work drive.
Not signed off yet: waiting on Saad's 5-date spot check.
