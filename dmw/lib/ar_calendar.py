"""Arabic calendar wording learned from the history DB (Arabic deck rule, TREE "Not branches").

econ_ar(en)   economic row name in the "country – name (period)" form. From the history's Arabic
              rows for the same English name: the prefix-form text used most often (ties: the latest).
              No prefix row: the latest row with the country at the end, moved to the front.
              Nothing in the history: None (the run translates it and logs that it did).
event_ar(en)  event wording. Eligibility and Distribution use the TREE forms; any other event takes
              the Arabic form the history uses most often for the same English form, figures as in EN.
Spelling is normalised the same way for every row: dash "–", tanween on the letter before alef
("عامًا", not "عاماً").
"""
import collections, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import history                                                              # noqa: E402

DB = history.DB
COUNTRY = ['الولايات المتحدة', 'السعودية', 'المملكة العربية السعودية', 'الصين', 'منطقة اليورو', 'اليابان', 'المملكة المتحدة', 'ألمانيا']
CTRY_RE = '|'.join(sorted(map(re.escape, COUNTRY), key=len, reverse=True))

def tidy(s):
    s = re.sub(r'\s+[-–—]\s+', ' – ', s.strip()).replace('اً', 'ًا')
    return re.sub(r'\s+', ' ', s)

def _rows(kind, db=DB):
    return [(r['edition_date'], r['event_en'], r['event_ar']) for r in history.calendar(kind, examples=True, db=db)]     # old wording never teaches a form

_E = None
def econ_ar(en, db=DB, before=None):
    """before: only use editions before this date (for the backtest)."""
    global _E
    if _E is None: _E = _rows('economic', db)
    rows = [(d, tidy(a)) for d, e, a in _E if e == en and (before is None or d < before)]
    pre = [(d, a) for d, a in rows if re.match(rf'^({CTRY_RE}) – ', a)]
    if pre:
        n = collections.Counter(a for _, a in pre); top = max(n.values())
        return max((d, a) for d, a in pre if n[a] == top)[1], f'history prefix form, {top} of {len(rows)} rows for "{en}"'
    suf = [(d, a) for d, a in rows if re.search(rf' – ({CTRY_RE})$', a)]
    if suf:
        d, a = max(suf); m = re.search(rf'^(.*) – ({CTRY_RE})$', a)
        return f'{m.group(2)} – {m.group(1)}', f'history row {d} with the country moved to the front'
    mid = [(d, a, m) for d, a in rows for m in [re.search(rf' في ({CTRY_RE})(?= \(|$)', a)] if m]
    if mid:                                                   # "name in <country> (period)"
        d, a, m = max(mid, key=lambda x: x[0])
        return f'{m.group(1)} – {a[:m.start()]}{a[m.end():]}', f'history row {d} with the country moved to the front'
    if en in TRANSLATED:
        return TRANSLATED[en], 'not in the history: translated (TRANSLATED table)'
    return None, f'"{en}" not in the history: translate'

# series with no Arabic name in the calendar history: one translation each, in the history's "country – name (period)" form.
# Added when a series first runs (L3.1); shown in the drafts doc before it goes out (17 Dec 2026).
TRANSLATED = {
    'US Core PCE Price Index (MoM)': 'الولايات المتحدة – مؤشر أسعار نفقات الاستهلاك الشخصي الأساسي (على أساس شهري)',   # its 30 Jul 2026 row, country moved to the front
    'US Export Price Index (MoM)': 'الولايات المتحدة – مؤشر أسعار الصادرات (شهريًا)',
    'US Import Price Index (MoM)': 'الولايات المتحدة – مؤشر أسعار الواردات (شهريًا)',
}
N = r'\d[\d,]*(?:\.\d+)?'
TREE_EVENT = {   # TREE Arabic deck rule (Saad, 10 Dec 2026) and the history's matching distribution form
    'Eligibility for Cash Dividend (SAR N/sh)': 'أحقية أرباح نقدية (ريال سعودي N/للسهم)',
    'Eligibility for Dividend (SAR N/sh)': 'أحقية أرباح نقدية (ريال سعودي N/للسهم)',
    'Cash Dividend Distribution (SAR N/sh)': 'توزيع أرباح نقدية (N ريال للسهم)',   # Saad 10 Dec 2026 8:48 PM PKT
}
_V = None
def event_ar(en, db=DB):
    global _V
    figs = re.findall(N, en); key = re.sub(N, 'N', en)
    if key in TREE_EVENT: form, why = TREE_EVENT[key], 'TREE Arabic deck rule form'
    else:
        if _V is None: _V = _rows('event', db)
        n = collections.Counter(tidy(re.sub(N, 'N', a)) for d, e, a in _V if re.sub(N, 'N', e) == key and len(re.findall(N, a)) == len(figs))
        if not n: return None, f'"{key}" not in the history: translate'
        form, c = n.most_common(1)[0]; why = f'history form {c} of {sum(n.values())}'
    it = iter(figs)
    return re.sub('N', lambda m: next(it), form), why

if __name__ == '__main__':
    for x in ['KSA Industrial Production YoY', 'US Core CPI (MoM)', 'US CPI (YoY)', 'US Initial Jobless Claims', 'US 30-Year Bond Auction']:
        print(x, '->', econ_ar(x))
    print(event_ar('Eligibility for Cash Dividend (SAR 2.00/sh)'))
    print(event_ar('Extraordinary General Meeting (Capital Hike to SAR 555 mn)'))
