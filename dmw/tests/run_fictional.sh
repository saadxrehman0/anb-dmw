#!/usr/bin/env bash
# Fictional whole-run test (Saad, 11 Dec 2026: "all that needs to be tested, test using fictional scenario and data").
# Runs dmw/ops/dmw_run.py start to finish with a stand-in for `claude` (dmw/tests/fake_claude.py) in a throwaway clone
# whose origin is a local bare repo, with HOME in the test folder: nothing reaches GitHub, the real Desktop or ~/dmw-work.
# Usage: bash dmw/tests/run_fictional.sh <scenario> [test dir] [edition date, default 2026-12-13]
#   scenario: noresults | results (result found 10:00-10:15) | morning (result in the 8:30 check) | sitedown | inbox
set -uo pipefail
SCEN=${1:?scenario}; T=${2:-/tmp/dmw-e2e}/$SCEN; SRC=$(git rev-parse --show-toplevel)
ED=${3:-2026-12-13}
rm -rf "$T"; mkdir -p "$T/bin" "$T/home/Desktop"
git -C "$SRC" stash create >/dev/null 2>&1
git clone -q --bare "$SRC" "$T/origin.git"
git -C "$SRC" push -q -f "$T/origin.git" HEAD:refs/heads/main
git clone -q -b main "$T/origin.git" "$T/repo"
cp "$SRC/dmw/tests/fake_claude.py" "$T/bin/claude"; chmod +x "$T/bin/claude"
printf '#!/bin/sh\necho "osascript $*" >> "%s/osascript.log"\nexit 0\n' "$T" > "$T/bin/osascript"; chmod +x "$T/bin/osascript"
cd "$T/repo"
rm -rf "dmw/news/$ED"; git config user.email test@example.invalid; git config user.name test
if [ "$SCEN" = inbox ] || [ "$SCEN" = results ]; then          # Saad's change sent in the chat, saved by a thread to dmw-runs
  # made in a second clone, so the run's own clone stays on main with a clean tree
  git clone -q "$T/origin.git" "$T/inbox-clone" && ( cd "$T/inbox-clone" && git config user.email test@example.invalid && git config user.name test \
    && git checkout -q --orphan dmw-runs && git rm -rqf . && mkdir -p "runs/$ED/inbox" \
    && printf 'Slide 1 corporate item 2: say "24-month" not "24 months"\n' > "runs/$ED/inbox/changes.txt" \
    && git add "runs/$ED/inbox" && git commit -qm "inbox $ED" && git push -q origin dmw-runs )
fi
FS=$SCEN; FF=''; [ "$SCEN" = sitedown ] && FS=noresults && FF=sitedown; [ "$SCEN" = inbox ] && FS=noresults
export HOME="$T/home" PATH="$T/bin:$PATH" FAKE_SCEN=$FS FAKE_FAIL=$FF DMW_NOW="$ED 10:30"
python3 dmw/ops/dmw_run.py --edition $ED --no-wait > "$T/run.out" 2>&1; echo "exit $?" >> "$T/run.out"
echo "== $SCEN: steps and alerts"; grep -E "step |ALERT|results day|result found|decks made|inbox:|pushed|run done|exit" "$T/run.out"
echo "== Desktop"; ls "$HOME/Desktop"
echo "== main after the run"; git -C "$T/origin.git" log -1 --format='  %s' main; echo "  branch: $(git rev-parse --abbrev-ref HEAD)"
echo "  uncommitted: $(git status --porcelain | wc -l | tr -d ' ')"; git status --porcelain | sed 's/^/    /'
echo "== dmw-runs"; git -C "$T/origin.git" ls-tree -r --name-only dmw-runs 2>/dev/null | sed 's/^/  /'
echo "== news"; ls "dmw/news/$ED"; [ -f "dmw/news/$ED/results.csv" ] && cut -d, -f1-12 "dmw/news/$ED/results.csv"
[ -f "dmw/news/$ED/changes-done.txt" ] && cat "dmw/news/$ED/changes-done.txt"
