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

"""Check the Quest -> Isaac-sim chain with a synthetic headset: no Quest, no real arm.

    PYTHONPATH=lab lab/.venv/bin/python -m quest.selftest_sim

Needs ``~/lerobot/isaac/sim_server.py`` already running (see ``lab/history/isaac_sim/isaac_sim.md``). Unlike
``quest.selftest``, which simulates the robot too, this drives the REAL clutch -> IK
pipeline against the REAL simulated arm and asserts the four properties that matter:

1. the deadman holds (clutch released -> the arm does not move, however far the hand goes),
2. engaging never teleports the arm,
3. hand motion maps 1:1 onto the right robot axes,
4. the trigger opens and closes the jaw.

Run it before trusting a session — it separates "the Quest path is wrong" from "the sim or
the scene is wrong".
"""

from __future__ import annotations

import asyncio
import socket
import sys
import threading
import time
from dataclasses import dataclass, field

import numpy as np

from lerobot.model.kinematics import RobotKinematics

from .common import EE_Z_FLOOR_M, FPS, MAX_JOINT_STEP_DEG, URDF_PATH, HoldLatch, setup_quest
from .quest import QuestConfig
from .sim import SimRobot

PORT = 18600  # not the real 8443, so this never collides with a live session

# Shared with the synthetic headset thread: the hand pose and buttons it should report.
_STATE: dict = {"p": [0.0, 0.0, 0.0], "squeeze": 0.0, "trigger": 0.0, "stop": False}
_failures: list[str] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    print(f"  {'PASS' if ok else 'FAIL'}  {name}{'  ' + detail if detail else ''}")
    if not ok:
        _failures.append(name)


def _headset_thread() -> None:
    """Connect once the bridge is listening, then stream _STATE at 60 Hz."""

    async def run() -> None:
        import aiohttp

        for _ in range(300):  # the bridge starts inside device.startup(), so wait for it
            try:
                with socket.create_connection(("127.0.0.1", PORT), timeout=0.5):
                    break
            except OSError:
                await asyncio.sleep(0.1)
        async with (
            aiohttp.ClientSession() as session,
            session.ws_connect(f"http://127.0.0.1:{PORT}/ws") as ws,
        ):
            while not _STATE["stop"]:
                await ws.send_json(
                    {
                        "session": "vr",
                        "hands": {
                            "right": {
                                "p": list(_STATE["p"]),
                                "q": [0.0, 0.0, 0.0, 1.0],
                                "squeeze": _STATE["squeeze"],
                                "trigger": _STATE["trigger"],
                                "a": False,
                                "b": False,
                                "stick_click": False,
                                "stick": [0, 0],
                            }
                        },
                    }
                )
                await asyncio.sleep(1 / 60)

    asyncio.new_event_loop().run_until_complete(run())


@dataclass
class _Cfg:
    """The loop knobs ``setup_quest`` reads."""

    teleop: QuestConfig = field(default_factory=lambda: QuestConfig(port=PORT, tls=False, host="127.0.0.1"))
    robot: None = None
    reset_to_origin: bool = True
    reset_duration: float = 2.0
    ee_z_floor: float = EE_Z_FLOOR_M

    # Largest joint-target change per tick (see MAX_JOINT_STEP_DEG).
    max_joint_step_deg: float = MAX_JOINT_STEP_DEG


def main() -> int:
    threading.Thread(target=_headset_thread, daemon=True).start()

    robot = SimRobot()
    robot.connect()
    motors = [k.removesuffix(".pos") for k in robot.action_features if k.endswith(".pos")]
    kinematics = RobotKinematics(
        urdf_path=str(URDF_PATH), target_frame_name="gripper_frame_link", joint_names=motors
    )

    device = setup_quest(_Cfg(), robot, motors)
    device.startup()  # waits for the synthetic headset, then slews to the reset pose
    hold = HoldLatch(motors)

    def ee_now() -> np.ndarray:
        obs = robot.get_observation()
        q = np.array([obs[f"{m}.pos"] for m in motors], dtype=float)
        return kinematics.forward_kinematics(q)[:3, 3]

    def run_loop(seconds: float) -> None:
        for _ in range(int(seconds * FPS)):
            t0 = time.perf_counter()
            obs = robot.get_observation()
            robot.send_action(hold.resolve(device.compute(obs), obs))
            time.sleep(max(1 / FPS - (time.perf_counter() - t0), 0))

    try:
        ee_start = ee_now()
        print(f"\nEE at start: {ee_start.round(4)}")

        print("\n1. deadman: clutch released, hand moves 20 cm")
        _STATE["p"] = [0.0, 0.0, -0.20]
        run_loop(1.0)
        ee_idle = ee_now()
        moved_mm = float(np.linalg.norm(ee_idle - ee_start) * 1000)
        check("arm does not move while disengaged", moved_mm < 5.0, f"{moved_mm:.1f} mm")

        print("\n2. engage: must not teleport")
        _STATE["squeeze"] = 0.9
        time.sleep(0.2)
        run_loop(0.4)
        ee_engage = ee_now()
        jump_mm = float(np.linalg.norm(ee_engage - ee_idle) * 1000)
        check("no jump on the engage edge", jump_mm < 15.0, f"{jump_mm:.1f} mm")

        print("\n3. tracking: hand +8 cm forward, +4 cm up")
        _STATE["p"] = [0.0, 0.04, -0.28]
        run_loop(2.5)
        delta = ee_now() - ee_engage
        check("tracks forward (+x)", delta[0] > 0.04, f"dx={delta[0] * 100:+.1f} cm")
        check("tracks up (+z)", delta[2] > 0.02, f"dz={delta[2] * 100:+.1f} cm")
        check("no sideways drift", abs(delta[1]) < 0.03, f"dy={delta[1] * 100:+.1f} cm")

        print("\n4. gripper: the trigger is absolute")
        jaw_open = robot.get_observation()["gripper.pos"]
        _STATE["trigger"] = 1.0
        run_loop(1.0)
        jaw_closed = robot.get_observation()["gripper.pos"]
        _STATE["trigger"] = 0.0
        run_loop(1.0)
        jaw_reopened = robot.get_observation()["gripper.pos"]
        check(
            "trigger closes then reopens the jaw",
            jaw_closed < jaw_open - 20 and jaw_reopened > jaw_closed + 20,
            f"{jaw_open:.0f} -> {jaw_closed:.0f} -> {jaw_reopened:.0f}",
        )
    finally:
        _STATE["stop"] = True
        device.cleanup()
        robot.disconnect()

    print("\n" + ("ALL CHECKS PASSED" if not _failures else f"FAILURES: {_failures}"))
    return 1 if _failures else 0


if __name__ == "__main__":
    sys.exit(main())
