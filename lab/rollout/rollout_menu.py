#!/usr/bin/env python3
"""Pick a trained model and a checkpoint from numbered lists, then run it on the arm.

    bash lab/rollout/rollout.sh                 # choose the model, then the checkpoint
    bash lab/rollout/rollout.sh -d 45           # extra flags go to the model's own rollout script
    DRY_RUN=1 bash lab/rollout/rollout.sh       # print the final command instead of running it

Every training run under the data folder's outputs/ that has saved a checkpoint is listed, newest
first, so a new model appears here as soon as its first checkpoint is written.
A run is offered when it is a pi0.5, FLUX or Isaac policy and every camera it was
trained on exists in lab/config/cameras.json; the others are listed underneath with the reason.

pi0.5 runs go through lab/rollout/pi05.sh (sync mode; add --rtc yourself).
FLUX runs go through lab/rollout/flux.sh with the scene camera they were trained
on, raw or EMA weights, and 90 s takes unless you pass -d.
Isaac 0.5 runs go through lab/rollout/isaac.sh (sync only; the model is served from
the Isaac venv, needs ~67 GiB of the GPU and takes about a minute to load).
"""
import json
import os
import sys
import time
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
REPO = Path(os.environ.get("LAB_DATA", Path.home() / "lerobot")).expanduser()  # the data folder, with outputs/
SCRIPTS = {"pi05": str(LAB / "rollout/pi05.sh"), "flux3": str(LAB / "rollout/flux.sh"),
           "perceptron_isaac": str(LAB / "rollout/isaac.sh")}
NAMES = {"pi05": "pi0.5", "flux3": "FLUX", "perceptron_isaac": "Isaac"}


def read_json(path):
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return {}


def training_now():
    """Command lines of training processes still on the GPU."""
    found = []
    for cmd in Path("/proc").glob("[0-9]*/cmdline"):
        try:
            args = cmd.read_bytes().split(b"\0")
        except OSError:
            continue
        line = b" ".join(args).decode(errors="replace")
        if "lerobot-train" in line or "train_noop.py" in line or "isaac/finetune.py" in line:
            found.append(line)
    return found


def describe(run, cams):
    """One run -> dict with its checkpoints, cameras and why it can't run (if so)."""
    ck_dir = run / "checkpoints"
    steps = sorted(d.name for d in ck_dir.iterdir()
                   if d.name.isdigit() and (d / "pretrained_model" / "config.json").is_file())
    if not steps:
        return None
    latest = ck_dir / steps[-1] / "pretrained_model"
    cfg, tc = read_json(latest / "config.json"), read_json(latest / "train_config.json")
    kind = cfg.get("type", "?")
    scene = None
    if kind == "flux3":
        rename = tc.get("rename_map") or {}
        scene = next((k.rsplit(".", 1)[-1] for k, v in rename.items() if v.endswith(".scene")), "scene")
        need = [scene, "wrist"]
    elif kind == "perceptron_isaac":
        # Isaac's slots are `top` and `side`; the fine-tune's rename_map says which of our cameras feed them
        src = {v: k for k, v in (tc.get("rename_map") or {}).items()}
        need = [src.get(k, k).rsplit(".", 1)[-1] for k in cfg.get("input_features", {})
                if k.startswith("observation.images.")]
    else:
        need = [k.rsplit(".", 1)[-1] for k in cfg.get("input_features", {}) if k.startswith("observation.images.")]
    root = (tc.get("dataset") or {}).get("root") or "?"
    info = read_json(REPO / root / "meta" / "info.json")
    missing = [c for c in need if c not in cams]
    if kind not in SCRIPTS:
        why = f"no rollout script for policy type '{kind}'"
    elif missing:
        why = f"camera(s) {', '.join(missing)} not in lab/config/cameras.json"
    else:
        why = None
    return dict(
        run=run, kind=kind, steps=steps, scene=scene, cams=need, why=why,
        data=Path(root).name, episodes=info.get("total_episodes"),
        when=(ck_dir / steps[-1]).stat().st_mtime,
    )


def choose(prompt, n, default=None):
    while True:
        try:
            s = input(prompt).strip().lower()
        except EOFError:
            sys.exit(0)
        if not s and default is not None:
            return default
        if s in ("q", "quit", "exit"):
            sys.exit(0)
        if s.isdigit() and 1 <= int(s) <= n:
            return int(s) - 1
        print(f"  type 1-{n}" + (", Enter for the default" if default is not None else "") + ", or q to quit")


def main():
    extra = sys.argv[1:]
    cams = set((read_json(LAB / "config/cameras.json").get("cameras") or {}))
    found = [describe(ck.parent, cams)
             for ck in [*REPO.glob("outputs/*/checkpoints"), *REPO.glob("outputs/*/*/checkpoints")]]
    found = sorted((r for r in found if r), key=lambda r: r["when"], reverse=True)
    ok = [r for r in found if not r["why"]]
    if not ok:
        sys.exit("no runnable checkpoints under outputs/")

    print("\nModels (newest first):\n")
    for i, r in enumerate(ok, 1):
        cams_txt = (f"{r['scene']} + wrist" if r["kind"] == "flux3"
                    else " + ".join(r["cams"]) if r["kind"] == "perceptron_isaac" else f"{len(r['cams'])} cams")
        eps = f", {r['episodes']} eps" if r["episodes"] else ""
        print(f"  {i}) {NAMES[r['kind']]:5s}  {r['run'].name}")
        print(f"       {cams_txt} | {r['data']}{eps} | {len(r['steps'])} checkpoints, last {r['steps'][-1]}"
              f" | {time.strftime('%d %b %H:%M', time.localtime(r['when']))}")
    skipped = [r for r in found if r["why"]]
    if skipped:
        print("\n  not runnable on this rig:")
        for r in skipped:
            print(f"     {r['run'].relative_to(REPO)}: {r['why']}")
    r = ok[choose(f"\nmodel [1-{len(ok)}, Enter = 1, q = quit]: ", len(ok), default=0)]

    print(f"\nCheckpoints of {r['run'].name}:\n")
    for i, s in enumerate(r["steps"], 1):
        print(f"  {i:2d}) {s}", end="\n" if i % 5 == 0 or i == len(r["steps"]) else "    ")
    last = len(r["steps"]) - 1
    step = r["steps"][choose(f"\ncheckpoint [1-{len(r['steps'])}, Enter = {r['steps'][-1]}]: ",
                             len(r["steps"]), default=last)]

    args = ["bash", SCRIPTS[r["kind"]], str(int(step))]
    if r["kind"] == "flux3":
        has_ema = (r["run"] / "checkpoints" / step / "pretrained_model_ema" / "config.json").is_file()
        if has_ema and choose("\nweights  1) raw   2) EMA   [Enter = raw]: ", 2, default=0) == 1:
            args.append("--ema")
        args += ["--scene-cam", r["scene"]]
        if not {"-d", "--duration"} & set(extra):
            args += ["-d", "90"]
    args += extra

    busy = training_now()
    if busy:
        print("\n!! a training run is on the GPU right now -- rollouts and training must not overlap:")
        for line in busy:
            print("     " + line[:140])
        if input("   run anyway? [y/N]: ").strip().lower() != "y":
            sys.exit(0)

    rel = r["run"].relative_to(REPO)
    print(f"\n-> RUN_DIR={rel} {' '.join(args)}\n", flush=True)
    os.chdir(REPO)
    os.execvpe("bash", args, dict(os.environ, RUN_DIR=str(rel)))


if __name__ == "__main__":
    main()
