"""Keep Saad's Desktop edits when the run writes a new copy (TREE A2b "From 10:00 the run builds on Saad's Desktop file";
audit B-03, 13 Dec 2026).
Saad's edits = what differs between his Desktop file and the last copy the run wrote there. They are laid onto the
run's new deck, so the run still adds, reorders and fills its own items but never undoes his:
  - table cells: a one-paragraph cell he changed keeps his text and format; a cell holding bullets (several
    paragraphs, e.g. slide 1 news rows) is merged per paragraph like a text box; a table whose rows he added or
    removed is kept whole;
  - text boxes (bullets): paragraphs he changed or added stay, paragraphs he deleted stay out, the run's own new
    paragraphs go in where the run puts them;
  - a shape he deleted stays deleted; a picture or chart he changed cannot be carried over and is listed.
IF the slide count differs from the run's last copy (he added or removed slides): nothing is merged; the caller
saves the run's deck beside his with "-run" in the name and alerts.
merge(new, desktop, last, out) -> list of notes (one per kept edit), or None when it cannot merge."""
import copy, difflib
from pptx import Presentation

NS = '{http://schemas.openxmlformats.org/drawingml/2006/main}'


def _ptext(p):
    return ''.join(t.text or '' for t in p.iter(NS + 't')).strip()


def _cells(tbl):
    return [[tc for tc in tr.findall(NS + 'tc')] for tr in tbl.findall(NS + 'tr')]


def _ctext(tc):
    return ''.join(t.text or '' for t in tc.iter(NS + 't')).strip()


def _key(shapes):
    seen, out = {}, {}
    for sh in shapes:
        k = (sh.name, seen.get(sh.name, 0)); seen[sh.name] = k[1] + 1; out[k] = sh
    return out


def _merge_text(nsh, dsh, lsh, where, notes):
    _merge_paras(*(s._element.find('.//' + '{http://schemas.openxmlformats.org/presentationml/2006/main}txBody') for s in (nsh, dsh, lsh)), where, notes)


def _merge_paras(nb, db, lb, where, notes):
    """Paragraph-level merge of one text body (a text box or a table cell's txBody)."""
    if nb is None or db is None or lb is None:
        return
    lp, dp = lb.findall(NS + 'p'), db.findall(NS + 'p')
    lt, dt_ = [_ptext(p) for p in lp], [_ptext(p) for p in dp]
    if lt == dt_:
        return
    ops = [o for o in difflib.SequenceMatcher(None, lt, dt_, autojunk=False).get_opcodes() if o[0] != 'equal']
    drop, swap, after = set(), {}, {}
    for tag, i1, i2, j1, j2 in ops:
        mine = [copy.deepcopy(p) for p in dp[j1:j2]]
        if tag in ('delete', 'replace'):
            for i in range(i1, i2): drop.add(lt[i])
            if mine: swap[lt[i1]] = mine
        else:                                   # insert: after last paragraph i1 - 1 (or at the top)
            after.setdefault(lt[i1 - 1] if i1 else None, []).extend(mine)
        notes.append(f"{where}: kept Saad's {tag} {' / '.join(x[:40] for x in dt_[j1:j2]) or ' / '.join(x[:40] for x in lt[i1:i2])}")
    have = {_ptext(p) for p in nb.findall(NS + 'p')}           # already in the run's deck (merged before): no double
    for d_ in (swap, after):
        for k in list(d_):
            d_[k] = [q for q in d_[k] if _ptext(q) not in have]
    np_ = nb.findall(NS + 'p')
    for p in after.pop(None, [])[::-1]:
        np_[0].addprevious(p) if np_ else nb.append(p)
    for p in np_:
        t = _ptext(p)
        if t in swap:
            for q in swap.pop(t)[::-1]: p.addnext(q)
        if t in after:
            for q in after.pop(t)[::-1]: p.addnext(q)
        if t in drop:
            nb.remove(p)
    for rest in list(swap.values()) + list(after.values()):     # anchor no longer in the run's deck: keep his text at the end
        for q in rest: nb.append(q)


def merge(new, desktop, last, out):
    N, Dk, L = Presentation(new), Presentation(desktop), Presentation(last)
    if len(Dk.slides) != len(L.slides):
        return None
    notes = []
    for i, (ds, ls) in enumerate(zip(Dk.slides, L.slides)):
        if i >= len(N.slides):
            break
        ns_ = N.slides[i]; nk, dk, lk = _key(ns_.shapes), _key(ds.shapes), _key(ls.shapes)
        for k, lsh in lk.items():
            where = f'slide {i + 1} {k[0]}'
            if k not in dk:                                        # Saad deleted the shape
                if k in nk:
                    el = nk[k]._element; el.getparent().remove(el); notes.append(f'{where}: kept Saad\'s deletion')
                continue
            dsh, nsh = dk[k], nk.get(k)
            if nsh is None:
                continue
            if lsh.has_table:
                lc, dc, nc = _cells(lsh._element.find('.//' + NS + 'tbl')), _cells(dsh._element.find('.//' + NS + 'tbl')), _cells(nsh._element.find('.//' + NS + 'tbl'))
                if len(lc) != len(dc):                             # he added or removed rows: his table stays whole
                    if [[_ctext(c) for c in r] for r in lc] != [[_ctext(c) for c in r] for r in dc]:
                        nt = nsh._element.find('.//' + NS + 'tbl'); nt.getparent().replace(nt, copy.deepcopy(dsh._element.find('.//' + NS + 'tbl')))
                        notes.append(f'{where}: Saad changed the rows, his table kept whole')
                    continue
                for r, (lr, dr) in enumerate(zip(lc, dc)):
                    for c, (lcell, dcell) in enumerate(zip(lr, dr)):
                        if _ctext(lcell) == _ctext(dcell) or r >= len(nc) or c >= len(nc[r]):
                            continue
                        lb, db = lcell.find(NS + 'txBody'), dcell.find(NS + 'txBody')
                        if max(len(lb.findall(NS + 'p')), len(db.findall(NS + 'p'))) > 1:   # bullets in a cell: per paragraph
                            _merge_paras(nc[r][c].find(NS + 'txBody'), db, lb, f'{where} r{r}c{c}', notes)
                        else:                                                             # one figure or label: his cell wins
                            nc[r][c].getparent().replace(nc[r][c], copy.deepcopy(dcell))
                            notes.append(f'{where} r{r}c{c}: kept Saad\'s "{_ctext(dcell)[:40]}"')
            elif lsh.has_text_frame:
                _merge_text(nsh, dsh, lsh, where, notes)
            elif lsh.shape_type == 13 and lsh.image.blob != dsh.image.blob:
                notes.append(f'{where}: Saad changed this picture; not carried over (check by hand)')
    N.save(out)
    return notes
