#!/bin/bash
# ============================================================================
#  Offline pi05 probes (no robot) on the cluster's A100. Submit from the data folder (~/lerobot) on the login node:
#
#      sbatch ~/vial-sort/lab/training/cluster/slurm_probes.sbatch b 4000 8000 12000 16000    # run B (from base12k)
#      sbatch ~/vial-sort/lab/training/cluster/slurm_probes.sbatch a 4000 8000 12000 16000    # run A (from pi05_base)
#
#  Per checkpoint: probe_go (does it leave home?), probe_digits (does it read the slot numbers?),
#  probe_shortcut (destination from the prompt or from the scene?). Steps that don't exist yet are
#  skipped. If the other A100 is busy, the job simply waits in the queue.
#  Results (only what the probes print) are appended to <run>.probes.txt:
#      cat outputs/pi05_full_vial-sort-ws220_canon_ft012000_v2.probes.txt    # B
#      cat outputs/pi05_full_vial-sort-ws220_canon_base16k.probes.txt        # A
#  Full log with warnings: outputs/slurm-pi05-probes-<jobid>.out
# ============================================================================
#SBATCH -J pi05-probes
#SBATCH -p batch
#SBATCH -t 6:00:00
#SBATCH --gpus a100:1
#SBATCH --cpus-per-gpu 8
#SBATCH --mem 64000
#SBATCH -o outputs/slurm-%x-%j.out
#SBATCH -e outputs/slurm-%x-%j.out
set -u
cd "$SLURM_SUBMIT_DIR" || exit 1
LAB="${LAB:-$HOME/vial-sort/lab}"   # the code: a vial-sort clone on the cluster
case "${1:-}" in
  a|A) RUN_DIR=outputs/pi05_full_vial-sort-ws220_canon_base16k ;;
  b|B) RUN_DIR=outputs/pi05_full_vial-sort-ws220_canon_ft012000_v2 ;;
  *)   echo "usage: sbatch lab/training/cluster/slurm_probes.sbatch <a|b> <step> [<step> ...]"; exit 1 ;;
esac
shift
export RUN_DIR HF_HUB_OFFLINE=1
OUT="$RUN_DIR.probes.txt"
STEPS=()
for s in "$@"; do
  if [ -f "$RUN_DIR/checkpoints/$(printf %06d "$s")/pretrained_model/config.json" ]; then STEPS+=("$s")
  else echo "skipping $s: no checkpoint $s (yet) in $RUN_DIR" | tee -a "$OUT"; fi
done
[ ${#STEPS[@]} -ge 1 ] || { echo "no checkpoint to probe"; exit 1; }
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader

# -u: print at once, so nothing is lost if python aborts at exit (the known torch+pyarrow exit 134)
run() { echo; echo "======== $(date '+%F %T')  $*"; "$LAB"/.venv/bin/python -u "$@"; }
{
  echo; echo "################ $(date '+%F %T')  job $SLURM_JOB_ID  $RUN_DIR  steps ${STEPS[*]}"
  run "$LAB"/evaluation/probes/probe_go.py "${STEPS[@]}"
  run "$LAB"/evaluation/probes/probe_digits.py "${STEPS[@]}"
  run "$LAB"/evaluation/probes/probe_shortcut.py "${STEPS[@]}" --skip-data \
      --root data/vial-sort-ws220_canon_trim --sheet "$LAB"/recording/sheets/SORT_SHEET_WS_CONTRAST.txt
  echo; echo "######## done $(date '+%F %T')"
} | tee -a "$OUT"
