# anb-dmw

The ANB Daily Market Watch (DMW) run: the code, rules and data that produce the daily English and Arabic
decks, their PDFs and the sales email. It runs on one team laptop, a MacBook or a Windows laptop, and
starts by itself at 7:15 PKT, Sunday to Thursday.

## Start here

| You want to | Read |
|---|---|
| Set up a laptop (first time, or a new machine) | [`dmw/docs/SETUP.md`](dmw/docs/SETUP.md) |
| Know what happens each morning and what to do when something fails | [`dmw/docs/DAILY.md`](dmw/docs/DAILY.md) |
| Know a rule (what goes in the deck, from where, in what words) | [`dmw/decision-tree/TREE.md`](dmw/decision-tree/TREE.md). It is the authority: where anything else differs, TREE.md wins |
| Understand how the parts fit together | [`dmw/docs/ARCHITECTURE.md`](dmw/docs/ARCHITECTURE.md) |
| Find a file | The map below, then the `README.md` inside each folder |

## Quick start

On a Mac type `python3`; on Windows type `python`.

```bash
python3 -m pip install -r requirements.txt
```

```bash
python3 dmw/ops/preflight.py run
```

```bash
python3 dmw/ops/schedule.py install run
```

The first installs the packages, the second checks the laptop and prints a fix for anything missing, the
third puts the 7:15 start on the laptop's own scheduler. Do the full steps in `dmw/docs/SETUP.md` first.

## Map

```
README.md              this page
requirements.txt       Python packages the run needs
requirements-dev.txt   the same plus pytest, for the tests
.github/workflows/     the tests GitHub runs on every pull request (Linux, Windows, macOS)
dmw/                   the live run
  docs/                guides: SETUP, DAILY, ARCHITECTURE, past audits
  decision-tree/       TREE.md (the rules) and DECISION_LOG.md (who decided what, when)
  ops/                 the run itself: the daily script, its clock, the scheduler installer, the machine check
    prompts/           one instruction file per step that Claude carries out
  readers/             saves what was read from each source (Tadawul, Yahoo, FRED, the Bloomberg Excel)
  build/               turns saved reads into the page: CSV rows, charts, EN and AR pages, the number check, the decks
  news/                collects, ranks and places the news and the results table
  output/              the PowerPoint finish (slides 4 and 5, PDFs), the sales email, the Desktop copies
  lib/                 shared rules in code: dates, number format, names, bullets, Mac/Windows differences
  dashboard/           a local page with one button per section, for re-running a section by hand
  data/                reference data: market CSVs, company list, holidays, coverage list, source list
  extracts/            what the run read, one folder per market date
  past-editions/       the news of past editions, for the "did this already run" test
  history/             a database of 106 published editions, corrected, with a register of every correction
  templates/           the deck, page and email templates
  fonts/               the two brand fonts
  tests/               the tests
archive/               not used by the daily run: the first build (dmw-run), kept for reference
```

Branches: `main` is the code and the run's data. `dmw-runs` holds each day's finished files and the
analyst's inbox files (`runs/<edition>/`); the run pushes to it and it is never merged.
`pre-prune-2026-12` is the repo as imported in December 2026, before unused files were deleted.

## Test

```bash
python3 -m pip install -r requirements-dev.txt
```

```bash
python3 dmw/tests/run_all.py
```

This runs the whole edition eight times with made-up data and a stand-in for Claude (about 12 minutes;
add `--quick` for a 2-minute check). Nothing reaches GitHub, the Desktop or `~/dmw-work`. The same tests
run on every pull request.

## Private material

This repo is private. It holds licensed fonts (`dmw/fonts/`), Bloomberg-sourced figures, the coverage
list and past editions. Do not make it public or copy those files elsewhere.
