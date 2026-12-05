"""Does a pi0.5 checkpoint LEAVE HOME on real-table frames? Offline, no robot.

    lab/.venv/bin/python lab/evaluation/probes/probe_go.py 12000                 # step of RUN_DIR
    lab/.venv/bin/python lab/evaluation/probes/probe_go.py 7000 12000 outputs/.../checkpoints/000500/pretrained_model
    lab/.venv/bin/python lab/evaluation/probes/probe_go.py 500 --takes outputs/pi05_rollouts/<session>:0 ...
    RUN_DIR=outputs/pi05_full_vial-sort-ws100_trim_allcams lab/.venv/bin/python lab/evaluation/probes/probe_go.py 500 1000

Feeds the FIRST frame of recorded rollout takes (arm at home, the exact images
and prompt the robot saw) through the checkpoint and reports how far the
predicted 50-step chunk moves. A training start frame moves 55-90 deg; a policy
that will sit at home on the robot moves a few degrees. Run this on a new
checkpoint before spending robot time on it.

For TRAINING frames it also prints the mean error (deg, joints 0-4) between the
predicted chunk and the actions that were actually recorded -- a fine-tune that
fixes "go" but drifts here has broken where the arm goes.
"""
import argparse
import os
import sys
from pathlib import Path

import numpy as np
import torch

from lerobot.datasets.lerobot_dataset import LeRobotDataset
from lerobot.policies import get_policy_class, make_pre_post_processors

# the relative paths below are inside the data folder, as when this ran from ~/lerobot
os.chdir(Path(os.environ.get("LAB_DATA", Path.home() / "lerobot")).expanduser())
RUN_DIR = os.environ.get("RUN_DIR", "outputs/pi05_full_vial-sort-ws100_canon_base12k")
TRAIN_ROOT = "data/vial-sort-ws100"
# takes where pi05 sat at home (first frame), plus ones where it went, and training starts
DEFAULT_TAKES = [
    "outputs/pi05_rollouts/012000_20261019_145507:0",
    "outputs/pi05_rollouts/012000_20261019_145507:1",
    "outputs/pi05_rollouts/012000_20261019_132557:0",
    "outputs/pi05_rollouts/012000_20261019_132557:3",
    "outputs/pi05_rollouts/012000_20261019_132557:2",
    "outputs/pi05_rollouts/007000_20261016_123035:5",
    "outputs/pi05_rollouts/007000_20261016_123035:2",
    f"{TRAIN_ROOT}:10",
    f"{TRAIN_ROOT}:60",
]
SEEDS = 4
GO_DEG = 20.0

p = argparse.ArgumentParser()
p.add_argument("checkpoints", nargs="+", help="step numbers of $RUN_DIR or pretrained_model paths")
p.add_argument("--takes", nargs="+", default=DEFAULT_TAKES, help="<dataset_root>:<episode>")
a = p.parse_args()


def ckpt_path(c):
    return f"{RUN_DIR}/checkpoints/{int(c):06d}/pretrained_model" if c.isdigit() else c


frames = []
for spec in a.takes:
    root, ep = spec.rsplit(":", 1)
    if not Path(root, "meta/info.json").exists():
        print(f"skip {spec}: no dataset at {root}", file=sys.stderr)
        continue
    is_train = root.rstrip("/") == TRAIN_ROOT
    start = 0
    if is_train:
        # score training frames where the recorded arm starts to move (2 frames before the
        # action onset), not frame 0: the recording idles ~1 s first, and a model trained on
        # trimmed data that leaves at once would otherwise look ~27 frames "wrong"
        acts = np.stack([np.asarray(a) for a in
                         LeRobotDataset("local/probe", root=root, episodes=[int(ep)]).hf_dataset["action"]])[:, :5]
        moved = np.where(np.abs(acts - acts[0]).max(1) > 2.0)[0]
        start = max(0, int(moved[0]) - 2) if len(moved) else 0
    dt = {"action": [i / 30 for i in range(50)]} if is_train else None
    item = LeRobotDataset("local/probe", root=root, episodes=[int(ep)], delta_timestamps=dt)[start]
    gt = item.pop("action")[:, :5].numpy() if is_train else None
    item.pop("action_is_pad", None)
    label = (f"TRAIN move-onset f{start} " if is_train else "") + f"{Path(root).name} ep{ep}"
    frames.append((label, item, gt))

results = {}
for c in a.checkpoints:
    path = ckpt_path(c)
    policy = get_policy_class("pi05").from_pretrained(path).to("cuda").eval()
    pre, post = make_pre_post_processors(policy_cfg=policy.config, pretrained_path=path,
                                         preprocessor_overrides={"device_processor": {"device": "cuda"}})
    for label, item, gt in frames:
        state = item["observation.state"].numpy()
        batch = {k: (v.unsqueeze(0) if torch.is_tensor(v) else v) for k, v in item.items()}
        batch["task"] = [item["task"]]
        moves, errs = [], []
        for seed in range(SEEDS):
            torch.manual_seed(seed)
            with torch.inference_mode():
                chunk = post(policy.predict_action_chunk(pre(dict(batch)))).squeeze(0).float().cpu().numpy()
            moves.append(np.abs(chunk[:, :5] - state[:5]).max(1)[-1])
            if gt is not None:
                errs.append(np.abs(chunk[:, :5] - gt).mean())
        results[(c, label)] = (float(np.mean(moves)), sum(m > GO_DEG for m in moves),
                               float(np.mean(errs)) if errs else None)
    del policy
    torch.cuda.empty_cache()
    print(f"  probed {path}", file=sys.stderr, flush=True)

print(f"\ndeg the predicted chunk moves by step 49 (mean of {SEEDS} seeds), and seeds that GO (>{GO_DEG:.0f} deg)")
print(f"  {'first frame of':44s}" + "".join(f"{c:>14s}" for c in a.checkpoints))
for label, item, gt in frames:
    row = "".join(f"{results[(c, label)][0]:7.1f} ({results[(c, label)][1]}/{SEEDS})" for c in a.checkpoints)
    print(f"  {label:44s}{row}")
    if gt is not None:
        print(f"  {'   err vs recorded chunk (deg)':44s}" + "".join(f"{results[(c, label)][2]:14.1f}" for c in a.checkpoints))
    print(f"      {item['task'][:90]}")
