# Button bookmarks (Saad, 13 Dec 2026)

Buttons that read a stream of items keep a bookmark for the edition: Economic news, Corporate news,
Results, Event calendar, Economic calendar. Data table buttons re-pull in full each press.

- First press for the edition: read from the start of the window (TREE B1, L1, I1).
- Each later press: read only items not in `seen`, add them, move the bookmark.
- One bookmark per source (Tadawul, Argaam, Zawya, SPA, ...), not one per button.
- `seen` keeps every item already read, so a late-posted item with an earlier time stamp is still caught.
- New edition wipes every bookmark; Clear on a button wipes that button's.
- File: `dmw/runs/<edition date>/state/<button>.json` in the repo.

```json
{"edition": "2026-12-13", "button": "corporate-news", "presses": 2, "last_checked": "9:12 AM",
 "last_by_source": {"Tadawul": {"item": "<item id or URL>", "title": "...", "read_at": "9:12 AM"}},
 "seen": ["<item id or URL>", "..."]}
```
In the real run the item id is the article URL (or Tadawul announcement id) and the time is the page date (TREE B1).
