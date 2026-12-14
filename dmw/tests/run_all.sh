#!/usr/bin/env bash
# All DMW tests, one pass/fail result. Usage: bash dmw/tests/run_all.sh [test dir]
# Nothing reaches GitHub, the real Desktop or ~/dmw-work (see run_fictional.sh).
set -uo pipefail
cd "$(git rev-parse --show-toplevel)"
T=${1:-/tmp/dmw-tests}; mkdir -p "$T"; fail=0
step() {   # name, command...
  local name=$1; shift
  if "$@" > "$T/$name.log" 2>&1; then echo "PASS $name"; else echo "FAIL $name (log: $T/$name.log)"; fail=1; fi
}
step keep_edits python3 dmw/tests/test_keep_edits.py
step ar_text python3 dmw/tests/test_ar_text.py
step names python3 dmw/lib/names.py
step reuters_clause python3 dmw/tests/test_reuters_clause.py
for s in noresults results morning sitedown inbox; do
  bash dmw/tests/run_fictional.sh "$s" "$T/e2e" > "$T/run-$s.log" 2>&1
  if grep -q '^exit 0$' "$T/run-$s.log" && ! grep -q 'Traceback' "$T/e2e/$s/run.out" \
     && ! grep -q 'run.sh failed' "$T/e2e/$s/run.out" \
     && grep -q '^  Run data ' "$T/run-$s.log" && grep -q '^  branch: main$' "$T/run-$s.log" \
     && grep -q '^  uncommitted: 0$' "$T/run-$s.log"; then echo "PASS run $s"   # build did not crash; run data on main; clone left clean
  else echo "FAIL run $s (log: $T/run-$s.log)"; fail=1; fi
done
# A Monday edition with no saved reads at all (every page failed, K6): the decks still go out, gaps TK, nothing crashes.
bash dmw/tests/run_fictional.sh noresults "$T/e2e-noread" 2026-12-14 > "$T/run-noread.log" 2>&1
if grep -q '^exit 0$' "$T/run-noread.log" && ! grep -q 'Traceback' "$T/e2e-noread/noresults/run.out" \
   && ! grep -q 'run.sh failed' "$T/e2e-noread/noresults/run.out" && grep -q 'EN - 20261214.pptx' "$T/run-noread.log" \
   && grep -q 'AR - 20261214.pptx' "$T/run-noread.log" && grep -q '^  uncommitted: 0$' "$T/run-noread.log"; then echo "PASS run noread (Monday, nothing read)"
else echo "FAIL run noread (log: $T/run-noread.log)"; fail=1; fi
[ $fail = 0 ] && echo "ALL PASS" || echo "FAILED"
exit $fail
