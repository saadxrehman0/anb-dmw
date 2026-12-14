"""F2 Reuters wording check (global_bullet.check_reuters_clause). Run: python3 dmw/tests/test_reuters_clause.py"""
import csv, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from global_bullet import check_reuters_clause as chk

SRC = ("Dec 2 (Reuters) - Wall Street ended mixed on Wednesday as Nvidia and other AI-related "
       "stocks retreated, while Amgen fueled gains in the healthcare sector.")

# a clause lifted whole, and one with words dropped, are clean
assert chk('US', 'as Nvidia and other AI-related stocks retreated, while Amgen fueled gains in the healthcare sector', SRC) == []
assert chk('US', 'as Nvidia and other AI-related stocks retreated', SRC) == []
assert chk('US', 'as Nvidia retreated', SRC) == []
# an empty clause is F2's "no reason clause"
assert chk('Asia', '', SRC) == []
# added words and numbers flag
r = chk('US', 'as Nvidia slumped 3% on chip export fears', SRC)
assert len(r) == 2 and 'words not in' in r[0] and 'slumped' in r[0] and 'numbers not in' in r[1] and '3' in r[1], r
# words moved out of Reuters order flag
assert chk('US', 'as Amgen retreated while Nvidia fueled gains', SRC)
# curly apostrophes and the dateline do not matter
assert chk('US', "which officials don’t see returning to target until 2028",
           "after the Fed raised rates, which officials don't see returning to target until 2028.") == []
# the saved 9 Dec extract (both clauses lifted from the saved ledes) is clean
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'extracts', '2026-12-09', 'global-bullet-ledes.csv')
for row in csv.DictReader(open(root, encoding='utf-8')):
    assert chk(row['part'], row['reason_clause'], row['reuters_lede']) == [], row['part']
print('ALL PASS')
