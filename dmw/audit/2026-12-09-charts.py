import json, datetime as dt, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.dates as md
from matplotlib.ticker import FuncFormatter, MultipleLocator
plt.rcParams['font.family']='Segoe UI'
plt.rcParams['svg.fonttype']='none'
import logging; logging.getLogger('matplotlib.font_manager').setLevel(logging.ERROR)
W,H=3.75,2.20
t=json.load(open('/tmp/ch/tasi.json'))
t=[(dt.date.fromisoformat(d),c,v) for d,c,v in t]
last=t[-1][0]
win=[r for r in t if r[0]>=dt.date(2025,1,1)]
y52=[r[1] for r in t if r[0]>last-dt.timedelta(weeks=52)]
hi,lo=max(y52),min(y52)
print('52W high',hi,'low',lo,'sessions',len(y52),'window rows',len(win))
x=[r[0] for r in win]; c=[r[1] for r in win]; v=[r[2]/1e6 for r in win]
fig,ax=plt.subplots(figsize=(W,H),dpi=300)
ax2=ax.twinx(); ax.set_zorder(ax2.get_zorder()+1); ax.patch.set_visible(False)
ax2.fill_between(x,v,color='#A6A6A6',lw=0,label='Val RHS (SAR mn)')
ax2.set_ylim(0,20000); ax2.yaxis.set_major_locator(MultipleLocator(4000))
ax.plot(x,c,color='#61A8FF',lw=1,label='Index')
ax.plot([x[0],x[-1]],[hi,hi],ls=(0,(1,1)),color='#00B050',lw=1.4,label='52W High')
ax.plot([x[0],x[-1]],[lo,lo],ls=(0,(1,1)),color='#FF0000',lw=1.4,label='52W Low')
f=FuncFormatter(lambda a,p:f'{a:,.0f}')
for a in (ax,ax2):
  a.yaxis.set_major_formatter(f); a.tick_params(labelsize=7,length=0)
  for s in a.spines.values(): s.set_visible(False)
ax.xaxis.set_major_locator(md.MonthLocator()); ax.xaxis.set_major_formatter(md.DateFormatter('%b-%y'))
plt.setp(ax.get_xticklabels(),rotation=90)
ax.set_xlim(x[0],x[-1]); ax.margins(x=0)
import math
ax.set_ylim(math.floor(min(c+[lo])/500)*500, math.ceil(max(c+[hi])/500)*500); ax.yaxis.set_major_locator(MultipleLocator(500))
h1,l1=ax2.get_legend_handles_labels(); h2,l2=ax.get_legend_handles_labels()
HD=dict(zip(l1+l2,h1+h2));o=['Val RHS (SAR mn)','52W High','Index','52W Low']
fig.legend([HD[k] for k in o],o,loc='upper center',ncol=2,fontsize=7,frameon=False,bbox_to_anchor=(0.5,1.0),handlelength=2.5,columnspacing=1.5)
fig.subplots_adjust(left=0.13,right=0.88,top=0.80,bottom=0.22)
fig.savefig('/tmp/ch/tasi_perf.svg'); plt.close(fig)

# sector YTD
S={'Energy':(4545.15,5131.43),'Materials':(4943.15,4637.24),'Capital Goods':(14929.93,12293.92),'Commercial & Prof Svc':(4034.81,2789.99),'Transportation':(4936.44,3648.81),'Consumer Durables & Apparel':(3536.37,2858.24),'Consumer Services':(3521.91,3145.00),'Media & Entertainment':(16204.73,6225.06),'Cons Disc Dist & Retail':(7437.36,7081.39),'Cons Staples Dist & Retail':(5704.27,4796.10),'Food & Beverages':(4346.55,4124.95),'Household & Personal Products':(4568.37,4271.41),'Health Care Equip & Svc':(9868.07,7949.08),'Pharma Biotech & Life Sci':(4373.02,3844.63),'Banks':(12255.19,11900.22),'Financial Services':(5404.05,4344.39),'Insurance':(7446.71,8503.60),'Software & Services':(58137.42,54029.89),'Telecom Services':(8762.59,8109.31),'Utilities':(7283.40,7064.87),'REITs':(2921.67,2507.58),'Real Estate Mgmt & Dev':(2877.48,2785.32)}
y={k:(b/a-1)*100 for k,(a,b) in S.items()}
r=sorted(y.items(),key=lambda z:-z[1])
for k,val in r: print(f'{k:32s} {val:7.1f}%')
sel=r[:5]+r[-5:]
fig,ax=plt.subplots(figsize=(W,H),dpi=300)
SH={'Real Estate Mgmt & Dev':'RE Mgmt & Dev','Health Care Equip & Svc':'Healthcare','Commercial & Prof Svc':'Comm. & Prof. Svc','Media & Entertainment':'Media & Ent.'}
names=[SH.get(k,k) for k,_ in sel]; vals=[v for _,v in sel]
ax.bar(range(10),vals,width=0.35,color=['#002060' if v>=0 else '#FF0000' for v in vals])
for i,v in enumerate(vals):
  ax.text(i,v+(1.5 if v>=0 else -1.5),f'{v:.1f}%',ha='center',va='bottom' if v>=0 else 'top',fontsize=6)
ax.axhline(0,color='#D9D9D9',lw=0.6)
ax.set_xticks(range(10)); ax.set_xticklabels(names,rotation=90,fontsize=6)
ax.yaxis.set_major_formatter(FuncFormatter(lambda a,p:f'{a:.1f}%')); ax.tick_params(labelsize=6,length=0)
ax.yaxis.set_major_locator(MultipleLocator(10))
for s in ax.spines.values(): s.set_visible(False)
lo_=min(vals); ax.set_ylim(min(-10,(int(lo_/10)-1)*10), max(10,(int(max(vals)/10)+1)*10))
ax.xaxis.set_ticks_position('bottom')
for lab in ax.get_xticklabels(): lab.set_y(lab.get_position()[1])
ax.tick_params(axis='x',pad=2)
fig.subplots_adjust(left=0.12,right=0.98,top=0.95,bottom=0.36)
fig.savefig('/tmp/ch/sector_ytd.svg'); plt.close(fig)
