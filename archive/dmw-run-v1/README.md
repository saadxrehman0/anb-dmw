# archive/dmw-run-v1: the first DMW build, kept for reference

Nothing here is run. The live run is `dmw/`, and `dmw/decision-tree/TREE.md` is the authority;
where a rule or script here differs from TREE.md, TREE.md wins.

This folder is what remains of the `saadxrehman0/dmw-run` repo (25 Nov to 14 Dec 2026) after the
December 2026 prune. Its full history is in this repo's history, and every deleted file is on
branch `pre-prune-2026-12`.

## What is kept, and why

| Files | Why kept |
|---|---|
| `scripts/tadawul_fetch.py`, `sx_reports.py`, `tasi_fetch.py`, `run_data.py` | Scripted Tadawul reads (announcements, Detailed Daily, indices). The live run reads these pages with Claude in Chrome. |
| `scripts/cal_fetch.py`, `cal_store.py`, `build_cal.py` | Tadawul and investing.com calendar reads, with the site workarounds. |
| `scripts/argaam_fetch.py`, `browser/argaam_news.js`, `browser/sx_names.js` | Argaam news sweep and the Saudi Exchange company directory read. |
| `scripts/index_quotes.py` | Quote chain Yahoo, CNBC, Google, Eastmoney with a cross-check. The live run has Yahoo only. |
| `scripts/chrome_start.py` | Starts Chrome and checks Claude in Chrome is signed in. |
| `scripts/newsletter_lede.py` | Reuters lede from the newsletters. To port into `dmw/`. (`check_lede.py` is ported: `check_reuters_clause()` in `dmw/lib/global_bullet.py`.) |
| `scripts/check_ar_text.py`, `insert_ar_news.py`, `news_text.py` | Arabic text checks, Latin runs split inside Arabic text, EN/AR number parity. Ported: the Persian-letter, double-space and period-label checks (`ar_text()` in `dmw/news/writers.py`) and number parity (K2 in the same file). `check_ar_text.py` stays until `insert_ar_news.py`, which imports it, is ported. |
| `scripts/check_house_format.py`, `global_line.py` | House-format checks for the Global and TASI bullets. |
| `scripts/rough_map.py`, `rules/anb-rough-doc.md` | Posting to the ANB Rough Google Doc (TREE.md requires it; `dmw/` has no code for it yet). |
| `scripts/build_dmu.py`, `check_dmu.py`, `tasks/task-09-dmu/`, `data/name_overrides_dmu.json` | The internal Daily Market Update deck. `dmw/` has nothing for it. |
| `scripts/build_dmw.py`, `dmw_common.py`, `dmw_common_ar.py`, `mapcols.py`, `templates/`, `data/` | Needed by the files above and their tests. The templates here are older than `dmw/templates/`. |
| `rules/` (7 files) | Rules TREE.md has not fully replaced. TREE.md wins on any difference. |
| `tests/` | 78 tests for the kept files. |

Scripted fetchers stay reference-only while TREE.md says pages are read with Claude in Chrome.

## Running the tests

```bash
cd archive/dmw-run-v1 && python3 -m pytest -q
```

Needs python-pptx, openpyxl, lxml, python-docx, fonttools, numpy and pypdf.

## Masked values

Three values were replaced in every commit when this history was imported: the ANB Rough Doc ID
(`ANB_ROUGH_DOC_ID`), the team Drive folder ID (`TEAM_DRIVE_FOLDER_ID`) and the office PC name
(`OFFICE-PC`). Put the real values back locally before using a file that needs them.
