"""Copy a LeRobot v3 dataset without some episodes. Videos are hard-linked, nothing is re-encoded.

    lab/.venv/bin/python lab/recording/drop_episodes.py <src> <dst> --drop 7,34,61,88,115,142,169,196

WHY. The π0.5 run that pairs with Isaac (25 Nov) must train on exactly Isaac's 212 episodes: ws220 minus the 8
held-out episodes that lab/evaluation/isaac/offline_check.py scores. `--dataset.episodes` can't do it, because the
no-operator start swap (lab/training/pi05/noop_start.py) needs the full dataset (relative index == `index`), and
LeRobot's own delete_episodes fails on these datasets (episode metadata schema mismatch) and would re-encode.

WHAT CHANGES. Rows of the dropped episodes go; `index` and `episode_index` are renumbered 0..N-1 in the original
order; every kept row keeps its `timestamp` and `frame_index`, and every kept episode its video
from/to_timestamp, so each row still decodes its own frame (the same scheme as lab/recording/trim_idle.py and
lab/training/isaac/make_isaac_dataset.py). meta/stats.json is copied UNCHANGED on purpose: these datasets carry the
pinned quantiles, and recomputing them is what broke B's grasp on 4 Nov (memory: quantile mismatch).
meta/dropped_episodes.json records the source, the dropped episodes and the old -> new episode map.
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--drop", required=True, help="comma list of episode_index to leave out")
    args = ap.parse_args()
    os.chdir(Path(os.environ.get("LAB_DATA", Path.home() / "lerobot")).expanduser())  # the paths given are inside the data folder, as before
    src, dst = Path(args.src), Path(args.dst)
    if dst.exists():
        raise SystemExit(f"{dst} exists; remove it first")
    drop = {int(e) for e in args.drop.split(",") if e.strip()}

    src_eps = pd.concat(pd.read_parquet(f) for f in sorted(src.glob("meta/episodes/*/*.parquet")))
    old_eps = sorted(int(e) for e in src_eps["episode_index"])
    if not drop <= set(old_eps):
        raise SystemExit(f"--drop not in the dataset: {sorted(drop - set(old_eps))}")
    new_ep = {e: i for i, e in enumerate(e for e in old_eps if e not in drop)}

    # 1. data parquet: dropped rows go, index / episode_index renumbered
    next_index, ep_rows = 0, {}
    for f in sorted(src.glob("data/*/*.parquet")):
        t = pq.read_table(f)
        meta = t.schema.metadata
        t = t.filter(pa.array(~np.isin(np.asarray(t.column("episode_index")), list(drop))))
        if not (np.diff(np.asarray(t.column("index"))) > 0).all():
            raise SystemExit(f"{f}: rows not sorted by index")
        n = t.num_rows
        new_index = np.arange(next_index, next_index + n, dtype=np.int64)
        next_index += n
        eps = np.asarray([new_ep[int(e)] for e in np.asarray(t.column("episode_index"))], dtype=np.int64)
        for e in np.unique(eps):
            rows = new_index[eps == e]
            if len(rows) != rows[-1] - rows[0] + 1:
                raise SystemExit(f"{f}: episode {e} rows are not contiguous")
            if int(e) in ep_rows:                      # an episode continued from the previous file
                a, b = ep_rows[int(e)]
                if int(rows[0]) != b:
                    raise SystemExit(f"{f}: episode {e} split across files with a gap")
                ep_rows[int(e)] = (a, int(rows[-1]) + 1)
            else:
                ep_rows[int(e)] = (int(rows[0]), int(rows[-1]) + 1)
        for col, values in (("index", new_index), ("episode_index", eps)):
            i = t.schema.get_field_index(col)
            t = t.set_column(i, t.schema.field(i), pa.array(values, type=t.schema.field(i).type))
        out = dst / f.relative_to(src)
        out.parent.mkdir(parents=True, exist_ok=True)
        pq.write_table(t.replace_schema_metadata(meta), out)

    # 2. videos, hard-linked (the dropped episodes' frames stay inside the shared mp4 files, unreferenced)
    for f in sorted(src.glob("videos/**/*")):
        if f.is_file():
            out = dst / f.relative_to(src)
            out.parent.mkdir(parents=True, exist_ok=True)
            os.link(f, out)

    # 3. meta: episodes renumbered with their new row ranges; stats.json, tasks and the rest copied as they are
    shutil.copytree(src / "meta", dst / "meta")
    for f in sorted((dst / "meta").glob("episodes/*/*.parquet")):
        df = pd.read_parquet(f)
        df = df[~df["episode_index"].isin(list(drop))].reset_index(drop=True)
        df["episode_index"] = [new_ep[int(e)] for e in df["episode_index"]]
        df["dataset_from_index"] = [ep_rows[int(e)][0] for e in df["episode_index"]]
        df["dataset_to_index"] = [ep_rows[int(e)][1] for e in df["episode_index"]]
        if not (df["dataset_to_index"] - df["dataset_from_index"] == df["length"]).all():
            raise SystemExit(f"{f}: episode lengths disagree with the data rows")
        df.to_parquet(f, index=False)

    info = json.loads((dst / "meta" / "info.json").read_text())
    info["total_episodes"], info["total_frames"] = len(new_ep), next_index
    info["splits"] = {"train": f"0:{len(new_ep)}"}
    (dst / "meta" / "info.json").write_text(json.dumps(info, indent=4))
    (dst / "meta" / "dropped_episodes.json").write_text(json.dumps(
        {"source": str(src), "dropped_episodes": sorted(drop),
         "episode_map": {str(k): v for k, v in new_ep.items()},
         "stats": "meta/stats.json copied unchanged from the source (pinned quantiles)"}, indent=1))
    print(f"wrote {dst}: {len(new_ep)} episodes, {next_index} frames (dropped {sorted(drop)})", flush=True)
    os._exit(0)  # torch+pyarrow abort at interpreter exit (memory: torch-pyarrow-exit-abort)


if __name__ == "__main__":
    main()
