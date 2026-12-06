#!/usr/bin/env bash
# ============================================================================
#  RUN a fine-tuned Isaac 0.5 checkpoint on the SO-101 -- the same session as lab/rollout/pi05.sh.
#  Usually picked from the menu:  bash rollout.sh   (Isaac runs are listed with pi0.5 and FLUX).
#
#      bash lab/rollout/isaac.sh 21000                   # step number of the default run
#      bash lab/rollout/isaac.sh outputs/.../021000/pretrained_model   # or a full path
#      bash lab/rollout/isaac.sh 21000 --task "Move the vial from position 1 of the left rack to the bin."
#      bash lab/rollout/isaac.sh --list                  # which checkpoints exist
#
#  HOW IT RUNS. Isaac only runs in its own venv (~/isaac/lerobot/.venv: Perceptron's LeRobot fork, torch 2.10,
#  transformers 5.5); the arm, cameras and session run in ours. The session uses a stand-in policy
#  (lab/rollout/isaac/isaac_remote) that starts lab/rollout/isaac/isaac_server.py in the Isaac venv and asks it for a chunk
#  whenever the last one is used up. Each chunk is predicted exactly as tools/isaac/offline_check.py does it
#  (25 Nov: identical to the offline check on all 76 held-out moments): wrist -> Isaac's `top` slot, top_down ->
#  `side`, joints converted to Isaac's old convention and back, Isaac's clock = frames since /start / 30.
#  Loading takes ~1 min and 67 GiB of the GPU, so nothing may train meanwhile (checked below).
#
#  Flags (all optional):
#      -t, --task "<text>"   instruction; default is a trained-grammar sentence
#      -d, --duration N      seconds per take (default 60)
#      -n, --n-action-steps N  actions executed per chunk (default 30 = 1 s). Isaac predicts 60 (2 s); its
#                            checkpoint would play all 60. Every new chunk holds the arm ~0.5 s (sync only:
#                            Isaac has no RTC), so 30 replans once a second -- the horizon the offline check scored.
#          --no-record       do not save a recording
#          --no-upload       do not upload the recording to Hugging Face when the session ends (same as pi0.5:
#                            lab/publishing/upload_session.py, public, after /stop -- never during the session)
#          --no-viewer       no rerun window
#          --no-home         skip driving the arm to the training home pose first (lab/rig/home_arm.py)
#          --list            list the checkpoints of the run and exit
#      RUN_DIR=...           a different training run
#      DRY_RUN=1             print the command instead of running it
#
#  CAMERAS: the two it was trained on, wrist and top_down (from the fine-tune's rename_map); both are recorded.
#
#  In the session the model loads ONCE and the arm does not move until you type:
#      /start  /subtask <text>  /reset  /stop  /t R3 L1  /go R3 L1  /note <text>   -- as for pi0.5
#
#  SESSION LOG: outputs/isaac_rollouts/_sessions/<name>/ (lab/rollout/rollout_logged.py) plus isaac_server.log (every
#  chunk: time in the take, ms) and policy/ (the stand-in's config). lab/evaluation/assess_rollouts.py reads them.
#
#  PROMPT GRAMMAR -- as for pi0.5 (the same demonstrations, minus 8 held-out episodes):
#      "Move the vial from position <s> of the <left|right> rack to slot <d> of the <left|right> rack."
#      "... to the bin."   source slots 1,3,4,6; destination slots 1,3,6 or the bin; 2 and 5 are held out.
#  LEFT/RIGHT is from the FOLLOWER ARM (left rack = TOP rack in top_down).
# ============================================================================
set -euo pipefail
LAB="$(cd "$(dirname "$0")/.." && pwd)"     # lab/: the code
cd "${LAB_DATA:-$HOME/lerobot}"             # the data folder: outputs/ and data/ resolve here, as before

RUN_DIR="${RUN_DIR:-outputs/isaac_expert_ws212_b12_21000}"   # 25 Nov: expert-only, 21000 steps, offline 2.79 deg
TASK="Move the vial from position 3 of the right rack to slot 6 of the left rack."
DURATION=60
N_ACTION_STEPS=30
RECORD=1
UPLOAD=1
VIEWER=true
HOME_ARM=1
CKPT_ARG=""

while [ $# -gt 0 ]; do
  case "$1" in
    -t|--task)            TASK="${2:?--task needs text}"; shift 2 ;;
    -d|--duration)        DURATION="${2:?}"; shift 2 ;;
    -n|--n-action-steps)  N_ACTION_STEPS="${2:?}"; shift 2 ;;
    --rtc)                echo "Isaac has no RTC (perceptron_isaac supports sync inference only)"; exit 1 ;;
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

[ -n "$CKPT_ARG" ] || { echo "usage: bash lab/rollout/isaac.sh <step|path> [flags]   (--list to see steps)"; exit 1; }
[ -z "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ] && VIEWER=false
if [[ "$CKPT_ARG" =~ ^[0-9]+$ ]]; then
  POLICY_PATH="$RUN_DIR/checkpoints/$(printf '%06d' "$CKPT_ARG")/pretrained_model"
else
  POLICY_PATH="${CKPT_ARG%/}"
fi
[ -f "$POLICY_PATH/config.json" ] || {
  echo "no checkpoint at $POLICY_PATH"
  echo "available:"; ls "$RUN_DIR/checkpoints" 2>/dev/null | sed 's/^/  /'
  exit 1; }
[ -d "$POLICY_PATH/hf_model" ] && ls "$POLICY_PATH"/hf_model/model-*.safetensors >/dev/null 2>&1 || {
  echo "$POLICY_PATH has no model weights -- if only the trained part is left (Hugging Face), rebuild it:"
  echo "    ~/isaac/lerobot/.venv/bin/python tools/isaac/expert_export.py rebuild <export> \\"
  echo "        --base ~/isaac/ckpt/Isaac-0.5-SO100_101/recorded_policy --out <run>/checkpoints/<step>"
  exit 1; }
STEP_DIR="$(basename "$(dirname "$POLICY_PATH")")"                       # 021000
RUN_NAME="$(basename "$(dirname "$(dirname "$(dirname "$POLICY_PATH")")")")"

# ── the GPU: Isaac needs ~67 GiB, so nothing else may be training ──────────
FREE_MIB=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits 2>/dev/null | head -1 | tr -d ' ')
if [ -z "${DRY_RUN:-}" ] && [ "${FREE_MIB:-0}" -lt 70000 ]; then
  echo "the GPU has ${FREE_MIB:-?} MiB free; Isaac needs ~68,000 -- is something training? (nvidia-smi)"
  echo "  rollouts and training must not overlap: stop the training at a checkpoint first"
  exit 1
fi

WANT_CAMS="$("$LAB"/.venv/bin/python "$LAB"/rollout/isaac/isaac_remote/proxy.py "$POLICY_PATH" --cams)"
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

STAMP="$(date +%Y%m%d_%H%M%S)"
REC_DIR=""
[ "$RECORD" = 1 ] && REC_DIR="outputs/isaac_rollouts/${STEP_DIR}_${STAMP}"
SESSION_DIR="outputs/isaac_rollouts/_sessions/$(basename "${REC_DIR:-norec_${STEP_DIR}_${STAMP}}")"
PROXY="$SESSION_DIR/policy/$RUN_NAME/$STEP_DIR"     # the stand-in's config; the path names run and step

CMD=("$LAB"/.venv/bin/python "$LAB"/rollout/isaac/rollout_isaac.py
  --robot.type=so101_follower --robot.port="$FOLLOWER" --robot.id=so_follower
  --robot.calibration_dir="$CALIB_FOLLOWER"
  --robot.cameras="$CAMS"
  --policy.path="$PROXY"
  --policy.device=cpu
  --policy.n_action_steps="$N_ACTION_STEPS"
  --task="$TASK"
  --fps=30
  --duration="$DURATION"
  --interactive=true
  --display_data="$VIEWER")
if [ "$RECORD" = 1 ]; then
  # no Hub uploads during a session (see lab/rollout/pi05.sh): upload after /stop instead
  CMD+=(--strategy.type=sentry
    --strategy.upload_every_n_episodes=100000
    --dataset.repo_id="sari-abdan/rollout_isaac_${STEP_DIR}"
    --dataset.root="$REC_DIR"
    --dataset.single_task="$TASK"
    --dataset.fps=30
    --dataset.push_to_hub=false
    --dataset.num_image_writer_threads_per_camera=2)
fi

echo "=== Isaac 0.5 rollout ==="
echo "  checkpoint : $POLICY_PATH"
echo "  task       : \"$TASK\""
echo "  cameras    : $WANT_CAMS   (wrist -> Isaac's top slot, top_down -> side)"
echo "  chunking   : $N_ACTION_STEPS of 60 actions per chunk, sync -- the arm holds ~0.5 s for each new chunk"
echo "  duration   : ${DURATION}s per take"
echo "  recording  : ${REC_DIR:-off}"
echo "  session log: $SESSION_DIR   (+ isaac_server.log)"
echo "  viewer     : $VIEWER"
echo "========================="
echo "  /start  run a take   |   /subtask <text>  change the instruction (no reload)"
echo "  /reset  back to the training home pose   |   /stop  end the session"
echo "  /t R3 L1  set the task by codes   |   /go R3 L1  set it and start   |   /note <text>  what happened"
echo "  TRAINED slots: source 1,3,4,6 -> dest 1,3,6 or the bin.  2 and 5 are held out."
echo

if [ -n "${DRY_RUN:-}" ]; then
  echo "DRY_RUN -- would write the stand-in config to $PROXY and run:"; printf '  %q \\\n' "${CMD[@]}"; exit 0
fi
mkdir -p "$SESSION_DIR"
"$LAB"/.venv/bin/python "$LAB"/rollout/isaac/isaac_remote/proxy.py "$POLICY_PATH" "$PROXY" --n-action-steps "$N_ACTION_STEPS" >/dev/null
if [ "$HOME_ARM" = 1 ]; then
  PYTHONUNBUFFERED=1 "$LAB"/.venv/bin/python "$LAB"/rig/home_arm.py --port "$FOLLOWER" --calibration-dir "$CALIB_FOLLOWER" 2>&1 \
    | tee "$SESSION_DIR/home_arm.log" \
    || { echo "arm is not at the training home pose -- not starting (--no-home skips this check)"; exit 1; }
fi
export ROLLOUT_SESSION_DIR="$SESSION_DIR" ROLLOUT_LAUNCHER="lab/rollout/isaac.sh"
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
