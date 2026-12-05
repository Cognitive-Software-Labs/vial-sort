"""Does a pi0.5 checkpoint READ THE SLOT NUMBERS? Offline, no robot.

    lab/.venv/bin/python lab/evaluation/probes/probe_digits.py <ckpt> [<ckpt> ...] [--json results.jsonl]
    (ckpt: a pretrained_model path, or a step of $RUN_DIR)

Built from the 2026-10-19 arm tests, where step 500 (trim2_noop) got the rack
and the bin right but not the numbers. Three checks, each prompt run with 3 seeds;
the score is the predicted shoulder_pan 49 steps (1.7 s) ahead:

  1 SOURCE   T1 table (R1, R3, R6 all occupied), arm at home, "position 1/3/6 of
             the right rack to the bin". Recorded reaches order R1 > R3 > R6
             (+36/+21/+3 deg). Pass: same order, spread >= 15. Step 500 took R3 for all.
  2 ROLES    T1 table again, the two digits SWAPPED between the roles:
             "position 3 -> slot 1 of the left rack" vs "position 1 -> slot 3".
             A model that only collects the digits sees {1, 3} both times and reaches
             the same way; one that binds them must reach further right for R1.
             Pass: pan(R1 -> slot 3) - pan(R3 -> slot 1) >= 8. On the arm step 500
             let "slot 1" pull the reach to R1 (T4).
  3 DEST     1 s after the grasp on 6 training episodes + one rollout take, same
             source, "to slot 1/3/6" of the destination rack. Recorded releases:
             left rack pan rises 1 -> 6 (-47/-39/-21), right rack falls (+39/+21/+10).
             Pass per frame: spread >= 10 in that order; check passes on >= 4 of 7.
"""
import argparse
import glob
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

LAB = Path(__file__).resolve().parents[2]
DATA = Path(os.environ.get("LAB_DATA", Path.home() / "lerobot")).expanduser()  # datasets, recordings, outputs
sys.path.insert(0, str(LAB / "recording"))
from relabel_positions import parse_sheet  # noqa: E402

from lerobot.datasets.lerobot_dataset import LeRobotDataset  # noqa: E402
from lerobot.policies import get_policy_class, make_pre_post_processors  # noqa: E402

RUN_DIR = os.environ.get("RUN_DIR", "outputs/pi05_full_vial-sort-ws100_canon_base12k")
ROLL = "outputs/pi05_rollouts"
T1 = (f"{ROLL}/000500_20261019_184506", 0)   # R1, R3, R6 occupied
DEST_EPS = (12, 77, 5, 31, 50, 25)           # training episodes with rack destinations
ROLL_CARRY = (f"{ROLL}/000250_20261019_172115", 0, 150)  # L4 -> R1, 1 s after the grasp
SEEDS = 3


def move(s, d):
    head = f"Move the vial from position {s[1]} of the {s[0]} rack"
    return f"{head} to the bin." if d is None else f"{head} to slot {d[1]} of the {d[0]} rack."


def grasp_frame(grip):
    """First stable hold on a vial (same rule as tools/trim_idle.py)."""
    opened = np.where(grip > 18.0)[0]
    for t in range(int(opened[0]) if len(opened) else len(grip), len(grip) - 15):
        w = grip[t:t + 15]
        if w.max() < 15.0 and w.min() > 3 and w.std() < 1.5:
            return t
    return None


def frames():
    out = {"T1": LeRobotDataset("probe", root=T1[0], episodes=[T1[1]])[0], "dest": []}
    sheet = parse_sheet(LAB / "recording/sheets/SORT_SHEET_WS.txt")
    df = pd.concat(pd.read_parquet(f) for f in sorted(glob.glob(str(DATA / "data/vial-sort-ws100/data/chunk-*/*.parquet"))))
    for ep in DEST_EPS:
        s = np.stack(df[df.episode_index == ep].sort_values("index")["observation.state"].to_numpy())
        g = grasp_frame(s[:, 5])
        src, dst = sheet[ep]
        it = LeRobotDataset("probe", root=str(DATA / "data/vial-sort-ws100"), episodes=[ep])[g + 30]
        out["dest"].append((f"train ep{ep}", it, src, dst[0]))
    it = LeRobotDataset("probe", root=ROLL_CARRY[0], episodes=[ROLL_CARRY[1]])[ROLL_CARRY[2]]
    out["dest"].append(("rollout L4->R1", it, ("left", 4), "right"))
    return out


def pan(policy, pre, post, item, task):
    b = {k: (v.unsqueeze(0) if torch.is_tensor(v) else v) for k, v in item.items()}
    b["task"] = [task]
    vals = []
    for s in range(SEEDS):
        torch.manual_seed(s)
        with torch.inference_mode():
            vals.append(float(post(policy.predict_action_chunk(pre(dict(b)))).squeeze(0)[-1, 0]))
    return float(np.mean(vals))


def score(path, F):
    policy = get_policy_class("pi05").from_pretrained(path).to("cuda").eval()
    pre, post = make_pre_post_processors(policy_cfg=policy.config, pretrained_path=path,
                                         preprocessor_overrides={"device_processor": {"device": "cuda"}})
    r = {}
    p = {n: pan(policy, pre, post, F["T1"], move(("right", n), None)) for n in (1, 3, 6)}
    r["source"] = {"pan": p, "pass": p[1] > p[3] > p[6] and p[1] - p[6] >= 15}
    q = {"R3->slot1": pan(policy, pre, post, F["T1"], move(("right", 3), ("left", 1))),
         "R1->slot3": pan(policy, pre, post, F["T1"], move(("right", 1), ("left", 3)))}
    r["roles"] = {"pan": q, "pass": q["R1->slot3"] - q["R3->slot1"] >= 8}
    rows, ok = [], 0
    for name, it, src, side in F["dest"]:
        d = {n: pan(policy, pre, post, it, move(src, (side, n))) for n in (1, 3, 6)}
        ordered = d[1] < d[3] < d[6] if side == "left" else d[1] > d[3] > d[6]
        good = ordered and abs(d[6] - d[1]) >= 10
        ok += good
        rows.append({"frame": name, "pan": d, "pass": good})
    r["dest"] = {"frames": rows, "passed": ok, "pass": ok >= 4}
    del policy
    torch.cuda.empty_cache()
    return r


def fmt(d):
    return " ".join(f"{k}:{v:+.0f}" for k, v in d.items())


if __name__ == "__main__":
    os.chdir(DATA)  # RUN_DIR, ROLL and the paths given are inside the data folder, as before
    ap = argparse.ArgumentParser()
    ap.add_argument("checkpoints", nargs="+")
    ap.add_argument("--json", help="append one result line per checkpoint")
    a = ap.parse_args()
    F = frames()
    for c in a.checkpoints:
        path = f"{RUN_DIR}/checkpoints/{int(c):06d}/pretrained_model" if c.isdigit() else c
        r = score(path, F)
        print(f"\n== {path}")
        print(f"  1 SOURCE {'PASS' if r['source']['pass'] else 'fail'}  pan R1/R3/R6 {fmt(r['source']['pan'])}  (want R1 > R3 > R6, spread >= 15)")
        print(f"  2 ROLES  {'PASS' if r['roles']['pass'] else 'fail'}  {fmt(r['roles']['pan'])}  (want R1->slot3 at least 8 right of R3->slot1)")
        print(f"  3 DEST   {'PASS' if r['dest']['pass'] else 'fail'}  {r['dest']['passed']}/7 frames ordered with spread >= 10")
        for row in r["dest"]["frames"]:
            print(f"      {row['frame']:15s} slot1/3/6 {fmt(row['pan'])}  {'ok' if row['pass'] else '-'}")
        if a.json:
            with open(a.json, "a") as f:
                f.write(json.dumps({"checkpoint": path, **r}) + "\n")
