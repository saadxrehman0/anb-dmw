// DMW company list, step 1 of 2 (Claude in Chrome, TREE R3, E1.4). Run it four times on the same tab, once on each index page:
//   https://www.saudiexchange.sa/wps/portal/saudiexchange/ourmarkets/main-market-watch/indices-performance?locale=en   then ?locale=ar
//   https://www.saudiexchange.sa/wps/portal/saudiexchange/ourmarkets/nomuc-market-watch/nomu-indices-performance?locale=en   then ?locale=ar
// It waits for the page's own Key Constituents table (symbol, full name, sector) and keeps it in this tab.
const N = s => (s || '').replace(/[\u200e\u200f\u00a0]/g, ' ').replace(/\s+/g, ' ').trim();
const T = h => { const e = document.createElement('div'); e.innerHTML = h; return N(e.textContent); };
let d = [], last = -1;
for (let i = 0; i < 50 && !(d.length && d.length === last); i++) {
  last = d.length; await new Promise(z => setTimeout(z, 500));
  try { d = jQuery('#table5').DataTable().rows().data().toArray(); } catch (e) {}
}
const k = (/nomu-indices/.test(location.href) ? 'Nomu' : 'Main') + (d.length && /[\u0600-\u06ff]/.test(T(String(d[0][1]))) ? '_ar' : '_en');
if (d.length) sessionStorage.setItem('dmw_co_' + k, JSON.stringify(d.map(r => [N(String(r[0])), T(String(r[1])), T(String(r[2]))])));
JSON.stringify({page: k, companies: d.length, first: d.length ? T(String(d[0][1])) + ' / ' + T(String(d[0][2])) : 'NOT LOADED: wait and run again'});
