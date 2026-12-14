# anb-dmw

The ANB Daily Market Watch (DMW) run: the code, rules and data that produce the daily English and
Arabic decks, PDFs and the sales email.

## Where things are

| Path | What it is |
|---|---|
| `dmw/` | The live run. Start with `dmw/ARCHITECTURE.md`. |
| `dmw/decision-tree/TREE.md` | The rules. Every script follows it; where anything else differs, TREE.md wins. `DECISION_LOG.md` has the reasons. |
| `dmw/ops/` | The run itself (`dmw_run.py`), its prompts, and the Mac and office PC install scripts and runbooks. |
| `dmw/data/`, `dmw/history/` | Market CSVs, the company list, and the database of past editions. |
| `dmw/tests/` | Tests for the run. |
| `legacy/dmw-run/` | The first build, kept for reference only. See its README. |

Branches: `main` is the code. `dmw-runs` holds each day's finals and Saad's inbox files
(`runs/<edition>/`); the run pushes to it and it is never merged. `pre-prune-2026-12` is the repo
as imported in December 2026, before dead files were deleted.

## Set up

Mac (runs the edition): follow `dmw/ops/RUNBOOK-mac.md`. In short:

```bash
pip3 install --user -r requirements.txt
```

```bash
zsh dmw/ops/mac/install.sh
```

```bash
python3 dmw/ops/preflight.py
```

Office PC (copies the finals): follow `dmw/ops/RUNBOOK-windows.md`.

## Test

```bash
pip3 install -r requirements-dev.txt
```

```bash
python3 dmw/tests/run_all.py
```

This runs the whole edition five times with made-up data and a stand-in for Claude (about
6 minutes). Nothing reaches GitHub, the Desktop or `~/dmw-work`. The same tests run on every
pull request.

## Private material

This repo is private. It holds licensed fonts (`dmw/fonts/`), Bloomberg-sourced figures, the
coverage list and past editions. Do not make it public or copy those files elsewhere.
