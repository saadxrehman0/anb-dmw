// DMW Tadawul read, step 2 of 2 (Claude in Chrome, Saad's real Chrome, TREE R3). Run on the Indices Performance
// tab that 1_start.js opened (Energy selected). The page's own same-origin requests read the 4 Reports-v2 pages
// and the 22 sector pages (this tab's portal address, one sector each) plus the AR sector names; the TASI tile
// comes from step 1 (sessionStorage).
// Values are copied as printed, whitespace collapsed. Output: the JSON in a <pre> (read it with get_page_text);
// the return value is a short status. ONLY = list of parts to (re)read, or null for all.
const ONLY = null;
const N = s => (s || '').replace(/\s+/g, ' ').trim();
const SEC = ['TENI','TMTI','TCGI','TCPI','TTNI','TDAI','TCSI','TMDI','TRLI','TFSI','TFBI','THPI','THEI','TPBI','TBNI','TDFI','TISI','TSSI','TTSI','TUTI','TRTI','TRMI'];
const IP = '/wps/portal/saudiexchange/ourmarkets/main-market-watch/indices-performance?locale=';
const HERE = location.href.split('#')[0];
if (!/chart_tasi_current_sector=/.test(HERE)) throw new Error('run 1_start.js first: this tab is not the Indices Performance sector page');
const get = async u => { for (let k = 0; k < 2; k++) { try { const r = await fetch(u, {credentials: 'include'});
  if (r.ok) return new DOMParser().parseFromString(await r.text(), 'text/html'); } catch (e) {} } throw new Error('would not open'); };
const mdate = d => (d.body.textContent.match(/\d{4}\/\d{2}\/\d{2}/) || [''])[0];
const rows = t => [...t.rows].map(r => [...r.cells].map(c => N(c.textContent)));
const parts = {
  dd_en: async () => { const d = await get('/Resources/Reports-v2/DetailedDaily_en.html'); const T = d.querySelectorAll('table');
    const full = rows(T[5]).slice(1), by = {}; full.forEach(r => by[r[1]] = r);
    const L = i => rows(T[i]).slice(1).map(r => { const f = by[r[0]]; return f ? [f[0], f[1], f[5], f[6], f[7], f[8], f[10]] : ['?', r[0]]; });
    return {date: mdate(d), summary: rows(T[0]).slice(1), gainers: L(1), losers: L(2), vol: L(3), val: L(4),
      close: full.map(r => [r[0], r[5], r[10]])}; },
  dd_ar: async () => { const d = await get('/Resources/Reports-v2/DetailedDaily_ar.html'); const T = d.querySelectorAll('table');
    const L = i => rows(T[i]).slice(1).map(r => r.slice(0, 3));
    return {date: mdate(d), gainers: L(1), losers: L(2), volume: L(3), value: L(4)}; },
  nomu: async () => { const d = await get('/Resources/Reports-v2/DetailedDailySme_en.html'); const t = rows(d.querySelectorAll('table')[0]);
    return {date: mdate(d), title: t.filter(r => r.length < 2 || !r[0]).flat().filter(x => x).join(' '),
      summary: t.filter(r => r.length === 2 && r[0] && r[1])}; },
  dfi: async () => ({date: mdate(await get('/Resources/Reports-v2/DailyFinancialIndicators_en.html'))}),
  ip_en: async () => { const o = {}; await Promise.all(SEC.map(async c => { const d = await get(HERE.replace(/chart_tasi_current_sector=\w+/, 'chart_tasi_current_sector=' + c));
      d.querySelectorAll('script,style').forEach(e => e.remove());
      const ln = d.body.textContent.split('\n').map(N).filter(x => x);
      const h = ln.indexOf('1D Return'), k = ln.lastIndexOf('Key Parameters'), e = ln.findIndex((x, i) => i > k && x.startsWith('(*)'));
      const tasi = (N(d.body.textContent).match(/Prices are delayed TASI ([\d,]+\.\d+)/) || ['', ''])[1];
      o[c] = {tasi, text: ln.slice(h + 1, h + 4).join(' ') + ' || ' + ln.slice(k + 1, e).join(' ')}; }));
    const r = {}; SEC.forEach(c => r[c] = o[c]); return r; },
  ip_ar: async () => { const d = await get(IP + 'ar'); const s = d.querySelector('#newSectorsSelect'); const r = {};
    SEC.forEach(c => { const op = [...s.options].find(x => x.value === c); r[c] = op ? N(op.text) : ''; }); return r; },
  ms: async () => { const m = JSON.parse(sessionStorage.getItem('dmw_ms') || 'null'); if (!m) throw new Error('TASI tile not read in step 1'); return m; },
};
const data = {}, err = {}, t0 = Date.now();
await Promise.all(Object.keys(parts).filter(p => !ONLY || ONLY.includes(p)).map(async p => {
  try { data[p] = await parts[p](); } catch (e) { err[p] = String(e.message || e); } }));
const js = JSON.stringify(data); let h = 0x811c9dc5;
for (const b of new TextEncoder().encode(js)) { h ^= b; h = Math.imul(h, 0x01000193) >>> 0; }
const pre = document.createElement('pre'); pre.translate = false; pre.className = 'notranslate'; pre.textContent = JSON.stringify({hash: h, err, data});
document.body.innerHTML = ''; document.body.appendChild(pre);
const g = (p, f) => data[p] ? f(data[p]) : 'ERR';
JSON.stringify({took_ms: Date.now() - t0, hash: h, chars: pre.textContent.length, err, dd_en: g('dd_en', v => v.date),
  dd_ar: g('dd_ar', v => v.date), nomu: g('nomu', v => v.date), dfi: g('dfi', v => v.date), ms: g('ms', v => v.tasi_close),
  ip_en: g('ip_en', v => Object.values(v).filter(x => x.text).length + ' sectors, ' + v.TRMI.text.split(' || ')[0]),
  ip_ar: g('ip_ar', v => Object.values(v).filter(x => x).length + ' names')});
