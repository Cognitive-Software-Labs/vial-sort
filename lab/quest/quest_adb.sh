#!/usr/bin/env bash
# ============================================================================
#  USB path: let the headset reach this workstation at http://localhost:PORT
#
#      bash lab/quest/quest_adb.sh [port]        # default 8443
#
#  Why: WebXR only runs in a secure context. Over Wi-Fi that means HTTPS with a
#  self-signed certificate the operator must accept. `adb reverse` avoids the
#  certificate entirely -- a port on the HEADSET is forwarded back here, and
#  http://localhost IS a secure context by definition. It also keeps the bridge
#  on loopback, so nothing on the LAN can move the arm.
#
#  Needs: the headset plugged in by USB, Developer Mode on (Meta Horizon app ->
#  headset -> Developer Mode), and the "Allow USB debugging" prompt accepted
#  IN the headset the first time.
# ============================================================================
set -euo pipefail
PORT="${1:-8443}"

command -v adb >/dev/null || { echo "adb not found -- install android-tools-adb"; exit 1; }

DEVICES="$(adb devices | awk 'NR>1 && $2=="device" {print $1}')"
if [ -z "$DEVICES" ]; then
  echo "No authorized device. Checklist:"
  echo "  1. headset plugged in by USB (a data cable, not charge-only)"
  echo "  2. Developer Mode on for this headset in the Meta Horizon phone app"
  echo "  3. put the headset ON -- accept 'Allow USB debugging' when it appears"
  echo
  adb devices
  exit 1
fi
N="$(echo "$DEVICES" | wc -l)"
if [ "$N" -gt 1 ]; then
  echo "More than one device attached; unplug the others:"; adb devices; exit 1
fi

# Replace any stale mapping from an earlier run (adb keeps them until the device unplugs).
adb reverse --remove "tcp:$PORT" >/dev/null 2>&1 || true
adb reverse "tcp:$PORT" "tcp:$PORT"
echo "adb reverse ready on $DEVICES -- in the headset open:  http://localhost:$PORT"
