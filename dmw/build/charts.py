"""DMW charts for one market date, TREE A2c designs (first written for the 10 Dec 2026 audit edition).
Every input is read from the repo market CSVs (dmw/data/market) up to the market date; sector names are the
slide 3 table names (Tadawul's names with the two H5.3 short forms; Saad, 11 Dec 2026, C5).
Usage: python dmw/build/charts.py <market date> <out dir> [ar]
With "ar": the Arabic deck charts (TREE "Arabic deck: the same three charts with Arabic labels"), written as
tasi_perf_ar.svg / sector_ytd_ar.svg; legend words as past AR finals print them (Saad's sample, 10 Dec 2026: تاسي, القيمة (… ريال), عالي, منخفض), sector names = Tadawul
Indices Performance page in Arabic (dmw/extracts/<date>/indices-performance-ar-names.json).
Draws tasi_perf.svg (A2c.1) and sector_ytd.svg (A2c.3), except those stopped in dmw/lib/stopped_charts.py (all three charts since
23 Dec 2026, Atif). P/E & DY (A2c.2) is DEPRECATED (Atif, 22 Dec 2026): never drawn."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import stopped_charts                                                       # noqa: E402
if {'tasi_perf', 'sector_ytd'} <= stopped_charts.FILES:
    print('no chart drawn: all stopped (dmw/lib/stopped_charts.py)'); sys.exit(0)
import os, csv, sys, math, datetime as dt, logging, matplotlib, openpyxl
matplotlib.use('Agg'); logging.getLogger('matplotlib.font_manager').setLevel(logging.ERROR)
import matplotlib.pyplot as plt, matplotlib.dates as md
from matplotlib.ticker import FuncFormatter, MultipleLocator
M = dt.date.fromisoformat(sys.argv[1]); OUT = sys.argv[2]; AR = len(sys.argv) > 3 and sys.argv[3] == 'ar'
import json, re
T_ = (lambda en, ar: ar) if AR else (lambda en, ar: en)
SFX = '_ar' if AR else ''
MON_AR = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
plt.rcParams.update({'font.family': ['Segoe UI', 'Inter', 'DejaVu Sans'], 'svg.fonttype': 'none', 'font.size': 7, 'svg.hashsalt': 'dmw'})
NAVY, TXT, RULE, LB, GRN, RED, GRY = '#002060', '#241F20', '#D9D9D9', '#BDD6EE', '#00B050', '#FF0000', '#7F7F7F'
W, H = 3.75, 2.20
def rows(n):
    return [(dt.date.fromisoformat(r['Date']), float(r['Close']), float(r['Value (SAR)'] or 'nan'))
            for r in csv.DictReader(open(f'dmw/data/market/{n}.csv', encoding='utf-8')) if r['Close'] and dt.date.fromisoformat(r['Date']) <= M]
# --- A2c.1 TASI Performance
TKSVG = ('<svg xmlns="http://www.w3.org/2000/svg" width="360" height="211" viewBox="0 0 360 211">'
         '<rect x="160" y="93" width="40" height="24" fill="#FFFF00"/><text x="180" y="110" font-family="Segoe UI,sans-serif" '
         'font-size="16" text-anchor="middle">?</text></svg>')
def tk_chart(name, why):
    # B-07 (audit 12 Dec 2026): a missing row makes the chart TK and an ALERT for the chat, never a crash (TREE B4.4, E1, K1.3).
    open(f'{OUT}/{name}{SFX}.svg', 'w', encoding='utf-8').write(TKSVG); print(f'ALERT {name} chart is TK: {why}')
t = rows('TASI'); last = t[-1][0]
TASI_OK = last == M
if not TASI_OK and 'tasi_perf' not in stopped_charts.FILES: tk_chart('tasi_perf', f'TASI CSV ends {last}, not {M}')
def tasi_chart():
    win = [r for r in t if r[0] >= dt.date(2025, 1, 1)]
    y52 = [r[1] for r in t if r[0] > last - dt.timedelta(weeks=52)]
    hi, lo = max(y52), min(y52)
    x = [r[0] for r in win]; c = [r[1] for r in win]; v = [r[2] / 1e9 for r in win]
    fig, ax = plt.subplots(figsize=(W, H), dpi=300)
    ax2 = ax.twinx(); ax.set_zorder(ax2.get_zorder() + 1); ax.patch.set_visible(False)
    ax2.fill_between(x, v, color=LB, lw=0, label=T_('Value Traded, SAR bn (RHS)', 'القيمة (مليار ريال)'))
    ax2.set_ylim(0, 20); ax2.yaxis.set_major_locator(MultipleLocator(5))
    ax.plot(x, c, color=NAVY, lw=0.9, label=T_('TASI', 'تاسي'), zorder=5)
    for y, col, lab in ((hi, GRN, T_('52W High', 'عالي')), (lo, RED, T_('52W Low', 'منخفض'))):
        ax.axhline(y, color=col, lw=0.6, ls=(0, (3, 2)), label=lab)
    ax.annotate(f'{c[-1]:,.0f}', (x[-1], c[-1]), xytext=(3, 0), textcoords='offset points', fontsize=6, color='white', va='center', ha='left',
                bbox=dict(boxstyle='square,pad=0.15', fc=NAVY, ec='none'), annotation_clip=False)
    ax.set_ylim(math.floor(min(c + [lo]) / 1000) * 1000, math.ceil(max(c + [hi]) / 1000) * 1000)
    ax.yaxis.set_major_locator(MultipleLocator(1000))
    ax.grid(axis='y', color=RULE, lw=0.4); ax.set_axisbelow(True)
    for a in (ax, ax2):
        a.yaxis.set_major_formatter(FuncFormatter(lambda q, p: f'{q:,.0f}')); a.tick_params(labelsize=6, length=0, colors=GRY)
        for s in a.spines.values(): s.set_visible(False)
    ax.spines['bottom'].set_visible(True); ax.spines['bottom'].set_color(RULE); ax.spines['bottom'].set_linewidth(0.6)
    ax.xaxis.set_major_locator(md.MonthLocator(bymonth=[1, 4, 7, 10])); ax.xaxis.set_major_formatter(FuncFormatter(lambda q, p: f"{MON_AR[md.num2date(q).month - 1]}-{md.num2date(q):%y}") if AR else md.DateFormatter('%b-%y'))
    ax.set_xlim(x[0], x[-1] + dt.timedelta(days=2))
    h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
    fig.legend([h1[0], h2[0]] + h1[1:], [l1[0], l2[0]] + l1[1:], loc='upper center', ncol=4, fontsize=6, frameon=False, bbox_to_anchor=(0.5, 1.0),
               handlelength=1.4, columnspacing=0.7, handletextpad=0.4, labelcolor=TXT)
    fig.subplots_adjust(left=0.12, right=0.89, top=0.88, bottom=0.10)
    fig.savefig(f'{OUT}/tasi_perf{SFX}.svg', metadata={'Date': None}); plt.close(fig)
    print(f'TASI chart: {len(win)} sessions to {last}, 52W high {hi:,.2f} low {lo:,.2f}')
if TASI_OK and 'tasi_perf' not in stopped_charts.FILES: tasi_chart()
# --- A2c.3 Sector Performance YTD
FILE = {'Energy': 'Energy', 'Materials': 'Materials', 'Capital Goods': 'Capital Goods', 'Commercial & Professional Svc': 'Commercial and Prof Svc',
        'Transportation': 'Transportation', 'Consumer Durables & Apparel': 'Consumer Durables and Apparel', 'Consumer Services': 'Consumer Services',
        'Media and Entertainment': 'Media and Entertainment', 'Consumer Discretionary Distribution & Retail': 'Cons Disc Dist and Retail',
        'Consumer Staples Distribution & Retail': 'Cons Staples Dist and Retail', 'Food & Beverages': 'Food and Beverages',
        'Household & Personal Products': 'Household and Personal Products', 'Health Care Equipment & Svc': 'Health Care Equip and Svc',
        'Pharma, Biotech & Life Science': 'Pharma Biotech and Life Sci', 'Banks': 'Banks', 'Financial Services': 'Financial Services',
        'Insurance': 'Insurance', 'Software & Services': 'Software and Services', 'Telecommunication Services': 'Telecom Services',
        'Utilities': 'Utilities', 'REITs': 'REITs', "Real Estate Mgmt & Dev't": 'Real Estate Mgmt and Dev'}
# Chart names = the slide 3 table names: Tadawul's names with the two H5.3 short forms (Saad, 11 Dec 2026 12:11 AM PKT; C5).
H53 = {'Consumer Discretionary Distribution & Retail': 'Consumer Discretionary', 'Consumer Staples Distribution & Retail': 'Consumer Staples'}
SHORT = {k.lower(): H53.get(k, k) for k in FILE}
if AR:
    D_ = f'dmw/extracts/{M}/'
    if os.path.exists(D_ + 'indices-performance-ar-names.json') and os.path.exists(D_ + 'indices-performance-extract.json'):
        SA = json.load(open(D_ + 'indices-performance-ar-names.json', encoding='utf-8'))
        SE = json.load(open(D_ + 'indices-performance-extract.json', encoding='utf-8'))
        CODE = {re.match(r"(.+?) -?[\d,]+\.\d+ ", t).group(1).lower(): k for k, t in SE.items()}
        SHORT = {k: SA[CODE[k]] for k in SHORT if k in CODE and CODE[k] in SA}
    else:                                           # AR sector names not read yet: chart labels stay English
        print('ALERT Arabic sector names not read (indices-performance-ar-names.json missing): AR sector chart labels in English')
ytd, miss = [], []
for tad, f in FILE.items():
    s = rows(f)
    if s[-1][0] != M: miss.append(f); continue
    base = [r for r in s if r[0] < dt.date(M.year, 1, 1)][-1][1]
    ytd.append((SHORT[tad.lower()], (s[-1][1] / base - 1) * 100))
def sector_chart():
    r = sorted(ytd, key=lambda z: -z[1]); sel = r[:5] + r[-5:]
    fig, ax = plt.subplots(figsize=(W, H), dpi=300)
    ys = [0, 1, 2, 3, 4, 5.6, 6.6, 7.6, 8.6, 9.6]; vals = [v for _, v in sel]
    ax.barh(ys, vals, height=0.62, color=[GRN if v >= 0 else RED for v in vals])
    ax.set_yticks(ys); ax.set_yticklabels([k for k, _ in sel], fontsize=6, color=TXT)
    ax.invert_yaxis(); ax.axvline(0, color=GRY, lw=0.6); ax.axhline(4.8, color=RULE, lw=0.5, ls=(0, (2, 2)))
    ax.set_xlim(math.floor(min(vals) / 10) * 10, max(math.ceil(max(vals) / 10) * 10, 10))
    ax.xaxis.set_major_locator(MultipleLocator(20 if max(vals) - min(vals) > 40 else 10))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda a, p: f'{a:.0f}%')); ax.tick_params(axis='x', labelsize=6, colors=GRY)
    ax.grid(axis='x', color=RULE, lw=0.4); ax.set_axisbelow(True); ax.tick_params(length=0)
    for s in ax.spines.values(): s.set_visible(False)
    fig.subplots_adjust(left=0.30, right=0.98, top=0.93, bottom=0.10)
    fig.canvas.draw(); rr = fig.canvas.get_renderer()
    lw = max(tl.get_window_extent(rr).width for tl in ax.get_yticklabels()) / fig.dpi
    fig.subplots_adjust(left=(lw + 0.12) / W, right=0.96)
    fig.savefig(f'{OUT}/sector_ytd{SFX}.svg', metadata={'Date': None}); plt.close(fig)
    print('Sector YTD chart:', ', '.join(f'{k} {v:.2f}%' for k, v in sel))
if 'sector_ytd' in stopped_charts.FILES: pass
elif miss: tk_chart('sector_ytd', 'no row for ' + str(M) + ' in ' + ', '.join(miss))
else: sector_chart()
