#!/usr/bin/env bash
# How far is the pi05 training, and when does it finish?
#     bash lab/training/pi05/progress.sh                     # the newest outputs/pi05_full_*.log
#     bash lab/training/pi05/progress.sh outputs/<run>.log   # a specific run
cd "${LAB_DATA:-$HOME/lerobot}" || exit 1   # the data folder, where outputs/ is
LOG="${1:-$(ls -t outputs/pi05_full_*.log 2>/dev/null | head -1)}"
[ -f "$LOG" ] || { echo "no training log found"; exit 1; }
RUN="${LOG%.log}"
echo "run      : $RUN"
echo "service  : pi05-train is $(systemctl --user is-active pi05-train 2>/dev/null)"
BAR=$(tr '\r' '\n' < "$LOG" | grep -a "Training:" | tail -1)
if [ -z "$BAR" ]; then
  echo "progress : starting up (model + data loading takes a few minutes)"
else
  # e.g. "Training:  12%|█▏  | 1900/16000 [1:52:00<13:50:00,  3.55s/step]"
  read -r DONE TOTAL ELAPSED LEFT SPEED < <(echo "$BAR" | sed -E 's/.*\| *([0-9]+)\/([0-9]+) \[([0-9:]+)<([0-9:?]+), *([0-9.]+s\/step|[0-9.]+step\/s).*/\1 \2 \3 \4 \5/')
  to_s() { local IFS=:; local p=($1) s=0; for x in "${p[@]}"; do s=$((s * 60 + 10#$x)); done; echo $s; }
  echo "progress : step $DONE / $TOTAL  ($(( DONE * 100 / TOTAL ))%)   speed $SPEED"
  echo "time     : $ELAPSED done, $LEFT left"
  [[ "$LEFT" != *\?* ]] && echo "ETA      : $(date -d "+$(to_s "$LEFT") seconds" '+%a %d %b, %H:%M')"
fi
LOSS=$(tr '\r' '\n' < "$LOG" | grep -aoE "step:[0-9.K]+ .*loss:[0-9.]+" | tail -1 | grep -oE "step:[0-9.K]+|loss:[0-9.]+" | tr '\n' ' ')
[ -n "$LOSS" ] && echo "last log : $LOSS"
CK=$(ls "$RUN/checkpoints" 2>/dev/null | grep -E '^[0-9]+$' | tr '\n' ' ')
echo "saved    : ${CK:-no checkpoint yet}"
nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader 2>/dev/null | sed 's/^/GPU      : /'
