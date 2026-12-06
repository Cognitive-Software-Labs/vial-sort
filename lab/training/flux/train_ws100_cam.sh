#!/usr/bin/env bash
# ============================================================================
#  FLUX camera ablation on vial-sort-ws100: the top_down run's exact recipe,
#  only the scene camera swapped. One run, 0 -> 30000, checkpoint every 2000.
#
#      bash lab/training/flux/train_ws100_cam.sh left_top          # ~17 h
#      RESUME=1 bash lab/training/flux/train_ws100_cam.sh left_top # continue from checkpoints/last
#      DRY_RUN=1 bash lab/training/flux/train_ws100_cam.sh left_top # print, don't launch
#
#  Same as outputs/flux3_lora_vial-sort-ws100_top_down (step 30000, the one we
#  rolled out most): LoRA recipe examples/flux3/lora.json, batch 4 x 4, seed 42,
#  eval_split 0, and the SAME prepared base (its normalisation comes from joints
#  and actions only, so it is camera-independent -- and reusing it skips the
#  gated-repo download). FLUX's LR is constant, so one 30k run trains like the
#  top_down 10k + resume-to-30k.
#
#  Runs as a systemd --user unit (survives logout; linger is on). Sets
#  LD_LIBRARY_PATH to the CUDA 13 runtime and stops the run if NATTEN ever
#  falls back to flex-fna -- the 882 GiB OOM path (see lab/training/flux/train.sh).
#  Every checkpoint is a finished model: stop whenever and keep what's saved.
# ============================================================================
set -eu
LAB="$(cd "$(dirname "$0")/../.." && pwd)"   # lab/: the code
cd "${LAB_DATA:-$HOME/lerobot}"               # the data folder: data/ and outputs/ resolve here, as before

CAM="${1:?usage: bash lab/training/flux/train_ws100_cam.sh <scene camera, e.g. left_top>}"
UNIT="flux-$CAM"
CU13="$LAB/.venv/lib/python3.12/site-packages/nvidia/cu13/lib"
BASE=outputs/flux3_bases/vial-sort-ws100_top_down_100ep_58650f
LOG="outputs/flux3_train_ws100_$CAM.log"
STEPS="${STEPS:-30000}"
SAVE_FREQ="${SAVE_FREQ:-2000}"
ENVS="SCENE_CAM=$CAM STEPS=$STEPS SAVE_FREQ=$SAVE_FREQ BASE_DIR=$BASE"
TRAIN="bash $LAB/training/flux/train.sh sari-abdan/vial-sort-slots-100 data/vial-sort-ws100"

[ -d "$CU13" ] || { echo "missing CUDA 13 runtime at $CU13 -- refusing to start"; exit 1; }
[ -d "$BASE" ] || { echo "missing prepared base $BASE"; exit 1; }

if [ -n "${RESUME:-}" ]; then
  # lerobot-train restores optimizer, LR, RNG and data order from the checkpoint;
  # a resumed progress bar counts only the remaining steps.
  CKPT=$(readlink -f "outputs/flux3_lora_vial-sort-ws100_$CAM/checkpoints/last")
  CFG="$CKPT/pretrained_model/train_config.json"
  [ -f "$CFG" ] || { echo "nothing to resume: $CFG missing"; exit 1; }
  FROM=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['step'])" "$CKPT/training_state/training_step.json")
  LOG="outputs/flux3_resume_ws100_${CAM}_from${FROM}.log"
  RUN="$LAB/.venv/bin/lerobot-train --config_path=$CFG --resume=true --steps=$STEPS --save_freq=$SAVE_FREQ > $LOG 2>&1"
  BAR=$((STEPS - FROM))
else
  FROM=0
  RUN="$ENVS $TRAIN > $LOG 2>&1"
  BAR=$STEPS
fi

if [ -n "${DRY_RUN:-}" ]; then
  if [ -n "${RESUME:-}" ]; then echo "would run (from step $FROM): $RUN"; exit 0; fi
  env $ENVS DRY_RUN=1 LD_LIBRARY_PATH="$CU13" $TRAIN
  exit 0
fi

if systemctl --user is-active --quiet "$UNIT"; then echo "$UNIT is already running"; exit 1; fi
if ps -eo args | grep -qE '[l]erobot-train|[t]rain_noop\.py'; then
  echo "another training is running on the GPU -- refusing to start:"
  ps -eo pid,args | grep -E '[l]erobot-train|[t]rain_noop\.py' | cut -c1-150
  exit 1
fi
systemctl --user reset-failed "$UNIT" 2>/dev/null || true

systemd-run --user --unit="$UNIT" --working-directory="$PWD" --collect \
  --setenv=LD_LIBRARY_PATH="$CU13" --setenv=LAB_DATA="$PWD" \
  bash -c "$RUN"

echo "launched $UNIT: $CAM -> scene, $FROM -> $STEPS, checkpoint every $SAVE_FREQ, log $LOG"
echo "waiting for the first steps (Ctrl-C here is safe, training keeps going)..."
for _ in $(seq 1 90); do                     # up to ~15 min: model load + VAE warmup
  sleep 10
  if ! systemctl --user is-active --quiet "$UNIT"; then
    echo "!! $UNIT DIED during startup:"; tr '\r' '\n' < "$LOG" | tail -15; exit 1
  fi
  if tr '\r' '\n' < "$LOG" | grep -q "flex-fna"; then
    echo "!! NATTEN fell back to flex-fna (the 882 GiB OOM path) -- stopping $UNIT"
    systemctl --user stop "$UNIT"; exit 1
  fi
  if tr '\r' '\n' < "$LOG" | grep -qE " [1-9][0-9]*/$BAR "; then break; fi
done

echo
tr '\r' '\n' < "$LOG" | grep -E "natten backend|prepared base|cameras|Loading model" | cut -c1-150 || true
tr '\r' '\n' < "$LOG" | grep -oE "[0-9]+/$BAR \[[^]]*\]" | tail -1 || true
echo
echo "follow:  tail -f $LOG     stop:  systemctl --user stop $UNIT"
