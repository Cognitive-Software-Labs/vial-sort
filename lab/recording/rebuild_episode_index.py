#!/usr/bin/env python3
"""Rebuild the per-episode index rows (meta/episodes) a killed recording never wrote.

    lab/.venv/bin/python lab/recording/rebuild_episode_index.py <dataset root> --partial EPISODES.parquet --out NEW.parquet
    lab/.venv/bin/python lab/recording/rebuild_episode_index.py <dataset root> --partial EPISODES.parquet --check 0

LeRobot buffers meta/episodes rows and writes them 10 at a time (dataset_metadata._save_episode_metadata), so a
session killed before finalize() loses up to 9 rows even when the frames and videos were saved (24 Nov 2026:
takes 20-24). Run lab/recording/repair_parquet_footer.py first so the data parquet and the surviving rows can be read.

Each missing row is built the way LeRobot builds it in save_episode:
  - length, tasks, data/*, dataset_from_index/to_index: from the data parquet,
  - videos/<camera>/*: continued from the last surviving row; an episode moves to the next video file when the
    current file's real duration (ffprobe) has been used up, and every camera must end exactly at its last file's
    duration or nothing is written,
  - stats of the numeric features: lerobot.datasets.compute_stats.compute_episode_stats on the same arrays (exact),
  - stats of the cameras: the streaming encoder's method (RunningQuantileStats over auto-downsampled frames,
    divided by 255) on frames decoded from the saved video. The recording computed them on the frames before
    encoding, so these are close, not identical: --check <episode> compares both methods on a row that survived.
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import av
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

from lerobot.datasets.compute_stats import RunningQuantileStats, auto_downsample_height_width, compute_episode_stats
from lerobot.utils.utils import flatten_dict

ROWS_PER_GROUP = 10  # LeRobot's metadata buffer size: the row groups a normal file has


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def camera_stats(video, start, n, fps):
    """Per-channel stats of n frames from `start` seconds, as the streaming encoder computes them."""
    tracker, got = RunningQuantileStats(), 0
    with av.open(str(video)) as c:
        s = c.streams.video[0]
        c.seek(int(max(0.0, start - 1.0) / s.time_base), stream=s, backward=True)
        for frame in c.decode(s):
            t = float(frame.pts * s.time_base)
            if t < start - 0.5 / fps:
                continue
            if got == n:
                break
            img = frame.to_ndarray(format="rgb24").transpose(2, 0, 1)  # HWC -> CHW, as in video_utils
            small = auto_downsample_height_width(img)
            tracker.update(small.transpose(1, 2, 0).reshape(-1, small.shape[0]))
            got += 1
    if got != n:
        sys.exit(f"{video}: decoded {got} frames from {start:.3f} s, expected {n}")
    st = tracker.get_statistics()
    return {k: v if k == "count" else np.squeeze(v.reshape(1, -1, 1, 1) / 255.0, axis=0) for k, v in st.items()}


def build_row(root, info, data, tasks, ep, video_pos):
    feats = info["features"]
    fps = info["fps"]
    g = data[data["episode_index"] == ep]
    n = len(g)
    buf = {}
    for k, ft in feats.items():
        if ft["dtype"] == "video":
            continue
        col = g[k].to_numpy()
        buf[k] = np.stack(col) if isinstance(col[0], (list, np.ndarray)) else col
    numeric = {k: v for k, v in feats.items() if v["dtype"] != "video"}
    stats = compute_episode_stats(buf, numeric)
    row = {"episode_index": ep, "tasks": sorted({tasks[int(t)] for t in g["task_index"]}), "length": n,
           "data/chunk_index": 0, "data/file_index": 0,
           "dataset_from_index": int(g["index"].iloc[0]), "dataset_to_index": int(g["index"].iloc[-1]) + 1}
    for k, ft in feats.items():
        if ft["dtype"] != "video":
            continue
        chunk, file, t, durations = video_pos[k]
        if file + 1 in durations and abs(t - durations[file]) < 0.5 / fps:  # this file is used up: next file
            file, t = file + 1, 0.0
        video = root / info["video_path"].format(video_key=k, chunk_index=chunk, file_index=file)
        stats[k] = camera_stats(video, t, n, fps)
        row.update({f"videos/{k}/chunk_index": chunk, f"videos/{k}/file_index": file,
                    f"videos/{k}/from_timestamp": t, f"videos/{k}/to_timestamp": t + n / fps})
        video_pos[k] = (chunk, file, t + n / fps, durations)
    row.update({"meta/episodes/chunk_index": 0, "meta/episodes/file_index": 0})
    row.update({k: v.tolist() if isinstance(v, np.ndarray) else v for k, v in flatten_dict({"stats": stats}).items()})
    return row


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("root", type=Path, help="the dataset folder (its data parquet must be readable)")
    ap.add_argument("--partial", type=Path, required=True, help="the surviving meta/episodes rows, readable")
    ap.add_argument("--out", type=Path, help="where to write the complete meta/episodes parquet")
    ap.add_argument("--check", type=int, help="rebuild this surviving row and compare it with the recorded one")
    ap.add_argument("--data", type=Path, nargs="+", help="readable data parquet(s), if the ones in the dataset are not yet")
    a = ap.parse_args()
    os.chdir(Path(os.environ.get("LAB_DATA", Path.home() / "lerobot")).expanduser())  # the paths given are inside the data folder, as before
    info = json.loads((a.root / "meta/info.json").read_text())
    data = pa.concat_tables([pq.read_table(p) for p in (a.data or sorted((a.root / "data").glob("*/*.parquet")))]).to_pandas()
    tasks = {int(v): k for k, v in pq.read_table(a.root / "meta/tasks.parquet").to_pandas()["task_index"].items()}
    old = pq.read_table(a.partial)
    rows = old.to_pylist()
    have = {r["episode_index"] for r in rows}
    durations = {}
    for k, ft in info["features"].items():
        if ft["dtype"] == "video":
            files = sorted((a.root / "videos" / k).glob("*/*.mp4"))
            durations[k] = {int(p.stem.split("-")[1]): duration(p) for p in files}

    def pos_after(r):  # where each camera's video stands after row r
        return {k: (r[f"videos/{k}/chunk_index"], r[f"videos/{k}/file_index"], r[f"videos/{k}/to_timestamp"], durations[k])
                for k in durations}

    if a.check is not None:
        prev = pos_after(rows[a.check - 1]) if a.check else {k: (0, 0, 0.0, durations[k]) for k in durations}
        got, rec = build_row(a.root, info, data, tasks, a.check, prev), rows[a.check]
        worst = {}
        for key, v in rec.items():
            diff = np.abs(np.asarray(got[key], dtype=float) - np.asarray(v, dtype=float)).max() if key != "tasks" else 0
            if key == "tasks" and got[key] != v:
                sys.exit(f"tasks differ: {got[key]} vs {v}")
            group = "camera stats" if key.startswith("stats/observation.images") else \
                    "other stats" if key.startswith("stats/") else "index fields"
            worst[group] = max(worst.get(group, 0.0), float(diff))
        print(f"episode {a.check}: largest difference rebuilt vs recorded: " +
              ", ".join(f"{g} {d:.2e}" for g, d in worst.items()))
        return

    missing = sorted(set(int(e) for e in data["episode_index"].unique()) - have)
    if not missing:
        sys.exit("no rows are missing")
    if missing[0] != max(have) + 1 or missing != list(range(missing[0], missing[-1] + 1)):
        sys.exit(f"only a run of missing rows right after the surviving ones can be rebuilt, got {missing}")
    pos = pos_after(rows[-1])
    for ep in missing:
        rows.append(build_row(a.root, info, data, tasks, ep, pos))
        if set(rows[-1]) != set(old.schema.names):
            sys.exit(f"episode {ep}: rebuilt columns differ from the surviving rows': "
                     f"{sorted(set(rows[-1]) ^ set(old.schema.names))[:6]}")
        print(f"  episode {ep}: {rows[-1]['length']} frames, {rows[-1]['tasks'][0]}")
    for k, (chunk, file, t, durs) in pos.items():
        if file != max(durs) or abs(t - durs[file]) > 0.5 / info["fps"]:
            sys.exit(f"{k}: the rebuilt rows end at {t:.3f} s in file {file}, but the last video file is "
                     f"{max(durs)} and lasts {durs[max(durs)]:.3f} s: not written")
    table = pa.Table.from_pylist(rows, schema=old.schema)
    with pq.ParquetWriter(a.out, schema=table.schema, compression="snappy", use_dictionary=True) as w:
        for i in range(0, table.num_rows, ROWS_PER_GROUP):
            w.write_table(table.slice(i, ROWS_PER_GROUP))
    print(f"{a.out}: {table.num_rows} episodes ({len(missing)} rebuilt); every camera ends at its last video file's end")


if __name__ == "__main__":
    main()
