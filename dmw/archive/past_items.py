"""B5 repeat test input: every news item in the run's own archive of past editions
(dmw/archive/editions/*.csv), optionally for one company code, newest first. The run (Claude) reads this
list and judges whether a candidate is the same event; a match goes to Left out, "ran on dd/mm".
Usage: python3 dmw/archive/past_items.py [<company code>]"""
import csv, glob, os, sys

code = sys.argv[1].upper() if len(sys.argv) > 1 else None
for p in sorted(glob.glob('dmw/archive/editions/*.csv'), reverse=True):
    ed = os.path.basename(p)[:-4]
    for r in csv.DictReader(open(p, encoding='utf-8')):
        if code and (r['company_code'] or '').upper() != code:
            continue
        print(f"ran on {ed[8:10]}/{ed[5:7]} | {r['section']} {r['position']} | {r['company_code'] or '-'} | {r['text_en']}")
