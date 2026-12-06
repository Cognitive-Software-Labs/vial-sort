#!/usr/bin/env bash
# ============================================================================
#  TELEOPERATE on the WORKSTATION (no Thor) — leader drives follower, 3 live
#  camera feeds in the rerun viewer.
#      bash lab/rig/teleop_ws.sh
#  Override anything:  DISPLAY_DATA=false bash lab/rig/teleop_ws.sh
# ============================================================================
set -euo pipefail
cd "$(dirname "$0")/.."
source rig/ws_devices.sh

echo "devices:"; ws_check_devices || { echo "-> aborting"; exit 1; }
echo

exec .venv/bin/lerobot-teleoperate \
  --robot.type=so101_follower --robot.port="$FOLLOWER" --robot.id=so_follower \
  --robot.calibration_dir="$CALIB_FOLLOWER" \
  --robot.cameras="$CAMS" \
  --teleop.type=so101_leader --teleop.port="$LEADER" --teleop.id=so_leader \
  --teleop.calibration_dir="$CALIB_LEADER" \
  --display_data="${DISPLAY_DATA:-true}"
