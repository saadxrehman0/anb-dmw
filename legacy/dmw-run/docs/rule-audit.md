# Rule audit: decisions traced to code (6 Dec 2026)

Every rule Saad has given (project memory, rules/, the anb-dmw-daily skill format), the exact place that enforces it, and its state on main `324d156` before this PR. `scripts/preflight.py` re-checks every row at each run start and in S0 (orchestrator/rule_trace.json); a broken hard rule stops the run before any stage.

Why the Global format slipped (R33): the 3 Dec Reuters-fidelity rule got a checker (check_lede.py); the house format, written only as examples in task-05 and global-tasi.md, got none. Every format rule now has a mechanical check that runs beside the fidelity check, and both must pass.

| # | Rule | Said | Before (main 324d156) | Enforced by now |
|---|---|---|---|---|
| R01 | Nothing is ever saved in the team work folder (G: day folders), in any mode (hard) | Saad, 6 Dec 2026 | contradicted: _common.md and S5 step 5 sent live finals to the day folder, S6 wrote the next calendar there, S0 tested it was writable, write_news_doc.py saved the Doc link there, rules/config.md said finals go there | write_guard.py audit hook in every stage's Python (scripts/guard/sitecustomize.py on PYTHONPATH); deny rules for Edit and copy commands on G:; runner refuses a runs_root on G:; prompts and rules rewritten |
| R02 | Live mode writes only to the run folder and the Desktop (hard) | Saad, 6 Dec 2026 (follows R01) | contradicted: live mode was built to write finals into the day folder | run_edition.out_dir(): practice -> RUN/practice, live -> RUN/final; prompts use {OUT} |
| R03 | No Fable at all; every session on claude-opus-5-5 (hard) | Saad, 2 Dec 2026 | missing in the repo: default model was None (CLI default, which was Fable on 2 Dec); only the PC's config.local.json pinned it; the email fallback session had no --model | run_edition DEFAULTS model = claude-opus-5-5, every claude -p gets --model, the runner refuses a Fable model |
| R04 | TASI bullet from saudiexchange.sa, never TK while waiting for the team's data file | Saad, 6 Dec 2026 (rules/global-tasi.md since Oct) | contradicted: S1 step 3 said 'TASI figures from the data file'; S3 0c leaned on the data file | scripts/tasi_fetch.py (visible Edge, Saudi route); S1 step 3 and S3 0c take TASI from it, data file only as fallback with an alert |
| R05 | Global clause is Reuters text only; primary source = Reuters newsletters in Saad's Gmail; backup = Reuters-credited copies; never fall back silently | Saad, 3 Dec 2026 | missing: the Gmail reader was agreed but never built; S1 went straight to web copies and fell back to TK without an alert | S1 step 3 reads tradingday@ / morningbid@ via the Gmail connector (S1 and S3 tools), newsletter_lede.py picks the lede, alert before any backup route |
| R06 | Never use AP text (not on ANB's licensed list) | Saad, 3 Dec 2026 | enforced in the S1 prompt only | prompt plus a WebFetch deny rule for apnews.com |
| R07 | Never fetch reuters.com from the run (bot block on the PC's IP) | Saad, 3 Dec 2026 | enforced in prompts only | prompts plus a WebFetch deny rule for reuters.com |
| R08 | Fidelity check on every Global clause (minimal edits, no change of meaning) | Saad, 3 Dec 2026 | enforced | check_lede.py in S1 step 3 and S3 0/0b |
| R09 | Global index moves from live quotes, never from story figures | Saad, 30 Nov 2026 | enforced | index_quotes.py in S1 step 3 |
| R10 | Re-read the Asia quotes at fill time (~9:30) | Saad, 1 Dec 2026 | enforced | S3 step 0 |
| R11 | Copy latest EN/AR pptx, PDFs and EMAIL MB to the Desktop root, previous set to Desktop\Archive, in both modes | Saad, 30 Nov, 1 Dec, 3 Dec 2026 | enforced (PR #21) | S5 step 5b, copy_to_desktop.py |
| R12 | Slide 2 has no fixed item cap; on overflow cut the lowest-ranked bullets | Saad, 26 Nov 2026 | enforced (PR #10) | fill_commentary.py, S5 step 0 |
| R13 | Slide 1 has no 1-item Corporate cap; fill while it fits, then spill to slide 2 | Saad, 30 Nov 2026 | enforced | fill_commentary.py |
| R14 | Economic section holds at most 2 items | house rule | enforced (a third explicit 'In' in the Doc is FLAGged at fill time) | news_doc.py ECON_MAX, fill_commentary.py FLAG |
| R15 | Our deck is separate from the team's; never copy the ANB Rough | Saad, 30 Nov 2026 | enforced | S1 header |
| R16 | Flag every unverified figure loudly; never guess a number | Saad, 30 Nov 2026 | enforced | _common.md rules |
| R17 | Figures from the primary filing (Tadawul over Argaam), computed and rounded in code from the exact figure | Saad, 30 Nov 2026 | enforced | _common.md, S1 step 1, S4 step 1 |
| R18 | The article's own page date decides the window, never its ID | Saad, 30 Nov 2026 | enforced | S1 step 1 |
| R19 | Recall first: sweep the Economic list and Arabic-only items | Saad, 30 Nov 2026 | enforced | S1 step 1 sweep |
| R20 | Don't fetch article text when the headline rules the item out | Saad, 2 Dec 2026 | enforced | S1 step 1 |
| R21 | Every Saudi ticker from Mapping.xlsx | Saad, 30 Nov 2026 | enforced | check_tickers.py in S1 step 3 |
| R22 | Rank column renumbered 1..n on every add | Saad, 30 Nov 2026 | enforced | S3 step 4 |
| R23 | Late news (9:00 to 10:15) ranks normally, no gate | Saad, 26 Nov 2026 | enforced | S4 step 3 |
| R24 | Last look after the final round; alert Saad on an Include-tier filing | Saad, 30 Nov 2026 | enforced | S5 step 1b |
| R25 | Accept renamed Technicals ('Daily Market Insights'); alert on any unknown tagged file | Saad, 3 Dec 2026 | enforced | find_inputs.py, S0 step 1, S2 step 4 |
| R26 | Schedule: S4 rounds 10:05 and 10:15, S5 10:15 with a 10:30 cut-off, S6 10:30 | Saad, 30 Nov 2026 | enforced | stages.json |
| R27 | The run starts itself at 8:55 AM PKT, Sunday to Thursday | Saad, 30 Nov 2026 | failing: one weekly trigger, 'only while logged on', no retry; out\run_edition.log has no 6 Dec entry, so the task never fired today | install_task.ps1 adds a logon trigger and a 5-minute repeat until 10:00; the runner exits if another runner is live, the run already ended, or it is past 10:00 with no run begun |
| R28 | Claude owns Arabic quality (independent back-translation check); never ask Saad to review Arabic | Saad, 30 Nov 2026 | partly missing: check_ar_text.py ran, but no back-translation step existed | S5 step 4 back-translation check, FLAGs in the Done ping |
| R29 | Mode change must not be silent (mode is fixed when run_state.json is created) | 6 Dec 2026 (mode.json still said practice) | missing | runner alerts when mode.json and the running mode differ |
| R30 | EMAIL MB drops EGMs | Saad, 12 Oct 2026 | enforced | build_email_mb.py DROP_EVENT |
| R31 | US English, no em-dashes | Saad (standing) | enforced | _common.md; check_ar_text.py |
| R32 | Relay alerts if the heartbeat is over 10 minutes old | project instructions | enforced | rules/dmw-ops-relay.md Watch |
| R33 | Global bullet house format: U.S. sentence opens 'U.S. stocks', Asia 'Asian stocks'; index line 'The A fell x%, followed by the B and C, which fell y% and z%, respectively' (never the 'A, B and C ... respectively' list); Sunday 'on Friday' no 'morning' | Saad, 6 Dec 2026 (task-05 step 3 and every published deck since Sep) | missing: the format lived only in the skill and global-tasi.md examples; check_lede.py (3 Dec) checked fidelity, nothing checked format, so the run sent 'Nvidia led Wall Street...' and the list form | global_line.py writes the index sentences and --check-bullet in S1/S3 (PR #24); check_house_format.py on NEWS.json in S3 1b and S5 1a, alert if still flagged |
| R34 | TASI bullet frame: 'TASI closed x% higher (p points)' / 'TASI fell x% (-p points)', trading value vs previous session, three companies with tickers, 'followed by', largest first, (Tadawul) | Saad, 13 Oct 2026 (global-tasi.md) | missing: written only as examples in global-tasi.md, no check | check_house_format.py check_tasi, S3 1b and S5 1a |
| R35 | Core style for Economic and Corporate bullets: '%' not 'percent', currency code first, lowercase mn/bn, allowed source tag, at most 4 sentences, no em-dash | Saad, Oct 2026 (core-style.md) | missing: no mechanical check; only the drafting instructions | check_house_format.py check_item, S3 1b and S5 1a |
| R36 | Calendar rows and Results tables match their source files | Saad (check_final, Oct to Nov 2026) | enforced | check_final.py in S5 step 1 |

## Not rules yet (proposals awaiting Saad's OK)

- P/E <= 0 prints N/A + FLAG (3 Dec review, awaiting Saad's OK)
- Long company names when they fit, 0.05 in buffer (3 Dec review, awaiting OK)
- Keep every Contract Value figure and the related-party relationship in bullets (3 Dec review, awaiting OK)
- Add the monthly PMI release (S&P/Riyad Bank) to the sweep (3 Dec review, proposed)
- Pick-card deadlines shift with a late start (26 Nov, open)

## Not code rules (how Claude works with Saad; kept in project memory)

- Defend the run's call with evidence when it is likely right (30 Nov).
- Never ask for ANB's licensed-firm list (3 Dec).
- PC installs need Saad's own typed approval in the thread holding the RC session (3 Dec).
- Relay posts only what the run queues and writes back only what Saad pressed or said (25 Nov).
