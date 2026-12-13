#!/usr/bin/env bash
# One sweep for a DMW edition, EN and AR, slides 1-3, from the repo only. One set of scripts for every
# edition, dates as arguments (Saad, 10 Dec 2026 6:44 PM PKT). Dates: dmw/lib/edition.py.
# Inputs: dmw/audit/data/<market date>/ (saved source reads), dmw/data/ (CSVs, companies), dmw/templates/,
# dmw/templates/ (EN and AR pptx). Output: <out>/index.html (EN + AR); logs in dmw/audit/<edition date>/.
# Global rows (Saad, 10 Dec 2026 9:13 PM PKT): the Bloomberg Excel, if saved as data/<market date>/dmw-data-bloomberg.xlsx, is
# read by dmw/readers/bloomberg_excel.py (stops if its layout changed), then dmw/audit/append_global.py adds the global
# CSV rows from the saved extracts (fills blanks only, never overwrites). --live (Mac or office PC only; the cloud can't
# reach Yahoo) first runs dmw/readers/yahoo_pull.py (yfinance) for the global date.
# Usage: bash dmw/audit/run.sh <edition date YYYY-MM-DD> <market date YYYY-MM-DD> <out dir> [--live]
#   e.g. bash dmw/audit/run.sh 2026-12-13 2026-12-10 /tmp/dmw-1213   (10 Dec audit: 2026-12-10 2026-12-09)
set -euo pipefail
ED=${1:?edition date}; M=${2:?market date}; OUT=${3:?out dir}; LIVE=${4:-}; mkdir -p "$OUT/charts"
G=$(python3 -c "import sys; sys.path.insert(0, 'dmw/lib'); import edition; print(edition.dates('$ED', '$M')['glob'])")
D=dmw/audit/data/$M
echo "1/6 append market date rows (never overwrites)"; python3 dmw/audit/append.py $M
if [ "$LIVE" = "--live" ]; then echo "1a yfinance pull, global date $G"; python3 dmw/readers/yahoo_pull.py $G --out $D/yahoo-extract.json \
  || echo "ALERT yfinance pull failed, Yahoo rows skipped (TREE R3.3): rows stay as the CSV has them"
  if [[ "$M" > "$G" ]]; then echo "1a yfinance pull, market date $M (Sunday Gulf closes)"; python3 dmw/readers/yahoo_pull.py $M --out $D/yahoo-extract-market.json \
    || echo "ALERT yfinance market-date pull failed: Gulf rows stay as the CSV has them"; fi
elif [ -n "$LIVE" ]; then echo "unknown option $LIVE (only --live)"; exit 2; fi
if [ -f $D/dmw-data-bloomberg.xlsx ]; then echo "1b Bloomberg Excel, global date $G"; python3 dmw/readers/bloomberg_excel.py $D/dmw-data-bloomberg.xlsx $G --market $M --out $D/bloomberg-extract.json; fi
echo "1c append global rows (fills blanks only)"; python3 dmw/audit/append_global.py $M $G
echo "1d archive CSV of the day's reads";  python3 dmw/audit/archive.py $M
echo "2/6 EN charts";  python3 dmw/audit/charts.py $M "$OUT/charts"
echo "3/6 AR charts";  python3 dmw/audit/charts.py $M "$OUT/charts" ar
echo "4/6 EN build";   python3 dmw/audit/build.py dmw/templates/dmw-en-template.html "$OUT" "$OUT/charts" $ED $M
echo "5/6 AR build";   python3 dmw/audit/build_ar.py "$OUT/index.html" "$OUT/index.html" "$OUT/charts" $ED $M
echo "6/6 tie-out";    python3 dmw/audit/check_slots.py "$OUT/index.html" $M $ED
