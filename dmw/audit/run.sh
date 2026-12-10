#!/usr/bin/env bash
# One sweep for a DMW edition, EN and AR, slides 1-3, from the repo only. One set of scripts for every
# edition, dates as arguments (Saad, 10 Dec 2026 6:44 PM PKT). Dates: dmw/lib/edition.py.
# Inputs: dmw/audit/data/<market date>/ (saved source reads), dmw/data/ (CSVs, companies), dmw/templates/,
# dmw/lessons/old-files/templates/ (AR pptx). Output: <out>/index.html (EN + AR); logs in dmw/audit/<edition date>/.
# Usage: bash dmw/audit/run.sh <edition date YYYY-MM-DD> <market date YYYY-MM-DD> <out dir>
#   e.g. bash dmw/audit/run.sh 2026-12-13 2026-12-10 /tmp/dmw-1213   (10 Dec audit: 2026-12-10 2026-12-09)
set -euo pipefail
ED=${1:?edition date}; M=${2:?market date}; OUT=${3:?out dir}; mkdir -p "$OUT/charts"
echo "1/6 append market date rows (never overwrites)"; python3 dmw/audit/append.py $M
echo "2/6 EN charts";  python3 dmw/audit/charts.py $M "$OUT/charts"
echo "3/6 AR charts";  python3 dmw/audit/charts.py $M "$OUT/charts" ar
echo "4/6 EN build";   python3 dmw/audit/build.py dmw/templates/dmw-en-template.html "$OUT" "$OUT/charts" $ED $M
echo "5/6 AR build";   python3 dmw/audit/build_ar.py "$OUT/index.html" "$OUT/index.html" "$OUT/charts" $ED $M
echo "6/6 tie-out";    python3 dmw/audit/check_slots.py "$OUT/index.html" $M
