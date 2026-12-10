"""Flag past AR calendar rows whose event wording is wrong or off today's house form. Text is never edited.
Saad 10 Dec 2026 7:33 PM PKT: "flag the errors in the historical database" (13 Dec backtest, items 1-3). Re-runnable.
Flags (item_flags, one row per calendar row via calendar.item_id):
  ar_bonus_am    "صباحًا" ("AM") inside the bonus ratio, a translation slip: never teaches the bonus form
  ar_event_bad   AR text missing, empty, misplaced bracket, or a different event ("مكالمة الأرباح" = earnings call)
  ar_form_old    dividend distribution or capital-change EGM row not in the form the last finals use:
                 distribution "توزيع أرباح نقدية (N ريال للسهم)" (Nov-Dec 2026: 20 of 29 rows),
                 EGM "اجتماع الجمعية العامة غير العادية (...)" (the last two finals, 25 Nov and 3 Dec)
                 wording only; never teaches the form
Item 4 (AR source line "إنفستينغ.كوم") is a build error, not a history error: nothing flagged."""
import sqlite3, re
c = sqlite3.connect('dmw/history/dmw_history.sqlite')
AT = '2026-12-10T19:33+05:00'
for f in ('ar_bonus_am', 'ar_event_bad', 'ar_form_old'):
    c.execute('delete from item_flags where flag=?', (f,))
n = {'ar_bonus_am': 0, 'ar_event_bad': 0, 'ar_form_old': 0}
DIV = re.compile(r'^توزيع أرباح نقدية \([\d.,]+ ريال للسهم\)$')
EGM = re.compile(r'^اجتماع الجمعية العامة غير العادية \(')
def flag(iid, f, why, dec):
    c.execute('insert into item_flags values (?,?,?,?,?)', (iid, f, why, dec, AT)); n[f] += 1
for iid, en, ar in c.execute("select item_id, event_en, event_ar from calendar where kind='event'").fetchall():
    a = (ar or '').strip()
    if 'صباح' in a:
        flag(iid, 'ar_bonus_am', f'"صباحًا" (AM) in the ratio: {a}', 'translation error; never teaches the bonus form')
        continue
    if en.startswith('Cash Dividend Distribution'):
        if not a or a.startswith('(') or not a.startswith(('توزيع', 'صرف')):
            flag(iid, 'ar_event_bad', f'AR text wrong or broken: "{a}"', 'error; never teaches any form')
        elif not DIV.match(a):
            flag(iid, 'ar_form_old', f'not the current form "توزيع أرباح نقدية (N ريال للسهم)": {a}', 'wording only; never teaches the form')
    elif re.match(r'(?i)extraordinary general meeting \(capital', en) and not EGM.match(a):
        flag(iid, 'ar_form_old', f'not the current form "اجتماع الجمعية العامة غير العادية (...)": {a}', 'wording only; never teaches the form')
c.commit(); print(n)
