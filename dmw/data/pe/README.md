# Forward P/E history

Bloomberg forward P/E for each Tadawul market day of 2026, as the team's daily `DMW - Data.xlsx` held it (read once, 21 Dec 2026).

| file | what |
|---|---|
| `Market PE.csv` | 10 international and 10 regional markets, one row per Tadawul market day |
| `Sector PE.csv` | the 22 TASI sectors; before 15 Mar only the top and bottom 5 sectors (from the published deck, 1 decimal) |

- **Date** is the market day the figures belong to; the edition that printed them is the next working day.
- **Basis:** Bloomberg BEst P/E 1Y (2026 earnings) up to 10 Nov 2026, 2Y (2027 earnings) from 11 Nov (checked on TASI).
- **Source** names the workbook or deck and its Submission folder. A blank is N/A in Bloomberg, or a value that could not be a P/E (the Source says which).
- International markets do not trade on some Tadawul days: their P/E on those days is Bloomberg's estimate as read that day. That is why these files are not in `dmw/data/market`, whose checks are for closing prices.
- Days whose figures repeat the day before exactly (Bloomberg not updated) are left out.
- From 21 Dec 2026 the team sends Bloomberg screenshots; new days are added from those.
