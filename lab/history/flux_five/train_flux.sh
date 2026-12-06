#!/usr/bin/env bash
# ============================================================================
#  TRAIN a FLUX 3 Action LoRA on the WORKSTATION (RTX PRO 6000), starting from
#  the official black-forest-labs/flux-3-action-so101 checkpoint.
#
#      bash ee/train_flux.sh [DATASET_REPO_ID] [DATASET_ROOT] [STEPS]
#      bash ee/train_flux.sh sari-abdan/vial-flux5 data/vial-flux5 3000
#
#  Cameras: the checkpoint takes exactly two, 'scene' + 'wrist'. The dataset is
#  recorded with left/right/top/wrist; SCENE_CAM (default left) picks which side
#  cam plays 'scene'. The others are NOT fed to the model, but lerobot would
#  still decode every camera's history for every sample, so a 2-camera copy is
#  made first:  <DATASET_ROOT>_2cam_<SCENE_CAM>  (rebuilt automatically when the
#  source dataset changes, e.g. after appending episodes).
#  SCENE_CAM=right bash ee/train_flux.sh ...   -> right+wrist ablation
#
#  STEPS are MICROsteps: gradient accumulation is 4 (examples/flux3/lora.json),
#  so 3000 steps = 750 optimizer updates at effective batch 8. STEPS and
#  SAVE_FREQ must stay divisible by 4.
#
#  Checkpoints land in $OUTPUT_DIR/checkpoints/<step>/ and .../last/:
#    pretrained_model      raw LoRA weights (also what --resume uses)
#    pretrained_model_ema  EMA LoRA weights -- try both on the arm
#  lerobot-train refuses to reuse an existing OUTPUT_DIR: pick a new one per run.
#
#  Env overrides: SCENE_CAM OUTPUT_DIR BATCH_SIZE SAVE_FREQ EVAL_SPLIT
#    EVAL_SPLIT=0 (default) trains on every episode -- with 5 episodes the
#    preset's 0.2 would hold one out just for a val-loss curve.
# ============================================================================
set -euo pipefail
cd "$(dirname "$0")/.."

DATASET_REPO_ID="${1:-sari-abdan/vial-flux5}"
DATASET_ROOT="${2:-data/vial-flux5}"
DATASET_ROOT="${DATASET_ROOT%/}"
STEPS="${3:-3000}"
SCENE_CAM="${SCENE_CAM:-left}"
BATCH_SIZE="${BATCH_SIZE:-2}"
SAVE_FREQ="${SAVE_FREQ:-500}"
EVAL_SPLIT="${EVAL_SPLIT:-0}"
OUTPUT_DIR="${OUTPUT_DIR:-outputs/flux3_lora_$(basename "$DATASET_ROOT")_${SCENE_CAM}}"

# eval_steps > 0 with eval_split 0 is rejected by TrainPipelineConfig
if [ "$EVAL_SPLIT" = "0" ]; then EVAL_STEPS=0; else EVAL_STEPS="$SAVE_FREQ"; fi

[ -f "$DATASET_ROOT/meta/info.json" ] || { echo "no dataset at $DATASET_ROOT -- record it first (ee/record_ws.sh)"; exit 1; }
[ -e "$OUTPUT_DIR" ] && { echo "$OUTPUT_DIR already exists -- set OUTPUT_DIR=... or resume it"; exit 1; }

# image keys to drop = every camera except the scene cam and the wrist
DROP=$(.venv/bin/python - "$DATASET_ROOT" "$SCENE_CAM" <<'PYEOF'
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
  # derived copy is stale if the source was appended/edited after it was made
  if [ -e "$TRAIN_ROOT" ] && [ "$DATASET_ROOT/meta/info.json" -nt "$TRAIN_ROOT/meta/info.json" ]; then
    echo "source dataset changed since $TRAIN_ROOT was made -> rebuilding it"
    rm -rf -- "$TRAIN_ROOT"
  fi
  if [ ! -e "$TRAIN_ROOT" ]; then
    echo "making 2-camera training copy $TRAIN_ROOT (dropping $DROP)"
    .venv/bin/lerobot-edit-dataset \
      --repo_id="$DATASET_REPO_ID" --root="$DATASET_ROOT" \
      --new_repo_id="$TRAIN_REPO_ID" --new_root="$TRAIN_ROOT" \
      --operation.type=remove_feature --operation.feature_names="$DROP"
  fi
fi

RENAME="{}"
[ "$SCENE_CAM" != "scene" ] && RENAME="{\"observation.images.$SCENE_CAM\": \"observation.images.scene\"}"

echo "=== FLUX 3 Action SO-101 LoRA training ==="
echo "  dataset    : $TRAIN_REPO_ID  ($TRAIN_ROOT)"
echo "  episodes   : $(.venv/bin/python -c "import json,sys;print(json.load(open(sys.argv[1]+'/meta/info.json'))['total_episodes'])" "$TRAIN_ROOT")"
echo "  cameras    : $SCENE_CAM -> scene, wrist -> wrist"
echo "  steps      : $STEPS microsteps ($((STEPS / 4)) optimizer updates)"
echo "  batch      : $BATCH_SIZE x 4 accumulation"
echo "  eval_split : $EVAL_SPLIT"
echo "  output     : $OUTPUT_DIR"
echo "==========================================="

exec .venv/bin/lerobot-train \
  --config_path=examples/flux3/lora.json \
  --policy.path=black-forest-labs/flux-3-action-so101 \
  --policy.device=cuda \
  --dataset.repo_id="$TRAIN_REPO_ID" \
  --dataset.root="$TRAIN_ROOT" \
  --dataset.eval_split="$EVAL_SPLIT" \
  --rename_map="$RENAME" \
  --batch_size="$BATCH_SIZE" \
  --steps="$STEPS" \
  --save_freq="$SAVE_FREQ" \
  --eval_steps="$EVAL_STEPS" \
  --job_name="$(basename "$OUTPUT_DIR")" \
  --output_dir="$OUTPUT_DIR"
