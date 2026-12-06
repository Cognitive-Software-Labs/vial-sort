#!/usr/bin/env python

# Copyright 2026 The HuggingFace Inc. team. All rights reserved.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Check the whole Quest path with a synthetic headset — no robot, no browser, no motors.

    PYTHONPATH=lab lab/.venv/bin/python -m quest.selftest

Drives the real bridge over a real WebSocket, then the real clutch -> processor -> bounds ->
IK pipeline against a perfectly-tracking simulated follower, and asserts the geometry comes
out the way quest.md claims: hand forward -> +x, right -> -y, up -> +z, engage never
teleports, a stale link reads as disengaged, and the trigger maps to the jaw absolutely.

Run it after touching anything in this folder, and when a real session misbehaves — it
separates "the headset/bridge/IK is wrong" from "the arm or its calibration is wrong".
"""

from __future__ import annotations

import asyncio
import sys
import threading
import time

import numpy as np

from lerobot.lerobot_types import RobotAction, RobotObservation
from lerobot.model.kinematics import RobotKinematics
from lerobot.processor import (
    RobotProcessorPipeline,
    robot_action_observation_to_transition,
    transition_to_robot_action,
)
from lerobot.robots.so_follower.robot_kinematic_processor import (
    EEBoundsAndSafety,
    InverseKinematicsEEToJoints,
)

from .common import (
    EE_Z_FLOOR_M,
    IK_ORIENTATION_WEIGHT,
    MAX_EE_STEP_M,
    RESET_ORIGIN_DEG,
    URDF_PATH,
)
from .quest import Clutch, MapQuestActionToRobotAction, Quest, QuestConfig

PORT = 18443  # not the real 8443, so this never collides with a live session
MOTORS = ["shoulder_pan", "shoulder_lift", "elbow_flex", "wrist_flex", "wrist_roll", "gripper"]
IDENTITY_Q = [0.0, 0.0, 0.0, 1.0]

_failures: list[str] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    print(f"  {'PASS' if ok else 'FAIL'}  {name}{'  ' + detail if detail else ''}")
    if not ok:
        _failures.append(name)


class FakeHeadset:
    """A WebXR page that isn't a browser: pushes frames over the same WebSocket the page uses."""

    def __init__(self, port: int):
        self.url = f"http://127.0.0.1:{port}/ws"
        self._loop: asyncio.AbstractEventLoop | None = None
        self._ws = None
        self._ready = threading.Event()
        threading.Thread(target=self._run, daemon=True).start()
        if not self._ready.wait(10):
            raise RuntimeError("fake headset could not connect to the bridge")

    def _run(self) -> None:
        self._loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self._loop)
        self._loop.run_until_complete(self._connect())
        self._loop.run_forever()

    async def _connect(self) -> None:
        import aiohttp

        self._session = aiohttp.ClientSession()
        self._ws = await self._session.ws_connect(self.url)
        self._ready.set()

    def send(self, p, q=IDENTITY_Q, squeeze: float = 0.0, trigger: float = 0.0, hand: str = "right"):
        msg = {
            "session": "vr",
            "hands": {
                hand: {
                    "p": list(p),
                    "q": list(q),
                    "squeeze": squeeze,
                    "trigger": trigger,
                    "a": False,
                    "b": False,
                    "stick_click": False,
                    "stick": [0, 0],
                }
            },
        }
        # Both are set by the background thread before _ready fires, which __init__ waits on.
        assert self._ws is not None and self._loop is not None  # noqa: S101
        asyncio.run_coroutine_threadsafe(self._ws.send_json(msg), self._loop).result(timeout=5)
        time.sleep(0.05)  # let the server thread store it


def build_pipeline(kin: RobotKinematics) -> RobotProcessorPipeline:
    """The same three steps ``setup_quest`` wires, with the same settings."""
    return RobotProcessorPipeline[tuple[RobotAction, RobotObservation], RobotAction](
        steps=[
            MapQuestActionToRobotAction(),
            EEBoundsAndSafety(
                end_effector_bounds={"min": [-1.0, -1.0, EE_Z_FLOOR_M], "max": [1.0, 1.0, 1.0]},
                max_ee_step_m=MAX_EE_STEP_M,
                raise_on_jump=False,
            ),
            InverseKinematicsEEToJoints(
                kinematics=kin,
                motor_names=MOTORS,
                initial_guess_current_joints=False,
                orientation_weight=IK_ORIENTATION_WEIGHT,
            ),
        ],
        to_transition=robot_action_observation_to_transition,
        to_output=transition_to_robot_action,
    )


def main() -> int:  # noqa: PLR0915  (a flat sequence of checks reads better than helpers)
    print("\n1. bridge + WebSocket + base-frame rebase")
    # filter_min_cutoff=0 turns the one-euro filter OFF for these checks: they assert the
    # axis rebase and the clutch arithmetic, which are exact per-frame maths. With smoothing
    # on, a single injected frame arrives attenuated and the test would be measuring the
    # filter instead. Section 8 below covers the filter on its own.
    teleop = Quest(QuestConfig(host="127.0.0.1", port=PORT, tls=False, filter_min_cutoff=0.0))
    teleop.connect()
    try:
        check("no frame yet -> not tracking", not teleop.is_tracking)
        head = FakeHeadset(PORT)
        for _ in range(50):  # the server-side increment races with ws_connect() returning
            if teleop.n_clients == 1:
                break
            time.sleep(0.02)
        check("client counted", teleop.n_clients == 1, f"n_clients={teleop.n_clients}")

        # WebXR: +X right, +Y up, +Z backward. Robot: +X forward, +Y left, +Z up.
        head.send(p=[0, 0, -0.10])  # hand 10 cm FORWARD (-Z in WebXR)
        a = teleop.get_action()
        check("tracking after a frame", teleop.is_tracking)
        check("hand forward -> robot +x", np.isclose(a["grip_pos"][0], 0.10, atol=1e-4), str(a["grip_pos"]))

        head.send(p=[0.10, 0, 0])  # hand 10 cm RIGHT (+X in WebXR)
        a = teleop.get_action()
        check("hand right -> robot -y", np.isclose(a["grip_pos"][1], -0.10, atol=1e-4), str(a["grip_pos"]))

        head.send(p=[0, 0.10, 0])  # hand 10 cm UP (+Y in WebXR)
        a = teleop.get_action()
        check("hand up -> robot +z", np.isclose(a["grip_pos"][2], 0.10, atol=1e-4), str(a["grip_pos"]))

        head.send(p=[0, 0, 0], squeeze=0.9, trigger=0.42)
        a = teleop.get_action()
        check("analogs pass through", (a["squeeze"], round(a["trigger"], 2)) == (0.9, 0.42))

        print("\n2. deadman: a stale link reads as disengaged")
        time.sleep(teleop.config.stale_after_s + 0.05)
        a = teleop.get_action()
        check("stale frame -> squeeze 0", a["squeeze"] == 0.0)
        check("stale frame -> not tracking", not teleop.is_tracking)

        print("\n3. a malformed frame is ignored, not fatal")
        head.send(p=[float("nan"), 0, 0], squeeze=0.9)
        a = teleop.get_action()
        check("non-finite pose -> safe defaults", a["squeeze"] == 0.0 and not teleop.is_tracking)

        print("\n4. clutch -> processor -> bounds -> IK (the real pipeline)")
        kin = RobotKinematics(
            urdf_path=str(URDF_PATH), target_frame_name="gripper_frame_link", joint_names=MOTORS
        )
        pipeline = build_pipeline(kin)
        obs = {f"{m}.pos": float(RESET_ORIGIN_DEG[m]) for m in MOTORS}
        q0 = np.array([obs[f"{m}.pos"] for m in MOTORS], dtype=float)
        home = kin.forward_kinematics(q0)
        clutch = Clutch(home)

        head.send(p=[0, 0, 0], squeeze=0.9)
        act = teleop.get_action()
        clutch.engage(act["grip_pos"], act["grip_quat"], measured_base_T_ee=home)
        pos0, _quat0 = clutch.rebase(act["grip_pos"], act["grip_quat"])
        check(
            "engage frame == home (no teleport)",
            np.allclose(pos0, home[:3, 3], atol=1e-9),
            f"{pos0.round(4)} vs {home[:3, 3].round(4)}",
        )

        head.send(p=[0, 0.03, -0.04], squeeze=0.9)  # 4 cm forward, 3 cm up
        act = teleop.get_action()
        pos, quat = clutch.rebase(act["grip_pos"], act["grip_quat"])
        want = home[:3, 3] + np.array([0.04, 0.0, 0.03])
        check("clutch delta is 1:1 in the robot frame", np.allclose(pos, want, atol=1e-4), str(pos.round(4)))

        joints = pipeline(
            ({"ee_pose": np.concatenate([pos, quat]).astype(np.float32), "closedness": 0.0}, obs)
        )
        check("IK produced every motor target", all(f"{m}.pos" in joints for m in MOTORS))
        reached = kin.forward_kinematics(np.array([joints[f"{m}.pos"] for m in MOTORS], dtype=float))
        err_mm = float(np.linalg.norm(reached[:3, 3] - pos) * 1000)
        check("IK reaches the target", err_mm < 10.0, f"{err_mm:.2f} mm off")

        print("\n5. gripper: the trigger is absolute and inverted (100 = open)")
        for trig, want_jaw in ((0.0, 100.0), (0.5, 50.0), (1.0, 0.0)):
            j = pipeline(
                ({"ee_pose": np.concatenate([pos, quat]).astype(np.float32), "closedness": trig}, obs)
            )
            check(
                f"trigger {trig} -> jaw {want_jaw}",
                np.isclose(j["gripper.pos"], want_jaw, atol=1e-6),
                f"got {j['gripper.pos']:.1f}",
            )

        print("\n6. the z floor clears the real workspace")
        # A vial on the table in front of the arm: reachable, and BELOW the z=0 plane upstream
        # assumed was the table — so this also proves the lowered floor is doing its job.
        goal = np.array([0.25, 0.0, 0.02])
        sim_obs = dict(obs)
        for f in range(90):  # 3 s at 30 Hz: the incremental, warm-started regime of the real loop
            alpha = min(1.0, (f + 1) / 60)
            target = home[:3, 3] + (goal - home[:3, 3]) * alpha
            j = pipeline(
                (
                    {"ee_pose": np.concatenate([target, quat]).astype(np.float32), "closedness": 0.0},
                    sim_obs,
                )
            )
            sim_obs = {f"{m}.pos": float(j[f"{m}.pos"]) for m in MOTORS}  # perfect follower
        reached = kin.forward_kinematics(np.array([j[f"{m}.pos"] for m in MOTORS], dtype=float))
        off_mm = float(np.linalg.norm(reached[:3, 3] - goal) * 1000)
        check("tracks a reachable table-height goal", off_mm < 20.0, f"{off_mm:.0f} mm off")
        check(
            "home pose sits above the z floor",
            home[2, 3] > EE_Z_FLOOR_M,
            f"home z={home[2, 3]:.3f}, floor={EE_Z_FLOOR_M}",
        )
    finally:
        teleop.disconnect()

    print("\n8. the one-euro filter smooths tracking noise")
    # Measured on the live sim: the IK turns ~1 mm of hand noise into ~3 deg of joint motion,
    # so this filter is what stands between hand tremor and a snapping arm.
    from .quest.filters import OneEuroFilter

    rng = np.random.default_rng(0)
    unfiltered, filtered = [], []
    filt = OneEuroFilter(1.0, 0.3)
    t = 0.0
    for i in range(120):
        t += 1 / 30
        clean = np.array([0.001 * i, 0.0, 0.0])  # a steady 3 cm/s reach
        noisy = clean + rng.normal(0, 0.003, 3)  # 3 mm tracking noise
        unfiltered.append(noisy)
        filtered.append(filt(noisy, t))
    raw_step = float(np.abs(np.diff(np.array(unfiltered), axis=0)).max()) * 1000
    smooth_step = float(np.abs(np.diff(np.array(filtered), axis=0)).max()) * 1000
    check(
        "filter reduces the worst frame-to-frame step",
        smooth_step < raw_step / 2,
        f"{raw_step:.1f} mm -> {smooth_step:.1f} mm",
    )
    drift = float(np.linalg.norm(filtered[-1] - np.array([0.001 * 119, 0.0, 0.0]))) * 1000
    check("filter still follows the hand (no runaway lag)", drift < 15.0, f"{drift:.1f} mm behind")

    print("\n7. the page is served")
    import urllib.request

    teleop2 = Quest(QuestConfig(host="127.0.0.1", port=PORT + 1, tls=False))
    teleop2.connect()
    try:
        base = f"http://127.0.0.1:{PORT + 1}"
        # nosec B310 - a fixed http://127.0.0.1 URL built from PORT, not user input
        body = urllib.request.urlopen(f"{base}/", timeout=5).read().decode()  # nosec B310
        check("index.html served", "Quest teleop" in body and "app.js" in body)
        js = urllib.request.urlopen(f"{base}/static/app.js", timeout=5).read().decode()  # nosec B310
        check("app.js served", "requestAnimationFrame" in js and "gripSpace" in js)
    finally:
        teleop2.disconnect()

    print("\n" + ("ALL CHECKS PASSED" if not _failures else f"FAILURES: {_failures}"))
    return 1 if _failures else 0


if __name__ == "__main__":
    sys.exit(main())
