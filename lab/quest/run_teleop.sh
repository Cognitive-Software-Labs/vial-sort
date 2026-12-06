#!/usr/bin/env bash
# ============================================================================
#  TELEOPERATE the SO-101 with a META QUEST (WebXR, no app on the headset).
#      bash lab/quest/run_teleop.sh
#
#  Prints a URL; open it in the Quest browser, press Enter, hold the GRIP to
#  drive and squeeze the TRIGGER for the gripper. Release the grip -> the arm
#  freezes. Ctrl-C here stops everything and drops torque.
#
#  Env overrides:
#    HAND=left            drive with the left controller (default: right)
#    USB=1                adb-reverse path: HTTP on localhost, no certificate
#    PORT=8443            bridge port
#    RESET=false          skip the startup slew to the reset pose
# ============================================================================
set -euo pipefail
LAB="$(cd "$(dirname "$0")/.." && pwd)"     # lab/: the code
cd "${LAB_DATA:-$HOME/lerobot}"             # the data folder: data/ and outputs/ resolve here, as before
source "$LAB"/rig/ws_devices.sh

PORT="${PORT:-8443}"
HAND="${HAND:-right}"

echo "devices:"
# Only the follower is needed (no leader arm in this mode), so check just that.
if [ -z "${FOLLOWER:-}" ] || [ ! -e "${FOLLOWER:-}" ]; then
  echo "  MISSING: FOLLOWER (arm not connected)"; echo "-> aborting"; exit 1
fi
printf "  %-10s %s\n" FOLLOWER "$FOLLOWER"
[ -f "$CALIB_FOLLOWER/so_follower.json" ] || { echo "  MISSING CALIBRATION: $CALIB_FOLLOWER/so_follower.json"; exit 1; }
echo

# The USB path keeps the bridge on loopback: nothing on the LAN can reach the arm.
TLS_ARGS=(--teleop.tls=true)
if [ "${USB:-0}" = "1" ]; then
  TLS_ARGS=(--teleop.tls=false --teleop.host=127.0.0.1)
  bash "$LAB"/quest/quest_adb.sh "$PORT" || { echo "-> adb reverse failed; unset USB to use Wi-Fi"; exit 1; }
fi

export PYTHONPATH="$LAB${PYTHONPATH:+:$PYTHONPATH}"   # the quest package is imported from lab/
exec "$LAB"/.venv/bin/python -m quest.teleoperate \
  --robot.type=so101_follower --robot.port="$FOLLOWER" --robot.id=so_follower \
  --robot.calibration_dir="$CALIB_FOLLOWER" \
  --teleop.hand_side="$HAND" \
  --teleop.port="$PORT" \
  "${TLS_ARGS[@]}" \
  --reset_to_origin="${RESET:-true}"
