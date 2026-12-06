#!/bin/bash
# ============================================================================
#  Isaac 0.5 FULL fine-tune smoke test on the GPU node's two A100s: Perceptron's own 2-GPU recipe
#  (FSDP2 + CPU offload, batch 1 per GPU), on the Isaac copy (data/vial-sort-ws212_isaac). Submit from ~/lerobot:
#
#      cd ~/lerobot && sbatch ~/vial-sort/lab/training/cluster/slurm_isaac_smoke.sbatch           # 1 step: does it fit?
#      STEPS=20 sbatch ~/vial-sort/lab/training/cluster/slurm_isaac_smoke.sbatch                  # timing, if it fits
#      sbatch --gpus a100:1 --mem 480G ~/vial-sort/lab/training/cluster/slurm_isaac_smoke.sbatch  # when only one A100 is free
#
#  The A100s sit on one CPU socket: 8 CPUs per GPU at most. With CPU offload the RAM needed does not
#  depend on the GPU count (all FP32 state lives in RAM either way), so one GPU answers "does it fit".
#
#  Every one of the 35.7B parameters trains with FP32 masters + AdamW: ~572 GB of weights, gradients
#  and moments, which CPU offload keeps in the node's RAM (504 GB). Expected: out of memory. The
#  job takes the whole node (--mem=0) so the answer is about the hardware, not the request.
#  Nothing is saved (--save_checkpoint=false). Memory is sampled every 20 s into <OUT>.mem.log.
# ============================================================================
#SBATCH -J isaac-smoke
#SBATCH -p batch
#SBATCH -t 2:00:00
#SBATCH --gpus a100:2
#SBATCH --cpus-per-gpu 8
#SBATCH --mem 0
#SBATCH -o outputs/slurm-%x-%j.out
#SBATCH -e outputs/slurm-%x-%j.out
set -u
cd "$SLURM_SUBMIT_DIR" || exit 1
LAB="${LAB:-$HOME/vial-sort/lab}"   # the code: a vial-sort clone on the cluster; sbatch passes LAB on to the successors
[ -f "$LAB"/training/isaac/finetune.py ] || { echo "submit from the data folder (cd ~/lerobot), with vial-sort in ~/vial-sort or LAB=<its lab/>"; exit 1; }

STEPS="${STEPS:-1}"
NPROC="${SLURM_GPUS_ON_NODE:-2}"
OUT="${OUT:-outputs/isaac_smoke_full_${SLURM_JOB_ID}}"
CKPT="$HOME/isaac/ckpt/Isaac-0.5-SO100_101/recorded_policy"
DATA=data/vial-sort-ws212_isaac
export HF_HUB_OFFLINE=1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True

echo "GPUs: $NPROC"; nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
free -g | head -2
( while true; do
    echo "$(date +%T) ram_used_gb=$(free -g | awk '/Mem:/{print $3}') avail_gb=$(free -g | awk '/Mem:/{print $7}')" \
         "our_rss_gb=$(ps -u "$USER" -o rss= | awk '{s+=$1} END {printf "%.0f", s/1048576}')" \
         "gpu_mib=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | paste -sd/)"
    sleep 20
  done ) > "$OUT.mem.log" 2>&1 &
SAMPLER=$!

"$HOME/isaac/lerobot/.venv/bin/torchrun" --standalone --nproc_per_node="$NPROC" "$LAB"/training/isaac/finetune.py \
  --policy.path="$CKPT" \
  --dataset.repo_id=local/vial-sort-ws212_isaac --dataset.root="$DATA" --dataset.video_backend=pyav \
  --rename_map='{"observation.images.wrist": "observation.images.top", "observation.images.top_down": "observation.images.side"}' \
  --steps="$STEPS" --policy.max_train_steps="$STEPS" --policy.optimizer_warmup_steps=0 --batch_size=1 \
  --parallelism.dp_shard=-1 --accelerator.mixed_precision=bf16 \
  --accelerator.fsdp.cpu_offload=true --accelerator.fsdp.reduce_dtype=float32 \
  --policy.push_to_hub=false --save_checkpoint=false --env_eval_freq=0 --eval_steps=0 \
  --log_freq=1 --wandb.enable=false --output_dir="$OUT"
RC=$?
kill "$SAMPLER" 2>/dev/null
echo "torchrun exit $RC"
echo "highest RAM sample: $(sort -t= -k2 -n "$OUT.mem.log" | tail -1)"
