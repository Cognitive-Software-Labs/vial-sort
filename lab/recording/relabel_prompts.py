"""Copy a LeRobot v3 dataset with every episode's prompt rewritten from the sort sheet.

    lab/.venv/bin/python lab/recording/relabel_prompts.py data/vial-sort-ws100_trim data/vial-sort-ws100_trim_canon \
        --sheet lab/recording/sheets/SORT_SHEET_WS.txt

WHY. vial-sort-ws100 words each prompt one of 4 ways ("slot 3", "the third slot",
"hole 3", "spot 3"), so each slot number gets only a few demos per role per
wording, and pi05 never learned to read the numbers (arm tests 2026-10-19: a
middle vial beat the asked source, "slot 1" pulled the source to R1, every
destination ended at L3). One wording -- the one the rollouts use -- gives every
number in every role clean repeats:
    "Move the vial from position S of the X rack to slot D of the Y rack."
    "Move the vial from position S of the X rack to the bin."

HOW. Metadata only: videos hard-linked; data rows copied with a new task_index;
meta/tasks.parquet, the episodes' `tasks` and their task_index stats rewritten;
stats.json copied unchanged. The episode -> (source, destination) map comes from
the sheet via lab/recording/relabel_positions.parse_sheet, so it cannot drift from the labels.

--episodes 0-N keeps only that PREFIX (e.g. ws100's runs 1-14 = 0-69, dropping the dark
runs 15-20). A prefix keeps every episode number and frame index as it is, so nothing is
renumbered and the sheet still matches; files holding only dropped episodes are left out
(videos are linked only if a kept episode points at them), and stats.json is rebuilt from
the kept episodes' own per-episode stats -- the same aggregate_stats a recording of only
those episodes would have written (checked: on all 100 ws100 episodes it reproduces
stats.json to 3e-9). Never re-encodes, unlike lerobot-edit-dataset delete_episodes.

    lab/.venv/bin/python lab/recording/relabel_prompts.py data/vial-sort-ws100 data/vial-sort-ws100_canon70 \
        --sheet lab/recording/sheets/SORT_SHEET_WS.txt --episodes 0-69

--sheet-offset K: this dataset's episode 0 is sheet episode K. vial-sort-ws-contrast-depth
starts at sheet ep 051 (runs 18-50 went into their own dataset because depth changed its
features), so it is relabelled with --sheet-offset 51; the episode numbers stay 0-98.

    lab/.venv/bin/python lab/recording/relabel_prompts.py data/vial-sort-ws-contrast-depth \
        data/vial-sort-ws-contrast-depth_canon --sheet lab/recording/sheets/SORT_SHEET_WS_CONTRAST.txt --sheet-offset 51
"""
import argparse
import json
import os
import re
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB / "recording"))
from relabel_positions import parse_sheet  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("src")
p.add_argument("dst")
p.add_argument("--sheet", required=True)
p.add_argument("--episodes", metavar="0-N", help="keep only this prefix of episodes (see HOW)")
p.add_argument("--sheet-offset", type=int, default=0, metavar="K", help="dataset ep 0 = sheet ep K")
p.add_argument("--dry-run", action="store_true")
a = p.parse_args()
a.sheet = os.path.abspath(a.sheet)  # the sheet is in lab/: given from where you are
os.chdir(Path(os.environ.get("LAB_DATA", Path.home() / "lerobot")).expanduser())  # src and dst are inside the data folder, as before
src, dst = Path(a.src), Path(a.dst)
if dst.exists() and not a.dry_run:
    raise SystemExit(f"{dst} exists -- remove it or pick another name")


def canonical(source, dest):
    head = f"Move the vial from position {source[1]} of the {source[0]} rack"
    return f"{head} to the bin." if dest[0] == "bin" else f"{head} to slot {dest[1]} of the {dest[0]} rack."


sheet = parse_sheet(Path(a.sheet))
ep_files = sorted(src.glob("meta/episodes/chunk-*/file-*.parquet"))
episodes = sorted(int(e) for f in ep_files for e in pd.read_parquet(f, columns=["episode_index"])["episode_index"])
n_src = len(episodes)
if a.episodes:
    m = re.fullmatch(r"0-(\d+)", a.episodes.strip())
    if not m:
        raise SystemExit(f"--episodes must be a prefix '0-N', got {a.episodes!r}")
    last = int(m.group(1))
    if episodes[: last + 1] != list(range(last + 1)):
        raise SystemExit(f"--episodes {a.episodes}: the dataset has episodes {episodes[0]}-{episodes[-1]} ({n_src}), not 0-{last}")
    episodes = list(range(last + 1))
keep = set(episodes)
off = a.sheet_offset
missing = [e for e in episodes if e + off not in sheet]
if missing:
    raise SystemExit(f"episodes missing from the sheet (sheet offset {off}): {missing[:10]}")
text = {e: canonical(*sheet[e + off]) for e in episodes}
tasks = sorted(set(text.values()))
task_idx = {t: i for i, t in enumerate(tasks)}
ep_task = {e: task_idx[text[e]] for e in episodes}
if a.episodes:
    print(f"keeping episodes 0-{episodes[-1]}: {len(episodes)} of {n_src}")
if off:
    print(f"sheet offset {off}: dataset ep 0-{episodes[-1]} = sheet ep {off:03d}-{episodes[-1] + off:03d}")
print(f"{len(episodes)} episodes -> {len(tasks)} distinct prompts, e.g.")
for t in tasks[:3]:
    print("   ", t)


def done():
    # torch 2.11 + pyarrow 24 (lerobot is imported via relabel_positions) abort at interpreter
    # exit about half the time ("terminate called without an active exception", code 134),
    # after all work is done; skipping the static destructors avoids it.
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(0)


if a.dry_run:
    done()

dst.mkdir(parents=True)
n_frames = 0
for f in sorted(src.glob("data/chunk-*/file-*.parquet")):
    d = pd.read_parquet(f)
    d = d[d["episode_index"].isin(keep)].reset_index(drop=True)
    if d.empty:
        continue
    n_frames += len(d)
    d["task_index"] = d["episode_index"].map(ep_task).astype(d["task_index"].dtype)
    out = dst / f.relative_to(src)
    out.parent.mkdir(parents=True, exist_ok=True)
    d.to_parquet(out, index=False)

kept_meta = []
for f in ep_files:
    m = pd.read_parquet(f)
    m = m[m["episode_index"].isin(keep)].reset_index(drop=True)
    if m.empty:
        continue
    m["tasks"] = m["episode_index"].map(lambda e: [text[int(e)]])
    # per-episode stats of task_index: the episode now has one constant index
    for col in [c for c in m.columns if c.startswith("stats/task_index/")]:
        stat = col.rsplit("/", 1)[1]
        def value(row, stat=stat, col=col):
            old = np.asarray(row[col])
            if stat == "count":
                return old
            if stat == "std":
                return np.zeros_like(old, dtype=float)
            return np.full_like(old, ep_task[int(row["episode_index"])], dtype=old.dtype)
        m[col] = m.apply(value, axis=1)
    out = dst / f.relative_to(src)
    out.parent.mkdir(parents=True, exist_ok=True)
    m.to_parquet(out, index=False)
    kept_meta.append(m)
meta = pd.concat(kept_meta).sort_values("episode_index")

pd.DataFrame({"task_index": range(len(tasks))}, index=pd.Index(tasks, name="task")).to_parquet(dst / "meta/tasks.parquet")
info = json.loads((src / "meta/info.json").read_text())
info["total_tasks"] = len(tasks)
if a.episodes:
    info["total_episodes"] = len(episodes)
    info["total_frames"] = n_frames
    info["splits"] = {"train": f"0:{len(episodes)}"}
(dst / "meta/info.json").write_text(json.dumps(info, indent=4))
if a.episodes:
    from lerobot.datasets.compute_stats import aggregate_stats
    from lerobot.datasets.io_utils import write_stats

    def arr(v):
        if isinstance(v, np.ndarray) and v.dtype == object:
            return np.array([arr(x) for x in v], dtype=float)
        return np.asarray(v, dtype=float)

    names = json.loads((src / "meta/stats.json").read_text())
    per_ep = [{ft: {st: arr(row[f"stats/{ft}/{st}"]).astype(np.int64) if st == "count" else arr(row[f"stats/{ft}/{st}"])
                    for st in stats} for ft, stats in names.items()}
              for _, row in meta.iterrows()]
    write_stats(aggregate_stats(per_ep), dst)
else:
    shutil.copy2(src / "meta/stats.json", dst / "meta/stats.json")
videos = list(src.glob("videos/**/*.mp4"))
if a.episodes:   # only the files a kept episode points at
    used = {info["video_path"].format(video_key=k, chunk_index=int(c), file_index=int(fi))
            for k in (x[len("videos/"):-len("/chunk_index")] for x in meta.columns
                      if x.startswith("videos/") and x.endswith("/chunk_index"))
            for c, fi in zip(meta[f"videos/{k}/chunk_index"], meta[f"videos/{k}/file_index"], strict=True)}
    videos = [v for v in videos if str(v.relative_to(src)) in used]
for v in videos:
    out = dst / v.relative_to(src)
    out.parent.mkdir(parents=True, exist_ok=True)
    os.link(v, out)
print(f"wrote {dst}: {len(episodes)} episodes, {info['total_frames']} frames, {len(videos)} video files linked")
done()
