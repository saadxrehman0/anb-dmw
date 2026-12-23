"""TASI bullet, English and Arabic, from one set of inputs (TREE E2, E3; Arabic deck rule).

Inputs are full-precision figures; every figure is shown through fmt.py, rounded once (B4.6).
  t = dict(pct=TASI DoD %, pts=points change, close=TASI close, vchg=value traded change %,
           sectors=[(en, ar, pct), ...]   the leading sectors, best first (top on an up day, bottom on a down day)
           comps=[(en, ar, ticker, pct), x3]  the 3 companies in Tadawul's order (E2))
EN wording follows TREE E3 word for word. "Each" (E2): shown figures equal.
AR wording: the most used frame in the history DB's Arabic TASI bullets (101 finals, 15 Jul to
6 Dec 2026), per part and direction; counts in AR_FRAMES_EVIDENCE and in
dmw/audit/backtest_ar_bullet.py (on branch pre-prune-2026-12). Arabic figures = English figures (K2). Names: companies.csv
Long Name - Arabic + Bloomberg ticker (EN uses Long Name - English); sector: Tadawul Arabic name.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from fmt import num, pct

FIRST = [('edged up', 'edged down'), ('rose', 'fell'), ('jumped', 'slumped'), ('surged', 'plunged')]
WHICH = [('inched up', 'inched down'), ('increased', 'decreased'), ('climbed', 'dropped'), ('soared', 'tumbled')]
SECF = [('edging up', 'edging down'), ('rising', 'falling'), ('jumping', 'slumping'), ('surging', 'plunging')]

def band(x):                      # E3 bands on the figure as shown
    a = abs(float(pct(x)[:-1]))
    return 0 if a < 1 else 1 if a < 5 else 2 if a < 9.5 else 3

def shown(x): return pct(abs(x))  # E3: verbs carry the direction, figures shown unsigned

def direction(t):
    """E2: 1 = down day (laggards), 0 = up day. Flat (0.0%): points decide; exactly 0.0 points: gainers."""
    p = float(pct(t['pct'])[:-1])
    if p != 0: return 1 if p < 0 else 0
    return 1 if float(num(t['pts'], 1).replace(',', '')) < 0 else 0

def _ties(c):
    s = [shown(x[-1]) for x in c]
    return s[0] == s[1], s[1] == s[2]

# ---------------- English (TREE E3) ----------------
def en(t):
    dn = direction(t); c = t['comps']
    p = float(pct(t['pct'])[:-1]); pts = num(t['pts'], 1); close = num(t['close'], 2)
    if p == 0:
        open_s = f'TASI closed unchanged at {close}.' if float(pts.replace(',', '')) == 0 else f'TASI closed flat at {close} ({pts} points).'
    else:
        open_s = f"TASI {FIRST[band(t['pct'])][dn]} {shown(t['pct'])} ({pts} points) to close at {close}."
    val_s = f"Trading value {'increased' if t['vchg'] >= 0 else 'decreased'} {shown(t['vchg'])} compared with the previous session."
    lead = t['sectors']; tied = [z for z in lead if shown(z[-1]) == shown(lead[0][-1])]
    role = 'top laggard' if dn else 'top gainer'; sv = SECF[band(tied[0][-1])][dn]
    if len(tied) == 1: sec_s = f'The {tied[0][0]} sector was the {role}, {sv} {shown(tied[0][-1])}.'
    else: sec_s = f"The {' and '.join(z[0] for z in tied)} sectors were the {role}s, {sv} {shown(tied[0][-1])}."
    nm = [f'{x[0]} ({x[2]})' for x in c]; cp = [x[-1] for x in c]; b = [band(x) for x in cp]
    who = f"Among the top {'laggards' if dn else 'gainers'}, "
    t01, t12 = _ties(c)
    if t01 and t12:
        comp = f'{nm[0]}, {nm[1]} and {nm[2]} {FIRST[b[0]][dn]} {shown(cp[0])} each.'
    elif t01:
        comp = f'{nm[0]} and {nm[1]} {FIRST[b[0]][dn]} {shown(cp[0])} each, followed by {nm[2]}, which {WHICH[b[2]][dn]} {shown(cp[2])}.'
    elif t12:
        comp = f'{nm[0]} {FIRST[b[0]][dn]} {shown(cp[0])}, followed by {nm[1]} and {nm[2]}, which {WHICH[b[1]][dn]} {shown(cp[1])} each.'
    elif b[1] == b[2]:
        comp = f'{nm[0]} {FIRST[b[0]][dn]} {shown(cp[0])}, followed by {nm[1]} and {nm[2]}, which {WHICH[b[1]][dn]} {shown(cp[1])} and {shown(cp[2])}, respectively.'
    else:
        comp = f'{nm[0]} and {nm[1]} {FIRST[b[0]][dn]} {shown(cp[0])} and {shown(cp[1])}, respectively, followed by {nm[2]}, which {WHICH[b[2]][dn]} {shown(cp[2])}.'
    return f'{open_s} {val_s} {sec_s} {who}{comp} (Tadawul)'

def read_opening(b):
    """The figures shown in an English bullet's opening, every E3 form: (%, points, close, value change %), or None.
    Unsigned % as shown; a flat or unchanged day reads as 0.0. Used by check_slots.py."""
    val = r' Trading value \w+ (?:by )?([\d.]+)%'   # decks before 24 Dec 2026 have 'by'
    m = re.match(r'TASI \w+(?: \w+)? ([\d.]+)% \((-?[\d.,]+) points\) to close at ([\d,.]+)\.' + val, b)
    if m: return m.groups()
    m = re.match(r'TASI closed flat at ([\d,.]+) \((-?[\d.,]+) points\)\.' + val, b)
    if m: return '0.0', m.group(2), m.group(1), m.group(3)
    m = re.match(r'TASI closed unchanged at ([\d,.]+)\.' + val, b)
    return ('0.0', '0.0', m.group(1), m.group(2)) if m else None

# ---------------- Arabic (history mode per part) ----------------
AR_FRAMES_EVIDENCE = {   # history DB, 101 Arabic TASI bullets (counts by backtest_ar_bullet.py --frames)
    'subject': 'المؤشر العام 58 of 101 (next: مؤشر السوق الرئيسية (تاسي) 22)',
    'open verb': 'up ارتفع 40 of 43; down تراجع 30 vs انخفض 17',
    'close level': 'no مستوى 57 vs مستوى 35',
    'points unit': 'نقطة on all signed decimal points figures',
    'value': 'و + ارتفعت/انخفضت قيمة التداول بنسبة X مقارنة بالجلسة السابقة (most used both ways)',
    'sector': 'up: وتصدر قطاع S القطاعات الرابحة، مرتفعًا (most used up); down: وكان قطاع S الأكثر تراجعًا، منخفضًا (most used down)',
    'company intro': 'ومن بين الأسهم الأكثر ارتفاعًا/تراجعًا، (ومن بين is the most used opener)',
    'company frame': 'صعد/تراجع سهم A بنسبة X، تلاه سهما B وC، اللذان ارتفعا/تراجعا بنسبة Y وZ على التوالي; ties: لكل منهما',
    'credit': '(تداول) 100 of 101',
}

def ar(t):
    dn = direction(t); c = t['comps']
    p = float(pct(t['pct'])[:-1]); pts = num(t['pts'], 1); close = num(t['close'], 2)
    if p == 0:   # no flat day in the history's Arabic bullets: translated from the E3 English frame
        open_s = (f'أغلق المؤشر العام دون تغيير عند {close} نقطة.' if float(pts.replace(',', '')) == 0
                  else f'أغلق المؤشر العام مستقرًا عند {close} نقطة ({pts} نقطة).')
    else:
        open_s = f"{'تراجع' if dn else 'ارتفع'} المؤشر العام بنسبة {shown(t['pct'])} ({pts} نقطة) ليغلق عند {close} نقطة."
    val_s = f"و{'ارتفعت' if t['vchg'] >= 0 else 'انخفضت'} قيمة التداول بنسبة {shown(t['vchg'])} مقارنة بالجلسة السابقة."
    lead = t['sectors']; tied = [z for z in lead if shown(z[-1]) == shown(lead[0][-1])]; sp = shown(tied[0][-1])
    if len(tied) == 1:
        sec_s = (f'وكان قطاع {tied[0][1]} الأكثر تراجعًا، منخفضًا بنسبة {sp}.' if dn
                 else f'وتصدر قطاع {tied[0][1]} القطاعات الرابحة، مرتفعًا بنسبة {sp}.')
    else:
        names = ' و'.join(z[1] for z in tied)
        sec_s = (f'وكانت قطاعات {names} الأكثر تراجعًا، منخفضة بنسبة {sp}.' if dn
                 else f'وتصدرت قطاعات {names} القطاعات الرابحة، مرتفعة بنسبة {sp}.')
        if len(tied) == 2:
            sec_s = (f'وكان قطاعا {names} الأكثر تراجعًا، منخفضين بنسبة {sp}.' if dn
                     else f'وتصدر قطاعا {names} القطاعات الرابحة، مرتفعين بنسبة {sp}.')
    nm = [f'{x[1]} ({x[2]})' for x in c]; cp = [shown(x[-1]) for x in c]; b = [band(x[-1]) for x in c]
    v1 = 'تراجع' if dn else 'صعد'; v2 = 'تراجعا' if dn else 'ارتفعا'
    intro = f"ومن بين الأسهم الأكثر {'تراجعًا' if dn else 'ارتفاعًا'}، "
    t01, t12 = _ties(c)
    if t01 and t12:
        comp = f'{v1}ت أسهم {nm[0]} و{nm[1]} و{nm[2]} بنسبة {cp[0]} لكل منها.'
    elif t01:
        comp = f'{v1} سهما {nm[0]} و{nm[1]} بنسبة {cp[0]} لكل منهما، تلاهما سهم {nm[2]} بنسبة {cp[2]}.'
    elif t12:
        comp = f'{v1} سهم {nm[0]} بنسبة {cp[0]}، تلاه سهما {nm[1]} و{nm[2]} بنسبة {cp[1]} لكل منهما.'
    elif b[1] == b[2]:
        comp = f'{v1} سهم {nm[0]} بنسبة {cp[0]}، تلاه سهما {nm[1]} و{nm[2]}، اللذان {v2} بنسبة {cp[1]} و{cp[2]} على التوالي.'
    else:
        comp = f'{v1} سهما {nm[0]} و{nm[1]} بنسبة {cp[0]} و{cp[1]} على التوالي، تلاهما سهم {nm[2]} بنسبة {cp[2]}.'
    return f'{open_s} {val_s} {sec_s} {intro}{comp} (تداول)'

if __name__ == '__main__':   # self-test on the 6 Dec 2026 final's figures and the E3 examples
    t = dict(pct=0.149, pts=15.2, close=10223.76, vchg=-9.1, sectors=[('Utilities', 'المرافق العامة', 1.7)],
             comps=[('Tanmiah Food Co.', 'شركة تنمية الغذائية', 'TANMIAH AB', 10.0),
                    ('Arabian Company for Agricultural and Industrial Investment', 'الشركة العربية للاستثمار الزراعي والصناعي', 'ENTAJ AB', 9.0),
                    ('Amana Cooperative Insurance Co.', 'شركة أمانة للتأمين التعاوني', 'AMANA AB', 4.6)])
    e = en(t)
    assert 'Among the top gainers, Tanmiah Food Co. (TANMIAH AB) and Arabian Company for Agricultural and Industrial Investment (ENTAJ AB) surged 10.0% and 9.0%, respectively, followed by Amana Cooperative Insurance Co. (AMANA AB), which increased 4.6%.' in e, e
    t2 = dict(t, comps=[('A', 'أ', 'A AB', 9.92), ('B', 'ب', 'B AB', 9.89), ('C', 'ج', 'C AB', 4.0)])
    assert 'A (A AB) and B (B AB) surged 9.9% each, followed by C (C AB), which increased 4.0%.' in en(t2), en(t2)
    assert 'سهما أ (A AB) وب (B AB) بنسبة 9.9% لكل منهما' in ar(t2)
    t3 = dict(t, pct=-0.03, pts=-1.7, close=10779.96)
    assert en(t3).startswith('TASI closed flat at 10,779.96 (-1.7 points).') and 'Among the top laggards, ' in en(t3)
    t4 = dict(t, pct=0.0, pts=0.0)
    assert 'Trading value decreased 9.1% compared with the previous session.' in e, e                # no "by" (Atif, 23 Dec 2026)
    assert read_opening(e.replace('decreased 9.1%', 'decreased by 9.1%')) == read_opening(e)          # older decks still read
    assert en(t4).startswith('TASI closed unchanged at 10,223.76.') and 'top gainers' in en(t4)
    for p_, pts_, want in ((0.4, 40.0, '0.4'), (-0.4, -40.0, '0.4'), (1.2, 117.65, '1.2'), (-1.2, -117.65, '1.2'), (6.0, 600.0, '6.0'),
                           (-6.0, -600.0, '6.0'), (9.9, 990.0, '9.9'), (-9.9, -990.0, '9.9'), (0.03, 1.7, '0.0'), (0.0, 0.0, '0.0')):
        assert read_opening(en(dict(t, pct=p_, pts=pts_))) == (want, num(pts_, 1), '10,223.76', '9.1'), en(dict(t, pct=p_, pts=pts_))
    print(e); print(ar(t)); print('tasi_bullet self-test ok')
