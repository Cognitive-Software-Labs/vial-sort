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

"""Drive the SIMULATED SO-101 with the Quest — the no-hardware-risk way to practise.

Same clutch -> IK pipeline as ``lab/quest/teleoperate.py``; only the robot differs. Nothing
can be damaged here, so this is the right place to learn the grip/trigger idiom and to check
the axis directions feel right before touching the real arm.

Terminal 1 (Isaac's own env — takes a few minutes to build the scene)::

    source ~/isaac-venv/bin/activate
    python ~/lerobot/isaac/sim_server.py --headless --with-bin

Terminal 2 (the normal lerobot env)::

    PYTHONPATH=lab lab/.venv/bin/python -m quest.teleoperate_sim

Watch the sim while you drive it at http://127.0.0.1:6060/ (three live camera feeds).
"""

import logging
import time
from dataclasses import dataclass, field

from lerobot.utils.robot_utils import precise_sleep
from lerobot.utils.utils import init_logging

from .common import EE_Z_FLOOR_M, FPS, MAX_JOINT_STEP_DEG, RESET_DURATION_S, HoldLatch, setup_quest
from .quest import QuestConfig
from .sim import SimRobot


@dataclass
class SimTeleopConfig:
    """Loop knobs. Mirrors the fields ``setup_quest`` reads from the hardware config."""

    teleop: QuestConfig = field(default_factory=QuestConfig)
    robot: None = None  # unused by setup_quest; present so the config satisfies LoopConfig
    reset_to_origin: bool = True
    reset_duration: float = RESET_DURATION_S
    ee_z_floor: float = EE_Z_FLOOR_M

    # Largest joint-target change per tick (see MAX_JOINT_STEP_DEG).
    max_joint_step_deg: float = MAX_JOINT_STEP_DEG


def main() -> None:
    import argparse

    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--sim-host", default="127.0.0.1")
    p.add_argument("--sim-port", type=int, default=6060)
    p.add_argument("--hand", default="right", choices=["left", "right"])
    p.add_argument("--port", type=int, default=8443, help="bridge port the headset connects to")
    p.add_argument("--no-tls", action="store_true", help="USB/adb path: plain HTTP on localhost")
    p.add_argument(
        "--episode", type=int, default=None, help="stage this sheet episode (vials + home) before starting"
    )
    p.add_argument("--no-reset", action="store_true", help="skip the startup slew to the reset pose")
    p.add_argument(
        "--cam",
        default="cam_side",
        choices=["cam_side", "cam_top", "cam_wrist", "none"],
        help="which sim camera to show inside the headset",
    )
    args = p.parse_args()

    init_logging()

    cfg = SimTeleopConfig(
        teleop=QuestConfig(
            hand_side=args.hand,
            port=args.port,
            tls=not args.no_tls,
            host="127.0.0.1" if args.no_tls else "0.0.0.0",  # nosec B104  - see QuestConfig.tls
            # Relay a sim camera into the headset: in the sim there is nothing in the room to
            # look at, so without this the operator drives blind.
            camera_proxy_url=f"http://{args.sim_host}:{args.sim_port}",
        ),
        reset_to_origin=not args.no_reset,
    )

    if args.cam != "cam_side":
        print(f"NOTE: open the page with ?cam={args.cam} to see that camera in the headset.")

    robot = SimRobot(args.sim_host, args.sim_port)
    robot.connect()

    if args.episode is not None:
        info = robot.reset_episode(args.episode)
        print(f"staged episode {args.episode}: {info.get('task')}")
        print(f"  scene L:{info.get('left')} R:{info.get('right')} -> {info.get('dest')}")

    motor_names = [k.removesuffix(".pos") for k in robot.action_features if k.endswith(".pos")]
    device = setup_quest(cfg, robot, motor_names)
    device.startup()

    hold = HoldLatch(motor_names)
    print(f"Driving the SIM. The {args.cam} feed is shown IN the headset.")
    print(f"Also on this workstation: http://{args.sim_host}:{args.sim_port}/  — Ctrl-C to stop.\n")
    try:
        while True:
            t0 = time.perf_counter()
            obs = robot.get_observation()
            action = hold.resolve(device.compute(obs), obs)
            robot.send_action(action)
            precise_sleep(max(1.0 / FPS - (time.perf_counter() - t0), 0.0))
    except KeyboardInterrupt:
        pass
    finally:
        logging.info("Stopping")
        try:
            device.cleanup()
        finally:
            robot.disconnect()


if __name__ == "__main__":
    main()
