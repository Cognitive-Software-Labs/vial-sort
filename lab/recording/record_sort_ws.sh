#!/usr/bin/env bash
# ============================================================================
#  WORKSTATION vial-sort recording — one RUN at a time (5 episodes, one label).
#  The label is read straight out of lab/recording/sheets/SORT_SHEET_WS.txt, so a prompt can never
#  be mismatched to its scenes by hand.
#
#  THE LABEL RECORDED HERE IS THE DESTINATION ONLY ("Move a vial to position 6 of
#  the left rack."). lerobot-record takes ONE --dataset.single_task per run, but the
#  SOURCE slot changes every episode, so the real prompt cannot be written now. After
#  run 20, ONCE, lab/recording/relabel_positions.py reads the '*' and '-> DEST' off the sheet and
#  rewrites every episode to the full "move the vial from <slot> to <dest>" grammar,
#  a different paraphrase each time -- metadata only, no re-recording, no re-encode.
#  Destination-only rather than a dummy on purpose: relabel_positions cross-checks it
#  against the sheet and ABORTS if they disagree, which is the only thing that catches
#  the dataset and the sheet drifting out of order after a redo.
#
#     bash lab/recording/record_sort_ws.sh 1          # RUN 01 -> CREATES the dataset
#     bash lab/recording/record_sort_ws.sh 2          # RUN 02 -> appends (--resume=true)
#     ...                                  # 20 runs = 100 episodes
#     bash lab/recording/record_sort_ws.sh 3 --show   # print run 3's scenes, no robot
#
#  Records the FIVE RGB streams from lab/config/cameras.json:
#     top_down  left_top  left_bottom  right  wrist
#  The RealSense DEPTH entry ('rs') is SKIPPED BY DEFAULT (Sari 2026-10-14: the
#  RGB-D plan is dropped). Measured 60.5 MB/12 s episode -- 2.4x all five RGB
#  streams combined, ~71% of the dataset -- for a stream no lerobot policy can
#  consume. The entry stays in cameras.json so it can be turned back on:
#     SKIP_CAMS= bash lab/recording/record_sort_ws.sh 4      # record depth too (all six)
#     SKIP_CAMS=rs,wrist bash lab/recording/record_sort_ws.sh 4   # skip more
#
#  Controls while recording:  ->  save & next | <-  redo episode | ESC stop
#  HOME the arm before EVERY episode (use the leader; lab/history/thor/home.py needs Thor).
#
#  After each run it calls lab/recording/bin_frames.py, which pulls frame 0 of every episode
#  out of the top_down video into the data folder's ee/bin_ref/ -- that is the record of where the
#  BIN was for each block, so you never have to write the position down by hand.
#
#  Env overrides: REPO_ID ROOT EPISODES EPISODE_TIME RESET_TIME DISPLAY_DATA SHEET
# ============================================================================
set -euo pipefail
LAB="$(cd "$(dirname "$0")/.." && pwd)"     # lab/: the code
cd "${LAB_DATA:-$HOME/lerobot}"             # the data folder: data/ and outputs/ resolve here, as before

RUN_N="${1:-}"
if ! [[ "$RUN_N" =~ ^[0-9]+$ ]]; then
  echo "usage: bash lab/recording/record_sort_ws.sh <run number> [--show]"; exit 1
fi

SHEET="${SHEET:-$LAB/recording/sheets/SORT_SHEET_WS.txt}"
[ -f "$SHEET" ] || { echo "ERROR: no sheet at $SHEET -- run: lab/.venv/bin/python lab/recording/gen_sort_sheet_ws.py"; exit 1; }

REPO_ID="${REPO_ID:-sari-abdan/vial-sort-ws100}"
ROOT="${ROOT:-$PWD/data/vial-sort-ws100}"
EPISODES="${EPISODES:-5}"
EPISODE_TIME="${EPISODE_TIME:-30}"
RESET_TIME="${RESET_TIME:-15}"
# Control loop AND dataset rate -- lerobot_record.py raises if they differ.
FPS="${FPS:-30}"

TOTAL_RUNS=$(grep -cE '^RUN ' "$SHEET")
if [ "$RUN_N" -lt 1 ] || [ "$RUN_N" -gt "$TOTAL_RUNS" ]; then
  echo "ERROR: run $RUN_N out of range (sheet has $TOTAL_RUNS runs)"; exit 1
fi
RUN_TAG=$(printf 'RUN %02d/%02d' "$RUN_N" "$TOTAL_RUNS")

# ── pull this run's label + episode block out of the sheet ──────────────────
LABEL=$(grep -m1 "^$RUN_TAG" "$SHEET" | sed 's/.*"\(.*\)".*/\1/')
[ -n "$LABEL" ] || { echo "ERROR: '$RUN_TAG' not found in $SHEET"; exit 1; }

# the BIN block this run belongs to (blocks are 10 eps = 2 runs)
BLOCK_N=$(( (RUN_N - 1) / 2 + 1 ))
BIN_LINE=$(grep -m1 "$(printf '  BLOCK %02d ' "$BLOCK_N")" "$SHEET" || true)

echo "============================================================"
echo " $RUN_TAG"
echo " label: \"$LABEL\""
[ -n "$BIN_LINE" ] && echo "${BIN_LINE}"
echo "============================================================"
echo " set the vials EXACTLY like this:"
awk -v tag="^$RUN_TAG" '$0 ~ tag {f=1; next} /^RUN /{f=0} f && /ep [0-9]/' "$SHEET"
echo "------------------------------------------------------------"
if [ $(( (RUN_N - 1) % 2 )) -eq 0 ] && [ "$RUN_N" -gt 1 ]; then
  echo " >> NEW BLOCK: move the BIN to a different general AREA, and write that area"
  echo "    on BLOCK $(printf '%02d' "$BLOCK_N")'s BIN line in $SHEET -- a word or two."
  echo "    Then keep nudging it a few cm every couple of episodes during the reset;"
  echo "    those need no note, lab/recording/bin_frames.py captures frame 0 of EVERY episode."
  echo "    Keep it fully inside the top_down frame and off the rack holes."
  echo "------------------------------------------------------------"
fi

# --show = print the plan and stop (no robot, no recording)
if [ "${2:-}" = "--show" ]; then exit 0; fi

# `-` not `:-`, so an explicitly empty SKIP_CAMS= means "skip nothing".
SKIP_CAMS="${SKIP_CAMS-rs}"
source "$LAB"/rig/ws_devices.sh
echo "devices:"; ws_check_devices || { echo "-> aborting"; exit 1; }
echo

# ── resume logic: run 1 creates, everything after appends ──────────────────
RESUME_FLAG=""
if [ -e "$ROOT" ]; then
  RESUME_FLAG="--resume=true"
  HAVE=$("$LAB"/.venv/bin/python -c "import json,sys;print(json.load(open(sys.argv[1]+'/meta/info.json'))['total_episodes'])" "$ROOT" 2>/dev/null || echo "?")
  echo "  dataset exists with $HAVE episodes -> APPENDING"
  EXPECT=$(( (RUN_N - 1) * EPISODES ))
  if [ "$HAVE" != "?" ] && [ "$HAVE" -ne "$EXPECT" ]; then
    echo "  !! WARNING: expected $EXPECT episodes before $RUN_TAG, found $HAVE."
    echo "     A run was skipped or redone. Ctrl+C now if that's wrong."
    sleep 5
  fi
else
  if [ "$RUN_N" -ne 1 ]; then
    echo "  !! No dataset at $ROOT but this is run $RUN_N -- start with run 1."; exit 1
  fi
  echo "  creating a NEW dataset at $ROOT"
fi
echo

# display_data defaults to FALSE here: the rerun viewer rendering the live feeds
# was THE cause of every "loop slower than target" warning, and this rig now
# pushes SIX streams. Check framing with lab/rig/teleop_ws.sh before you record.
"$LAB"/.venv/bin/lerobot-record \
  --robot.type=so101_follower --robot.port="$FOLLOWER" --robot.id=so_follower \
  --robot.calibration_dir="$CALIB_FOLLOWER" \
  --robot.cameras="$CAMS" \
  --teleop.type=so101_leader --teleop.port="$LEADER" --teleop.id=so_leader \
  --teleop.calibration_dir="$CALIB_LEADER" \
  --dataset.fps="$FPS" \
  --dataset.repo_id="$REPO_ID" \
  --dataset.root="$ROOT" \
  --dataset.num_episodes="$EPISODES" \
  --dataset.episode_time_s="$EPISODE_TIME" \
  --dataset.reset_time_s="$RESET_TIME" \
  --dataset.push_to_hub=False \
  --dataset.single_task="$LABEL" \
  --dataset.streaming_encoding=false \
  --dataset.encoder_threads=2 \
  --dataset.num_image_writer_threads_per_camera=2 \
  --display_data="${DISPLAY_DATA:-false}" \
  $RESUME_FLAG

# ── post-run check ─────────────────────────────────────────────────────────
echo
echo "=================== AFTER $RUN_TAG ==================="
"$LAB"/.venv/bin/python - "$ROOT" <<'PY' || true
import json, sys
info = json.load(open(f"{sys.argv[1]}/meta/info.json"))
print("total episodes:", info["total_episodes"])
streams = [k for k in info["features"] if "image" in k]
for s in streams:
    print(f"   {s:34s} {tuple(info['features'][s]['shape'])}")
depth = [k for k in streams if k.endswith("_depth")]
print("depth stream  :", depth[0] if depth else "none (skipped on purpose)")
expect = 5 + (1 if depth else 0)
if len(streams) != expect:
    print(f">>> WARNING: {len(streams)} image streams, expected {expect} <<<")
PY
du -sh "$ROOT" 2>/dev/null | awk '{print "on disk       : " $1}'

# Where was the bin? Frame 0 of every episode's top_down video IS the answer, so
# pull it out now rather than relying on a hand-written note. Idempotent; writes
# the data folder's ee/bin_ref/ + an '@frames:' line under each BLOCK header in the sheet.
echo
"$LAB"/.venv/bin/python "$LAB"/recording/bin_frames.py --root "$ROOT" --sheet "$SHEET" || \
  echo "  (bin_frames.py failed -- harmless, rerun it later)"

NEXT=$((RUN_N + 1))
if [ "$NEXT" -le "$TOTAL_RUNS" ]; then
  echo "next:  bash lab/recording/record_sort_ws.sh $NEXT        (preview: ... $NEXT --show)"
else
  echo "ALL $TOTAL_RUNS RUNS DONE. Now write the real per-episode prompts -- source->dest"
  echo "grammar, per-episode paraphrases, metadata only (no re-encode). Run it ONCE:"
  echo "    lab/.venv/bin/python lab/recording/relabel_positions.py --root $ROOT \\"
  echo "        --repo-id $REPO_ID --sheet $SHEET --dry-run"
  echo "    (check the output, then re-run without --dry-run)"
fi
echo "======================================================"
