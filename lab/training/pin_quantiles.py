"""Pin a checkpoint's or a dataset's q01/q99 for observation.state and action to another one's.

    lab/.venv/bin/python lab/training/pin_quantiles.py --from <ref> --to <target> [--joints 3,5] [--dry-run]

      <ref>     a pretrained_model dir, or a dataset root (reads meta/stats.json)
      <target>  a pretrained_model dir (patched in place; the two processor .safetensors),
                or a dataset root (meta/stats.json). A .bak copy is written first.

WHY (2026-11-04). pi05 maps state and action to [-1,1] with q01/q99 from the training set
(`2*(x-q01)/(q99-q01)-1`, no clipping). `lerobot-edit-dataset merge` does NOT recompute
percentiles -- `aggregate_stats` takes a min/max ENVELOPE over the per-episode stats -- so a
few outlier episodes set the scale for the whole set. Merging 70+51+99 into ws220 moved the
gripper span from 37.4 deg (ws100, what base12k's weights are calibrated to) to 50.8 deg: +36%.
Every gripper command the base model had learned then opened ~36% wider (a grip at 8 deg became
10.9), and 14 of 35 arm takes failed at the pickup while reaching the right place.
37.4 is also close to ws220's TRUE 99th percentile (36.5), so pinning is both compatible and
more honest than the envelope. Only 0.69% of frames sit above it and nothing clips them.

    # make the B checkpoint command the gripper the way its base12k weights expect
    lab/.venv/bin/python lab/training/pin_quantiles.py \
        --from outputs/pi05_full_vial-sort-ws100_canon_base12k/checkpoints/012000/pretrained_model \
        --to   outputs/pi05_full_vial-sort-ws220_canon_ft012000/checkpoints/004000_q37/pretrained_model

    # and before retraining, give the dataset the same scale
    lab/.venv/bin/python lab/training/pin_quantiles.py --from data/vial-sort-ws100_trim_canon --to data/vial-sort-ws220_canon_trim
"""
import argparse
import json
import os
import shutil
import sys
from pathlib import Path

import numpy as np

KEYS = ("observation.state", "action")
J = ["shoulder_pan", "shoulder_lift", "elbow_flex", "wrist_flex", "wrist_roll", "gripper"]
PROC = ("policy_postprocessor_step_0_unnormalizer_processor.safetensors",
        "policy_preprocessor_step_3_normalizer_processor.safetensors")

p = argparse.ArgumentParser()
p.add_argument("--from", dest="ref", required=True, help="checkpoint dir or dataset root to copy q01/q99 FROM")
p.add_argument("--to", dest="dst", required=True, help="checkpoint dir or dataset root to patch")
p.add_argument("--joints", default="all", help="comma list of joint indices to pin (default all 6)")
p.add_argument("--dry-run", action="store_true")
a = p.parse_args()
os.chdir(Path(os.environ.get("LAB_DATA", Path.home() / "lerobot")).expanduser())  # relative paths are in the data folder
idx = list(range(6)) if a.joints == "all" else [int(x) for x in a.joints.split(",")]


def done(code=0):
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(code)


def is_ckpt(path):
    return (Path(path) / "config.json").exists() and (Path(path) / PROC[0]).exists()


def read_q(path):
    path = Path(path)
    if is_ckpt(path):
        from safetensors.torch import load_file
        d = load_file(path / PROC[0])
        return {k: {q: np.asarray(d[f"{k}.{q}"]).astype(float).ravel() for q in ("q01", "q99")} for k in KEYS}
    s = json.loads((path / "meta/stats.json").read_text())
    return {k: {q: np.asarray(s[k][q], dtype=float).ravel() for q in ("q01", "q99")} for k in KEYS}


ref, dst = read_q(a.ref), read_q(a.dst)
print(f"from : {a.ref}")
print(f"to   : {a.dst}\n")
print(f"  {'joint':14s} {'q01: now -> pinned':>28s}   {'q99: now -> pinned':>28s}")
changed = False
for k in KEYS:
    print(f"== {k}")
    for i in range(6):
        pin = i in idx
        n1, n9, r1, r9 = dst[k]["q01"][i], dst[k]["q99"][i], ref[k]["q01"][i], ref[k]["q99"][i]
        mark = ""
        if pin and (abs(n1 - r1) > 1e-6 or abs(n9 - r9) > 1e-6):
            changed = True
            span = (r9 - r1) / (n9 - n1) - 1
            mark = f"   <<< span {span * 100:+.0f}%"
        print(f"  {J[i]:14s} {n1:11.1f} -> {r1 if pin else n1:11.1f}   {n9:11.1f} -> {r9 if pin else n9:11.1f}{mark}")
if not changed:
    print("\nnothing to change")
    done(0)
if a.dry_run:
    print("\n--dry-run: nothing written")
    done(0)

dstp = Path(a.dst)
if is_ckpt(dstp):
    from safetensors.torch import load_file, save_file
    import torch
    for f in PROC:
        bak = dstp / (f + ".bak")
        if not bak.exists():
            shutil.copy2(dstp / f, bak)
        d = load_file(dstp / f)
        for k in KEYS:
            for q in ("q01", "q99"):
                t = d[f"{k}.{q}"]
                v = t.clone()
                flat = v.reshape(-1)
                for i in idx:
                    flat[i] = float(ref[k][q][i])
                d[f"{k}.{q}"] = v.to(t.dtype)
        save_file(d, dstp / f, metadata={"format": "pt"})
        print(f"patched {dstp / f}   (original kept as {f}.bak)")
else:
    sfile = dstp / "meta/stats.json"
    bak = sfile.with_suffix(".json.bak")
    if not bak.exists():
        shutil.copy2(sfile, bak)
    s = json.loads(sfile.read_text())
    for k in KEYS:
        for q in ("q01", "q99"):
            cur = list(np.asarray(s[k][q], dtype=float).ravel())
            for i in idx:
                cur[i] = float(ref[k][q][i])
            s[k][q] = cur
    sfile.write_text(json.dumps(s, indent=4))
    print(f"patched {sfile}   (original kept as {bak.name})")
done(0)
