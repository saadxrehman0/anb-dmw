# news: collecting, ranking and placing

Scripts here, plus one folder per edition (`<edition date>/`: `items.csv`, `picks.csv`, `results.csv`,
written by the run).

| File | Purpose |
|---|---|
| `WRITERS.md` | How a news bullet is written, EN and AR: the writing rules Claude follows |
| `writers.py` | Checks on written items (columns, EN/AR number parity, Arabic text slips) |
| `sweep.py` | One news sweep: which window, which sources, what was already seen |
| `rank.py` | Orders the items and gives each its place (TREE D) |
| `results.py` | Builds the results table rows from saved filings (TREE I) |
| `insert_news.py` | Puts the picked news into the deck |
