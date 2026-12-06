#!/usr/bin/env bash
# ============================================================================
#  CONTRASTIVE vial-sort recording -- ONE TRIPLET at a time (3 episodes, one layout).
#  Reads lab/recording/sheets/SORT_SHEET_WS_CONTRAST.txt and always records the NEXT missing sheet
#  episodes, so every recorded episode has a fixed sheet number -- lab/recording/relabel_prompts.py
#  takes each prompt from the sheet by that number. Same command every time:
#
#     bash lab/recording/record_contrast.sh             # next run (or the rest of a stopped one)
#     bash lab/recording/record_contrast.sh 18          # the same, but stops unless run 18 IS next
#     bash lab/recording/record_contrast.sh --show      # print the next run's scene, no robot
#     bash lab/recording/record_contrast.sh --show 26   # print run 26
#     TEST=1 bash lab/recording/record_contrast.sh      # throwaway check into data/_depth_test, not logged
#
#  ONE RUN = set the vials ONCE as shown, then
#     episode 1: from HOME, move the * vial to the 1st destination, back to HOME -> (save)
#                (as in ws100: 96/100 end within 10 deg of their start. lab/recording/trim_idle.py
#                needs that end to find the let-go, then cuts the way home off)
#     reset    : put that vial back in its * slot (by hand is fine), hands out of
#                view  -> (end the reset; the next episode starts recording at once)
#     episode 2: same vial, 2nd destination; reset the same way; episode 3.
#  The script exits after each run: set the next layout, run it again.
#
#  WHERE IT GOES (plan: ee/PLAN_CONTRAST.md, 3 Nov update). Two datasets, local until
#  they are uploaded to Hugging Face; vial-sort-ws100 is never touched:
#     runs 01-17  sheet ep 000-050  28 Oct, 5 RGB cams      data/vial-sort-ws-contrast
#     runs 18-50  sheet ep 051-149  from 3 Nov, + depth     data/vial-sort-ws-contrast-depth  (default)
#  A dataset's features are fixed when it is created, so the depth episodes cannot go
#  into the first one: dataset ep d of the depth set = sheet ep BASE+d (BASE=51).
#  For training the depth stream is removed from a copy, and the parts are merged after
#  ws100 ep 000-069 (runs 1-14), so sheet ep N = merged ep OLD_KEEP+N (051 -> 121); the
#  screen shows both numbers. Every run is logged in lab/recording/sheets/RECORDING_LOG_CONTRAST.csv
#  (dataset, dataset eps, sheet eps, merged eps), and the merge writes
#  meta/episode_sources.csv, so the new episodes stay marked after the merge.
#
#  The label recorded is the run's SOURCE only (one label per lerobot-record call);
#  afterwards relabel_prompts.py --sheet writes every episode's full prompt.
#
#  Controls:  ->   episode done (save)  /  end the reset early
#             <-   redo this episode
#             ESC  stop -- ONLY during a reset: ESC inside an episode SAVES the half
#                  episode (lerobot_record.py saves whatever the loop recorded)
#  Streams: the 5 RGB cameras of ws100 + observation.images.rs_depth (the D435i depth,
#  the same unit as left_bottom; 12-bit lossless) = 6, at 30 fps. SKIP_CAMS=rs turns depth
#  off -- only for a dataset recorded without it (the camera set is checked against the
#  dataset before recording). The BIN is taped at mid-down; it does NOT move.
#
#  Env overrides: REPO_ID ROOT BASE TARGET OLD_KEEP EPISODE_TIME RESET_TIME DISPLAY_DATA
#                 SKIP_CAMS LOG TEST
# ============================================================================
set -euo pipefail
LAB="$(cd "$(dirname "$0")/.." && pwd)"     # lab/: the code
cd "${LAB_DATA:-$HOME/lerobot}"             # the data folder: data/ and outputs/ resolve here, as before

SHEET="$LAB"/recording/sheets/SORT_SHEET_WS_CONTRAST.txt
FIRST_ROOT="$PWD/data/vial-sort-ws-contrast"      # runs 01-17, recorded 28 Oct without depth
if [ "${TEST:-0}" = 1 ]; then
  REPO_ID="${REPO_ID:-sari-abdan/depth-test}"
  ROOT="${ROOT:-$PWD/data/_depth_test}"
  LOG="${LOG:-/dev/null}"
  TARGET="${TARGET:-999}"
fi
LOG="${LOG:-$LAB/recording/sheets/RECORDING_LOG_CONTRAST.csv}"
REPO_ID="${REPO_ID:-sari-abdan/vial-sort-ws-contrast-depth}"
ROOT="${ROOT:-$PWD/data/vial-sort-ws-contrast-depth}"
# Sheet episodes recorded before this dataset = the 51 in FIRST_ROOT (0 for FIRST_ROOT itself).
if [ "$(realpath -m "$ROOT")" = "$(realpath -m "$FIRST_ROOT")" ]; then BASE=0; fi
BASE="${BASE:-51}"
# 3 Nov: finish the sheet = 150 sheet episodes (runs 01-50); with ws100's 70 that is 220.
TARGET="${TARGET:-150}"
# ws100 episodes the merge puts in front of these (runs 1-14) -> merged numbers on screen
OLD_KEEP="${OLD_KEEP:-70}"
# ws100 ran at 30 s and 4 of its episodes hit the cap before reaching home; -> ends early.
EPISODE_TIME="${EPISODE_TIME:-45}"
# Putting the vial back by hand, as ws100's 15 s; -> ends it early, <- redoes the episode.
RESET_TIME="${RESET_TIME:-15}"
FPS=30          # as ws100; lerobot_record.py raises if loop and dataset rate differ
PER_RUN=3
USAGE="usage: bash lab/recording/record_contrast.sh [run] [--show]"
# `-` not `:-`: depth ON unless SKIP_CAMS names rs (an empty SKIP_CAMS= skips nothing).
SKIP_CAMS="${SKIP_CAMS-}"
case ",${SKIP_CAMS// /}," in *,rs,*) DEPTH="off (SKIP_CAMS=rs)" ;; *) DEPTH="ON (rs_depth)" ;; esac

[ -f "$SHEET" ] || { echo "ERROR: no sheet at $SHEET -- run: lab/.venv/bin/python lab/recording/gen_sort_sheet_contrast.py"; exit 1; }
TOTAL_RUNS=$(grep -cE '^RUN ' "$SHEET")
TOTAL_EPS=$((TOTAL_RUNS * PER_RUN))

SHOW=""
WANT=""
for arg in "$@"; do
  case "$arg" in
    --show) SHOW=1 ;;
    ""|*[!0-9]*) echo "$USAGE"; exit 1 ;;
    *) [ -z "$WANT" ] || { echo "$USAGE"; exit 1; }; WANT=$((10#$arg)) ;;
  esac
done

n_episodes() {
  "$LAB"/.venv/bin/python -c "import json,sys;print(json.load(open(sys.argv[1]+'/meta/info.json'))['total_episodes'])" "$1"
}
[ $((BASE % PER_RUN)) -eq 0 ] || { echo "ERROR: BASE=$BASE is not a whole number of runs ($PER_RUN episodes each)"; exit 1; }
if [ "$BASE" -gt 0 ] && [ -e "$FIRST_ROOT" ]; then
  N_FIRST=$(n_episodes "$FIRST_ROOT") || { echo "ERROR: can't read $FIRST_ROOT/meta/info.json"; exit 1; }
  [ "$N_FIRST" -eq "$BASE" ] || {
    echo "ERROR: BASE=$BASE, but $FIRST_ROOT has $N_FIRST episodes -- the sheet numbers would be off. Ask Claude."; exit 1; }
fi
D_HAVE=0
if [ -e "$ROOT" ]; then
  D_HAVE=$(n_episodes "$ROOT") || { echo "ERROR: $ROOT exists but its meta/info.json can't be read"; exit 1; }
fi
HAVE=$((BASE + D_HAVE))         # sheet episodes recorded so far, both datasets
NEXT=$((HAVE / PER_RUN + 1))

if [ -n "$SHOW" ]; then
  RUN_N="${WANT:-$NEXT}"
else
  if [ "$NEXT" -gt "$TOTAL_RUNS" ]; then
    echo "all $TOTAL_RUNS runs ($TOTAL_EPS episodes) are recorded"; exit 0
  fi
  if [ "$HAVE" -ge "$TARGET" ]; then
    echo "the target of $TARGET sheet episodes is reached -- nothing to record."
    echo "to record further runs on purpose:  TARGET=$TOTAL_EPS bash lab/recording/record_contrast.sh"
    exit 0
  fi
  if [ -n "$WANT" ] && [ "$WANT" -ne "$NEXT" ]; then
    printf 'ERROR: run %02d is not next. %d sheet episodes are recorded, so run %02d is next.\n' \
      "$WANT" "$HAVE" "$NEXT"
    echo "       Recording out of order would put the dataset and the sheet out of step."
    echo "       Run:  bash lab/recording/record_contrast.sh        (to redo a saved run, ask Claude first)"
    exit 1
  fi
  RUN_N=$NEXT
fi
[ "$RUN_N" -ge 1 ] && [ "$RUN_N" -le "$TOTAL_RUNS" ] || { echo "ERROR: run $RUN_N out of range 1-$TOTAL_RUNS"; exit 1; }

run_tag() { printf 'RUN %02d/%02d' "$1" "$TOTAL_RUNS"; }
sitting() { grep -m1 "^$(run_tag "$1")" "$SHEET" | grep -oE 'SITTING [0-9]+' || true; }
RUN_TAG=$(run_tag "$RUN_N")
SIT=$(sitting "$RUN_N")
LABEL=$(grep -m1 "^$RUN_TAG" "$SHEET" | sed 's/.*"\(.*\)".*/\1/')
[ -n "$LABEL" ] || { echo "ERROR: '$RUN_TAG' not found in $SHEET"; exit 1; }
mapfile -t EPS < <(awk -v tag="^$RUN_TAG" '$0 ~ tag {f=1; next} /^RUN /{f=0} f && /ep [0-9]/' "$SHEET")
[ "${#EPS[@]}" -eq "$PER_RUN" ] || { echo "ERROR: $RUN_TAG has ${#EPS[@]} episode lines, expected $PER_RUN"; exit 1; }
EP0=$(( (RUN_N - 1) * PER_RUN ))       # sheet numbers
EP_LAST=$((EP0 + PER_RUN - 1))
FIRST=$(( HAVE > EP0 ? (HAVE < EP0 + PER_RUN ? HAVE - EP0 : PER_RUN) : 0 ))   # already recorded

echo "============================================================"
[ "${TEST:-0}" = 1 ] && echo " TEST RECORDING into $ROOT -- not logged. Record ONE episode, press ESC during
 the reset that follows (that saves it and stops), then tell Claude. Deleted afterwards." \
  && echo "------------------------------------------------------------"
printf ' %s   sheet ep %03d-%03d   (= %03d-%03d merged)   %s\n' \
  "$RUN_TAG" "$EP0" "$EP_LAST" "$((OLD_KEEP + EP0))" "$((OLD_KEEP + EP_LAST))" "$SIT"
if [ "$EP0" -lt "$BASE" ]; then
  echo " dataset: recorded 28 Oct in $(basename "$FIRST_ROOT")"
else
  echo " depth: $DEPTH"
fi
echo " label: \"$LABEL\""
printf ' recorded so far: %d   target: %d (runs 01-%02d)\n' "$HAVE" "$TARGET" "$(( (TARGET + PER_RUN - 1) / PER_RUN ))"
echo "------------------------------------------------------------"
if [ "$RUN_N" -gt 1 ] && [ "$SIT" != "$(sitting $((RUN_N - 1)))" ]; then
  echo " >> $SIT STARTS HERE: same tape and lamps, blinds closed. Check the cameras first:"
  echo "    lab/.venv/bin/python lab/rig/ws_cams.py snap"
  echo "------------------------------------------------------------"
fi
echo " set the vials ONCE, like this (slot 1 = nearest the arm):"
echo "     ${EPS[0]}" | sed 's/.*| L:/     L:/; s/ | ->.*//'
echo
echo " episode: HOME -> grasp the * vial -> destination -> back HOME, then  ->"
echo " reset  : vial back in its * slot (hand is fine), hands out of view, then  ->"
for k in 0 1 2; do
  DEST=${EPS[$k]##*-> }
  if [ "$((EP0 + k))" -lt "$HAVE" ]; then MARK="(recorded)"; else MARK=""; fi
  printf '     episode %d  (ep %03d = %03d merged)  ->  %-12s %s\n' \
    "$((k + 1))" "$((EP0 + k))" "$((OLD_KEEP + EP0 + k))" "$DEST" "$MARK"
done
echo "============================================================"
if [ -z "$SHOW" ] && [ "$FIRST" -gt 0 ]; then
  echo " this run was stopped after $FIRST episode(s): the layout must still be as above;"
  echo " recording episodes $((FIRST + 1))-$PER_RUN only."
  echo "------------------------------------------------------------"
fi

[ -n "$SHOW" ] && exit 0

source "$LAB"/rig/ws_devices.sh
echo "devices:"; ws_check_devices || { echo "-> aborting"; exit 1; }
echo

# The streams these cameras make (an RGB camera -> <name>, a depth one -> <name>_depth)
# must be the dataset's, or --resume fails half-way into the first episode.
STREAMS=$("$LAB"/.venv/bin/python - "$CAMS" "$ROOT" <<'PY'
import json, sys
from pathlib import Path
cams, root = json.loads(sys.argv[1]), Path(sys.argv[2])
want = sorted([f"observation.images.{n}" for n, c in cams.items() if c.get("use_rgb", True) is not False] +
              [f"observation.images.{n}_depth" for n, c in cams.items() if c.get("use_depth")])
if (root / "meta/info.json").exists():
    have = sorted(k for k in json.load(open(root / "meta/info.json"))["features"] if k.startswith("observation.images."))
    if have != want:
        sys.exit(f"ERROR: the cameras make {want}\n       but {root.name} has {have}.\n"
                 f"       (depth on/off must match the dataset: SKIP_CAMS=rs only for one without depth)")
print(len(want))
PY
) || exit 1
echo "  streams: $STREAMS   (depth $DEPTH)"

RESUME_FLAG=""
if [ -e "$ROOT" ]; then
  RESUME_FLAG="--resume=true"
  echo "  appending to $(basename "$ROOT")"
else
  echo "  creating a NEW dataset at $ROOT"
fi
echo

# display_data off: the rerun viewer rendering five live feeds was the cause of every
# "loop slower than target" warning (see lab/recording/record_sort_ws.sh).
# The INT trap lets Ctrl-C stop lerobot-record but still run the check and the log below.
trap 'true' INT
RC=0
# terminal shows the SHEET episode number ("Recording episode 57"), not the depth set's own 0-based index
LEROBOT_EPISODE_OFFSET=$BASE "$LAB"/.venv/bin/lerobot-record \
  --robot.type=so101_follower --robot.port="$FOLLOWER" --robot.id=so_follower \
  --robot.calibration_dir="$CALIB_FOLLOWER" \
  --robot.cameras="$CAMS" \
  --teleop.type=so101_leader --teleop.port="$LEADER" --teleop.id=so_leader \
  --teleop.calibration_dir="$CALIB_LEADER" \
  --dataset.fps="$FPS" \
  --dataset.repo_id="$REPO_ID" \
  --dataset.root="$ROOT" \
  --dataset.num_episodes="$((PER_RUN - FIRST))" \
  --dataset.episode_time_s="$EPISODE_TIME" \
  --dataset.reset_time_s="$RESET_TIME" \
  --dataset.push_to_hub=False \
  --dataset.single_task="$LABEL" \
  --dataset.streaming_encoding=false \
  --dataset.encoder_threads=2 \
  --dataset.num_image_writer_threads_per_camera=2 \
  --display_data="${DISPLAY_DATA:-false}" \
  $RESUME_FLAG || RC=$?
trap - INT

# ── post-run check + log ───────────────────────────────────────────────────
echo
echo "=================== AFTER $RUN_TAG ==================="
if [ "$RC" -eq 134 ]; then
  echo "lerobot-record exited with code 134: the known abort at exit (torch + pyarrow), AFTER saving."
  echo "The check below shows what was saved."
elif [ "$RC" -ne 0 ]; then
  echo "lerobot-record exited with code $RC"
fi
[ -f "$ROOT/meta/info.json" ] || { echo "nothing was saved ($ROOT has no dataset yet)"; exit 1; }
NOW=$("$LAB"/.venv/bin/python - "$ROOT" "$EP0" "$HAVE" "$FPS" "$LOG" "$RUN_N" "$SIT" "$LABEL" "$OLD_KEEP" "$BASE" "$STREAMS" <<'PY'
import csv, json, sys, time
from pathlib import Path
import pandas as pd
root, ep0, have, fps, log, run, sit, label, old, base, expect = sys.argv[1:]
root, ep0, have, fps, old, base, expect = Path(root), int(ep0), int(have), int(fps), int(old), int(base), int(expect)
info = json.load(open(root / "meta/info.json"))
streams = [k for k in info["features"] if k.startswith("observation.images.")]
print(f"image streams : {len(streams)}" + ("" if len(streams) == expect else f"   >>> WARNING: expected {expect} <<<"),
      file=sys.stderr)
depth = [k.split(".")[-1] for k in streams if k.endswith("_depth")]
print(f"depth         : {', '.join(depth) if depth else 'none'}", file=sys.stderr)
eps = pd.concat(pd.read_parquet(f, columns=["episode_index", "length"])
                for f in sorted(root.glob("meta/episodes/chunk-*/file-*.parquet")))
eps = eps.sort_values("episode_index")
for _, e in eps[eps.episode_index >= ep0 - base].iterrows():
    s, n = e.length / fps, base + e.episode_index          # n = sheet number
    warn = "   >>> SHORT -- ESC inside an episode? tell Claude before the next run <<<" if s < 5 else ""
    print(f"   ep {n:03d} (= {old + n:03d} merged): {s:5.1f} s{warn}",
          file=sys.stderr)
now = base + int(info["total_episodes"])                  # sheet episodes recorded, both datasets
new = eps[eps.episode_index >= have - base]
if len(new):   # one line per call: these episodes, when, and where they land after the merge
    first, last = int(new.episode_index.min()), int(new.episode_index.max())
    log = Path(log)
    fresh = not log.exists()
    with open(log, "a", newline="") as f:
        w = csv.writer(f)
        if fresh:
            w.writerow(["recorded_at", "run", "sitting", "dataset", "dataset_eps", "sheet_eps", "merged_eps",
                        "label", "lengths_s"])
        w.writerow([time.strftime("%Y-%m-%d %H:%M:%S"), run, sit, root.name,
                    f"{first:03d}-{last:03d}", f"{base + first:03d}-{base + last:03d}",
                    f"{old + base + first:03d}-{old + base + last:03d}", label,
                    " ".join(f"{l / fps:.1f}" for l in new.length)])
    print(f"logged        : {log} ({len(new)} episode(s))", file=sys.stderr)
print(now)
PY
)
echo "total: $NOW of $TARGET sheet episodes recorded"
du -sh "$ROOT" 2>/dev/null | awk '{print "on disk       : " $1}'
echo
if [ "$NOW" -ge "$TARGET" ]; then
  echo "TARGET OF $TARGET REACHED -- stop recording here."
  printf 'Sheet ep 000-%03d are recorded; merged after ws100 ep 000-%03d they become %03d-%03d.\n' \
    "$((NOW - 1))" "$((OLD_KEEP - 1))" "$OLD_KEEP" "$((OLD_KEEP + NOW - 1))"
  echo "Next:  bash lab/recording/build_ws220.sh     (relabel + merge -> data/vial-sort-ws220_canon, CPU only)"
  echo "then:  bash lab/publishing/push_hf.sh <dir>     and   bash lab/training/train_menu.sh"
elif [ $((NOW % PER_RUN)) -ne 0 ]; then
  echo "run stopped part-way: keep the layout, run the same command to finish it:"
  echo "    $([ "${TEST:-0}" = 1 ] && echo 'TEST=1 ')bash lab/recording/record_contrast.sh"
else
  echo "next: set the next layout, then   bash lab/recording/record_contrast.sh"
  echo "      (look first:                bash lab/recording/record_contrast.sh --show)"
fi
echo "======================================================"
exit "$RC"
