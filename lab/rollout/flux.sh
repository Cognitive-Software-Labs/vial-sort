#!/usr/bin/env bash
# ============================================================================
#  RUN a trained FLUX 3 Action checkpoint on the SO-101 -- checkpoint only,
#  everything else defaulted. Every take is recorded (scene + wrist).
#
#      bash lab/rollout/flux.sh 10000                  # step number of the default run
#      bash lab/rollout/flux.sh 7000 --ema             # the EMA (smoothed) weights
#      bash lab/rollout/flux.sh outputs/.../007000/pretrained_model      # or a full path
#      bash lab/rollout/flux.sh 30000 --task "Move the vial from position 1 of the left rack to the bin."
#      bash lab/rollout/flux.sh --list                 # which checkpoints exist
#
#  Flags (all optional):
#      -t, --task "<text>"   instruction; default is a trained-grammar sentence
#      -d, --duration N      seconds per take (default 60)
#          --ema             use pretrained_model_ema instead of pretrained_model
#          --scene-cam NAME  cameras.json camera used as FLUX's 'scene' (default top_down)
#          --no-record       do not save a recording
#          --no-viewer       no rerun window (frees the GPU the viewer renders on)
#          --no-home         skip driving the arm to the training home pose first. By default
#                            every launch puts it there (lab/rig/home_arm.py), so the pose the
#                            session records -- and /reset and shutdown return to -- is the one
#                            every training episode started from, even right after a crash
#          --fast            torch.compile the encoders + inference model: the FIRST
#                            inference is much slower (it compiles), the rest should be
#                            faster. Compare the cadence summary with and without.
#
#  SPEED. Each replan runs  num_inference_steps x (2 if guidance else 1)  passes of
#  the model. The checkpoint ships 4 steps + guidance 3 = 8 passes, measured here at
#  ~1.3 s, which freezes the arm for over a second every 32 actions. Guidance 1 takes
#  the single-pass path in modeling_flux3.py (_sample: "guidance 1.0 on every stream:
#  a single conditional pass"). BFL's own figures for this model: 4 steps+guidance
#  246 ms, 4 steps no guidance 136 ms, 1 step no guidance 41 ms.
#          --guidance N      1 = off (halves the work, weaker instruction-following)
#          --steps N         denoising steps (checkpoint default 4)
#          --turbo           = --steps 1 --guidance 1, the fastest and lowest quality
#          --list            list the checkpoints of the run and exit
#      RUN_DIR=...           a different training run (default outputs/flux3_lora_vial-sort-ws100_top_down;
#                            the old single-task model is outputs/flux3_lora_vial-flux25_left)
#      DRY_RUN=1             print the command instead of running it
#
#  In the session the model loads ONCE and the arm does not move until you type:
#      /start            run one take (DURATION seconds)
#      /subtask <text>   change the instruction WITHOUT reloading the model
#      /reset            stop and drive the arm back to the training home pose
#      /stop             end the session (arm returns, then torque off)
#      /t R3 L1          set the task by slot codes -- uses the checkpoint's training sentence
#      /go R3 L1         the same, then /start
#      /note <text>      what happened on the last take (any line without '/' works too)
#  /subtask text is checked: the move is echoed as a code (L1 -> R6), the wording is
#  replaced by a training sentence for that move, and an untrained move is flagged.
#
#  SESSION LOG. Everything a session does goes to outputs/flux_rollouts/_sessions/<name>/
#  (lab/rollout/rollout_logged.py): session.json, events.jsonl (every command, take, reset,
#  failure and note), console.log, lerobot.log, stderr.log, home_arm.log.
#  PLAIN=1 launches plain lerobot-rollout instead (no session log, no /t /go /note).
#
#  Recordings go to  outputs/flux_rollouts/<checkpoint>_<date>/  as a LeRobot
#  dataset holding only the two cameras the policy uses (under their cameras.json
#  names, e.g. videos/observation.images.left/ and .../wrist/), with the joint
#  states and the actions the policy sent. One episode per take.
#  View one with:
#      lab/.venv/bin/lerobot-dataset-viz --repo-id flux-rollout/<name> --root <that dir> --episode-index 0
#  Or play the raw mp4s straight out of videos/.
# ============================================================================
set -euo pipefail
LAB="$(cd "$(dirname "$0")/.." && pwd)"     # lab/: the code
cd "${LAB_DATA:-$HOME/lerobot}"             # the data folder: outputs/ and data/ resolve here, as before

# Same NATTEN/CUDA mismatch as tools/flux/train.sh (see the comment there): the wheel
# is built for CUDA 13, torch is cu128, so libnatten fails to import SILENTLY, natten
# falls back to flex and the video VAE OOMs. Put the installed cu13 runtime on the path.
CU13_LIB="$LAB/.venv/lib/python3.12/site-packages/nvidia/cu13/lib"
[ -d "$CU13_LIB" ] && export LD_LIBRARY_PATH="$CU13_LIB${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"

RUN_DIR="${RUN_DIR:-outputs/flux3_lora_vial-sort-ws100_top_down}"
SCENE_CAM="${SCENE_CAM:-top_down}"
DURATION="${DURATION:-60}"
WEIGHTS="pretrained_model"
# /reset restores the LAUNCH task, so this default comes back after every /reset
TASK="Move the vial from position 3 of the right rack to slot 6 of the left rack."
RECORD=1
VIEWER=true
HOME_ARM=1
COMPILE=0
STEPS=""
GUIDANCE=""
CKPT_ARG=""

list_checkpoints() {
  echo "checkpoints in $RUN_DIR:"
  ls "$RUN_DIR/checkpoints" 2>/dev/null | grep -E '^[0-9]+$' | sed 's/^/  /' || echo "  (none -- has it trained yet?)"
}

while [ $# -gt 0 ]; do
  case "$1" in
    -t|--task)       TASK="${2:?--task needs text}"; shift 2 ;;
    -d|--duration)   DURATION="${2:?--duration needs seconds}"; shift 2 ;;
    --ema)           WEIGHTS="pretrained_model_ema"; shift ;;
    --scene-cam)     SCENE_CAM="${2:?--scene-cam needs a name}"; shift 2 ;;
    --no-record)     RECORD=0; shift ;;
    --no-viewer)     VIEWER=false; shift ;;
    --no-home)       HOME_ARM=0; shift ;;
    --fast)          COMPILE=1; shift ;;
    --steps)         STEPS="${2:?--steps needs a number}"; shift 2 ;;
    --guidance)      GUIDANCE="${2:?--guidance needs a number}"; shift 2 ;;
    --turbo)         STEPS=1; GUIDANCE=1; shift ;;
    --list)          list_checkpoints; exit 0 ;;
    -h|--help)       sed -n '2,36p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    -*)              echo "unknown flag: $1 (try --help)"; exit 1 ;;
    *)               [ -n "$CKPT_ARG" ] && { echo "only one checkpoint, got '$CKPT_ARG' and '$1'"; exit 1; }
                     CKPT_ARG="$1"; shift ;;
  esac
done
[ -n "$CKPT_ARG" ] || { echo "usage: bash lab/rollout/flux.sh <step|path> [--task \"...\"] [--ema] [--duration N]"; echo; list_checkpoints; exit 1; }
# over ssh there is no screen: the rerun window fails to open and its data is never flushed
[ -z "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ] && VIEWER=false

# ── checkpoint: bare step number -> the default run's folder ────────────────
if [[ "$CKPT_ARG" =~ ^[0-9]+$ ]]; then
  POLICY_PATH="$RUN_DIR/checkpoints/$(printf '%06d' "$CKPT_ARG")/$WEIGHTS"
else
  POLICY_PATH="${CKPT_ARG%/}"
  # --ema given with a full .../pretrained_model path -> swap to its EMA sibling
  [ "$WEIGHTS" = "pretrained_model_ema" ] && POLICY_PATH="${POLICY_PATH%/pretrained_model}/pretrained_model_ema"
fi
if [ ! -f "$POLICY_PATH/config.json" ]; then
  echo "no checkpoint at $POLICY_PATH"; echo; list_checkpoints; exit 1
fi

# ── devices: ws_devices.sh returns non-zero when an arm is missing, and under
#    'set -e' that would kill this script silently, so run it unguarded ──────
export ONLY_CAMS="$SCENE_CAM,wrist"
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

RENAME="{}"
[ "$SCENE_CAM" != "scene" ] && RENAME="{\"observation.images.$SCENE_CAM\": \"observation.images.scene\"}"

LAUNCH=("$LAB"/.venv/bin/python "$LAB"/rollout/rollout_logged.py)
[ -n "${PLAIN:-}" ] && LAUNCH=("$LAB"/.venv/bin/lerobot-rollout)
CMD=("${LAUNCH[@]}"
  --robot.type=so101_follower --robot.port="$FOLLOWER" --robot.id=so_follower
  --robot.calibration_dir="$CALIB_FOLLOWER"
  --robot.cameras="$CAMS"
  --policy.path="$POLICY_PATH"
  --policy.device=cuda
  --rename_map="$RENAME"
  --task="$TASK"
  --fps=30
  --duration="$DURATION"
  --interactive=true
  --display_data="$VIEWER")
[ "$COMPILE" = 1 ] && CMD+=(--policy.compile_model=true)
[ -n "$STEPS" ] && CMD+=(--policy.num_inference_steps="$STEPS")
[ -n "$GUIDANCE" ] && CMD+=(--policy.guidance_scale="$GUIDANCE" --policy.guidance_scale_action="$GUIDANCE")

# ── recording: 'sentry' is the only strategy that records in interactive mode;
#    each /start..(/reset|duration) segment becomes episodes in one dataset ───
REC_DIR=""
if [ "$RECORD" = 1 ]; then
  TAG="$(basename "$(dirname "$POLICY_PATH")")"
  [ "$WEIGHTS" = "pretrained_model_ema" ] && TAG="${TAG}_ema"
  REC_DIR="outputs/flux_rollouts/${TAG:-ckpt}_$(date +%Y%m%d_%H%M%S)"
  # the dataset NAME (after the slash) must start with 'rollout_' -- lerobot
  # rejects anything else and appends its own timestamp to it
  CMD+=(--strategy.type=sentry
    --dataset.repo_id="sari-abdan/rollout_flux_${TAG}"
    --dataset.root="$REC_DIR"
    --dataset.single_task="$TASK"
    --dataset.fps=30
    --dataset.push_to_hub=false
    --dataset.num_image_writer_threads_per_camera=2)
fi
SESSION_DIR="outputs/flux_rollouts/_sessions/$(basename "${REC_DIR:-norec_$(basename "$(dirname "$POLICY_PATH")")_$(date +%Y%m%d_%H%M%S)}")"

echo "=== FLUX rollout ==="
echo "  checkpoint : $POLICY_PATH"
echo "  task       : \"$TASK\""
echo "  cameras    : $SCENE_CAM -> scene, wrist -> wrist"
echo "  duration   : ${DURATION}s per take"
echo "  recording  : ${REC_DIR:-off}"
echo "  session log: $SESSION_DIR"
echo "  viewer     : $VIEWER    compile: $([ "$COMPILE" = 1 ] && echo on || echo off)"
_st="${STEPS:-4}"; _gd="${GUIDANCE:-3}"
if [ "$_gd" = 1 ]; then _passes=$_st; else _passes=$((_st * 2)); fi
echo "  sampling   : $_st steps, guidance $_gd -> $_passes model passes per replan$([ -z "$STEPS$GUIDANCE" ] && echo '  (checkpoint defaults)')"
echo "===================="
echo "  /start  run a take   |   /subtask <text>  change the instruction (no reload)"
echo "  /reset  back to the training home pose   |   /stop  end the session"
echo "  /t R3 L1  set the task by codes   |   /go R3 L1  set it and start   |   /note <text>  what happened"
echo

if [ -n "${DRY_RUN:-}" ]; then
  echo "DRY_RUN -- would run:"; printf '  %q \\\n' "${CMD[@]}"; exit 0
fi
mkdir -p "$SESSION_DIR"
# the session records the arm's pose at connect as "home" for /reset and shutdown, so
# put the arm at the TRAINING home pose first -- after a crash it is wherever it stopped
if [ "$HOME_ARM" = 1 ]; then
  PYTHONUNBUFFERED=1 "$LAB"/.venv/bin/python "$LAB"/rig/home_arm.py --port "$FOLLOWER" --calibration-dir "$CALIB_FOLLOWER" 2>&1 \
    | tee "$SESSION_DIR/home_arm.log" \
    || { echo "arm is not at the training home pose -- not starting (--no-home skips this check)"; exit 1; }
fi
export ROLLOUT_SESSION_DIR="$SESSION_DIR" ROLLOUT_LAUNCHER="lab/rollout/flux.sh"
# MJPEG webcams pad each frame with a few junk bytes, and libjpeg (inside OpenCV)
# then prints "Corrupt JPEG data: N extraneous bytes before marker 0xd9" for EVERY
# frame. The image is complete; drop the line so real errors stay visible.
exec "${CMD[@]}" 2> >(grep --line-buffered -v '^Corrupt JPEG data' | tee -a "$SESSION_DIR/stderr.log" >&2)
