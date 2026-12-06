#!/usr/bin/env python

# Copyright 2026 NVIDIA Corporation and The HuggingFace Inc. team. All rights reserved.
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

"""Drive the SO-101 follower with a Meta Quest controller (WebXR).

``lerobot-teleoperate``-style CLI (draccus). Run from the repo root::

    # check the headset link first — no robot, no motors, nothing moves
    PYTHONPATH=lab lab/.venv/bin/python -m quest.teleoperate --dry_run=true

    # then drive the arm
    PYTHONPATH=lab lab/.venv/bin/python -m quest.teleoperate \
        --robot.type=so101_follower --robot.port=/dev/ttyACM0 --robot.id=so_follower \
        --robot.calibration_dir=lab/config/calibration/robots/so_follower

Or use the wrapper, which resolves the port/calibration from ``lab/rig/ws_devices.sh``::

    bash lab/quest/run_teleop.sh

In the headset: open the printed URL in the Quest browser, press Enter, then hold the GRIP
to drive and squeeze the TRIGGER to close the gripper. Release the grip and the arm freezes.
"""

import logging
import sys
import time
from dataclasses import dataclass, field

from lerobot.configs import parser
from lerobot.robots import RobotConfig
from lerobot.robots.so_follower import SOFollowerConfig  # noqa: F401  (registers so101_follower)
from lerobot.utils.robot_utils import precise_sleep
from lerobot.utils.utils import init_logging

from .common import EE_Z_FLOOR_M, FPS, MAX_JOINT_STEP_DEG, RESET_DURATION_S, HoldLatch, build_device
from .quest import Quest, QuestConfig


@dataclass
class TeleoperateConfig:
    """CLI for Quest -> SO-101 teleoperation.

    ``--teleop.*`` are the headset/bridge knobs (:class:`QuestConfig`), ``--robot.*`` the
    follower. Use ``--flag=false`` for booleans (draccus style).
    """

    # SO-101 FOLLOWER arm (--robot.type=so101_follower --robot.port=/dev/ttyACM0 --robot.id=...).
    # Not required for --dry_run, which never touches the robot.
    robot: RobotConfig | None = None
    teleop: QuestConfig = field(default_factory=QuestConfig)

    # Print the live controller stream and exit — verifies the headset link, the axis
    # directions and the buttons without connecting to (or moving) the arm.
    dry_run: bool = False

    # Slew all joints to a reset pose before the loop (--reset_to_origin=false keeps the arm
    # where it is). After the slew the clutch seeds its home from the measured pose.
    reset_to_origin: bool = True
    # Duration [s] of the reset-to-origin slew.
    reset_duration: float = RESET_DURATION_S

    # Lowest EE z [m] the clutch may command — the table-strike guard. Default measured on
    # this arm (see EE_Z_FLOOR_M); raise it if the arm is re-mounted higher.
    ee_z_floor: float = EE_Z_FLOOR_M

    # Largest joint-target change per tick (see MAX_JOINT_STEP_DEG).
    max_joint_step_deg: float = MAX_JOINT_STEP_DEG


def dry_run(cfg: TeleoperateConfig) -> None:
    """Stream the controller to the terminal: no robot, no IK, nothing moves.

    This is the first thing to run on a new setup. It answers, in order: does the headset
    reach the bridge, is the controller tracked, do the analogs read 0..1, and does moving
    your hand forward/left/up increase x/y/z in the ROBOT frame (the base_T_anchor rebase is
    already applied, so these are the numbers the clutch will see).
    """
    teleop = Quest(cfg.teleop)
    teleop.connect()
    print("Robot-frame grip pose. +x forward (away from the base), +y left, +z up.")
    print("Move your hand along each axis and check the sign. Ctrl-C to stop.\n")
    # On a terminal, redraw one line in place. Piped or redirected (a log over SSH), '\r'
    # would flood the file with one line per frame, so print a throttled line instead.
    tty = sys.stdout.isatty()
    last_print = 0.0
    try:
        while True:
            t0 = time.perf_counter()
            action = teleop.get_action()
            raw = teleop.raw_inputs
            pos, quat = action["grip_pos"], action["grip_quat"]
            state = "TRACKED " if teleop.is_tracking else "no frame"
            clutch = "ENGAGED" if action["squeeze"] > cfg.teleop.clutch_threshold else "   —   "
            buttons = " ".join(k for k in ("a", "b", "stick_click") if raw.get(k)) or "-"
            if tty or t0 - last_print >= 0.5:
                last_print = t0
                lead = "\r" if tty else ""
                print(
                    f"{lead}{state} | clutch {clutch} | "
                    f"x{pos[0]:+.3f} y{pos[1]:+.3f} z{pos[2]:+.3f} | "
                    f"quat {quat[0]:+.2f},{quat[1]:+.2f},{quat[2]:+.2f},{quat[3]:+.2f} | "
                    f"squeeze {action['squeeze']:.2f} trigger {action['trigger']:.2f} | "
                    f"btn {buttons}  ",
                    end="" if tty else "\n",
                    flush=True,
                )
            precise_sleep(max(1.0 / FPS - (time.perf_counter() - t0), 0.0))
    except KeyboardInterrupt:
        print()
    finally:
        teleop.disconnect()


@parser.wrap()
def teleoperate(cfg: TeleoperateConfig):
    init_logging()
    if cfg.dry_run:
        dry_run(cfg)
        return
    if cfg.robot is None:
        raise SystemExit(
            "--robot.type is required to drive the arm (e.g. --robot.type=so101_follower "
            "--robot.port=/dev/ttyACM0). Use --dry_run=true to check the headset link only, "
            "or run `bash lab/quest/run_teleop.sh`, which fills these in."
        )

    robot, device, motor_names = build_device(cfg)
    hold = HoldLatch(motor_names)
    try:
        while True:
            t0 = time.perf_counter()
            obs = robot.get_observation()
            # Idle (compute() -> None) holds the pose latched on the active->idle edge.
            action = hold.resolve(device.compute(obs), obs)
            robot.send_action(action)
            precise_sleep(max(1.0 / FPS - (time.perf_counter() - t0), 0.0))
    except KeyboardInterrupt:
        pass
    finally:
        logging.info("Stopping")
        # A failing device cleanup must not skip the follower disconnect (which is what
        # disables torque on the arm).
        try:
            device.cleanup()
        finally:
            robot.disconnect()


def main():
    teleoperate()


if __name__ == "__main__":
    main()
