# dmw: the live run

Everything the daily edition needs. The order below is the order the work flows in.

| Folder | Purpose |
|---|---|
| `docs/` | Guides for people: `SETUP.md`, `DAILY.md`, `ARCHITECTURE.md`, and past audits |
| `decision-tree/` | `TREE.md`, the rules every script follows, and `DECISION_LOG.md`, the reasons |
| `ops/` | Starts and steers the run: `dmw_run.py` is the entry point |
| `readers/` | Step 1: save what was read from each source |
| `build/` | Step 2: saved reads to CSV rows, charts, the EN and AR pages, the number check, the decks |
| `news/` | Step 3: news and results, collected, ranked and placed |
| `output/` | Step 4: PowerPoint finish, sales email, Desktop copies |
| `lib/` | Rules in code that more than one step shares |
| `dashboard/` | A local page to re-run one section by hand |
| `data/` | Reference data the run reads and appends to |
| `extracts/` | The run's saved reads, one folder per market date |
| `past-editions/` | Past editions' news, for the repeat test (TREE B5) |
| `history/` | Database of published editions, corrected (`history/README.md`); where the wording rules were learned from |
| `templates/`, `fonts/` | Deck, page and email templates; the two brand fonts |
| `tests/` | `run_all.py` runs everything |

Each folder has its own `README.md` with one line per file.
