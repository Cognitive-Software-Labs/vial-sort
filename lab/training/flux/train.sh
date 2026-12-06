#!/usr/bin/env bash
# ============================================================================
#  Train a FLUX 3 Action LoRA on your SO-101 dataset (workstation, RTX PRO 6000).
#
#      bash lab/training/flux/train.sh <DATASET_REPO_ID> <DATASET_ROOT>
#      bash lab/training/flux/train.sh sari-abdan/vial-flux25 data/vial-flux25
#
#  1. 2-camera copy: SCENE_CAM (default top -- BFL kept only top-down/high-angle
#     scene views) becomes FLUX's 'scene', plus 'wrist'. Other cameras are
#     dropped: FLUX ignores them but would still decode them every sample.
#     -> <DATASET_ROOT>_2cam_<SCENE_CAM>, rebuilt when the source dataset changes.
#  2. Prepared base: flux-3-action-so101 normalised with THIS dataset's joint
#     ranges (lab/training/flux/prepare_base.py) -> outputs/flux3_bases/<name>_<N>ep_<F>f.
#     One per dataset version, never overwritten; adapters point at it, keep it.
#  3. LoRA training with BFL's recipe (examples/flux3/lora.json) and:
#     batch 4 x gradient accumulation 4 = 16 per update (measured 2026-10-05:
#     2.08 s/step, 38.6 GB, ~80 C), STEPS microsteps (default 10000 = 2500
#     updates, ~5.8 h), a checkpoint every SAVE_FREQ (default 1000).
#     Checkpoints: <OUTPUT_DIR>/checkpoints/<step>/pretrained_model{,_ema}
#
#  Env: SCENE_CAM STEPS SAVE_FREQ BATCH_SIZE EVAL_SPLIT OUTPUT_DIR BASE_DIR
#       DRY_RUN=1  do steps 1-2, print the training command, don't train
# ============================================================================
set -euo pipefail
LAB="$(cd "$(dirname "$0")/../.." && pwd)"   # lab/: the code
cd "${LAB_DATA:-$HOME/lerobot}"               # the data folder: data/ and outputs/ resolve here, as before

# NATTEN here is 0.21.6+torch2110cu130 -- built against CUDA 13 -- while torch is
# cu128, so libnatten.so cannot find libcudart.so.13 and the import fails SILENTLY:
# every can_run_cutlass_* returns False and natten falls back to its flex backend,
# which materialises a dense attention mask. The video VAE then tries to allocate
# 882 GiB and the run dies at step 0 (Sari 2026-10-14). The CUDA 13 runtime IS
# installed (nvidia-cuda-runtime 13.0.96), just not on the loader path -- putting it
# there restores the cutlass-fna kernel: 0.13 GiB and 0.02 s for the same call.
CU13_LIB="$LAB/.venv/lib/python3.12/site-packages/nvidia/cu13/lib"
if [ -d "$CU13_LIB" ]; then
  export LD_LIBRARY_PATH="$CU13_LIB${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
else
  echo "WARNING: $CU13_LIB missing -- natten will fall back to flex and OOM the video VAE"
fi

USAGE="usage: bash lab/training/flux/train.sh <dataset_repo_id> <dataset_root>"
DATASET_REPO_ID="${1:?$USAGE}"
DATASET_ROOT="${2:?$USAGE}"
DATASET_ROOT="${DATASET_ROOT%/}"
SCENE_CAM="${SCENE_CAM:-top}"
STEPS="${STEPS:-10000}"
SAVE_FREQ="${SAVE_FREQ:-1000}"
BATCH_SIZE="${BATCH_SIZE:-4}"
EVAL_SPLIT="${EVAL_SPLIT:-0}"
ACCUM=4  # gradient accumulation in examples/flux3/lora.json
NAME="$(basename "$DATASET_ROOT")_${SCENE_CAM}"
OUTPUT_DIR="${OUTPUT_DIR:-outputs/flux3_lora_${NAME}}"
PY="$LAB"/.venv/bin/python

[ -f "$DATASET_ROOT/meta/info.json" ] || { echo "no dataset at $DATASET_ROOT"; exit 1; }
[ -e "$OUTPUT_DIR" ] && { echo "$OUTPUT_DIR already exists -- set OUTPUT_DIR=... (lerobot-train won't reuse it)"; exit 1; }
for v in STEPS SAVE_FREQ; do
  (( ${!v} % ACCUM == 0 )) || { echo "$v=${!v} must be divisible by the accumulation ($ACCUM)"; exit 1; }
done
# eval_steps > 0 with eval_split 0 is rejected by TrainPipelineConfig
if [ "$EVAL_SPLIT" = "0" ]; then EVAL_STEPS=0; else EVAL_STEPS="$SAVE_FREQ"; fi

# ── 1. 2-camera copy ────────────────────────────────────────────────────────
DROP=$($PY - "$DATASET_ROOT" "$SCENE_CAM" <<'PYEOF'
import json, sys
feats = json.load(open(sys.argv[1] + "/meta/info.json"))["features"]
cams = [k for k in feats if k.startswith("observation.images.")]
keep = {f"observation.images.{sys.argv[2]}", "observation.images.wrist"}
if not keep <= set(cams):
    sys.exit(f"dataset cameras are {cams}; need {sorted(keep)} (check SCENE_CAM)")
print(json.dumps([k for k in cams if k not in keep]))
PYEOF
)
TRAIN_ROOT="$DATASET_ROOT"
TRAIN_REPO_ID="$DATASET_REPO_ID"
if [ "$DROP" != "[]" ]; then
  TRAIN_ROOT="${DATASET_ROOT}_2cam_${SCENE_CAM}"
  TRAIN_REPO_ID="${DATASET_REPO_ID}_2cam_${SCENE_CAM}"
  if [ -e "$TRAIN_ROOT" ] && [ "$DATASET_ROOT/meta/info.json" -nt "$TRAIN_ROOT/meta/info.json" ]; then
    echo "source dataset changed since $TRAIN_ROOT was made -> rebuilding it"
    rm -rf -- "$TRAIN_ROOT"
  fi
  if [ ! -e "$TRAIN_ROOT" ]; then
    echo "== 2-camera copy: $TRAIN_ROOT (dropping $DROP)"
    "$LAB"/.venv/bin/lerobot-edit-dataset \
      --repo_id="$DATASET_REPO_ID" --root="$DATASET_ROOT" \
      --new_repo_id="$TRAIN_REPO_ID" --new_root="$TRAIN_ROOT" \
      --operation.type=remove_feature --operation.feature_names="$DROP"
  fi
fi
RENAME="{}"
[ "$SCENE_CAM" != "scene" ] && RENAME="{\"observation.images.$SCENE_CAM\": \"observation.images.scene\"}"

# ── 2. prepared base with this dataset's normalisation ──────────────────────
read -r EPISODES FRAMES < <($PY -c "import json,sys;i=json.load(open(sys.argv[1]+'/meta/info.json'));print(i['total_episodes'],i['total_frames'])" "$TRAIN_ROOT")
# BASE_DIR=... reuses an existing base: its statistics come from joints and actions
# only, so any camera copy of the same episodes shares it (and skips the gated download).
BASE_DIR="${BASE_DIR:-outputs/flux3_bases/${NAME}_${EPISODES}ep_${FRAMES}f}"
if [ ! -e "$BASE_DIR" ]; then
  echo "== prepared base: $BASE_DIR"
  $PY "$LAB"/training/flux/prepare_base.py --dataset-root "$TRAIN_ROOT" --out "$BASE_DIR"
else
  echo "== prepared base exists, reusing: $BASE_DIR"
fi

# ── 3. train ────────────────────────────────────────────────────────────────
echo
echo "=== FLUX 3 Action LoRA ==="
echo "  dataset    : $TRAIN_REPO_ID  ($TRAIN_ROOT, $EPISODES episodes, $FRAMES frames)"
echo "  cameras    : $SCENE_CAM -> scene, wrist -> wrist"
echo "  base       : $BASE_DIR  (normalised with this dataset's ranges)"
echo "  batch      : $BATCH_SIZE x $ACCUM accumulation = $((BATCH_SIZE * ACCUM)) per update"
echo "  steps      : $STEPS ($((STEPS / ACCUM)) updates, ~$(( STEPS * BATCH_SIZE / FRAMES )) passes), checkpoint every $SAVE_FREQ"
echo "  eval_split : $EVAL_SPLIT"
echo "  output     : $OUTPUT_DIR"
echo "=========================="

CMD=("$LAB"/.venv/bin/lerobot-train
  --config_path=examples/flux3/lora.json
  --policy.path="$BASE_DIR"
  --policy.device=cuda
  --dataset.repo_id="$TRAIN_REPO_ID"
  --dataset.root="$TRAIN_ROOT"
  --dataset.eval_split="$EVAL_SPLIT"
  --rename_map="$RENAME"
  --batch_size="$BATCH_SIZE"
  --steps="$STEPS"
  --save_freq="$SAVE_FREQ"
  --eval_steps="$EVAL_STEPS"
  --job_name="$(basename "$OUTPUT_DIR")"
  --output_dir="$OUTPUT_DIR")

if [ -n "${DRY_RUN:-}" ]; then
  echo "DRY_RUN -- would run:"; printf '  %q \\\n' "${CMD[@]}"; echo; exit 0
fi
exec "${CMD[@]}"
