"""Isaac 0.5 inference for the arm, in the Isaac venv. Started by the `isaac_remote` stand-in policy, not by hand:

    ~/isaac/lerobot/.venv/bin/python lab/rollout/isaac/isaac_server.py --ckpt <pretrained_model> --socket <path>
    (auth key in $ISAAC_SERVER_AUTHKEY, hex)

Every chunk is predicted exactly as tools/isaac/offline_check.py does it, the path validated offline (21000:
2.79 deg on the held-out episodes, and a rebuilt copy gave identical predictions): one frame per image slot of the
checkpoint's camera_order (our wrist frame -> Isaac's `top` slot, top_down -> `side`, and for the 5-camera
fine-tune left_top, left_bottom and right under their own names); the checkpoint's joint converter switched on (signs [1,-1,1,1,1,1], offsets [0,90,90,0,0,0]),
so state goes in and actions come out in our convention; Isaac's clock passed as anchor_timestamp_seconds; the
policy reset before each chunk (with n_obs_steps = 1 there is no history to keep).
One client at a time; exits on {"op": "close"} or when the process that started it is gone.
"""

import argparse
import os
import sys
import threading
import time
import traceback
from multiprocessing.connection import Listener

import torch

SIGNS = [1.0, -1.0, 1.0, 1.0, 1.0, 1.0]
OFFSETS = [0.0, 90.0, 90.0, 0.0, 0.0, 0.0]


def log(msg: str) -> None:
    print(f"{time.strftime('%H:%M:%S')} {msg}", flush=True)


def load(ckpt: str):
    import isaac_unlock  # noqa: F401  (this folder; lets the loader run on SM80+ GPUs, see its docstring)
    from lerobot.policies.factory import make_pre_post_processors
    from lerobot.policies.perceptron_isaac import PerceptronIsaacPolicy

    policy = PerceptronIsaacPolicy.from_pretrained(ckpt)
    policy.eval()
    policy.config.joint_signs = list(SIGNS)
    policy.config.joint_offsets = list(OFFSETS)
    conv = {"joint_signs": list(SIGNS), "joint_offsets": list(OFFSETS)}
    pre, post = make_pre_post_processors(
        policy.config,
        pretrained_path=ckpt,
        preprocessor_overrides={
            "perceptron_isaac_state_frame_transform": dict(conv),
            "perceptron_isaac_training_action_frame_transform": dict(conv),
        },
        postprocessor_overrides={"perceptron_isaac_action_frame_transform": dict(conv)},
    )
    for step in list(pre.steps) + list(post.steps):
        if hasattr(step, "joint_signs"):
            log(f"  {type(step).__name__}: signs={step.joint_signs} offsets={step.joint_offsets}")
    return policy, pre, post


def image(spec) -> torch.Tensor:
    """(uint8 HWC RGB bytes, H, W) -> (1, 3, H, W) float in [0, 1], as a decoded dataset frame is."""
    buf, h, w = spec
    x = torch.frombuffer(bytearray(buf), dtype=torch.uint8).view(h, w, 3)
    return x.permute(2, 0, 1).float().div(255).unsqueeze(0)


def slots(policy) -> list[str]:
    """The checkpoint's image slots, in its camera_order."""
    return list(getattr(policy.config, "camera_order", None) or ["top", "side"])


def predict(policy, pre, post, req: dict):
    frames = req.get("images") or {"top": req["top"], "side": req["side"]}   # the two-key form of 25 Nov
    want = slots(policy)
    if sorted(frames) != sorted(want):
        raise ValueError(f"the checkpoint reads the slots {want}, the request has {sorted(frames)}")
    obs = {f"observation.images.{s}": image(frames[s]) for s in want}
    obs.update({"observation.state": torch.tensor([req["state"]], dtype=torch.float32), "task": [req["task"]]})
    policy.reset()
    with torch.inference_mode():
        batch = pre(obs)
        batch["anchor_timestamp_seconds"] = torch.tensor([float(req["t"])], dtype=torch.float64)
        chunk = post(policy.predict_action_chunk(batch))
    return chunk[0].float().cpu().numpy()          # (60, 6), our convention, degrees


def watch_parent(parent: int) -> None:
    while True:
        if os.getppid() != parent:
            log("the process that started this server is gone -- exiting")
            os._exit(0)
        time.sleep(2)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--socket", required=True)
    a = ap.parse_args()
    key = bytes.fromhex(os.environ.pop("ISAAC_SERVER_AUTHKEY"))
    threading.Thread(target=watch_parent, args=(os.getppid(),), daemon=True).start()

    log(f"loading {a.ckpt}")
    t0 = time.time()
    policy, pre, post = load(a.ckpt)
    torch.cuda.synchronize()
    gib = torch.cuda.max_memory_allocated() / 1024**3
    log(f"loaded in {time.time() - t0:.0f} s, {gib:.1f} GiB on the GPU; image slots {slots(policy)}")
    # one throwaway prediction so the first take does not pay for CUDA warm-up
    blank = (bytes(480 * 640 * 3), 480, 640)
    t1 = time.perf_counter()
    predict(policy, pre, post, {"images": {s: blank for s in slots(policy)}, "state": [0.0] * 6, "task": "warm-up",
                                "t": 0.0})
    log(f"warm-up chunk {1000 * (time.perf_counter() - t1):.0f} ms")

    with Listener(a.socket, family="AF_UNIX", authkey=key) as listener:
        log(f"ready on {a.socket}")
        while True:
            conn = listener.accept()
            log("client connected")
            while True:
                try:
                    req = conn.recv()
                except (EOFError, OSError):
                    log("client gone")
                    break
                op = req.get("op")
                if op == "close":
                    conn.send({"ok": True})
                    log("closed by the client")
                    sys.stdout.flush()
                    os._exit(0)   # torch + pyarrow can abort at interpreter exit
                if op == "ping":
                    conn.send({"ok": True, "gpu_gib": round(torch.cuda.memory_allocated() / 1024**3, 1)})
                    continue
                if op != "chunk":
                    conn.send({"ok": False, "error": f"unknown op {op!r}"})
                    continue
                try:
                    t = time.perf_counter()
                    chunk = predict(policy, pre, post, req)
                    ms = 1000 * (time.perf_counter() - t)
                    conn.send({"ok": True, "chunk": chunk.tolist(), "ms": ms})
                    log(f"chunk t={req['t']:6.2f}s {ms:4.0f} ms  {req['task'][:90]}")
                except Exception:
                    err = traceback.format_exc()
                    log(err)
                    conn.send({"ok": False, "error": err})


if __name__ == "__main__":
    main()
