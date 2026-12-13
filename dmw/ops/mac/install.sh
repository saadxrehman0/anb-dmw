#!/bin/zsh
# One-time Mac setup for the 7:15 run (TREE A2b). Safe to re-run.
# Usage: zsh dmw/ops/mac/install.sh            (then run the printed sudo line once, Saad types his password)
set -e
REPO=$HOME/anb-capital
[ -d $REPO/.git ] || git clone https://github.com/saadxrehman0/anb-capital $REPO
cd $REPO && git pull -q --ff-only origin main
P=$HOME/Library/LaunchAgents/com.anbcapital.dmw-run.plist
mkdir -p $HOME/dmw-work; sed "s#__HOME__#$HOME#g" dmw/ops/mac/com.anbcapital.dmw-run.plist > $P
launchctl bootout gui/$(id -u) $P 2>/dev/null || true
launchctl bootstrap gui/$(id -u) $P
echo "7:15 start installed: $(launchctl list | grep dmw-run)"
WD=$HOME/Library/LaunchAgents/com.anbcapital.dmw-watchdog.plist   # A2b fixed action 4: heartbeat watchdog, every 5 min
sed "s#__HOME__#$HOME#g" dmw/ops/mac/com.anbcapital.dmw-watchdog.plist > $WD
launchctl bootout gui/$(id -u) $WD 2>/dev/null || true
launchctl bootstrap gui/$(id -u) $WD
echo "watchdog installed: $(launchctl list | grep dmw-watchdog)"
OLD=$HOME/Library/LaunchAgents/com.dmwrun.edition.plist
if [ -f $OLD ]; then   # Saad, 10 Dec 2026 11:21 PM PKT: delete the old dmw-run 8:55 job
  launchctl bootout gui/$(id -u) $OLD 2>/dev/null || true; rm -f $OLD; echo "old dmw-run 8:55 job deleted"
fi
echo "Wake at 7:00 Sun-Thu needs admin once. Run:"
echo "  sudo pmset repeat wakeorpoweron UMTWR 07:00:00"
