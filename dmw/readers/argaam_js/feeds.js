// DMW Argaam feeds read (Claude in Chrome, Saad's real Chrome, TREE R3). Run on https://www.argaam.com/en/rss with
// javascript_tool. Reads the two live feeds, "Latest news" and "Disclosures" (the page's Companies and Crowdfunding feeds
// stopped in 2024), as published: title, link, stamped time, article text. Output: the JSON in a <pre> (read it with
// get_page_text, save it with dmw/readers/argaam_save.py); the return value is a short status.
// SINCE = only items stamped on or after this time ("YYYY-MM-DD HH:MM", Riyadh), or '' for all.
const SINCE = '';
const FEEDS = [['main', '/en/rss/ho-main-news?sectionid=1524'], ['disclosures', '/en/rss/ho-company-disclosures?sectionid=244']];
const N = s => (s || '').replace(/[‎‏ ]/g, ' ').replace(/\s+/g, ' ').trim();
const MON = 'JanFebMarAprMayJunJulAugSepOctNovDec';
const stamp = s => { const m = s.match(/(\d{1,2}) (\w{3}) (\d{4}) (\d{2}:\d{2})/); if (!m) return '';
  return m[3] + '-' + String(MON.indexOf(m[2]) / 3 + 1).padStart(2, '0') + '-' + m[1].padStart(2, '0') + ' ' + m[4]; };
const data = {rows: [], shared_minutes: []}, err = {}, at = {main: {}, disclosures: {}};
for (const [feed, u] of FEEDS) { try { const r = await fetch(u, {credentials: 'include'}); if (!r.ok) throw new Error('status ' + r.status);
  const x = new DOMParser().parseFromString(await r.text(), 'text/xml'); const items = [...x.querySelectorAll('item')];
  if (!items.length) throw new Error('no items');
  for (const i of items) { const g = t => (i.querySelector(t) || {}).textContent || ''; const link = g('link').split('?')[0];
    if (!/\/article\/articledetail\/id\/\d+$/.test(link)) continue;                 // chart and report pages carry no text
    const id = link.split('/').pop(), d = new DOMParser().parseFromString(g('description'), 'text/html'), t = stamp(g('pubDate'));
    d.querySelectorAll('.ckeCaption,img,script,style').forEach(e => e.remove());
    d.querySelectorAll('p,td,tr,div,br,li').forEach(e => e.append(' ')); at[feed][id] = t;
    if (!SINCE || t >= SINCE) data.rows.push({feed, id, stamped: t, title: N(g('title')), text: N(d.body.textContent).slice(0, 1200)}); }
} catch (e) { err[feed] = String(e.message || e); } }
for (const id in at.main) if (at.disclosures[id]) data.shared_minutes.push((new Date(at.disclosures[id].replace(' ', 'T')) - new Date(at.main[id].replace(' ', 'T'))) / 60000);
data.rows = data.rows.filter(r => r.feed === 'main' || !at.main[r.id]);                // in both feeds: kept once
const js = JSON.stringify(data); let h = 0x811c9dc5;
for (const b of new TextEncoder().encode(js)) { h ^= b; h = Math.imul(h, 0x01000193) >>> 0; }
const pre = document.createElement('pre'); pre.translate = false; pre.className = 'notranslate'; pre.textContent = JSON.stringify({hash: h, err, data});
document.body.innerHTML = ''; document.body.appendChild(pre);
JSON.stringify({rows: data.rows.length, shared_minutes: data.shared_minutes, hash: h, chars: pre.textContent.length, err});
