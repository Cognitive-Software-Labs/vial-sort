"""Copy a LeRobot v3 dataset into Isaac 0.5's SO-101 joint convention, with Isaac's ranges widened to fit.

    lab/.venv/bin/python lab/training/isaac/make_isaac_dataset.py \
        data/vial-sort-ws220_canon_cams_wrist_top_down_trim data/vial-sort-ws220_isaac \
        --isaac-stats ~/isaac/ckpt/Isaac-0.5-SO100_101/recorded_policy/isaac_stats.json

WHY. The Isaac-0.5-SO100_101 checkpoint was trained in the OLD LeRobot joint convention; our arm is
calibrated with current LeRobot. Its config documents the conversion for SO-100/101
(model = signs * ours + offsets, signs [1,-1,1,1,1,1], offsets [0,90,90,0,0,0]). The fork can apply it
inside the processors, but the released package has those steps switched off and the trainer refuses a
config that disagrees with the saved steps. Converting the training copy itself keeps the package as
released; at inference lab/evaluation/isaac/offline_check.py (and later the arm runner) switch the converter on.

NORMALISATION. Isaac maps the 1st..99th percentile of each joint to -1..+1 and clips training actions
there. By default a fine-tune would replace Isaac's own percentiles with ours, which changes what every
normalised value means to the model -- the same thing that broke B's grasp on 4 Nov
(ee/ROLLOUT_ws220_ft4000_4nov.md in the data folder). Keeping Isaac's percentiles unchanged instead clips ~5% of our
frames (wrist_flex goes to -103 deg against Isaac's -75). So stats.json gets, per joint, Isaac's
q01/q99 widened only as far as our own q01/q99 reach (wrist_flex ~16%, the others <=3%). Isaac's
fine-tune reads q01/q99 from stats.json, so this is what it trains with.

HOW. data/*.parquet rewritten with observation.state and action converted; videos hard-linked;
meta copied, with the per-episode stats converted too. meta/isaac_conversion.json records it all.

CLOCK. Isaac's model time is frame_index / fps from an episode's first row, and its trainer requires
index == dataset_from_index + frame_index. lab/recording/trim_idle.py keeps the original frame_index, so it is
renumbered 0..len-1 per episode here (time 0 = just before the arm moves, as at the start of a rollout).
`timestamp` is kept: the loader decodes video at from_timestamp + timestamp.

HELD-OUT EPISODES. --drop-episodes 7,34,... leaves episodes out (lab/evaluation/isaac/offline_check.py scores
them, so the fine-tune must never see them). Their rows go; `index` and `episode_index` are renumbered
0..N-1; every kept row keeps its `timestamp` and every kept episode its video from/to_timestamp, so
each row still decodes its own frame (the same scheme as lab/recording/trim_idle.py). LeRobot's own
delete_episodes fails on this dataset (episode metadata schema mismatch).
"""
import argparse
import json
import os
import shutil
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

SIGNS = np.array([1, -1, 1, 1, 1, 1], dtype=np.float64)
OFFSETS = np.array([0, 90, 90, 0, 0, 0], dtype=np.float64)
JOINT_KEYS = {"observation.state": "proprio", "action": "action"}
QUANTS = ["q01", "q10", "q50", "q90", "q99"]


def to_model(x):
    return x * SIGNS + OFFSETS


def convert_stats(d):
    """Affine-convert a LeRobot stats dict; a negative sign swaps min/max and mirrored quantiles."""
    neg = SIGNS < 0
    out = dict(d)
    g = {k: np.asarray(d[k], dtype=np.float64) for k in d if k != "count"}
    out["mean"] = to_model(g["mean"])
    out["std"] = g["std"]
    out["min"] = np.where(neg, to_model(g["max"]), to_model(g["min"]))
    out["max"] = np.where(neg, to_model(g["min"]), to_model(g["max"]))
    for q in QUANTS:
        if q in g:
            mirror = f"q{100 - int(q[1:]):02d}"
            out[q] = np.where(neg, to_model(g[mirror]), to_model(g[q]))
    return {k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in out.items()}


def column_to_numpy(col):
    arr = col.combine_chunks()
    return np.asarray(arr.flatten(), dtype=np.float64).reshape(len(arr), -1), arr.type


def numpy_to_column(x, typ):
    flat = pa.array(x.ravel().astype(np.float32), type=pa.float32())
    if pa.types.is_fixed_size_list(typ):
        return pa.FixedSizeListArray.from_arrays(flat, typ.list_size)
    offsets = pa.array(np.arange(0, x.size + 1, x.shape[1], dtype=np.int32))
    return pa.ListArray.from_arrays(offsets, flat)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--isaac-stats", required=True, help="isaac_stats.json of the checkpoint to fine-tune")
    ap.add_argument("--drop-episodes", default="", help="comma list of episode_index to leave out")
    args = ap.parse_args()
    os.chdir(Path(os.environ.get("LAB_DATA", Path.home() / "lerobot")).expanduser())  # relative paths are in the data folder
    src, dst = Path(args.src), Path(args.dst)
    if dst.exists():
        raise SystemExit(f"{dst} exists; remove it first")
    pooled = json.loads(Path(args.isaac_stats).expanduser().read_text())
    drop = {int(e) for e in args.drop_episodes.split(",") if e.strip()}

    # episode renumbering: kept episodes in their original order -> 0..M-1
    src_eps = pd.concat(pd.read_parquet(f) for f in sorted(src.glob("meta/episodes/*/*.parquet")))
    old_eps = sorted(int(e) for e in src_eps["episode_index"])
    if not drop <= set(old_eps):
        raise SystemExit(f"--drop-episodes not in the dataset: {sorted(drop - set(old_eps))}")
    new_ep = {e: i for i, e in enumerate(e for e in old_eps if e not in drop)}

    # Isaac's clock is frame_index / fps from the episode's first row, and its trainer checks
    # index == dataset_from_index + frame_index. A trimmed copy keeps the original frame_index (and
    # timestamp, which video decoding needs), so frame_index is renumbered 0..len-1 per episode here.
    kept_rows = {}
    for f in sorted(src.glob("data/*/*.parquet")):
        for e, c in zip(*np.unique(np.asarray(pq.read_table(f, columns=["episode_index"]).column(0)),
                                   return_counts=True)):
            if int(e) not in drop:
                kept_rows[new_ep[int(e)]] = kept_rows.get(new_ep[int(e)], 0) + int(c)
    starts = np.concatenate([[0], np.cumsum([kept_rows[e] for e in range(len(new_ep))])])

    # 1. data parquet: held-out rows dropped, index/episode_index/frame_index renumbered, joints converted
    frames = {k: [] for k in JOINT_KEYS}
    next_index = 0
    ep_rows = {}                                    # new episode -> (first index, last index + 1)
    for f in sorted(src.glob("data/*/*.parquet")):
        t = pq.read_table(f)
        meta = t.schema.metadata
        ep = np.asarray(t.column("episode_index"))
        t = t.filter(pa.array(~np.isin(ep, list(drop))))
        order = np.argsort(np.asarray(t.column("index")), kind="stable")
        if not (order == np.arange(len(order))).all():
            raise SystemExit(f"{f}: rows not sorted by index")
        n = t.num_rows
        new_index = np.arange(next_index, next_index + n, dtype=np.int64)
        next_index += n
        eps = np.asarray([new_ep[int(e)] for e in np.asarray(t.column("episode_index"))], dtype=np.int64)
        for e in np.unique(eps):
            rows = new_index[eps == e]
            a, b = ep_rows.get(int(e), (int(rows[0]), int(rows[-1]) + 1))
            ep_rows[int(e)] = (min(a, int(rows[0])), max(b, int(rows[-1]) + 1))
        frame_index = new_index - starts[eps]
        if (frame_index < 0).any() or (frame_index >= np.asarray([kept_rows[int(e)] for e in eps])).any():
            raise SystemExit(f"{f}: episode rows are not contiguous in index order")
        for col, values in (("index", new_index), ("episode_index", eps), ("frame_index", frame_index)):
            i = t.schema.get_field_index(col)
            t = t.set_column(i, t.schema.field(i), pa.array(values, type=t.schema.field(i).type))
        for key in JOINT_KEYS:
            x, typ = column_to_numpy(t.column(key))
            y = to_model(x)
            frames[key].append(y)
            i = t.schema.get_field_index(key)
            t = t.set_column(i, t.schema.field(i), numpy_to_column(y, typ))
        t = t.replace_schema_metadata(meta)
        out = dst / f.relative_to(src)
        out.parent.mkdir(parents=True, exist_ok=True)
        pq.write_table(t, out)

    # 2. videos, hard-linked
    for f in sorted(src.glob("videos/**/*")):
        if f.is_file():
            out = dst / f.relative_to(src)
            out.parent.mkdir(parents=True, exist_ok=True)
            os.link(f, out)

    # 3. meta: info/tasks copied, episodes renumbered, per-episode stats converted, stats.json rebuilt
    shutil.copytree(src / "meta", dst / "meta")
    for f in sorted((dst / "meta").glob("episodes/*/*.parquet")):
        df = pd.read_parquet(f)
        df = df[~df["episode_index"].isin(list(drop))].reset_index(drop=True)
        df["episode_index"] = [new_ep[int(e)] for e in df["episode_index"]]
        df["dataset_from_index"] = [ep_rows[int(e)][0] for e in df["episode_index"]]
        df["dataset_to_index"] = [ep_rows[int(e)][1] for e in df["episode_index"]]
        if not (df["dataset_to_index"] - df["dataset_from_index"] == df["length"]).all():
            raise SystemExit(f"{f}: episode lengths disagree with the data rows")
        for key in JOINT_KEYS:
            names = [c for c in df.columns if c.startswith(f"stats/{key}/")]
            converted = {c: [] for c in names if not c.endswith("/count")}
            for r in range(len(df)):
                d = {c.split("/")[-1]: df.at[r, c] for c in names}
                conv = convert_stats(d)
                for c in converted:
                    converted[c].append(np.asarray(conv[c.split("/")[-1]], dtype=df.at[r, c].dtype))
            for c, values in converted.items():
                df[c] = values
        df.to_parquet(f, index=False)

    stats = json.loads((src / "meta" / "stats.json").read_text())
    record = {"source": str(src), "joint_signs": SIGNS.tolist(), "joint_offsets": OFFSETS.tolist(),
              "isaac_stats": str(args.isaac_stats), "joints": {}}
    for key, pkey in JOINT_KEYS.items():
        x = np.concatenate(frames[key])
        q = {qq: np.quantile(x, int(qq[1:]) / 100, axis=0) for qq in QUANTS}
        p01 = np.asarray(pooled[pkey]["q01"], dtype=np.float64)
        p99 = np.asarray(pooled[pkey]["q99"], dtype=np.float64)
        q01 = np.minimum(p01, q["q01"])
        q99 = np.maximum(p99, q["q99"])
        stats[key] = {
            "min": x.min(0).tolist(), "max": x.max(0).tolist(), "mean": x.mean(0).tolist(),
            "std": x.std(0).tolist(), "count": [int(len(x))],
            "q01": q01.tolist(), "q10": q["q10"].tolist(), "q50": q["q50"].tolist(),
            "q90": q["q90"].tolist(), "q99": q99.tolist(),
        }
        record["joints"][key] = {
            "isaac_q01": p01.tolist(), "isaac_q99": p99.tolist(),
            "ours_q01": q["q01"].tolist(), "ours_q99": q["q99"].tolist(),
            "used_q01": q01.tolist(), "used_q99": q99.tolist(),
            "widened_pct": np.round(100 * ((q99 - q01) / (p99 - p01) - 1), 1).tolist(),
        }
    (dst / "meta" / "stats.json").write_text(json.dumps(stats, indent=4))
    info = json.loads((dst / "meta" / "info.json").read_text())
    info["total_episodes"], info["total_frames"] = len(new_ep), next_index
    info["splits"] = {"train": f"0:{len(new_ep)}"}
    (dst / "meta" / "info.json").write_text(json.dumps(info, indent=4))
    record["dropped_episodes"] = sorted(drop)
    record["episode_map"] = {str(k): v for k, v in new_ep.items()}
    (dst / "meta" / "isaac_conversion.json").write_text(json.dumps(record, indent=1))
    for key in JOINT_KEYS:
        print(key, "widened %:", record["joints"][key]["widened_pct"])
    print(f"wrote {dst}")


if __name__ == "__main__":
    main()
