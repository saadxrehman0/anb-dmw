"""Find the slide 3 Bloomberg layout in an Excel file and read it by the 9 Dec 2026 cell names.

Two shapes come in (Saad, 13 Dec 2026, card "Map the team workbook"):
  - Saad's one-sheet Terminal export (9 Dec 2026): the layout starts at A1 of the only sheet.
  - The team's full workbook "DMW - Data.xlsx" (26 sheets, team DMW folder): the same layout sits on one sheet
    (PPT-ENG on 11 Dec 2026: title at D107, 32/32 labels match) at another column/row.
locate() searches every sheet for the "International Markets" title (A33 on 9 Dec) and returns a view whose cell
names are the 9 Dec ones, so the readers keep one set of cell names. The label check in bloomberg_excel.py still runs
on that view: if any label differs, the read stops (exit 2) as before.
"""
import openpyxl
try:   # the team workbook carries one 227-megapixel picture; Pillow's default guard (179 MP) stops openpyxl loading it.
    from PIL import Image  # raise the guard to 300 MP for these reads only; anything bigger still stops.
    Image.MAX_IMAGE_PIXELS = max(Image.MAX_IMAGE_PIXELS or 0, 300_000_000)
except ImportError:
    pass
from openpyxl.utils import column_index_from_string, get_column_letter

ANCHOR = ('A', 33, 'International Markets')


class View:
    def __init__(self, ws, dc, dr):
        self.ws, self.dc, self.dr, self.title = ws, dc, dr, ws.title

    def _ref(self, cell):
        col = ''.join(ch for ch in cell if ch.isalpha()); row = int(cell[len(col):])
        return f'{get_column_letter(column_index_from_string(col) + self.dc)}{row + self.dr}'

    def __getitem__(self, cell):
        return self.ws[self._ref(cell)]

    def where(self, cell):
        return f'{self.title}!{self._ref(cell)}'


def locate(path, check=None):
    """check(view) -> list of label mismatches; the first sheet/offset with none wins. Without check: the anchor only."""
    wb = openpyxl.load_workbook(path, data_only=True)
    sheets = [wb.active] + [ws for ws in wb.worksheets if ws is not wb.active]
    tried = []
    for ws in sheets:
        for row in ws.iter_rows(max_row=min(ws.max_row, 400), max_col=min(ws.max_column, 60)):
            for c in row:
                if isinstance(c.value, str) and c.value.strip() == ANCHOR[2]:
                    v = View(ws, c.column - column_index_from_string(ANCHOR[0]), c.row - ANCHOR[1])
                    bad = check(v) if check else []
                    if not bad:
                        return v
                    tried.append((ws.title, c.coordinate, len(bad)))
    return tried   # a list = not found; each entry: sheet, anchor cell, labels that differ
