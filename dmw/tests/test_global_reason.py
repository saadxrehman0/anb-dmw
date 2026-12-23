"""The Global bullet with and without a reason clause: no stray space or comma, EN and AR (23 Dec 2026).
Run: python3 dmw/tests/test_global_reason.py"""
import os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import global_bullet as g

US = [('S&P 500', -0.5), ('Nasdaq', -0.9), ('Dow Jones', -0.2)]
ASIA = [('Nikkei 225', -1.2), ('MSCI Asia Pacific', -0.35), ('CSI 300', -0.2)]
BAD = re.compile(r'\s[.,،]|[,،]\s*\.|\s{2,}')
for us, asia in (('on chip curbs', 'as yields rose'), ('on chip curbs', ''), ('', 'as yields rose'), ('', None), (' ', ' ')):
    e = g.en(us, 'Tuesday', US, asia, 'on Wednesday morning', ASIA)
    a = g.ar(us and 'بفعل القيود', 'Tuesday', US, asia and 'مع ارتفاع العوائد', 'on Wednesday morning', ASIA)
    assert not BAD.search(e), e
    assert not BAD.search(a), a
    assert g.check_asia_sentence(e, '2026-12-23') == [] and g.check_us_sentence(e, [p for _, p in US], 'Tuesday') == [], e
# with both reasons the wording is what it always was
e = g.en('on chip curbs', 'Tuesday', US, 'as yields rose', 'on Wednesday morning', ASIA)
assert 'closed lower on Tuesday, on chip curbs. ' in e and 'fell on Wednesday morning as yields rose. ' in e, e
a = g.ar('بفعل القيود', 'Tuesday', US, 'مع ارتفاع العوائد', 'on Wednesday morning', ASIA)
assert 'يوم الثلاثاء، بفعل القيود. ' in a and 'صباح يوم الأربعاء، مع ارتفاع العوائد. ' in a, a
print('ALL PASS')
