# Fable review: repo cleanup PR 5 (9 Dec 2026)

Reviewer: Fable 5.2, medium effort, read-only. Head reviewed: 76e7e38.
Result: 0 Critical, 0 High, 3 Medium, 6 Low. Verdict: safe to merge; fix 1 and 2; tag before deleting.

Checks that held: the DB is the newest (blob 0d4c30e, same as 0qefb2 and p84uyy; sgfiz5 has the older 811910a). Every added file matches its source byte for byte. apply_hand.py re-run on a copy reproduced all 25 DB objects. Every import and file read resolves.

| # | Sev | Finding | Action |
|---|-----|---------|--------|
| 1 | Medium | TREE.md still said the DB, coverage list and seed report "come into main next" | Fixed |
| 2 | Medium | DECISION_LOG.md cites evidence files that are only on sgfiz5 | Pointer to tag added |
| 3 | Medium | sgfiz5 has 50 commits on no other branch; 0qefb2 has 1 | Tags pushed and checked before any delete |
| 4 | Low | Default branch is sgfiz5; switch to main before deleting | In the post-merge order |
| 5 | Low | apply_types.py exits at once (superseded); corp_v2.py only used by it | Both removed |
| 6 | Low | 8 added files are not read by scripts (defs.md, judge_res.json, unconfirmed.json, roundtrip_report.json) | Kept as label evidence; PR text says so |
| 7 | Low | PR text said 46 files; it is 44 | Fixed |
| 8 | Low | clean.py alone resets 5 views to older definitions | Noted in README |
| 9 | Low | history README out of date | Updated; sign-off line left as is |
