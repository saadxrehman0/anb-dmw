"""Saved readings are never overwritten (Saad, 15 Dec 2026). The first read keeps its name; a later read with other figures
is saved beside it as -2, -3 ...; the same figures again save nothing. Until then a second pull replaced the first: on
15 Dec 2026 the afternoon pull wrote that day's prices over the 14 Dec readings.

  python3 dmw/lib/readings.py use <reading-2.json> --reason "..."
      use a later reading instead of the first: the first is kept as <reading>-replaced-N, and the change is logged"""
import json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
NOTE = ('source', 'read', 'read_utc', 'time_read', 'machine', 'note')         # when and how it was read, not what


def versions(path):
    """Every saved read of a page, first to last."""
    b, e = os.path.splitext(path); out = [path] if os.path.exists(path) else []; n = 2
    while os.path.exists(f'{b}-{n}{e}'):
        out.append(f'{b}-{n}{e}'); n += 1
    return out


def latest(path):
    v = versions(path)
    return v[-1] if v else path


def figures(text, name=''):
    """The figures of a reading, without the notes on when it was read."""
    if name.endswith('.json'):
        def strip(x):
            if isinstance(x, dict): return {k: strip(v) for k, v in x.items() if k not in NOTE}
            return [strip(v) for v in x] if isinstance(x, list) else x
        return strip(json.loads(text))
    return re.sub(r'\(read [^)]*\)', '', text).replace('\r\n', '\n').strip()


def read(p):
    with open(p, encoding='utf-8', newline='') as fh:
        return fh.read()


def save(path, text, against='any'):
    """Save a reading. Returns (file, state): 'new', 'same' (nothing written) or 'differs' (saved beside the first).
    against='latest': compare with the last read only, for a source that is replaced on purpose (the Bloomberg Excel)."""
    v = versions(path); new = figures(text, path)
    for p in (v[-1:] if against == 'latest' else v):
        if figures(read(p), p) == new:
            return p, 'same'
    b, e = os.path.splitext(path); p = path if not v else f'{b}-{len(v) + 1}{e}'
    os.makedirs(os.path.dirname(p) or '.', exist_ok=True)
    with open(p, 'x', encoding='utf-8', newline='') as fh:                   # 'x': refuses a file that exists
        fh.write(text)
    return p, 'differs' if v else 'new'


def keep_old(path):
    """Before a file sent on purpose takes this name: the old one is kept as <name>-replaced-N. Returns its new name."""
    if not os.path.exists(path):
        return ''
    b, e = os.path.splitext(path); n = 1
    while os.path.exists(f'{b}-replaced-{n}{e}'):
        n += 1
    os.rename(path, f'{b}-replaced-{n}{e}')
    return f'{b}-replaced-{n}{e}'


def use(path, reason):
    import market_csv
    m = re.fullmatch(r'(.+)-\d+(\.\w+)', path.replace('\\', '/'))
    if not m or not os.path.exists(path) or not os.path.exists(m[1] + m[2]):
        raise SystemExit(f'{path} is not a later read of a saved page: nothing changed')
    base = m[1] + m[2]; text = read(path); old = keep_old(base)
    with open(base, 'x', encoding='utf-8', newline='') as fh:
        fh.write(text)
    market_csv.log(os.path.basename(os.path.dirname(base)), f'reading {base}', os.path.basename(old), os.path.basename(path), path, reason)
    print(f'{base} now holds {os.path.basename(path)}; the first read is kept as {os.path.basename(old)}')


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('do', choices=['use']); ap.add_argument('path'); ap.add_argument('--reason', required=True)
    a = ap.parse_args(); use(a.path, a.reason)
