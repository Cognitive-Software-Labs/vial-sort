"""Is a camera where it was when the training data was recorded? Live readout while you adjust it.

    lab/.venv/bin/python lab/rig/cam_align.py                 # left_top against ws220 batch 2 (3 Nov)
    lab/.venv/bin/python lab/rig/cam_align.py --cam right     # any camera in lab/config/cameras.json
    lab/.venv/bin/python lab/rig/cam_align.py --test outputs/pi05_rollouts/<session>   # no camera: recorded frames

Arm at home, racks and bin as usual, no session or recording running (the camera must be free).
Prints how far the picture is shifted against the training data, in pixels at 640x480, twice a second,
and which way to move the camera. Aligned = both within 1.5 px. Ctrl-C to stop; the last frame's
overlay (training edges green, live edges red) is saved to outputs/cam_align/<cam>_overlay.jpg.

How: the reference is the mean of the FIRST frame of ws220 episodes 121-219 (recorded 3 Nov; batch 1
of 28 Oct is within 1 px of it). Shift = phase correlation of edge images, table area only (rows
220-480), so chairs and people in the background don't count.
Found 9 Nov: left_top moved ~(-5.6, +12.2) px on 4 Nov between 18:31 and 18:33 and stayed there.
"""
import argparse
import os
import sys
import time
from pathlib import Path

import cv2
import numpy as np

LAB = Path(__file__).resolve().parents[1]
REPO = Path(os.environ.get("LAB_DATA", Path.home() / "lerobot")).expanduser()  # the data folder: data/, outputs/
os.chdir(REPO)
Y0 = 220                     # table + rig area
OUT = REPO / "outputs/cam_align"


def edges(gray):
    g = cv2.GaussianBlur(gray.astype(np.float32), (0, 0), 1.5)
    return np.sqrt(cv2.Sobel(g, cv2.CV_32F, 1, 0) ** 2 + cv2.Sobel(g, cv2.CV_32F, 0, 1) ** 2)


def first_frames(root, cam, eps=None):
    from lerobot.datasets.lerobot_dataset import LeRobotDataset
    ds = LeRobotDataset("x/y", root=root)
    starts = [int(x) for x in ds.meta.episodes["dataset_from_index"]]
    if eps is not None:
        starts = [starts[i] for i in eps]
    key = f"observation.images.{cam}"
    return [cv2.cvtColor((ds[i][key].permute(1, 2, 0).numpy() * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY)
            for i in starts]


def reference(cam):
    OUT.mkdir(parents=True, exist_ok=True)
    f = OUT / f"{cam}_ws220_b2_ref.npy"
    if not f.exists():
        print(f"building the reference for {cam} from 99 training episodes (once, ~1 min) ...", flush=True)
        np.save(f, np.mean(np.stack(first_frames("data/vial-sort-ws220_canon", cam, range(121, 220))), 0))
    return np.load(f)


def advice(dx, dy, tol=1.5):
    if abs(dx) <= tol and abs(dy) <= tol:
        return "ALIGNED"
    out = []
    if dy > tol:  out.append(f"picture {dy:.0f} px too LOW -> tilt the camera DOWN a little")
    if dy < -tol: out.append(f"picture {-dy:.0f} px too HIGH -> tilt the camera UP a little")
    if dx < -tol: out.append(f"picture {-dx:.0f} px too far LEFT -> turn the camera LEFT a little")
    if dx > tol:  out.append(f"picture {dx:.0f} px too far RIGHT -> turn the camera RIGHT a little")
    return " | ".join(out)


def save_overlay(cam, ref, live):
    er, el = edges(ref), edges(live)
    norm = lambda e: np.clip(e / (np.percentile(e, 99) + 1e-6) * 255, 0, 255).astype(np.uint8)
    img = np.dstack([np.zeros_like(er, np.uint8), norm(er), norm(el)])     # BGR: green = training, red = live
    cv2.imwrite(str(OUT / f"{cam}_overlay.jpg"), img)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cam", default="left_top")
    ap.add_argument("--test", help="a recorded dataset root to read instead of the live camera")
    a = ap.parse_args()
    ref = reference(a.cam)
    eref = edges(ref)[Y0:]
    win = cv2.createHanningWindow(eref.shape[::-1], cv2.CV_32F)

    def shift(gray):
        (dx, dy), peak = cv2.phaseCorrelate(eref, edges(gray)[Y0:], win)
        return dx, dy, peak

    if a.test:
        frames = first_frames(a.test, a.cam)
        dx, dy, peak = shift(np.mean(np.stack(frames), 0))
        print(f"{a.test}: mean of {len(frames)} first frames  dx {dx:+5.1f}  dy {dy:+5.1f}  (match {peak:.2f})")
        print("  " + advice(dx, dy))
        save_overlay(a.cam, ref, np.mean(np.stack(frames), 0))
        return

    sys.path.insert(0, str(LAB / "rig"))
    from ws_cams import resolve
    resolved, problems = resolve()
    if a.cam not in resolved:
        sys.exit(f"camera {a.cam} not found: {problems}")
    node = resolved[a.cam]
    if node.startswith("realsense:"):
        sys.exit(f"{a.cam} is a librealsense camera; this tool reads V4L2 nodes only")
    cap = cv2.VideoCapture(node, cv2.CAP_V4L2)
    cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"YUYV"))
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640); cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480); cap.set(cv2.CAP_PROP_FPS, 30)
    if not cap.isOpened():
        sys.exit(f"can't open {node} -- is a rollout or recording still running?")
    print(f"{a.cam} = {node}. Adjust the camera; Ctrl-C when it says ALIGNED.\n", flush=True)
    last = None
    try:
        while True:
            grab = []
            for _ in range(5):
                ok, frame = cap.read()
                if ok:
                    grab.append(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY).astype(np.float32))
            if not grab:
                print("no frames from the camera"); time.sleep(0.5); continue
            last = np.mean(np.stack(grab), 0)
            if last.shape != ref.shape:
                sys.exit(f"camera gives {last.shape[::-1]}, the reference is {ref.shape[::-1]}")
            dx, dy, peak = shift(last)
            print(f"  dx {dx:+5.1f}  dy {dy:+5.1f}  (match {peak:.2f})   {advice(dx, dy)}", flush=True)
            time.sleep(0.3)
    except KeyboardInterrupt:
        pass
    finally:
        cap.release()
        if last is not None:
            save_overlay(a.cam, ref, last)
            print(f"\noverlay saved: {OUT / (a.cam + '_overlay.jpg')}  (green = training, red = now)")


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    os._exit(0)
