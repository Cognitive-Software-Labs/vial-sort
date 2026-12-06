#!/bin/bash
# ============================================================================
#  Isaac 0.5 expert-only fine-tune on the GPU node's two A100s (FSDP2 over both, frozen BF16 backbone
#  ~36 GB per GPU, only the 0.58B action expert trains). Self-chaining 12 h jobs like the pi05 runs.
#  Submit from the data folder (~/lerobot) on the login node:
#
#      TEST=1 sbatch -t 2:00:00 ~/vial-sort/lab/training/cluster/slurm_isaac_expert.sbatch      # 2-GPU test, see below
#      sbatch ~/vial-sort/lab/training/cluster/slurm_isaac_expert.sbatch   # the run
#
#  Recipe = lab/training/isaac/train_expert_ws.sh (workstation): Isaac-0.5-SO100_101, data/vial-sort-ws212_isaac,
#  wrist + top_down, no-operator swap, augmentation, expert LR 5e-5, warmup 200, cosine; batch 6 per GPU
#  = 12 global, 21000 steps (2.3 passes), checkpoints at 5250/10500/15750/21000 (4 x 72 GB, user's choice).
#
#  Chain: each job queues its successor first; it stops right after the last checkpoint that still
#  leaves time for the next one, the successor resumes from checkpoints/last (the expert's FP32 weights
#  are restored exactly, lab/training/isaac/finetune.py). A job that saves no checkpoint stops the chain.
#
#  TEST=1: RUN_OUT=outputs/_isaac_chaintest, 40 steps, a checkpoint every 20; trains to step 20, stops
#  (as a hand-over would), resumes in the same job to 40, then deletes those throwaway checkpoints.
#  Exit 0 only if all of that worked -- submit the run with --dependency=afterok:<test job>.
#
#  Follow:  tail -f outputs/slurm-isaac-x-<jobid>.out   |   chain log <RUN_OUT>.chain.log
# ============================================================================
#SBATCH -J isaac-x
#SBATCH -p batch
#SBATCH -t 12:00:00
#SBATCH --gpus a100:2
#SBATCH --cpus-per-gpu 8
#SBATCH --mem 400G
#SBATCH -o outputs/slurm-%x-%j.out
#SBATCH -e outputs/slurm-%x-%j.out
set -u
cd "$SLURM_SUBMIT_DIR" || exit 1
LAB="${LAB:-$HOME/vial-sort/lab}"   # the code: a vial-sort clone on the cluster; sbatch passes LAB on to the successors
[ -f "$LAB"/training/isaac/finetune.py ] || { echo "submit from the data folder (cd ~/lerobot), with vial-sort in ~/vial-sort or LAB=<its lab/>"; exit 1; }

TEST="${TEST:-0}"
if [ "$TEST" = 1 ]; then
  RUN_OUT="${RUN_OUT:-outputs/_isaac_chaintest}"; STEPS=40; SAVE_FREQ=20; LOG_FREQ=5; MAX_CHUNKS=1; POLL=10
else
  RUN_OUT="${RUN_OUT:-outputs/isaac_expert_ws212_b12_21000}"
  STEPS="${STEPS:-21000}"; SAVE_FREQ="${SAVE_FREQ:-5250}"; LOG_FREQ=100; MAX_CHUNKS="${MAX_CHUNKS:-4}"; POLL=30
fi
BATCH="${BATCH:-6}"; WARMUP="${WARMUP:-200}"; CHUNK="${CHUNK:-1}"; PREV_START="${PREV_START:--1}"
SCRIPT="$LAB/training/cluster/slurm_isaac_expert.sbatch"
CHAIN_LOG="${RUN_OUT}.chain.log"
CKPT="$HOME/isaac/ckpt/Isaac-0.5-SO100_101/recorded_policy"

export ISAAC_TRAIN=expert NOOP=1 NOOP_DONOR_ROOT=data/vial-sort-ws212_isaac_untrimmed
export NOOP_ROLLOUT_ROOTS=outputs/pi05_rollouts/007000_20261016_122204,outputs/pi05_rollouts/012000_20261019_132219,outputs/pi05_rollouts/009000_20261019_152150
export HF_HUB_OFFLINE=1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
RUN=("$HOME/isaac/lerobot/.venv/bin/torchrun" --standalone --nproc_per_node=2 "$LAB"/training/isaac/finetune.py)

log() { echo "$(date '+%F %T') job $SLURM_JOB_ID chunk $CHUNK: $*" | tee -a "$CHAIN_LOG"; }
last_step() { local t; t=$(readlink "$RUN_OUT/checkpoints/last" 2>/dev/null) || { echo 0; return; }; echo $((10#$(basename "$t"))); }
to_sec() { local s=$1 d=0; [[ $s == *-* ]] && { d=${s%%-*}; s=${s#*-}; }
           IFS=: read -r a b c <<<"$s"; [ -z "${c:-}" ] && { c=$b; b=$a; a=0; }
           echo $(( d*86400 + 10#$a*3600 + 10#$b*60 + 10#$c )); }
fresh_cmd() {
  CMD=("${RUN[@]}" --policy.path="$CKPT"
       --dataset.repo_id=local/vial-sort-ws212_isaac --dataset.root=data/vial-sort-ws212_isaac
       --dataset.video_backend=pyav --dataset.image_transforms.enable=true
       --rename_map='{"observation.images.wrist": "observation.images.top", "observation.images.top_down": "observation.images.side"}'
       --steps="$STEPS" --policy.max_train_steps="$STEPS" --policy.optimizer_warmup_steps="$WARMUP"
       --batch_size="$BATCH" --num_workers=6
       --parallelism.dp_shard=-1 --accelerator.mixed_precision=bf16 --accelerator.fsdp.reduce_dtype=float32
       --policy.push_to_hub=false --save_checkpoint=true --save_freq="$SAVE_FREQ"
       --env_eval_freq=0 --eval_steps=0 --log_freq="$LOG_FREQ" --wandb.enable=false --output_dir="$RUN_OUT")
}
resume_cmd() { CMD=("${RUN[@]}" --config_path="$RUN_OUT/checkpoints/last/pretrained_model/train_config.json" --resume=true); }

# run CMD; stop it after STOP_AFTER new checkpoints (0 = never) or when the next one would not fit
run_until() {
  local STOP_AFTER=$1
  setsid "${CMD[@]}" &
  PID=$!
  STOPPED=0; SEEN=$(last_step); T_PREV=$SECONDS; NEW=0
  while kill -0 "$PID" 2>/dev/null; do
    sleep "$POLL"
    CUR=$(last_step)
    if [ "$CUR" -gt "$SEEN" ]; then
      I=$(( SECONDS - T_PREV )); T_PREV=$SECONDS; SEEN=$CUR; NEW=$((NEW + 1))
      LEFT=$(( LIMIT - SECONDS ))
      log "checkpoint $CUR saved (interval ${I}s, ${LEFT}s left in this job)"
      WHY=""
      [ "$LEFT" -lt $(( I * 115 / 100 + 600 )) ] && WHY="the next checkpoint would not fit in this job"
      [ "$STOP_AFTER" -gt 0 ] && [ "$NEW" -ge "$STOP_AFTER" ] && WHY="stop after $STOP_AFTER checkpoints"
      if [ "$CUR" -lt "$STEPS" ] && [ -n "$WHY" ]; then
        log "stopping at checkpoint $CUR ($WHY)"
        STOPPED=1; kill -TERM -- -"$PID" 2>/dev/null
        for _ in $(seq 1 24); do kill -0 "$PID" 2>/dev/null || break; sleep 5; done
        kill -KILL -- -"$PID" 2>/dev/null
        break
      fi
    fi
  done
  wait "$PID" 2>/dev/null; RC=$?
}

mkdir -p "$(dirname "$CHAIN_LOG")"
LIMIT=$(to_sec "$(squeue -h -j "$SLURM_JOB_ID" -o %l)")
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
( while true; do
    echo "$(date +%T) ram_used_gb=$(free -g | awk '/Mem:/{print $3}') avail_gb=$(free -g | awk '/Mem:/{print $7}')" \
         "gpu_mib=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | paste -sd/)"
    sleep 60
  done ) >> "${RUN_OUT}.mem.log" 2>&1 &
SAMPLER=$!
trap 'kill $SAMPLER 2>/dev/null' EXIT

if [ "$TEST" = 1 ]; then
  [ -e "$RUN_OUT" ] && { log "$RUN_OUT exists -- remove it before a test"; exit 1; }
  log "TEST: fresh run to the checkpoint at 20, then resume to 40"
  fresh_cmd; run_until 1
  [ "$(last_step)" = 20 ] || { log "TEST FAILED: fresh part ended at $(last_step) (rc $RC)"; exit 1; }
  resume_cmd; run_until 0
  END=$(last_step)
  if [ "$END" = 40 ]; then
    log "TEST PASSED: saved at 20, stopped, resumed, saved at 40; deleting the test checkpoints"
    grep -a -E "restored exactly|step:(5|10|15|20|25|30|35|40) " outputs/slurm-isaac-x-"$SLURM_JOB_ID".out | grep -v torchcodec | tail -9 | tee -a "$CHAIN_LOG"
    rm -rf "$RUN_OUT"; exit 0
  fi
  log "TEST FAILED: resume ended at $END (rc $RC)"; exit 1
fi

START_STEP=$(last_step)
if [ "$START_STEP" -ge "$STEPS" ]; then log "already done ($START_STEP/$STEPS), nothing to do"; exit 0; fi
if [ "$START_STEP" = "$PREV_START" ]; then
  log "no checkpoint since the previous job (still $START_STEP) -- chain stopped, look at its .out file"; exit 1
fi
NEXT=""
if [ "$CHUNK" -lt "$MAX_CHUNKS" ]; then
  NEXT=$(sbatch --parsable -J "$SLURM_JOB_NAME" -t "$(squeue -h -j "$SLURM_JOB_ID" -o %l)" \
         --dependency=afterany:"$SLURM_JOB_ID" --export=ALL,CHUNK=$((CHUNK + 1)),PREV_START="$START_STEP" "$SCRIPT")
fi
log "start at step $START_STEP/$STEPS, limit ${LIMIT}s, successor ${NEXT:-none}"
if [ -d "$RUN_OUT/checkpoints" ]; then      # a checkpoint dir newer than 'last' is an interrupted save
  for d in "$RUN_OUT"/checkpoints/[0-9]*; do
    [ -d "$d" ] || continue
    s=$((10#$(basename "$d"))); [ "$s" -gt "$START_STEP" ] && mv "$d" "$d.partial_$SLURM_JOB_ID" && log "moved aside $d"
  done
fi
if [ "$START_STEP" -gt 0 ]; then resume_cmd
elif [ -e "$RUN_OUT" ]; then log "$RUN_OUT exists but has no checkpoint -- look at it first"; [ -n "$NEXT" ] && scancel "$NEXT"; exit 1
else fresh_cmd
fi
run_until 0
END=$(last_step)
if [ "$END" -ge "$STEPS" ]; then log "TRAINING DONE: $END/$STEPS"; [ -n "$NEXT" ] && scancel "$NEXT"; exit 0
elif [ "$STOPPED" = 1 ]; then log "handed over at $END/$STEPS"; exit 0
elif [ "$END" -gt "$START_STEP" ] && [ "$RC" = 134 ]; then log "exit 134 (torch+pyarrow abort at exit) at $END/$STEPS -- continuing in ${NEXT:-?}"; exit 0
else log "training exited with code $RC at $END/$STEPS without finishing -- chain stopped, look at the .out file"
     [ -n "$NEXT" ] && scancel "$NEXT"; exit 1
fi
