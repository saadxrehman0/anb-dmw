# build: from saved reads to the decks

`run.py` runs these in order for one edition; `dmw_run.py` calls it, then `pptx_fill.py`.

| File | Purpose |
|---|---|
| `run.py` | One sweep: the steps below, in order. Stops at the first failure |
| `append.py` | Adds the market date's Tadawul rows to `dmw/data/market/` after checking each against the previous close |
| `catch_up.py` | Adds one missed market day's rows from a catch-up read (TREE A1b) |
| `append_global.py` | Adds the global rows (indices, FX, commodities, rates) from the saved extracts; fills blanks only |
| `archive.py` | Writes every value read that day to `dmw/extracts/<date>/archive.csv` |
| `charts.py` | The charts, EN and AR |
| `build.py` | The English page (`index.html`) with every slot filled or marked TK |
| `build_ar.py` | The Arabic page |
| `check_slots.py` | The tie-out: recomputes every number with separate code and compares |
| `pptx_fill.py` | Writes the filled deck (slides 1 to 3) from the page |
| `pptx_to_sheet.py` | Run by hand when a deck template changes: turns the template into the page template |
