#!/usr/bin/env bash
# Progress of the pi05 trainings on the TU Clausthal cluster -- run it HERE, on the workstation.
#     bash lab/training/cluster/progress_cluster.sh        # both runs: B (from base12k) and A (from pi05_base)
#     bash lab/training/cluster/progress_cluster.sh a      # only A        (b = only B)
# Per run: queue state, current step, speed, time left, ETA, saved checkpoints, and the chain log
# (one line per job start / checkpoint / hand-over). At the end: who holds the two A100s.
B="pi05-b:outputs/pi05_full_vial-sort-ws220_canon_ft012000_v2:16000"
A="pi05-a:outputs/pi05_full_vial-sort-ws220_canon_base16k:16000"
case "${1:-}" in a|A) SPECS="$A" ;; b|B) SPECS="$B" ;; *) SPECS="$B $A" ;; esac
. "$(dirname "$0")/cluster.env" 2>/dev/null || { echo "copy cluster.env.example to cluster.env, next to this script, and fill it in"; exit 1; }
exec ssh -o BatchMode=yes "$CLUSTER_SSH" "SPECS='$SPECS' GPU_NODE='$CLUSTER_GPU_NODE' bash -s" <<'EOF'
cd ~/lerobot || exit 1
for spec in $SPECS; do
  IFS=: read -r NAME RUN TOTAL <<<"$spec"
  echo "######## $(echo "${NAME#pi05-}" | tr a-z A-Z)   ($RUN)"
  echo "== queue"
  Q=$(squeue -u "$USER" -h -o "%i %T %S %R" -n "$NAME")    # (--start would hide the RUNNING job)
  if [ -z "$Q" ]; then echo "   no $NAME job queued or running"; else
    echo "$Q" | while read -r id st start reason; do
      case "$st $reason" in
        "PENDING (Dependency)") echo "   job $id = the next 12 h part; starts when the running one ends (cancelled by itself if not needed)" ;;
        PENDING*) echo "   job $id waiting $reason -- expected start $start" ;;
        RUNNING*) echo "   job $id RUNNING on $(squeue -h -j "$id" -o %N) for $(squeue -h -j "$id" -o %M) (limit $(squeue -h -j "$id" -o %l))" ;;
        *)        echo "   job $id $st" ;;
      esac
    done
  fi
  python3 - "$NAME" "$RUN" "$TOTAL" <<'PY'
import glob, os, re, sys, datetime as dt
name, run, total = sys.argv[1], sys.argv[2], int(sys.argv[3])
ck = sorted(int(os.path.basename(p)) for p in glob.glob(f"{run}/checkpoints/[0-9]*") if os.path.basename(p).isdigit())
print("== checkpoints:", " ".join(f"{c:06d}" for c in ck) if ck else "none yet")
chain = f"{run}.chain.log"
lines = open(chain).read().splitlines() if os.path.exists(chain) else []
if not lines:
    print("== training: not started yet"); sys.exit()
for l in lines[-4:]:
    print("   " + l)
if "TRAINING DONE" in lines[-1]:
    print("== DONE"); sys.exit()
m = [x for x in (re.search(r"job (\d+) chunk \d+: start at step (\d+)", l) for l in lines) if x]
if not m:
    sys.exit()
job, start = m[-1].group(1), int(m[-1].group(2))
out = f"outputs/slurm-{name}-{job}.out"
txt = open(out, errors="replace").read() if os.path.exists(out) else ""
steps = re.findall(r"step:\S+ .*?step_s:([0-9.]+)", txt)
if not steps:
    print(f"== training: job {job} is starting up (model + data loaders, ~5 min)"); sys.exit()
loss = re.findall(r"step:\S+ .*?loss:([0-9.]+)", txt)
cur = start + 100 * len(steps)                      # lerobot logs every 100 steps
sps = sum(float(s) for s in steps[-5:]) / len(steps[-5:])
left = (total - cur) * sps
hand = max(0, -(-(total - cur) * sps // (10.8 * 3600)) - 1) * 6 * 60   # ~6 min startup per extra job
eta = dt.datetime.now() + dt.timedelta(seconds=left + hand)
print(f"== training: step ~{cur} / {total} ({100 * cur // total}%)   {sps:.2f} s/step   loss {loss[-1] if loss else '?'}")
print(f"   time left ~{left / 3600:.1f} h  ->  ETA {eta:%a %d %b, %H:%M}")
PY
  echo
done
echo "######## A100s ($GPU_NODE, 2 in total)"
USED=$(scontrol show node "$GPU_NODE" | grep -oE "AllocTRES=.*" | grep -oE "gpu:a100=[0-9]+" | cut -d= -f2)
echo "   free: $(( 2 - ${USED:-0} )) of 2"
squeue -w "$GPU_NODE" -h -o "   %u  %j  ends %e" 2>/dev/null
squeue -t PD -h -O "UserName:10,Name:30,tres-per-job:20" 2>/dev/null | grep a100 | grep -v "^$USER " | sed 's/^/   waiting: /'
EOF
