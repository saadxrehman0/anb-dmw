# DMW architecture

Updated 13 Dec 2026 (audit L-01). Describes main at 9c3422b; fixes in open draft PRs 42 to 50 are marked "pending".
The live version with drawn diagrams, which people can edit and comment on, is the Claude Doc
"DMW architecture": https://claude.ai/artifact/8wfSqLSBWwveYHSEzSTYyd
This file is a copy kept next to the code. When they differ, update this file from the Doc.
The 12 Dec code audit (dmw/audit/2026-12-12-code-audit.md, PR 41) has the full list of open findings (B, C, L, T, D IDs).

## Summary

The whole run is on Saad's Mac. launchd starts dmw/ops/dmw_run.py at 7:15 PKT on run days. Each stage is a
`claude -p` call (prompts in dmw/ops/prompts) that reads pages with Claude in Chrome on the Mac and saves extracts;
scripts then append the CSVs, build EN and AR, run the tie-out, fill the decks, add news and results, add Saad's
Technicals, make the PDFs and the sales email Word file, and copy everything to the Mac Desktop. Finals are pushed
to branch dmw-runs (runs/<edition>/). The office PC only copies the finals to its Desktop (pull_finals.ps1, 10:15 to
10:50) and is the backup for PowerPoint. Saad's files (Bloomberg Excel, Technicals, changes) reach the run through
the project chat: dmw/ops/inbox_push.py saves them to dmw-runs runs/<edition>/inbox/, and the Mac picks them up
every minute.

Still not built on main: effort pin (B-05), heartbeat (T-13), evening calendar job (C-14), HKEX, SSE and NYSE
holiday lists (B-13), Arabic twin rewrite when Saad edits only English (K2). Pending in PRs 42 to 50: companies.csv
wipe (B-01), run safety (B-07, B-16), results rules, news ranking and per-edition archive (B-02, B-06), Technicals in
the 10:00 copy (B-04), JPX holidays, deck tie-out (B-15), Saad's Desktop edits kept (B-03).

## Daily flow

Red (`:::bad`) marks a box with an open problem on main.

```mermaid
flowchart TD
  T0["launchd on the Mac, 7:15<br/>dmw_run.py + timeline.py"]
  S1["Tadawul<br/>Detailed Daily EN and AR, Indices Performance, Nomu, Daily Financial Indicators"]
  S2["Yahoo, exchange sites, Investing.com<br/>global and regional indices, Bahrain, Oman, Morocco"]
  S3["Saad's files via the project chat<br/>Bloomberg Excel, Technicals EN and AR, changes<br/>inbox_push.py to dmw-runs inbox"]
  S4["News and calendars<br/>Tadawul, Argaam, Zawya, Arab News; Reuters newsletters (Gmail); GASTAT calendar"]
  X["Stages: claude -p with prompts read, news, asia, news_live, late<br/>Claude in Chrome on the Mac; save_extract.py writes dmw/audit/data/(date)"]
  D1["Market CSVs<br/>append.py, append_global.py, bloomberg_excel.py, yahoo_pull.py"]
  D2["companies.csv<br/>update_companies.py (B-01 wipe, fix pending PR 42)"]:::bad
  D3["History DB<br/>finals 15 Jul to 10 Dec; settles wording"]
  D4["Archive<br/>archive.py per day; past_items.py for repeats (B-06, fix pending PR 45)"]:::bad
  N["News<br/>sweep.py, items.csv written by Claude (WRITERS.md, writers.py check), rank.py, results.py"]
  B["Build EN and AR, slides 1 to 3<br/>run.sh: build.py, build_ar.py, charts.py, lib/fmt.py"]
  C["check_slots.py tie-out<br/>artifact slots; decks and results pending PR 49 (B-15)"]
  O2["Decks<br/>pptx_fill.py, insert_news.py, insert_results.py, finish_decks_mac.py (Technicals, PDFs)"]
  O3["Sales email and Desktop<br/>email_mb.py, desktop_copies.py (Saad's edits kept: pending PR 50)"]
  P["Push finals to dmw-runs<br/>office PC pull_finals.ps1 copies to its Desktop"]
  T0 --> X
  S1 & S2 & S3 & S4 --> X
  X --> D1 & D2 & D4 & N
  D1 & D2 & D3 & D4 --> B
  N --> O2
  B --> C --> O2 --> O3 --> P
  classDef bad stroke:#d33,stroke-width:2px
```

## Data stores

```mermaid
flowchart LR
  W1["Claude in Chrome reads<br/>save_extract.py"] --> E["Source extracts<br/>dmw/audit/data/(date)"]
  E --> W2["append.py<br/>never overwrites a date"] --> T["TASI, Nomu, 22 sector CSVs"]
  E --> W3["append_global.py<br/>Excel, Yahoo, sites; blanks only"] --> G["Global, regional, commodities, FX, rates, TASI valuation CSVs"]
  E --> W4["update_companies.py<br/>daily"] --> CO["companies.csv + companies_history.csv"]
  W5["Saad"] --> CV["anb_coverage.csv"]
  W6["import_finals.py + labels, flags"] --> H["dmw_history.sqlite"]
  E --> W7["archive.py"] --> AR["archive.csv per day"]
  N1["sweep.py + Claude"] --> IT["dmw/news/(edition)/items.csv, picks.csv, results.csv"]
  T & G & CO & E --> R1["build.py, build_ar.py, charts.py, check_slots.py"]
  H --> R4["lib bullets, ar_calendar, writers.py examples"]
  CV --> R5["results order (I4)"]
  AR & IT --> R6["past_items.py repeat test (B5)"]
```

## Run timeline (dmw/ops/timeline.py, PKT, all on the Mac)

| Step | No-results day | Results day | Code |
| --- | --- | --- | --- |
| Read all markets, fill slides 1 to 3 | 7:15 to 7:35 | same | stage read, run.sh |
| Decks to the Desktop | 7:45, 8:30 | same | decks(): pptx_fill, insert_news, desktop_copies |
| News checks | 8:00, 9:00 | same | stage news, rank.py |
| Asia sentence | 9:30 | same | stage asia |
| Saad reviews, sends his files and changes | 9:30 to 10:00 | same | Saad (project chat, inbox) |
| Decks with Saad's files | 10:00 | same | decks_files (Technicals pending PR 46) |
| News every minute, items written as found | 10:00 to 10:15 | 10:00 to 10:30 | stage news_live |
| Late news, finals, PDFs, email, push | 10:15 to 10:20 | 10:30 to 10:35 | finals() |
| Office PC copies the finals | from 10:15 | same | pull_finals.ps1 |
| Saad checks | 10:20 to 10:25 | 10:35 to 10:40 | Saad |
| Saad sends | 10:25 to 10:30 | 10:40 to 10:45 | Saad |

A results day is one where any check found a result by 10:15.

## Repo map

| Folder | What it holds | Who writes it | Who reads it | TREE rules |
| --- | --- | --- | --- | --- |
| dmw/decision-tree | TREE.md (rules), DECISION_LOG.md (reasons) | Claude, merged on Saad's OK | Every script, by rule number | All |
| dmw/data/SOURCES.csv | One row per slide row: source, how read, check, who decided | Claude with Saad | Stages, build | A2 |
| dmw/data/market | 31 CSVs | append.py, append_global.py | charts.py, build.py, check_slots.py | B4.4, A2c |
| dmw/data/companies*.csv | Company master and dated changes | update_companies.py | build.py, tasi_bullet.py, writers, results | E3, R1 |
| dmw/coverage | anb_coverage.csv | Saad | Results order | I4 |
| dmw/audit/data/(date) | Source extracts per market date | Stages via save_extract.py | append*, build.py, archive.py | E1, L, A2 |
| dmw/audit (scripts) | run.sh, append.py, charts.py, build.py, build_ar.py, check_slots.py, pptx_fill.py, backtests | Claude | run.sh, dmw_run.py | A2c, B4.6, E, L |
| dmw/lib | fmt.py, edition.py, tasi_bullet.py, global_bullet.py, ar_calendar.py, text_fit.py | Claude | build, checks, writers | B4.6, A1, E3, F, H5 |
| dmw/readers | bloomberg_excel.py, yahoo_pull.py, save_extract.py | Claude | Stages, append_global.py | A2, R3.5 |
| dmw/news | sweep.py, writers.py + WRITERS.md, rank.py, results.py, insert_news.py; (edition)/ items, picks, results | Stages and scripts | decks(), email_mb.py | B, C, D, H3, I, J |
| dmw/output | finish_decks_mac.py (Mac), finish_decks.py (PC backup), insert_results.py, email_mb.py, desktop_copies.py | Claude | dmw_run.py | H3, I, K |
| dmw/ops | dmw_run.py, timeline.py, run_day.py, prompts/, mac/ (launchd), pc/ (pull_finals), inbox_push.py, preflight.py, runbooks | Claude | launchd, Task Scheduler | A1, A2b, R2, R3 |
| dmw/templates | EN artifact template, v2 PPTX templates, email template and samples | Claude | build.py, pptx_fill.py, email_mb.py | H, K |
| dmw/history | dmw_history.sqlite, import and label scripts | Claude, Saad's calls | Rules from history, writers, backtests | L3, L4, AR rule |
| dmw/archive | archive.csv per day, past_items.py, seed_from_history.py, editions/ (pending PR 45) | archive.py, push step | Repeat test | B5 |
| dmw/fonts | anb Apercu TTFs | One-off | Mac and PC installs | H |
| dmw/tests | run_fictional.sh (whole-run test), fake_claude.py, results_fictional.py | Claude | Before merges | None |
| dmw/lessons, dmw/reviews | Old dmw-run notes and files; review reports | Archive | Nothing in the run | None |

## TREE map

| Section | What it decides | Code that enforces it | State |
| --- | --- | --- | --- |
| R. Whole run | No team files (R1), Opus 5.5 low (R2), Claude in Chrome on the Mac (R3) | prompts; effort not pinned (B-05) | Partly built |
| A1, A2b. Run day and schedule | Days off, 7:15 start, two timelines, working on Saad's file | edition.py, timeline.py, dmw_run.py, launchd; Saad's-file merge pending PR 50 | Built, B-03 pending |
| A2, A2c. Data and charts | Source per row, chart designs | append*, bloomberg_excel.py, yahoo_pull.py, charts.py | Built |
| B. Collecting news | Window, sources, duplicates, number sources, repeats | sweep.py, prompts, fmt.py, past_items.py | Built; B5 archive pending PR 45 |
| C. Triage | Out list, exceptions, sections | prompts news.md, writers.py check | Built (Claude judges) |
| D. Ranking | Economic by topic, Corporate by value vs market cap | rank.py | Built; market cap pending PR 45 |
| E. TASI bullet | Sources, companies and sector, wording bands | build.py, tasi_bullet.py, check_slots.py | Built |
| F. Global bullet | Coverage, Reuters lede, figures, order, holidays | global_bullet.py, prompts asia.md; holiday file pending PR 47 | Built, HKEX/SSE/NYSE lists missing |
| G. The pick | No pick card, Saad edits in review | None needed | Rule only |
| H. Decks | Overlap, room, carry-over, name width | build.py, pptx_fill.py, insert_news.py, text_fit.py | Built |
| I. Results | Filings, figures, consensus, row order | results.py, insert_results.py; rules pending PR 44 | Built |
| J. Late news | During run vs after last sweep | prompts late.md, news_live.md | Built |
| K. Finals | Checks, Arabic twin, files, times, sales email | check_slots.py (decks pending PR 49), finish_decks_mac.py, email_mb.py, desktop_copies.py | Built, K2 twin not |
| L. Calendars | Dates, events, row wording | build.py, build_ar.py, ar_calendar.py; evening job not built (C-14) | Partly built |

## Rule health check

The 30 problems found on 10 Dec against main b074f3e. Status from the 12 Dec audit re-check (main 9c3422b), with the
fixes now in draft PRs:

| ID | Status on main 9c3422b | Pending fix |
| --- | --- | --- |
| C1 | Partly: 6 Dec pages still in dmw/archive/tadawul | PR 48 deletes them |
| C2 | Partly: I2.3 still says "three" | PR 48 |
| C3 | Partly: E1.3, B4.4 and SOURCES.csv disagree | PR 48 |
| C4 | Fixed | |
| C5 | Fixed in code; stale texts | PR 48 |
| C6 | Partly: A2.4 says the Excel carries everything | PR 48 |
| C7 | Fixed, at risk from the companies.csv wipe | PR 42 |
| C8 | Partly: SOURCES.csv and docstrings | PR 48 |
| C9 | Rule fixed, code missing | PR 43 |
| B1, B3 | Fixed | |
| B2 | Fixed; build.py log text stale | PR 48 |
| K1, K2, K5, K8 | Fixed | |
| K3 | Partly: no deck, company or results tie-out | PR 49 |
| K4 | Fixed; doubles from "-2" extracts | PR 45 |
| K6 | Closed by rule change (no Chrome-script fallback) | |
| K7 | Broken (B-01) | PR 42 |
| U1 | Partly: Zawya time zone, Reuters quote pages, P/E and DY source, consensus layout, name width | Saad |
| U2 | Partly: effort pin, heartbeat, Saad's-edit detection, holiday lists, evening calendar, per-edition archive | PRs 45, 47, 50; rest wait for Saad's calls |
| U3, F1, F2, F6, F7 | Fixed | |
| F3 | Built, two news paths (C-05) | Saad's call |
| F4 | Partly: consensus layout, REITs, cut-off | PR 44 |
| F5 | Broken again: nothing writes later editions | PR 45 |

The original 10 Dec findings follow, unchanged, for the record.

### Conflicts: two rules disagree

| ID | Rules | Problem |
| --- | --- | --- |
| C1 | Glossary "Archive" vs E1 "Other rules", "Files the run may open" | The glossary (10 Dec) keeps values as CSV and never the pages. E1 says every saved page is kept for good, and the files list still names saved Tadawul and quote pages. |
| C2 | E1, I2.3, I3 vs B4.4, A2.1 | E1, I2 and I3 each say "one of the three calculations B4 allows". B4.4 lists eight kinds, and A2.1 adds regional %∆ and YTD and rate bps, which B4.4 does not list. |
| C3 | E1.3 vs B4.6 | E1.3 copies sector 1D and YTD "as printed" (Tadawul's 2 dp) and shows them at 1 dp. B4.6 forbids re-rounding a printed figure. Companies were moved to computed in B4.4, but sectors were not. check_slots.py recomputes sectors from the CSVs. |
| C4 | H3.4 vs H5.2 | H3.4 shrinks the Results table font to fit. H5.2 says text is never shrunk to fit. |
| C5 | A2c.3 vs H5.3 | The YTD chart uses Mapping.xlsx "Preferred sector" short names. The slide 3 tables use Tadawul names with two short forms. The same sector can show two names on one slide. |
| C6 | H1 vs SOURCES.csv (Bahrain) and A2.4 | H1 says the only overlap is Yahoo vs Bloomberg, and Bloomberg wins. SOURCES.csv says the Bahrain exchange site wins over Bloomberg. A2.4 says the Excel carries all of International and Regional, which overlaps rows that A2.1 gives to Yahoo and exchange sites. |
| C7 | R1 vs E3 | R1 takes tickers from Mapping.xlsx, updated by a monthly Bloomberg list. E3 takes them from dmw/data/companies.csv. That makes three sources and no rule on which wins. |
| C8 | B4.4 vs R3 | B4.4 says TASI rows come "through a Chrome script". R3 (10 Dec) makes the built-in browser primary and a Chrome script only the fallback. |
| C9 | E1 "Market date check" vs E1.3 | E1 sets TASI figures to TK if a report's date is not the previous session. E1.3 says there is no tile check because the date is set at the pull. |

### Bad or unclear rules

| ID | Rules | Problem |
| --- | --- | --- |
| B1 | E1.4, glossary "Market summary page" | They say the Key Constituents table is on the market summary page. The 10 Dec audit (gap 17) found it on Indices Performance instead. |
| B2 | A2.3, A2 last OPEN | Still marked OPEN (which rows Yahoo covers, each element's source), though A2.1 and SOURCES.csv now answer both. |
| B3 | F2.1 | Says to read Reuters newsletters in Gmail but names no tool for it. The sender addresses are still unknown. |

### Broken: rule exists, code or data missing

| ID | Rules | Problem |
| --- | --- | --- |
| K1 | A2.4, I3, A2b step 6 | No reader for Saad's Bloomberg Excel, and its sheet and columns are OPEN. 144 global table slots and 10 sector P/E slots stay TK, plus MSCI, commodities, SAIBOR, Lebanon and consensus. |
| K2 | A2, B4.4 | append.py adds rows to TASI, Nomu and the 22 sectors only. The Global indices, Regional, Commodities, FX, rates and TASI valuation CSVs stop at 8 Dec. |
| K3 | B4.6 | check_slots.py checks the cards, Index Performance, sector tables and the TASI bullet opening. It does not recompute regional, commodity, rate or Global bullet figures, though B4.6 says every calculated slot. |
| K4 | Glossary "Archive" | TREE wants CSV with source, page, time and value. dmw/audit/data holds mixed JSON, CSV and TXT extracts without that form. |
| K5 | R1, A2c.3, H | Mapping.xlsx and the PPTX templates sit in dmw/lessons/old-files (archive), but charts.py, build_ar.py and pptx_fill.py read them as live run files. |
| K6 | R3.3 | No Chrome fallback script in the repo. |
| K7 | E1.4 | No code or source keeps companies.csv current (new listings, renames). Gap 17 is still open. |
| K8 | Data | The Household & Personal Products CSV has 59 blank closes from before the index existed (gap 23). Today's edition is not affected. |

### Unfinished

| ID | Rules | Problem |
| --- | --- | --- |
| U1 | Files, A2b, I3, K3, Times, F4, A2.2, A2c.2, H5 | 11 OPEN lines: drop folder, input and output file names, Bloomberg sheet and columns, Zawya time zone, Reuters quote pages, P/E and DY source, and the name-width test. |
| U2 | R2, A1, A2b, B1 to B3, B5, C, D, I, J, K2, K3, K5 | Not built: scheduler and 9:10 start, model pinning, heartbeat, news sweeps, triage, ranking, results, late news, Arabic twin check, Desktop copies and archive folders, PDFs, sales email, news Doc, Saad's-edit detection, messages to Saad, and the holiday lists (Tadawul and the exchanges in F4). |
| U3 | A2, F4 | PR 19 (Yahoo reader fix) is pending. yahoo_pull.py is not called by run.sh. |

### Flow breaks: a step whose input nothing produces

| ID | Step | Missing input |
| --- | --- | --- |
| F1 | Build, slide 3 global tables | Bloomberg values and the global CSV rows (K1, K2) |
| F2 | Global bullet (F2) | The Reuters lede. global_bullet.py only composes and checks. |
| F3 | Corporate and Economic sections (C, D, H3) | News items. No sweep produces them. |
| F4 | Results table (I) | Results filings and consensus |
| F5 | Repeat test (B5) | The run's own archive of past editions. Seeding from the history DB is not built. |
| F6 | Every source read (E1, L, A2) | Reads are done by Claude by hand in the built-in browser, then saved. Nothing hands a page to the scripts on its own. |
| F7 | Data part 2 at 9:35 (A2b step 6) | The Technicals PPT and the Excel have no drop folder, so nothing picks them up. |
