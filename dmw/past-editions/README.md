# past-editions: what already ran

For the repeat test (TREE B5): before a news item runs, Claude checks it against past editions.
(This folder was `dmw/archive` until 14 Dec 2026.)

| File | Purpose |
|---|---|
| `editions/<date>.csv` | The news of each past edition |
| `past_items.py` | Lists every past item, newest first, optionally for one company |
| `write_edition.py` | Writes the day's own copy at the end of the run |
| `sweeps.csv` | Written by the run: when each news sweep started |
