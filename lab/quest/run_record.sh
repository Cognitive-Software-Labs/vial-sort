#!/usr/bin/env bash
# ============================================================================
#  RECORD a dataset driving the SO-101 with a META QUEST.
#
#      bash lab/quest/run_record.sh "Move the vial from the right rack to the bin."
#
#  Records JOINT-space actions (degrees) with the same schema as the leader-arm
#  recordings, so these episodes can be appended to an existing dataset.
#  Appends automatically if the dataset root already exists.
#
#  While recording:  n = save & next | r = redo episode | q = stop
#
#  Env overrides: REPO_ID ROOT EPISODES EPISODE_TIME RESET_TIME FPS HAND USB PORT
# ============================================================================
set -euo pipefail
LAB="$(cd "$(dirname "$0")/.." && pwd)"     # lab/: the code
cd "${LAB_DATA:-$HOME/lerobot}"             # the data folder: data/ and outputs/ resolve here, as before
source "$LAB"/rig/ws_devices.sh

TASK="${1:-}"
if [ -z "$TASK" ]; then
  echo 'usage: bash lab/quest/run_record.sh "<single task label>"'; exit 1
fi

REPO_ID="${REPO_ID:-sari-abdan/vial-sort-quest}"
ROOT="${ROOT:-$PWD/data/vial-sort-quest}"
EPISODES="${EPISODES:-5}"
EPISODE_TIME="${EPISODE_TIME:-30}"
RESET_TIME="${RESET_TIME:-15}"
# One value sets both the control loop and the dataset rate (lerobot_record raises if they
# differ). 30 everywhere matches the v5 datasets.
FPS="${FPS:-30}"
PORT="${PORT:-8443}"
HAND="${HAND:-right}"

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

TLS_ARGS=(--teleop.tls=true)
if [ "${USB:-0}" = "1" ]; then
  TLS_ARGS=(--teleop.tls=false --teleop.host=127.0.0.1)
  bash "$LAB"/quest/quest_adb.sh "$PORT" || { echo "-> adb reverse failed; unset USB to use Wi-Fi"; exit 1; }
fi

export PYTHONPATH="$LAB${PYTHONPATH:+:$PYTHONPATH}"   # the quest package is imported from lab/
exec "$LAB"/.venv/bin/python -m quest.record \
  --robot.type=so101_follower --robot.port="$FOLLOWER" --robot.id=so_follower \
  --robot.calibration_dir="$CALIB_FOLLOWER" \
  --robot.cameras="$CAMS" \
  --teleop.hand_side="$HAND" \
  --teleop.port="$PORT" \
  "${TLS_ARGS[@]}" \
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
  $RESUME_FLAG
