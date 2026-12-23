"""File names for every file the run hands to the team (Saad, 14 Dec 2026).

One rule for all of them: the name ends with " - YYYYMMDD" (the edition date) just before the extension.
    ANB Daily Market Watch - EN - 20261215.pptx / .pdf
    ANB Daily Market Watch - AR - 20261215.pptx / .pdf
    ANB Daily Market Watch - EN run copy - 20261215.pptx / .pdf   (when Saad's Desktop deck is open; desktop_copies.py)
    EMAIL MB - 20261215.docx
    DMW Write Up - 20261215.docx
    Calendar - 20261215.xlsx

Every script builds these names here, never by hand, so they cannot drift apart again (before this module the run
wrote "... - EN 20261215", "EMAIL MB 20261215", "DMW Write Up 20261215" and "20261215 Manual File-Calendar").
The calendar file was "Manual File-Calendar - <date>" until 23 Dec 2026 (Atif: "remove this from the name").
Readers that look for an earlier edition's file (templates, imports) use find(), which also accepts those older
names, because files already on the work drive keep them.
"""
import glob, os, re

DECK = 'ANB Daily Market Watch - {lang}'
EMAIL = 'EMAIL MB'
WRITE_UP = 'DMW Write Up'
CALENDAR = 'Calendar'


def ymd(edition):
    """'2026-12-15' or '20261215' -> '20261215'."""
    s = str(edition).replace('-', '')
    if not re.fullmatch(r'\d{8}', s):
        raise ValueError(f'edition date must be YYYY-MM-DD or YYYYMMDD, got {edition!r}')
    return s


def dated(base, edition, ext):
    """'<base> - YYYYMMDD.<ext>'."""
    return f'{base} - {ymd(edition)}.{ext.lstrip(".")}'


def deck(lang, edition, ext='pptx', run_copy=False):
    base = DECK.format(lang=lang.upper()) + (' run copy' if run_copy else '')
    return dated(base, edition, ext)


def email(edition):
    return dated(EMAIL, edition, 'docx')


def write_up(edition):
    return dated(WRITE_UP, edition, 'docx')


def calendar(edition):
    return dated(CALENDAR, edition, 'xlsx')


OK = re.compile(r'.+ - \d{8}\.(pptx|pdf|docx|xlsx)$')


def is_dated(name):
    """True when a file name follows the rule (ends with ' - YYYYMMDD.<ext>')."""
    return bool(OK.match(os.path.basename(name)))


# Older names, still on the work drive: readers accept them (newest edition first is the caller's job).
_OLD = {
    WRITE_UP: ['DMW Write Up {d}.docx', 'DMW Writeup - {d}.docx', 'DMW Writeups {d}*.docx'],
    CALENDAR: ['Manual File-Calendar - {d}.xlsx', '{d} Manual File-Calendar.xlsx', 'Manual File-Calendar.xlsx'],
    EMAIL: ['EMAIL MB {d}.docx'],
}


def find(folder, base, ext, edition='????????'):
    """Files in folder for base, new name first, then the older names. edition may be a date or '????????'."""
    d = edition if edition == '????????' else ymd(edition)
    pats = [f'{base} - {d}.{ext}'] + [p.format(d=d) for p in _OLD.get(base, [])]
    out = []
    for p in pats:
        out += [x for x in sorted(glob.glob(os.path.join(folder, p))) if x not in out]
    return out


if __name__ == '__main__':   # self-test
    assert deck('en', '2026-12-15') == 'ANB Daily Market Watch - EN - 20261215.pptx'
    assert deck('AR', '20261215', 'pdf') == 'ANB Daily Market Watch - AR - 20261215.pdf'
    assert deck('EN', '2026-12-15', run_copy=True) == 'ANB Daily Market Watch - EN run copy - 20261215.pptx'
    assert email('2026-12-15') == 'EMAIL MB - 20261215.docx'
    assert write_up('2026-12-15') == 'DMW Write Up - 20261215.docx'
    assert calendar('2026-12-15') == 'Calendar - 20261215.xlsx'
    for n in (deck('EN', '20261215'), email('20261215'), write_up('20261215'), calendar('20261215')):
        assert is_dated(n), n
    assert not is_dated('20261215 Manual File-Calendar.xlsx') and not is_dated('EMAIL MB 20261215.docx')
    print('names self-test ok')
