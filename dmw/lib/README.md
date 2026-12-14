# lib: rules in code, shared by several steps

| File | Purpose |
|---|---|
| `machine.py` | The Mac/Windows differences in one place (Python path, notifications, Desktop folder, process checks) |
| `edition.py` | The three dates of an edition: edition, market, global (TREE A1, F1) |
| `fmt.py` | The one number formatter: compute in full precision, round once at display (TREE B4.6) |
| `names.py` | File names for everything handed to the team |
| `perf.py` | Index performance figures |
| `tasi_bullet.py` | The TASI bullet, EN and AR (TREE E) |
| `global_bullet.py` | Checks on the Global bullet, including the Reuters wording check (TREE F2) |
| `ar_calendar.py` | Arabic wording for calendar rows |
| `results_rules.py` | Which filings count as results (TREE I1) |
| `bbg_sheet.py` | Finds and reads the Bloomberg layout in an Excel file |
| `text_fit.py` | How tall a table row draws once its text wraps |
