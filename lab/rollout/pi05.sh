#!/usr/bin/env bash
# ============================================================================
#  RUN a trained pi0.5 checkpoint on the SO-101 -- checkpoint only, everything
#  else defaulted. Every take is recorded (all five cameras).
#
#      bash lab/rollout/pi05.sh 7000                   # step number of the default run
#      bash lab/rollout/pi05.sh outputs/.../007000/pretrained_model   # or a full path
#      bash lab/rollout/pi05.sh 7000 --task "Move the vial from position 1 of the left rack to the bin."
#      bash lab/rollout/pi05.sh --list                 # which checkpoints exist
#
#  Flags (all optional):
#      -t, --task "<text>"   instruction; default is a trained-grammar sentence
#      -d, --duration N      seconds per take (default 60)
#      -n, --n-action-steps N  actions executed per replan (default 15). The
#                            checkpoint says 50, i.e. 1.7 s of open-loop at 30 fps;
#                            v5 practice was 15, which replans ~3x more often and
#                            reacts sooner at the cost of more inference.
#          --rtc             real-time chunking: the next chunk is computed in a background
#                            thread while the arm keeps moving, so the loop holds 30 Hz instead
#                            of stalling ~0.3 s on every replan (sync mode measured ~24 Hz)
#          --no-record       do not save a recording
#          --no-upload       do not upload the recording to Hugging Face when the session ends.
#                            By default it goes up right after /stop (lab/publishing/upload_session.py), once
#                            the arm is home and the files are closed; never during the session
#          --no-viewer       no rerun window (frees the GPU the viewer renders on)
#          --no-home         skip driving the arm to the training home pose first. By default
#                            every launch puts it there (lab/rig/home_arm.py), so the pose the
#                            session records -- and /reset and shutdown return to -- is the one
#                            every training episode started from, even right after a crash
#          --list            list the checkpoints of the run and exit
#      RUN_DIR=...           a different training run
#      DRY_RUN=1             print the command instead of running it
#
#  CAMERAS. This checkpoint was trained on ALL FIVE and its config.json demands
#  all five by name -- top_down, left_top, left_bottom, right, wrist. Every one
#  must be plugged in and resolvable or the policy gets a missing key. The depth
#  entry 'rs' is excluded: it was never in the training data.
#  (FLUX is the opposite: two cameras, and its scene camera is RENAMED to
#  'scene'. That is why the two rollout scripts are not interchangeable.)
#
#  In the session the model loads ONCE and the arm does not move until you type:
#      /start            run one take (DURATION seconds)
#      /subtask <text>   change the instruction WITHOUT reloading the model
#      /reset            stop and drive the arm back to the training home pose
#      /stop             end the session (arm returns, then torque off)
#      /t R3 L1          set the task by slot codes -- builds the exact training sentence
#      /go R3 L1         the same, then /start
#      /note <text>      what happened on the last take (any line without '/' works too)
#  /subtask text is checked: the move is echoed as a code (L1 -> R6), the wording is
#  replaced by the training sentence, and an untrained move is flagged.
#
#  SESSION LOG. Everything a session does goes to outputs/pi05_rollouts/_sessions/<name>/
#  (lab/rollout/rollout_logged.py): session.json (checkpoint, sync/RTC, action steps, ...),
#  events.jsonl (every command, take, reset, failure and note), console.log,
#  lerobot.log (the logs the session keeps off the terminal), stderr.log, home_arm.log.
#  lab/evaluation/assess_rollouts.py reads them together with the recordings.
#  PLAIN=1 launches plain lerobot-rollout instead (no session log, no /t /go /note).
#
#  PROMPT GRAMMAR -- must match training or the policy has never seen it:
#      "Move the vial from position <s> of the <left|right> rack to slot <d>
#       of the <left|right> rack."      and  "... to the bin."
#      source slots 1,3,4,6   destination slots 1,3,6 or the bin
#      slots 2 and 5 appear in NO training prompt -- they are the held-out
#      generalisation probe, not a smoke test.
#  LEFT/RIGHT is from the FOLLOWER ARM (left rack = TOP rack in top_down), which
#  is NOT the side-camera convention the older v5 model used.
# ============================================================================
set -euo pipefail
LAB="$(cd "$(dirname "$0")/.." && pwd)"     # lab/: the code
cd "${LAB_DATA:-$HOME/lerobot}"             # the data folder: outputs/ and data/ resolve here, as before

RUN_DIR="${RUN_DIR:-outputs/pi05_full_vial-sort-ws220_canon_ft012000}"   # B, 4 Nov: contrastive 220, steps 500-4000
# the previous runs:  RUN_DIR=outputs/pi05_full_vial-sort-ws100_canon_base12k  (step 012000 and below)
TASK="Move the vial from position 3 of the right rack to slot 6 of the left rack."
DURATION=60
N_ACTION_STEPS=15
RECORD=1
UPLOAD=1
RTC=0
VIEWER=true
HOME_ARM=1
CKPT_ARG=""

while [ $# -gt 0 ]; do
  case "$1" in
    -t|--task)            TASK="${2:?--task needs text}"; shift 2 ;;
    -d|--duration)        DURATION="${2:?}"; shift 2 ;;
    -n|--n-action-steps)  N_ACTION_STEPS="${2:?}"; shift 2 ;;
    --rtc)                RTC=1; shift ;;
    --no-record)          RECORD=0; shift ;;
    --no-upload)          UPLOAD=0; shift ;;
    --no-viewer)          VIEWER=false; shift ;;
    --no-home)            HOME_ARM=0; shift ;;
    --list)
      echo "checkpoints in $RUN_DIR:"
      ls "$RUN_DIR/checkpoints" 2>/dev/null | sed 's/^/  /' || echo "  (none -- is RUN_DIR right?)"
      exit 0 ;;
    -*) echo "unknown flag: $1"; exit 1 ;;
    *)  CKPT_ARG="$1"; shift ;;
  esac
done

[ -n "$CKPT_ARG" ] || { echo "usage: bash lab/rollout/pi05.sh <step|path> [flags]   (--list to see steps)"; exit 1; }
# over ssh there is no screen: the rerun window fails to open and its data is never flushed
[ -z "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ] && VIEWER=false

# a bare number is a step of RUN_DIR; anything else is a path
if [[ "$CKPT_ARG" =~ ^[0-9]+$ ]]; then
  POLICY_PATH="$RUN_DIR/checkpoints/$(printf '%06d' "$CKPT_ARG")/pretrained_model"
else
  POLICY_PATH="$CKPT_ARG"
fi
[ -f "$POLICY_PATH/config.json" ] || {
  echo "no checkpoint at $POLICY_PATH"
  echo "available:"; ls "$RUN_DIR/checkpoints" 2>/dev/null | sed 's/^/  /'
  exit 1; }

# ── the policy's own config decides which cameras must be live ──────────────
read -r WANT_CAMS < <("$LAB"/.venv/bin/python -c "
import json,sys
c=json.load(open(sys.argv[1]+'/config.json'))
print(','.join(k.replace('observation.images.','') for k in c['input_features'] if k.startswith('observation.images.')))
" "$POLICY_PATH")
[ -n "$WANT_CAMS" ] || { echo "could not read camera keys from $POLICY_PATH/config.json"; exit 1; }

# ── devices: ws_devices.sh returns non-zero when an arm is missing, and under
#    'set -e' that would kill this script silently, so run it unguarded ──────
export ONLY_CAMS="$WANT_CAMS"
set +e
source "$LAB"/rig/ws_devices.sh
set -e
if [ -z "${FOLLOWER:-}" ] || [ ! -e "${FOLLOWER:-}" ]; then
  echo "follower arm not found -- plug in the SO-101 USB cables and check with:"
  echo "    bash -c 'source lab/rig/ws_devices.sh; ws_check_devices'"
  exit 1
fi
if [ -z "${CAMS:-}" ]; then
  echo "cameras not resolved -- check with: lab/.venv/bin/python lab/rig/ws_cams.py resolve"; exit 1
fi
GOT=$("$LAB"/.venv/bin/python -c "import json,sys;print(','.join(json.loads(sys.argv[1]).keys()))" "$CAMS" 2>/dev/null || echo "?")
for c in ${WANT_CAMS//,/ }; do
  case ",$GOT," in *",$c,"*) ;; *) echo "camera '$c' is required by the checkpoint but not resolved (got: $GOT)"; exit 1 ;; esac
done

LAUNCH=("$LAB"/.venv/bin/python "$LAB"/rollout/rollout_logged.py)
[ -n "${PLAIN:-}" ] && LAUNCH=("$LAB"/.venv/bin/lerobot-rollout)
CMD=("${LAUNCH[@]}"
  --robot.type=so101_follower --robot.port="$FOLLOWER" --robot.id=so_follower
  --robot.calibration_dir="$CALIB_FOLLOWER"
  --robot.cameras="$CAMS"
  --policy.path="$POLICY_PATH"
  --policy.device=cuda
  --policy.n_action_steps="$N_ACTION_STEPS"
  --task="$TASK"
  --fps=30
  --duration="$DURATION"
  --interactive=true
  --display_data="$VIEWER")
[ "$RTC" = 1 ] && CMD+=(--inference.type=rtc)

REC_DIR=""
if [ "$RECORD" = 1 ]; then
  TAG="$(basename "$(dirname "$POLICY_PATH")")"
  REC_DIR="outputs/pi05_rollouts/${TAG:-ckpt}_$(date +%Y%m%d_%H%M%S)"
  # No Hub uploads during a session. push_to_hub=false only skips the final push: sentry also pushes in the
  # background every upload_every_n_episodes, and a save waits for that push, so the arm holds position for
  # minutes once the recording is big (24 Nov: ~1.1 GB at take 25). Upload after the session instead.
  CMD+=(--strategy.type=sentry
    --strategy.upload_every_n_episodes=100000
    --dataset.repo_id="sari-abdan/rollout_pi05_${TAG}"
    --dataset.root="$REC_DIR"
    --dataset.single_task="$TASK"
    --dataset.fps=30
    --dataset.push_to_hub=false
    --dataset.num_image_writer_threads_per_camera=2)
fi
SESSION_DIR="outputs/pi05_rollouts/_sessions/$(basename "${REC_DIR:-norec_$(basename "$(dirname "$POLICY_PATH")")_$(date +%Y%m%d_%H%M%S)}")"

echo "=== pi0.5 rollout ==="
echo "  checkpoint : $POLICY_PATH"
echo "  task       : \"$TASK\""
echo "  cameras    : $WANT_CAMS   (all required by the checkpoint)"
if [ "$RTC" = 1 ]; then
  echo "  inference  : RTC (background thread, guided chunk blending)"
else
  echo "  chunking   : $N_ACTION_STEPS actions per replan (checkpoint default 50), sync -- loop stalls on each replan"
fi
echo "  duration   : ${DURATION}s per take"
echo "  recording  : ${REC_DIR:-off}"
echo "  session log: $SESSION_DIR"
echo "  viewer     : $VIEWER"
echo "====================="
echo "  /start  run a take   |   /subtask <text>  change the instruction (no reload)"
echo "  /reset  back to the training home pose   |   /stop  end the session"
echo "  /t R3 L1  set the task by codes   |   /go R3 L1  set it and start   |   /note <text>  what happened"
echo "  TRAINED slots: source 1,3,4,6 -> dest 1,3,6 or the bin.  2 and 5 are held out."
echo

if [ -n "${DRY_RUN:-}" ]; then
  echo "DRY_RUN -- would run:"; printf '  %q \\\n' "${CMD[@]}"; exit 0
fi
# the session records the arm's pose at connect as "home" for /reset and shutdown, so
# put the arm at the TRAINING home pose first -- after a crash it is wherever it stopped
mkdir -p "$SESSION_DIR"
if [ "$HOME_ARM" = 1 ]; then
  PYTHONUNBUFFERED=1 "$LAB"/.venv/bin/python "$LAB"/rig/home_arm.py --port "$FOLLOWER" --calibration-dir "$CALIB_FOLLOWER" 2>&1 \
    | tee "$SESSION_DIR/home_arm.log" \
    || { echo "arm is not at the training home pose -- not starting (--no-home skips this check)"; exit 1; }
fi
export ROLLOUT_SESSION_DIR="$SESSION_DIR" ROLLOUT_LAUNCHER="lab/rollout/pi05.sh"
# MJPEG webcams pad each frame with a few junk bytes, and libjpeg (inside OpenCV)
# then prints "Corrupt JPEG data: N extraneous bytes before marker 0xd9" for EVERY
# frame. The image is complete; drop the line so real errors stay visible.
# Not exec: the recording is uploaded after the session has ended (arm home, files closed). One Ctrl-C ends the
# session cleanly too (LeRobot handles the first one), and the upload still follows.
STATUS=0
"${CMD[@]}" 2> >(grep --line-buffered -v '^Corrupt JPEG data' | tee -a "$SESSION_DIR/stderr.log" >&2) || STATUS=$?
if [ "$RECORD" = 1 ] && [ "$UPLOAD" = 1 ] && [ -f "$REC_DIR/meta/info.json" ]; then
  echo
  echo "=== Session over: the arm is done and the recording is on disk. Uploading it to Hugging Face... ==="
  echo "    (stopping this upload loses nothing; it can be re-run any time)"
  if ! "$LAB"/.venv/bin/python "$LAB"/publishing/upload_session.py "$REC_DIR"; then
    echo "Upload did not finish. The recording is safe on disk. To upload it later, from the vial-sort folder:"
    echo "    lab/.venv/bin/python lab/publishing/upload_session.py $REC_DIR"
  fi
fi
exit "$STATUS"
