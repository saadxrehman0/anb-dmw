// DMW Tadawul read, step 1 of 2 (Claude in Chrome, Saad's real Chrome, TREE R3). Run on the open tab at
// https://www.saudiexchange.sa/wps/portal/saudiexchange/ourmarkets/main-market-watch/marketsummary?locale=en
// Reads the TASI tile as printed (E1.3 cross-check), keeps it in this tab's sessionStorage, then opens the
// Indices Performance page on Energy with the page's own sector form (the sector pages need its portal address).
// The tab navigates away: the call may end with a "navigated" message, which is expected.
const N = s => (s || '').replace(/\s+/g, ' ').trim();
let ms = null;
for (let i = 0; i < 20 && !ms; i++) {
  const m = N(document.body.innerText).match(/Tadawul All Share Index \(TASI\)\s*([\d,]+\.\d+)\s*(-?[\d,.]+)\s*\(\s*((?:-?[\d.]+|-) ?%)\)/);
  if (m) ms = {tasi_close: m[1], tile: m[0]}; else await new Promise(z => setTimeout(z, 500));
}
sessionStorage.setItem('dmw_ms', JSON.stringify(ms));
const r = await fetch('/wps/portal/saudiexchange/ourmarkets/main-market-watch/indices-performance?locale=en', {credentials: 'include'});
const d = new DOMParser().parseFromString(await r.text(), 'text/html');
const base = new URL(d.querySelector('base').getAttribute('href'), location.origin);
const f = d.querySelector('#newSectorsForm');
d.querySelector('#newSectorsSelect').value = 'TENI';
const nf = document.createElement('form'); nf.method = 'get'; nf.action = new URL(f.getAttribute('action'), base).href;
for (const [k, v] of new FormData(f)) { const i = document.createElement('input'); i.type = 'hidden'; i.name = k; i.value = v; nf.appendChild(i); }
document.body.appendChild(nf); setTimeout(() => nf.submit(), 50);
JSON.stringify({tasi_tile: ms ? ms.tasi_close : 'NOT FOUND', next: 'indices-performance (Energy) is opening; run 2_pull.js there'});
