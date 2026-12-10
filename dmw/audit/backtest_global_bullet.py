"""Backtest the Global bullet rules (TREE F2-F6) and the 10 Dec draft frames against past EN finals."""
import re, sqlite3, sys, collections
DB='dmw/history/dmw_history.sqlite'
c=sqlite3.connect(DB)
rows=c.execute("select edition_date,text_en from v_global where text_en is not null order by edition_date").fetchall()
IDX=['Nikkei 225','Hang Seng','CSI 300','MSCI Asia Pacific','MSCI AC Asia Pacific','S&P 500','Nasdaq','Dow Jones','Dow','Kospi','KOSPI','Shanghai','ASX']
UP=r'(rose|increased|was up|were up|gained|climbed|advanced|added|higher|up)'
DN=r'(fell|declined|was down|dropped|lost|decreased|slipped|lower|down)'
def split(t):
    # split into US part and Asia part at first sentence mentioning Asian
    m=re.search(r'(?:(?<=\. )|^)[^.]*\bAsia',t)
    return (t[:m.start()],t[m.start():]) if m else (t,'')
def parse(part):
    """return list of (index, signed pct, raw) in order of appearance, plus lede direction word"""
    sents=re.split(r'(?<=%)\.|(?<=respectively)\.|(?<=each)\.',part)
    names=[(m.start(),m.group(0)) for m in re.finditer('|'.join(re.escape(i) for i in IDX),part)]
    pcts=[(m.start(),m.group(1)) for m in re.finditer(r'(\d+\.\d+)%',part)]
    return names,pcts
stats=collections.Counter(); notes=collections.defaultdict(list)
for d,t in rows:
    stats['bullets']+=1
    if not t.rstrip().endswith('(Reuters)'): notes['no (Reuters) credit'].append(d)
    if re.search(r'\b0\.0%',t): notes['prints 0.0%'].append(d)
    for m in re.finditer(r'(\d+\.\d\d)%',t):
        v=float(m.group(1))
        stats['2dp figures']+=1
        if v>=0.05: notes['2dp used for move >= 0.05%'].append((d,m.group(0)))
    us,asia=split(t)
    for lab,part in (('US',us),('Asia',asia)):
        if not part: continue
        lede=part.split('. ')[0]
        mixed='mixed' in lede
        # directions of figures: look at verbs near each pct
        segs=re.split(r'\bwhile\b|, but\b|;',part[len(lede):])
        dirs=set()
        for s in segs:
            if not re.search(r'\d%',s): continue
            if re.search(DN,s) and not re.search(UP,s): dirs.add('down')
            elif re.search(UP,s) and not re.search(DN,s): dirs.add('up')
            else: dirs.add('both')
        if 'flat' in part[len(lede):]: dirs.add('flat')
        stats[f'{lab} parts']+=1
        if mixed and len(dirs)==1 and 'both' not in dirs:
            notes[f'{lab}: lede says mixed, figures one way']=notes[f'{lab}: lede says mixed, figures one way']+[d]
        if (not mixed) and ('both' in dirs or len(dirs)>1):
            notes[f'{lab}: figures mixed, lede not "mixed"']+= [d]
        if lab=='Asia':
            for i in ['MSCI Asia Pacific','MSCI AC Asia Pacific','Kospi','KOSPI','Shanghai']:
                if i in part: stats[f'Asia uses {i}']+=1
        # order: within one direction clause, numbers descending
        for s in segs:
            v=[float(x) for x in re.findall(r'(\d+\.\d+)%',s)]
            if len(v)>1 and v!=sorted(v,reverse=True): notes[f'{lab}: not largest-first within a direction'].append((d,v))
    for fr in ['followed by the S&P 500, which rose','followed by the','which rose','while the','respectively','each']:
        if fr in t: stats[f'frame "{fr}"']+=1
    if re.search(r'followed by [^.]*while',t): notes['"followed by ..., while" in one sentence'].append(d)
# slide-3 tie: US bullet % vs slide 3 %Δ for same edition
tie=collections.Counter(); diffs=[]
for d,t in rows:
    us,_=split(t)
    for name,row in (('S&P 500','US (S&P500)'),('Nasdaq','Nasdaq (CCMP Index)')):
        r=c.execute("select value from market_data where edition_date=? and row_label=? and metric='%∆'",(d,row)).fetchone()
        m=re.search(re.escape(name)+r'[^%]*?(\d+\.\d+)%',us)
        if r and m and 'respectively' not in us[m.start():m.end()]:
            tie['checked']+=1
            if abs(abs(r[0])-float(m.group(1)))>0.05: diffs.append((d,name,m.group(1),r[0]))
print('Bullets:',stats['bullets'])
for k,v in sorted(stats.items()): print(f'  {k}: {v}')
for k,v in notes.items(): print(f'{k}: {len(v)} -> {v[:12]}')
print('US bullet % vs slide 3 (single-figure mentions):',dict(tie),'differences >0.05:',len(diffs),diffs[:10])
