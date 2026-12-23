"""Wording check of the day's news against past editions (Atif, 23 Dec 2026: "it fails the wording similarity ... this is a broader
issue"). For every drafted item: the closest past final of its section, English and Arabic, as a % of the same words in the same order,
with numbers, dates, tickers and names masked so that the structure is compared, not the facts. An ALERT when an item is less like the
past than the least usual 5% of recent finals were like the others. It reports only: a person decides (it stops nothing).
Usage: python3 dmw/news/wording_check.py <edition date>   writes dmw/news/<edition>/wording-check.csv"""
import csv, difflib, os, re, sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, 'dmw', 'lib')); import history
MON = r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?'
AR_MON = 'يناير|فبراير|مارس|أبريل|مايو|يونيو|يوليو|أغسطس|سبتمبر|أكتوبر|نوفمبر|ديسمبر'
RECENT = 40


def mask(t, ar=False):
    t = re.sub(r'\([A-Z0-9]+ AB\)', 'TKR', t or '')
    if ar:
        t = re.sub(AR_MON, 'DATE', t)
    else:
        t = re.sub(r'\b[1-4]Q\d\d\b|\b[12]H\d\d\b', 'DATE', t)
        t = re.sub(rf'\b{MON}(?=\s|,|$)(?: \d+)?(?:, 20\d\d)?', 'DATE', t)
        t = re.sub(r"((?:[A-Z][\w&'.-]*|for|and|of|the)\s+)+TKR", 'CO', t)
        t = re.sub(r"(?<![.] )(?<!^)\b(?:[A-Z][\w'-]+)(?: (?:of |and )?[A-Z][\w'-]+)+", 'NAME', t)
    return re.findall(r"[\w#%']+|[.,;()]", re.sub(r'-?[\d,]*\d(?:\.\d+)?', '#', t))


def closest(words, pool):
    """(share, index) of the most similar past text; the quick bound skips those that cannot win."""
    m = difflib.SequenceMatcher(None, autojunk=False); m.set_seq2(words); best = (0.0, None)
    for i, p in pool:
        m.set_seq1(p)
        if m.real_quick_ratio() > best[0] and m.quick_ratio() > best[0]:
            r = m.ratio()
            if r > best[0]: best = (r, i)
    return best


def check(items, rows):
    out = []
    for sec in ('Economic', 'Corporate'):
        past = [r for r in rows if r['section'] == sec]
        todo = [r for r in items if r['section'] == sec and r['triage'] == 'in']
        if not past or not todo: continue
        for lang, ar in (('text_en', False), ('text_ar', True)):
            pool = [(i, mask(r[lang], ar)) for i, r in enumerate(past) if r[lang]]
            usual = sorted(closest(w, [x for x in pool if past[x[0]]['edition_date'] != past[i]['edition_date']])[0] for i, w in pool[-RECENT:])
            low = usual[int(len(usual) * .05)]
            for r in todo:
                s, i = closest(mask(r[lang], ar), pool)
                out.append(dict(id=r['id'], section=sec, language=lang[-2:].upper(), similarity=f'{s:.0%}', usual=f'{usual[len(usual) // 2]:.0%}', lowest_usual=f'{low:.0%}',
                                result='LOW' if s < low else 'ok', closest_edition=past[i]['edition_date'] if i is not None else '', closest_text=past[i][lang] if i is not None else ''))
    return out


def main(ed):
    d = os.path.join(REPO, 'dmw', 'news', ed); p = f'{d}/items.csv'
    if not os.path.exists(p): return 0
    res = check(list(csv.DictReader(open(p, encoding='utf-8'))), [dict(r) for r in history.news()])
    if not res: return 0
    with open(f'{d}/wording-check.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, list(res[0]), lineterminator='\n'); w.writeheader(); w.writerows(res)
    for r in res:
        if r['result'] == 'LOW':
            print(f"ALERT wording check, {r['id']} {r['language']}: {r['similarity']} like the closest past final ({r['closest_edition']}); recent finals {r['lowest_usual']} or more")
    print(f"wording check: {len(res)} texts, {sum(r['result'] == 'LOW' for r in res)} low; see dmw/news/{ed}/wording-check.csv")
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
