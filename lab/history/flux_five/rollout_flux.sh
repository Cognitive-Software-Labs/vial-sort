#!/usr/bin/env bash
# ============================================================================
#  RUN a FLUX 3 Action policy on the physical SO-101 (workstation).
#
#      bash ee/rollout_flux.sh <POLICY_PATH> "<task -- same string as recording>"
#      bash ee/rollout_flux.sh outputs/flux3_lora_vial-flux5_left/checkpoints/last/pretrained_model \
#           "Move the vial from position 3 of the right rack to the bin."
#
#  Only the two cameras the policy uses are opened: SCENE_CAM (default left,
#  must match what the policy was trained with) renamed to 'scene', plus wrist.
#    SCENE_CAM=right bash ee/rollout_flux.sh outputs/flux3_lora_vial-flux5_right/... "..."
#
#  Interactive by default: the model loads once and the arm does NOT move until
#  you type  /start . Then:
#    /reset  stop, drive the arm back to where it started, wait
#    /start  run again (DURATION seconds per take)
#    /stop   end the session (arm returns to its start pose, then torque off)
#  INTERACTIVE=false runs one take of DURATION seconds straight away.
#
#  Env overrides: SCENE_CAM DURATION (s, default 60) INTERACTIVE DISPLAY_DATA
# ============================================================================
set -euo pipefail
cd "$(dirname "$0")/.."

POLICY_PATH="${1:-}"
TASK="${2:-}"
if [ -z "$POLICY_PATH" ] || [ -z "$TASK" ]; then
  echo 'usage: bash ee/rollout_flux.sh <policy_path_or_repo_id> "<task>"'; exit 1
fi
SCENE_CAM="${SCENE_CAM:-left_top}"

export ONLY_CAMS="$SCENE_CAM,wrist"
source ee/ws_devices.sh

RENAME="{}"
[ "$SCENE_CAM" != "scene" ] && RENAME="{\"observation.images.$SCENE_CAM\": \"observation.images.scene\"}"

echo "devices:"; ws_check_devices || { echo "-> aborting"; exit 1; }
echo
echo "  policy   : $POLICY_PATH"
echo "  task     : \"$TASK\""
echo "  cameras  : $SCENE_CAM -> scene, wrist -> wrist"
echo "  duration : ${DURATION:-60}s per take"
echo

exec .venv/bin/lerobot-rollout \
  --robot.type=so101_follower --robot.port="$FOLLOWER" --robot.id=so_follower \
  --robot.calibration_dir="$CALIB_FOLLOWER" \
  --robot.cameras="$CAMS" \
  --policy.path="$POLICY_PATH" \
  --policy.device=cuda \
  --rename_map="$RENAME" \
  --task="$TASK" \
  --fps=30 \
  --duration="${DURATION:-60}" \
  --interactive="${INTERACTIVE:-true}" \
  --display_data="${DISPLAY_DATA:-true}"
