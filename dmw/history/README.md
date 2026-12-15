# DMW history database

Final published DMW decks (EN and AR PPTX only), editions 15 Jul 2026 to 10 Dec 2026 (106 editions). The first 101 (to 6 Dec) came from one import; 7, 8, 9 and 10 Dec were added on 12 Dec 2026 with `append_finals.py`, from the work drive (Saad's request). 16 Jul was missed by the first import because its files are named "... EN 16.pptx"; it was added the same day, so its item ids come last. Older-layout finals (Jan to 14 Jul) were left out on purpose.

- `dmw_history.sqlite`: the database (UTF-8, EN and AR side by side). Tables: editions, items, figures, market_daily, market_data, calendar, printed_labels, date_mismatches, import_issues. The empty `templates`, `rules` and `rules_history` tables were removed on 15 Dec 2026 (Saad).
- What it is for (Saad, 15 Dec 2026): the record of what the decks printed, and the one copy of the news to 10 Dec 2026 (later editions are in `dmw/past-editions/editions/`). It is never a source for a market figure: the market CSVs are the master.
- `tidy.py` removes import and typing faults only (invisible characters, two spellings of a source, a "-" read as a company code). Anything a deck visibly printed stays. New editions come in through it.
- Section views for the specialist agents: v_tasi, v_global, v_economic, v_corporate, v_calendars, v_market.
- `reader.py` reads each slide by fixed position. `tagging.py` sets item types by fixed keyword rules only. `import_finals.py` builds the database. `roundtrip_check.py` rebuilds every printed fragment from the database and compares it with the deck (result: 212 of 212 decks match, see `roundtrip_report.json`; text and tables only, not charts). `export_xlsx.py` writes the Excel copy.
- `append_finals.py` adds new finals without renumbering existing items, so the hand labels stay valid. Use it for every later edition; `import_finals.py` alone rebuilds from scratch. Then label them with `add_labels.py` (views show `not typed yet` until then).
- `pair_fixes.py` with `hand_types/pair_fixes.json` puts each Arabic text next to its own English item where the automatic rule paired them wrongly (12 news rows and 2 calendar rows, 12 Dec 2026). `import_finals.py` runs it on a rebuild. `pair_status` = `different_story` marks 3 Economic items (28 Sep, 10 Nov, 12 Nov) where the two decks carry different stories: never read those as translations.
- Charts are not stored (Saad, 12 Dec 2026: not needed, they can be made from the 5-year data in `dmw/data/market`). That data has no DY and no P/E history before 2020 (forward P/E only), so the P/E & DY chart is still open in TREE A2c.2.
- Open: the 11 Nov English file on the work drive was saved over on 12 Nov. 8 of its 9 news items (Corporate 1 to 7, Economic 1) are not in the published 11 Nov PDF, so they are not that day's news and do not match the Arabic. Left as imported until Saad decides.

## Labels (types and sub-types)

- `apply_hand.py` is the one entry point. It writes the Corporate types, then runs the other apply scripts (subtypes, unconfirmed, economic, results, market, calendar). Re-running it on this database reproduces it exactly. Tables it fills: item_types, item_unconfirmed, item_flags, edition_flags.
- Its inputs are in `hand_types/`: final labels (`final.json`), type lists (`defs.md`) and the 5-judge results (`judge_res.json`, `subtype/sub_res.json`), per section. Results labels are computed by `hand_types/results/compute.py`. `type_page/` holds the type tree and approved names it imports.
- `add_labels.py` adds labels for new editions: Claude's frozen labels plus 5 blind judges' files, same 5-of-5 rule, then the whole label and flag chain. 16 Jul and 7 to 10 Dec were labelled on 12 Dec 2026 (95 items; 10 have a type or sub-type held back). `hand_types/decided_at.json` holds the label dates.
- `clean.py` alone resets five section views to older definitions. Run `apply_hand.py` after it.
- Raw judge transcripts and the old review pages are not on main. They are kept under the git tag archive/claude/project-thread-0qefb2.

No PDFs and no other team files are stored here. The daily run reads only the published finals there (TREE B5.2).
Signed off by Saad as it is, without the 5-date spot check (13 Dec 2026, audit C-21).
