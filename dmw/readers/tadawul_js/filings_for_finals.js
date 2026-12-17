// Tadawul filings behind the DMW's Tadawul-sourced finals (TREE C9 learning set, Saad 17 Dec 2026: "Go ahead").
// Run once on https://www.saudiexchange.sa/.../issuer-announcements?locale=en (Claude in Chrome, javascript_tool) after the
// page has listed its announcements. TARGETS = {tadawul code: [edition dates]} from dmw/history (learn/targets.json).
// One run: per company one list call (last year), then the detail page of every announcement filed in the 7 days up to
// each edition date. It runs inside the page and returns at once; window.__ff holds progress and the rows.
// Row: {code, an_id, listed (YYYY-MM-DD), title, editions: [edition dates it may belong to], body}
const TARGETS = __TARGETS__;
const U = performance.getEntriesByType('resource').map(e => e.name).find(n => n.includes('getAnnouncementListData'));
const DETAIL = '/wps/portal/saudiexchange/newsandreports/issuer-news/issuer-announcements/issuer-announcements-details/';
const N = s => (s || '').replace(/[‎‏ ]/g, ' ').replace(/\s+/g, ' ').trim();
const MON = {Jan: 1, Feb: 2, Mar: 3, Apr: 4, May: 5, Jun: 6, Jul: 7, Aug: 8, Sep: 9, Oct: 10, Nov: 11, Dec: 12};
const iso = s => { const m = /(\w{3}) (\d{1,2}), (\d{4})/.exec(s || ''); return m ? `${m[3]}-${String(MON[m[1]]).padStart(2, '0')}-${m[2].padStart(2, '0')}` : ''; };
const days = (a, b) => (new Date(b) - new Date(a)) / 864e5;
const sleep = ms => new Promise(r => setTimeout(r, ms));
window.__ff = {started: new Date().toISOString(), companies: Object.keys(TARGETS).length, listed: 0, details: 0, todo: 0, rows: [], err: {}, done: false};
async function list(code) {
  const b = new URLSearchParams({annoucmentType: '1_-1', symbol: code, sectorDpId: '', searchType: '', fromDate: '', toDate: '',
    datePeriod: '1 year', productType: '', advisorsList: '', textSearch: '', pageNumberDb: '1', pageSize: '100'});
  for (let t = 0; t < 3; t++) {
    const r = await fetch(U, {method: 'POST', body: b, credentials: 'include', headers: {'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8'}});
    if (r.ok) return JSON.parse(await r.text()).announcementList || [];
    await sleep(3000 * (t + 1));
  }
  throw new Error('list failed');
}
async function detail(a) {
  const q = new URLSearchParams({anId: a.PRESS_REL_ID, anCat: '1', cs: a.SYMBOL, locale: 'en'});
  for (let t = 0; t < 3; t++) {
    const r = await fetch(DETAIL + '?' + q, {credentials: 'include'});
    if (r.ok) {
      const d = new DOMParser().parseFromString(await r.text(), 'text/html');
      const box = d.querySelector('.announcementBoxLft') || d.querySelector('.article_body') || d.body;
      box.querySelectorAll('td,th').forEach(c => c.append(' | ')); box.querySelectorAll('tr,p,li,br').forEach(c => c.append(' \n '));
      return N(box.textContent).slice(0, 6000);
    }
    await sleep(3000 * (t + 1));
  }
  throw new Error('detail failed');
}
(async () => {
  const want = [];
  for (const code of Object.keys(TARGETS)) {
    try {
      const a = await list(code); window.__ff.listed++;
      for (const x of a) {
        const d = iso(x.PR_DATE), eds = TARGETS[code].filter(e => d && days(d, e) >= 0 && days(d, e) <= 7);
        if (eds.length) want.push([x, d, eds]);
      }
    } catch (e) { window.__ff.err['list ' + code] = String(e.message || e); }
    await sleep(150);
  }
  window.__ff.todo = want.length;
  for (let i = 0; i < want.length; i += 3) {
    await Promise.all(want.slice(i, i + 3).map(async ([x, d, eds]) => {
      const row = {code: String(x.SYMBOL), an_id: String(x.PRESS_REL_ID), listed: d, title: N(x.SHORT_DESC), editions: eds};
      try { row.body = await detail(x); } catch (e) { window.__ff.err[row.an_id] = String(e.message || e); }
      window.__ff.rows.push(row); window.__ff.details++;
    }));
    await sleep(200);
  }
  window.__ff.done = true; window.__ff.ended = new Date().toISOString();
})();
JSON.stringify({started: true, companies: window.__ff.companies, list_url: !!U});
