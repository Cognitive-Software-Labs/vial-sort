#!/bin/bash
# ============================================================================
#  Isaac 0.5 expert-only fine-tune on the workstation's RTX PRO 6000 (one GPU, no FSDP).
#
#      CAMS=5 STEPS=... BATCH=... bash lab/training/isaac/train_expert_ws.sh     # start
#      SMOKE=1 CAMS=5 STEPS=60 BATCH=12 bash lab/training/isaac/train_expert_ws.sh               # memory/speed test
#
#      follow:          tail -f outputs/isaac/<run>.log          (the start prints the exact path)
#      pause (GPU free): systemctl --user stop isaac-expert       -> comes back at the next reboot!
#      stop for good:   systemctl --user disable --now isaac-expert
#      continue:        systemctl --user start isaac-expert       (resumes from its last checkpoint)
#
#  The run is NOT a child of the terminal: it is the systemd user service `isaac-expert`, and the user
#  has Linger=yes, so it keeps going when every session closes -- runs started straight from a session
#  died on 14 Oct (twice) and on 23 Nov. The unit is also ENABLED and Restart=on-failure, so after a
#  machine crash or reboot (one happened 26 Nov 22:45) or a crash of the trainer it starts again by
#  itself: from checkpoints/last if there is one, otherwise from the start. When the final checkpoint
#  is written the script disables the unit, so a finished run never restarts. 3 failed starts in 6 h
#  and systemd gives up (an error that repeats, e.g. out of memory, does not loop forever).
#
#  NEVER while the arm runs a policy (one GPU; see memory no-training-during-rollouts).
#
#  Recipe (measured 23 Nov): only the 0.58B action expert trains, backbone frozen in BF16;
#  Isaac-0.5-SO100_101 start; ws220 minus the 8 held-out episodes, idle-trimmed, Isaac joint
#  convention and ranges; no-operator swap; image augmentation on; expert LR 5e-5, warmup 200,
#  cosine to 10 %.
#    CAMS=2 (default): data/vial-sort-ws212_isaac (wrist + top_down). Batch 12 = ~88 GiB of 95.6;
#                      2.1-2.25 s/step; 21000 steps = 13 h (24-25 Nov).
#    CAMS=5:           data/vial-sort-ws212_isaac_5cam (all five) and the 5-camera copy of the start
#                      package (lab/training/isaac/make_cam_package.py): wrist->top, top_down->side as for
#                      CAMS=2, left_top / left_bottom / right keep their names. Swap: wrist + left_bottom.
#  Each checkpoint is 72 GB (BF16 backbone + FP32 expert + 4.4 GB optimizer state); SAVE_FREQ defaults
#  to STEPS/2 -> 2 checkpoints, halfway and the end (asked 27 Nov, disk).
#
#  Env: CAMS STEPS BATCH SAVE_FREQ WARMUP OUT SMOKE
# ============================================================================
set -eu
LAB="$(cd "$(dirname "$0")/../.." && pwd)"   # lab/: the code
cd "${LAB_DATA:-$HOME/lerobot}"               # the data folder: data/ and outputs/ resolve here, as before
CAMS="${CAMS:-2}"; STEPS="${STEPS:-21000}"; BATCH="${BATCH:-12}"; SAVE_FREQ="${SAVE_FREQ:-$((STEPS / 2))}"
WARMUP="${WARMUP:-200}"; SMOKE="${SMOKE:-0}"
case "$CAMS" in
  2) DATA=data/vial-sort-ws212_isaac; DONOR=data/vial-sort-ws212_isaac_untrimmed
     CKPT="$HOME/isaac/ckpt/Isaac-0.5-SO100_101/recorded_policy"; TAG=ws212 ;;
  5) DATA=data/vial-sort-ws212_isaac_5cam; DONOR=data/vial-sort-ws212_isaac_5cam_untrimmed
     CKPT="$HOME/isaac/ckpt/Isaac-0.5-SO100_101_5cam/recorded_policy"; TAG=ws212_5cam ;;
  *) echo "CAMS must be 2 or 5"; exit 1 ;;
esac
if [ "$SMOKE" = 1 ]; then
  UNIT=isaac-smoke; OUT="${OUT:-outputs/isaac_smoke/${TAG}_b${BATCH}_$(date +%H%M%S)}"
else
  UNIT=isaac-expert; OUT="${OUT:-outputs/isaac_expert_${TAG}_b${BATCH}_${STEPS}}"
fi
LOG="outputs/isaac/$(basename "$OUT").log"

if [ -z "${ISAAC_IN_UNIT:-}" ]; then        # not yet inside systemd: set up the unit and return
  for u in isaac-expert isaac-smoke; do
    systemctl --user is-active --quiet "$u" && { echo "$u is already running (systemctl --user status $u)"; exit 1; }
  done
  [ "$SMOKE" != 1 ] && [ -e "$OUT" ] && { echo "$OUT exists -- systemctl --user start $UNIT resumes it, or set OUT=..."; exit 1; }
  mkdir -p outputs/isaac
  ENV=(ISAAC_IN_UNIT=1 CAMS="$CAMS" STEPS="$STEPS" BATCH="$BATCH" SAVE_FREQ="$SAVE_FREQ" WARMUP="$WARMUP"
       OUT="$OUT" SMOKE="$SMOKE" HOME="$HOME" LAB_DATA="$PWD")
  if [ "$SMOKE" = 1 ]; then                  # a test: transient, no restart, no reboot start
    systemctl --user reset-failed "$UNIT" 2>/dev/null || true
    systemd-run --user --unit="$UNIT" --collect --working-directory="$PWD" "${ENV[@]/#/--setenv=}" \
      bash -c "bash '$LAB/training/isaac/train_expert_ws.sh' >> '$LOG' 2>&1"
  else
    F="$HOME/.config/systemd/user/$UNIT.service"; mkdir -p "$(dirname "$F")"
    {
      echo "# written by lab/training/isaac/train_expert_ws.sh on $(date '+%F %T') -- the run: $OUT"
      echo "[Unit]"
      echo "Description=Isaac 0.5 expert fine-tune ($CAMS cameras, $STEPS steps) -> $OUT"
      echo "StartLimitIntervalSec=6h"
      echo "StartLimitBurst=3"
      echo "[Service]"
      echo "Type=simple"
      echo "WorkingDirectory=$PWD"
      for e in "${ENV[@]}"; do echo "Environment=\"$e\""; done
      echo "ExecStart=/bin/bash -c \"bash '$LAB/training/isaac/train_expert_ws.sh' >> '$LOG' 2>&1\""
      echo "Restart=on-failure"
      echo "RestartSec=120"
      echo "TimeoutStopSec=60"
      echo "[Install]"
      echo "WantedBy=default.target"
    } > "$F"
    systemctl --user daemon-reload
    systemctl --user reset-failed "$UNIT" 2>/dev/null || true
    systemctl --user enable --now "$UNIT"
  fi
  echo "started systemd unit $UNIT -> $LOG"
  exit 0
fi

# ---------------------------------------------------------------- inside the unit
echo "=== $(date '+%F %T') $UNIT start: CAMS=$CAMS STEPS=$STEPS BATCH=$BATCH SAVE_FREQ=$SAVE_FREQ OUT=$OUT"
FINAL="$OUT/checkpoints/$(printf %06d "$STEPS")"
if [ -e "$FINAL" ]; then
  echo "$FINAL exists: the run is finished"; systemctl --user disable "$UNIT" || true; exit 0
fi

export ISAAC_TRAIN=expert NOOP=1 NOOP_DONOR_ROOT="$DONOR"
export NOOP_ROLLOUT_ROOTS=outputs/pi05_rollouts/007000_20261016_122204,outputs/pi05_rollouts/012000_20261019_132219,outputs/pi05_rollouts/009000_20261019_152150
export HF_HUB_OFFLINE=1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
RUN=("$HOME/isaac/lerobot/.venv/bin/torchrun" --standalone --nproc_per_node=1 "$LAB"/training/isaac/finetune.py)

if [ -e "$OUT/checkpoints/last" ]; then
  echo "resuming from $(readlink -f "$OUT/checkpoints/last")"
  "${RUN[@]}" --config_path="$OUT/checkpoints/last/pretrained_model/train_config.json" --resume=true
else
  if [ -e "$OUT" ]; then                    # an earlier start died before its first checkpoint
    echo "no checkpoint in $OUT: moving it to $OUT.partial_$(date +%Y%m%d_%H%M%S) and starting over"
    mv "$OUT" "$OUT.partial_$(date +%Y%m%d_%H%M%S)"
  fi
  SAVE=true; LF=100; [ "$SMOKE" = 1 ] && { SAVE=false; LF=10; }
  "${RUN[@]}" \
    --policy.path="$CKPT" \
    --dataset.repo_id="local/$(basename "$DATA")" --dataset.root="$DATA" \
    --dataset.video_backend=pyav --dataset.image_transforms.enable=true \
    --rename_map='{"observation.images.wrist": "observation.images.top", "observation.images.top_down": "observation.images.side"}' \
    --steps="$STEPS" --policy.max_train_steps="$STEPS" --policy.optimizer_warmup_steps="$WARMUP" \
    --batch_size="$BATCH" --num_workers=8 --accelerator.mixed_precision=bf16 \
    --policy.push_to_hub=false --save_checkpoint="$SAVE" --save_freq="$SAVE_FREQ" \
    --env_eval_freq=0 --eval_steps=0 --log_freq="$LF" --wandb.enable=false --output_dir="$OUT"
fi
echo "=== $(date '+%F %T') trainer exited 0"
if [ "$SMOKE" != 1 ] && [ -e "$FINAL" ]; then
  systemctl --user disable "$UNIT" || true
  echo "final checkpoint written: unit disabled, it will not start again"
fi
