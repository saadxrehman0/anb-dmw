{
const VAL={...window.SAMPLE}, put=window.DMWset;
const NEWS=JSON.parse(document.getElementById('news').textContent);
for(const [cell,list] of Object.entries(NEWS))list.forEach((t,i)=>{const id=`${cell}.p${i}.0`;if(!(id in VAL))VAL[id]=t});
/* LIVE: served by dmw/dashboard/server.py on the run machine; each button runs that section's real job (Saad, 13 Dec 2026).
   Without it the page is the prototype, filled from the saved 13 Dec sample. */
const LIVE=window.DMWLIVE||null;
const ED=LIVE||{date:'Sunday 13 Dec 2026',mkt:'Thu 10 Dec',glob:'Fri 11 Dec'};
/* display order = Saad's order; Global bullet (now US/Asia Commentary) and Economic news added, kept by Saad 13 Dec */
const SECS=[
 /* charts (s1.chart1, s1.chart2, s3.chart1) taken out of Tadawul Data (was TASI data), Saad 13 Dec: no button fills them for now */
 {k:'tasi',name:'Tadawul Data',slides:'slides 1 and 3',tree:'A2, E1, E2',src:'Tadawul Detailed Daily and Indices Performance, TASI and Nomu CSVs; sector P/E from the Bloomberg Excel',re:/^s1\.(cards|index)\.|^s3\.tasi\.|^s3\.markets\.r15c/},
 {k:'tbul',name:'Tadawul Commentary',slides:'slide 1',tree:'E3',src:'Slide 3 tables and the TASI CSV; wording from E3',re:/^s1\.news\.r2c0\.p1\./,needs:'tasi'},
 {k:'xcal',name:'Economic calendar',slides:'slide 2',tree:'L1, L3, L4',src:'investing.com; Saudi rows from Argaam and investing.com',re:/^s2\.flow\.r1\dc/},
 {k:'ecal',name:'Event calendar',slides:'slide 2',tree:'L1, L2, L4',src:'Tadawul issuer calendars, Argaam to cross-check',re:/^s2\.flow\.r[5-9]c/},
 {k:'intl',name:'International Markets',slides:'slide 3',tree:'A2',src:'Yahoo for S&P 500, Nasdaq, FTSE, STOXX, DAX, Nikkei, Shanghai, Hang Seng; Bloomberg Excel for MSCI and P/E',re:/^s3\.markets\.r([2-9]|1[01])c/},
 {k:'regl',name:'Regional Markets',slides:'slide 3',tree:'A2',src:'Yahoo for DFM, ADX, KSE, QE, EGX; msx.om, bahrainbourse.com, Investing.com (Morocco); Bloomberg Excel for Lebanon and P/E. Saudi row comes with Tadawul Data',re:/^s3\.markets\.r(1[2-9]|2\d)c/},
 {k:'comm',name:'Commodity Prices',slides:'slide 3',tree:'A2',src:'Bloomberg Excel (settlement prices)',re:/^s3\.global\.r([2-9]|1[0-3])c/},
 {k:'rate',name:'Interest Rates',slides:'slide 3',tree:'A2',src:'FRED for SOFR 3M and 6M; Bloomberg Excel for SAIBOR',re:/^s3\.global\.r(1[4-9]|2\d)c/},
 {k:'gbul',name:'US/Asia Commentary',added:1,slides:'slide 1',tree:'F1 to F6',src:'Reuters lede from the Gmail newsletter; index figures from slide 3',re:/^s1\.news\.r2c0\.p0\./,needs:'intl'},
 {k:'enews',name:'Economic news',added:1,slides:'slide 1',tree:'B, C, D1',src:'Morning news sweep; two items ranked by D1',re:/^s1\.news\.r6c0\./},
 {k:'cnews',name:'Corporate news',slides:'slides 1 and 2',tree:'B, C, D2',src:'Tadawul, Argaam, Zawya; order from D2',re:/^s1\.news\.r10c0\.|^s2\.flow\.r2c0\./},
 {k:'res',name:'Results',slides:'a Results page after slide 3',tree:'I1 to I4',src:'Tadawul results filings found by 10:15',re:/$^/}
];
const PRI=['tasi','intl','regl','comm','rate','tbul','gbul','xcal','ecal','enews','cnews','res'];
const byK=Object.fromEntries(SECS.map(s=>[s.k,s]));
const base=id=>id.replace(/^ar\./,'');
const all=[...document.querySelectorAll('.slot')];
const grp=Object.fromEntries(SECS.map(s=>[s.k,[]]));grp.title=[];
for(const el of all){const b=base(el.dataset.id);if(/^s1\.title\./.test(b)){grp.title.push(el);continue}const k=PRI.find(k=>byK[k].re.test(b));if(k)grp[k].push(el)}
const st=Object.fromEntries(SECS.map(s=>[s.k,'empty'])),note={};
let open=!!LIVE;const SV={};
const esc=x=>String(x).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const LBL={empty:'Empty',filled:'Filled',review:'Needs review',running:'Running'};
const secs=document.getElementById('secs');
const GROUPS=[['Slide data',['tasi','intl','regl','comm','rate']],['Commentary',['tbul','gbul']],['News',['enews','cnews']],['Calendars',['xcal','ecal']],['Results',['res']]];
const tkn={};
// Rows, not cells (Saad 13 Dec 2026: cell counts were useless). EN cells only (AR mirrors them); fixed headers left out.
// A row is complete when it has a value and no TK (spare parts, e.g. a 2nd source name, may stay empty), "TK" when any cell is TK, blank when no cell has a value.
const UNIT={xcal:'events',ecal:'events',enews:'items',cnews:'items',tbul:'paragraphs',gbul:'paragraphs'};
function cnt(k){const R={};for(const el of grp[k]){const id=el.dataset.id;if(id.startsWith('ar.')||/\.h\d+$/.test(id))continue;
 const m=id.match(/^(.*?\.r\d+c*)\d*/),r=m?m[1]:id,v=el.classList.contains('pic')?el.style.backgroundImage:el.textContent;
 const o=R[r]||(R[r]={n:0,f:0,tk:0});o.n++;if(v){if(v==='TK')o.tk++;else o.f++}}
 let f=0,t=0,tk=0,bl=0;for(const o of Object.values(R)){t++;if(o.tk)tk++;else if(o.f)f++;else bl++}return {f,t,tk,bl}}
const cap=x=>x[0].toUpperCase()+x.slice(1);
function card(s){
 const k=s.k,c=cnt(k),b=BK[k]&&bm[k];
 const pct=c.t?Math.round(100*c.f/c.t):(st[k]==='empty'?0:100);
 const num=c.t?`<b>${c.f}</b><span>of ${c.t} ${UNIT[k]||'rows'} complete${c.tk?` · <i>${c.tk} with TK</i>`:''}${c.bl?` · ${c.bl} blank`:''}</span>`:`<b>${b&&b.press?b.seen.length:'–'}</b><span>filings read</span>`;
 const sv=SV[k]||{},wired=!LIVE||sv.wired,busy=LIVE&&Object.values(SV).some(x=>x.status==='running');
 const btn=LIVE?(!wired?'Not wired yet':st[k]==='running'?'Running…':st[k]==='empty'?'Run':'Run again'):b&&b.press?'Check for new':st[k]==='empty'?'Fill':'Refill';
 return `<article class="sec ${st[k]}" data-k="${k}"><header><h3>${esc(s.name)}</h3><span class="pill ${st[k]}">${LBL[st[k]]}</span></header>
 <div class="num">${num}</div><div class="bar2"><i style="width:${pct}%"></i></div>
 <p class="meta">${esc(cap(s.slides))} · TREE ${esc(s.tree)}${BK[k]?' · bookmark':''}</p>
 ${note[k]?`<p class="note2">${esc(note[k])}</p>`:''}
 <details class="more"><summary>${BK[k]?'Source and bookmark':'Source'}</summary><p>${esc(s.src)}</p>${b&&b.press?`<pre>${esc(bmFile(k))}</pre>`:''}</details>
 <div class="acts"><button class="go" data-a="fill" ${open&&wired&&!busy?'':'disabled'}>${btn}</button><button data-a="show" ${k==='res'?'disabled':''} aria-label="Show ${esc(s.name)} on the slides">Show</button><button data-a="ok" ${st[k]==='review'?'':'disabled'}>OK</button><button data-a="clear" ${st[k]==='empty'||LIVE?'disabled':''}>Clear</button></div></article>`;
}
function draw(){
 secs.innerHTML=GROUPS.map(([g,ks])=>`<section class="grp"><h2>${g}</h2><div class="tiles">${ks.map(k=>card(byK[k])).join('')}</div></section>`).join('');
 const n=SECS.length,done=SECS.filter(s=>st[s.k]!=='empty').length,rev=SECS.filter(s=>st[s.k]==='review').length;
 let f=0,tk=0;for(const s of SECS){const c=cnt(s.k);f+=c.f;tk+=c.tk}
 const read=Object.values(bm).reduce((a,b)=>a+b.seen.length,0),C=2*Math.PI*24;
 document.getElementById('kpis').innerHTML=
  `<div class="kpi"><svg class="ring" viewBox="0 0 58 58" aria-hidden="true"><circle class="bg" cx="29" cy="29" r="24"/><circle class="fg" cx="29" cy="29" r="24" stroke-dasharray="${C}" stroke-dashoffset="${C*(1-done/n)}"/></svg><div><b>${done}/${n}</b><span>${LIVE?'sections with data':'sections run'}</span></div></div>`+
  `<div class="kpi${rev?' w':''}"><div><b>${rev}</b><span>to review</span></div></div>`+
  `<div class="kpi"><div><b>${f.toLocaleString()}</b><span>rows complete</span></div></div>`+
  `<div class="kpi${tk?' w':''}"><div><b>${tk}</b><span>rows with TK</span></div></div>`+
  `<div class="kpi"><div><b>${read}</b><span>items read</span></div></div>`;
 if(open)document.getElementById('ed-sum').textContent=`${n-done} of ${n} sections still empty.`;
 document.getElementById('all').disabled=!open||!!LIVE;
}
const logEl=document.getElementById('log'),LOG=[];
function log(head,warn,kv){
 const t=new Date(),ts=t.toLocaleTimeString([], {hour:'2-digit',minute:'2-digit',second:'2-digit'});
 LOG.push({ts,head,warn,kv});document.getElementById('nolog').hidden=true;
 const li=document.createElement('li');
 li.innerHTML=`<time>${ts}</time>${esc(head)}${warn?` <span class="w">${esc(warn)}</span>`:''}`+(kv&&kv.length?`<details><summary>What filled what (${kv.length} slots)</summary><div class="kv">${kv.map(([a,b])=>`<span>${esc(a)}</span><span>${esc(b)}</span>`).join('')}</div></details>`:'');
 logEl.prepend(li);
}
function hl(k,on){for(const el of grp[k]||[]){const c=el.classList.contains('pic')?el:el.closest('td');c&&c.classList.toggle('hl',on)}}
function flash(el){if(el.classList.contains('pic'))return;el.classList.remove('flash');void el.offsetWidth;el.classList.add('flash')}
/* Bookmarks (Saad, 13 Dec 2026): each news, calendar and Results button keeps, per edition and per source,
   every item already read and the last one. First press reads from the start of the window; a later press
   reads only items not seen yet, then moves the bookmark. New edition wipes them; Clear wipes that button's.
   Real run: dmw/runs/<edition>/state/<button>.json in the repo. Prototype: kept in the page, and the 13 Dec
   items "arrive" in two batches so the second press has something new to find. */
const EDN='2026-12-13';
const BK={enews:{file:'economic-news',batches:[1,1]},cnews:{file:'corporate-news',batches:[4,3]},
 ecal:{file:'event-calendar',batches:[2,1],src:'Tadawul issuer calendar'},xcal:{file:'economic-calendar',batches:[1,0],src:'investing.com'},
 res:{file:'results',batches:[0,0],src:'Tadawul results filings'}};
const isAr=el=>el.dataset.id.startsWith('ar.');
function items(k){
 const g=grp[k],out=[];
 if(k==='enews'||k==='cnews'){
  for(const el of g.filter(e=>!isAr(e))){const id=el.dataset.id,t=VAL[id];if(!t)continue;
   const ar=g.find(e=>e.dataset.id==='ar.'+id);const m=/\(([^()]+)\)\s*$/.exec(t);
   out.push({id:id.replace(/\.0$/,''),els:[el,ar].filter(Boolean),src:m?m[1]:'source not named',title:t.replace(/\s*\([^()]+\)\s*$/,'').slice(0,70)})}
 }else if(k==='ecal'||k==='xcal'){
  const srow=k==='ecal'?'r9':'r16',rows={};
  for(const el of g){const r=/\.(r\d+)c/.exec(el.dataset.id)[1];if(r===srow)continue;(rows[r]=rows[r]||[]).push(el)}
  for(const [r,els] of Object.entries(rows).sort((a,b)=>+a[0].slice(1)-b[0].slice(1))){
   const en=els.filter(e=>!isAr(e)&&VAL[e.dataset.id]);if(!en.length)continue;
   out.push({id:`${k}.${r}`,els,src:BK[k].src,title:en.map(e=>VAL[e.dataset.id]).join(' · ').slice(0,90)})}
 }
 return out;
}
const bm={};const bmReset=k=>{bm[k]={press:0,seen:[],last:{},checked:null}};for(const k in BK)bmReset(k);
const hm=d=>d.toLocaleTimeString([], {hour:'numeric',minute:'2-digit'});
function bmFile(k){const b=bm[k];return JSON.stringify({edition:EDN,button:BK[k].file,presses:b.press,last_checked:b.checked,
 last_by_source:b.last,seen:b.seen},null,1)}
function fillInc(k){
 const s=byK[k],b=bm[k],all=items(k),now=new Date();
 const upto=BK[k].batches.slice(0,b.press+1).reduce((a,x)=>a+x,0);
 const fresh=all.slice(0,upto).filter(it=>!b.seen.includes(it.id));
 const kv=[],tk=[];
 if(b.press===0&&(k==='ecal'||k==='xcal')){const srow=k==='ecal'?'r9':'r16';
  for(const el of grp[k].filter(e=>new RegExp(`\\.${srow}c`).test(e.dataset.id))){const v=VAL[el.dataset.id];if(v){put(el,v);flash(el);kv.push([el.dataset.id,v])}}}
 for(const it of fresh){for(const el of it.els){const v=VAL[el.dataset.id];if(v==null)continue;put(el,v);flash(el);if(v==='TK')tk.push(el.dataset.id);
   kv.push([el.dataset.id,String(v).length>90?String(v).slice(0,90)+'…':v])}
  b.seen.push(it.id);b.last[it.src]={item:it.id,title:it.title,read_at:hm(now)}}
 const since=b.checked;b.press++;b.checked=hm(now);
 const first=b.press===1,n=fresh.length;
 const what=first?`first press, read from the start of the window: ${n} item${n===1?'':'s'}`:`press ${b.press}: ${n} new since ${since}`;
 const bmTxt=Object.entries(b.last).map(([src,l])=>`${src}: ${l.title}`).join(' | ')||'nothing read yet';
 const w=[];if(tk.length)w.push(`${tk.length} TK`);
 if(k==='res')w.push('No results in the 13 Dec sample');
 if(first)st[k]=w.length||!n?'review':'filled';else if(n)st[k]=w.length?'review':st[k]==='empty'?'filled':st[k];
 note[k]=`${what[0].toUpperCase()+what.slice(1)}. Bookmark: ${bmTxt}.`+(w.length?` ${w.join('; ')}.`:'');
 log(`${s.name}: ${what}. Bookmark file dmw/runs/${EDN}/state/${BK[k].file}.json updated.`,w.join('; '),kv.length?kv:[['bookmark',bmTxt]]);
 draw();
}
function fill(k){
 if(LIVE)return liveRun(k);
 if(BK[k])return fillInc(k);
 const s=byK[k];
 const kv=[],tk=[],miss=[];let set=0;
 for(const el of grp[k]){const id=el.dataset.id,v=VAL[id];
  if(v==null||v===''){put(el,null);if(el.classList.contains('pic'))miss.push(id);continue}
  put(el,v);flash(el);set++;if(v==='TK')tk.push(id);
  kv.push([id,el.classList.contains('pic')?'chart image':String(v).length>90?String(v).slice(0,90)+'…':v]);}
 const w=[];
 if(tk.length)w.push(`${tk.length} TK (no value from the source)`);
 if(miss.length)w.push(`no image for ${miss.join(', ')}`);
 if(s.needs&&st[s.needs]==='empty')w.push(`${byK[s.needs].name} is still empty, and this section reads from it`);
 st[k]=w.length||!set?'review':'filled';note[k]=w.length?w.join('; ')+'.':set?'':'Nothing in the sample for this section.';
 const en=kv.filter(([a])=>!a.startsWith('ar.')).length;
 log(`${s.name}: filled ${en} EN and ${kv.length-en} AR slots on ${s.slides}. Source: ${s.src}.`,w.join('; '),kv);
 draw();
}
function clear(k){for(const el of grp[k])put(el,null);st[k]='empty';note[k]='';if(BK[k])bmReset(k);log(`${byK[k].name}: cleared`+(BK[k]?', bookmark wiped (next press starts from scratch)':''));draw()}
function show(k){const lang=document.body.dataset.lang;const el=grp[k].find(e=>lang==='ar'?e.dataset.id.startsWith('ar.'):!e.dataset.id.startsWith('ar.'))||grp[k][0];if(!el)return;hl(k,true);el.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth',block:'center'});setTimeout(()=>hl(k,false),1600)}
secs.addEventListener('click',e=>{const b=e.target.closest('button');if(!b||b.disabled)return;const k=b.closest('.sec').dataset.k,a=b.dataset.a;
 if(a==='fill')fill(k);else if(a==='clear')clear(k);else if(a==='show')show(k);else if(a==='ok'){st[k]='filled';log(`${byK[k].name}: marked OK by you`,note[k]||'');note[k]='';draw()}});
secs.addEventListener('mouseover',e=>{const c=e.target.closest('.sec');for(const s of SECS)hl(s.k,c&&c.dataset.k===s.k)});
secs.addEventListener('mouseleave',()=>{for(const s of SECS)hl(s.k,false)});
const nb=document.getElementById('new');let arm=0,armT;
nb.addEventListener('click',()=>{
 const busy=SECS.some(s=>st[s.k]!=='empty');
 if(open&&busy&&!arm){arm=1;nb.textContent='Start over? Press again';armT=setTimeout(()=>{arm=0;nb.textContent='New edition'},4000);return}
 clearTimeout(armT);arm=0;nb.textContent='New edition';
 for(const el of all)put(el,null);
 for(const s of SECS){st[s.k]='empty';note[s.k]=''}
 for(const k in BK)bmReset(k);
 for(const el of grp.title){put(el,VAL[el.dataset.id]);flash(el)}
 open=true;
 document.getElementById('ed-date').textContent=ED.date;document.getElementById('ed-mkt').textContent=ED.mkt;document.getElementById('ed-glob').textContent=ED.glob;
 log(`New edition ${ED.date} opened from the v2 EN and AR templates: 3 slides each, ${all.length} slots empty, date line set.`);
 draw();
});
/* ---- live mode: the Mac runs the job; this page shows its state, values and log every 3 seconds ---- */
async function liveRun(k){
 const r=await fetch('/api/run/'+k,{method:'POST'}),j=await r.json();
 if(r.ok){st[k]='running';SV[k]={...SV[k],status:'running'}}else refused[k]={msg:j.msg,t:Date.now()};draw();poll();
}
let stamp=-1,polling=false;const refused={};
async function poll(){
 if(polling)return;polling=true;
 try{
  const s=await (await fetch('/api/state')).json();
  for(const [k,o] of Object.entries(s.sections)){SV[k]=o;st[k]=o.status;
   note[k]=(o.last?`Last run ${o.last} by ${o.by}, ${o.secs} s, ${o.rc?'with errors (see the log)':'ok'}.`:'')+
    (refused[k]&&Date.now()-refused[k].t<20000?` Not started: ${refused[k].msg}.`:'')}
  if(s.stamp!==stamp){stamp=s.stamp;const v=await (await fetch('/api/values')).json();
   for(const el of all){const x=v[el.dataset.id];if((el.textContent||'')!==(x??''))put(el,x??null)}}
  const L=(await (await fetch('/api/log')).json()).lines;
  document.getElementById('nolog').hidden=L.length>0;
  logEl.innerHTML=L.slice().reverse().map(x=>`<li class="${/ALERT/.test(x)?'al':''}"><time>${esc(x.slice(0,8))}</time>${esc(x.slice(9))}</li>`).join('');
  draw();
 }catch(e){document.getElementById('ed-sum').textContent='Lost touch with the Mac page server: is it still running?'}
 polling=false;
}
const ab=document.getElementById('all');
ab.addEventListener('click',async()=>{ab.disabled=true;for(const s of SECS){if(st[s.k]==='empty'){fill(s.k);await new Promise(r=>setTimeout(r,350))}}draw()});
document.getElementById('copylog').addEventListener('click',async e=>{
 const txt=LIVE?[...logEl.querySelectorAll('li')].reverse().map(li=>li.textContent.replace(/^(\d\d:\d\d:\d\d)/,'$1 ')).join('\n'):LOG.slice().reverse().map(r=>`${r.ts}  ${r.head}${r.warn?'  ['+r.warn+']':''}`+(r.kv?'\n'+r.kv.map(([a,b])=>`    ${a} = ${b}`).join('\n'):'')).join('\n');
 try{await navigator.clipboard.writeText(txt||'(empty log)');e.target.textContent='Copied'}catch(_){e.target.textContent='Copy blocked'}
 setTimeout(()=>e.target.textContent='Copy log',1500);
});
if(LIVE){
 document.getElementById('ed-date').textContent=ED.date;document.getElementById('ed-mkt').textContent=ED.mkt;document.getElementById('ed-glob').textContent=ED.glob;
 nb.disabled=true;nb.title='The edition opens by itself on the run machine (7:15 run or the first button)';
 ab.title='The 7:15 run presses the buttons in order';
 poll();setInterval(poll,3000);
}
draw();
}
