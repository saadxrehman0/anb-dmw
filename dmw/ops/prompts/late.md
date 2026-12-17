DMW run, edition {edition}, market date {market}. Stage: late news and final checks (results day = {results}).
Read dmw/news/WRITERS.md first.
1. Last sweep: run the news check once more as in dmw/ops/prompts/news.md with --last. Items filed after this
   sweep's start go to the next edition: list them in dmw/news/{edition}/final-check.txt as
   "filed HH:MM, held for the next edition" (TREE J2).
2. K2: python3 dmw/news/writers.py check {edition} checks every picked EN/AR pair. Rewrite any Arabic
   bullet that fails from the English and the source figures, check again; still failing -> final-check.txt
   with both texts.
2b. Writing gate (TREE C9, mandatory): python3 dmw/news/writing_gate.py {edition}, fixed until it prints "all pass".
3. Changes from Saad that arrive now wait for his final check; list them on final-check.txt.
One line at the end: what is on final-check.txt.
