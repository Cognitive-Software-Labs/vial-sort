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

"""Shared device + control-loop infrastructure for the Quest -> SO-101 scripts.

Ported from upstream LeRobot's ``examples/isaac_teleop_to_so101/common.py`` (Apache-2.0),
with the CloudXR transport and the leader-arm device removed and the URDF taken from this
repo instead of the HF bucket. The clutch -> IK pipeline below is upstream's, unchanged.

Consumed by ``teleoperate.py`` and ``record.py``, which both build a :class:`Device` bundle
and run the same loop: read -> (maybe command) -> hold-when-idle -> sleep. ``compute(obs)``
returns ``None`` to mean "idle -> hold at the measured pose".
"""

from __future__ import annotations

import json
import logging
import sys
import time
from collections.abc import Callable
from contextlib import suppress
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

import numpy as np

from lerobot.lerobot_types import RobotAction, RobotObservation
from lerobot.model.kinematics import RobotKinematics
from lerobot.processor import (
    RobotProcessorPipeline,
    robot_action_observation_to_transition,
    transition_to_robot_action,
)
from lerobot.robots import RobotConfig, make_robot_from_config
from lerobot.robots.so_follower import SOFollowerConfig  # noqa: F401  (registers so101_follower)
from lerobot.robots.so_follower.robot_kinematic_processor import (
    EEBoundsAndSafety,
    InverseKinematicsEEToJoints,
)
from lerobot.utils.constants import HF_LEROBOT_HOME
from lerobot.utils.robot_utils import precise_sleep

from .quest import Clutch, JointRateLimit, MapQuestActionToRobotAction, Quest, QuestConfig

# Fixed rate [Hz] for the teleoperate loop and the pre-loop slews / connect-wait poll sleeps.
FPS = 30

# Per-frame EE rate limit [m]. With raise_on_jump=False, EEBoundsAndSafety clamps an
# over-limit step instead of raising, absorbing a tracking glitch as one slow frame. At
# FPS=30, 0.1 m/frame caps EE speed at ~3 m/s. (end_effector_bounds clips the absolute target.)
MAX_EE_STEP_M = 0.1

# Soft-orientation IK weight: small but nonzero so the wrist follows the hand while position
# dominates (the 5-DOF SO-101 cannot realize an arbitrary orientation).
#
# 0.001, NOT upstream's 0.01. lab/arm_lab/server.py already found 0.01 "left ~2 cm of
# position error on larger moves" on this arm, and a 30 Hz closed-loop simulation of this
# pipeline (fresh solver per run, reachable goals) agrees:
#     weight   settled position error
#     0.01       ~90 mm      <- upstream default: the gripper lands nowhere near the hand
#     0.001      ~10 mm      <- this value
#     0.0        0 mm straight ahead, but ~140 mm off on a sideways goal, because with no
#                orientation term the solver has a null space and wanders into a bad arm
#                configuration. Soft-but-nonzero is both accurate AND stable.
# The residual ~10 mm is the 5-DOF arm trading orientation against position; the operator
# closes that loop by eye, and re-gripping re-centers. Raise it if the wrist should follow
# the hand more closely at the cost of position.
IK_ORIENTATION_WEIGHT = 0.001

# Lowest EE z [m] the clutch may command. Upstream uses 0.0, assuming the URDF base origin
# sits at the table plane — it does NOT on this arm: FK of an ordinary mid-range pose already
# returns z = -0.015, so a 0.0 floor would clip the very first engaged frame upward and could
# block the real picking height. Measured, not guessed; re-measure with --dry_run plus
# lab/arm_lab if the arm is re-mounted, and set this just below the lowest z the task needs.
EE_Z_FLOOR_M = -0.05

# Largest joint-target change per control tick. At FPS=30, 3.0 deg = 90 deg/s, the speed
# lab/arm_lab drives the real follower at. The one-euro filter on the controller pose does
# the actual smoothing; this only clips what survives it (see quest/limits.py).
MAX_JOINT_STEP_DEG = 3.0

# Default duration [s] for the startup reset-to-origin slew.
RESET_DURATION_S = 5.0

# How often to re-print the connection hint while waiting for the headset [s].
_HEADSET_REMINDER_S = 20.0

# The SO-101 URDF (upstream fetches it from the HF robot-urdfs bucket; here
# lab/arm_lab/fetch_so101.sh puts it on disk, and lab/arm_lab uses the same file).
LAB = Path(__file__).resolve().parents[1]
URDF_PATH = LAB / "arm_lab" / "SO101" / "so101_new_calib.urdf"

# Optional cached file written by upstream's override_reset_pose.py; honored if present.
RESET_POSE_FILE = str(HF_LEROBOT_HOME / "reset_poses" / "{robot_name}" / "{robot_id}.json")

# Reset target in each motor's native units (arm joints in degrees, gripper RANGE_0_100,
# 100 = open). THIS ARM's start pose, copied from vla_server.py's HOME_POSE: the v5 episodes
# all begin here, so a Quest episode that starts here is in-distribution for the trained
# policies. (Upstream's generic default was pan -4, lift -103, elbow 97, wrist_flex 78,
# wrist_roll -65, gripper 0.) Override per-arm without editing this file by writing
# RESET_POSE_FILE — see upstream's override_reset_pose.py.
RESET_ORIGIN_DEG: dict[str, float] = {
    "shoulder_pan": -2.8,
    "shoulder_lift": -106.2,
    "elbow_flex": 96.4,
    "wrist_flex": -102.7,
    "wrist_roll": -165.6,
    "gripper": 0.7,
}

logger = logging.getLogger(__name__)


class LoopConfig(Protocol):
    """Structural type for the loop knobs ``build_device`` reads.

    Both ``TeleoperateConfig`` and ``RecordConfig`` satisfy it, keeping ``common`` decoupled
    from either entry point's concrete config.
    """

    teleop: QuestConfig
    robot: RobotConfig
    reset_to_origin: bool
    reset_duration: float
    ee_z_floor: float
    max_joint_step_deg: float


# Per-device bundle consumed by the shared loop. ``compute`` returns None to mean
# "idle -> hold at the measured pose"; ``startup`` warms up; ``cleanup`` disconnects.
@dataclass(frozen=True)
class Device:
    compute: Callable[[RobotObservation | None], RobotAction | None]
    startup: Callable[[], None]
    cleanup: Callable[[], None]


def hold_action(obs: RobotObservation, motor_names: list[str]) -> dict[str, float]:
    """Re-send the measured joints — the explicit hold when a device is idle."""
    return {f"{name}.pos": float(obs[f"{name}.pos"]) for name in motor_names}


class HoldLatch:
    """Resolve the per-frame action, holding one LATCHED pose while the device is idle.

    Re-sending the freshly measured joints on every idle frame would ratchet the arm
    downward: under gravity the P-only servo settles below its goal by a steady-state
    error, so each re-command of the measurement lowers the goal by that error again.
    Latching the target once on the active->idle transition holds a fixed pose instead.
    """

    def __init__(self, motor_names: list[str]):
        self._motor_names = motor_names
        self._held: dict[str, float] | None = None

    def resolve(self, action: RobotAction | None, obs: RobotObservation) -> RobotAction:
        """Pass through an active action (clearing the latch); latch + hold when idle."""
        if action is not None:
            self._held = None
            return action
        if self._held is None:
            self._held = hold_action(obs, self._motor_names)
        return self._held


def slew(
    robot,
    motor_names: list[str],
    target_fn: Callable[[], dict[str, float]],
    duration_s: float,
) -> None:
    """Linearly slew all joints from their current measured pose toward a target."""
    obs = robot.get_observation()
    start = {name: float(obs[f"{name}.pos"]) for name in motor_names}
    n_steps = max(1, int(duration_s * FPS))
    for step in range(1, n_steps + 1):
        alpha = step / n_steps
        target = target_fn()
        action = {f"{name}.pos": start[name] + alpha * (target[name] - start[name]) for name in motor_names}
        robot.send_action(action)
        precise_sleep(1.0 / FPS)


def _load_reset_target(reset_pose_file: Path, motor_names: list[str]) -> dict[str, float]:
    """Return reset targets: the saved reset pose if present, else RESET_ORIGIN_DEG."""
    if reset_pose_file.exists():
        saved = json.loads(reset_pose_file.read_text())
        # Fill any missing motors from the fallback dict.
        return {name: float(saved.get(name, RESET_ORIGIN_DEG.get(name, 0.0))) for name in motor_names}
    return {name: RESET_ORIGIN_DEG.get(name, 0.0) for name in motor_names}


def _wait_for_headset(teleop_device: Quest) -> None:
    """Block until the headset streams a tracked controller frame.

    User-paced, re-printing the connect help every ``_HEADSET_REMINDER_S``; ``Ctrl-C`` aborts
    (no hard timeout — donning a headset and accepting a certificate takes as long as it takes).
    """
    print("Waiting for the headset…  (Ctrl-C to abort)")
    last_reminder = time.time()
    announced_page = False
    while True:
        teleop_device.get_action()  # refreshes is_tracking from the newest frame
        if teleop_device.is_tracking:
            print("Headset connected — controller is streaming.\n")
            return
        # The page being open but not yet immersive is the most common sticking point, so
        # call it out specifically rather than repeating the generic hint.
        if teleop_device.n_clients > 0 and not announced_page:
            print("Page is open — now press 'Enter' on it and pick up the controller.")
            announced_page = True
        if time.time() - last_reminder >= _HEADSET_REMINDER_S:
            teleop_device.print_connect_help()
            last_reminder = time.time()
        time.sleep(1.0 / FPS)


def setup_quest(cfg: LoopConfig, robot, motor_names: list[str]) -> Device:
    """Build the Quest device bundle (clutch + soft-orientation IK pipeline)."""
    if not URDF_PATH.is_file():
        raise FileNotFoundError(
            f"SO-101 URDF not found at {URDF_PATH}. Fetch it with: bash lab/arm_lab/fetch_so101.sh "
            "(Simulation/SO101 of https://github.com/TheRobotStudio/SO-ARM100 at a pinned commit)."
        )
    kinematics_solver = RobotKinematics(
        urdf_path=str(URDF_PATH),
        target_frame_name="gripper_frame_link",
        joint_names=motor_names,
    )

    teleop_config = cfg.teleop
    teleop_device = Quest(teleop_config)

    # The clutch (below) turns the raw grip pose into an absolute base-frame ee_pose; this
    # pipeline maps it to joint targets: rename -> bounds/rate-limit -> IK.
    quest_to_robot_joints_processor = RobotProcessorPipeline[
        tuple[RobotAction, RobotObservation], RobotAction
    ](
        steps=[
            MapQuestActionToRobotAction(),
            # raise_on_jump=False: an over-limit step (e.g. a tracking glitch) is clamped +
            # warned instead of raised, since a crash mid-loop would leave the arm uncontrolled.
            # The z floor keeps a stray target off the table (see EE_Z_FLOOR_M); x/y stay at a
            # loose [-1,1] m box, which the arm cannot reach anyway.
            EEBoundsAndSafety(
                end_effector_bounds={"min": [-1.0, -1.0, cfg.ee_z_floor], "max": [1.0, 1.0, 1.0]},
                max_ee_step_m=MAX_EE_STEP_M,
                raise_on_jump=False,
            ),
            # initial_guess_current_joints=False: warm-start from the previous IK solution so
            # the joint trajectory stays continuous frame-to-frame.
            InverseKinematicsEEToJoints(
                kinematics=kinematics_solver,
                motor_names=motor_names,
                initial_guess_current_joints=False,
                orientation_weight=IK_ORIENTATION_WEIGHT,
            ),
            # Last line of defence: the EE limit above cannot see that a small Cartesian step
            # becomes a large joint step near this arm's working pose.
            JointRateLimit(motor_names=motor_names, max_step_deg=cfg.max_joint_step_deg),
        ],
        to_transition=robot_action_observation_to_transition,
        to_output=transition_to_robot_action,
    )

    # The clutch is built in startup() (after the optional reset slew, seeded from the
    # post-slew MEASURED pose) and shared with compute() via nonlocal.
    clutch: Clutch | None = None
    prev_enabled = False

    def startup() -> None:
        nonlocal clutch
        # Connect and wait for the operator to don the headset BEFORE moving the arm, so the
        # reset slew happens while they are watching.
        teleop_device.connect()
        if not teleop_device.is_connected:
            raise ValueError("Teleop is not connected!")
        _wait_for_headset(teleop_device)

        if cfg.reset_to_origin:
            reset_pose_file = Path(RESET_POSE_FILE.format(robot_name=robot.name, robot_id=robot.id))
            target = _load_reset_target(reset_pose_file, motor_names)
            source = str(reset_pose_file) if reset_pose_file.exists() else "built-in defaults"
            print(f"Reset target source: {source}")
            print(f"Resetting to origin over {cfg.reset_duration:.1f} s…")
            slew(robot, motor_names, lambda: target, cfg.reset_duration)
            print("Reset complete.")

        # Seed the clutch home from the arm's measured pose (FK of the current joints) so the
        # first engage is jump-free, whether or not a reset slew ran.
        obs0 = robot.get_observation()
        q_measured_deg = np.array([float(obs0[f"{name}.pos"]) for name in motor_names], dtype=float)
        home_base_T_ee = kinematics_solver.forward_kinematics(q_measured_deg)  # noqa: N806
        clutch = Clutch(home_base_T_ee)

        print("Ready. Hold the GRIP to drive the arm; the TRIGGER is the gripper.\n")

    def compute(robot_obs: RobotObservation | None) -> RobotAction | None:
        nonlocal prev_enabled
        if clutch is None:  # set in startup(), which runs before compute()
            raise RuntimeError("compute() called before startup(); the clutch is not initialized")
        # The signature allows None because upstream's Device protocol does (some devices
        # ignore the observation); this one cannot — the engage edge latches the clutch home
        # from forward kinematics on the MEASURED joints, so a missing observation would mean
        # silently latching a stale pose and jumping the arm on the next engage.
        if robot_obs is None:
            raise ValueError("the Quest device needs the robot observation every frame")
        quest_action = teleop_device.get_action()
        grip_pos = np.asarray(quest_action["grip_pos"], dtype=float)
        grip_quat = np.asarray(quest_action["grip_quat"], dtype=float)
        squeeze = float(quest_action["squeeze"])
        trigger = float(quest_action["trigger"])
        enabled = squeeze > teleop_config.clutch_threshold

        # On the engage edge, latch the clutch home at the arm's MEASURED EE pose (FK of
        # the live joints) and the controller origin so the per-frame delta starts at zero.
        # Latching the last commanded pose instead would snap the arm back to it at full
        # servo speed if the arm moved while disengaged (gravity sag, external contact).
        is_engage_frame = enabled and not prev_enabled
        if is_engage_frame:
            q_measured = np.array([float(robot_obs[f"{name}.pos"]) for name in motor_names], dtype=float)
            measured_base_T_ee = kinematics_solver.forward_kinematics(q_measured)  # noqa: N806
            clutch.engage(grip_pos, grip_quat, measured_base_T_ee=measured_base_T_ee)
            # Re-anchor the pipeline state at the measured pose as well: EEBoundsAndSafety's
            # rate limiter and the IK warm start otherwise still reference the stale
            # pre-disengage command and would fight the fresh home for several frames.
            quest_to_robot_joints_processor.reset()
        prev_enabled = enabled

        # SAFETY GATE: command the robot ONLY while the clutch is engaged; otherwise return
        # None so the loop holds the measured joints (releasing the grip freezes the arm).
        if not enabled:
            return None

        # Rebase the raw grip pose onto the EE, then run the pipeline. closedness = trigger.
        ee_pos, ee_quat = clutch.rebase(grip_pos, grip_quat)
        ee_action = {
            "ee_pose": np.concatenate([ee_pos, ee_quat]).astype(np.float32),
            "closedness": trigger,
        }
        return quest_to_robot_joints_processor((ee_action, robot_obs))

    return Device(compute=compute, startup=startup, cleanup=teleop_device.disconnect)


def build_device(cfg: LoopConfig) -> tuple:
    """Connect the follower, build the Quest device, and run its pre-loop startup.

    Connects the follower FIRST (so the startup slew / clutch-home seed can read live joints).
    On any failure after ``connect()`` the follower is disconnected so the connection — and
    with it the torque state — never leaks.

    Returns ``(robot, device, motor_names)``.
    """
    # SO-101/SO-100 only (both share the SO-101 URDF), reject other followers.
    supported_robots = {"so101_follower", "so100_follower"}
    if cfg.robot.type not in supported_robots:
        raise ValueError(
            f"This example only supports SO-101/SO-100 followers ({sorted(supported_robots)}), "
            f"but got --robot.type={cfg.robot.type}."
        )

    # The degree-based pipeline relies on --robot.use_degrees (default True).
    robot = make_robot_from_config(cfg.robot)
    robot.connect()
    device: Device | None = None
    try:
        # Joint names in action order, read from {name}.pos action features (robot-agnostic).
        motor_names = [key.removesuffix(".pos") for key in robot.action_features if key.endswith(".pos")]
        device = setup_quest(cfg, robot, motor_names)
        device.startup()
    except BaseException:
        # Reap a partially-started device, then always disconnect the follower.
        if device is not None:
            with suppress(Exception):
                device.cleanup()
        robot.disconnect()
        raise

    return robot, device, motor_names


def init_keyboard_listener():
    """Recording shortcuts, terminal-first so they work over SSH.

    Whenever stdin is a TTY we use the stdlib :class:`TerminalKeyListener` directly rather
    than upstream's pynput-first :func:`init_keyboard_listener`, whose global listener would
    capture the workstation console instead of this (often SSH) terminal. With no TTY we defer
    to upstream (pynput on a GUI, else headless no-op).
    """
    if not (sys.stdin is not None and sys.stdin.isatty()):
        from lerobot.utils.keyboard_input import init_keyboard_listener as _upstream

        return _upstream()

    from lerobot.utils.keyboard_input import TerminalKeyListener, apply_recording_control

    events = {"exit_early": False, "rerecord_episode": False, "stop_recording": False}

    # n/r/q are the arrow/Esc equivalents that survive escape-sequence splitting over laggy
    # SSH/VNC links. Case-insensitive so Shift+letter still works.
    def on_key(name: str) -> None:
        key = name.lower()
        if key in ("right", "n"):
            apply_recording_control("right", events)
        elif key in ("left", "r"):
            apply_recording_control("left", events)
        elif key in ("esc", "q"):
            apply_recording_control("esc", events)

    listener = TerminalKeyListener(on_key)
    listener.start()
    logging.info(
        "Keyboard control via terminal — keep this terminal focused: "
        "Right/n = end episode early, Left/r = re-record, Esc/q = stop."
    )
    return listener, events
