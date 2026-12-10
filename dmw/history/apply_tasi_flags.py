"""Flag past finals that differ from today's rules (13 Dec backtest, items 5-6 and the TREE differences). Text is never edited.
Saad 10 Dec 2026 7:35 PM PKT: "flag the errors in the database, so we know next time". Re-runnable.
item_flags (TASI bullets):
  tasi_form_off      opening verb, trading value sentence or sector sentence off TREE E3 (Saad's 9 Dec rules);
                     wording only, never teaches the TASI frame
  sector_tie_unclear plural "sectors were the top ..." tie: E3 does not say if a tie is on shown (1 dp) or
                     Tadawul (2 dp) figures; open question, never teaches the tie rule
  ar_sector_space    Arabic sector name "المنتجات المنزلية و الشخصية" (stray space after و, as Tadawul prints it)
edition_flags:
  s3_names_off (EN)  slide 3 sector/company labels not Tadawul's names (TREE H5.1, H5.3)
  ar_sector_space (AR) same stray space in a slide 3 sector label
  ar_date_digits (AR) slide 1 date in Arabic-Indic digits; since 10 Dec 2026 Western digits (Saad's call)
Item 7 (no Sunday calendar rows on 13 Dec) is a fact about 13 Dec, not a history error: nothing flagged."""
import sqlite3, re, csv, json, sys, glob
sys.path.insert(0, 'dmw/lib')
from tasi_bullet import FIRST, SECF
c = sqlite3.connect('dmw/history/dmw_history.sqlite')
AT = '2026-12-10T19:35+05:00'
for f in ('tasi_form_off', 'sector_tie_unclear', 'ar_sector_space'):
    c.execute('delete from item_flags where flag=?', (f,))
for f in ('s3_names_off', 'ar_sector_space', 'ar_date_digits'):
    c.execute('delete from edition_flags where flag=?', (f,))
n = {}
def iflag(iid, f, why, dec):
    c.execute('insert into item_flags values (?,?,?,?,?)', (iid, f, why, dec, AT)); n[f] = n.get(f, 0) + 1
def eflag(d, lang, f, why, dec):
    c.execute('insert into edition_flags values (?,?,?,?,?,?)', (d, lang, f, why, dec, AT)); n[f + ' ' + lang] = n.get(f + ' ' + lang, 0) + 1

def band(a): return 0 if a < 1 else 1 if a < 5 else 2 if a < 9.5 else 3
for iid, t, ta in c.execute("select item_id, text_en, text_ar from items where section='TASI'").fetchall():
    off = []
    if t:
        m = re.match(r'TASI (.+?) (\d+\.\d)% \(', t)
        if m:
            p = float(m.group(2)); dn = bool(re.search(r'\(-', t)) or bool(re.search(r'fell|declin|drop|down|slump|plung|lost|decreas|lower', m.group(1)))
            want = FIRST[band(p)][dn]
            if p == 0: off.append(f'opening "{m.group(1)} 0.0%": E3 flat form is "closed flat at N (N points)"')
            elif m.group(1) != want: off.append(f'opening verb "{m.group(1)}" for {p}%: E3 "{want}"')
        elif not t.startswith(('TASI closed flat at', 'TASI closed unchanged at')):
            off.append('opening not "TASI [verb] X% (N points) to close at N."')
        if not re.search(r'Trading value (increased|decreased) by \d+\.\d% compared with the previous session\.', t):
            off.append('trading value sentence not "Trading value increased/decreased by X% compared with the previous session."')
        s = re.search(r'The (.+?) sectors? (?:was|were) the top (\w+?)s?, (\w+(?: \w+)?) (\d+\.\d)%', t)
        if s:
            role, verb, sp = s.group(2), s.group(3), float(s.group(4))
            if role not in ('gainer', 'laggard'): off.append(f'sector role "top {role}": E3 "top gainer"/"top laggard"')
            w = SECF[band(sp)][role in ('laggard', 'loser', 'decliner')]
            if verb != w: off.append(f'sector verb "{verb}" for {sp}%: E3 "{w}"')
            if ' sectors were ' in t:
                iflag(iid, 'sector_tie_unclear', s.group(0), 'settled 10 Dec 2026 8:50 PM: tie = same shown (1 dp) figure (E3); wording only')
        else:
            off.append('no E3 sector sentence')
        if off: iflag(iid, 'tasi_form_off', '; '.join(off), 'wording only; never teaches the TASI frame')
    if ta and 'و الشخصية' in ta:
        iflag(iid, 'ar_sector_space', 'stray space: "المنتجات المنزلية و الشخصية"', 'spelling; never teaches the Arabic sector name')

# slide 3 labels: Tadawul sector names (Indices Performance reads) + H5.3 short names; companies: Tadawul short names
secs = set()
for f in glob.glob('dmw/audit/data/*/indices-performance-extract.json'):
    for txt in json.load(open(f, encoding='utf-8')).values():
        m = re.match(r'(.+?) -?[\d,]+\.\d+ -?[\d.]+% \|\|', txt if isinstance(txt, str) else '')
        if m: secs.add(m.group(1))
secs |= {'Consumer Discretionary', 'Consumer Staples'}
comps = {r['Short Name - English'] for r in csv.DictReader(open('dmw/data/companies.csv', encoding='utf-8'))}
for d, in c.execute('select distinct edition_date from market_data').fetchall():
    bad_s = sorted({l for (l,) in c.execute("select distinct row_label from market_data where edition_date=? and block like '%SECTORS%'", (d,)) if l not in secs})
    bad_c = sorted({l for (l,) in c.execute("select distinct row_label from market_data where edition_date=? and block like '%COMPANIES%'", (d,)) if l not in comps})
    if bad_s or bad_c:
        eflag(d, 'EN', 's3_names_off', f'{len(bad_s)} sector + {len(bad_c)} company labels not Tadawul names, e.g. ' + '; '.join((bad_s + bad_c)[:4]),
              'labels only; never teaches slide 3 names (TREE H5.1, H5.3)')
    if c.execute("select 1 from market_data where edition_date=? and row_label_ar like '%و الشخصية%'", (d,)).fetchone():
        eflag(d, 'AR', 'ar_sector_space', 'slide 3 label "المنتجات المنزلية و الشخصية"', 'spelling; never teaches the Arabic sector name')
for d, t in c.execute("select edition_date, text from printed_labels where ref='printed_date' and lang='AR'").fetchall():
    if re.search('[٠-٩]', t):
        eflag(d, 'AR', 'ar_date_digits', f'"{t}": Arabic-Indic digits', 'since 10 Dec 2026 Western digits (Saad); never teaches the date digits')
# sector_wrong: the top two sectors showed the same 1 dp figure and the bullet named the SMALLER mover alone
# (2 dp from the sector CSV closes). Saad 10 Dec 2026 7:42 PM PKT: "yes flag as error".
c.execute("delete from item_flags where flag='sector_wrong'")
WRONG = {'2026-07-20': 'named Cons. Disc. Dist & Retail (-2.08%) alone; Household & Personal Products -2.11% moved more (both -2.1%)',
         '2026-08-16': 'named Health Care Equipment & Svc (-1.70%) alone; Software & Services -1.74% moved more (both -1.7%)',
         '2026-09-08': 'named Transportation (-1.16%) alone; Household & Personal Products -1.19% moved more (both -1.2%)'}
for d, why in WRONG.items():
    for (iid,) in c.execute("select item_id from items where section='TASI' and edition_date=?", (d,)).fetchall():
        iflag(iid, 'sector_wrong', why, 'error; never teaches the sector pick')
c.commit(); print(n)
print('sector names checked against:', len(secs), '| companies:', len(comps))
