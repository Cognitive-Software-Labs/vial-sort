"""After run 50: turn the recordings into the training sets. CPU only -- no arm, no GPU.

    bash lab/recording/build_ws220.sh       (runs this file)

IN (never modified):
  data/vial-sort-ws100_canon70       old 70 = ws100 runs 1-14, canonical prompts (built 3 Nov)
  data/vial-sort-ws-contrast         sheet ep 000-050 (runs 01-17, 28 Oct), 5 RGB cameras
  data/vial-sort-ws-contrast-depth   sheet ep 051-149 (runs 18-50), 5 RGB cameras + rs_depth
OUT, in order:
  1  data/vial-sort-ws-contrast_canon              51  prompt rewritten from the sheet (adds the destination)
  2  data/vial-sort-ws-contrast-depth_canon        99  the same, RGB + depth    -> depth models (later)
  3  data/vial-sort-ws-contrast-depth_canon_rgb    99  rs_depth removed
  4  data/vial-sort-ws-contrast150_canon          150  1 + 3; episode number = sheet episode number
  5  (screen of 4: can the first frame alone name the destination? must be near chance)
  6  data/vial-sort-ws220_canon                   220  old 70 first, then 4      -> pi05 / FLUX (RGB)
       + meta/episode_sources.csv (and a copy at lab/recording/sheets/EPISODE_SOURCES_ws220.csv)
  7  checks on 6: counts, no depth, every prompt = the sheet, first frames identical to the
     recordings, q01/q99 present
  8  data/vial-sort-ws220_canon_trim                   the idle-trimmed copy lab/training/pi05/train.sh
                                                       trains on (built here so a bad trim shows now)
A finished step is skipped on a rerun, so after fixing a problem just run it again.
It stops at the first problem and says what to remove.

Env (testing only): OUT=<dir> writes there instead of data/; C2=<root> another depth set;
PARTIAL=1 accepts fewer than 99 depth episodes and skips the copy in lab/recording/sheets/.
"""
import csv
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

LAB = Path(__file__).resolve().parents[1]
os.chdir(Path(os.environ.get("LAB_DATA", Path.home() / "lerobot")).expanduser())  # data/ resolves in the data folder, as before
sys.path.insert(0, str(LAB / "recording"))
from relabel_positions import parse_sheet  # noqa: E402

PY, EDIT = str(LAB / ".venv/bin/python"), str(LAB / ".venv/bin/lerobot-edit-dataset")
HF = "sari-abdan"
SHEET_OLD, SHEET = LAB / "recording/sheets/SORT_SHEET_WS.txt", LAB / "recording/sheets/SORT_SHEET_WS_CONTRAST.txt"
LOG = LAB / "recording/sheets/RECORDING_LOG_CONTRAST.csv"
OUT = Path(os.environ.get("OUT", "data"))
PARTIAL = os.environ.get("PARTIAL") == "1"
OLD = Path("data/vial-sort-ws100_canon70")
C1 = Path(os.environ.get("C1", "data/vial-sort-ws-contrast"))
C2 = Path(os.environ.get("C2", "data/vial-sort-ws-contrast-depth"))
N_OLD, N1, N2_FULL = 70, 51, 99          # C2's ep 0 = sheet ep 51 = merged ep 121
DEPTH = "observation.images.rs_depth"
CANON1 = OUT / "vial-sort-ws-contrast_canon"
CANON2 = OUT / "vial-sort-ws-contrast-depth_canon"
CANON2_RGB = OUT / "vial-sort-ws-contrast-depth_canon_rgb"
C150 = OUT / "vial-sort-ws-contrast150_canon"
WS220 = OUT / "vial-sort-ws220_canon"
WS220_TRIM = OUT / "vial-sort-ws220_canon_trim"


def finish(code=0):
    # torch 2.11 + pyarrow 24 abort at interpreter exit about half the time (code 134), after
    # the work is done; skipping the static destructors avoids it.
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(code)


def stop(msg):
    print(f"\n!! STOPPED: {msg}")
    finish(1)


def info(root):
    return json.loads((Path(root) / "meta/info.json").read_text())


def episodes(root):
    files = sorted(Path(root).glob("meta/episodes/chunk-*/file-*.parquet"))
    return pd.concat(pd.read_parquet(f) for f in files).sort_values("episode_index").reset_index(drop=True)


def frame0(root, ep):
    """state + action of an episode's first row, read straight from the parquet."""
    for f in sorted(Path(root).glob("data/chunk-*/file-*.parquet")):
        d = pd.read_parquet(f, columns=["episode_index", "frame_index", "observation.state", "action"])
        row = d[(d.episode_index == ep) & (d.frame_index == 0)]
        if len(row):
            return np.concatenate([np.asarray(row.iloc[0]["observation.state"]), np.asarray(row.iloc[0]["action"])])
    stop(f"{root}: episode {ep} has no frame 0")


def run(cmd):
    """Run a tool; exit 134 at the very end is the known abort at exit, the output is checked instead."""
    print("   $ " + " ".join(cmd))
    rc = subprocess.run(cmd).returncode
    if rc == 134:
        print("   (exit 134 = the known torch+pyarrow abort at exit, after the work; checking the output)")
    elif rc != 0:
        stop(f"the command above failed with exit code {rc}")


def build(n, title, out, n_eps, make):
    print(f"\n== {n}. {title}\n   -> {out}")
    if out.exists():
        have = info(out)["total_episodes"] if (out / "meta/info.json").exists() else None
        if have == n_eps:
            print(f"   exists ({n_eps} episodes), skipped")
            return
        stop(f"{out} exists but has {have} episodes, not {n_eps} (an interrupted run?). Remove it:\n"
             f"       rm -rf {out}\n   then run this again.")
    make()
    if not (out / "meta/info.json").exists() or info(out)["total_episodes"] != n_eps:
        stop(f"{out} was not written correctly (expected {n_eps} episodes)")


def fix_meta_index(root):
    """lerobot's merge packs several source episode-metadata files into one but keeps each episode's old
    meta/episodes/{chunk,file}_index (aggregate.py adds an offset), so they point at files that don't exist.
    Training never reads them; a second merge (step 6) or any later edit does. Point them at the real file."""
    fixed = 0
    for f in sorted(Path(root).glob("meta/episodes/chunk-*/file-*.parquet")):
        c, fi = (int(x) for x in re.findall(r"\d+", f"{f.parent.name} {f.name}"))
        d = pd.read_parquet(f)
        if (d["meta/episodes/chunk_index"] != c).any() or (d["meta/episodes/file_index"] != fi).any():
            d["meta/episodes/chunk_index"] = c
            d["meta/episodes/file_index"] = fi
            d.to_parquet(f, index=False)
            fixed += 1
    if fixed:
        print(f"   fixed the episode-metadata file index in {fixed} file(s) (lerobot merge bug)")


def canonical(source, dest):
    head = f"Move the vial from position {source[1]} of the {source[0]} rack"
    return f"{head} to the bin." if dest[0] == "bin" else f"{head} to slot {dest[1]} of the {dest[0]} rack."


# ── 0. inputs ────────────────────────────────────────────────────────────────
print("== 0. inputs")
if C2 == Path("data/vial-sort-ws-contrast-depth") and \
        subprocess.run(["pgrep", "-f", "lerobot-record"], capture_output=True).returncode == 0:
    stop("lerobot-record is running -- finish the recording first")
for root in (OLD, C1, C2):
    if not (root / "meta/info.json").exists():
        stop(f"no dataset at {root}")
n2 = info(C2)["total_episodes"]
if n2 != N2_FULL and not (PARTIAL and n2 % 3 == 0 and n2 > 0):
    stop(f"{C2} has {n2} episodes, not {N2_FULL} (runs 18-50). Finish the runs first: bash lab/recording/record_contrast.sh")
for root, n in ((OLD, N_OLD), (C1, N1)):
    if info(root)["total_episodes"] != n:
        stop(f"{root} has {info(root)['total_episodes']} episodes, expected {n}")
if DEPTH in info(C1)["features"] or DEPTH in info(OLD)["features"]:
    stop(f"{C1} or {OLD} has depth -- unexpected")
if DEPTH not in info(C2)["features"]:
    stop(f"{C2} has no {DEPTH} -- was depth off? (SKIP_CAMS)")
from lerobot.datasets.feature_utils import features_equal_for_merge  # noqa: E402

rgb2 = {k: v for k, v in info(C2)["features"].items() if k != DEPTH}
if not features_equal_for_merge(info(C1)["features"], rgb2) or not features_equal_for_merge(info(OLD)["features"], rgb2):
    stop("the RGB features of the depth set differ from the 28 Oct / ws100 ones, so they can't be merged")
sheet, sheet_old = parse_sheet(SHEET), parse_sheet(SHEET_OLD)
for root, off, n in ((C1, 0, N1), (C2, N1, n2)):
    m = episodes(root)
    if list(m.episode_index) != list(range(n)):
        stop(f"{root}: episodes are not 0..{n - 1}")
    bad = []
    for e, t in zip(m.episode_index, m.tasks, strict=True):
        (rack, slot), _ = sheet[int(e) + off]
        if list(t) != [f"Move the vial from position {slot} of the {rack} rack."]:
            bad.append(f"ep {int(e)} (sheet ep {int(e) + off:03d}): recorded {list(t)}, sheet source {rack} {slot}")
    if bad:
        stop(f"{root}: the recorded label differs from the sheet's source:\n       " + "\n       ".join(bad[:8]))
print(f"   old {N_OLD} + contrast {N1} + contrast-depth {n2}{'  (PARTIAL test)' if n2 != N2_FULL else ''}: "
      "recorded labels match the sheet, RGB features match")
N150, N220 = N1 + n2, N_OLD + N1 + n2

# ── 1-4. relabel, strip depth, merge the contrast parts ─────────────────────
build(1, "relabel the 28 Oct part (prompt from the sheet: source + destination)", CANON1, N1,
      lambda: run([PY, str(LAB / "recording/relabel_prompts.py"), str(C1), str(CANON1), "--sheet", str(SHEET)]))
build(2, "relabel the depth part (dataset ep 0 = sheet ep 051) -- RGB + depth, for depth models", CANON2, n2,
      lambda: run([PY, str(LAB / "recording/relabel_prompts.py"), str(C2), str(CANON2), "--sheet", str(SHEET),
                   "--sheet-offset", str(N1)]))
build(3, "copy without depth (pi05 / FLUX get RGB only)", CANON2_RGB, n2,
      lambda: run([EDIT, f"--repo_id={HF}/{CANON2.name}", f"--root={CANON2}",
                   f"--new_repo_id={HF}/{CANON2_RGB.name}", f"--new_root={CANON2_RGB}",
                   "--operation.type=remove_feature", f"--operation.feature_names=['{DEPTH}']"]))
if DEPTH in info(CANON2_RGB)["features"]:
    stop(f"{CANON2_RGB} still has {DEPTH}")
build(4, f"merge the contrast parts: {N150} episodes, episode = sheet episode", C150, N150,
      lambda: run([EDIT, f"--new_repo_id={HF}/{C150.name}", f"--new_root={C150}", "--operation.type=merge",
                   f"--operation.repo_ids=['{HF}/{CANON1.name}', '{HF}/{CANON2_RGB.name}']",
                   f"--operation.roots=['{CANON1}', '{CANON2_RGB}']", "--operation.concatenate_videos=false"]))
fix_meta_index(C150)
if not np.array_equal(frame0(C150, N1), frame0(C2, 0)):
    stop(f"{C150} ep {N1} is not the depth set's ep 0")

# ── 5. screen ────────────────────────────────────────────────────────────────
print(f"\n== 5. screen {C150.name}: can the first frame alone name the destination?")
cmd = [PY, str(LAB / "evaluation/probes/probe_shortcut.py"), "--data-only", "--root", str(C150), "--sheet", str(SHEET)]
print("   $ " + " ".join(cmd))
res = subprocess.run(cmd, capture_output=True, text=True)
lines = [x for x in res.stdout.splitlines() if x.strip()]
print("\n".join("   " + x for x in lines[-7:]))
chance = re.search(r"another run with the same destination (\d+)%", res.stdout)
cams = re.findall(r"^\s+(\w+)\s+same run.*another run: same destination\s+(\d+)%", res.stdout, re.M)
if res.returncode not in (0, 134) or not chance or len(cams) != 5:
    print(res.stderr[-2000:])
    stop("the screen did not run")
c = int(chance.group(1))
high = [(cam, int(x)) for cam, x in cams if int(x) > c + 10]
if high:
    stop(f"screen FAILED: {high} vs chance {c}% -- the scene still names the destination. "
         "Don't train on this; tell Claude.")
print(f"   PASS: another run with the same destination {min(int(x) for _, x in cams)}-"
      f"{max(int(x) for _, x in cams)}% per camera, chance {c}% (old ws100: 80-90%)")

# ── 6. old 70 first, then the 150 ───────────────────────────────────────────
build(6, f"merge old 70 first + the contrast {N150} -> {N220} (training set, RGB)", WS220, N220,
      lambda: run([EDIT, f"--new_repo_id={HF}/{WS220.name}", f"--new_root={WS220}", "--operation.type=merge",
                   f"--operation.repo_ids=['{HF}/{OLD.name}', '{HF}/{C150.name}']",
                   f"--operation.roots=['{OLD}', '{C150}']", "--operation.concatenate_videos=false"]))
fix_meta_index(WS220)

log_at = {}
if LOG.exists():
    for row in csv.DictReader(LOG.open()):
        if "-" in row.get("sheet_eps", ""):
            lo, hi = (int(x) for x in row["sheet_eps"].split("-"))
            for e in range(lo, hi + 1):
                log_at[e] = row["recorded_at"]
m220 = episodes(WS220)
rows = []
for e, t, n in zip(m220.episode_index, m220.tasks, m220.length, strict=True):
    e = int(e)
    if e < N_OLD:
        batch, src, sep, sh, sheet_ep, run_no = "ws100", "vial-sort-ws100", e, SHEET_OLD.name, e, e // 5 + 1
    else:
        s = e - N_OLD
        batch, src, sep = ("contrast", C1.name, s) if s < N1 else ("contrast+depth", C2.name, s - N1)
        sh, sheet_ep, run_no = SHEET.name, s, s // 3 + 1
    rows.append({"merged_ep": e, "batch": batch, "dataset": src, "dataset_ep": sep, "sheet": sh,
                 "sheet_ep": sheet_ep, "run": run_no, "recorded_at": log_at.get(sheet_ep, "") if e >= N_OLD else "",
                 "frames": int(n), "prompt": list(t)[0]})
src_csv = pd.DataFrame(rows)
src_csv.to_csv(WS220 / "meta/episode_sources.csv", index=False)
if not PARTIAL and OUT == Path("data"):
    src_csv.to_csv(LAB / "recording/sheets/EPISODE_SOURCES_ws220.csv", index=False)
print(f"   wrote {WS220}/meta/episode_sources.csv" + ("" if PARTIAL else " + lab/recording/sheets/EPISODE_SOURCES_ws220.csv"))

# ── 7. checks ────────────────────────────────────────────────────────────────
print(f"\n== 7. checks on {WS220.name}")
i220 = info(WS220)
problems = []
want_frames = sum(info(r)["total_frames"] for r in (OLD, C1, C2))
if i220["total_episodes"] != N220 or i220["total_frames"] != want_frames:
    problems.append(f"{i220['total_episodes']} episodes / {i220['total_frames']} frames, "
                    f"expected {N220} / {want_frames}")
cams220 = sorted(k for k in i220["features"] if k.startswith("observation.images."))
if DEPTH in i220["features"] or len(cams220) != 5:
    problems.append(f"cameras {cams220}")
wrong = [r["merged_ep"] for r in rows if r["prompt"] != canonical(*(sheet_old if r["merged_ep"] < N_OLD
                                                                     else sheet)[r["sheet_ep"]])]
if wrong:
    problems.append(f"prompts differ from the sheet at merged eps {wrong[:10]}")
pairs = [(0, OLD, 0), (N_OLD, C1, 0), (N_OLD + N1 - 1, C1, N1 - 1), (N_OLD + N1, C2, 0), (N220 - 1, C2, n2 - 1)]
for e, root, se in pairs:
    if not np.array_equal(frame0(WS220, e), frame0(root, se)):
        problems.append(f"merged ep {e} frame 0 != {root.name} ep {se}")
from lerobot.datasets.lerobot_dataset import LeRobotDataset  # noqa: E402

d220 = LeRobotDataset(f"{HF}/{WS220.name}", root=WS220)
start = dict(zip(m220.episode_index.astype(int), m220.dataset_from_index.astype(int), strict=True))
for e, root, se in pairs[1:4:2]:   # one 28 Oct and one depth-set episode: pixels too
    src_ds = LeRobotDataset(f"{HF}/{root.name}", root=root)
    a, b = d220[start[e]], src_ds[int(episodes(root).dataset_from_index[se])]
    for cam in ("observation.images.top_down", "observation.images.wrist"):
        if not bool((a[cam] == b[cam]).all()):
            problems.append(f"merged ep {e} {cam.split('.')[-1]} frame 0 pixels != {root.name} ep {se}")
st = json.loads((WS220 / "meta/stats.json").read_text())
for k in ("observation.state", "action"):
    if not {"q01", "q99"} <= set(st.get(k, {})):
        problems.append(f"stats.json has no q01/q99 for {k}")
if problems:
    stop("checks failed:\n       " + "\n       ".join(problems))
by = src_csv.groupby("batch", sort=False).merged_ep.agg(["min", "max", "count"])
for b, r in by.iterrows():
    print(f"   {b:15s} merged ep {r['min']:03d}-{r['max']:03d}  ({r['count']})")
print(f"   {N220} episodes, {i220['total_frames']} frames, 5 RGB cameras, no depth; every prompt = its sheet line;")
print("   first frames (state, action, pixels) identical to the recordings; q01/q99 present")

# ── 8. trimmed copy for pi05 ─────────────────────────────────────────────────
print(f"\n== 8. idle-trimmed copy (what lab/training/pi05/train.sh trains on)\n   -> {WS220_TRIM}")
if WS220_TRIM.exists():
    print("   exists, skipped")
else:
    cmd = [PY, str(LAB / "recording/trim_idle.py"), str(WS220), str(WS220_TRIM)]
    print("   $ " + " ".join(cmd))
    res = subprocess.run(cmd, capture_output=True, text=True)
    print("\n".join("   " + x for x in res.stdout.splitlines() if x.strip() and not x.startswith("wrote")))
    if res.returncode != 0 or not (WS220_TRIM / "meta/info.json").exists():
        print(res.stderr[-2000:])
        stop("trim failed")
    fb = re.search(r"no grasp detected.*: episodes (.*)", res.stdout)
    if fb and fb.group(1).strip() not in ("[]", ""):
        print(f"   NOTE: episodes {fb.group(1)} had no detected grasp (cut by distance instead) -- tell Claude")

print(f"""
=================== DONE ===================
 training set (pi05 / FLUX, RGB) : {WS220}   {N220} episodes
 depth set (depth models, later) : {CANON2}   {n2} episodes, RGB + depth
 where every episode came from   : {WS220}/meta/episode_sources.csv
 next:
   push to Hugging Face :  bash lab/publishing/push_hf.sh data/vial-sort-ws-contrast
                           bash lab/publishing/push_hf.sh data/vial-sort-ws-contrast-depth
                           bash lab/publishing/push_hf.sh {WS220}
   train (on your go)   :  bash lab/training/train_menu.sh
============================================""")
finish(0)
