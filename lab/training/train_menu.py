"""Training menu: pick the model, then the dataset folder, then the recipe; it shows the
command and starts the GPU job only after you type y.

    bash lab/training/train_menu.sh

Models (what each one is fed):
  pi05   RGB only. A dataset with depth is fine: train.sh gets CAMS=<the RGB cameras>
         and trains on a copy without rs_depth.
  FLUX   RGB only: one scene camera + wrist (lab/training/flux/train.sh drops the rest, depth too).
  depth  RGB + depth: PLACEHOLDER. No depth model is set up yet; picking it lists the
         depth datasets and stops. When one is chosen it gets an entry in DEPTH_MODELS.

The job runs as a systemd --user unit (pi05-train / flux-train): it survives closing the
terminal and logging out, and logs to <output dir>.log. Refuses to start while
lerobot-record or a rollout runs, or another training is on the GPU.

    DRY=1 bash lab/training/train_menu.sh     walk through the menu and the checks, never starts anything
"""
import json
import os
import re
import shlex
import subprocess
import sys
import time
from pathlib import Path

import pandas as pd

LAB = Path(__file__).resolve().parents[1]
REPO = Path(os.environ.get("LAB_DATA", Path.home() / "lerobot")).expanduser()  # the data folder, with data/ and outputs/
os.chdir(REPO)
DRY = os.environ.get("DRY") == "1"
HF = "sari-abdan"
DEPTH = "observation.images.rs_depth"
BASE12K = "outputs/pi05_full_vial-sort-ws100_canon_base12k/checkpoints/012000/pretrained_model"
NOOP_ROLLOUT_ROOTS = ("outputs/pi05_rollouts/007000_20261016_122204,outputs/pi05_rollouts/012000_20261019_132219,"
                      "outputs/pi05_rollouts/009000_20261019_152150")
CANON = re.compile(r"Move the vial from position \d of the (left|right) rack to "
                   r"(slot \d of the (left|right) rack|the bin)\.")
SOURCE_ONLY = re.compile(r"Move the vial from position \d of the (left|right) rack\.")
# pi05 recipes. s_per_step measured: base12k 3.44 s/step at batch 16 (19-20 Oct).
PI05 = {
    "B": dict(title="fine-tune base12k step 12000 (the plan's next run)", base=BASE12K, steps=4000,
              save=500, lr="1e-5", tag="ft012000"),
    "A": dict(title="from pi05_base (the base12k recipe)", base="lerobot/pi05_base", steps=12000,
              save=1000, lr="2.5e-5", tag="base{k}k"),
}
DEPTH_MODELS = {}   # placeholder: name -> recipe, once a depth model is chosen


def ask(prompt, choices, default=None):
    while True:
        try:
            got = input(f"{prompt}{f' [{default}]' if default else ''}: ").strip() or (default or "")
        except (EOFError, KeyboardInterrupt):
            print("\ncancelled, nothing started")
            sys.exit(1)
        if choices is None or got in choices:
            return got
        print(f"   type one of: {', '.join(choices)}")


def ask_int(prompt, default, multiple):
    while True:
        got = ask(prompt, None, str(default))
        if got.isdigit() and int(got) > 0 and int(got) % multiple == 0:
            return int(got)
        print(f"   a whole number, a multiple of {multiple}")


def ps_lines(pattern):
    r = subprocess.run(["pgrep", "-af", pattern], capture_output=True, text=True)
    return [x for x in r.stdout.splitlines() if "train_menu" not in x]


def datasets():
    out = []
    for f in sorted(Path("data").glob("*/meta/info.json"), key=lambda p: -p.stat().st_mtime):
        root = f.parent.parent
        name = root.name
        if name.startswith("_") or re.search(r"_trim$|_cams_|_2cam_", name):
            continue   # backups and the copies train.sh makes by itself
        try:
            info = json.loads(f.read_text())
        except (OSError, ValueError):
            continue   # being written right now
        if info["total_episodes"] == 0:
            continue
        cams = [k.split(".")[-1] for k, v in info["features"].items()
                if k.startswith("observation.images.") and k != DEPTH and v.get("dtype") == "video"]
        try:
            tasks = list(pd.read_parquet(root / "meta/tasks.parquet").index)
        except Exception:
            tasks = []
        if tasks and all(CANON.fullmatch(t) for t in tasks):
            prompts = "canonical"
        elif tasks and all(SOURCE_ONLY.fullmatch(t) for t in tasks):
            prompts = "SOURCE ONLY"
        else:
            prompts = "other wording"
        out.append(dict(root=root, name=name, eps=info["total_episodes"], frames=info["total_frames"],
                        cams=cams, depth=DEPTH in info["features"], prompts=prompts))
    return out


def free_dir(path):
    p, i = Path(path), 2
    while p.exists() or Path(f"{p}.log").exists():
        p, i = Path(f"{path}_v{i}"), i + 1
    return str(p)


# ── state of the machine ─────────────────────────────────────────────────────
print("=== TRAIN MENU ===")
blockers = []
if ps_lines("lerobot-record"):
    blockers.append("lerobot-record is running (recording) -- no training while recording")
if ps_lines(r"rollout_logged\.py|rollout/pi05\.sh|rollout/flux\.sh|rollout_menu\.py"):
    blockers.append("a rollout is running -- no training during rollouts")
ours = ps_lines(r"lerobot-train|train_noop\.py")
if ours:
    blockers.append("another training is running:\n      " + "\n      ".join(x[:150] for x in ours))
try:
    used, total = (int(x) for x in subprocess.run(
        ["nvidia-smi", "--query-gpu=memory.used,memory.total", "--format=csv,noheader,nounits"],
        capture_output=True, text=True).stdout.split(","))
    print(f"GPU: {used / 1024:.1f} of {total / 1024:.0f} GB in use")
except Exception:
    used = 0
    print("GPU: nvidia-smi did not answer")
if blockers:
    print("\nCan't start a training now:\n  - " + "\n  - ".join(blockers))
    if not DRY:
        sys.exit(1)
    print("  (DRY=1: going on through the menu, nothing will start)")

# ── 1. model ─────────────────────────────────────────────────────────────────
print("""
Model
  1  pi05    RGB only (5 cameras; depth is never fed to it)   lab/training/pi05/train.sh
  2  FLUX    RGB only (one scene camera + wrist)              lab/training/flux/train.sh
  3  depth   RGB + depth -- placeholder, not set up yet""")
model = {"1": "pi05", "2": "flux", "3": "depth"}[ask("model", ["1", "2", "3"], "1")]

# ── 2. dataset ───────────────────────────────────────────────────────────────
ds = datasets()
if model == "depth":
    ds = [d for d in ds if d["depth"]]
    print("\nDepth model: PLACEHOLDER -- no depth model is set up yet, nothing starts.")
    print("It will train on RGB + depth from one of these:")
    for d in ds:
        print(f"   data/{d['name']:42s} {d['eps']:4d} eps  {len(d['cams'])} RGB + depth  prompts {d['prompts']}")
    print("Only runs 18-50 (99 episodes) have depth: the old 70 and the 28 Oct 51 were recorded without it.\n"
          "Use the *_canon one (prompts with the destination). Tell Claude which model, and it goes in here.")
    sys.exit(0)
print("\nDataset (data/, newest first)          eps  frames  cameras         prompts")
for i, d in enumerate(ds, 1):
    cams = f"{len(d['cams'])} RGB" + (" + depth" if d["depth"] else "")
    note = "  <- relabel first" if d["prompts"] == "SOURCE ONLY" else ""
    note += "  (depth left out)" if d["depth"] else ""
    print(f"  {i:2d}  {d['name']:32s} {d['eps']:4d} {d['frames']:7d}  {cams:15s} {d['prompts']}{note}")
d = ds[int(ask("dataset", [str(i) for i in range(1, len(ds) + 1)])) - 1]
if d["prompts"] == "SOURCE ONLY":
    print(f"\n{d['name']} has the recorded labels (source only, no destination). Training on it would teach\n"
          "the model to ignore the destination. Build the relabelled sets first: bash lab/recording/build_ws220.sh")
    sys.exit(1)
root, repo_id = f"data/{d['name']}", f"{HF}/{d['name']}"
env = {}

# ── 3. recipe ────────────────────────────────────────────────────────────────
if model == "pi05":
    print("\npi05 recipe (batch 16, idle-trimmed, no-operator starts -- as base12k)")
    for k, r in PI05.items():
        print(f"  {k}  {r['title']}: {r['steps']} steps, LR {r['lr']}, checkpoint every {r['save']}"
              f"  (~{r['steps'] * 3.44 / 3600:.0f} h)")
    r = PI05[ask("recipe", list(PI05), "B")]
    steps = ask_int("steps", r["steps"], r["save"])
    save = r["save"] if steps <= 8000 else 1000   # each pi05 checkpoint is ~24 GB
    if not Path(r["base"]).exists() and not r["base"].startswith("lerobot/"):
        print(f"missing start checkpoint {r['base']}")
        sys.exit(1)
    missing = [x for x in NOOP_ROLLOUT_ROOTS.split(",") if not Path(x).exists()]
    if missing:
        print(f"missing no-operator donor recordings: {missing}")
        sys.exit(1)
    out = free_dir(f"outputs/pi05_full_{d['name']}_{r['tag'].format(k=steps // 1000)}")
    env = dict(BASE=r["base"], STEPS=str(steps), SAVE_FREQ=str(save), LR=r["lr"], BATCH_SIZE="16",
               TRIM="1", NOOP="1", NOOP_ROLLOUT_ROOTS=NOOP_ROLLOUT_ROOTS, OUTPUT_DIR=out)
    if d["depth"]:
        env["CAMS"] = ",".join(d["cams"])   # train.sh copies the dataset without rs_depth
    if "_trim" in d["name"]:                # already trimmed: don't trim twice; donors need the parked ends
        env["TRIM"] = "0"
        untrimmed = [n for n in (d["name"].replace("_trim", ""), d["name"].replace("_trim", "").replace("_canon", ""))
                     if Path(f"data/{n}/meta/info.json").exists()]
        if untrimmed:
            env["NOOP_DONOR_ROOT"] = f"data/{untrimmed[0]}"
        else:
            env["NOOP"] = "0"
    script, unit, s_per_step = str(LAB / "training/pi05/train.sh"), "pi05-train", 3.44
else:
    scene = [c for c in d["cams"] if c != "wrist"]
    if "wrist" not in d["cams"] or not scene:
        print(f"FLUX needs a wrist camera and a scene camera; {d['name']} has {d['cams']}")
        sys.exit(1)
    print("\nFLUX scene camera (+ wrist). BFL: the scene camera should be top/high-angle with no people.")
    for i, c in enumerate(scene, 1):
        print(f"  {i}  {c}")
    default = str(scene.index("top_down") + 1) if "top_down" in scene else "1"
    cam = scene[int(ask("scene camera", [str(i) for i in range(1, len(scene) + 1)], default)) - 1]
    steps = ask_int("steps (LoRA recipe, batch 4 x 4; the ws100 runs went to 30000)", 30000, 2000)
    out = free_dir(f"outputs/flux3_lora_{d['name']}_{cam}")
    env = dict(SCENE_CAM=cam, STEPS=str(steps), SAVE_FREQ="2000", OUTPUT_DIR=out)
    script, unit, s_per_step = str(LAB / "training/flux/train.sh"), "flux-train", 2.08

log = f"{out}.log"
cmd = f"bash {script} {repo_id} {root}"
envs = " ".join(f"{k}={shlex.quote(v)}" for k, v in env.items())

# ── 4. dry run (prepares the copies, prints the full settings), then confirm ──
print("\n--- preparing + checking (DRY_RUN, nothing on the GPU yet) ---")
for _attempt in range(2):   # a dataset copy made by lerobot-edit-dataset can hit the known exit-134 abort
    dry = subprocess.run(["bash", script, repo_id, root], env={**os.environ, **env, "DRY_RUN": "1"},
                         capture_output=True, text=True)
    if dry.returncode != 134:
        break
    print("   (exit 134 = the known torch+pyarrow abort at exit after a copy was written; checking again)")
print(dry.stdout.split("DRY_RUN -- would run:")[0].rstrip())
if dry.returncode != 0:
    print(dry.stderr[-3000:])
    print("\n!! the check failed, nothing started")
    sys.exit(1)
if subprocess.run(["systemctl", "--user", "is-active", "--quiet", unit]).returncode == 0:
    print(f"\n{unit} is already running -- nothing started")
    sys.exit(1)
hours = steps * s_per_step / 3600
n_ckpt = steps // int(env["SAVE_FREQ"])
need_gb = n_ckpt * (24 if model == "pi05" else 2)
st = os.statvfs("outputs")
free_gb = st.f_bavail * st.f_frsize / 1e9
print(f"\ncheckpoints: {n_ckpt} x ~{need_gb // max(n_ckpt, 1)} GB = ~{need_gb} GB; free on disk: {free_gb:.0f} GB")
if need_gb > free_gb * 0.9:
    print("!! NOT ENOUGH DISK for every checkpoint -- delete old runs first (see ee/ROLLOUT_ws220_ft4000_4nov.md in the data folder)")
    sys.exit(1)
print(f"""
Will run (systemd unit {unit}, about {hours:.1f} h):
  {envs} \\
    {cmd}
log      : {log}
outputs  : {out}/checkpoints/<step>""")
if used > 8 * 1024:
    print(f"NOTE: {used / 1024:.0f} GB of the GPU is already in use by someone else.")
if DRY:
    print("\nDRY=1: not started")
    sys.exit(0)
if ask("\nStart this GPU job now? (y/n)", ["y", "n"], "n") != "y":
    print("not started")
    sys.exit(0)

subprocess.run(["systemctl", "--user", "reset-failed", unit], capture_output=True)
launch = ["systemd-run", "--user", f"--unit={unit}", f"--working-directory={REPO}", "--collect", f"--setenv=LAB_DATA={REPO}"]
launch += [f"--setenv={k}={v}" for k, v in env.items()]
launch += ["bash", "-c", f"{cmd} > {shlex.quote(log)} 2>&1"]
if subprocess.run(launch).returncode != 0:
    print("!! systemd-run failed, nothing started")
    sys.exit(1)
print(f"\n>>> GPU JOB STARTED: {unit}, {d['name']}, {steps} steps. Waiting for the first steps "
      "(Ctrl-C here is safe, training keeps going)...")
bar = re.compile(rf" ([1-9]\d*)/{steps} \[")
try:
    for _ in range(120):                       # up to 20 min: model load, first steps
        time.sleep(10)
        text = Path(log).read_text(errors="replace").replace("\r", "\n") if Path(log).exists() else ""
        if subprocess.run(["systemctl", "--user", "is-active", "--quiet", unit]).returncode != 0:
            print(f"!! {unit} STOPPED during startup:\n" + "\n".join(text.splitlines()[-15:]))
            sys.exit(1)
        if model == "flux" and "flex-fna" in text:
            subprocess.run(["systemctl", "--user", "stop", unit])
            print("!! NATTEN fell back to flex-fna (the 882 GiB OOM path) -- stopped")
            sys.exit(1)
        m = bar.findall(text)
        if m:
            print(f"   running: step {m[-1]}/{steps}")
            break
except KeyboardInterrupt:
    print()
print(f"""
follow : tail -f {log}
stop   : systemctl --user stop {unit}      (checkpoints already saved are kept)""")
