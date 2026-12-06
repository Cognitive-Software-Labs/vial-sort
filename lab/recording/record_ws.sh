#!/usr/bin/env bash
# ============================================================================
#  RECORD a dataset on the WORKSTATION (no Thor).
#
#      bash lab/recording/record_ws.sh "Move the vial from position 3 of the right rack to the bin."
#
#  Appends automatically if the dataset root already exists. Controls while
#  recording:  ->  save & next | <-  redo episode | ESC stop
#  HOME the arm before EVERY episode.
#
#  Env overrides: REPO_ID ROOT EPISODES EPISODE_TIME RESET_TIME DISPLAY_DATA
# ============================================================================
set -euo pipefail
LAB="$(cd "$(dirname "$0")/.." && pwd)"     # lab/: the code
cd "${LAB_DATA:-$HOME/lerobot}"             # the data folder: data/ and outputs/ resolve here, as before
source "$LAB"/rig/ws_devices.sh

TASK="${1:-}"
if [ -z "$TASK" ]; then
  echo 'usage: bash lab/recording/record_ws.sh "<single task label>"'; exit 1
fi

REPO_ID="${REPO_ID:-sari-abdan/vial-sort-ws}"
ROOT="${ROOT:-$PWD/data/vial-sort-ws}"
EPISODES="${EPISODES:-5}"
EPISODE_TIME="${EPISODE_TIME:-30}"
RESET_TIME="${RESET_TIME:-15}"
# Control loop AND dataset rate -- lerobot_record.py:240 raises if they differ,
# so this single value sets both. LeRobot's own default is 30; the v5 dataset
# is 30 throughout. FPS=30 bash lab/recording/record_ws.sh to match it.
FPS="${FPS:-30}"

echo "devices:"; ws_check_devices || { echo "-> aborting"; exit 1; }
echo
echo "  task     : \"$TASK\""
echo "  root     : $ROOT"
echo "  episodes : $EPISODES"
echo "  fps      : $FPS"

# run 1 creates, everything after appends -- never rm to append
RESUME_FLAG=""
if [ -e "$ROOT" ]; then
  HAVE=$("$LAB"/.venv/bin/python -c "import json,sys;print(json.load(open(sys.argv[1]+'/meta/info.json'))['total_episodes'])" "$ROOT" 2>/dev/null || echo "?")
  echo "  dataset exists with $HAVE episodes -> APPENDING"
  RESUME_FLAG="--resume=true"
else
  echo "  creating a NEW dataset"
fi
echo

# display_data=false was THE fix for "loop slower than target" with 4 streams on
# Thor -- the rerun viewer rendering live feeds was the CPU hog. This box is far
# bigger, so it defaults on; flip it off first if the loop warns.
exec "$LAB"/.venv/bin/lerobot-record \
  --robot.type=so101_follower --robot.port="$FOLLOWER" --robot.id=so_follower \
  --robot.calibration_dir="$CALIB_FOLLOWER" \
  --robot.cameras="$CAMS" \
  --teleop.type=so101_leader --teleop.port="$LEADER" --teleop.id=so_leader \
  --teleop.calibration_dir="$CALIB_LEADER" \
  --dataset.fps="$FPS" \
  --dataset.repo_id="$REPO_ID" \
  --dataset.root="$ROOT" \
  --dataset.num_episodes="$EPISODES" \
  --dataset.episode_time_s="$EPISODE_TIME" \
  --dataset.reset_time_s="$RESET_TIME" \
  --dataset.push_to_hub=False \
  --dataset.single_task="$TASK" \
  --dataset.streaming_encoding=false \
  --dataset.encoder_threads=2 \
  --dataset.num_image_writer_threads_per_camera=2 \
  --display_data="${DISPLAY_DATA:-true}" \
  $RESUME_FLAG
