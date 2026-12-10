#!/usr/bin/env bash
# One sweep for the 10 Dec 2026 audit edition (market date 9 Dec), EN and AR, from the repo only.
# Inputs: dmw/audit/data/2026-12-09/ (saved source reads), dmw/data/ (CSVs, companies), dmw/templates/,
# dmw/lessons/old-files/templates/ (AR pptx). Output: <out>/index.html (EN + AR) and the fill logs.
# Usage: bash dmw/audit/2026-12-10-run.sh <out dir>
set -euo pipefail
OUT=${1:?out dir}; M=2026-12-09; mkdir -p "$OUT/charts"
echo "1/6 append market date rows (never overwrites)"; python3 dmw/audit/2026-12-10-append-0909.py
echo "2/6 EN charts";  python3 dmw/audit/2026-12-10-charts.py $M "$OUT/charts"
echo "3/6 AR charts";  python3 dmw/audit/2026-12-10-charts.py $M "$OUT/charts" ar
echo "4/6 EN build";   python3 dmw/audit/2026-12-10-build.py dmw/templates/dmw-en-template.html "$OUT" "$OUT/charts"
echo "5/6 AR build";   python3 dmw/audit/2026-12-10-build-ar.py "$OUT/index.html" "$OUT/index.html" "$OUT/charts"
echo "6/6 tie-out";    python3 dmw/audit/check_slots.py "$OUT/index.html" $M
