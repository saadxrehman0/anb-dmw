-- dmw_history.sqlite: the 106 published editions, 15 Jul to 10 Dec 2026, corrected (Saad, 15 Dec 2026).
-- Later editions are dmw/past-editions/editions/<date>.csv. Read only through dmw/lib/history.py.
CREATE TABLE editions (
  edition_date TEXT PRIMARY KEY,                       -- YYYY-MM-DD
  read_from    TEXT NOT NULL                           -- 'decks', or what stood in for a deck that was saved over
);
CREATE TABLE types (                                   -- the news types a writer may look up
  section TEXT NOT NULL CHECK (section IN ('Economic','Corporate')),
  code TEXT NOT NULL, name TEXT NOT NULL, family TEXT NOT NULL,
  rule TEXT,                                           -- what belongs to it (Corporate); Economic names say it themselves
  PRIMARY KEY (section, code)
);
CREATE TABLE news (                                    -- one row = one story, in both languages
  item_id      INTEGER PRIMARY KEY,
  edition_date TEXT NOT NULL REFERENCES editions,
  section      TEXT NOT NULL CHECK (section IN ('Global','TASI','Economic','Corporate')),
  position     INTEGER NOT NULL CHECK (position > 0),
  type_code    TEXT,                                   -- Economic and Corporate only
  company_code TEXT,                                   -- Bloomberg ticker without " AB"
  source       TEXT NOT NULL,                          -- Argaam, Tadawul, ...
  text_en      TEXT NOT NULL CHECK (trim(text_en) <> ''),
  text_ar      TEXT NOT NULL CHECK (trim(text_ar) <> ''),
  example      INTEGER NOT NULL CHECK (example IN (0,1)), -- 0 = it ran, but nothing is written like it (old wording, or the run's own translation)
  UNIQUE (edition_date, section, position),
  CHECK ((section IN ('Economic','Corporate')) = (type_code IS NOT NULL)),
  FOREIGN KEY (section, type_code) REFERENCES types (section, code)
);
CREATE TABLE results (                                 -- one row = one company's results line; net profit, SAR mn
  item_id      INTEGER PRIMARY KEY,
  edition_date TEXT NOT NULL REFERENCES editions,
  position     INTEGER NOT NULL CHECK (position > 0),
  short_name   TEXT NOT NULL, code TEXT NOT NULL, ticker TEXT, name_ar TEXT NOT NULL,
  period       TEXT NOT NULL,                               -- as printed, e.g. 2Q26
  profit REAL NOT NULL, prior REAL NOT NULL, change REAL NOT NULL, pct REAL, consensus REAL, variance REAL,
  UNIQUE (edition_date, position)
);
CREATE TABLE calendar (                                -- one row = one event or economic release, in both languages
  item_id      INTEGER PRIMARY KEY,
  edition_date TEXT NOT NULL REFERENCES editions,
  kind         TEXT NOT NULL CHECK (kind IN ('event','economic')),
  position     INTEGER NOT NULL CHECK (position > 0),
  event_date   TEXT NOT NULL,
  company_en TEXT, company_ar TEXT,                    -- event rows
  event_en TEXT NOT NULL, event_ar TEXT NOT NULL,
  prior TEXT, estimate TEXT,                           -- economic rows, as printed
  example INTEGER NOT NULL CHECK (example IN (0,1)),
  UNIQUE (edition_date, kind, position),
  CHECK (kind = 'economic' OR (company_en IS NOT NULL AND company_ar IS NOT NULL))
);
