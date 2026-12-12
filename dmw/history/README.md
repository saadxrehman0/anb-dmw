# DMW history database

Final published DMW decks (EN and AR PPTX only), editions 15 Jul 2026 to 10 Dec 2026 (105 editions). The first 101 (to 6 Dec) came from one import; 7, 8, 9 and 10 Dec were added on 12 Dec 2026 with `append_finals.py`, from the work drive (Saad's request). Older-layout finals (Jan to 14 Jul) were left out on purpose.

- `dmw_history.sqlite`: the database (UTF-8, EN and AR side by side). Tables: editions, items, figures, market_daily, market_data, calendar, printed_labels, date_mismatches, import_issues. `templates`, `rules` and `rules_history` are empty on purpose.
- Section views for the specialist agents: v_tasi, v_global, v_economic, v_corporate, v_calendars, v_market.
- `reader.py` reads each slide by fixed position. `tagging.py` sets item types by fixed keyword rules only. `import_finals.py` builds the database. `roundtrip_check.py` rebuilds every printed fragment from the database and compares it with the deck (result: 202 of 202 decks match, see `roundtrip_report.json`). `export_xlsx.py` writes the Excel copy.
- `append_finals.py` adds new finals without renumbering existing items, so the hand labels stay valid. Use it for every later edition; `import_finals.py` alone rebuilds from scratch. Then label them with `add_labels.py` (views show `not typed yet` until then). Round-trip for the four added editions: 8 of 8 decks match.

## Labels (types and sub-types)

- `apply_hand.py` is the one entry point. It writes the Corporate types, then runs the other apply scripts (subtypes, unconfirmed, economic, results, market, calendar). Re-running it on this database reproduces it exactly. Tables it fills: item_types, item_unconfirmed, item_flags, edition_flags.
- Its inputs are in `hand_types/`: final labels (`final.json`), type lists (`defs.md`) and the 5-judge results (`judge_res.json`, `subtype/sub_res.json`), per section. Results labels are computed by `hand_types/results/compute.py`. `type_page/` holds the type tree and approved names it imports.
- `add_labels.py` adds labels for new editions: Claude's frozen labels plus 5 blind judges' files, same 5-of-5 rule, then the whole label and flag chain. 7 to 10 Dec were labelled on 12 Dec 2026 (73 items; 6 have a type or sub-type held back). `hand_types/decided_at.json` holds the label dates.
- `clean.py` alone resets five section views to older definitions. Run `apply_hand.py` after it.
- Raw judge transcripts and the old review pages are not on main. They are kept under the git tag archive/claude/project-thread-0qefb2.

No PDFs and no other team files are stored here. The daily run has no access to the work drive.
Not signed off yet: waiting on Saad's 5-date spot check.
