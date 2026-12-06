#!/usr/bin/env python3
"""Record WHERE THE BIN WAS for every block, straight out of the recorded video.

The bin is nudged every 10 episodes and SORT_SHEET_WS.txt leaves a blank BIN line
per block to write its position into by hand. Hand notes get forgotten and are
vague -- but the dataset already holds the answer: FRAME 0 of each episode is the
scene exactly as it was set up, bin included. So this pulls those frames out of
the top_down video and points the sheet at them.

    lab/.venv/bin/python lab/recording/bin_frames.py         # after any run (idempotent)
    lab/.venv/bin/python lab/recording/bin_frames.py --no-sheet      # just extract, don't touch sheet
    lab/.venv/bin/python lab/recording/bin_frames.py --force         # re-extract everything

Writes (ee/bin_ref/ is in the data folder):
    ee/bin_ref/ep000.jpg      frame 0 of every episode, untouched -- THE record
    ee/bin_ref/block_01.jpg   that block's frames tiled, with an A-F / 1-4 grid
                              overlaid so "bin at D2" is a thing you can write
    lab/recording/sheets/SORT_SHEET_WS.txt   an '@frames:' line under each BLOCK header

Runs fine on a half-finished dataset (missing episodes are reported, not fatal)
and re-running is cheap: frames already on disk are kept unless --force. The
hand-written BIN blank is never overwritten; the sheet is backed up to .bak on
every edit.
"""
import argparse
import glob
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
GRID_COLS = "ABCDEF"      # 6 columns x 4 rows -> a 24-cell vocabulary for the bin
GRID_ROWS = 4
TILE_W, TILE_H = 320, 240
BAR_H = 32                # label strip above each tile: ep number + column letters


def load_episodes(root: Path, cam_key: str):
    """-> [(episode_index, mp4_path, from_timestamp)] from meta/episodes/*.parquet."""
    import pandas as pd

    files = sorted(glob.glob(str(root / "meta/episodes/*/*.parquet")))
    if not files:
        sys.exit(f"ERROR: no episode metadata under {root}/meta/episodes -- "
                 "has a run finished yet?")
    df = pd.concat([pd.read_parquet(p) for p in files]).sort_values("episode_index")

    tmpl = json.load(open(root / "meta/info.json"))["video_path"]
    pre = f"videos/{cam_key}"
    if f"{pre}/from_timestamp" not in df.columns:
        have = sorted({c.split("/")[1] for c in df.columns if c.startswith("videos/")})
        sys.exit(f"ERROR: no camera '{cam_key}' in this dataset. Have: {have}")

    out = []
    for _, r in df.iterrows():
        mp4 = root / tmpl.format(video_key=cam_key,
                                 chunk_index=int(r[f"{pre}/chunk_index"]),
                                 file_index=int(r[f"{pre}/file_index"]))
        out.append((int(r["episode_index"]), mp4, float(r[f"{pre}/from_timestamp"])))
    return out


def extract(mp4: Path, ts: float, dst: Path) -> bool:
    """One frame at `ts`. ffmpeg's input seek is frame-accurate (verified against
    lerobot's own decoder: mean |diff| 1.8/255, i.e. jpeg noise only)."""
    if not mp4.exists():
        return False
    r = subprocess.run(
        ["ffmpeg", "-nostdin", "-loglevel", "error", "-ss", f"{ts:.6f}",
         "-i", str(mp4), "-frames:v", "1", "-q:v", "3", "-y", str(dst)],
        capture_output=True, text=True)
    if r.returncode != 0 or not dst.exists():
        print(f"  ! ffmpeg failed on {dst.name}: {r.stderr.strip()[:120]}")
        return False
    return True


def contact_sheet(frames, dst: Path, cols: int, grid: bool):
    """Tile a block's frames into one image, each labelled with its episode number."""
    from PIL import Image, ImageDraw, ImageFont

    try:
        f_lab = ImageFont.truetype(FONT, 13)
        f_grid = ImageFont.truetype(FONT, 11)
    except OSError:
        f_lab = f_grid = ImageFont.load_default()

    rows = (len(frames) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * TILE_W, rows * (TILE_H + BAR_H)), (24, 24, 24))
    d = ImageDraw.Draw(sheet)

    for n, (ep, path) in enumerate(frames):
        ox, oy = (n % cols) * TILE_W, (n // cols) * (TILE_H + BAR_H)
        d.text((ox + 5, oy + 2), f"ep {ep:03d}", font=f_lab, fill=(255, 220, 90))
        tile = Image.open(path).convert("RGB").resize((TILE_W, TILE_H), Image.BILINEAR)
        sheet.paste(tile, (ox, oy + BAR_H))
        if not grid:
            continue
        # A-F / 1-4 overlay: a shared vocabulary for writing the bin spot down
        # ("bin at D2"). Labels sit on the edges, not in every cell, so they
        # never cover the thing you are trying to look at.
        cw, ch = TILE_W / len(GRID_COLS), TILE_H / GRID_ROWS
        for i in range(1, len(GRID_COLS)):
            d.line([(ox + i * cw, oy + BAR_H), (ox + i * cw, oy + BAR_H + TILE_H)],
                   fill=(170, 170, 170), width=1)
        for j in range(1, GRID_ROWS):
            d.line([(ox, oy + BAR_H + j * ch), (ox + TILE_W, oy + BAR_H + j * ch)],
                   fill=(170, 170, 170), width=1)
        for i, c in enumerate(GRID_COLS):
            d.text((ox + (i + 0.5) * cw - 3, oy + 17), c, font=f_grid, fill=(120, 230, 255))
        for j in range(GRID_ROWS):
            d.text((ox + 2, oy + BAR_H + (j + 0.5) * ch - 6), str(j + 1),
                   font=f_grid, fill=(120, 230, 255))
    sheet.save(dst, quality=88)


def update_sheet(sheet: Path, notes: dict, cam: str):
    """Put/refresh an '@frames:' line under each BLOCK header. The hand-written
    BIN blank on the header line itself is never touched."""
    import re

    lines = sheet.read_text().splitlines()
    out, i, n_set = [], 0, 0
    while i < len(lines):
        out.append(lines[i])
        m = re.match(r"^\s*BLOCK (\d+)\s+\(eps", lines[i])
        i += 1
        if not m:
            continue
        # drop a previous @frames: line so re-running replaces instead of stacking
        if i < len(lines) and lines[i].lstrip().startswith("@frames:"):
            i += 1
        note = notes.get(int(m.group(1)))
        if note:
            out.append(f"  @frames: {note}")
            n_set += 1
    shutil.copy(sheet, str(sheet) + ".bak")
    sheet.write_text("\n".join(out) + "\n")
    print(f"  {sheet}: {n_set} @frames lines ({cam} frame 0)   [prev -> {sheet}.bak]")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default="data/vial-sort-ws100", help="dataset root")
    ap.add_argument("--cam", default="top_down", help="camera to pull frame 0 from")
    ap.add_argument("--out", default="ee/bin_ref", help="where the frames go")
    ap.add_argument("--sheet", default=str(LAB / "recording/sheets/SORT_SHEET_WS.txt"))
    ap.add_argument("--block", type=int, default=10, help="episodes per bin block")
    ap.add_argument("--cols", type=int, default=5, help="tiles per contact-sheet row")
    ap.add_argument("--no-sheet", action="store_true", help="don't edit the sheet")
    ap.add_argument("--no-grid", action="store_true", help="no A-F/1-4 overlay")
    ap.add_argument("--force", action="store_true", help="re-extract existing frames")
    a = ap.parse_args()
    a.sheet = os.path.abspath(a.sheet)  # the sheet is in lab/: given from where you are
    os.chdir(Path(os.environ.get("LAB_DATA", Path.home() / "lerobot")).expanduser())  # --root and --out are inside the data folder, as before

    root, out = Path(a.root), Path(a.out)
    if not root.exists():
        sys.exit(f"ERROR: no dataset at {root}")
    out.mkdir(parents=True, exist_ok=True)
    eps = load_episodes(root, f"observation.images.{a.cam}")

    # ── frame 0 of every episode ────────────────────────────────────────────
    got, new = {}, 0
    for ep, mp4, ts in eps:
        dst = out / f"ep{ep:03d}.jpg"
        if dst.exists() and not a.force:
            got[ep] = dst
            continue
        if extract(mp4, ts, dst):
            got[ep] = dst
            new += 1
    print(f"frames : {len(got)}/{len(eps)} episodes in {out}  ({new} new)")

    # ── one contact sheet per bin block ─────────────────────────────────────
    notes = {}
    for b in range(1, (max(got, default=-1) // a.block) + 2):
        lo, hi = (b - 1) * a.block, b * a.block - 1
        frames = [(ep, got[ep]) for ep in range(lo, hi + 1) if ep in got]
        if not frames:
            continue
        dst = out / f"block_{b:02d}.jpg"
        contact_sheet(frames, dst, a.cols, not a.no_grid)
        miss = [ep for ep in range(lo, hi + 1) if ep not in got]
        notes[b] = (f"{dst}  eps {lo:03d}-{hi:03d} ({len(frames)}/{a.block})"
                    + (f"  MISSING {miss}" if miss else ""))
        print(f"  block {b:02d}  {len(frames):2d}/{a.block} eps -> {dst}")

    if not a.no_sheet and Path(a.sheet).exists():
        update_sheet(Path(a.sheet), notes, a.cam)
    elif not a.no_sheet:
        print(f"  (no sheet at {a.sheet} -- skipped)")


if __name__ == "__main__":
    main()
