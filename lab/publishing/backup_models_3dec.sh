#!/usr/bin/env bash
# 3 Dec 2026: weights-only backups (private) of the checkpoints that had no copy on Hugging Face.
#   DRY=1 bash lab/publishing/backup_models_3dec.sh     # stage + cards only
#   systemd-run --user --unit hf-backup --collect -p WorkingDirectory=$HOME/lerobot \
#       bash -c "bash $PWD/lab/publishing/backup_models_3dec.sh > outputs/hf_backup_3dec.log 2>&1"   # from the repository root
# Safe to re-run: verified repos are re-checked, interrupted uploads resume.
set -uo pipefail
LAB="$(cd "$(dirname "$0")/.." && pwd)"     # lab/: the code
cd "${LAB_DATA:-$HOME/lerobot}"             # the data folder: data/ and outputs/ resolve here, as before
PY="$LAB"/.venv/bin/python
O=outputs
EXTRA=(); [ "${DRY:-0}" = 1 ] && EXTRA=(--dry-run)
fail=0
push() { echo; echo "=== $(date '+%H:%M:%S') $*"; "$PY" "$LAB"/publishing/backup_model_hf.py push "$@" "${EXTRA[@]}" || { echo "!! FAILED: $1"; fail=1; }; }

push $O/flux3_lora_vial-sort-ws100_left_top/checkpoints/030000 --repo vial-sort-flux3-ws100-left-top-30000 --note \
"FLUX 3 Action LoRA, the camera ablation of \`sari-abdan/vial-sort-flux3-ws100-30000\` (top_down): same 100 demonstrations, same prepared base and recipe, with the scene camera swapped from top_down to left_top (the side view that also shows the operator and the leader arm). 30,000 steps, 25-26 Oct 2026 (resumed at step 18,000). Run on the arm on 28 Oct 2026."

push $O/flux3_lora_vial-flux25_left/checkpoints/010000 --repo vial-sort-flux3-flux25-left-10000 --note \
"FLUX 3 Action LoRA on \`vial-flux25\`: 25 demonstrations of one task, cameras left (high angle) + wrist, 10,000 steps with normalisation from this dataset, 5-6 Oct 2026. On the arm (7 Oct) it ran at 15 Hz with 1.3 s freezes and the wrist camera dropped out; no success count was kept."

for s in 013000 026000; do
  [ $s = 013000 ] && half="the halfway checkpoint" || half="the final checkpoint"
  push $O/hf_stage/_isaac_export/$s --repo vial-sort-isaac05-ws212-5cam-expert-$((10#$s)) \
    --isaac-base ~/isaac/ckpt/Isaac-0.5-SO100_101_5cam/recorded_policy --note \
"Isaac 0.5 (Perceptron AI), expert-only fine-tune with all five cameras, $half. 212 of the 220 ws220 demonstrations (held out: episodes 7, 34, 61, 88, 115, 142, 169, 196), batch 12, 26,000 steps, 27-29 Nov 2026. Same recipe as \`sari-abdan/vial-sort-isaac05-ws212-expert-21000\` (2 cameras) apart from the cameras. Not evaluated offline or on the arm yet (3 Dec 2026). Before upload, base + this export was checked equal to the checkpoint, all 1616 tensors bit for bit."
done

push $O/pi05_full_vial-sort-ws220_canon_ft012000/checkpoints/004000 --repo vial-sort-pi05-ws220-b-v1-4000 \
  --variant $O/pi05_full_vial-sort-ws220_canon_ft012000/checkpoints/004000_q37 \
  --variant $O/pi05_full_vial-sort-ws220_canon_ft012000/checkpoints/004000_q37g --note \
"π0.5 'B', first try: a fine-tune of \`sari-abdan/vial-sort-pi05-ws100-canon-12000\` on the 220 ws220 demonstrations, 4,000 steps, 4 Nov 2026. lerobot's dataset merge widened the gripper's normalisation range by 36 % against the starting checkpoint, so the arm often failed to close on the vial: 14 of 35 takes failed at the grasp. Two patched copies were tested the same day: \`004000_q37\` (quantiles pinned to the starting checkpoint's, gripper and wrist_flex): 9 of 10 grasps; \`004000_q37g\` (gripper only): worse, 0 of 4. Replaced by \`sari-abdan/vial-sort-pi05-ws220-b-16000\`. Write-up: ee/ROLLOUT_ws220_ft4000_4nov.md."

BASE12K="π0.5 full fine-tune from \`lerobot/pi05_base\` on 100 demonstrations (\`vial-sort-ws100_trim_canon\`: idle start and end trimmed, one wording per move), all five cameras, 12,000 steps, 19-20 Oct 2026; step 12,000 of the same run is \`sari-abdan/vial-sort-pi05-ws100-canon-12000\`. It reads the source slot from the prompt but takes the destination from the scene, because each recording sitting used one destination (probe, 21 Oct)."
push $O/pi05_full_vial-sort-ws100_canon_base12k/checkpoints/002000 --repo vial-sort-pi05-ws100-canon-2000 --note \
"$BASE12K At step 2,000 the probe shows the same shortcut as at 12,000, so it is not overtraining."
push $O/pi05_full_vial-sort-ws100_canon_base12k/checkpoints/010000 --repo vial-sort-pi05-ws100-canon-10000 --note \
"$BASE12K On the arm on 21 Oct 2026; with \`--rtc\` it closed on the vial but never lifted it, so run it in sync mode."

push $O/train/vial-sort-pi05-v5/checkpoints/030000 --repo vial-sort-pi05-v5-30000 --note \
"π0.5 v5, trained in August 2026 on \`vial-sort-v5-ee-rgb\` (150 demonstrations; cam_top, cam_side, cam_wrist; end-effector actions), 30,000 steps from \`lerobot/pi05_base\`. Steps 8,000, 12,000 and 16,000 of this run are public as \`sari-abdan/vial-sort-pi05-v5-<step>\`."

echo; echo "=== $(date '+%H:%M:%S') done, $([ $fail = 0 ] && echo 'all OK' || echo 'SOME FAILED: run again')"
exit $fail
