# tests

```bash
python3 dmw/tests/run_all.py
```

runs everything and ends with `ALL PASS` or the list of failures (about 12 minutes; `--quick` about 2).
Works on macOS, Windows and Linux. Nothing reaches GitHub, the real Desktop or `~/dmw-work`.

| File | Purpose |
|---|---|
| `run_all.py` | Every test, one result |
| `run_fictional.py` | One whole run in a throwaway clone with made-up data: `noresults`, `results`, `morning`, `sitedown`, `inbox` |
| `fake_claude.py` | The stand-in for Claude in those runs: does what each prompt asks, with made-up items |
| `results_fictional.py` | Results day in depth: made-up filings through the real results path |
| `test_keep_edits.py` | Desktop edits survive the run's next copy |
| `test_catch_up.py` | Missed market days |
| `test_ar_text.py` | Arabic text checks |
| `test_reuters_clause.py` | Reuters wording check |
| `test_machine.py` | The Mac/Windows helpers |
| `test_deck_faults.py` | No sector read, source-line commas, news room on slides 1 and 2 |
| `test_calendars.py` | Calendar reads split over files are joined; names, figures and Arabic as in the history |
| `test_data_habits.py` | The one check before any row (every 2026 figure replayed, real days removed and added again), readings never overwritten, corrections logged, the guard |
| `test_history_clean.py` | The past editions: one way in, nothing wrong left unsettled, the register matches the files, each kind of mistake is caught, a new final is checked |
| `test_save_after.py` | A section button, one step and a catch-up each push the run data to main; a dry run, the live deck refresh and code being edited do not |
| `test_company_list.py` | The Sunday company-list update, the consensus question, the backup browser |
| `test_type_check.py` | Court news, CMA rules, regulator actions and the weekly foreign flows item are placed by code |
| `test_whatsapp_rows.py` | Every calendar row of the deck page reaches both WhatsApp files, however many |
| `test_history.py` | A week of runs: the published finals reach the repeat check, with no gaps |
| `test_argaam_feeds.py` | The Argaam feeds: times put right, a changed clock caught, the timed copy used; an unchanged sector is read |
