// DMW company list, step 2 of 2 (Claude in Chrome, TREE R3, E1.4). Run on the tab where company_list_1.js read the four index pages.
// Sources (Atif, 22 Dec 2026): the TASI and Nomu index pages' Key Constituents tables (symbol, full name, sector; EN and AR)
// and the Detailed Daily reports of both markets (symbol, trading name; EN and AR). They list every company, traded or not.
// WANT = null: returns the counts, one check value per block of codes (first two digits) and a short mark per company, in the page.
// dmw/data/update_companies.py compares them with the saved list and names the companies that changed. WANT = ['4337', '9655']:
// puts those rows in the page (read them with get_page_text). So only what changed is copied, and the check values prove it.
const WANT = null;
const N = s => (s || '').replace(/[\u200e\u200f\u00a0]/g, ' ').replace(/\s+/g, ' ').trim();
const H = s => { let h = 0x811c9dc5; for (const b of new TextEncoder().encode(s)) { h ^= b; h = Math.imul(h, 0x01000193) >>> 0; } return h.toString(16).padStart(8, '0'); };
// Names are taken exactly as Tadawul prints them (Atif, 22 Dec 2026). Only the "*" flag after a trading name is dropped: it is a mark, not a name;
// and a Persian kaf or yeh typed into an Arabic name becomes the Arabic letter (history.problems() refuses Persian letters in the decks).
const CLEAN = s => N(s).replace(/\s*\*+$/, '').replace(/\u06a9/g, '\u0643').replace(/\u06cc/g, '\u064a');
const REP = {Main: 'DetailedDaily_', Nomu: 'DetailedDailySme_'};
async function report(market, lang) {
  const r = await fetch('/Resources/Reports-v2/' + REP[market] + lang + '.html', {credentials: 'include'});
  if (!r.ok) throw new Error('status ' + r.status);
  const d = new DOMParser().parseFromString(await r.text(), 'text/html');
  const t = [...d.querySelectorAll('table')].sort((a, b) => b.rows.length - a.rows.length)[0];
  return {date: (d.body.textContent.match(/\d{4}\/\d{2}\/\d{2}/) || [''])[0],
    rows: [...t.rows].map(x => [...x.cells].map(c => N(c.textContent))).filter(x => /^\d{4}$/.test(x[0]))};
}
const err = {}, date = {}, by = {}, n = {};
const row = c => by[c] = by[c] || {code: c, market: '', name_en: '', short_en: '', name_ar: '', short_ar: '', sector_en: '', sector_ar: ''};
await Promise.all(['Main', 'Nomu'].flatMap(m => ['en', 'ar'].flatMap(l => [
  (async () => { const a = JSON.parse(sessionStorage.getItem('dmw_co_' + m + '_' + l) || '[]'); n['index_' + m + '_' + l] = a.length;
    if (!a.length) err['index_' + m + '_' + l] = 'not read in step 1';
    a.forEach(r => Object.assign(row(r[0]), {market: m, ['name_' + l]: r[1], ['sector_' + l]: r[2]})); })(),
  report(m, l).then(a => { date[m + '_' + l] = a.date; n['report_' + m + '_' + l] = a.rows.length; a.rows.forEach(r => Object.assign(row(r[0]), {market: m, ['short_' + l]: r[1]})); })
    .catch(e => { err['report_' + m + '_' + l] = String(e.message || e); })])));
const F = ['code', 'market', 'name_en', 'short_en', 'name_ar', 'short_ar', 'sector_en', 'sector_ar'];
const all = Object.values(by).sort((a, b) => a.code < b.code ? -1 : 1), blocks = {};
for (const r of all) (blocks[r.code.slice(0, 2)] = blocks[r.code.slice(0, 2)] || []).push(F.map(k => CLEAN(r[k])).join('|'));
const check = Object.fromEntries(Object.entries(blocks).map(([k, v]) => [k, H(v.join('\n'))]));
const marks = all.map(r => r.code + ':' + H(F.map(x => CLEAN(r[x])).join('|')).slice(-3)).join(' ');   // a short mark per company
const out = {n, date, err, blank: all.filter(r => F.some(k => !r[k])).map(r => r.code), check, marks};
if (WANT) {
  out.rows = all.filter(r => WANT.includes(r.code)).map(r => F.map(k => CLEAN(r[k])));
  out.hash = H(JSON.stringify(out.rows));
}
// Chrome's own translator rewrites Arabic pages, this text included (22 Dec 2026: dates turned round, spaces put inside check values).
const pre = document.createElement('pre'); pre.translate = false; pre.className = 'notranslate'; pre.textContent = JSON.stringify(out); document.body.innerHTML = ''; document.body.appendChild(pre);
JSON.stringify({companies: all.length, rows: WANT ? out.rows.length : 0, err, blank: out.blank.length});   // the result itself: get_page_text
