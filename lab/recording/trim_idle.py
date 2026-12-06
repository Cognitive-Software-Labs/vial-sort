"""Copy a LeRobot v3 dataset with the idle START and the return-home END of every episode cut off.

    lab/.venv/bin/python lab/recording/trim_idle.py data/vial-sort-ws100 data/vial-sort-ws100_trim
    lab/.venv/bin/python lab/recording/trim_idle.py data/vial-sort-ws100 data/vial-sort-ws100_trim --dry-run

WHY. Recording starts and ends at home -- keep doing that. But trained on as-is,
the arm standing still at home is followed by GO at the start of an episode and
by STAY at the end, from the identical pose (start/end medians match to 0.1 deg).
The policy can only tell them apart from the images, and pi05 007000 froze at
home in 6/11 takes, 012000 in 9/11 (2026-10-16/19). So each episode is cut to
  [arm starts moving - LEAD frames,  gripper's widest opening after the grasp + AFTER frames)
and "at home" only ever means GO. The arm then hovers after placing; /reset
brings it home. Episodes with no detected grasp end at the last frame more than
--end-deg from the parked pose.

WHERE THE END IS. Placing a vial is: loosen slightly over the hole (8 -> ~15),
push it in, THEN open wide. A first version cut at the slight loosening + 1 s,
which chopped the insertion off and taught pi05 "loosen over the rack and
freeze" -- it dropped the vial beside the rack (2026-10-19, checkpoint 250).
The let-go is the widest opening after the grasp,
searched only until the arm is back within --end-deg of its parked pose.

HOW. Metadata-only: the videos are HARD-LINKED, not re-encoded. Kept rows keep
their original `timestamp`, and the loader decodes video at
from_timestamp + timestamp, so every kept row still gets its own frame. Only
`index` is renumbered and dataset_from_index/to_index/length are rewritten.
stats.json is copied unchanged so normalisation matches the source checkpoint.
"""
import argparse
import json
import os
import shutil
from pathlib import Path

import numpy as np
import pandas as pd

p = argparse.ArgumentParser()
p.add_argument("src")
p.add_argument("dst")
p.add_argument("--start-deg", type=float, default=2.0,
               help="the episode starts where an ACTION joint first leaves its first value by this much")
p.add_argument("--lead", type=int, default=2, help="frames kept before that onset")
p.add_argument("--after", type=int, default=10, help="frames kept after the widest opening")
p.add_argument("--end-deg", type=float, default=20.0,
               help="no release found: end where the STATE last is this far from its final (parked) pose")
p.add_argument("--dry-run", action="store_true")
a = p.parse_args()
os.chdir(Path(os.environ.get("LAB_DATA", Path.home() / "lerobot")).expanduser())  # the paths given are inside the data folder, as before

# gripper joint: 0 rest, ~20-34 open, ~8 holding a vial, rises again to let go, ~0 closed again
OPEN, HOLD_MAX, CLOSED = 18.0, 15.0, 3.0


def grasp_frame(grip):
    """First stable hold on a vial (15 frames closed onto it) after the gripper first opened."""
    opened = np.where(grip > OPEN)[0]
    if not len(opened):
        return None
    for t in range(int(opened[0]), len(grip) - 15):
        w = grip[t:t + 15]
        if w.max() < HOLD_MAX and w.min() > 3 and w.std() < 1.5:
            return t
    return None


def let_go_frame(state, end_deg):
    """Widest gripper opening after the grasp, before the gripper closes again empty
    and before the arm is back near its parked pose.

    Not "the last grasp": the gripper passing slowly through the hold range while
    opening or closing looks like a re-grip and pulled the end onto the way home.
    The closed-again stop keeps a twitch of the gripper on the way home out.
    """
    grip = state[:, 5]
    held = grasp_frame(grip)
    if held is None:
        return None
    near = np.where(np.abs(state[held:, :5] - state[-1, :5]).max(1) <= end_deg)[0]
    stop = held + int(near[0]) if len(near) else len(grip)
    # search past the hold window: its first frames can still be closing onto the vial
    closed = np.where(grip[held + 15:stop] < CLOSED)[0]
    if len(closed):
        stop = held + 15 + int(closed[0])
    seg = grip[held + 15:stop]
    return held + 15 + int(np.argmax(seg)) if len(seg) else None
src, dst = Path(a.src), Path(a.dst)
if dst.exists() and not a.dry_run:
    raise SystemExit(f"{dst} exists -- remove it or pick another name")

data_files = sorted(src.glob("data/chunk-*/file-*.parquet"))
data = {f: pd.read_parquet(f) for f in data_files}
df = pd.concat(data.values()).sort_values("index")

# ── which rows of each episode to keep ─────────────────────────────────────
keep, report, fallback = {}, [], []
for ep, g in df.groupby("episode_index", sort=True):
    act = np.stack(g["action"].to_numpy())[:, :5]
    st = np.stack(g["observation.state"].to_numpy())
    moved = np.where(np.abs(act - act[0]).max(1) > a.start_deg)[0]
    lo = max(0, int(moved[0]) - a.lead) if len(moved) else 0
    rel = let_go_frame(st, a.end_deg)
    if rel is not None and rel > lo:
        hi = min(len(g), rel + a.after)
    else:
        away = np.where(np.abs(st[:, :5] - st[-1, :5]).max(1) > a.end_deg)[0]
        hi = int(away[-1]) + 1 if len(away) else len(g)
        fallback.append(int(ep))
    keep[ep] = set(g["index"].to_numpy()[lo:hi])
    report.append((ep, len(g), lo, len(g) - hi))

n_in = len(df)
n_out = sum(len(v) for v in keep.values())
lo_s = np.array([r[2] for r in report]) / 30
hi_s = np.array([r[3] for r in report]) / 30
print(f"{len(report)} episodes, {n_in} -> {n_out} frames (-{n_in - n_out}, {1 - n_out / n_in:.1%})")
print(f"  cut at start (idle at home)         : median {np.median(lo_s):.1f}s  max {lo_s.max():.1f}s")
print(f"  cut at end (widest let-go + {a.after / 30:.1f}s): median {np.median(hi_s):.1f}s  max {hi_s.max():.1f}s")
print(f"  no grasp detected, cut {a.end_deg:.0f} deg from park instead: episodes {fallback}")
if a.dry_run:
    raise SystemExit(0)

# ── new contiguous `index`, per-episode ranges ─────────────────────────────
kept_idx = np.sort(np.fromiter((i for v in keep.values() for i in v), dtype=np.int64))
renumber = {int(old): new for new, old in enumerate(kept_idx)}
ranges = {}
for ep, rows in keep.items():
    new = sorted(renumber[int(i)] for i in rows)
    ranges[ep] = (new[0], new[-1] + 1)

dst.mkdir(parents=True)
for f, d in data.items():
    out = dst / f.relative_to(src)
    out.parent.mkdir(parents=True, exist_ok=True)
    d = d[d["index"].isin(kept_idx)].copy()
    d["index"] = d["index"].map(renumber).astype(d["index"].dtype)
    d.to_parquet(out, index=False)

for f in sorted(src.glob("meta/episodes/chunk-*/file-*.parquet")):
    out = dst / f.relative_to(src)
    out.parent.mkdir(parents=True, exist_ok=True)
    m = pd.read_parquet(f)
    m["dataset_from_index"] = m["episode_index"].map(lambda e: ranges[e][0]).astype(m["dataset_from_index"].dtype)
    m["dataset_to_index"] = m["episode_index"].map(lambda e: ranges[e][1]).astype(m["dataset_to_index"].dtype)
    m["length"] = (m["dataset_to_index"] - m["dataset_from_index"]).astype(m["length"].dtype)
    m.to_parquet(out, index=False)

info = json.loads((src / "meta/info.json").read_text())
info["total_frames"] = n_out
(dst / "meta/info.json").write_text(json.dumps(info, indent=4))
shutil.copy2(src / "meta/stats.json", dst / "meta/stats.json")
shutil.copy2(src / "meta/tasks.parquet", dst / "meta/tasks.parquet")
for v in src.glob("videos/**/*.mp4"):
    out = dst / v.relative_to(src)
    out.parent.mkdir(parents=True, exist_ok=True)
    os.link(v, out)
print(f"wrote {dst}")
