# past-editions: what already ran

For the repeat test (TREE B5): before a news item runs, it is checked against what the team published.
`dmw/ops/close_gaps.py` fills this folder before every run; a missing edition is an ALERT until it is added.
(This folder was `dmw/archive` until 14 Dec 2026.)

| File | Purpose |
|---|---|
| `editions/<date>.csv` | The news of each past edition, as published, from 13 Dec 2026. Earlier ones are in `dmw/history/dmw_history.sqlite` (one copy, Saad 15 Dec 2026) |
| `changes/<date>.csv` | What the team added to and took out of the run's news |
| `add_final.py` | Reads one edition's published EN and AR decks into `editions/`, and checks every item on the way in |
| `deck_reader.py` | Reads the text boxes of a deck and pairs the English items with the Arabic |
| `past_items.py` | Lists every past item, newest first, optionally for one company |
| `write_edition.py` | Writes the run's own copy at the end of the run (stands in until the published one is read) |
| `sweeps.csv` | Written by the run: when each news sweep started |
