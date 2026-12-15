# data: reference data

The run reads these and appends to some of them; the day's additions are committed to `main` at the end
of each run.

| File | Purpose |
|---|---|
| `market/*.csv` | Daily history per index, sector, commodity, currency and rate. The run appends one row per market day and never overwrites |
| `corrections.csv` | Every figure changed after it was saved: date, series, old value, new value, source, reason. Only ever added to (TREE A1c) |
| `companies.csv` | The company list: codes, EN and AR names, sectors, tickers |
| `companies_history.csv` | Dated changes to the company list |
| `update_companies.py` | Updates the company list from Tadawul's constituents table |
| `coverage.csv` | The research coverage list (decides order within news and results) |
| `holidays.csv` | Tadawul holidays: no run on these days |
| `exchange_holidays.csv` | Other exchanges' holidays, for the Global bullet |
| `SOURCES.csv` | One row per slide row: its source, how it is read, the check before use, who decided |
