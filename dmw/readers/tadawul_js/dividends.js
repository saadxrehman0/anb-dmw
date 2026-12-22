// DMW Tadawul dividend register read (Claude in Chrome, Saad's real Chrome, TREE R3, L2.5). Run with javascript_tool on
// https://www.saudiexchange.sa/wps/portal/saudiexchange/newsandreports/issuer-news/issuer-announcements?locale=en
// once that page has listed its announcements (the list call it makes on load is reused here).
// One call: the page's own announcement search for "dividend" over PERIOD, then each announcement's details table
// (Dividend per share, Eligibility date, Distribution Date, board decision date) read from its own page.
// Output: the JSON in a <pre> (read it with get_page_text, save it with dmw/readers/tadawul_dividends_save.py);
// the return value is a short status. Tadawul refuses plain downloads (HTTP 403), so this runs inside the page.
// PERIOD: '1 month' or '3 month' (the daily read) or '1 year' (a backfill). Values the page accepts, checked 17 Dec 2026.
const PERIOD = '3 month';
const U = performance.getEntriesByType('resource').map(e => e.name).find(n => n.includes('getAnnouncementListData'));
const DETAIL = '/wps/portal/saudiexchange/newsandreports/issuer-news/issuer-announcements/issuer-announcements-details/';
const KEEP = {'dividend per share': 'dps', 'eligibility date': 'eligibility', 'distribution date': 'distribution',
  "date of the board's decision": 'board_date', 'date of the board’s decision': 'board_date',
  'date of the general assembly': 'assembly_date', 'the total amount distributed': 'total'};
const N = s => (s || '').replace(/[‎‏ ]/g, ' ').replace(/\s+/g, ' ').trim();
const data = {period: PERIOD, rows: []}, err = {};
async function list(page) {
  const b = new URLSearchParams({annoucmentType: '1_-1', symbol: '', sectorDpId: '', searchType: '', fromDate: '', toDate: '',
    datePeriod: PERIOD, productType: '', advisorsList: '', textSearch: 'dividend', pageNumberDb: String(page), pageSize: '100'});
  const r = await fetch(U, {method: 'POST', body: b, credentials: 'include',
    headers: {'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8'}});
  if (!r.ok) throw new Error('list status ' + r.status);
  return JSON.parse(await r.text()).announcementList || [];
}
async function detail(a) {
  const q = new URLSearchParams({anId: a.PRESS_REL_ID, anCat: '1', cs: a.SYMBOL, locale: 'en'});
  const r = await fetch(DETAIL + '?' + q, {credentials: 'include'});
  if (!r.ok) throw new Error('status ' + r.status);
  const d = new DOMParser().parseFromString(await r.text(), 'text/html'), f = {};
  for (const tr of d.querySelectorAll('tr')) { const td = tr.querySelectorAll('td'); if (td.length !== 2) continue;
    const k = KEEP[N(td[0].textContent).toLowerCase()]; if (k && !f[k]) f[k] = N(td[1].textContent); }
  return f;
}
try {
  if (!U) throw new Error('the page has not listed its announcements yet: reload it, wait, run again');
  let all = [], page = 1;
  for (;;) { const a = await list(page); all = all.concat(a); if (a.length < 100 || page >= 10) break; page++; }
  all = all.filter(a => /dividend/i.test(a.SHORT_DESC || '') && !/stock dividend|bonus share/i.test(a.SHORT_DESC || ''));
  for (let i = 0; i < all.length; i += 4) {
    await Promise.all(all.slice(i, i + 4).map(async a => {
      const row = {an_id: String(a.PRESS_REL_ID), code: String(a.SYMBOL), ticker: N(a.indexName || a.TITLE), listed: N(a.PR_DATE),
        title: N(a.SHORT_DESC)};
      try { Object.assign(row, await detail(a)); } catch (e) { err[row.an_id] = String(e.message || e); }
      data.rows.push(row);
    }));
  }
} catch (e) { err.list = String(e.message || e); }
data.rows.sort((x, y) => Number(y.an_id) - Number(x.an_id));
const js = JSON.stringify(data); let h = 0x811c9dc5;
for (const b of new TextEncoder().encode(js)) { h ^= b; h = Math.imul(h, 0x01000193) >>> 0; }
const pre = document.createElement('pre'); pre.translate = false; pre.className = 'notranslate'; pre.textContent = JSON.stringify({hash: h, err, data});
document.body.innerHTML = ''; document.body.appendChild(pre);
JSON.stringify({rows: data.rows.length, with_dps: data.rows.filter(r => r.dps).length, hash: h, chars: pre.textContent.length,
  errors: Object.keys(err).length, err: err.list || ''});
