"""Write the `isaac_remote` policy folder for one Isaac checkpoint (lab/rollout/isaac.sh does, per session).

    lab/.venv/bin/python lab/rollout/isaac/isaac_remote/proxy.py <isaac pretrained_model> <out dir> [--n-action-steps 30]
    lab/.venv/bin/python lab/rollout/isaac/isaac_remote/proxy.py <isaac pretrained_model> --cams     # "wrist,top_down" (2 cameras)

The folder holds config.json (type isaac_remote) and a copy of the checkpoint's train_config.json, so the session log
records the run and lab/rollout/rollout_logged.py checks prompts against its training data. The cameras are the checkpoint's
own `camera_order` (Isaac's slots: `top`, `side`, and for the 5-camera fine-tune `left_top`, `left_bottom`, `right`);
our camera for each slot comes from the fine-tune's rename_map (wrist -> `top`, top_down -> `side`), else it is the
slot's own name.
"""

import argparse
import json
import shutil
import sys
from pathlib import Path


def _json(path: Path) -> dict:
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return {}


def camera_map(ckpt: Path) -> list[list[str]]:
    """[[Isaac slot, our camera], ...] in the checkpoint's camera_order."""
    order = _json(ckpt / "config.json").get("camera_order") or ["top", "side"]
    ours = {"top": "wrist", "side": "top_down"}
    for src, dst in (_json(ckpt / "train_config.json").get("rename_map") or {}).items():
        if dst.startswith("observation.images."):
            ours[dst.rsplit(".", 1)[-1]] = src.rsplit(".", 1)[-1]
    return [[slot, ours.get(slot, slot)] for slot in order]


def cameras(ckpt: Path) -> tuple[str, str]:
    """(our camera fed to `top`, our camera fed to `side`): the two-camera fields of the config."""
    m = dict(camera_map(ckpt))
    return m.get("top", "wrist"), m.get("side", "top_down")


def write_proxy(ckpt: Path, out: Path, n_action_steps: int = 30, height: int = 480, width: int = 640) -> Path:
    ckpt = ckpt.resolve()
    icfg = json.loads((ckpt / "config.json").read_text())
    if icfg.get("type") != "perceptron_isaac":
        sys.exit(f"{ckpt} is not an Isaac checkpoint (type {icfg.get('type')!r})")
    wrist, fixed = cameras(ckpt)
    cams = camera_map(ckpt)
    visual = {"type": "VISUAL", "shape": [3, height, width]}
    cfg = {
        "type": "isaac_remote",
        "isaac_checkpoint": str(ckpt),
        "isaac_python": "~/isaac/lerobot/.venv/bin/python",
        "wrist_camera": wrist,
        "fixed_camera": fixed,
        "camera_map": cams,
        "chunk_size": int(icfg.get("chunk_size", 60)),
        "n_action_steps": int(n_action_steps),
        "fps": 30,
        "action_feature_names": icfg.get("action_feature_names"),
        "device": "cpu",
        "input_features": {**{f"observation.images.{cam}": visual for _, cam in cams},
                           "observation.state": {"type": "STATE", "shape": [6]}},
        "output_features": {"action": {"type": "ACTION", "shape": [6]}},
    }
    out.mkdir(parents=True, exist_ok=True)
    (out / "config.json").write_text(json.dumps(cfg, indent=2) + "\n")
    if (ckpt / "train_config.json").is_file():
        shutil.copy2(ckpt / "train_config.json", out / "train_config.json")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("ckpt", type=Path)
    ap.add_argument("out", type=Path, nargs="?")
    ap.add_argument("--n-action-steps", type=int, default=30)
    ap.add_argument("--cams", action="store_true", help="print our camera names, in the checkpoint's order, and exit")
    a = ap.parse_args()
    if a.cams:
        print(",".join(cam for _, cam in camera_map(a.ckpt)))
    elif a.out is None:
        sys.exit("give an output folder (or --cams)")
    else:
        print(write_proxy(a.ckpt, a.out, a.n_action_steps))
