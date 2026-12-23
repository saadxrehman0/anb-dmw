"""No gaps in the past editions (TREE B5): a week of fictional runs in a throwaway clone, through the real scripts
(close_gaps.py, rank.py, write_edition.py). Checks that what the TEAM published is what counts as "ran", not the run's own list:
  - an item the team published is left out the next day, also one the team added itself;
  - an item the run made but the team took out may still run;
  - a final that is late is an ALERT every day and is loaded as soon as it appears; a final changed later is read again;
  - a hole in a market CSV is an ALERT; the Economic slots refill when an item is left out.
Run: python3 dmw/tests/test_history.py"""
import csv, datetime as dt, os, subprocess, sys, tempfile
from pptx import Presentation
from pptx.util import Inches

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
T = tempfile.mkdtemp(prefix='dmw-history-').replace('\\', '/'); R = f'{T}/repo'; FIN = f'{T}/finals'
ENV = dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8', HOME=T, USERPROFILE=T); ENV.pop('DMW_FINALS_DIR', None)


def git(*c, cwd=None):
    return subprocess.run(['git', *c], cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace', check=True).stdout


git('clone', '-q', '--bare', REPO, f'{T}/origin.git'); git('push', '-q', '-f', f'{T}/origin.git', 'HEAD:refs/heads/main', cwd=REPO)
subprocess.run(['git', '-C', f'{T}/origin.git', 'branch', '-D', 'dmw-runs'], capture_output=True)
git('clone', '-q', '-b', 'main', f'{T}/origin.git', R)
git('worktree', 'add', '-q', '--detach', f'{T}/runs', cwd=R); git('checkout', '-q', '--orphan', 'dmw-runs', cwd=f'{T}/runs'); git('rm', '-rqf', '.', cwd=f'{T}/runs')
for c in (R, f'{T}/runs'):
    git('config', 'user.email', 'test@example.invalid', cwd=c); git('config', 'user.name', 'test', cwd=c)
for f in os.listdir(f'{R}/dmw/past-editions/editions'):                    # the history ends on 10 Dec, as it did on the 15 Dec run
    if f > '2026-12-10.csv': os.remove(f'{R}/dmw/past-editions/editions/{f}')


def py(*a, finals=True):
    r = subprocess.run([sys.executable, *a], cwd=R, env=dict(ENV, **({'DMW_FINALS_DIR': FIN} if finals else {})), capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    assert 'Traceback' not in r.stderr, r.stderr[-2500:]
    return r.returncode, r.stdout


CO = [c for c in csv.DictReader(open(f'{REPO}/dmw/data/companies.csv', encoding='utf-8')) if c['Market Type'] == 'Main'][:12]


# Made-up items in the house form: they must pass the writing gate (TREE C9, 17 Dec 2026), which rank.py runs first, so each one
# is a different story, of a normal length, with its Arabic.
AR = {}
MADE_UP = [
    ('signed a SAR 111.1 mn contract with a made-up client to build a data center in Riyadh, with a positive financial impact expected in 1Q27.',
     'وقعت {} عقداً بقيمة 111.1 مليون ريال مع عميل خيالي لبناء مركز بيانات في الرياض، ومن المتوقع أن يظهر الأثر المالي الإيجابي في الربع الأول من 2027.'),
    ('obtained a SAR 222.2 mn Shariah-compliant credit facility from a made-up lender to fund working capital for three years. Promissory notes and pledged invented equipment secure the borrowing.',
     'حصلت {} على تسهيلات ائتمانية متوافقة مع الشريعة بقيمة 222.2 مليون ريال من ممول خيالي لتمويل رأس المال العامل لمدة ثلاث سنوات، بضمان سندات لأمر ومعدات خيالية مرهونة.'),
    ('recommended a cash dividend of SAR 333.3 mn to its shareholders for 2H26, subject to the general assembly approval. Eligibility and distribution dates will be announced later.',
     'أوصت {} بتوزيع أرباح نقدية بقيمة 333.3 مليون ريال على مساهميها عن النصف الثاني من 2026، بعد موافقة الجمعية العامة، على أن يعلن عن تاريخي الأحقية والتوزيع لاحقاً.'),
    ('completed the acquisition of a fictional insurance broker in Jeddah for SAR 444.4 mn, financed from its own resources. The purchase widens the product range offered to retail customers.',
     'أتمت {} الاستحواذ على وسيط تأمين خيالي في جدة مقابل 444.4 مليون ريال، بتمويل من مواردها الذاتية، بهدف توسيع المنتجات المقدمة للأفراد.'),
    ('started commercial operations at an invented logistics warehouse in Dammam, which cost SAR 555.5 mn and employs local staff. Cold storage rooms will open there afterwards.',
     'بدأت {} التشغيل التجاري لمستودع لوجستي خيالي في الدمام، والذي بلغت تكلفته 555.5 مليون ريال ويوظف كوادر محلية، على أن تفتتح غرف التبريد لاحقاً.')]


def story(k):
    c = CO[k]; en, ar = MADE_UP[k]; t = f"{c['Long Name - English']} ({c['Bloomberg Ticker']}) {en} (Argaam)"
    AR[t] = ar.format(f"{c['Long Name - Arabic']} ({c['Bloomberg Ticker']})") + ' (أرقام)'; return t


def made_up(en, ar):
    AR[en + ' (Argaam)'] = ar + ' (أرقام)'; return en + ' (Argaam)'


def final(ed, corp, eco=('The fictional ministry index rose 3.1% in a made-up month. (Argaam)',)):
    """Publish a final in the team's layout: <yyyy>/03. Submission/<mm. Mon>/<yyyymmdd>/."""
    d = dt.date.fromisoformat(ed); p = f"{FIN}/{d:%Y}/03. Submission/{d:%m}. {d:%b}/{d:%Y%m%d}"; os.makedirs(p, exist_ok=True)
    MON = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
    for lang, heads, date in (('EN', ('Major Economic/Sector News', 'Major Corporate News'), f"{d:%A}, {d:%B} {d.day}, {d.year}"),
                              ('AR', ('أخبار اقتصادية/قطاعية رئيسية', 'أهم أخبار الشركات'), f'{d.day} {MON[d.month - 1]} {d.year}')):
        prs = Presentation(); prs.slide_height = Inches(11)
        s = [prs.slides.add_slide(prs.slide_layouts[6]) for _ in range(3)][0]

        def box(top, w, text):
            s.shapes.add_textbox(Inches(0.3), Inches(top), Inches(w), Inches(0.3)).text_frame.text = text
        box(0.5, 3, date); box(6, 7, heads[0]); box(6.3, 7, '\n'.join(eco)); box(8, 7, heads[1]); box(8.3, 7, '\n'.join(corp))
        prs.save(f'{p}/ANB Daily Market Watch - {lang}.pptx')


def gaps_left(g):
    """The gap step's ALERTs, the day-before figures apart (those depend on the repo's own data, tested at the end)."""
    return [x for x in g.splitlines() if x.startswith('ALERT') and 'day before' not in x]


def run(ed, stories, eco=(), finals=True):
    """One run day: close the gaps, rank the day's candidates, save the run's own edition. Returns (gap output, picked, left out)."""
    rc, gaps = py('dmw/ops/close_gaps.py', ed, finals=finals)
    N = f'{R}/dmw/news/{ed}'; os.makedirs(N, exist_ok=True)
    if os.path.exists(f'{N}/candidates.csv'):                               # the real day's sweep, copied with the repo: not this test's
        os.remove(f'{N}/candidates.csv')
    cols = 'id found_pkt source url title company_code triage reason section type_code group topic value_sar published_pkt text_en text_ar'.split()
    rows = [dict(id=f'c{i}', section='Corporate', group='3', topic='', value_sar=str(900 - i), text_en=t) for i, t in enumerate(stories)]
    rows += [dict(id=f'e{i}', section='Economic', group='', topic='1', value_sar='', text_en=t) for i, t in enumerate(eco)]
    with open(f'{N}/items.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, cols); w.writeheader()
        w.writerows(dict(r, source='Argaam', triage='in', title=r['id'], text_ar=AR[r['text_en']]) for r in rows)
    _, ranked = py('dmw/news/rank.py', ed, '2026-12-10')
    rd = lambda f: list(csv.DictReader(open(f'{N}/{f}', encoding='utf-8')))
    py('dmw/past-editions/write_edition.py', ed, f'{T}/runs/runs/{ed}')
    git('add', '-A', cwd=f'{T}/runs'); git('commit', '-qm', ed, cwd=f'{T}/runs'); git('push', '-q', 'origin', 'HEAD:dmw-runs', cwd=f'{T}/runs')
    return rc, gaps, {r['text_en'] for r in rd('picks.csv')}, {r['id']: r['reason'] for r in rd('left-out.csv')}, ranked


A, B, C, D, X = map(story, range(5))
# Sunday 13 Dec: history complete to 10 Dec
rc, g, picked, left, _ = run('2026-12-13', [A, B])
assert not gaps_left(g) and picked == {A, B}, (g, left)
final('2026-12-13', [A, X])                                                # the team took B out and added X
# Monday: A and X ran; B did not, so it may run
rc, g, picked, left, _ = run('2026-12-14', [A, B, X, C])
assert not gaps_left(g) and picked == {B, C} and left == {'c0': 'ran on 13/12', 'c2': 'ran on 13/12'}, (g, picked, left)
chg = [(r['change'], r['text_en']) for r in csv.DictReader(open(f'{R}/dmw/past-editions/changes/2026-12-13.csv', encoding='utf-8')) if r['section'] == 'Corporate']
assert sorted(chg) == sorted([('taken out', B), ('added', X)]), chg
# Tuesday: Monday's final is not there yet: an ALERT from the gap step and from the ranking, and the run's own list stands in
rc, g, picked, left, ranked = run('2026-12-15', [C, D])
assert rc == 1 and 'ALERT the 2026-12-14 edition is missing' in g and picked == {D} and left['c0'] == 'ran on 14/12', (g, picked, left)
# it arrives late, without C: the next check the same morning picks it up
final('2026-12-14', [B])
rc, g, picked, left, _ = run('2026-12-15', [C, D, B])
assert not gaps_left(g) and picked == {C, D} and left == {'c2': 'ran on 14/12'}, (g, picked, left)
# Wednesday: Tuesday's final was read, then the team changed it: the changed one counts
final('2026-12-15', [C]); py('dmw/ops/close_gaps.py', '2026-12-16'); final('2026-12-15', [D])
rc, g, picked, left, _ = run('2026-12-16', [C, D])
assert not gaps_left(g) and picked == {C} and left == {'c1': 'ran on 15/12'}, (g, picked, left)
# no folder set on the laptop and no run the day before: never silent, in both places
for f in os.listdir(f'{R}/dmw/past-editions/editions'):
    if f > '2026-12-10.csv': os.remove(f'{R}/dmw/past-editions/editions/{f}')
git('rm', '-rqf', 'runs/2026-12-16', cwd=f'{T}/runs'); git('commit', '-qm', 'x', cwd=f'{T}/runs'); git('push', '-q', 'origin', 'HEAD:dmw-runs', cwd=f'{T}/runs')
rc, g, picked, left, ranked = run('2026-12-17', [D], finals=False)
assert rc == 1 and g.count('no finals folder is set') == 4 and 'ALERT repeat check has no 2026-12-16 edition' in ranked, (g, ranked)
# an Economic item that ran: the next candidate takes its slot; a company never seen before is left out
E1 = made_up('Saudi Arabia\'s fictional cement sales reached SAR 1.1 bn in October 2026, up from a made-up level a year earlier. Imagined factories in the northern provinces supplied most of the additional volume, while exports stayed flat because shipping remained expensive.',
             'بلغت مبيعات الأسمنت الخيالي في السعودية 1.1 مليار ريال في أكتوبر 2026، ارتفاعاً من مستوى خيالي قبل عام. ووفرت مصانع خيالية في المناطق الشمالية معظم الكميات الإضافية، بينما استقرت الصادرات بسبب ارتفاع تكاليف الشحن.')
E2 = made_up('Invented port traffic through Jeddah grew 2.2% MoM, as imaginary container volumes recovered after summer maintenance. Food importers accounted for the largest part of arrivals, and the pretend authority plans two new berths to shorten waiting times for vessels.',
             'نمت حركة الموانئ الخيالية عبر جدة بنسبة 2.2% على أساس شهري، مع تعافي أحجام الحاويات الوهمية بعد صيانة الصيف. وشكل مستوردو الأغذية الجزء الأكبر من الواردات، وتخطط الهيئة الوهمية لإنشاء رصيفين جديدين لتقليص انتظار السفن.')
E3 = made_up('Pretend housing loans to individuals totaled SAR 3.3 bn during 3Q26, according to an imaginary central bank bulletin. Apartments drew most new borrowers, villas came second, and average repayment periods lengthened slightly as families looked for lower monthly instalments.',
             'بلغت القروض السكنية الوهمية للأفراد 3.3 مليار ريال خلال الربع الثالث من 2026، وفقاً لنشرة خيالية للبنك المركزي. واستحوذت الشقق على معظم المقترضين الجدد، تلتها الفلل، وطالت فترات السداد قليلاً مع سعي الأسر إلى أقساط شهرية أقل.')
Z = made_up('Zorblatt Fictional Hotels Co. opened its first made-up hotel in Abha, with 120 rooms and a conference hall for business visitors. Another property is planned beside the seafront in Yanbu.',
            'افتتحت شركة زوربلات للفنادق الخيالية أول فندق لها في أبها، ويضم 120 غرفة وقاعة مؤتمرات لزوار الأعمال، كما تخطط لفندق آخر على الواجهة البحرية في ينبع.')
final('2026-12-17', [A], eco=[E1])
rc, g, picked, left, _ = run('2026-12-20', [Z], eco=[E1, E2, E3])
assert picked == {E2, E3} and left == {'e0': 'ran on 17/12', 'c0': 'no past item on this company'}, (picked, left)
# a hole in a market CSV, not at its end
p = f'{R}/dmw/data/market/Banks.csv'; s = open(p, encoding='utf-8', newline='').read().splitlines(True)
open(p, 'w', encoding='utf-8', newline='').writelines(x for x in s if not x.startswith('2026-12-08,'))
rc, g = py('dmw/ops/close_gaps.py', '2026-12-16')
assert rc == 1 and 'ALERT Banks has no row for 2026-12-08' in g, g
# yesterday's figure blank in another series: named (FX is not checked since 21 Dec 2026)
p = f'{R}/dmw/data/market/Global indices.csv'; s = open(p, encoding='utf-8', newline='').read().splitlines(True)
open(p, 'w', encoding='utf-8', newline='').writelines(x for x in s if not x.startswith('2026-12-11,'))
rc, g = py('dmw/ops/close_gaps.py', '2026-12-15')
assert rc == 1 and 'MSCI World 11/12' in g, g
# the run itself does this first, before any page is read, and again before the news
r = subprocess.run([sys.executable, 'dmw/ops/dmw_run.py', '--edition', '2026-12-15', '--no-wait', '--dry'], cwd=R, env=ENV, capture_output=True, text=True, encoding='utf-8')
o = r.stdout; first = o.index('close_gaps.py')
assert first < o.index('claude -p') and o.count('close_gaps.py') >= 3, o[:3000]
print('ALL PASS')
