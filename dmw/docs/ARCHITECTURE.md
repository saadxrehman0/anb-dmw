# DMW architecture

Updated 14 Dec 2026 (evening: any-laptop run, folder READMEs). Describes anb-dmw main: the repo that joins anb-capital and dmw-run
(run data saved to main). PR numbers up to 69 in this file and in the code are anb-capital's; that repo is the archive.
The live version with drawn diagrams, which people can edit and comment on, is the Claude Doc
"DMW architecture": https://claude.ai/artifact/8wfSqLSBWwveYHSEzSTYyd
This file is a copy kept next to the code. When they differ, update this file from the Doc.
The 12 Dec code audit (dmw/docs/audits/2026-12-12-code-audit.md, PR 41) has the full list of open findings (B, C, L, T, D IDs).

## Summary

The whole run is on one run machine, a team MacBook or Windows laptop (dmw/docs/SETUP.md; dmw/lib/machine.py holds the differences).
The machine's scheduler (dmw/ops/schedule.py) starts dmw/ops/dmw_run.py at 7:15 PKT on run days. Each stage is a
`claude -p` call (prompts in dmw/ops/prompts) that reads pages with Claude in Chrome and saves extracts;
scripts then append the CSVs, build EN and AR, run the tie-out, fill the decks, add news and results, add Saad's
Technicals, make the PDFs and the sales email Word file, and copy everything to the Desktop. Finals are pushed
to branch dmw-runs (runs/<edition>/); the run's own data (market CSV rows, company list, the day's reads, news files,
archive) then goes to main as one "Run data <edition>" commit (save_data in dmw_run.py); a section button, a single step, a catch-up or a run that stopped saves the same way when it ends (save_after). A second machine may copy the finals to its Desktop (pull_finals.py, 10:15 to
10:50) and is the backup for PowerPoint. Saad's files (Bloomberg Excel, Technicals, changes) reach the run through
the project chat: dmw/ops/inbox_push.py saves them to dmw-runs runs/<edition>/inbox/, and the run picks them up
every minute.

Every stage runs Opus 5.5 at medium effort; any other model or effort is refused with an ALERT. All calendars,
Argaam included, are read at 7:15 (no 9 PM job). Zawya article times are read as UTC from the page source. A heartbeat
is written every 5 minutes and the run restarts itself once after a crash; dmw/ops/watchdog.py (launchd, every 5
minutes) restarts a stalled run once, then sends one ALERT. News has one path: items.csv, rank.py, insert_news.py.

Still not built: the Key Constituents read (the fast Tadawul read does not pull that table, so update_companies.py
raises an ALERT and new listings and renames are missed), any scripted fallback reader (TREE R3.6), HKEX, SSE and NYSE holiday lists (B-13; JPX is in), Arabic twin rewrite when Saad edits only
English (K2, an ALERT for now). Health check: 30 problems, 27 fixed, 3 partly (U1, U2, F4).

## Daily flow

Red (`:::bad`) marks a box with an open problem on main.

```mermaid
flowchart TD
  T0["launchd on the Mac, 7:15<br/>dmw_run.py + timeline.py"]
  S1["Tadawul<br/>Detailed Daily EN and AR, Indices Performance, Nomu, Daily Financial Indicators"]
  S2["Yahoo, exchange sites, Investing.com<br/>global and regional indices, Bahrain, Oman, Morocco"]
  S3["Saad's files via the project chat<br/>Bloomberg Excel, Technicals EN and AR, changes<br/>inbox_push.py to dmw-runs inbox"]
  S4["News and calendars<br/>Tadawul, Argaam, Zawya, Arab News; Reuters newsletters (Gmail); GASTAT calendar"]
  X["Stages: claude -p with prompts read, news, asia, news_live, late<br/>Claude in Chrome on the Mac; save_extract.py writes dmw/extracts/(date)"]
  D1["Market CSVs<br/>append.py, append_global.py, bloomberg_excel.py, yahoo_pull.py"]
  D2["companies.csv<br/>update_companies.py"]
  D3["History DB<br/>finals 15 Jul to 10 Dec; settles wording"]
  D4["Archive<br/>archive.py per day; past_items.py for repeats, editions/"]
  N["News<br/>sweep.py, items.csv written by Claude (WRITERS.md, writers.py check), rank.py, results.py"]
  B["Build EN and AR, slides 1 to 3<br/>run.py: build.py, build_ar.py, charts.py, lib/fmt.py"]
  C["check_slots.py tie-out<br/>artifact slots, decks and results"]
  O2["Decks<br/>pptx_fill.py, insert_news.py, insert_results.py, finish_decks.py (Technicals, PDFs)"]
  O3["Sales email and Desktop<br/>email_mb.py, desktop_copies.py (Saad's edits kept)"]
  P["Push finals to dmw-runs<br/>a second machine: pull_finals.py copies to its Desktop"]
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
  W1["Claude in Chrome reads<br/>save_extract.py"] --> E["Source extracts<br/>dmw/extracts/(date)"]
  E --> W2["append.py<br/>never overwrites a date"] --> T["TASI, Nomu, 22 sector CSVs"]
  E --> W3["append_global.py<br/>Excel, Yahoo, sites; blanks only"] --> G["Global, regional, commodities, FX, rates, TASI valuation CSVs"]
  E --> W4["update_companies.py<br/>every Sunday run"] --> CO["companies.csv + companies_history.csv"]
  W5["Saad"] --> CV["data/coverage.csv"]
  W6["lib/history.py correct<br/>every change in fixes/register.csv"] --> H["dmw_history.sqlite<br/>read only through lib/history.py"]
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
| Read all markets, fill slides 1 to 3 | 7:15 to 7:35 | same | stage read, run.py |
| Decks to the Desktop | 7:45, 8:30 | same | decks(): pptx_fill, insert_news, desktop_copies |
| News checks | 8:00, 9:00 | same | stage news, rank.py |
| Asia sentence | 9:30 | same | stage asia |
| Saad reviews, sends his files and changes | 9:30 to 10:00 | same | Saad (project chat, inbox) |
| Decks with Saad's files | 10:00 | same | decks_files (with Technicals) |
| News every minute, items written as found | 10:00 to 10:15 | 10:00 to 10:30 | stage news_live |
| Late news, finals, PDFs, email, push | 10:15 to 10:20 | 10:30 to 10:35 | finals() |
| A second machine copies the finals | from 10:15 | same | pull_finals.py |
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
| dmw/data/coverage.csv | The coverage list | Saad | News and results order | D2, I4 |
| dmw/extracts/(date) | Source extracts per market date | Stages via save_extract.py | append*, build.py, archive.py | E1, L, A2 |
| dmw/build | run.py, append.py, append_global.py, archive.py, charts.py, build.py, build_ar.py, check_slots.py, pptx_fill.py | Claude | run.py, dmw_run.py | A2c, B4.6, E, L |
| dmw/lib | machine.py (Mac/Windows differences), fmt.py, edition.py, tasi_bullet.py, global_bullet.py, ar_calendar.py, text_fit.py, perf.py, bbg_sheet.py, results_rules.py, names.py (file names) | Claude | build, checks, writers | B4.6, A1, E3, F, H5 |
| dmw/readers | bloomberg_excel.py, yahoo_pull.py, fred_pull.py (SOFR), save_extract.py, tadawul_js/ + tadawul_save.py (fast Tadawul read) | Claude | Stages, append_global.py | A2, R3.5 |
| dmw/news | sweep.py, writers.py + WRITERS.md, rank.py, results.py, insert_news.py; (edition)/ items, picks, results | Stages and scripts | decks(), email_mb.py | B, C, D, H3, I, J |
| dmw/output | finish_decks.py (picks finish_decks_mac.py or finish_decks_windows.py), insert_results.py, email_mb.py, desktop_copies.py, keep_edits.py | Claude | dmw_run.py | H3, I, K |
| dmw/ops | dmw_run.py (run, push to dmw-runs, save_data to main), timeline.py, run_day.py, sections.py, watchdog.py, prompts/, schedule.py + start.py (launchd or Task Scheduler), pull_finals.py, inbox_push.py, whatsapp_files.py, preflight.py | Claude | The machine's scheduler | A1, A2b, R2, R3 |
| dmw/dashboard | server.py, build_dashboard.py, panel.html/css/js: the section buttons page (127.0.0.1:8765) | Claude | Saad, in Chrome | A2b |
| dmw/templates | EN artifact template, v2 PPTX templates, Results templates, email template | Claude | build.py, pptx_fill.py, email_mb.py | H, K |
| dmw/history | dmw_history.sqlite (106 corrected editions), schema.sql, fixes/ (register of corrections) | lib/history.py correct | Only through lib/history.py: repeat check, writers, Arabic calendar, backtests | B5, L3, L4, AR rule |
| dmw/past-editions | past_items.py, write_edition.py, editions/, sweeps.csv (the per-day archive.csv is in dmw/extracts/(date)) | write_edition.py, sweep.py | Repeat test | B5 |
| dmw/fonts | anb Apercu TTFs | One-off | Every run machine | H |
| dmw/tests | run_all.py (everything, one result), run_fictional.py (whole-run test), fake_claude.py, results_fictional.py, test_keep_edits.py, test_catch_up.py, test_ar_text.py, test_reuters_clause.py, test_machine.py | Claude | CI on every pull request | None |
| dmw/docs | SETUP.md, DAILY.md, this file, audits/2026-12-12-code-audit.md | Claude | People | None |
| archive/dmw-run-v1 | The first build (dmw-run repo), kept for reference and as the R3.6 fallback source | Archive | Nothing in the run | R3.6 |

## TREE map

| Section | What it decides | Code that enforces it | State |
| --- | --- | --- | --- |
| R. Whole run | No team files (R1), Opus 5.5 medium (R2), Claude in Chrome on the Mac (R3) | prompts; dmw_run.py pins model and effort; heartbeat, watchdog.py | Built |
| A1, A2b. Run day and schedule | Days off, 7:15 start, two timelines, working on Saad's file | edition.py, timeline.py, dmw_run.py, launchd; keep_edits.py (Saad's-file merge) | Built |
| A2, A2c. Data and charts | Source per row, chart designs | append*, bloomberg_excel.py, yahoo_pull.py, charts.py | Built |
| B. Collecting news | Window, sources, duplicates, number sources, repeats | sweep.py, prompts, fmt.py, past_items.py; Zawya times as UTC | Built |
| C. Triage | Out list, exceptions, sections | prompts news.md, writers.py check | Built (Claude judges) |
| D. Ranking | Economic by topic; Corporate: coverage-list companies first, then largest SAR value (no market cap) | rank.py | Built |
| E. TASI bullet | Sources, companies and sector, wording bands | build.py, tasi_bullet.py, check_slots.py | Built |
| F. Global bullet | Coverage, Reuters lede, figures, order, holidays | global_bullet.py, prompts asia.md; holidays.csv (JPX) | Built, HKEX/SSE/NYSE lists missing |
| G. The pick | No pick card, Saad edits in review | None needed | Rule only |
| H. Decks | Overlap, room, carry-over, name width | build.py, pptx_fill.py, insert_news.py, text_fit.py | Built |
| I. Results | Filings, figures, consensus, row order | results.py, insert_results.py | Built |
| J. Late news | During run vs after last sweep | prompts late.md, news_live.md | Built |
| K. Finals | Checks, Arabic twin, files, times, sales email | check_slots.py (artifact, decks, results), finish_decks.py, email_mb.py, desktop_copies.py | Built, K2 twin not |
| L. Calendars | Dates, events, row wording | build.py, build_ar.py, ar_calendar.py; all calendars read at 7:15 | Built |

## Rule health check

The 30 problems found on 10 Dec against main b074f3e. Status on main b351453, after PRs 42 to 52:

| ID | Status on main b351453 | Fixed by |
| --- | --- | --- |
| C1 | Fixed | PR 48 |
| C2 | Fixed | PR 48 |
| C3 | Fixed; market summary page is only a TASI close cross-check | PRs 48, 52 |
| C4 | Fixed | |
| C5 | Fixed | PR 48 |
| C6 | Fixed | PR 48 |
| C7 | Fixed | PR 42 |
| C8 | Fixed | PR 48 |
| C9 | Fixed | PR 43 |
| B1, B3 | Fixed | |
| B2 | Fixed | PR 48 |
| K1, K2, K5, K8 | Fixed (K2 Arabic rewrite still an ALERT only) | |
| K3 | Fixed | PR 49 |
| K4 | Fixed | PR 45 |
| K6 | Rule changed again 14 Dec: a scripted reader may be the fallback after the R3.3 tries (TREE R3.6); none is built yet | |
| K7 | Fixed | PR 42 |
| U1 | Partly: P/E and DY source, consensus layout, name width. Zawya time (UTC) and Reuters copies (removed) fixed | PR 52 |
| U2 | Partly: HKEX, SSE, NYSE holiday lists. Effort pin, heartbeat, watchdog, 7:15 calendars, Saad's-edit merge, edition archive, JPX holidays fixed | PRs 45, 47, 50, 52 |
| U3, F1, F2, F6, F7 | Fixed | |
| F3 | Fixed: one news path (items.csv) | PR 52 |
| F4 | Partly: consensus layout | PR 44 |
| F5 | Fixed | PR 45 |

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
| K4 | Glossary "Archive" | TREE wants CSV with source, page, time and value. dmw/extracts holds mixed JSON, CSV and TXT extracts without that form. |
| K5 | R1, A2c.3, H | Mapping.xlsx and the PPTX templates sit in dmw/lessons/old-files (archive), but charts.py, build_ar.py and pptx_fill.py read them as live run files. |
| K6 | R3.3 | No Chrome fallback script in the repo. |
| K7 | E1.4 | Fixed 22 Dec 2026: every Sunday run updates companies.csv from Tadawul's index pages and daily reports. |
| K8 | Data | The Household & Personal Products CSV has 59 blank closes from before the index existed (gap 23). Today's edition is not affected. |

### Unfinished

| ID | Rules | Problem |
| --- | --- | --- |
| U1 | Files, A2b, I3, K3, Times, F4, A2.2, A2c.2, H5 | 11 OPEN lines: drop folder, input and output file names, Bloomberg sheet and columns, Zawya time zone, Reuters quote pages, P/E and DY source, and the name-width test. |
| U2 | R2, A1, A2b, B1 to B3, B5, C, D, I, J, K2, K3, K5 | Not built: scheduler and 9:10 start, model pinning, heartbeat, news sweeps, triage, ranking, results, late news, Arabic twin check, Desktop copies and archive folders, PDFs, sales email, news Doc, Saad's-edit detection, messages to Saad, and the holiday lists (Tadawul and the exchanges in F4). |
| U3 | A2, F4 | PR 19 (Yahoo reader fix) is pending. yahoo_pull.py is not called by run.py. |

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
