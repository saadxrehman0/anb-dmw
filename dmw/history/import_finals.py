"""Import final DMW decks (v1 template) into the history database.

Usage: python import_finals.py <folder_with_YYYYMMDD_subfolders> <out.sqlite>
The folder layout is <any>/<YYYYMMDD>/ANB Daily Market Watch - EN.pptx (and - AR.pptx).
"""
import pair_fixes, tidy
import glob, os, re, sqlite3, sys, datetime
from itertools import zip_longest
from reader import read_deck, printed_date, norm
from tagging import tag

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------- figures inside bullets ----------------
PERIOD = re.compile(r'\b(?:[1-4]Q\d{2}|[1-4]Q\s?20\d{2}|\d{1,2}M\d{2}|[12]H\d{2}|H[12]\s?20\d{2}|FY\s?20\d{2}|FY\d{2}|'
                    r'(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+20\d{2}|20\d{2})\b')
NUM = re.compile(r'(?P<pre>(?:SAR|USD|US\$|\$|EUR|AED|QAR|KWD)\s?)?(?P<neg>[-–])?(?P<num>\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)'
                 r'(?P<post>\s?(?:%|percent|per cent|\s?(?:mn|bn|tn|million|billion|trillion|thousand)|\s?(?:points?|pts|bps|basis points|x|bpd|barrels|tons?|tonnes|sqm|units|shares|years|months|days))\b|%)?')
CHANGE_WORDS = re.compile(r'(rose|rise|fell|fall|increase|decrease|declin|grew|growth|up|down|jump|drop|gain|lost|loss|slip|surge|climb|edge|YoY|QoQ|MoM|higher|lower|change)', re.I)
SKIP_CTX = re.compile(r'(?:[1-4]Q|M|H|FY)$')


def figures_from(text):
    out = []
    if not text:
        return out
    for m in NUM.finditer(text):
        num = m.group('num'); pre = (m.group('pre') or '').strip(); post = (m.group('post') or '').strip()
        s, e = m.span()
        before = text[max(0, s - 3):s]
        after = text[e:e + 3]
        # skip parts of period tokens (3Q26, 9M26), Bloomberg codes and bare years / day numbers in dates
        if re.match(r'^[QMH]\d', text[e - len(num) - 0:e + 2][len(num):] or '') or re.match(r'^[QMH]', after):
            continue
        if re.search(r'[A-Za-z]$', before) and not pre:
            continue
        if not pre and not post and re.fullmatch(r'(19|20)\d{2}', num):
            continue
        if not pre and not post and re.match(r'^\s?(?:January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\b', text[e:e + 12]):
            continue
        if not pre and not post and re.search(r'(?:January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\.?\s$', text[max(0, s - 11):s]):
            continue
        val = float(num.replace(',', ''))
        if m.group('neg'):
            val = -val
        unit = None
        if post in ('%', 'percent', 'per cent'):
            unit = '%'
        elif post:
            p = post.replace('million', 'mn').replace('billion', 'bn').replace('trillion', 'tn')
            unit = (pre + ' ' + p).strip() if pre else p
        elif pre:
            unit = pre
        sent_start = max(text.rfind('. ', 0, s), 0)
        sent_end = text.find('. ', e)
        sent = text[sent_start: sent_end if sent_end > 0 else len(text)]
        pm = PERIOD.search(sent)
        ctx = text[max(0, s - 40):s]
        is_change = 1 if unit == '%' and CHANGE_WORDS.search(ctx + text[e:e + 12]) else 0
        out.append({'raw': text[s:e].strip(), 'value': val, 'unit': unit, 'period': pm.group(0) if pm else None,
                    'is_change': is_change})
    return out


def num_or_none(raw):
    if raw is None:
        return None
    t = norm(raw).replace('SAR', '').replace('bps', '').replace('x', '').strip()
    neg = t.startswith('(') and t.endswith(')')
    t = t.strip('()').replace(',', '').replace('%', '').strip()
    if t in ('', '-', 'N/A', 'NA', 'n/a', 'NM', 'nm'):
        return None
    try:
        v = float(t)
    except ValueError:
        return None
    return -v if neg else v


CODE = re.compile(r'\(([A-Z0-9][A-Z0-9&.\-]*)\s+AB\)')
SOURCE = re.compile(r'\(([^()]{2,60})\)\s*\.?\s*$')


def first_code(t):
    m = CODE.search(t or '')
    return m.group(1) if m else None


def source_of(t):
    m = SOURCE.search(t or '')
    if m and not m.group(1).endswith(' AB'):
        return m.group(1).strip()
    return None


def pair_by_code(en_list, ar_list):
    """Pair EN and AR bullets. Same Bloomberg code -> pair (even if order differs).
    Bullets without a code pair by position among the leftovers. Fixed rule, no judgment."""
    ar_left = list(range(len(ar_list)))
    match = {}
    for i, e in enumerate(en_list):
        c = first_code(e[2])
        if not c:
            continue
        for j in ar_left:
            if first_code(ar_list[j][2]) == c:
                match[i] = j; ar_left.remove(j); break
    out = []
    for i, e in enumerate(en_list):
        if i in match:
            out.append((e, ar_list[match[i]], 'code' if match[i] == i else 'code_moved'))
        else:
            out.append((e, None, None))
    # fill unmatched EN with leftover AR in order
    for k, (e, a, how) in enumerate(out):
        if a is None and ar_left:
            j = ar_left.pop(0)
            out[k] = (e, ar_list[j], 'position')
    for j in ar_left:
        out.append((None, ar_list[j], 'ar_only'))
    return out


EN_MON = {m: i for i, m in enumerate(['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'], 1)}


def cal_date(raw):
    m = re.match(r'^(\d{1,2})-([A-Za-z]{3})-(\d{2})$', norm(raw))
    if m and m.group(2).title() in EN_MON:
        return f'20{m.group(3)}-{EN_MON[m.group(2).title()]:02d}-{int(m.group(1)):02d}'
    return None


# ---------------- table helpers ----------------
def title_of(t):
    return next((c for c in t['rows'][0] if c), '') if t['rows'] else ''


def find_table(deck, *needles):
    out = []
    for t in deck['tables']:
        ti = ' '.join(c for r in t['rows'][:2] for c in r if c).lower()
        if any(n.lower() in ti for n in needles):
            out.append(t)
    return out


def results_rows(t, lang):
    """Data rows: the TASI code cell (EN column 2, AR second-to-last column) is a 4-digit code."""
    rows = []
    for ri, r in enumerate(t['rows']):
        c = r[1] if lang == 'EN' else (r[-2] if len(r) >= 2 else '')
        if re.fullmatch(r'\d{4}', c):
            rows.append((ri, r, c))
    return rows


def calendar_rows(t):
    """Data rows: below the 'Date' header row, above the 'Source:' row."""
    out = []
    for ri, r in enumerate(t['rows']):
        if any(DATE_CELL.search(c) for c in r):
            out.append((ri, r))
    return out


DATE_CELL = re.compile(r'^\d{1,2}-[A-Za-z]{3}-\d{2}$|^[0-9٠-٩]{1,2}\s*-?\s*[^\s\d٠-٩,،-]+\s*-?\s*[,،]?\s*[0-9٠-٩]{4}$')


def main(src, dbpath):
    if os.path.exists(dbpath):
        os.remove(dbpath)
    con = sqlite3.connect(dbpath)
    con.executescript(open(os.path.join(HERE, 'schema.sql'), encoding='utf-8').read())
    now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    def deck(d, lang):
        # 16 Jul 2026 is saved as "... EN 16.pptx": the day number after the language is accepted
        for name in (f'ANB Daily Market Watch - {lang} - {d}.pptx', f'ANB Daily Market Watch - {lang}.pptx',
                     f'ANB Daily Market Watch - {lang} {d}.pptx', f'ANB Daily Market Watch - {lang} {int(d[6:])}.pptx'):
            hit = glob.glob(os.path.join(src, '**', d, name), recursive=True)
            if hit:
                return hit
        return []
    days = sorted({os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(src, '**', 'ANB Daily Market Watch - EN*.pptx'), recursive=True)})
    days = [d for d in days if re.fullmatch(r'\d{8}', d) and deck(d, 'EN')]
    for d in days:
        en_p = deck(d, 'EN')[0]
        ar_l = deck(d, 'AR')
        ed = f'{d[:4]}-{d[4:6]}-{d[6:]}'
        en = read_deck(en_p, 'EN')
        ar = read_deck(ar_l[0], 'AR') if ar_l else None
        pe, pe_raw = printed_date(en)
        pa, pa_raw = printed_date(ar) if ar else (None, None)
        con.execute('INSERT INTO editions VALUES (?,?,?,?,?,?,?)',
                    (ed, pe, pa, os.path.basename(en_p), os.path.basename(ar_l[0]) if ar_l else None, 'v1', now))
        for lang, p, raw in (('EN', pe, pe_raw), ('AR', pa, pa_raw)):
            if p != ed:
                con.execute('INSERT INTO date_mismatches VALUES (?,?,?,?)', (ed, lang, p, f'printed: {raw}'))
            if raw:
                con.execute('INSERT INTO printed_labels VALUES (?,?,?,?,?)', (ed, lang, 1, 'printed_date', raw))

        def issue(section, msg):
            con.execute('INSERT INTO import_issues VALUES (?,?,?)', (ed, section, msg))

        def add_item(section, pos, slide, ten, tar, ref, extra_type=None, code=None, tag_text=None):
            ty, _ = tag(section, tag_text if tag_text is not None else ten, extra_type)
            status = 'paired' if (ten and tar) else ('en_only' if ten else 'ar_only')
            cur = con.execute('INSERT INTO items (edition_date,section,position,slide,type,text_en,text_ar,company_code,source,pair_status,src_ref) '
                              'VALUES (?,?,?,?,?,?,?,?,?,?,?)',
                              (ed, section, pos, slide, ty, ten, tar, code or first_code(ten) or first_code(tar),
                               source_of(ten), status, ref))
            iid = cur.lastrowid
            if section not in ('Results', 'Event calendar', 'Economic calendar'):
                for k, f in enumerate(figures_from(ten), 1):
                    con.execute('INSERT INTO figures (item_id,ord,raw,value,unit,period,is_change) VALUES (?,?,?,?,?,?,?)',
                                (iid, k, f['raw'], f['value'], f['unit'], f['period'], f['is_change']))
            return iid

        # ---- text boxes: MKT (Global + TASI), ECO, CORP ----
        def box_paras(deck, box):
            out = []
            if not deck:
                return out
            for b in deck['boxes']:
                if b['box'] == box:
                    for pi, p in enumerate(b['paras'], 1):
                        out.append((b['slide'], f"s{b['slide']}.box{b['idx']}.p{pi}", p))
            return out

        for d_ in (en, ar):
            if d_:
                for b in d_['boxes']:
                    if b['box'] is None:
                        issue('?', f"{d_['lang']} slide {b['slide']} text box at {b['top']:.2f} in has no section header above it")
        mk_en, mk_ar = box_paras(en, 'MKT'), box_paras(ar, 'MKT')
        if len(mk_en) != len(mk_ar):
            issue('TASI/Global', f'market box paragraphs EN {len(mk_en)} vs AR {len(mk_ar)}')
        gpos = tpos = 0
        for e, a in zip_longest(mk_en, mk_ar):
            ten = e[2] if e else None
            sec = 'TASI' if (ten and re.match(r'^TASI\b', ten)) else 'Global'
            if ten is None:
                sec = 'TASI' if (a and re.search(r'تاسي|المؤشر العام|السوق الرئيسية', a[2][:60])) else 'Global'
            if sec == 'TASI':
                tpos += 1; pos = tpos
            else:
                gpos += 1; pos = gpos
            if a and sec == 'TASI' and not re.search(r'تاسي|المؤشر العام|السوق الرئيسية|المؤشر الرئيسي', a[2][:80]):
                issue('TASI', f'AR paragraph paired with EN TASI bullet does not mention TASI: {a[2][:60]}')
            add_item(sec, pos, (e or a)[0], ten, a[2] if a else None, (e or a)[1])
        for box, sec in (('ECO', 'Economic'), ('CORP', 'Corporate')):
            pe_, pa_ = box_paras(en, box), box_paras(ar, box)
            if len(pe_) != len(pa_):
                issue(sec, f'paragraph count EN {len(pe_)} vs AR {len(pa_)}')
            pairs = pair_by_code(pe_, pa_)
            for i, (e, a, how) in enumerate(pairs, 1):
                ten, tar = (e[2] if e else None), (a[2] if a else None)
                if how == 'code_moved':
                    issue(sec, f'{first_code(ten)}: AR bullet is in a different position than EN; paired by company code')
                add_item(sec, i, (e or a)[0], ten, tar, (e or a)[1])

        # ---- results tables ----
        en_res = [(t, r) for t in find_table(en, 'Result') for r in results_rows(t, 'EN')]
        ar_res = [(t, r) for t in (find_table(ar, 'إعلانات النتائج') if ar else []) for r in results_rows(t, 'AR')]
        ar_by_code = {}
        for t, (ri, r, code) in ar_res:
            ar_by_code.setdefault(code, []).append(r)
        foot_period = None
        for lang_, deck_, nm in (('EN', en, 'Result'), ('AR', ar, 'إعلانات النتائج')):
            if not deck_:
                continue
            for t in find_table(deck_, nm):
                data = {ri for ri, _, _ in results_rows(t, lang_)}
                for ri, r in enumerate(t['rows']):
                    if ri not in data and any(r):
                        con.execute('INSERT INTO printed_labels VALUES (?,?,?,?,?)', (ed, lang_, t['slide'], f'results.r{ri}', ' | '.join(r)))
                        m = re.search(r'\*\s*For\s+(\S+)', ' '.join(r))
                        if m and lang_ == 'EN':
                            foot_period = m.group(1)
        for pos, (t, (ri, r, code)) in enumerate(en_res, 1):
            ar_row = ar_by_code.get(code, [None]).pop(0) if ar_by_code.get(code) else None
            if ar_row is None:
                issue('Results', f'TASI code {code} in EN results table but not in AR')
            chg = num_or_none(r[5]) if len(r) > 5 else None
            ty = None if chg is None else ('profit_up' if chg > 0 else ('profit_down' if chg < 0 else 'flat'))
            cur_p = num_or_none(r[3]) if len(r) > 3 else None
            if cur_p is not None and cur_p < 0:
                ty = 'loss'
            bbg = r[2].replace(' AB', '').strip() if len(r) > 2 else None
            iid = add_item('Results', pos, t['slide'], ' | '.join(r), ' | '.join(ar_row) if ar_row else None,
                           f"s{t['slide']}.results.r{ri}", extra_type=ty, code=bbg)
            hdr = t['rows'][2] if len(t['rows']) > 2 else []
            names = ['company', 'tasi_code', 'bloomberg', 'current', 'prior', 'chg_sar_mn', 'chg_pct', 'consensus', 'variance_pct']
            units = [None, None, None, 'SAR mn', 'SAR mn', 'SAR mn', '%', 'SAR mn', '%']
            for k in range(3, min(len(r), 9)):
                per = hdr[k] if k in (3, 4) and k < len(hdr) else None
                if per and r[0].endswith('*') and foot_period:
                    per = foot_period + (' (prior year)' if k == 4 else '')
                con.execute('INSERT INTO figures (item_id,ord,raw,value,unit,period,is_change) VALUES (?,?,?,?,?,?,?)',
                            (iid, k - 2, r[k], num_or_none(r[k]), units[k], per or names[k], 1 if k in (6, 8) else 0))
        for code, left in ar_by_code.items():
            for r in left:
                issue('Results', f'TASI code {code} in AR results table but not in EN')
                add_item('Results', 999, None, None, ' | '.join(r), 'ar.results')

        # ---- calendars ----
        for kind, en_n, ar_n, sec in (('event', 'EVENT CALENDAR', 'تقويم الأحداث', 'Event calendar'),
                                      ('economic', 'ECONOMIC CALENDAR', 'التقويم الاقتصادي', 'Economic calendar')):
            et = find_table(en, en_n)
            at = find_table(ar, ar_n) if ar else []
            if kind == 'economic' and ar and not at:
                # AR economic calendar sometimes has a blank title cell; it is the 4-column table below the event calendar
                at = [t for t in ar['tables'] if t['slide'] == 2 and t['rows'] and len(t['rows'][0]) == 4
                      and not title_of(t)]
            for lang, ts in (('EN', et), ('AR', at)):
                for t in ts:
                    for ri, r in enumerate(t['rows']):
                        if any(r) and not any(DATE_CELL.search(c) for c in r):
                            con.execute('INSERT INTO printed_labels VALUES (?,?,?,?,?)', (ed, lang, t['slide'], f'{kind}.r{ri}', ' | '.join(r)))
            er = [(t, ri, r) for t in et for ri, r in calendar_rows(t)]
            ar_ = [(t, ri, r) for t in at for ri, r in calendar_rows(t)]
            if len(er) != len(ar_):
                issue(sec, f'rows EN {len(er)} vs AR {len(ar_)}')
            for pos, (e, a) in enumerate(zip_longest(er, ar_), 1):
                r = e[2] if e else []
                ra = a[2] if a else []
                if kind == 'event':
                    date_raw, comp, ev = (r + ['', '', ''])[:3]
                    ev_a, comp_a, _ = (ra + ['', '', ''])[:3]
                    iid = add_item(sec, pos, 2, ' | '.join(r) if r else None, ' | '.join(ra) if ra else None,
                                   f"s{(e or a)[0]['slide']}.{kind}.r{(e or a)[1]}", tag_text=ev)
                    con.execute('INSERT INTO calendar (edition_date,kind,position,event_date,event_date_raw,company_en,company_ar,event_en,event_ar,prior,estimate,item_id) '
                                'VALUES (?,?,?,?,?,?,?,?,?,?,?,?)', (ed, kind, pos, cal_date(date_raw), date_raw, comp, comp_a, ev, ev_a, None, None, iid))
                else:
                    date_raw, ev, prior, est = (r + ['', '', '', ''])[:4]
                    est_a, prior_a, ev_a, _ = (ra + ['', '', '', ''])[:4]
                    iid = add_item(sec, pos, 2, ' | '.join(r) if r else None, ' | '.join(ra) if ra else None,
                                   f"s{(e or a)[0]['slide']}.{kind}.r{(e or a)[1]}", tag_text=ev)
                    con.execute('INSERT INTO calendar (edition_date,kind,position,event_date,event_date_raw,company_en,company_ar,event_en,event_ar,prior,estimate,item_id) '
                                'VALUES (?,?,?,?,?,?,?,?,?,?,?,?)', (ed, kind, pos, cal_date(date_raw), date_raw, None, None, ev, ev_a, prior, est, iid))

        # ---- slide 1 index table + cards ----
        idx = [t for t in en['tables'] if t['slide'] == 1 and len(t['rows']) >= 4 and len(t['rows'][0]) == 18]
        md = {'edition_date': ed}
        if idx:
            r = idx[0]['rows'][3]
            keys = ['dod_pct', 'mtd_pct', 'ytd_pct', 'value_dod_pct', 'value_3m_pct', 'value_6m_pct', '1y_pct', '3y_pct', '5y_pct']
            first = 'tasi' if 'TASI' in idx[0]['rows'][0][0] else 'nomu'
            second = 'nomu' if first == 'tasi' else 'tasi'
            for k, key in enumerate(keys):
                md[f'{first}_{key}'] = num_or_none(r[k]); md[f'{second}_{key}'] = num_or_none(r[9 + k])
            for ri, row in enumerate(idx[0]['rows'][:3]):
                con.execute('INSERT INTO printed_labels VALUES (?,?,?,?,?)', (ed, 'EN', 1, f'index.hdr{ri}', ' | '.join(row)))
            con.execute('INSERT INTO printed_labels VALUES (?,?,?,?,?)', (ed, 'EN', 1, 'index.r3', ' | '.join(r)))
        else:
            issue('market_daily', 'EN slide 1 index table not found')
        if ar:
            for t in ar['tables']:
                if t['slide'] == 1 and len(t['rows']) >= 4 and len(t['rows'][0]) == 18:
                    for ri, row in enumerate(t['rows'][:4]):
                        con.execute('INSERT INTO printed_labels VALUES (?,?,?,?,?)', (ed, 'AR', 1, f'index.r{ri}', ' | '.join(row)))
        for lang_, deck_ in (('EN', en), ('AR', ar)):
            for t in (deck_['texts'] if deck_ else []):
                if t['slide'] == 1 and 1.3 <= t['top'] <= 2.4:
                    for p in t['paras']:
                        con.execute('INSERT INTO printed_labels VALUES (?,?,?,?,?)', (ed, lang_, 1, 'card', p))
        for t in en['texts']:
            if t['slide'] != 1 or t['top'] > 2.4 or t['top'] < 1.3:
                continue
            s = ' '.join(t['paras'])
            side = 'tasi' if t['left'] < 4.2 else 'nomu'
            m = re.fullmatch(r'[\d,]+\.\d+', s)
            if m and 1.45 < t['top'] < 1.8 and t['w'] > 1.0:
                md[f'{side}_close'] = num_or_none(s)
            m = re.search(r'Value Traded\s+SAR\s+([\d.,]+)\s*(bn|mn)', s)
            if m:
                v = float(m.group(1).replace(',', ''))
                if side == 'tasi':
                    md['tasi_value_sar_bn'] = v if m.group(2) == 'bn' else v / 1000
                else:
                    md['nomu_value_sar_mn'] = v if m.group(2) == 'mn' else v * 1000
        cols = ','.join(md.keys())
        con.execute(f'INSERT INTO market_daily ({cols}) VALUES ({",".join("?" * len(md))})', list(md.values()))

        # ---- slide 3 tables -> market_data ----
        ar_rows = []
        if ar:
            for t in ar['tables']:
                if t['slide'] == 3:
                    for r in t['rows']:
                        nums = [c for c in r[:-1] if c]
                        if r[-1] and nums and all(num_or_none(c) is not None or c in ('N/A', '-') for c in nums):
                            ar_rows.append(r)            # data row: label last, numbers before it
                        elif any(r):
                            con.execute('INSERT INTO printed_labels VALUES (?,?,?,?,?)', (ed, 'AR', 3, 'slide3.hdr', ' | '.join(r)))
        ar_used = set()
        for t in [t for t in en['tables'] if t['slide'] == 3]:
            block = title_of(t); hdr = None; row_ord = 0
            for ri, r in enumerate(t['rows']):
                if ri == 0 or (r[0] and not any(r[1:])):
                    block = r[0] or block
                    con.execute('INSERT INTO printed_labels VALUES (?,?,?,?,?)', (ed, 'EN', 3, f'block', r[0] or block))
                    continue
                if not any(r):
                    continue
                if r[1] in ('Last Close',) or (not r[0] and r[1]):
                    hdr = r
                    con.execute('INSERT INTO printed_labels VALUES (?,?,?,?,?)', (ed, 'EN', 3, f'hdr:{block}', ' | '.join(r)))
                    continue
                row_ord += 1
                vals = r[1:]
                # AR label: AR rows are mirrored (label last); match on the same printed numbers
                lab_ar = None
                for j, ra in enumerate(ar_rows):
                    if j not in ar_used and len(ra) == len(r) and list(reversed(ra[:-1])) == vals:
                        lab_ar = ra[-1]; ar_used.add(j); break
                if lab_ar is None:
                    issue('market_data', f'no AR row with the same numbers for "{block} / {r[0]}"')
                for k, raw in enumerate(vals, 1):
                    metric = (hdr[k] if hdr and k < len(hdr) and hdr[k] else f'col{k}')
                    con.execute('INSERT OR REPLACE INTO market_data VALUES (?,?,?,?,?,?,?,?)',
                                (ed, block, row_ord, r[0], metric, num_or_none(raw), raw, lab_ar))
        # AR slide-3 rows whose printed numbers differ from every EN row: keep them verbatim
        for j, ra in enumerate(ar_rows):
            if j not in ar_used:
                con.execute('INSERT INTO printed_labels VALUES (?,?,?,?,?)', (ed, 'AR', 3, 'slide3.ar_row_differs_from_en', ' | '.join(ra)))
    pair_fixes.apply(con)
    tidy.apply(con)
    con.commit()
    con.close()


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
