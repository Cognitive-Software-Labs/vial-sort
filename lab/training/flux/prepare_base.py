#!/usr/bin/env python3
"""Prepare a FLUX 3 Action base normalised with YOUR dataset's joint ranges.

Why: flux-3-action-so101 ships normalisation quantiles taken from one community
dataset (VoicAndrei/so100_kitchen); with your calibration, shoulder_lift lands
at about -4.8 instead of -1..1. BFL's community pretraining normalised every
dataset with its own 1st/99th percentiles (flux-action
configs/so101/community_corpus.json), and their LoRA guide (docs/so101-lora.md)
allows a different normalisation "chosen before training and kept for that
adapter's inference and resume". LeRobot loads these quantiles from the saved
processor files and ignores dataset stats for this checkpoint, so the way to
change them is a prepared copy of the package -- which is what this writes.

What it writes (default outputs/flux3_bases/<dataset name>/):
  * the checkpoint's config + processor JSONs, unchanged
  * model.safetensors as a HARD LINK to the Hugging Face cache (no 13 GB copy)
  * the three quantile files, rewritten with your statistics:
      state  q01/q99 = 1st/99th percentile of observation.state over every frame
      action q01/q99 = same over the training targets: per-frame joint deltas
                       a[t] - a[t-1] (first frame of each episode 0), gripper absolute
    computed exactly like flux-action's build_statistics (numpy.percentile, float64)
  * dataset_statistics.json (the new numbers) and prepared_from.json (provenance)

Then train with --policy.path=<that dir> (lab/training/flux/train.sh does all of this).
Keep the directory: adapters trained on it reference it for inference.

    lab/.venv/bin/python lab/training/flux/prepare_base.py --dataset-root data/vial-flux25
"""

import argparse
import json
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

REPO = Path(os.environ.get("LAB_DATA", Path.home() / "lerobot")).expanduser()  # the data folder, with data/ and outputs/
CHECKPOINT = "black-forest-labs/flux-3-action-so101"
QUANTILE_FILES = {
    # file -> which streams it holds (all float32, shape (6,))
    "policy_preprocessor_step_3_flux3_observation_history_normalizer.safetensors": ("state", "action"),
    "policy_preprocessor_step_4_flux3_action_target_normalizer.safetensors": ("action",),
    "policy_postprocessor_step_0_flux3_action_history_unnormalizer.safetensors": ("action",),
}
DEGENERATE_SPAN = 1e-6
ABSOLUTE_DIMS = (5,)  # gripper stays absolute (checkpoint config: delta_absolute_dims=[-1])


def dataset_statistics(root: Path) -> dict:
    """flux-action's build_statistics for joint_delta actions, on a LeRobot v3 dataset."""
    import pandas as pd

    files = sorted((root / "data").rglob("*.parquet"))
    if not files:
        sys.exit(f"no data/*.parquet under {root}")
    d = pd.concat([pd.read_parquet(f, columns=["episode_index", "frame_index", "observation.state", "action"])
                   for f in files]).sort_values(["episode_index", "frame_index"])
    states, targets = [], []
    for _, ep in d.groupby("episode_index", sort=True):
        s = np.stack(ep["observation.state"].values).astype(np.float64)
        a = np.stack(ep["action"].values).astype(np.float64)
        t = np.zeros_like(a)
        t[1:] = a[1:] - a[:-1]
        t[:, list(ABSOLUTE_DIMS)] = a[:, list(ABSOLUTE_DIMS)]
        states.append(s)
        targets.append(t)
    state, target = np.concatenate(states), np.concatenate(targets)

    def bounds(v):
        return {"q01": np.percentile(v, 1, axis=0).tolist(), "q99": np.percentile(v, 99, axis=0).tolist()}

    return {"episodes": len(states), "frames": len(state), "state": bounds(state), "action": bounds(target)}


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--dataset-root", required=True, help="LeRobot dataset to take the statistics from")
    p.add_argument("--out", default=None, help="output dir (default outputs/flux3_bases/<dataset name>)")
    p.add_argument("--checkpoint", default=CHECKPOINT)
    p.add_argument("--revision", default=None,
                   help="pin a specific commit of the checkpoint. Needed when the repo is gated and "
                        "refs/main points at a revision you cannot fetch but an older one is cached: "
                        "pass that commit sha with HF_HUB_OFFLINE=1 to build from the cache.")
    p.add_argument("--force", action="store_true", help="replace an existing output dir")
    args = p.parse_args()
    os.chdir(REPO)  # relative paths are in the data folder

    import torch
    from huggingface_hub import HfApi, snapshot_download
    from safetensors.torch import load_file, save_file

    root = (REPO / args.dataset_root).resolve()
    out = Path(args.out).resolve() if args.out else REPO / "outputs" / "flux3_bases" / root.name
    if out.exists():
        if not args.force:
            sys.exit(f"{out} exists -- adapters trained on it point here; use --force only if none do")
        shutil.rmtree(out)

    stats = dataset_statistics(root)
    for stream in ("state", "action"):
        span = np.array(stats[stream]["q99"]) - np.array(stats[stream]["q01"])
        if (span <= DEGENERATE_SPAN).any():
            print(f"WARNING: {stream} channel(s) {np.where(span <= DEGENERATE_SPAN)[0].tolist()} never moved "
                  "(span 0) -- FLUX will use span 1 for them")

    snap = Path(snapshot_download(args.checkpoint, revision=args.revision,
                                 allow_patterns=["*.json", "*.safetensors", "*.md"]))
    try:
        revision = HfApi().model_info(args.checkpoint).sha
    except Exception:  # noqa: BLE001  offline: the snapshot folder name is the commit
        revision = snap.name

    out.mkdir(parents=True)
    for src in sorted(snap.iterdir()):
        if src.name in QUANTILE_FILES or src.name == "dataset_statistics.json" or src.is_dir():
            continue
        real = src.resolve()
        if src.name == "model.safetensors":
            try:
                os.link(real, out / src.name)  # same inode as the HF cache: no extra space
            except OSError:
                os.symlink(real, out / src.name)
        else:
            shutil.copyfile(real, out / src.name)

    old = {}
    for name, streams in QUANTILE_FILES.items():
        old[name] = load_file(snap / name)
        new = {f"{s}.{q}": torch.tensor(stats[s][q], dtype=torch.float32) for s in streams for q in ("q01", "q99")}
        assert set(new) == set(old[name]), (name, sorted(new), sorted(old[name]))
        save_file(new, out / name)
        os.chmod(out / name, 0o644)  # save_file creates owner-only files

    (out / "dataset_statistics.json").write_text(json.dumps(
        {s: {**stats[s], "clip": 6.0} for s in ("action", "state")}, indent=2) + "\n")
    (out / "prepared_from.json").write_text(json.dumps({
        "checkpoint": args.checkpoint, "revision": revision,
        "dataset_root": str(root.relative_to(REPO)) if root.is_relative_to(REPO) else str(root),
        "episodes": stats["episodes"], "frames": stats["frames"],
        "created": datetime.now().isoformat(timespec="seconds"),
        "method": "flux-action build_statistics: numpy.percentile 1/99 (linear, float64) of observation.state and "
                  "of joint_delta action targets (a[t]-a[t-1], first frame 0, gripper absolute), all frames",
        "shipped_state_q01": old[next(iter(QUANTILE_FILES))]["state.q01"].tolist(),
        "shipped_state_q99": old[next(iter(QUANTILE_FILES))]["state.q99"].tolist(),
    }, indent=2) + "\n")

    names = ["shoulder_pan", "shoulder_lift", "elbow_flex", "wrist_flex", "wrist_roll", "gripper"]
    sh = old[next(iter(QUANTILE_FILES))]
    print(f"prepared base: {out}\n  from {args.checkpoint}@{revision[:10]}, stats from {stats['episodes']} episodes / "
          f"{stats['frames']} frames of {root.name}\n")
    print(f"{'joint':14s} {'state range: shipped':>24s} {'-> yours':>20s}   {'action range: shipped':>24s} {'-> yours':>20s}")
    for i, n in enumerate(names):
        print(f"{n:14s} {sh['state.q01'][i]:10.1f} .. {sh['state.q99'][i]:7.1f}   {stats['state']['q01'][i]:8.1f} .. "
              f"{stats['state']['q99'][i]:7.1f}   {sh['action.q01'][i]:10.2f} .. {sh['action.q99'][i]:7.2f}   "
              f"{stats['action']['q01'][i]:8.2f} .. {stats['action']['q99'][i]:7.2f}")
    print(f"\ntrain with:  --policy.path={out.relative_to(REPO) if out.is_relative_to(REPO) else out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
