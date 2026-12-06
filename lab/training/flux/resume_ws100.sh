#!/usr/bin/env bash
# ============================================================================
#  Resume the FLUX top_down LoRA run (vial-sort-ws100) from checkpoint 010000.
#
#      bash lab/training/flux/resume_ws100.sh            # -> step 30000 (~2.05 epochs, ~11.5 h)
#      STEPS=40000 bash lab/training/flux/resume_ws100.sh
#
#  Exists because pasting the long systemd-run line from a narrow terminal kept
#  splitting it mid-path. Runs as a systemd --user unit, so it survives logout and
#  any Claude session (linger is on).
#
#  LD_LIBRARY_PATH -> the CUDA 13 runtime is REQUIRED: without it NATTEN cannot
#  load its kernels, falls back to flex-fna, and the video VAE tries to allocate
#  882 GiB (see lab/training/flux/train.sh). This script refuses to continue if the log
#  ever shows flex-fna.
#
#  FLUX trains at a CONSTANT learning rate, so every checkpoint is a finished model:
#  stop whenever (systemctl --user stop flux-resume) and keep what's saved.
# ============================================================================
set -eu
LAB="$(cd "$(dirname "$0")/../.." && pwd)"   # lab/: the code
cd "${LAB_DATA:-$HOME/lerobot}"               # the data folder: data/ and outputs/ resolve here, as before

UNIT=flux-resume
CU13="$LAB/.venv/lib/python3.12/site-packages/nvidia/cu13/lib"
CFG=outputs/flux3_lora_vial-sort-ws100_top_down/checkpoints/010000/pretrained_model/train_config.json
LOG=outputs/flux3_resume.log
STEPS="${STEPS:-30000}"
SAVE_FREQ="${SAVE_FREQ:-2000}"
LEFT=$((STEPS - 10000))          # the resumed progress bar counts only the remaining steps

[ -d "$CU13" ] || { echo "missing CUDA 13 runtime at $CU13 -- refusing to start"; exit 1; }
[ -f "$CFG" ]  || { echo "missing $CFG"; exit 1; }
if systemctl --user is-active --quiet "$UNIT"; then echo "$UNIT is already running"; exit 1; fi
systemctl --user reset-failed "$UNIT" 2>/dev/null || true

systemd-run --user --unit="$UNIT" --working-directory="$PWD" --collect \
  --setenv=LD_LIBRARY_PATH="$CU13" \
  bash -c "$LAB/.venv/bin/lerobot-train --config_path=$CFG --resume=true --steps=$STEPS --save_freq=$SAVE_FREQ > $LOG 2>&1"

echo "launched $UNIT: 10000 -> $STEPS, checkpoint every $SAVE_FREQ, log $LOG"
echo "waiting for the first steps (Ctrl-C here is safe, training keeps going)..."
for _ in $(seq 1 60); do                     # up to ~10 min of startup
  sleep 10
  if ! systemctl --user is-active --quiet "$UNIT"; then
    echo "!! $UNIT DIED during startup:"; tr '\r' '\n' < "$LOG" | tail -15; exit 1
  fi
  if tr '\r' '\n' < "$LOG" | grep -q "flex-fna"; then
    echo "!! NATTEN fell back to flex-fna (the 882 GiB OOM path) -- stopping $UNIT"
    systemctl --user stop "$UNIT"; exit 1
  fi
  if tr '\r' '\n' < "$LOG" | grep -qE " [1-9][0-9]*/$LEFT "; then break; fi
done

echo
tr '\r' '\n' < "$LOG" | grep -E "natten backend|Loading model|Resuming" | cut -c1-150 || true
tr '\r' '\n' < "$LOG" | grep -oE "[0-9]+/$LEFT \[[^]]*\]" | tail -1 || true
echo
echo "follow:  tail -f $LOG     stop:  systemctl --user stop $UNIT"
