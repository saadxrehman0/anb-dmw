# prompts: what Claude is told at each step

`dmw_run.py` sends one of these to Claude Code (`claude -p`) for each step that needs a page read or
writing. Words in braces, such as `{edition}`, are filled in by the run.

| File | Step |
|---|---|
| `catch_up.md` | Before the read: one missed market day from Tadawul (TREE A1b) |
| `read_tadawul.md` | 7:15: Tadawul pages (index, sectors, movers) |
| `read.md` | 7:15: every other source |
| `read_regional.md`, `read_calendars.md`, `read_us_lede.md` | One dashboard section each: Gulf markets, the two calendars, the Reuters US sentence |
| `news.md` | 8:00 and 9:00 news checks |
| `asia.md` | 9:30 Asia sentence |
| `news_live.md` | 10:00 onward: news every minute, results |
| `late.md` | Late news at the finals |
| `artifact.md` | Not sent by the run: the Claude app's scheduled task `dmw-artifact`, which loads the finals into the "DMW templates" artifact |
| `company_list.md` | Sunday runs, after the finals: new listings, renames and removals from Tadawul |
| `companion.md` | Not sent by the run: paste it into a Claude chat that should relay the run's ALERT lines to the team thread |
