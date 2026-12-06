#!/usr/bin/env bash
# ============================================================================
#  Bound a running lerobot-train systemd unit at a target step, so a run stops
#  itself with nobody at the keyboard.
#
#      bash lab/training/pi05/stop_at.sh <unit> <logfile> <target_step> <total_steps>
#
#  Run it as its own systemd --user unit so it outlives your login and this
#  terminal, exactly like the training unit does:
#      systemd-run --user --unit=pi05-stopper --collect \
#        bash "$PWD"/lab/training/pi05/stop_at.sh \
#             pi05-train ~/lerobot/outputs/pi05_train_allcams.log 7000 12000
#
#  It waits for BOTH the checkpoint directory to exist AND the step counter to
#  move past the target. Saving is synchronous in lerobot, so the counter only
#  advances once the checkpoint is fully on disk -- that is what stops us from
#  killing the process mid-write and corrupting the very checkpoint we wanted.
# ============================================================================
set -uo pipefail

UNIT="${1:?usage: stop_at.sh <unit> <logfile> <target_step> <total_steps>}"
LOG="${2:?}"
TARGET="${3:?}"
TOTAL="${4:?}"
CKDIR="${CKDIR:-}"          # optional: dir holding <step> checkpoint folders
POLL="${POLL:-30}"

printf -v CKNAME '%06d' "$TARGET"
echo "[stop_at] $(date +%H:%M:%S) watching $UNIT; will stop it after step $TARGET of $TOTAL"

while systemctl --user is-active --quiet "$UNIT"; do
  step=$(tr '\r' '\n' < "$LOG" 2>/dev/null | grep -oE "[0-9]+/$TOTAL" | tail -1 | cut -d/ -f1)
  if [ -n "${step:-}" ] && [ "$step" -gt "$TARGET" ] 2>/dev/null; then
    # the counter is past the target, so the save that happens AT the target
    # has already completed. Confirm the directory really is there before acting.
    if [ -z "$CKDIR" ] || [ -d "$CKDIR/$CKNAME" ]; then
      echo "[stop_at] $(date +%H:%M:%S) step $step > $TARGET and checkpoint $CKNAME is written -- stopping $UNIT"
      systemctl --user stop "$UNIT"
      echo "[stop_at] $(date +%H:%M:%S) stopped. Checkpoints kept in ${CKDIR:-the output dir}."
      exit 0
    fi
    echo "[stop_at] step $step > $TARGET but $CKDIR/$CKNAME not on disk yet -- waiting for the save"
  fi
  sleep "$POLL"
done

echo "[stop_at] $(date +%H:%M:%S) $UNIT is no longer active; nothing to do."
