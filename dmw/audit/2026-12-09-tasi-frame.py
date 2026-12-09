"""Derive the TASI bullet frame from the 100 final TASI bullets (history DB, 15 Jul - 6 Dec 2026).
Each sentence is reduced to a pattern (numbers -> N, company 'Name (TICK AB)' -> CO, sector -> SECTOR)
and patterns are counted, split by up/down day and by month."""
import sqlite3,re,collections,sys
c=sqlite3.connect('dmw/history/dmw_history.sqlite')
rows=c.execute("select edition_date,text_en from v_tasi order by edition_date").fetchall()
def norm(s):
    s=re.sub(r"[A-Z][^()]*?\([A-Z0-9]+ AB\)","CO",s)
    s=re.sub(r"The (.+?) (sector|sectors|index|Index) (was|were)",r"The SECTOR \2 \3",s)
    s=re.sub(r"-?\d[\d,]*\.?\d*","N",s)
    return s
def split(t):
    t=t.replace(' (Tadawul)','')
    return [x.strip() for x in re.split(r'(?<=\.)\s+(?=[A-Z])',t) if x.strip()]
out=collections.defaultdict(collections.Counter);last={}
for d,t in rows:
    s=split(t);dirn='up' if re.match(r'TASI (rose|gained|climbed|increased|closed [\d.]+% higher|edged up|advanced)',t) else ('down' if re.match(r'TASI (fell|declined|dropped|decreased|slipped|lost|closed [\d.]+% lower|edged down)',t) else 'other')
    for i,x in enumerate(s[:4]):
        p=norm(x);out[(dirn,i+1)][p]+=1;last[(dirn,i+1,p)]=d
for k in sorted(out):
    print('\n==',k,sum(out[k].values()))
    for p,n in out[k].most_common(8): print(f'{n:3d} last {last[(k[0],k[1],p)]}  {p}')
