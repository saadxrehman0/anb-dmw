# Global bullet study: all past EN finals (15 Jul to 6 Dec 2026)
Script: dmw/audit/study_global_bullets.py (all figure lines -> dmw/audit/2026-12-10/global-figure-lines.json),
counts below re-run 10 Dec 2026 10:30 PKT. Lines are figure sentences (US half and Asia half separately).

| Area | What the finals do | Count | Now in global_bullet.py |
|---|---|---|---|
| US opening | "U.S. stocks" | 58 of 79 (rest flagged us_form_off) | yes (F2) |
| Asia opening | "Asian stocks ... on <day> morning" | 76 of 100 (rest flagged asia_form_off) | yes (F2) |
| One direction, 3 indices | "The A rose x%, followed by the B and C, which increased y% and z%, respectively" | 56 of 119 (19 of 27 in Nov-Dec) | yes |
| One direction, 3 indices | "The A rose x%, while B and C ... respectively" | 51 (2 in Nov-Dec, dropped out) | no |
| Mixed 2+1, pair first | "The A and B rose x% and y%, respectively, while the C fell z%" | 21 of 40 | yes |
| Within a direction | largest first | 101 of 104 | yes |
| Mixed: which direction first | up first (F6) 27 of 42; largest move first 32 of 42; larger group first 30 of 42 | - | F6 up first (OPEN, see below) |
| 2-decimal move alone in its direction | "marginally by x.xx%" | 5 of 12 2-dp moves | yes (F5) |
| 2-decimal move in a shared list | no "marginally" ("0.4% and 0.04%, respectively") | 4 | yes (F5) |
| Asia repeats US | 9 of 79 (flagged asia_repeats_us) | - | check_asia_repeat() |

OPEN for Saad: mixed lines. TREE F6 says up first, but the finals do that in only 27 of 42 mixed lines;
"largest move first" fits 32 of 42. 10 Dec is not affected (all three rules give the same order).
