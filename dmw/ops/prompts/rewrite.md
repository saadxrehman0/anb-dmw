DMW run, edition {edition}, market date {market}. Stage: rewrite (writing gate attempt {attempt}).
The writing gate (TREE C9, mandatory) failed. Nothing is ranked until every drafted item passes; an item that still fails after
the third attempt is left out of the deck. Read dmw/news/WRITERS.md first (step 7 lists what Saad edits out of drafts).

1. Read dmw/news/{edition}/writing-gate.txt. Each failing item has its id, the rule, what is wrong, the fix, and a
   published final of the same type to follow.
2. For each failing item, fix its row in dmw/news/{edition}/items.csv (text_en and text_ar together, same figures):
   - house / length / opening / date / figures / units / problems: rewrite as the fix line says, following the past
     final shown and `python3 dmw/news/writers.py examples <type_code>`.
   - tadawul: open the company's filing on https://www.saudiexchange.sa (issuer announcements, Claude in Chrome), save it
     with dmw/readers/save_extract.py, rewrite the item from it and end it "(Tadawul)" / "(تداول)". When the gate says
     no Tadawul announcement was read today, read today's Tadawul announcements first (dmw/ops/prompts/news.md step 1).
   - twin: keep one item per story (the lead party's); set the other's triage to "left out", reason "same story as <id>".
   - flows: the weekly foreign item was found and not written. Open its Argaam page, write it (EN and AR) and set triage "in",
     section Corporate, type market_flows, group 1, reason empty; add the row if it is not in items.csv. Only if the page
     will not open after 3 tries a minute apart: triage "left out", reason "source would not open" (the run raises an alert).
   Use only facts the source prints. Never weaken a fact to pass a rule; never delete an item to pass it, except a twin.
3. python3 dmw/news/writing_gate.py {edition}. Repeat 2-3 until it prints "all pass".
One line at the end: items fixed, by rule, and whether the gate passes.
