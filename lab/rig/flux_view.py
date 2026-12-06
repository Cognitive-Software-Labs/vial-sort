#!/usr/bin/env python3
"""Show EXACTLY the picture FLUX 3 Action gets from the cameras.

FLUX does not crop and does not pick where to look. Every control tick it takes
the whole scene frame and the whole wrist frame, shrinks each to 256x256
(bilinear + antialias, so 4:3 gets squashed), puts them side by side on one
256x512 canvas and hands that to its video encoder, which reduces it 32x per
side -> an 8x8 grid of cells per camera. This tool runs frames through FLUX's
own code for that (lerobot.policies.flux3.f3.packing.materialize_video), with
the layout/canvas read from the checkpoint's config.json, so what you see here
is the model input -- not a reimplementation of it.

Commands
    live      the cameras, live, as the model sees them, in the rerun viewer
              (Ctrl+C to quit). Use it to aim the scene camera: vial, fingers,
              rack slots and bin must be readable in the 256 picture.
                  python lab/rig/flux_view.py --grid live
                  python lab/rig/flux_view.py live --scene-cam right       # RealSense as scene
                  python lab/rig/flux_view.py --grid live --snap ee/cam_ref/flux_canvas.png   # one picture, no viewer
    episode   a recorded episode as the model saw it -> mp4 (+ PNG of the first frame)
                  python lab/rig/flux_view.py --grid episode --root data/vial-flux5 --ep 0

--grid / --scale go BEFORE the command (they're shared by both).

No GPU and no arm connection: it only reads cameras / video files.
"""

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import torch

from lerobot.policies.flux3.f3.packing import SPATIAL_DOWNSAMPLE, materialize_video

LAB = Path(__file__).resolve().parents[1]
REPO = Path(os.environ.get("LAB_DATA", Path.home() / "lerobot")).expanduser()  # the data folder, with data/ and outputs/
CHECKPOINT = "black-forest-labs/flux-3-action-so101"


def load_layout(checkpoint: str) -> tuple[str, tuple[int, int]]:
    """camera_layout + canvas_hw from the checkpoint the policy is fine-tuned from."""
    from huggingface_hub import hf_hub_download

    try:
        path = hf_hub_download(checkpoint, "config.json", local_files_only=True)
    except Exception:
        path = hf_hub_download(checkpoint, "config.json")
    cfg = json.loads(Path(path).read_text())
    return cfg["camera_layout"], tuple(cfg["canvas_hw"])


def model_view(frames_rgb: list[np.ndarray], layout: str, canvas_hw: tuple[int, int]) -> np.ndarray:
    """[scene, wrist] HxWx3 uint8 RGB frames -> the model's canvas as HcxWcx3 uint8 BGR."""
    cams = torch.stack([torch.from_numpy(np.array(f)).permute(2, 0, 1) for f in frames_rgb])
    canvas = materialize_video(cams[:, None], None, "cpu", layout=layout, canvas_hw=canvas_hw)  # (3,1,Hc,Wc) in [-1,1]
    img = ((canvas[:, 0].permute(1, 2, 0) + 1) * 127.5).clamp(0, 255).byte().numpy()
    return cv2.cvtColor(img, cv2.COLOR_RGB2BGR)


def present(canvas_bgr: np.ndarray, scale: int, grid: bool, labels: tuple[str, str]) -> np.ndarray:
    """Enlarge (nearest, so the real pixels stay visible) and annotate for a human."""
    h, w = canvas_bgr.shape[:2]
    out = cv2.resize(canvas_bgr, (w * scale, h * scale), interpolation=cv2.INTER_NEAREST)
    if grid:
        step = SPATIAL_DOWNSAMPLE * scale  # one encoder cell
        for x in range(step, out.shape[1], step):
            cv2.line(out, (x, 0), (x, out.shape[0]), (0, 255, 0), 1)
        for y in range(step, out.shape[0], step):
            cv2.line(out, (0, y), (out.shape[1], y), (0, 255, 0), 1)
    for i, text in enumerate(labels):
        cv2.putText(out, text, (8 + i * out.shape[1] // 2, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
    return out


# ── live ───────────────────────────────────────────────────────────────────────

def open_cameras(scene_cam: str):
    """scene + wrist exactly as the record/rollout scripts resolve them (lab/rig/ws_cams.py)."""
    from lerobot.cameras.opencv import OpenCVCamera, OpenCVCameraConfig
    from lerobot.cameras.realsense import RealSenseCamera, RealSenseCameraConfig

    env = {**os.environ, "ONLY_CAMS": f"{scene_cam},wrist"}
    res = subprocess.run([sys.executable, str(LAB / "rig" / "ws_cams.py"), "json"],
                         capture_output=True, text=True, env=env)
    if res.returncode != 0:
        sys.exit(f"camera lookup failed:\n{res.stderr}")
    cfgs = json.loads(res.stdout)
    cams = []
    for name in (scene_cam, "wrist"):  # model order: scene first, then wrist
        c = dict(cfgs[name])
        kind = c.pop("type")
        cam = OpenCVCamera(OpenCVCameraConfig(**c)) if kind == "opencv" else RealSenseCamera(RealSenseCameraConfig(**c))
        cam.connect()
        cams.append(cam)
    return cams


def cmd_live(args, layout, canvas_hw) -> int:
    """Stream the model input to the rerun viewer (the venv's OpenCV is headless: no windows).

    Same viewer lerobot's --display_data uses; it needs the X display of `ssh -X`.
    """
    if not args.snap and not os.environ.get("DISPLAY"):
        sys.exit("no DISPLAY (ssh without -X?) -- use --snap PATH to save one picture instead")
    cams = open_cameras(args.scene_cam)
    labels = (f"scene <- {args.scene_cam}  (model input)", "wrist")
    try:
        if args.snap:
            time.sleep(1.0)  # let auto-exposure settle
            img = present(model_view([c.async_read() for c in cams], layout, canvas_hw), args.scale, args.grid, labels)
            Path(args.snap).parent.mkdir(parents=True, exist_ok=True)
            cv2.imwrite(args.snap, img)
            print(f"saved {args.snap}")
            return 0

        import rerun as rr

        # rr.spawn() runs the `rerun` viewer binary by name; it lives next to this python
        os.environ["PATH"] = f"{Path(sys.executable).parent}:{os.environ.get('PATH', '')}"
        rr.init("flux_view", spawn=True)
        print("streaming to the rerun viewer -- Ctrl+C to quit (use --snap to save a picture)")
        while True:
            img = present(model_view([c.async_read() for c in cams], layout, canvas_hw), args.scale, args.grid, labels)
            rr.log("model_input", rr.Image(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)))
    except KeyboardInterrupt:
        return 0
    finally:
        for c in cams:
            c.disconnect()


# ── episode ────────────────────────────────────────────────────────────────────

def decode_episode(meta, root: Path, ep: int, key: str) -> np.ndarray:
    """All frames of one episode for one camera, (N,H,W,3) uint8 RGB."""
    e = meta.episodes[ep]
    t0 = e[f"videos/{key}/from_timestamp"]
    t1 = e[f"videos/{key}/to_timestamp"]
    path = root / meta.get_video_file_path(ep, key)
    h, w = meta.features[key]["shape"][:2]
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-ss", f"{t0:.6f}", "-t", f"{t1 - t0:.6f}",
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)


def cmd_episode(args, layout, canvas_hw) -> int:
    from lerobot.datasets.lerobot_dataset import LeRobotDatasetMetadata

    root = Path(args.root)
    meta = LeRobotDatasetMetadata(args.repo_id or f"local/{root.name}", root=root)
    scene_cam = args.scene_cam or ("scene" if "observation.images.scene" in meta.video_keys else "left")
    keys = [f"observation.images.{scene_cam}", "observation.images.wrist"]
    missing = [k for k in keys if k not in meta.video_keys]
    if missing:
        sys.exit(f"{missing} not in this dataset; it has {meta.video_keys}")

    scene, wrist = (decode_episode(meta, root, args.ep, k) for k in keys)
    n = min(len(scene), len(wrist))
    out = Path(args.out or REPO / "outputs" / "flux_view" / f"{root.name}_ep{args.ep}_{scene_cam}.mp4")
    out.parent.mkdir(parents=True, exist_ok=True)
    labels = (f"scene <- {scene_cam}  (model input)", "wrist")

    writer = None
    for i in range(n):
        img = present(model_view([scene[i], wrist[i]], layout, canvas_hw), args.scale, args.grid, labels)
        if writer is None:
            writer = cv2.VideoWriter(str(out), cv2.VideoWriter_fourcc(*"mp4v"), meta.fps, (img.shape[1], img.shape[0]))
            cv2.imwrite(str(out.with_suffix(".png")), img)
        writer.write(img)
    writer.release()
    print(f"{n} frames -> {out}\nfirst frame -> {out.with_suffix('.png')}")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--checkpoint", default=CHECKPOINT, help="checkpoint whose camera layout/canvas to use")
    p.add_argument("--scale", type=int, default=2, help="display enlargement (nearest-neighbour)")
    p.add_argument("--grid", action="store_true", help="draw the encoder's 32px cells (8x8 per camera)")
    sub = p.add_subparsers(dest="cmd", required=True)

    lv = sub.add_parser("live", help="live cameras as the model sees them")
    lv.add_argument("--scene-cam", default="left_top", help="cams.json name used as 'scene' (default left_top)")
    lv.add_argument("--snap", default=None, help="save one picture to this path and exit (no window)")

    epi = sub.add_parser("episode", help="a recorded episode as the model saw it -> mp4")
    epi.add_argument("--root", required=True, help="dataset root, e.g. data/vial-flux5")
    epi.add_argument("--repo-id", default=None)
    epi.add_argument("--ep", type=int, default=0)
    epi.add_argument("--scene-cam", default=None, help="camera used as scene (default: scene, else left)")
    epi.add_argument("--out", default=None, help="output mp4 (default outputs/flux_view/...)")

    args = p.parse_args()
    os.chdir(REPO)  # relative paths are in the data folder
    layout, canvas_hw = load_layout(args.checkpoint)
    print(f"model input: layout={layout} canvas={canvas_hw[0]}x{canvas_hw[1]} "
          f"(each camera -> {canvas_hw[0]}x{canvas_hw[1] // 2}, cells of {SPATIAL_DOWNSAMPLE}px)")
    return {"live": cmd_live, "episode": cmd_episode}[args.cmd](args, layout, canvas_hw)


if __name__ == "__main__":
    sys.exit(main())
