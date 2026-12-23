# news: collecting, ranking and placing

Scripts here, plus one folder per edition (`<edition date>/`: `items.csv`, `picks.csv`, `results.csv`,
written by the run).

| File | Purpose |
|---|---|
| `WRITERS.md` | How a news bullet is written, EN and AR: the writing rules Claude follows |
| `writers.py` | Checks on written items (columns, EN/AR number parity, Arabic text slips) |
| `sweep.py` | One news sweep: which window, which sources, what was already seen |
| `draft_doc.py` | Marks new items add / uncertain / reject from history for the team's Google Doc, the edition's own tab "Draft - Claude - <D Mon>" (steps: dmw/ops/prompts/draft_doc.md) |
| `type_check.py` | Decides in code: court news and CMA rules out, regulator actions in Economic, weekly foreign flows first (TREE C1.15, C1.17, C2) |
| `rank.py` | Orders the items and gives each its place (TREE D) |
| `results.py` | Builds the results table rows from saved filings (TREE I) |
| `insert_news.py` | Puts the picked news into the deck |
