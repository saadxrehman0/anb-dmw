-- DMW history database. UTF-8 SQLite. EN and AR side by side.
PRAGMA foreign_keys = ON;

CREATE TABLE editions (
  edition_date      TEXT PRIMARY KEY,      -- folder date, YYYY-MM-DD
  printed_date_en   TEXT,                  -- date printed on EN slide 1, YYYY-MM-DD
  printed_date_ar   TEXT,                  -- date printed on AR slide 1, YYYY-MM-DD
  file_en           TEXT, file_ar TEXT,    -- source file names (finals only)
  template          TEXT NOT NULL DEFAULT 'v1',
  imported_at       TEXT NOT NULL
);

-- One row per bullet / table row a reader would see.
CREATE TABLE items (
  item_id       INTEGER PRIMARY KEY,
  edition_date  TEXT NOT NULL REFERENCES editions(edition_date),
  section       TEXT NOT NULL CHECK (section IN ('TASI','Global','Economic','Corporate','Results','Event calendar','Economic calendar')),
  position      INTEGER NOT NULL,          -- order inside the section, from 1
  slide         INTEGER,                   -- slide the EN text sits on
  type          TEXT,                      -- fixed keyword rule result; NULL = untagged
  type_rule     TEXT,                      -- which rule fired
  text_en       TEXT, text_ar TEXT,
  company_code  TEXT,                      -- Bloomberg code, e.g. JARIR (without " AB")
  source        TEXT,                      -- trailing (Argaam) / (Tadawul) etc.
  pair_status   TEXT NOT NULL,             -- 'paired', 'en_only', 'ar_only', 'different_story' (EN and AR decks differ; pair_fixes.json)
  src_ref       TEXT                       -- where in the deck: e.g. s1.box2.p1 or s2.results.r4
);
CREATE INDEX ix_items_section_date ON items(section, edition_date);

-- Each number inside a bullet.
CREATE TABLE figures (
  figure_id   INTEGER PRIMARY KEY,
  item_id     INTEGER NOT NULL REFERENCES items(item_id),
  ord         INTEGER NOT NULL,
  raw         TEXT NOT NULL,               -- exact text as printed, e.g. "SAR 46.7 mn"
  value       REAL,                        -- numeric value as printed (no unit scaling)
  unit        TEXT,                        -- '%','SAR mn','SAR bn','USD bn','points','bps',...
  period      TEXT,                        -- nearest period token, e.g. 3Q26, 9M26, October 2026
  is_change   INTEGER NOT NULL DEFAULT 0   -- 1 if the number is a % change (YoY/QoQ/rose x%)
);
CREATE INDEX ix_fig_item ON figures(item_id);

-- Slide 1 numbers, one row per day, number columns.
CREATE TABLE market_daily (
  edition_date TEXT PRIMARY KEY REFERENCES editions(edition_date),
  tasi_close REAL, tasi_value_sar_bn REAL,
  tasi_dod_pct REAL, tasi_mtd_pct REAL, tasi_ytd_pct REAL,
  tasi_value_dod_pct REAL, tasi_value_3m_pct REAL, tasi_value_6m_pct REAL,
  tasi_1y_pct REAL, tasi_3y_pct REAL, tasi_5y_pct REAL,
  nomu_close REAL, nomu_value_sar_mn REAL,
  nomu_dod_pct REAL, nomu_mtd_pct REAL, nomu_ytd_pct REAL,
  nomu_value_dod_pct REAL, nomu_value_3m_pct REAL, nomu_value_6m_pct REAL,
  nomu_1y_pct REAL, nomu_3y_pct REAL, nomu_5y_pct REAL
);

-- Slide 3 tables (and the Results table), one row per cell value, numbers as REAL.
CREATE TABLE market_data (
  edition_date TEXT NOT NULL REFERENCES editions(edition_date),
  block        TEXT NOT NULL,              -- e.g. 'TOP PERFORMERS — SECTORS', 'COMMODITY PRICES'
  row_ord      INTEGER NOT NULL,
  row_label    TEXT NOT NULL,              -- e.g. 'Brent (USD/bbl)'
  metric       TEXT NOT NULL,              -- column header, e.g. 'Last Close', '%∆', 'YTD ∆'
  value        REAL,                       -- NULL when printed as N/A or '-'
  raw          TEXT,
  row_label_ar TEXT,
  PRIMARY KEY (edition_date, block, row_ord, metric)
);

-- Event and economic calendars, one row per event.
CREATE TABLE calendar (
  cal_id       INTEGER PRIMARY KEY,
  edition_date TEXT NOT NULL REFERENCES editions(edition_date),
  kind         TEXT NOT NULL CHECK (kind IN ('event','economic')),
  position     INTEGER NOT NULL,
  event_date   TEXT,                       -- YYYY-MM-DD parsed from the EN cell
  event_date_raw TEXT,
  company_en   TEXT, company_ar TEXT,      -- event calendar only
  event_en     TEXT, event_ar TEXT,
  prior        TEXT, estimate TEXT,        -- economic calendar only, as printed
  item_id      INTEGER REFERENCES items(item_id)
);

-- Approved templates (left EMPTY until Saad approves them).
CREATE TABLE templates (
  template_id  INTEGER PRIMARY KEY,
  section      TEXT NOT NULL,
  type         TEXT NOT NULL,
  body_en      TEXT, body_ar TEXT,
  approved_by  TEXT, approved_at TEXT
);

-- Rules: one active rule per slot (left EMPTY). Old versions move to rules_history,
-- which section agents are never given.
CREATE TABLE rules (
  slot_id      TEXT PRIMARY KEY,
  section      TEXT NOT NULL,
  rule_text    TEXT NOT NULL,
  version      INTEGER NOT NULL,
  approved_by  TEXT NOT NULL,
  approved_at  TEXT NOT NULL
);
CREATE TABLE rules_history (
  slot_id      TEXT NOT NULL,
  version      INTEGER NOT NULL,
  rule_text    TEXT NOT NULL,
  approved_by  TEXT, approved_at TEXT,
  replaced_at  TEXT NOT NULL,
  PRIMARY KEY (slot_id, version)
);

-- Import checks.
CREATE TABLE date_mismatches (
  edition_date TEXT NOT NULL, lang TEXT NOT NULL, printed_date TEXT, note TEXT
);
CREATE TABLE import_issues (
  edition_date TEXT, section TEXT, issue TEXT NOT NULL
);

-- Section-scoped read-only views: each specialist agent gets only its own view.
CREATE VIEW v_tasi        AS SELECT edition_date, position, type, text_en, text_ar FROM items WHERE section='TASI';
CREATE VIEW v_global      AS SELECT edition_date, position, type, text_en, text_ar FROM items WHERE section='Global';
CREATE VIEW v_economic    AS SELECT edition_date, position, type, text_en, text_ar, source FROM items WHERE section='Economic';
CREATE VIEW v_corporate   AS SELECT edition_date, position, type, text_en, text_ar, company_code, source FROM items WHERE section IN ('Corporate','Results');
CREATE VIEW v_calendars   AS SELECT * FROM calendar;
CREATE VIEW v_market      AS SELECT * FROM market_daily;

-- Printed table titles/column headers and slide-1 card text, verbatim, so the
-- round-trip check can rebuild every printed string.
CREATE TABLE printed_labels (
  edition_date TEXT NOT NULL, lang TEXT NOT NULL, slide INTEGER NOT NULL,
  ref TEXT NOT NULL, text TEXT NOT NULL
);
