# extracts: what the run read

One folder per market date (`YYYY-MM-DD/`), written by the run through `dmw/readers/save_extract.py`
and committed to `main` at the end of the run. The build reads only from here, so an edition can be
rebuilt later from exactly what was read.

`2026-12-08` to `2026-12-10` are also the fixed inputs of the tests and of `preflight.py --build`:
do not edit them.

The analyst's Technicals decks (`*.pptx`) are saved here during a run but not committed.
