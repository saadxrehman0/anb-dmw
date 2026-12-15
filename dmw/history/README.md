# The past editions, 15 Jul to 10 Dec 2026

`dmw_history.sqlite` holds what the team published in 106 editions, with every known mistake corrected (Saad, 15 Dec 2026). The daily run uses it for three things: has this news already run, how does the team word this kind of item, and how is a calendar row written in Arabic. Later editions are in `dmw/past-editions/editions/`. It holds no market figure: those are in `dmw/data/market`.

| Table | One row is | Used by |
|---|---|---|
| `editions` | one published day | which days are covered |
| `news` | one story, English and Arabic side by side | repeat check, writers' examples, sales email test |
| `results` | one company's results line, figures as numbers | past items of a company |
| `calendar` | one event or economic release, English and Arabic | Arabic calendar wording |
| `types` | one news type and what belongs to it | writers' examples by type |

The layout, with its rules, is `schema.sql`. A row with a missing language, an unknown edition or an unknown type cannot be saved.

- **One way in.** Scripts read it only through `dmw/lib/history.py`. A test fails if one opens the file itself.
- **A mistake is corrected, never flagged.** `python3 dmw/lib/history.py correct ...` changes the value and writes the line in `fixes/register.csv`: what it said, what it says now, why, and the source. `check` lists anything wrong and not settled.
- **`example` = 0**: it ran, but nothing is written like it: wording the team has since changed, or a translation the run made.
- **`type_code` empty**: the type is not agreed yet. `fixes/type-suggestions.csv` is the list for Saad's approval.

**The uncorrected originals** are in the GitHub history only, so no script can read them by accident: version `7903c04` of this repository has the database, the import and label scripts, and the labels as they were. Show one with `git show 7903c04:dmw/history/README.md`.

Three editions had a deck that was saved over on the work drive; `editions.read_from` says what was used instead: 11 Aug (PDFs, sales email, workbooks), 1 Sep (results from the workbook), 11 Nov (English from the PDF and sales email).
