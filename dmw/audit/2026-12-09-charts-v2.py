import json, datetime as dt, math, logging, matplotlib
matplotlib.use('Agg'); logging.getLogger('matplotlib.font_manager').setLevel(logging.ERROR)
import matplotlib.pyplot as plt, matplotlib.dates as md
from matplotlib.ticker import FuncFormatter, MultipleLocator
import sys
FMT=sys.argv[1] if len(sys.argv)>1 else 'png'
U=sys.argv[2] if len(sys.argv)>2 else 'bn'
DIV=1e6 if U=='mn' else 1e9
SUF=''
plt.rcParams.update({'font.family':['Segoe UI','Inter'],'svg.fonttype':'none','font.size':7})
NAVY,TXT,RULE,LB,GRN,RED,GRY='#002060','#241F20','#D9D9D9','#BDD6EE','#00B050','#FF0000','#7F7F7F'
W,H=3.75,2.20
t=[(dt.date.fromisoformat(d),c,v) for d,c,v in json.load(open('tasi.json'))]
last=t[-1][0]
win=[r for r in t if r[0]>=dt.date(2025,1,1)]
y52=[r[1] for r in t if r[0]>last-dt.timedelta(weeks=52)]
hi,lo=max(y52),min(y52)
x=[r[0] for r in win]; c=[r[1] for r in win]; v=[r[2]/DIV for r in win]
fig,ax=plt.subplots(figsize=(W,H),dpi=300)
ax2=ax.twinx(); ax.set_zorder(ax2.get_zorder()+1); ax.patch.set_visible(False)
ax2.fill_between(x,v,color=LB,lw=0,label=f'Value Traded, SAR {U} (RHS)')
ax2.set_ylim(0,20000/(1 if U=='mn' else 1000)); ax2.yaxis.set_major_locator(MultipleLocator(5000/(1 if U=='mn' else 1000)))
ax.plot(x,c,color=NAVY,lw=0.9,label='TASI',zorder=5)
for y,col,lab in ((hi,GRN,'52W High'),(lo,RED,'52W Low')):
  ax.axhline(y,color=col,lw=0.6,ls=(0,(3,2)),label=lab)
ax.annotate(f'{c[-1]:,.0f}',(x[-1],c[-1]),xytext=(3,0),textcoords='offset points',fontsize=6,color='white',va='center',ha='left',
  bbox=dict(boxstyle='square,pad=0.15',fc=NAVY,ec='none'),annotation_clip=False)
ax.set_ylim(math.floor(min(c+[lo])/1000)*1000, math.ceil(max(c+[hi])/1000)*1000)
ax.yaxis.set_major_locator(MultipleLocator(1000))
ax.grid(axis='y',color=RULE,lw=0.4); ax.set_axisbelow(True)
f=FuncFormatter(lambda a,p:f'{a:,.0f}')
for a in (ax,ax2):
  a.yaxis.set_major_formatter(f if (a is ax or U=='mn') else FuncFormatter(lambda q,p:f'{q:,.0f}')); a.tick_params(labelsize=6,length=0,colors=GRY)
  for s in a.spines.values(): s.set_visible(False)
ax.spines['bottom'].set_visible(True); ax.spines['bottom'].set_color(RULE); ax.spines['bottom'].set_linewidth(0.6)
ax.xaxis.set_major_locator(md.MonthLocator(bymonth=[1,4,7,10])); ax.xaxis.set_major_formatter(md.DateFormatter('%b-%y'))
ax.set_xlim(x[0],x[-1]+dt.timedelta(days=2))
h1,l1=ax.get_legend_handles_labels(); h2,l2=ax2.get_legend_handles_labels()
h1,l1,h2,l2=[h1[0],h2[0]],[l1[0],l2[0]],h1[1:],l1[1:]
fig.legend(h1+h2,l1+l2,loc='upper center',ncol=4,fontsize=6,frameon=False,bbox_to_anchor=(0.5,1.0),handlelength=1.4,columnspacing=0.7,handletextpad=0.4,labelcolor=TXT)
fig.subplots_adjust(left=0.12,right=0.89,top=0.88,bottom=0.10)
fig.savefig(f'tasi_perf_v2{SUF}.{FMT}'); plt.close(fig)

S={'Energy':(4545.15,5131.43),'Materials':(4943.15,4637.24),'Capital Goods':(14929.93,12293.92),'Commercial & Prof Svc':(4034.81,2789.99),'Transportation':(4936.44,3648.81),'Consumer Durables & Apparel':(3536.37,2858.24),'Consumer Services':(3521.91,3145.00),'Media & Entertainment':(16204.73,6225.06),'Cons Disc Dist & Retail':(7437.36,7081.39),'Cons Staples Dist & Retail':(5704.27,4796.10),'Food & Beverages':(4346.55,4124.95),'Household & Personal Products':(4568.37,4271.41),'Health Care Equip & Svc':(9868.07,7949.08),'Pharma Biotech & Life Sci':(4373.02,3844.63),'Banks':(12255.19,11900.22),'Financial Services':(5404.05,4344.39),'Insurance':(7446.71,8503.60),'Software & Services':(58137.42,54029.89),'Telecom Services':(8762.59,8109.31),'Utilities':(7283.40,7064.87),'REITs':(2921.67,2507.58),'Real Estate Mgmt & Dev':(2877.48,2785.32)}
r=sorted(((k,(b/a-1)*100) for k,(a,b) in S.items()),key=lambda z:-z[1])
sel=r[:5]+r[-5:]
fig,ax=plt.subplots(figsize=(W,H),dpi=300)
ys=[0,1,2,3,4,5.6,6.6,7.6,8.6,9.6]
vals=[v for _,v in sel]
ax.barh(ys,vals,height=0.62,color=[GRN if v>=0 else RED for v in vals])
for y,v in zip(ys,vals):
  pass
SHORT={'Banks': 'Banks', 'Capital Goods': 'Capital Goods', 'Consumer Durables & Apparel': 'Consumer Durables', 'Consumer Services': 'Consumer Services', 'Commercial & Prof Svc': 'Commercial Services', 'Energy': 'Energy', 'Financial Services': 'Financial Services', 'Food & Beverages': 'Food & Beverages', 'Cons Staples Dist & Retail': 'Staples Retail', 'Health Care Equip & Svc': 'Healthcare', 'Insurance': 'Insurance', 'Materials': 'Materials', 'Media & Entertainment': 'Media', 'Pharma Biotech & Life Sci': 'Pharma & Biotech', 'Real Estate Mgmt & Dev': 'Real Estate Mgmt', 'REITs': 'REITs', 'Cons Disc Dist & Retail': 'Discretionary Retail', 'Software & Services': 'Software & Services', 'Telecom Services': 'Telecom', 'Transportation': 'Transportation', 'Utilities': 'Utilities', 'Household & Personal Products': 'Household Products'}
ax.set_yticks(ys); ax.set_yticklabels([SHORT[k] for k,_ in sel],fontsize=6,color=TXT)
ax.invert_yaxis(); ax.axvline(0,color=GRY,lw=0.6)
ax.axhline(4.8,color=RULE,lw=0.5,ls=(0,(2,2)))
ax.set_xlim(math.floor(min(vals)/10)*10, max(math.ceil(max(vals)/10)*10,10))
ax.xaxis.set_major_locator(MultipleLocator(20 if max(vals)-min(vals)>40 else 10))
ax.xaxis.set_major_formatter(FuncFormatter(lambda a,p:f'{a:.0f}%')); ax.tick_params(axis='x',labelsize=6,colors=GRY); ax.grid(axis='x',color=RULE,lw=0.4); ax.set_axisbelow(True); ax.tick_params(length=0)
for s in ax.spines.values(): s.set_visible(False)
fig.subplots_adjust(left=0.30,right=0.98,top=0.93,bottom=0.10)
fig.canvas.draw(); rr=fig.canvas.get_renderer()
lw=max(t.get_window_extent(rr).width for t in ax.get_yticklabels())/fig.dpi
fig.subplots_adjust(left=(lw+0.12)/W,right=0.96)
fig.savefig(f'sector_ytd_v2.{FMT}'); plt.close(fig)
