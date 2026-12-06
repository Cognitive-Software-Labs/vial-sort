"""Offline check of a Perceptron Isaac 0.5 checkpoint on our recordings (no arm, no training).

Run it with the Isaac venv, not the lerobot one:

    HF_HUB_OFFLINE=1 ~/isaac/lerobot/.venv/bin/python lab/evaluation/isaac/offline_check.py \
        --ckpt ~/isaac/ckpt/Isaac-0.5-SO100_101/recorded_policy \
        --root data/vial-sort-ws220_canon_trim --out outputs/isaac/offline_zero_shot.json

For a sample of frames from HOLDOUT episodes it feeds the wrist camera into the checkpoint's `top`
slot and top_down into `side`, and for the 5-camera fine-tune left_top, left_bottom and right into the
slots of the same name (the checkpoint's camera_order), predicts one 60-step chunk and compares it with the recorded actions
over the first second. It prints load time, peak GPU memory, peak RAM, time per chunk and the error per
joint in degrees, next to a "hold still" baseline (repeat the current state for the whole second).
If the model does no better than holding still, its actions mean nothing for our task yet.

Joint convention: our arm is calibrated with current LeRobot, the SO-101 checkpoint was trained in
the old convention. The checkpoint's own converter steps are switched on through processor
overrides (signs [1,-1,1,1,1,1], offsets [0,90,90,0,0,0], as its config documents), so state goes in
and actions come out in our convention.
"""

import argparse
import json
import os
import resource
import statistics
import sys
import time
from pathlib import Path

import numpy as np
import torch

JOINTS = ["shoulder_pan", "shoulder_lift", "elbow_flex", "wrist_flex", "wrist_roll", "gripper"]
SIGNS = [1.0, -1.0, 1.0, 1.0, 1.0, 1.0]
OFFSETS = [0.0, 90.0, 90.0, 0.0, 0.0, 0.0]
FPS = 30
CHUNK = 60
# Eight episodes spread over the 220; a later Isaac fine-tune leaves them out so the same frames
# compare zero-shot with fine-tuned.
HOLDOUT = [7, 34, 61, 88, 115, 142, 169, 196]


def rss_gb() -> float:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024**2


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", required=True, help="the recorded_policy (or fine-tuned pretrained_model) folder")
    ap.add_argument("--root", required=True, help="LeRobot dataset root (current-convention joints)")
    ap.add_argument("--episodes", default=",".join(map(str, HOLDOUT)))
    ap.add_argument("--every", type=float, default=2.0, help="seconds between anchor frames")
    ap.add_argument("--horizon", type=int, default=FPS, help="action rows scored (30 = one second)")
    ap.add_argument("--wrist", default="wrist", help="our camera fed to the `top` slot")
    ap.add_argument("--fixed", default="top_down", help="our camera fed to the `side` slot")
    ap.add_argument("--no-adapter", action="store_true", help="data already in the checkpoint's joint frame")
    ap.add_argument("--out", default="outputs/isaac/offline_check.json")
    args = ap.parse_args()
    os.chdir(Path(os.environ.get("LAB_DATA", Path.home() / "lerobot")).expanduser())  # relative paths are in the data folder

    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "rollout" / "isaac"))  # isaac_unlock
    import isaac_unlock  # noqa: F401  (lab/rollout/isaac/; lets the loader run on SM80+ GPUs, see its docstring)
    from lerobot.datasets.lerobot_dataset import LeRobotDataset
    from lerobot.policies.factory import make_pre_post_processors
    from lerobot.policies.perceptron_isaac import PerceptronIsaacPolicy

    episodes = [int(e) for e in args.episodes.split(",") if e.strip()]
    ds = LeRobotDataset(
        repo_id="local/" + Path(args.root).name,
        root=args.root,
        episodes=episodes,
        video_backend="pyav",
        delta_timestamps={"action": [k / FPS for k in range(CHUNK)]},
    )

    t0 = time.perf_counter()
    policy = PerceptronIsaacPolicy.from_pretrained(args.ckpt)
    policy.eval()
    pre_over, post_over = {}, {}
    if not args.no_adapter:
        policy.config.joint_signs = list(SIGNS)
        policy.config.joint_offsets = list(OFFSETS)
        conv = {"joint_signs": list(SIGNS), "joint_offsets": list(OFFSETS)}
        pre_over = {
            "perceptron_isaac_state_frame_transform": dict(conv),
            "perceptron_isaac_training_action_frame_transform": dict(conv),
        }
        post_over = {"perceptron_isaac_action_frame_transform": dict(conv)}
    pre, post = make_pre_post_processors(
        policy.config,
        pretrained_path=args.ckpt,
        preprocessor_overrides=pre_over,
        postprocessor_overrides=post_over,
    )
    torch.cuda.synchronize()
    load_s = time.perf_counter() - t0
    for step in list(pre.steps) + list(post.steps):
        if hasattr(step, "joint_signs"):
            print(f"  {type(step).__name__}: signs={step.joint_signs} offsets={step.joint_offsets}")
    print(f"loaded in {load_s:.0f} s; GPU {torch.cuda.max_memory_allocated() / 1024**3:.1f} GiB; "
          f"peak RAM {rss_gb():.1f} GiB", flush=True)
    order = list(getattr(policy.config, "camera_order", None) or ["top", "side"])
    print(f"image slots {order}", flush=True)

    # anchors: every `every` seconds inside each episode, leaving room for a full chunk
    ep_from = {int(e): (int(a), int(b)) for e, a, b in zip(
        ds.meta.episodes["episode_index"], ds.meta.episodes["dataset_from_index"],
        ds.meta.episodes["dataset_to_index"])}
    anchors = []
    for ep in episodes:
        a, b = ep_from[ep]
        step = max(1, int(round(args.every * FPS)))
        anchors += list(range(a, max(a + 1, b - CHUNK), step))
    # the dataset was loaded with only these episodes: map absolute index -> position in ds
    abs_index = np.asarray(ds.hf_dataset["index"])
    pos_of = {int(v): i for i, v in enumerate(abs_index)}

    H = args.horizon
    rows, times = [], []
    for n, idx in enumerate(anchors):
        item = ds[pos_of[idx]]
        ours = {"top": args.wrist, "side": args.fixed}
        obs = {f"observation.images.{s}": item[f"observation.images.{ours.get(s, s)}"].unsqueeze(0) for s in order}
        obs.update({"observation.state": item["observation.state"].unsqueeze(0).float(), "task": [item["task"]]})
        # Isaac's clock is the time since the episode's first row (frame_index / 30 in training, the
        # frame counter since reset() on the arm). Each anchor is replayed after a reset, so pass its
        # real episode time instead of letting every anchor count as t = 0.
        t_episode = (idx - ep_from[int(item["episode_index"])][0]) / FPS
        policy.reset()
        torch.cuda.synchronize()
        t = time.perf_counter()
        with torch.inference_mode():
            batch = pre(obs)
            batch["anchor_timestamp_seconds"] = torch.tensor([t_episode], dtype=torch.float64)
            chunk = post(policy.predict_action_chunk(batch))
        torch.cuda.synchronize()
        times.append(time.perf_counter() - t)
        pred = chunk[0].float().cpu().numpy()[:H]                     # (H, 6), our convention
        gt = item["action"].float().numpy()[:H]
        valid = ~item["action_is_pad"].numpy()[:H]
        state = item["observation.state"].float().numpy()
        err = np.abs(pred - gt)[valid].mean(0)
        hold = np.abs(state[None] - gt)[valid].mean(0)
        g_gt = float(gt[valid][-1, 5] - gt[0, 5])
        g_pred = float(pred[valid][-1, 5] - pred[0, 5])
        rows.append({"index": idx, "episode": int(item["episode_index"]), "t": t_episode, "task": item["task"],
                     "err": err.tolist(), "hold": hold.tolist(), "grip_gt": g_gt, "grip_pred": g_pred,
                     "pred_first": pred[0].tolist(), "state": state.tolist()})
        if n < 2 or n % 10 == 0:
            print(f"  [{n + 1}/{len(anchors)}] ep {rows[-1]['episode']} {times[-1] * 1000:.0f} ms  "
                  f"err {np.round(err, 1).tolist()}  hold {np.round(hold, 1).tolist()}", flush=True)

    E = np.array([r["err"] for r in rows])
    B = np.array([r["hold"] for r in rows])
    warm = times[1:] if len(times) > 1 else times
    moving = [r for r in rows if abs(r["grip_gt"]) > 5]
    agree = sum(np.sign(r["grip_pred"]) == np.sign(r["grip_gt"]) and abs(r["grip_pred"]) > 2 for r in moving)
    summary = {
        "ckpt": str(args.ckpt), "root": str(args.root), "episodes": episodes, "slots": order, "anchors": len(rows),
        "horizon_rows": H, "load_s": round(load_s, 1),
        "gpu_peak_gib": round(torch.cuda.max_memory_allocated() / 1024**3, 1),
        "ram_peak_gib": round(rss_gb(), 1),
        "ms_per_chunk_median": round(1000 * statistics.median(warm), 1),
        "ms_per_chunk_max": round(1000 * max(warm), 1),
        "mae_deg": dict(zip(JOINTS, np.round(E.mean(0), 2).tolist())),
        "hold_still_mae_deg": dict(zip(JOINTS, np.round(B.mean(0), 2).tolist())),
        "mae_mean": round(float(E.mean()), 2), "hold_still_mean": round(float(B.mean()), 2),
        "gripper_moves": len(moving), "gripper_direction_right": int(agree),
    }
    print(json.dumps(summary, indent=1))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"summary": summary, "rows": rows}, indent=1))
    print(f"wrote {out}")
    sys.stdout.flush()
    os._exit(0)   # torch + pyarrow can abort at interpreter exit; the results are written by now


if __name__ == "__main__":
    main()
