#!/usr/bin/env bash
# ============================================================================
#  Train pi0.5 on your SO-101 dataset -- FULL fine-tune, NOT LoRA, NOT frozen.
#
#      bash lab/training/pi05/train.sh <DATASET_REPO_ID> <DATASET_ROOT>
#      bash lab/training/pi05/train.sh sari-abdan/vial-sort-slots-100 data/vial-sort-ws100
#      DRY_RUN=1 bash lab/training/pi05/train.sh ...    # prepare + print the command only
#
#  WHAT "FULL" MEANS HERE. Two flags decide it, and both are passed explicitly:
#      --policy.freeze_vision_encoder=false   the SigLIP vision tower trains
#      --policy.train_expert_only=false       the whole VLM trains, not just the
#                                             action expert + projections
#  Every parameter gets a gradient. There is no LoRA anywhere in pi05 -- the
#  cheap mode is train_expert_only=true (what lab/history/thor/train_pi05_v5.sh used), and
#  that is deliberately NOT what this script does.
#
#  1. CAMERAS. lerobot-train feeds the policy EVERY observation.images.* in the
#     dataset and there is no CLI flag to drop one, so the camera set is chosen
#     by which dataset you point at. CAMS=all (default) trains on all five:
#       top_down     the only high-angle view; both racks + bin at once
#       wrist        close-up of the grasp, vial fills the frame mid-episode
#       left_bottom  near eye-level; the vials are LARGEST and clearest here,
#                    and which holes are occupied is readable (Sari 2026-10-15)
#       right        side view, good workspace angle
#       left_top     the operator is in every frame ON PURPOSE -- a person is
#                    usually standing there during rollouts too, so the policy
#                    should tolerate one rather than be surprised by one
#     pi05 has no camera cap: _preprocess_images loops over every VISUAL feature
#     and empty_cameras only PADS missing keys, it never truncates.
#     CAMS=top_down,wrist (etc) trains on a subset copy instead.
#     COST: peak vision activation scales with camera count (see the comment at
#     modeling_pi05.py:631) and each 224x224 image is ~256 tokens, so five
#     cameras is ~1280 image tokens per sample against 512 for two.
#  2. NO prepared base, unlike FLUX. pi05 normalises STATE and ACTION with
#     QUANTILES read from THIS dataset's meta/stats.json, so your own joint
#     ranges are used automatically and the shipped-stats problem that bit FLUX
#     cannot happen. The script hard-checks q01/q99 exist before training.
#  3. Full fine-tune from lerobot/pi05_base (ungated, already in your HF cache).
#  4. IDLE TRIM (on by default, TRIM=0 to skip). Recording starts and ends at
#     home -- keep doing that -- but the arm standing still at home is then GO
#     at an episode's start and STAY at its end, from the identical pose. The
#     policy picks from the images alone and froze at home on the real table
#     (007000: 6/11 takes, 012000: 9/11). Training therefore uses <root>_trim
#     from lab/recording/trim_idle.py: each episode runs from "arm starts moving" to
#     "vial released + 1 s". The arm hovers after placing; /reset brings it home.
#  5. NO-OPERATOR STARTS (on by default, NOOP=0 to skip). Trimming was not
#     enough: the operator leans over the robot at every episode start, so the
#     wrist camera shows a face between the jaws and left_bottom a person beside
#     the arm, and pi05 learned THAT as its GO signal (probes 2026-10-19). Training
#     then runs through lab/training/pi05/train_noop.py: home-pose start frames get their
#     wrist + left_bottom swapped for views of the arm at home with nobody there
#     (parked episode ends, plus NOOP_ROLLOUT_ROOTS = comma list of rollout
#     recordings where the arm sat at home -- not the ones probe_go.py tests on).
#     Better still: record without leaning into the wrist / left_bottom views.
#
#  MEMORY. A 3B full fine-tune is far heavier than v5's frozen-VLM run: bf16
#  weights + bf16 grads + fp32 AdamW moments is ~45 GB before activations.
#  gradient_checkpointing is ON for that reason. If it OOMs, halve BATCH_SIZE.
#  Watch `mem_gb` in the log -- it prints every LOG_FREQ steps.
#
#  OVERFITTING. This is a FULL fine-tune: all ~3B parameters move, on 100
#  episodes. That is a far higher overfit risk than v5's frozen-VLM run, so the
#  default is ~3 passes (12000 steps at batch 16), not 8. There is also NO
#  validation loss -- eval_split is 0 because every episode has a unique prompt
#  -- so the training log CANNOT tell you when it starts memorising. The only
#  detector is the robot: roll out several checkpoints and watch the HELD-OUT
#  slots (2 and 5 never appear in any training prompt). Pick by robot, not loss.
#
#  GRAD_ACCUM=N: N micro-batches of BATCH_SIZE per optimizer update. STEPS and SAVE_FREQ count
#  MICRO-batches (so is the LR schedule), so batch 8 x GRAD_ACCUM 2 x STEPS 32000 = the same
#  16000 updates at batch 16. FUSED_ADAMW=1 (needs NOOP=1): fused AdamW, see train_noop.py --
#  together they fit a 40 GB A100 (batch 16 / default AdamW does not).
#  Env: CAMS TRIM NOOP NOOP_DONOR_ROOT NOOP_ROLLOUT_ROOTS BASE STEPS SAVE_FREQ BATCH_SIZE LR OUTPUT_DIR COMPILE NUM_WORKERS
#       GRAD_ACCUM FUSED_ADAMW
#       LOG_FREQ AUGMENT DRY_RUN
# ============================================================================
set -euo pipefail
LAB="$(cd "$(dirname "$0")/../.." && pwd)"   # lab/: the code
cd "${LAB_DATA:-$HOME/lerobot}"               # the data folder: data/ and outputs/ resolve here, as before

USAGE="usage: bash lab/training/pi05/train.sh <dataset_repo_id> <dataset_root>"
DATASET_REPO_ID="${1:?$USAGE}"
DATASET_ROOT="${2:?$USAGE}"
DATASET_ROOT="${DATASET_ROOT%/}"

CAMS="${CAMS:-all}"              # "all", or a comma list e.g. top_down,wrist
TRIM="${TRIM:-1}"                # 1 = train on the idle-trimmed copy, see 4. above
NOOP="${NOOP:-1}"                # 1 = swap in no-operator views at home, see 5. above
BASE="${BASE:-lerobot/pi05_base}"
STEPS="${STEPS:-12000}"          # ~3 passes at batch 16; see OVERFITTING above
SAVE_FREQ="${SAVE_FREQ:-1000}"   # frequent, because only rollouts can pick the winner
BATCH_SIZE="${BATCH_SIZE:-8}"    # conservative for 5 cameras; raise if mem_gb allows
# 2.5e-5 is openpi's peak LR for a FULL fine-tune. v5 used 1e-4, but that was
# train_expert_only -- a frozen VLM tolerates a much hotter LR than this does.
LR="${LR:-2.5e-5}"
GRAD_ACCUM="${GRAD_ACCUM:-1}"    # micro-batches per optimizer update
if [ "${FUSED_ADAMW:-0}" = 1 ] && [ "${NOOP:-1}" != 1 ]; then
  echo "FUSED_ADAMW=1 is applied by lab/training/pi05/train_noop.py, which only runs with NOOP=1"; exit 1
fi
COMPILE="${COMPILE:-false}"      # torch.compile: faster steps, slow + fragile warmup
NUM_WORKERS="${NUM_WORKERS:-8}"
LOG_FREQ="${LOG_FREQ:-100}"
AUGMENT="${AUGMENT:-true}"       # image transforms: useful here, the data has 2 lighting regimes
CAMTAG=$([ "$CAMS" = "all" ] && echo "allcams" || echo "${CAMS//,/-}")
NAME="$(basename "$DATASET_ROOT")$([ "$TRIM" = 1 ] && echo _trim)$([ "$NOOP" = 1 ] && echo _noop)_${CAMTAG}"
OUTPUT_DIR="${OUTPUT_DIR:-outputs/pi05_full_${NAME}}"
PY="$LAB"/.venv/bin/python

[ -f "$DATASET_ROOT/meta/info.json" ] || { echo "no dataset at $DATASET_ROOT"; exit 1; }
[ -e "$OUTPUT_DIR" ] && { echo "$OUTPUT_DIR already exists -- set OUTPUT_DIR=... (lerobot-train won't reuse it)"; exit 1; }

# ── 1. camera set ───────────────────────────────────────────────────────────
TRAIN_ROOT="$DATASET_ROOT"
TRAIN_REPO_ID="$DATASET_REPO_ID"
if [ "$CAMS" = "all" ]; then
  echo "== cameras: ALL of them, training on $DATASET_ROOT as-is (no copy)"
else
  DROP=$($PY - "$DATASET_ROOT" "$CAMS" <<'PYEOF'
import json, sys
feats = json.load(open(sys.argv[1] + "/meta/info.json"))["features"]
cams = [k for k in feats if k.startswith("observation.images.")]
keep = {f"observation.images.{c.strip()}" for c in sys.argv[2].split(",") if c.strip()}
missing = sorted(keep - set(cams))
if missing:
    sys.exit(f"CAMS asks for {missing}, dataset has {sorted(cams)}")
print(json.dumps([k for k in cams if k not in keep]))
PYEOF
)
  if [ "$DROP" != "[]" ]; then
    TRAIN_ROOT="${DATASET_ROOT}_cams_${CAMTAG}"
    TRAIN_REPO_ID="${DATASET_REPO_ID}_cams_${CAMTAG}"
    if [ -e "$TRAIN_ROOT" ] && [ "$DATASET_ROOT/meta/info.json" -nt "$TRAIN_ROOT/meta/info.json" ]; then
      echo "source dataset changed since $TRAIN_ROOT was made -> rebuilding it"
      rm -rf -- "$TRAIN_ROOT"
    fi
    if [ ! -e "$TRAIN_ROOT" ]; then
      echo "== camera subset copy: $TRAIN_ROOT (dropping $DROP)"
      "$LAB"/.venv/bin/lerobot-edit-dataset \
        --repo_id="$DATASET_REPO_ID" --root="$DATASET_ROOT" \
        --new_repo_id="$TRAIN_REPO_ID" --new_root="$TRAIN_ROOT" \
        --operation.type=remove_feature --operation.feature_names="$DROP"
    else
      echo "== camera subset copy exists, reusing: $TRAIN_ROOT"
    fi
  fi
fi

# ── 1b. idle trim (metadata-only copy, videos hard-linked) ──────────────────
if [ "$TRIM" = 1 ]; then
  TRIM_ROOT="${TRAIN_ROOT}_trim"
  if [ -e "$TRIM_ROOT" ] && { [ "$TRAIN_ROOT/meta/info.json" -nt "$TRIM_ROOT/meta/info.json" ] ||
                              [ "$LAB"/recording/trim_idle.py -nt "$TRIM_ROOT/meta/info.json" ]; }; then
    echo "source dataset or trim rule changed since $TRIM_ROOT was made -> rebuilding it"
    rm -rf -- "$TRIM_ROOT"
  fi
  if [ ! -e "$TRIM_ROOT" ]; then
    echo "== idle-trimmed copy: $TRIM_ROOT"
    $PY "$LAB"/recording/trim_idle.py "$TRAIN_ROOT" "$TRIM_ROOT"
  else
    echo "== idle-trimmed copy exists, reusing: $TRIM_ROOT"
  fi
  TRAIN_ROOT="$TRIM_ROOT"
  TRAIN_REPO_ID="${TRAIN_REPO_ID}_trim"
else
  echo "== TRIM=0: using $TRAIN_ROOT as given -- it must already be trimmed, or the home pose means both GO and STAY"
fi
CAM_LIST=$($PY -c "import json,sys;f=json.load(open(sys.argv[1]+'/meta/info.json'))['features'];print(' '.join(k.replace('observation.images.','') for k in f if k.startswith('observation.images.')))" "$TRAIN_ROOT")
N_CAMS=$(echo "$CAM_LIST" | wc -w)

# ── 2. normalisation guard ──────────────────────────────────────────────────
# pi05 maps STATE and ACTION to NormalizationMode.QUANTILES. Those quantiles come
# from the dataset, not the checkpoint -- but only if meta/stats.json actually has
# q01/q99. Without them training silently normalises wrong, so fail loudly instead.
$PY - "$TRAIN_ROOT" <<'PYEOF'
import json, sys
s = json.load(open(sys.argv[1] + "/meta/stats.json"))
missing = [k for k in ("action", "observation.state")
           if not {"q01", "q99"} <= set(s.get(k, {}))]
if missing:
    sys.exit(f"meta/stats.json has no q01/q99 for {missing}. Run:\n"
             f"  lab/.venv/bin/python -m lerobot.scripts.augment_dataset_quantile_stats "
             f"--repo-id=<id>\nor train with --policy.normalization_mapping to MEAN_STD.")
for k in ("observation.state", "action"):
    lo = [round(v, 1) for v in s[k]["q01"]]
    hi = [round(v, 1) for v in s[k]["q99"]]
    print(f"   {k:18s} q01 {lo}\n   {'':18s} q99 {hi}")
PYEOF

read -r EPISODES FRAMES < <($PY -c "import json,sys;i=json.load(open(sys.argv[1]+'/meta/info.json'));print(i['total_episodes'],i['total_frames'])" "$TRAIN_ROOT")

echo
echo "=== pi0.5 FULL fine-tune (no LoRA, nothing frozen) ==="
echo "  dataset    : $TRAIN_REPO_ID  ($TRAIN_ROOT, $EPISODES episodes, $FRAMES frames)"
echo "  cameras    : $N_CAMS -- $CAM_LIST  (224x224, ~$(( N_CAMS * 256 )) image tokens/sample)"
echo "  base       : $BASE"
echo "  trains     : vision encoder YES | VLM backbone YES | action expert YES"
echo "  precision  : bfloat16, gradient checkpointing on, compile=$COMPILE"
[ "$GRAD_ACCUM" != 1 ] && echo "  grad accum : $GRAD_ACCUM -> effective batch $(( BATCH_SIZE * GRAD_ACCUM )) per update ($(( STEPS / GRAD_ACCUM )) updates)"
[ "${FUSED_ADAMW:-0}" = 1 ] && echo "  optimizer  : AdamW fused=True (same math, ~7 GiB less at the update)"
echo "  batch      : $BATCH_SIZE    lr $LR (cosine to 2.5e-6; warmup 1000 of 30000 steps, scaled down when STEPS is shorter)"
EPOCH_STEPS=$(( FRAMES / BATCH_SIZE ))
PASSES=$(awk -v s="$STEPS" -v b="$BATCH_SIZE" -v f="$FRAMES" 'BEGIN{printf "%.1f", s*b/f}')
echo "  steps      : $STEPS = ${PASSES} passes (1 pass = $EPOCH_STEPS steps at batch $BATCH_SIZE), checkpoint every $SAVE_FREQ"
echo "  normalise  : QUANTILES from this dataset's own q01/q99 (printed above)"
echo "  eval_split : 0 (every episode has a unique prompt, so a split would hold out everything)"
echo "  output     : $OUTPUT_DIR"
if [ "$NOOP" = 1 ]; then
  echo "  no-operator: wrist+left_bottom swapped on home starts; donors ${NOOP_DONOR_ROOT:-$DATASET_ROOT}${NOOP_ROLLOUT_ROOTS:+ + $NOOP_ROLLOUT_ROOTS}"
fi
echo "======================================================"
echo

TRAIN_BIN=("$LAB"/.venv/bin/lerobot-train)
if [ "$NOOP" = 1 ]; then
  # donors need the parked episode ends: pass the UNTRIMMED source when DATASET_ROOT is a prebuilt trimmed copy
  export NOOP_DONOR_ROOT="${NOOP_DONOR_ROOT:-$DATASET_ROOT}" NOOP_ROLLOUT_ROOTS="${NOOP_ROLLOUT_ROOTS:-}"
  TRAIN_BIN=("$LAB"/.venv/bin/python "$LAB"/training/pi05/train_noop.py)
fi
CMD=("${TRAIN_BIN[@]}"
  --dataset.repo_id="$TRAIN_REPO_ID"
  --dataset.root="$TRAIN_ROOT"
  --dataset.image_transforms.enable="$AUGMENT"
  --policy.type=pi05
  --policy.pretrained_path="$BASE"
  --policy.device=cuda
  --policy.dtype=bfloat16
  --policy.push_to_hub=false
  --policy.freeze_vision_encoder=false
  --policy.train_expert_only=false
  --policy.gradient_checkpointing=true
  --policy.compile_model="$COMPILE"
  --policy.optimizer_lr="$LR"
  --policy.chunk_size=50
  --policy.n_action_steps=50
  --batch_size="$BATCH_SIZE"
  --num_workers="$NUM_WORKERS"
  --steps="$STEPS"
  --save_freq="$SAVE_FREQ"
  --log_freq="$LOG_FREQ"
  --job_name="$(basename "$OUTPUT_DIR")"
  --output_dir="$OUTPUT_DIR")
[ "$GRAD_ACCUM" != 1 ] && CMD+=(--accelerator.gradient_accumulation.steps="$GRAD_ACCUM")

if [ -n "${DRY_RUN:-}" ]; then
  echo "DRY_RUN -- would run:"; printf '  %q \\\n' "${CMD[@]}"; echo; exit 0
fi
exec "${CMD[@]}"
