# anb-capital audit: hidden bugs, conflicting rules, leftovers (12 Dec 2026)

Report only. No fixes are suggested here; fixes come later, one PR per piece, after Saad's review.

- Repo and commit: saadxrehman0/anb-capital, main at 9c3422b (PR 39 and PR 40 are merged, so PR 39 is not pending any more).
- Scope: TREE.md, DECISION_LOG.md, SOURCES.csv, ARCHITECTURE.md, the stage prompts in dmw/ops/prompts, WRITERS.md, the runbooks and every run script (dmw/ops, dmw/news, dmw/output, dmw/audit, dmw/lib, dmw/readers, dmw/data, dmw/archive).
- Method: every TREE section read in full and compared with the code that runs it. Two checks were run, not just read:
  1. `dmw/data/update_companies.py` on a copy of companies.csv with a one-name change (finding B-01).
  2. The fictional whole-run test `bash dmw/tests/run_fictional.sh noresults` in the cloud, after installing matplotlib and python-pptx. It ran end to end except the Mac-only PowerPoint step. The decks reached the test Desktop with 3 slides, no PDFs and no Technicals.
- Severity:
  - Critical: corrupts the run's own data, or stops the whole edition.
  - High: a wrong figure or item reaches the deck, or a TREE rule is silently not applied.
  - Medium: wrong only in some cases, or it misleads whoever runs the system.
  - Low: stale text or a dead file, with no effect on the deck.
- What I did not check is listed in section 6.

## Summary

| Kind | Critical | High | Medium | Low | Total |
|---|---|---|---|---|---|
| 1. Code bugs | 1 | 7 | 8 | 1 | 17 |
| 2. Rules that conflict (with each other or with the code) | 0 | 4 | 12 | 3 | 19 |
| 3. Leftovers (superseded but not deleted) | 0 | 1 | 4 | 12 | 17 |
| 4. Rules with no traceable decision from Saad (not graded) | - | - | - | - | 13 |

---

## 1. Code bugs

**B-01. Critical. update_companies.py wipes companies.csv on every real run**
- Where: `dmw/data/update_companies.py:46`.
- Evidence: `w.writeheader(); w.writerows(rows)` sit inside the comment on that line. The file is opened for writing, which empties it, and nothing is written back.
- Reproduced on a copy: a one-name change turned companies.csv from 398 lines into 0 bytes. The history log was still appended.
- Effect: `read.md` step 5 runs this script every morning. companies.csv is the only ticker and Long Name source (R1, E3), so after the first real run every bullet name, ticker, results name and coverage match breaks.
- Main's companies.csv is still intact, so this has not run for real yet.

**B-02. High. D2 market-cap ranking never happens**
- Where: `dmw/news/rank.py:4`, `:19-20`.
- Evidence: rank.py reads a "Market Cap" column from `detailed-daily-close-extract.csv`. That extract has only `Code,Close` (checked in `dmw/audit/data/2026-12-10/`), and `read.md` tells Claude to copy that shape.
- Effect: the market-cap table is always empty. Every valued Corporate item falls to the "no Saudi market cap" branch and is ranked by raw SAR value. That is not D2's value divided by market cap.

**B-03. High. Saad's Desktop edits are overwritten**
- Where: `dmw/ops/dmw_run.py:97-112`, `dmw/output/desktop_copies.py`.
- Evidence: every deck step rebuilds the decks from scratch (run.sh, then pptx_fill) and replaces the Desktop file. The old file is moved to Desktop/Archive.
- What TREE A2b (lines 323-339) asks for: from 10:00 the run builds on Saad's file, never rebuilds, keeps his edits, and saves beside a locked file with "-run" in the name.
- Effect: none of that is in the code. An edit Saad makes on the Desktop file after 10:00 disappears from the live file at the next copy. It survives only in the Archive.

**B-04. High. Technicals are not in the 10:00 copy**
- Where: `dmw/ops/dmw_run.py:149`.
- Evidence: `finish_decks_mac.py` is called only inside `finals()`.
- What TREE asks for: R1.4 (line 142) and A2b put slides 4 and 5 into the 10:00 copy.
- Effect: Saad reviews the 10:00 decks without slides 4 and 5.

**B-05. High. Effort is never pinned or logged**
- Where: `dmw/ops/dmw_run.py:13`, `:75`.
- Evidence: the `claude -p` call passes `--model` but no effort setting. Nothing logs model or effort, and nothing refuses a stage on the wrong effort.
- What TREE asks for: R2 (line 146 on) pins every stage to low effort, logs it, and refuses any other setting.
- Also: the code comment says "medium effort", which conflicts with both TREE and the code (see C-01).

**B-06. High. B5 repeat test has only one past edition**
- Where: `dmw/archive/editions/` holds only `2026-12-06.csv`.
- Evidence: nothing in the run writes an edition file after it publishes (`grep archive/editions` finds only the seeder and the reader). TREE K3.4 (line 1083) says the run keeps its own copy of every final.
- Effect: the B5 test checks candidates only against 6 Dec, and the history DB now runs to 10 Dec. Items that ran on 7 to 10 Dec, and every live edition from now on, can run again.

**B-07. High. A tie or date problem crashes the whole build instead of giving a TK**
- Where:
  - `dmw/audit/build.py:56`: company % does not tie to Tadawul's 2 dp.
  - `build.py:97`: sector close differs from Tadawul.
  - `build.py:153`: Global bullet check fails.
  - `build.py:320`: more Corporate items than 8 slots.
  - `dmw/audit/append.py:42` and `:50`: a previous-close check fails, or a date already holds different values.
  - All of these run under `set -euo pipefail` in `dmw/audit/run.sh:12`.
- What TREE asks for:
  - B4.4: an untied company % is a TK plus a message to Saad.
  - E1: a wrong report date makes TASI figures TK.
  - K1.3: files go out on time.
- Effect: in code, one failed assert fails run.sh, so `decks()` returns before any deck is made, and `finals()` stops the same way. An ex-dividend day (the TREE's own example) leaves the run with no deck at all.

**B-08. High. Sector forward P/E can land on the wrong sector**
- Where: `dmw/audit/build.py:258`.
- Evidence: Excel rows 3 to 7 and their P/E cells fill table rows 4 to 8 by position. The rows themselves come from the CSV ranking. No check matches the Excel's row label to the sector shown in that row. A difference in the other columns is only written to the log (XDIFF).
- Effect: if Bloomberg's top 5 order differs from the CSV's, a P/E is printed against the wrong sector.

**B-09. Medium. A Nomu, REIT or late result turns the day into a results day**
- Where: `dmw/ops/dmw_run.py:131-135`.
- Evidence: `results_day()` is true if any `results-*.json` exists. A Nomu result, or one filed after 10:15, makes it a results day and moves the finish to 10:45. results.py itself would leave that filing out.

**B-10. Medium. REIT and fund results are not filtered out**
- Where: `dmw/news/results.py:34`.
- Evidence: the only filter is `market == 'Main'`. REITs trade on the Main Market.
- What TREE asks for: I1 (line 994) excludes REIT and fund results.

**B-11. Medium. The results cut-off is the time of the call, not the last sweep**
- Where: `dmw/ops/dmw_run.py:142`, `dmw/news/results.py:41`.
- Evidence: `finals()` passes `now()`, the time after the late stage ends. I1.3 sets the cut-off at the last sweep.
- Effect: a result filed between the last sweep and finals gets in.

**B-12. Medium. Room for Corporate is packed, not cut from the bottom**
- Where: `dmw/news/rank.py:66-76`.
- Evidence: a long item that does not fit goes to Left out, and a lower-ranked shorter item after it still goes in. Slot numbers keep counting the skipped items.
- What TREE asks for: H3.3 (line 964) says the lowest-ranked items go out.

**B-13. Medium. A missing Asia figure is treated as a closed market**
- Where: `dmw/lib/global_bullet.py:29`, `dmw/lib/edition.py:6`.
- Evidence: the code reads "an index missing = no session" and swaps MSCI Asia Pacific in.
- What TREE asks for: F4.3 and F4.4 (lines 868-870) say only the exchange holiday list means no session; otherwise the index is TK. No exchange holiday lists exist in the repo.

**B-14. Medium. The sales email cannot be redone**
- Where: `dmw/output/email_mb.py:89`.
- Evidence: the script stops if "EMAIL MB YYYYMMDD.docx" already exists.
- What TREE asks for: A2b fixed action 5 (line 352) says any change after the final checks redoes the PDFs and the sales email.

**B-15. Medium. Tie-out checks the web page, with the build's own formulas**
- Where: `dmw/audit/build.py:61-64`, `dmw/ops/dmw_run.py:146`.
- Evidence:
  - The tie-out runs on `index.html`. The PPTX that goes out is changed after that by insert_news, insert_results and the finishing step, and none of that is checked.
  - build.py runs check_slots' own `perf()` code with `exec`, so the cards and Index Performance are checked with the same formulas that made them.
  - Company tables, results change and consensus variance are not covered.
- What TREE asks for: B4.6 asks for every calculated slot in the deck to be recomputed.

**B-16. Medium. No report-date check on the English reports**
- Where: `dmw/audit/append.py`, `dmw/audit/build.py`.
- Evidence: no code compares the English Detailed Daily or Daily Financial Indicators date with the market date. Only the Arabic report is checked (`build_ar.py` line 96, an assert). The Daily Financial Indicators report is not read at all.
- Also: `run_day.py:8` says a date mismatch "stops the run". No code does that.

**B-17. Low. A refreshed news extract counts twice in the archive**
- Where: `dmw/readers/save_extract.py`, `dmw/audit/archive.py`, `dmw/news/sweep.py`.
- Evidence: a second read of the same page is saved as `-2`, `-3` and so on. archive.py and sweep.py read every file.
- Effect: archive.csv rows are doubled, and candidates.csv lists the same item twice. B3 duplicates are left to Claude.

## 2. Rules that conflict (with each other, or with the code that runs them)

**C-01. High. Effort: low or medium?**
- TREE R2.1 (line 146) says low effort.
- The project instructions (Saad, 8 Dec) default to medium effort.
- The `dmw_run.py:13` comment says medium.
- No effort is actually passed (see B-05).

**C-02. High. Last sweep time has four values**
- Glossary (line 27) and A2b: news every minute from 10:00, last sweep at 10:15, or 10:30 on a results day.
- J1 (line 1051): last sweep at 10:00, or 10:10.
- J2 (line 1057): headline check at 10:14 (10:29).
- K heading and K1.1 (lines 1061, 1064): checks at 10:09 (10:20), which is before the last sweep.
- The code runs the late stage at 10:15 or 10:30.

**C-03. High. What happens when a page will not open**
- R3.3 (line 159): 3 tries a minute apart, then skip and alert.
- A2b fixed action 3 (line 348): retry every 5 minutes until the last sweep.
- E1 and B2: message Saad at once.
- `read.md:21`: "retry once" then TK, and in the same prompt, 3 tries a minute apart.

**C-04. High. Is the Asia lede re-read?**
- A2b (line 295) says the Asia sentence is read once at 9:30 and never re-read.
- F2 (line 832) says a TK lede gets one retry at the next set of decks.

**C-05. Medium. Two news paths into the deck**
- `build.py:310-326` reads `dmw/audit/data/<market>/news-items.csv` (the 13 Dec hand drafts). It puts 2 Corporate items on slide 1 and up to 6 on slide 2, and crashes above 8.
- The run uses `dmw/news/<edition>/items.csv`, then picks.csv (rank.py, filled by room), then insert_news.py, which overwrites the same cells.
- Both are live, and the 10 Dec data folder already holds news-items.csv.

**C-06. Medium. Browser: Claude in Chrome or the built-in browser?**
- R3.1 and B4.4 say Claude in Chrome on the Mac.
- These say the built-in browser:
  - SOURCES.csv "how read" column (every Tadawul and site row, for example line 2).
  - The sweep.py docstring.
  - The append.py and append_global.py docstrings.
  - RUNBOOK-mac.md:26.
  - save_extract.py.
- This is health check C8, still half open.

**C-07. Medium. Sector figures are described three ways**
- E1.3 line 701 says the market summary tiles are copied, "calculates nothing".
- E1.3 sector bullet and B4.4 say sector 1D and YTD are computed from the CSV.
- B4.4 line 466 still has a fallback "only when Indices Performance no longer shows that session".
- SOURCES.csv line 5 says "1D % ties to Tadawul".
- The code computes 1D and YTD from the CSV and asserts only the close.

**C-08. Medium. Who supplies International and Regional rows**
- A2.4 (line 223) says Saad's Excel brings International, Regional, Commodities, Rates and sector P/E "all of it in one go".
- The A2 intro (line 180), A2.1 and SOURCES.csv give most International and Regional rows to Yahoo and the exchange sites.
- This is health check C6, still half open.

**C-09. Medium. Last Close decimals**
- B4.2 (line 426) says every Last Close on slide 3 is shown at one decimal.
- A2.1 (line 211) says Interest Rates Last Close is shown at 2 decimals, and build.py prints SOFR at 2.

**C-10. Medium. "Calculations B4 allows" is still counted as three**
- I2.3 (line 1012) still says "one of the three calculations B4 allows".
- B4.4 lists many more. This is health check C2, not fully fixed.

**C-11. Medium. Saad's review window**
- G1 and G3 (line 933) say 9:35 to 10:00.
- A2b says 9:30 to 10:00.

**C-12. Medium. Office PC or Mac?**
- The run moved to the Mac (A2b, 10 Dec 10:04 PM). These still name the office PC:
  - The glossary "Office-PC test" (line 93).
  - The Times OPEN line (123).
  - H5 (986).
  - "PC sleeps" in fixed action 4 (350).
- RUNBOOK-windows.md, preflight.py:4 and RUNBOOK-mac.md:37 still give the PC the PowerPoint step.

**C-13. Medium. The economic calendar sources**
- L3.2 and L3.6 use GASTAT, the IMF release calendar and SAMA first prints for Saudi rows and their Prior.
- `read.md:18` reads only Tadawul, Argaam and investing.com.

**C-14. Medium. No evening calendar stage**
- A2b (line 276) and L1 (line 1113): the Argaam calendar is saved at 9 PM the night before.
- There is no evening job in launchd and no evening stage in dmw_run.py.

**C-15. Medium. "Only reads extracts" vs yfinance**
- R3.5 (line 163): Claude reads each page itself, with no unattended page scripts.
- A2.6 (line 233) and run.sh: yfinance pulls Yahoo with no page read.

**C-16. Medium. Market summary page is a source but nothing reads it**
- E1.3 (line 704) reads it at 7:15. `read.md` never opens it, and no script uses it.

**C-17. Low. Shanghai or CSI 300?**
- `asia.md:6` names "Shanghai" for Asia.
- F4 and global_bullet.py use CSI 300.

**C-18. Low. Economic types named after sources that are not news sources**
- C2.2 (line 564) names SAMA monthly data and GASTAT as Economic types.
- B2 (line 395) bans SAMA and GASTAT as news sources.
- They can only arrive through Argaam, Zawya or Arab News, and the TREE does not say so.

**C-19. Low. Triage order list**
- The C triage order list (line 496 on) does not show the paid press release test, which C1.16 and WRITERS.md run first.

## 3. Leftovers: superseded code, prompts or files still in the repo

**L-01. High. dmw/ARCHITECTURE.md is stale throughout**
- It describes a 9:10 start, the built-in browser, the PC finishing, "C2 to C6 open" and "scheduler not built".
- The 11 Dec 12:20 AM clean-up in DECISION_LOG says most of that was fixed. The file says the Doc is the master.

**L-02. Medium. RUNBOOK-mac.md (whole file) and RUNBOOK-windows.md (whole file)**
- Both carry the old split: 9:10 start, built-in browser, "No PowerPoint step here", PC copies at 9:30.
- `pull_finals.ps1:5` clones to Desktop\ANB Capital - DMW\anb-capital, but RUNBOOK-windows.md:12 clones to %USERPROFILE%\anb-capital.

**L-03. Medium. build.py hand-read Yahoo branches**
- Where: `dmw/audit/build.py:179-186`, `:210-221`.
- Evidence: two branches fill International rows straight from the old hand-read files (`yahoo-international-extract.json`, `yahoo-us-msci-commod-extract.json`). They skip append_global's previous-close test.
- Also: the 10 Dec one-off notes in the comments.

**L-04. Medium. append_global.py docstring line 24**
- It still says a differing filled cell "stops the run". Saad's 10 Dec 11:25 PM card replaced that, and the code follows the card.

**L-05. Medium. dmw/archive/tadawul/2026-12-06/*.html**
- Two saved Tadawul pages. TREE says pages are never kept (glossary "Archive"). Nothing reads them.

**L-06. Low. dmw/data/sector_short_names.csv**
- TREE says "no longer used". The `charts.py:3` docstring still names it.

**L-07. Low. TREE A2c line 245 names the wrong chart script**
- It names `dmw/audit/2026-12-09-charts-v2.py` as the chart script. The run uses `dmw/audit/charts.py`.

**L-08. Low. One-off 9 Dec audit scripts with hard-coded 8 Dec figures**
- `dmw/audit/2026-12-09-charts.py`, `-charts-v2.py`, `-nomu-index-performance.py`, `-sector-tables.py`, `-tasi-frame.py`.
- The sector-tables script has hard-coded 8 Dec closes.
- Also `dmw/audit/data/tasi-2024-12-19_2026-12-08.json`.

**L-09. Low. Stale TK reasons in build.py**
- `dmw/audit/build.py:166`: chart names "Mapping.xlsx appendix Preferred sector".
- `build.py:173`: "A2.3 Yahoo coverage is OPEN".
- Both are written into every fill log.

**L-10. Low. Stale TK reasons in build_ar.py**
- `dmw/audit/build_ar.py:8`, `:92`, `:203`: "TREE has no Arabic wording rule yet". The Arabic deck rule exists since 10 Dec.

**L-11. Low. Out-of-date code comments**
- `run_day.py:8`: says a mismatch stops the run (see B-16).
- `finish_decks_mac.py:5` and `finish_decks.py`: cite "A2b step 8", which no longer exists.
- `check_slots.py:18-19`: defaults to /home/claude/... and 8 Dec.

**L-12. Low. build.py puts a deleted template row back on every run**
- Where: `dmw/audit/build.py:28-32`.
- Evidence: it puts back the 9 Dec deleted Event row r8 each run, instead of the template holding it.

**L-13. Low. TREE "Not branches" closing paragraph**
- Line 1188: "style files come into this repo with the scripts, one at a time". The style now lives in the scripts.

**L-14. Low. TREE leftover OPEN items for the PC**
- "set at the first office-PC test" items: Zawya time zone (line 123), Reuters quote pages (F4), name width (H5). The office PC is no longer the run machine.

**L-15. Low. Docstrings say "Usage (office PC)"**
- `dmw/readers/yahoo_pull.py`.
- `dmw/output/finish_decks.py` ("NOT YET RUN").

**L-16. Low. dmw/lessons/old-files archive JSONs**
- name_overrides, template_spec, cal_wording and the rest. Nothing reads them, and H5 says name_overrides is retired.
- Kept as archive by design (ARCHITECTURE). Listed only so Saad can decide.

**L-17. Low. Extra "-pass" extracts in the 10 Dec data folder**
- `dmw/audit/data/2026-12-10/*-pass.json` (4 files). archive.py writes them into archive.csv beside the real extracts.

## 4. Rules with no traceable decision from Saad

Checked against DECISION_LOG.md and the inline "(Saad, date)" tags. A rule whose only trace is a section heading date, or a code comment, is listed. This list says only that the origin is not written down. It does not say the rule is wrong.

| ID | Rule | Where | What is missing |
|---|---|---|---|
| T-01 | Every stage at **low** effort | TREE R2.1 | Log has only the R2 heading "(Saad, 6 Dec)" and the Fable reason; nothing on "low". Conflicts with the project rule (medium). |
| T-02 | Corporate room = 1,300 / 5,400 characters, 115 per calendar row, 160 per extra results row, 13 results rows on slide 1 | `dmw/news/rank.py:36-45` | Not in TREE or the log; Claude's estimate from history. |
| T-03 | Corporate bullet length 36-93 words, EN opens with Long Name + Bloomberg ticker, source tag forms | `dmw/news/WRITERS.md`, `writers.py` | WRITERS.md cites "Saad's 8 Dec marks"; nothing in DECISION_LOG. TREE has the name + ticker rule only for the TASI bullet (E3). |
| T-04 | Fallback Reuters copies at gvwire.com and virginiabusiness.com | TREE F2.2 (line 827) | Not in the log. |
| T-05 | ANB itself sits with "the rest" in results order | TREE I4 (line 1042) | Not in the log. |
| T-06 | Sales email results sentence forms "from 234 past emails" | TREE K5.1 | Log K5 says no past emails existed (checked 8 Dec); the 234-email source is not logged. |
| T-07 | Zawya items treated as Riyadh time by default | `dmw/news/sweep.py:44` | TREE marks Zawya's time zone OPEN. |
| T-08 | Tolerances: previous close within 0.06 (Yahoo, sites) or 1 in 100,000 (Excel, FRED); 0.005 on Tadawul closes; 0.1 point on a filing's % | `append_global.py`, `append.py:41`, `results.py` | Not in TREE or the log. |
| T-09 | More than 20 company changes in a day stops the update | TREE E1.4 | Inline "(Saad, 10 Dec)" covers the line, but the log has no entry. |
| T-10 | "A sweep does not start until the previous one ends" (first live week) | TREE A2b line 360 | Not in the log. |
| T-11 | Sector "1D % ties to Tadawul" check | SOURCES.csv line 5 | Not in TREE. |
| T-12 | Fixed right axis 0 to 20 SAR bn on the TASI chart | TREE A2c.1 | Only "designs learned from the team graphs"; the scale is not logged. |
| T-13 | Heartbeat every 5 minutes, one automatic restart | TREE A2b fixed action 4 | Old-tree text, not in the log, and not in the code. |

## 5. Health check re-check (dmw/ARCHITECTURE.md IDs, against main 9c3422b)

| ID | ARCHITECTURE says | Now | Note |
|---|---|---|---|
| C1 | Fixed | Partly | The rule is fixed; 6 Dec pages still in dmw/archive/tadawul (L-05). |
| C2 | Open | Partly | E1, I3 fixed; I2.3 still "three" (C-10). |
| C3 | Open | Partly | Code computes from the CSV; E1.3 line 701, B4.4 line 466 and SOURCES.csv still disagree (C-07). |
| C4 | Open | Fixed | H3.4 now says no font shrinks. |
| C5 | Open | Fixed in code | charts.py uses table names; stale texts remain (L-06, L-09). |
| C6 | Open | Partly | H1 points to SOURCES.csv; A2.4 still says the Excel carries everything (C-08). |
| C7 | Fixed | Fixed, at risk | companies.csv is the only ticker source, and B-01 can wipe it. |
| C8 | Open | Partly | R3 and B4.4 fixed; SOURCES.csv and the docstrings still say built-in browser (C-06). |
| C9 | Open | Rule fixed, code missing | No English report-date check (B-16). |
| B1 | Fixed | Fixed | |
| B2 | Open | Fixed | A2.3 no longer OPEN; only build.py's log text still says so (L-09). |
| B3 | Fixed | Fixed | |
| K1 | Fixed | Fixed | Consensus layout still OPEN (I3). |
| K2 | Fixed | Fixed | |
| K3 | Fixed | Partly | Tie-out does not check the PPTX, company tables or results (B-15). |
| K4 | Fixed | Fixed | Doubles from "-2" extracts (B-17). |
| K5 | Fixed | Fixed | |
| K6 | Open | Closed by rule change | R3 no longer has a Chrome-script fallback. |
| K7 | Fixed | Broken | B-01. |
| K8 | Open | Fixed | TREE A2 last line. |
| U1 | Partly | Partly | Still OPEN: Zawya time zone, Reuters quote pages, P/E and DY source, consensus layout, name-width test. |
| U2 | Partly | Partly | Now built: scheduler (launchd), news writers, rank, late stage, inbox. Still missing: effort pin (B-05), heartbeat (T-13), "-run" and Saad's-edit detection (B-03), exchange holiday lists (B-13), evening calendar (C-14), per-edition archive (B-06). |
| U3 | Fixed | Fixed | |
| F1 | Fixed | Fixed | |
| F2 | Fixed | Fixed | |
| F3 | Partly | Built, but two paths | C-05. |
| F4 | Partly | Partly | Consensus layout open; REIT and cut-off issues (B-10, B-11). |
| F5 | Fixed | Broken again | Seed only; nothing writes later editions (B-06). |
| F6 | Fixed | Fixed | |
| F7 | Fixed | Fixed | inbox_push.py and dmw-runs. |

## 6. What this audit did not check

- dmw/history scripts beyond the README: import_finals, reader, tagging, the apply_* scripts and type_page. The history DB itself was not re-validated.
- Most of pptx_fill.py, pptx_to_sheet.py and build_ar.py. The global-table half of check_slots.py. bloomberg_excel.py's cell map and yahoo_pull.py beyond their headers. preflight.py beyond its header. install.ps1. The backtest scripts.
- The 52 CSVs' contents. Only the headers and one extract were checked.
- The templates and fonts.
- Saad's Mac and the office PC: the PowerPoint steps, launchd, Claude in Chrome. Nothing was run on them.
- The fictional test was run once (no-results day). The results, morning, sitedown and inbox scenarios were not run.
- The stage prompts were read as text. Whether Claude follows them in a live run was not tested.

## 7. The most likely way this report is wrong

- A finding read from code may be handled somewhere I did not read. B-02 and B-06 were checked by searching the whole repo. B-08 depends on the Excel's row order, which I did not compare against a real day.
- For a finding to be wrong, another script would have to add the market cap column or write edition files. My searches found none.
- Section 4 says only that an origin is not written down. Saad may have approved some of these in chat without a log entry.

## 8. Follow-up checks (Saad, 12 Dec 11:54 PM PKT: "check" the items in section 6)

What was run and passed:

| Check | Result |
|---|---|
| Fictional whole run, scenarios results, morning, sitedown, inbox (plus noresults earlier) | All 5 reach the test Desktop and the dmw-runs branch; results day switches at the right step; Saad's inbox change is applied and logged; the site-down alert is raised. Exit 1 on morning and sitedown comes from the test script's own last line (no changes-done.txt), not the run. |
| Results table in the decks (results, morning) | "Results Announcements" band on slide 1; rows in I4 order; EN names = Tadawul trading names (history: 603 of 610 rows). |
| EN vs AR figures (K2) on the fictional decks | Every figure on slides 1 to 3 is the same in both decks. |
| pptx_fill slot placement | 350 slots written per deck, 0 not placed, in every scenario. |
| History DB labels rebuilt with apply_hand.py on a copy | item_types, item_unconfirmed, item_flags, edition_flags, items and calendar identical before and after (row hashes). |
| History DB integrity | 106 editions, 15 Jul to 10 Dec; every edition has items; no item without a section; 2 Economic items in every edition; no duplicate text in one edition; 7 Corporate items untyped (README says 10 held back). |
| Market CSVs (31) | Sorted, no duplicate dates, no row-width errors, no Friday or Saturday rows, no 2026 Tadawul session missing, every sector has the same 2026 dates as TASI. |
| companies.csv and coverage | 397 codes, no duplicate codes or tickers, no blank name or ticker on a Main Market row; all 39 coverage symbols match. |

New findings:

**C-20. Medium. Arabic results names differ from the history**
- Where: `dmw/output/insert_results.py:147`.
- Code: the Arabic deck uses "Short Name - Arabic" (for example "الرياض").
- History DB: 542 of 604 Arabic results rows use "Long Name - Arabic" (for example "بنك الرياض"); 13 use the short name.
- TREE I4 says only "Tadawul trading name" (English).

**C-21. Medium. Is the history DB signed off?**
- dmw/history/README.md ends "Not signed off yet: waiting on Saad's 5-date spot check".
- TREE rules (L3, L4, E3, F2, F5, K5 and others) are settled "from the history DB".

**C-22. Low. P/E and DY chart box**
- TREE A2c.2: the chart box is left empty until a source exists.
- `dmw/audit/pptx_fill.py:120-122` draws a yellow "TK" picture in it.

**D-01. Low. companies.csv has never been updated by the daily step**
- companies_history.csv has only its header, and "Saudi Exchange Last Check" dates are from October.
- 8270 (Buruj) is a Main Market row but is not in the 10 Dec Detailed Daily (273 codes).

**D-02. Low. TASI valuation gaps**
- No row for 8 Dec. The 3 Dec 1Y and 2Y values look swapped (flagged 10 Dec, not changed).

**D-03. Low. Stale columns the deck does not use**
- KSA 10Y is unchanged on 36 of its last 40 values; Fed Funds Upper and Lower on all 40. No source names them, and append_global never writes them.

Still not checked, and why:

- Saad's Mac and the office PC (launchd, PowerPoint for Mac, Claude in Chrome, pull_finals.ps1): this needs his device, which is his call.
- The history round-trip against the original decks: the decks are on the work drive, which the run and this thread do not read.
- Live behaviour of the stage prompts: this can only be seen in a live run.
