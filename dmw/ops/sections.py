"""Dashboard sections (Saad, 13 Dec 2026): one button = one job on the run machine. The same jobs are pressed in order by
the 7:15 run (dmw_run.py), and the local dashboard (dmw/dashboard/server.py) shows each tile's state.
Slot ids are the page's own (dmw/templates/dmw-en-template.html); an Arabic id is the same id with "ar." in front.
State per edition: ~/dmw-work/<edition>/state/sections.json and running.json (one job at a time)."""
import datetime as dt, json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import machine                                                    # noqa: E402

# key, name, slot pattern (EN id), wired: True once the job exists in dmw_run.run_section
SECTIONS = [
    ('tasi', 'Tadawul Data', r'^s1\.(cards|index)\.|^s3\.tasi\.|^s3\.markets\.r15c', True),
    ('tbul', 'Tadawul Commentary', r'^s1\.news\.r2c0\.p1\.', True),
    ('xcal', 'Economic calendar', r'^s2\.flow\.r1\dc', True),
    ('ecal', 'Event calendar', r'^s2\.flow\.r[5-9]c', True),
    ('intl', 'International Markets', r'^s3\.markets\.r([2-9]|1[01])c', True),
    ('regl', 'Regional Markets', r'^s3\.markets\.r(1[2-9]|2\d)c', True),
    ('comm', 'Commodity Prices', r'^s3\.global\.r([2-9]|1[0-3])c', True),
    ('rate', 'Interest Rates', r'^s3\.global\.r(1[4-9]|2\d)c', True),
    ('gbul', 'US/Asia Commentary', r'^s1\.news\.r2c0\.p0\.', True),
    ('enews', 'Economic news', r'^s1\.news\.r6c0\.', True),
    ('cnews', 'Corporate news', r'^s1\.news\.r10c0\.|^s2\.flow\.r2c0\.', True),
    ('res', 'Results', r'$^', True),
]
PRI = ['tasi', 'intl', 'regl', 'comm', 'rate', 'tbul', 'gbul', 'xcal', 'ecal', 'enews', 'cnews', 'res']   # first match wins
NAME = {k: n for k, n, _, _ in SECTIONS}
WIRED = [k for k, _, _, w in SECTIONS if w]
_RE = {k: re.compile(p) for k, _, p, _ in SECTIONS}


def section_of(slot_id):
    b = slot_id[3:] if slot_id.startswith('ar.') else slot_id
    if b.startswith('s1.title.'):
        return None
    return next((k for k in PRI if _RE[k].search(b)), None)


def edition_values(index_html):
    """The EDITION map that dmw/build/build.py and build_ar.py write into the page ({} if none yet)."""
    if not os.path.exists(index_html):
        return {}
    h = open(index_html, encoding='utf-8').read()
    i = h.find('const EDITION=')
    if i < 0:
        return {}
    return json.JSONDecoder().raw_decode(h, i + len('const EDITION='))[0]


def state_dir(work):
    d = os.path.join(work, 'state'); os.makedirs(d, exist_ok=True); return d


def load(work):
    f = os.path.join(state_dir(work), 'sections.json')
    return json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}


def save(work, st):
    f = os.path.join(state_dir(work), 'sections.json')
    json.dump(st, open(f + '.tmp', 'w', encoding='utf-8'), indent=1, ensure_ascii=False); os.replace(f + '.tmp', f)


def running(work):
    """The job running now, or None. A lock whose process is gone is stale and removed."""
    f = os.path.join(state_dir(work), 'running.json')
    if not os.path.exists(f):
        return None
    r = json.load(open(f, encoding='utf-8'))
    if not machine.pid_alive(r['pid']):
        os.remove(f); return None
    return r


def lock(work, key, pid):
    r = running(work)
    if r and r['pid'] != pid:
        return False
    json.dump({'section': key, 'pid': pid, 'started': dt.datetime.now(dt.timezone(dt.timedelta(hours=5))).strftime('%H:%M:%S')},
              open(os.path.join(state_dir(work), 'running.json'), 'w', encoding='utf-8')); return True


def unlock(work):
    f = os.path.join(state_dir(work), 'running.json')
    if os.path.exists(f):
        os.remove(f)


def summary(work, index_html):
    """Per section: slots filled, TK, last run (time, ok or failed), status empty | filled | review | running."""
    vals, st, run = edition_values(index_html), load(work), running(work)
    out = {k: {'name': NAME[k], 'wired': k in WIRED, 'filled': 0, 'tk': 0} for k in NAME}
    for sid, v in vals.items():
        k = section_of(sid)
        if k and v not in (None, ''):
            out[k]['tk'] += v == 'TK'; out[k]['filled'] += v != 'TK'   # TK is not filled (Saad, 13 Dec 2026)
    for k, o in out.items():
        last = st.get(k, {})
        o.update(last)
        o['status'] = ('running' if run and run['section'] == k else
                       'empty' if not o['filled'] and not o['tk'] and not last else
                       'review' if o['tk'] or last.get('rc', 0) or not o['filled'] else 'filled')
    return out
