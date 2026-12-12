# DMW architecture

Updated 10 Dec 2026, 10:30 PM PKT (PRs 19 to 27; 27 open). The health check findings are against main at b074f3e.
The live version with drawn diagrams, which people can edit and comment on, is the Claude Doc
"DMW architecture": https://claude.ai/artifact/8wfSqLSBWwveYHSEzSTYyd
This file is a copy kept next to the code. When they differ, update this file from the Doc.

## Summary

The run now goes end to end on the Mac: page reads → market CSVs (Tadawul, global, regional) →
charts → EN and AR build → tie-out → PPTX → Technicals slides 4 and 5 → PDFs → Word sales email →
dated Desktop copies. The office PC pulls the finals at 10:20 and is the backup. Still missing: the
9:10 scheduler and the news writers (triage, ranking, bullet text). Of the 30 problems the rule
health check found, 16 are fixed, 4 are partly fixed and 10 are open:

| Kind | Found | Fixed | Partly | Open | Worst one still open |
| --- | --- | --- | --- | --- | --- |
| Conflicts | 9 | 2 | 0 | 7 | Sector % is "copied as printed" (E1.3), but B4.6 forbids re-rounding a printed figure (C3) |
| Bad or unclear rules | 3 | 2 | 0 | 1 | A2 still marks answered questions OPEN (B2) |
| Broken | 8 | 6 | 0 | 2 | No Chrome fallback script (K6) |
| Unfinished | 3 | 1 | 2 | 0 | Scheduler, triage, ranking and bullet writers not built (U2) |
| Flow breaks | 7 | 5 | 2 | 0 | Sweeps find news, but nothing yet triages, ranks or writes it (F3) |
| Total | 30 | 16 | 4 | 10 | |

## Daily flow

Every box now has code tested on 10 Dec. Red (`:::bad`) would mark a box with an open problem; none is left.
The news box feeds sweep.py and results.py, but the writers that turn news into bullets are not built yet.

```mermaid
flowchart TD
  S1["Tadawul<br/>Detailed Daily, sectors, Nomu; EN and AR pages"]
  S2["Yahoo, FRED, sites<br/>global and regional indices, SOFR, Bahrain, Oman<br/>K2, U3 fixed (PR 21)"]
  S3["Saad's files (Claude app chat)<br/>Bloomberg Excel, Technicals PPT<br/>K1, F7 fixed (PR 21, 22)"]
  S4["News, calendars<br/>Argaam, Reuters (Gmail), SAMA, GASTAT, investing.com<br/>sweep.py, results.py (PR 23)"]
  X["Read and extract, one page at a time<br/>Claude reads each page in the built-in browser;<br/>save_extract.py writes every read to dmw/audit/data<br/>F6, B1 fixed (PR 22)"]
  D1["Market CSVs<br/>31 series; append.py, append_global.py"]
  D2["companies.csv<br/>update_companies.py daily (K7, C7 fixed)"]
  D3["History DB<br/>100 finals, Jul to Dec; settles wording rules"]
  D4["Archive<br/>archive.csv per day, past editions (K4, F5, C1 fixed)"]
  B["Build EN and AR, slides 1 to 3<br/>build.py, build_ar.py, charts.py, lib/fmt.py"]
  C["check_slots.py: the publish stops on any mismatch<br/>cards, Index Performance, sector and global tables, TASI opening, Global bullet<br/>K3 fixed (PR 22)"]
  O1["Artifact, EN and AR<br/>run.sh steps 4 to 6"]
  O2["PPTX decks<br/>pptx_fill.py; slides 4, 5 by finish_decks_mac.py<br/>tested 10 Dec (PR 26); PC = backup"]
  O3["PDFs, Desktop copies, sales email<br/>PDFs on the Mac, email_mb.py, desktop_copies.py<br/>tested 10 Dec (PR 26, 27)"]
  S1 & S2 & S3 & S4 --> X
  X --> D1 & D2 & D3 & D4
  D1 & D2 & D3 & D4 --> B
  B --> C
  C -- all pass --> O1 & O2 & O3
  classDef bad stroke:#d33,stroke-width:2px
```

## Data stores

Only the results row order (I4) has no code yet.

```mermaid
flowchart LR
  W1["Claude, built-in browser reads<br/>save_extract.py"] --> E["Source extracts<br/>dmw/audit/data/(date)"]
  E --> W2["append.py<br/>never overwrites a date"] --> T["TASI, Nomu, 22 sectors CSVs"]
  E --> W3["append_global.py<br/>Excel, Yahoo, sites; blanks only"] --> G["7 global CSVs"]
  E --> W4["update_companies.py<br/>daily, Key Constituents"] --> CO["companies.csv"]
  W5["Saad"] --> CV["anb_coverage.csv"]
  W6["import_finals.py + apply_* labels, flags"] --> H["dmw_history.sqlite"]
  E --> R1["build.py, build_ar.py"]
  T --> R1 & R2["charts.py"] & R3["check_slots.py"]
  G --> R1 & R3
  CO --> R1
  CV --> R5["Results row order<br/>I4 not built (U2)"]:::bad
  H --> R4["lib bullets, calendar wording"]
  classDef bad stroke:#d33,stroke-width:2px
```

## Run timeline (TREE A2b, normal day, PKT, all on the Mac)

| Step | Time | State |
| --- | --- | --- |
| Scheduler starts the run | 9:10 | Not built |
| Stages: TASI, Global, calendars | 9:10 to 9:27 | Partly built |
| News and results sweeps | 9:10 to 10:00 | Partly built (sweep.py, results.py) |
| Builder fills EN and AR | 9:27 to 9:30 | Built |
| Copy 1 to the Desktop | 9:30 to 9:35 | Built (desktop_copies.py) |
| Saad reviews, sends his files | 9:35 to 10:00 | Saad's own step (files in the Claude app chat) |
| Copy 2 with Technicals | 10:00 to 10:05 | Built (finish_decks_mac.py) |
| Last news sweep | 10:00 to 10:09 | Partly built |
| Results-day test | 10:05 | Partly built |
| Final checks (K1) | 10:09 to 10:15 | Partly built |
| Finals, PDFs, sales email | 10:15 to 10:20 | Built (finish_decks_mac.py, email_mb.py) |
| Office PC pulls the finals | 10:20 | Copy step to build with the scheduler |
| Saad's final review, saves | 10:20 to 10:30 | Saad's own step |

A results day moves the last sweep to 10:10 and finals to 10:35.

New folders since b074f3e: dmw/output (finish, email, Desktop copies), dmw/news (sweeps, results),
dmw/ops (preflight, runbooks), dmw/fonts. Templates moved to dmw/templates; dmw/lessons is archive only.
The Repo map and TREE map below still show main at b074f3e.

## Repo map

| Folder | What it holds | Who writes it | Who reads it | TREE rules |
| --- | --- | --- | --- | --- |
| dmw/decision-tree | TREE.md (the rulebook, sections R and A to L), DECISION_LOG.md (reasons and history) | Claude, merged on Saad's OK | Every script, by rule number | All |
| dmw/data/SOURCES.csv | One row per slide row: source, how read, check before use, who decided | Claude with Saad | Readers, build | A2 |
| dmw/data/market | 31 CSVs: TASI, Nomu, 22 sectors, Global indices, Regional indices, Commodities, FX, US rates, KSA rates, TASI valuation | audit/append.py (TASI, Nomu, sectors only) | charts.py, build.py, check_slots.py | B4.4, A2c |
| dmw/data/companies*.csv | Company master (Code, Long Name, Bloomberg ticker) and dated changes | data/build_companies.py (one-time seed from Mapping.xlsx) | build.py, tasi_bullet.py | E3, R1 |
| dmw/coverage | anb_coverage.csv, Saad's ANB-covered list | Saad | Results order (not built) | I4 |
| dmw/audit/data/(date) | Source reads per market date: Detailed Daily EN and AR, Indices Performance, Nomu, calendar, Yahoo, FRED | Claude, by hand in the built-in browser | append.py, build.py | E1, L, archive |
| dmw/audit (scripts) | run.sh (6 steps), append.py, charts.py, build.py, build_ar.py, check_slots.py, pptx_fill.py, pptx_to_sheet.py, backtests | Claude | run.sh | A2c, B4.6, E, L |
| dmw/audit/(edition) | Per-edition fill logs, gaps, studies | build.py, Claude | Saad | Evidence |
| dmw/lib | fmt.py (round once), edition.py (dates), tasi_bullet.py, global_bullet.py, ar_calendar.py | Claude | build.py, build_ar.py, checks | B4.6, A1, F1, E3, F2 to F6, AR rule |
| dmw/readers | yahoo_pull.py (Yahoo rows with previous-close check); fix in PR 19 (pending) | Claude | Not yet wired into run.sh | A2, F4 |
| dmw/templates | dmw-en-template.html (empty EN artifact) | Claude | build.py | H |
| dmw/history | dmw_history.sqlite (106 finals, 15 Jul to 10 Dec), import, round-trip check, labels, flags | Claude, Saad's calls | Rules settled from history, L3, ar_calendar, backtests | L3, L4, AR rule |
| dmw/archive/tadawul | 6 Dec seed pages (Detailed Daily, Daily Financial Indicators) | One-off | Nothing | E1 |
| dmw/lessons | Old dmw-run notes, v2 PPTX templates, Mapping.xlsx and old style files | Archive | pptx_fill.py, build_ar.py, charts.py still read the templates and Mapping.xlsx | R1, H |
| dmw/reviews | Fable reviews 1 to 4 and cleanup | Review runs | Saad | None |

## TREE map

Of the 13 rule sections, only E and L have working code. A, B, H and K have some, and F has a
composer with no lede source. R, C, D, G, I and J are rules only.

| Section | What it decides | When | Code that enforces it | State |
| --- | --- | --- | --- | --- |
| R. Whole run | No team files (R1), Opus 5.5 low only (R2), built-in browser first (R3) | Always | None | Rules only |
| A1, A2b. Run day and schedule | Friday, Saturday and holidays off. 9:10 start, 9:27 stop, copies at 9:30 and 10:00, finals by 10:20 (10:35 on results days) | Before and during | lib/edition.py (dates only) | Rules only |
| A2, A2c. Slide 1 and 3 data and charts | Source per row (SOURCES.csv), chart designs | 9:10 to 9:27 | append.py, charts.py, readers/yahoo_pull.py | Partly built |
| B. Collecting news | Window, source order, duplicates, number sources (B4), repeats | Sweeps every 10 min from 9:10 | lib/fmt.py and check_slots.py for B4.6 and B4.7 only | B4 built, B1 to B3 and B5 not |
| C. Triage | Out list, exceptions, Economic or Corporate, red line, war | Each sweep | None | Rules only |
| D. Ranking | 2 Economic by topic, Corporate groups by value against market cap | Each sweep | None | Rules only |
| E. TASI bullet | Sources, companies and sector, wording bands | 9:10 to 9:27 | build.py, lib/tasi_bullet.py, check_slots.py, backtest_ar_bullet.py | Built |
| F. Global bullet | Day coverage, Reuters lede, index figures, small moves, order | 9:10 to 9:27 | lib/global_bullet.py (composer and checks), backtests | Composer built, no lede or Asia reader |
| G. The pick | No pick card, Saad edits in review | 9:35 to 10:00 | None | Rules only |
| H. Decks | Overlap winner, room, carry-over, name width | Build | build.py, build_ar.py, pptx_fill.py | Partly built |
| I. Results | Which filings, figures, consensus, row order | 10:05 to 10:20 | None | Rules only |
| J. Late news | During run vs after last sweep | 10:00 to 10:29 | None | Rules only |
| K. Finals | Checks, Arabic twin, file locations, delivery times, sales email | 10:09 to 10:35 | check_slots.py (part of K1) | Mostly not built |
| L. Calendars | Which dates, events and releases, row wording | Evening before and 9:10 | build.py, build_ar.py, lib/ar_calendar.py; reads by hand | Built, reads by hand |

## Rule health check

30 problems against main b074f3e. The tables below keep the original findings. Status on
10 Dec, 10:30 PM PKT:

| ID | Status | Where |
| --- | --- | --- |
| C1 | Fixed | Archive keeps values as CSV, never pages (PR 22) |
| C2 to C6, C8, C9 | Open | Wait for Saad's call |
| C7 | Fixed | companies.csv is the only ticker source (PR 22) |
| B1 | Fixed | Key Constituents named on Indices Performance (PR 22) |
| B2 | Open | A2 OPEN lines not yet cleaned |
| B3 | Fixed | Reuters senders and the Gmail connector named in F2.1 (PR 22) |
| K1, K2 | Fixed | bloomberg_excel.py, append_global.py; TASI P/E from the Excel (PR 21, 22) |
| K3 | Fixed | check_slots.py recomputes the global tables and Global bullet figures (PR 22) |
| K4 | Fixed | archive.py writes archive.csv per day (PR 22) |
| K5 | Fixed | Templates in dmw/templates, sector short names in dmw/data (PR 22) |
| K6 | Open | No Chrome fallback script |
| K7 | Fixed | update_companies.py (PR 22) |
| K8 | Open | Household & Personal Products blank closes before the index existed |
| U1 | Partly | Drop folder, file names, output names and Bloomberg layout settled; Zawya time zone, Reuters quote pages, P/E and DY source, name width and consensus layout still open |
| U2 | Partly | Built: sweeps, results, PDFs, sales email, Desktop copies, archive, preflight. Not built: scheduler, model pinning, heartbeat, triage, ranking, writers, late news, Arabic twin check, holiday lists |
| U3 | Fixed | yahoo_pull.py runs with run.sh --live on the Mac (PR 19, 21) |
| F1, F2, F5, F6, F7 | Fixed | Global rows, Gmail ledes, seeded archive, save_extract.py, files via the Claude app chat (PR 21, 22) |
| F3 | Partly | sweep.py writes candidates; triage, ranking and writers not built |
| F4 | Partly | results.py builds rows; the consensus layout waits for the first Excel that has it |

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
