#!/bin/bash
# ============================================================================
#  pi05 "B" retrain on the TU Clausthal cluster, in self-chaining 12 h jobs.
#  Submit ONCE, from the data folder on the login node:
#
#      cd ~/lerobot && sbatch ~/vial-sort/lab/training/cluster/slurm_train_b.sbatch
#
#  What it does
#   - Recipe = the local B plan: start from base12k 012000, ws220 with the pinned quantiles,
#     LR 1e-5, TRIM + NOOP, 16000 updates at batch 16, fused AdamW (same math, less memory).
#     The cluster's A100s are 80 GB PCIe (seen 2026-11-05), so batch 16 fits (~38 GiB).
#     On a 40 GB card use BATCH=8 GRAD_ACCUM=2 STEPS=32000 SAVE_FREQ=2000 instead.
#     STEPS/SAVE_FREQ count micro-batches. All chunks of one run must use the same BATCH.
#   - The video decoder there is pyav (the cluster has no FFmpeg libs for torchcodec).
#   - Each job submits its successor first (afterany), so a job killed by the time limit
#     is still followed. The successor resumes from checkpoints/last.
#   - After every new checkpoint it checks whether the NEXT one can still land before the
#     job's time limit; if not, it stops training right there (nothing lost) and exits.
#   - Done (last == STEPS) or crashed: it cancels the queued successor. MAX_CHUNKS caps it.
#
#  Env (all optional): RUN_OUT STEPS SAVE_FREQ BATCH GRAD_ACCUM LR MAX_CHUNKS
#                      TEST_STOP_AFTER=N  stop this chunk after N new checkpoints (testing)
#  Follow:  tail -f outputs/slurm-pi05-b-<jobid>.out   |   squeue -u $USER
#  Chain log (one line per event): <RUN_OUT>.chain.log
# ============================================================================
#SBATCH -J pi05-b
#SBATCH -p batch
#SBATCH -t 12:00:00
#SBATCH --gpus a100:1
#SBATCH --cpus-per-gpu 8
#SBATCH --mem 120000
#SBATCH -o outputs/slurm-%x-%j.out
#SBATCH -e outputs/slurm-%x-%j.out
set -u
cd "$SLURM_SUBMIT_DIR" || exit 1
LAB="${LAB:-$HOME/vial-sort/lab}"   # the code: a vial-sort clone on the cluster; sbatch passes LAB on to the successors
[ -f "$LAB"/training/pi05/train.sh ] || { echo "submit from the data folder (cd ~/lerobot), with vial-sort in ~/vial-sort or LAB=<its lab/>"; exit 1; }

RUN_OUT="${RUN_OUT:-outputs/pi05_full_vial-sort-ws220_canon_ft012000_v2}"
STEPS="${STEPS:-16000}"; SAVE_FREQ="${SAVE_FREQ:-1000}"; BATCH="${BATCH:-16}"; GRAD_ACCUM="${GRAD_ACCUM:-1}"
LR="${LR:-1e-5}"; MAX_CHUNKS="${MAX_CHUNKS:-4}"; CHUNK="${CHUNK:-1}"; TEST_STOP_AFTER="${TEST_STOP_AFTER:-0}"
DATASET_ROOT=data/vial-sort-ws220_canon
SCRIPT="$LAB/training/cluster/slurm_train_b.sbatch"
CHAIN_LOG="${RUN_OUT}.chain.log"

export HF_HUB_OFFLINE=1                                  # the gated paligemma tokenizer is in ~/.cache
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True  # less fragmentation on the 40 GB card
export FUSED_ADAMW=1 NOOP_DONOR_ROOT="$DATASET_ROOT"
export NOOP_ROLLOUT_ROOTS=outputs/pi05_rollouts/007000_20261016_122204,outputs/pi05_rollouts/012000_20261019_132219,outputs/pi05_rollouts/009000_20261019_152150

log() { echo "$(date '+%F %T') job $SLURM_JOB_ID chunk $CHUNK: $*" | tee -a "$CHAIN_LOG"; }
last_step() { local t; t=$(readlink "$RUN_OUT/checkpoints/last" 2>/dev/null) || { echo 0; return; }; echo $((10#$(basename "$t"))); }
to_sec() { local s=$1 d=0; [[ $s == *-* ]] && { d=${s%%-*}; s=${s#*-}; }
           IFS=: read -r a b c <<<"$s"; [ -z "${c:-}" ] && { c=$b; b=$a; a=0; }
           echo $(( d*86400 + 10#$a*3600 + 10#$b*60 + 10#$c )); }

mkdir -p "$(dirname "$CHAIN_LOG")"
LIMIT=$(to_sec "$(squeue -h -j "$SLURM_JOB_ID" -o %l)")
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader
START_STEP=$(last_step)
if [ "$START_STEP" -ge "$STEPS" ]; then log "already done ($START_STEP/$STEPS), nothing to do"; exit 0; fi

# successor first, so it exists even if this job is killed at its limit
NEXT=""
if [ "$CHUNK" -lt "$MAX_CHUNKS" ]; then
  NEXT=$(sbatch --parsable -t "$(squeue -h -j "$SLURM_JOB_ID" -o %l)" --dependency=afterany:"$SLURM_JOB_ID" \
         --export=ALL,CHUNK=$((CHUNK + 1)) "$SCRIPT")
fi
log "start at step $START_STEP/$STEPS, limit ${LIMIT}s, successor ${NEXT:-none}"

# a checkpoint dir newer than 'last' is an interrupted save: move it aside (never delete)
if [ -d "$RUN_OUT/checkpoints" ]; then
  for d in "$RUN_OUT"/checkpoints/[0-9]*; do
    [ -d "$d" ] || continue
    s=$((10#$(basename "$d"))); [ "$s" -gt "$START_STEP" ] && mv "$d" "$d.partial_$SLURM_JOB_ID" && log "moved aside $d"
  done
fi

if [ "$START_STEP" -gt 0 ]; then
  CMD=("$LAB"/.venv/bin/python "$LAB"/training/pi05/train_noop.py
       --config_path="$RUN_OUT/checkpoints/last/pretrained_model/train_config.json" --resume=true)
elif [ -e "$RUN_OUT" ]; then
  log "$RUN_OUT exists but has no checkpoint -- look at it before rerunning"; [ -n "$NEXT" ] && scancel "$NEXT"; exit 1
else
  CMD=(env BASE=outputs/pi05_full_vial-sort-ws100_canon_base12k/checkpoints/012000/pretrained_model
       STEPS="$STEPS" SAVE_FREQ="$SAVE_FREQ" LR="$LR" BATCH_SIZE="$BATCH" GRAD_ACCUM="$GRAD_ACCUM"
       TRIM=1 NOOP=1 NUM_WORKERS=6 OUTPUT_DIR="$RUN_OUT"
       bash "$LAB"/training/pi05/train.sh sari-abdan/vial-sort-ws220_canon "$DATASET_ROOT")
fi

setsid "${CMD[@]}" &          # own process group, so a stop takes the dataloader workers too
PID=$!
STOPPED=0; SEEN=$START_STEP; T_PREV=$SECONDS; NEW=0
while kill -0 "$PID" 2>/dev/null; do
  sleep 30
  CUR=$(last_step)
  if [ "$CUR" -gt "$SEEN" ]; then                       # a checkpoint just finished saving
    I=$(( SECONDS - T_PREV )); T_PREV=$SECONDS; SEEN=$CUR; NEW=$((NEW + 1))
    LEFT=$(( LIMIT - SECONDS ))
    log "checkpoint $CUR saved (interval ${I}s, ${LEFT}s left in this job)"
    WHY=""
    [ "$LEFT" -lt $(( I * 115 / 100 + 300 )) ] && WHY="the next checkpoint would not fit in this job"
    [ "$TEST_STOP_AFTER" -gt 0 ] && [ "$NEW" -ge "$TEST_STOP_AFTER" ] && WHY="TEST_STOP_AFTER=$TEST_STOP_AFTER"
    if [ "$CUR" -lt "$STEPS" ] && [ -n "$WHY" ]; then
      log "stopping at checkpoint $CUR ($WHY); job ${NEXT:-?} continues"
      STOPPED=1; kill -TERM -- -"$PID" 2>/dev/null
      for _ in $(seq 1 24); do kill -0 "$PID" 2>/dev/null || break; sleep 5; done
      kill -KILL -- -"$PID" 2>/dev/null
      break
    fi
  fi
done
wait "$PID" 2>/dev/null; RC=$?
END=$(last_step)
if [ "$END" -ge "$STEPS" ]; then
  log "TRAINING DONE: $END/$STEPS"; [ -n "$NEXT" ] && scancel "$NEXT"; exit 0
elif [ "$STOPPED" = 1 ]; then
  log "handed over at $END/$STEPS"; exit 0
elif [ "$END" -gt "$START_STEP" ] && [ "$RC" = 134 ]; then
  log "exit 134 (the known torch+pyarrow abort at exit) at $END/$STEPS -- continuing in ${NEXT:-?}"; exit 0
else
  log "training exited with code $RC at $END/$STEPS without finishing -- chain stopped, look at the .out file"
  [ -n "$NEXT" ] && scancel "$NEXT"; exit 1
fi
