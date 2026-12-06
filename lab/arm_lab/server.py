#!/usr/bin/env python3
"""Arm Lab -- SO-101 3D model, FLUX's view of the joints, and the real arm.

A small local web app:
  * 3D model of the arm from lab/arm_lab/SO101/so101_new_calib.urdf. Drag the yellow ball
    to move the gripper (IK = lerobot's RobotKinematics / placo, the same solver
    the EE pipeline uses) or use the joint sliders.
  * "What FLUX sees": every joint as FLUX's normalizer turns it into a number,
        2 * (x - q01) / (q99 - q01) - 1      (~ -1..1 = the range it was trained on)
    with (a) the statistics shipped in the flux-3-action-so101 package and
    (b) your own dataset's statistics.
  * Real arm (follower only):
        Connect   read-only mirror: opens the serial port and reads positions.
                  Nothing is written; torque is left as it is.
        Teleop    the real arm follows the 3D model. Torque on; the commanded
                  goal moves at most --max-step per 30 Hz tick and stays within
                  10 deg of the measured position; targets clamped to the
                  calibrated joint ranges. If the browser stops sending for
                  0.5 s the arm just holds where it is.
        STOP      hold the current pose (torque stays on).
        Rest & release   drive to your episodes' rest pose; torque goes off only
                  once every joint is within 5 deg of it, else it keeps holding.

Run (from the repository root; fetch the 3D model once first: bash lab/arm_lab/fetch_so101.sh):
    lab/.venv/bin/python lab/arm_lab/server.py
then on the laptop:
    ssh -N -L 8766:127.0.0.1:8766 <user>@<workstation>      # leave running
    open http://127.0.0.1:8766

The server binds 127.0.0.1 only (anyone who can open the page can move the
arm), so the browser reaches it through the ssh tunnel above.
"""

import argparse
import asyncio
import contextlib
import json
import logging
import os
import subprocess
import threading
import time
from pathlib import Path

import numpy as np
from aiohttp import WSMsgType, web

LAB = Path(__file__).resolve().parents[1]
DATA = Path(os.environ.get("LAB_DATA", Path.home() / "lerobot")).expanduser()  # the data folder: --dataset is inside it
HERE = Path(__file__).resolve().parent
URDF_DIR = HERE / "SO101"  # fetched by fetch_so101.sh
URDF = URDF_DIR / "so101_new_calib.urdf"
JOINTS = ["shoulder_pan", "shoulder_lift", "elbow_flex", "wrist_flex", "wrist_roll", "gripper"]
ARM = JOINTS[:5]
CHECKPOINT = "black-forest-labs/flux-3-action-so101"
LIMIT_MARGIN_DEG = 2.0  # stay this far inside the calibrated range when commanding

log = logging.getLogger("arm_lab")


# ── data: calibration limits, FLUX statistics, rest pose ──────────────────────

def calibrated_limits(calib_file: Path) -> dict[str, list[float]]:
    """Joint ranges in lerobot units (degrees, gripper 0..100) from the calibration file.

    Same formula as lerobot's MotorNormMode.DEGREES: (raw - mid) * 360 / 4095.
    """
    cal = json.loads(calib_file.read_text())
    lim = {}
    for m in ARM:
        half = (cal[m]["range_max"] - cal[m]["range_min"]) / 2 * 360 / 4095
        lim[m] = [-half, half]
    lim["gripper"] = [0.0, 100.0]
    return lim


def flux_stats(dataset_root: Path) -> dict:
    """State q01/q99 used to normalise joints: shipped package vs. your dataset."""
    from huggingface_hub import hf_hub_download

    from safetensors.torch import load_file

    out = {}
    # The state quantiles LeRobot actually applies live in the observation normalizer of the
    # saved processors (dataset_statistics.json holds the same numbers but is not always cached).
    fname = "policy_preprocessor_step_3_flux3_observation_history_normalizer.safetensors"
    try:
        try:
            path = hf_hub_download(CHECKPOINT, fname, local_files_only=True)
        except Exception:  # noqa: BLE001  not cached for the current revision -> fetch it
            path = hf_hub_download(CHECKPOINT, fname)
        ck = load_file(path)
        out["shipped"] = {
            "q01": ck["state.q01"].tolist(), "q99": ck["state.q99"].tolist(),
            "label": "shipped package",
            "note": "the stats inside flux-3-action-so101 = one community dataset's ranges "
                    "(VoicAndrei/so100_kitchen, per flux-action configs/so101/community_corpus.json)",
        }
    except Exception as e:  # noqa: BLE001
        log.warning("no cached checkpoint stats: %s", e)
    stats_file = dataset_root / "meta" / "stats.json"
    if stats_file.exists():
        s = json.loads(stats_file.read_text())["observation.state"]
        out["own"] = {
            "q01": s["q01"], "q99": s["q99"], "label": f"your data ({dataset_root.name})",
            "note": "per-dataset ranges, which is how FLUX's community pretraining normalised every dataset",
        }
    return out


def rest_pose(dataset_root: Path) -> list[float] | None:
    """Median first-frame state of the dataset's episodes (where your episodes start)."""
    import pandas as pd

    files = sorted((dataset_root / "data").rglob("*.parquet"))
    if not files:
        return None
    d = pd.concat([pd.read_parquet(f, columns=["frame_index", "observation.state"]) for f in files])
    first = np.stack(d[d.frame_index == 0]["observation.state"].values)
    return np.median(first.astype(float), axis=0).round(1).tolist()


def resolve_follower_port() -> str:
    """The follower's serial port exactly as the record/rollout scripts find it (lab/rig/ws_devices.sh)."""
    out = subprocess.run(["bash", "-c", "source rig/ws_devices.sh >/dev/null 2>&1; echo -n $FOLLOWER"],
                         cwd=LAB, capture_output=True, text=True).stdout.strip()
    if not out:
        raise RuntimeError("follower arm not found (lab/rig/ws_devices.sh resolved nothing) -- is it plugged in?")
    return out


# ── kinematics (placo, same as lerobot's EE pipeline) ─────────────────────────

class Kinematics:
    def __init__(self):
        from lerobot.model.kinematics import RobotKinematics

        self.kin = RobotKinematics(str(URDF), "gripper_frame_link", joint_names=ARM)
        self.lock = threading.Lock()  # placo is not thread-safe

    def ik(self, target_xyz: list[float], seed_deg: list[float]) -> tuple[list[float], float]:
        """Move the gripper frame to target_xyz (metres, base frame), keeping roughly the current
        orientation. Orientation weight 0.001 is 10x looser than lerobot's 0.01 default: in testing
        0.01 left ~2 cm of position error on larger moves, while small drag steps stayed within
        0.1 mm either way. Returns joints (deg) and the residual position error (mm)."""
        seed = np.asarray(seed_deg[:5], dtype=float)
        with self.lock:
            pose = self.kin.forward_kinematics(seed)
            pose[:3, 3] = target_xyz
            q = self.kin.inverse_kinematics(seed, pose, position_weight=1.0, orientation_weight=0.001, max_iters=20)
            reached = self.kin.forward_kinematics(q)[:3, 3]
        err_mm = float(np.linalg.norm(reached - np.asarray(target_xyz)) * 1000)
        return [float(v) for v in q[:5]], err_mm


# ── the real follower arm ─────────────────────────────────────────────────────

class RealArm:
    """Owns the follower's motor bus. One background thread at 30 Hz reads positions and, in
    teleop/returning mode, moves the commanded goal. All bus access is under self.lock.

    Speed limit: the COMMANDED goal walks toward the target by at most max_step per tick, and
    never more than MAX_LEAD ahead of the measured position. (Capping the goal relative to the
    measured position, as lerobot's max_relative_target does, left heavy joints stuck: a 1-3 deg
    position error is too little for the servo to lift the arm against gravity.)"""

    HZ = 30
    DEADMAN_S = 0.5
    MAX_LEAD = [10.0, 10.0, 10.0, 10.0, 10.0, 20.0]   # deg (gripper %), goal vs. measured position
    REACHED_TOL = [5.0, 5.0, 5.0, 5.0, 5.0, 8.0]      # "at the start pose" before torque may go off
    # Feetech STS "Status" register bits (non-zero = the servo is protecting itself)
    STATUS_BITS = {0: "voltage", 1: "angle sensor", 2: "overheat", 3: "overcurrent", 5: "overload"}
    HOT_C = 55
    RETURN_TIMEOUT_S = 30.0

    def __init__(self, calib_dir: Path, robot_id: str, max_step: float, limits: dict,
                 rest_pose: list[float] | None = None):
        self.calib_dir, self.robot_id, self.max_step, self.limits = calib_dir, robot_id, max_step, limits
        self.rest_pose = rest_pose  # where 'go to rest & release' drives (your episodes' start pose)
        self.release_pose: list[float] | None = None
        self.robot = None
        self.lock = threading.RLock()
        self.mode = "off"  # off | mirror | teleop | returning
        self.present: list[float] | None = None
        self.torque: list[int] | None = None
        self.calibrated: bool | None = None
        self.target: list[float] | None = None
        self.target_t = 0.0
        self.goal: list[float] | None = None   # what the motors are currently told to go to
        self.health: list[dict] | None = None
        self._alerts: list[str] = []
        self._tick = 0
        self.start_pose: list[float] | None = None
        self.port = None
        self.msg = ""
        self.error: str | None = None
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    # every status message also goes to the server log (only when it changes)
    @property
    def msg(self) -> str:
        return self._msg

    @msg.setter
    def msg(self, text: str) -> None:
        if text and text != getattr(self, "_msg", None):
            log.info("arm: %s", text)
        self._msg = text

    # -- status for the browser
    def status(self) -> dict:
        with self.lock:
            return {"mode": self.mode, "present": self.present, "torque": self.torque,
                    "calibrated": self.calibrated, "port": self.port, "msg": self.msg,
                    "error": self.error, "max_step": self.max_step, "start_pose": self.start_pose,
                    "health": self.health}

    # -- read-only connect
    def connect(self) -> None:
        from lerobot.robots.so_follower import SO101Follower, SO101FollowerConfig

        with self.lock:
            if self.mode != "off":
                return
            port = resolve_follower_port()
            users = subprocess.run(["fuser", port], capture_output=True, text=True)
            if users.returncode == 0:
                raise RuntimeError(f"{port} is already open in another program (pid {users.stdout.strip()}) -- "
                                   "close lerobot-record / rollout / teleop first")
            # max_relative_target stays None: this class does its own rate limiting (see class doc)
            cfg = SO101FollowerConfig(port=port, id=self.robot_id, calibration_dir=self.calib_dir,
                                      use_degrees=True)
            self.robot = SO101Follower(cfg)  # loads the calibration FILE; nothing is written to it
            # Opens the port and pings the motors. Unlike robot.connect() this never runs
            # calibration and never writes a register, so the arm is untouched.
            self.robot.bus.connect()
            self.calibrated = bool(self.robot.bus.is_calibrated)  # reads EEPROM offsets/limits, compares to file
            self.port, self.mode, self.error = port, "mirror", None
            self.msg = "connected read-only" + ("" if self.calibrated else
                                                 " -- WARNING: motor calibration differs from the file, teleop disabled")
        self._stop.clear()
        self._thread = threading.Thread(target=self._loop, name="real-arm", daemon=True)
        self._thread.start()

    def _read(self) -> None:
        pos = self.robot.bus.sync_read("Present_Position", num_retry=2)
        self.present = [float(pos[m]) for m in JOINTS]
        tq = self.robot.bus.sync_read("Torque_Enable", normalize=False, num_retry=2)
        self.torque = [int(tq[m]) for m in JOINTS]

    def _read_health(self) -> None:
        """Temperature / voltage / load / current / error flags of every motor (read-only)."""
        r = {reg: self.robot.bus.sync_read(reg, normalize=False, num_retry=1)
             for reg in ("Present_Temperature", "Present_Voltage", "Present_Load", "Present_Current", "Status")}
        self.health = []
        for m in JOINTS:
            st = int(r["Status"][m])
            self.health.append({"temp_c": int(r["Present_Temperature"][m]), "volt": r["Present_Voltage"][m] / 10,
                                "load_pct": r["Present_Load"][m] / 10, "current_ma": round(r["Present_Current"][m] * 6.5),
                                "status": st, "flags": [n for b, n in self.STATUS_BITS.items() if st >> b & 1]})
        alerts = [f"{m}: {h['temp_c']}C {','.join(h['flags'])}".strip() for m, h in zip(JOINTS, self.health)
                  if h["temp_c"] >= self.HOT_C or h["flags"]]
        if alerts != self._alerts:
            (log.warning("motor health: %s", "; ".join(alerts)) if alerts else log.info("motor health: all OK"))
        self._alerts = alerts

    def _in_limits(self, i: int, v: float) -> float:
        lo, hi = self.limits[JOINTS[i]]
        margin = 0.0 if JOINTS[i] == "gripper" else LIMIT_MARGIN_DEG
        return float(min(max(v, lo + margin), hi - margin))

    def _advance_goal(self, target: list[float]) -> None:
        """Move the commanded goal one tick toward target (speed + lead limits) and send it."""
        for i in range(len(JOINTS)):
            t = self._in_limits(i, target[i])
            g = self.goal[i] + max(-self.max_step, min(self.max_step, t - self.goal[i]))
            lead = self.MAX_LEAD[i]
            self.goal[i] = max(self.present[i] - lead, min(self.present[i] + lead, g))
        self.robot.bus.sync_write("Goal_Position", dict(zip(JOINTS, self.goal)))

    def _not_at(self, pose: list[float]) -> list[str]:
        return [m for i, m in enumerate(JOINTS) if abs(self.present[i] - pose[i]) > self.REACHED_TOL[i]]

    def _loop(self) -> None:
        period = 1.0 / self.HZ
        while not self._stop.is_set():
            t0 = time.perf_counter()
            with self.lock:
                try:
                    self._read()
                    if self._tick % self.HZ == 0:
                        self._read_health()
                    self._tick += 1
                    if self.mode == "teleop" and self.target is not None:
                        if time.monotonic() - self.target_t > self.DEADMAN_S:
                            self.msg = "no target from the browser for 0.5 s -> holding"
                        else:
                            self._advance_goal(self.target)
                            self.msg = "teleop: following the 3D model"
                    elif self.mode == "returning":
                        self._advance_goal(self.release_pose)
                    self.error = None
                except Exception as e:  # noqa: BLE001  keep the loop alive, show it in the page
                    if repr(e) != self.error:
                        log.warning("arm error: %r", e)
                    self.error = repr(e)
            time.sleep(max(0.0, period - (time.perf_counter() - t0)))

    # -- teleop
    def teleop_start(self) -> None:
        with self.lock:
            if self.mode != "mirror":
                raise RuntimeError(f"connect first (mode is {self.mode})")
            if not self.calibrated:
                raise RuntimeError("motor calibration differs from the calibration file -- refusing to move the arm")
            pos = self.robot.bus.sync_read("Present_Position", num_retry=2)
            tq = self.robot.bus.sync_read("Torque_Enable", normalize=False, num_retry=2)
            # Goal := present BEFORE torque comes on, so enabling torque holds this pose
            # instead of jumping to whatever goal the motors remember from an earlier session.
            self.robot.bus.sync_write("Goal_Position", pos)
            if not all(tq.values()):
                # lerobot's standard setup (position mode, PID, gripper current limits).
                # It switches torque off/on around the writes; the arm is limp at this point anyway.
                self.robot.configure()
            self.start_pose = [float(pos[m]) for m in JOINTS]
            self.goal = list(self.start_pose)
            self.target, self.target_t = list(self.start_pose), time.monotonic()
            self.mode, self.msg = "teleop", "teleop started: holding the current pose"

    def set_target(self, joints: list[float]) -> None:
        with self.lock:
            if self.mode == "teleop" and len(joints) == len(JOINTS):
                self.target, self.target_t = [float(v) for v in joints], time.monotonic()

    def stop(self) -> None:
        """Hold the current pose: stop following, torque stays on."""
        with self.lock:
            if self.mode in ("teleop", "returning"):
                if self.present is not None:
                    self.goal = list(self.present)
                    self.robot.bus.sync_write("Goal_Position", dict(zip(JOINTS, self.goal)))
                self.mode, self.target, self.msg = "mirror", None, "STOPPED: holding the current pose (torque on)"

    def return_and_release(self) -> None:
        """Drive to the rest pose (or, without one, back to where teleop started) at the teleop speed,
        then torque off -- but only once every joint is really there; otherwise keep holding."""
        with self.lock:
            if self.mode not in ("teleop", "mirror") or self.present is None:
                raise RuntimeError("not connected")
            self.release_pose = list(self.rest_pose or self.start_pose or [])
            if not self.release_pose:
                raise RuntimeError("no rest pose and teleop was never started -- nowhere to go")
            if not all(self.torque or [0]):
                raise RuntimeError("torque is already off")
            if self.goal is None:
                self.goal = list(self.present)
            self.mode, self.msg = "returning", f"going to the rest pose {[round(v) for v in self.release_pose]}..."
        deadline = time.monotonic() + self.RETURN_TIMEOUT_S
        while time.monotonic() < deadline:
            with self.lock:
                if self.mode != "returning":  # STOP pressed meanwhile
                    return
                if not self._not_at(self.release_pose):
                    break
            time.sleep(0.1)
        time.sleep(0.5)  # let it settle
        with self.lock:
            if self.mode != "returning":
                return
            missing = self._not_at(self.release_pose)
            if missing:
                self.goal = list(self.present)
                self.robot.bus.sync_write("Goal_Position", dict(zip(JOINTS, self.goal)))
                self.mode, self.msg = "mirror", (f"did NOT reach the rest pose ({', '.join(missing)}) -- "
                                                 "holding, torque stays ON")
            else:
                self.robot.bus.disable_torque()
                self.mode, self.msg = "mirror", "at the rest pose, torque OFF (arm is limp)"

    def disconnect(self) -> None:
        """Close the port. Never cuts torque: if the arm is holding, it keeps holding."""
        self.stop()
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=2)
        with self.lock:
            if self.robot is not None and self.mode != "off":
                with contextlib.suppress(Exception):
                    self.robot.bus.disconnect(disable_torque=False)
            self.mode, self.present, self.torque, self.port = "off", None, None, None
            self.msg = "disconnected (torque left as it was)"


# ── web app ────────────────────────────────────────────────────────────────────

def make_app(args) -> web.Application:
    dataset = (DATA / args.dataset).resolve()
    calib_file = (LAB / args.calibration_dir / f"{args.robot_id}.json").resolve()
    limits = calibrated_limits(calib_file)
    info = {
        "joints": JOINTS, "limits": limits, "stats": flux_stats(dataset), "rest_pose": rest_pose(dataset),
        "max_step": args.max_step, "hz": RealArm.HZ, "calibration_file": str(calib_file.relative_to(LAB)),
    }
    kin = Kinematics()
    arm = RealArm((LAB / args.calibration_dir).resolve(), args.robot_id, args.max_step, limits,
                  rest_pose=info["rest_pose"])
    clients: set[web.WebSocketResponse] = set()
    controller: dict = {"ws": None}  # the page that started teleop; if it disconnects -> STOP

    async def index(_):
        return web.FileResponse(HERE / "static" / "index.html")

    async def api_info(_):
        return web.json_response(info)

    async def run_blocking(fn, *a):
        return await asyncio.get_running_loop().run_in_executor(None, fn, *a)

    def in_background(fn, ws):
        """Run a slow arm operation without blocking this page's messages (STOP must get through)."""
        async def go():
            try:
                await run_blocking(fn)
            except Exception as e:  # noqa: BLE001
                with contextlib.suppress(Exception):
                    await ws.send_json({"op": "error", "error": f"{fn.__name__}: {e}"})
        asyncio.create_task(go())

    async def ws_handler(request):
        ws = web.WebSocketResponse(heartbeat=5.0)
        await ws.prepare(request)
        clients.add(ws)
        try:
            async for raw in ws:
                if raw.type != WSMsgType.TEXT:
                    continue
                m = json.loads(raw.data)
                op = m.get("op")
                try:
                    if op == "ik":
                        joints, err = kin.ik(m["target"], m["seed"])
                        await ws.send_json({"op": "ik", "id": m.get("id"), "joints": joints, "err_mm": err})
                    elif op == "target":
                        if controller["ws"] is ws:
                            arm.set_target(m["joints"])
                    elif op == "connect":
                        await run_blocking(arm.connect)
                    elif op == "teleop_start":
                        await run_blocking(arm.teleop_start)
                        controller["ws"] = ws
                    elif op == "stop":
                        arm.stop()
                    elif op == "return_release":
                        in_background(arm.return_and_release, ws)
                    elif op == "disconnect":
                        await run_blocking(arm.disconnect)
                except Exception as e:  # noqa: BLE001  report to the page instead of dropping the socket
                    await ws.send_json({"op": "error", "error": f"{op}: {e}"})
        finally:
            clients.discard(ws)
            if controller["ws"] is ws:
                controller["ws"] = None
                arm.stop()  # the controlling page went away -> hold
        return ws

    async def broadcaster(app):
        async def loop():
            while True:
                st = {"op": "state", **arm.status()}
                for ws in list(clients):
                    with contextlib.suppress(Exception):
                        await ws.send_json(st)
                await asyncio.sleep(1 / 20)

        task = asyncio.create_task(loop())
        yield
        task.cancel()
        await run_blocking(arm.disconnect)

    app = web.Application()
    app.router.add_get("/", index)
    app.router.add_get("/api/info", api_info)
    app.router.add_get("/ws", ws_handler)
    app.router.add_static("/static/", HERE / "static")
    app.router.add_static("/urdf/", URDF_DIR)
    app.cleanup_ctx.append(broadcaster)
    return app


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8766)
    p.add_argument("--dataset", default="data/vial-flux5", help="dataset whose stats/rest pose to show")
    p.add_argument("--robot-id", default="so_follower")
    p.add_argument("--calibration-dir", default="config/calibration/robots/so_follower")
    p.add_argument("--max-step", type=float, default=3.0,
                   help="max change of the commanded goal per 30 Hz tick (deg, gripper %%): 3 -> 90 deg/s")
    args = p.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    print(f"Arm Lab on http://{args.host}:{args.port}  (laptop: ssh -N -L {args.port}:127.0.0.1:{args.port} "
          f"<user>@<workstation>, then open http://127.0.0.1:{args.port})")
    web.run_app(make_app(args), host=args.host, port=args.port, print=None)


if __name__ == "__main__":
    main()
