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

"""Drive the Isaac Sim SO-101 with the Quest, instead of the real follower.

``lab/history/isaac_sim/sim_server.py`` (Isaac's own py3.11 env) already exposes the simulated arm over
HTTP, and ``lab/history/isaac_sim/teleop_record.py`` already drives it from the real leader in the py3.12
lerobot env. Both speak the SAME ``{joint}.pos`` dict this package's Quest device emits, so
the only missing piece is an adapter that makes ``SimClient`` look like a lerobot robot —
then ``setup_quest()`` and the whole clutch -> IK pipeline work against the sim unchanged.

Run the sim server first (see ``lab/history/isaac_sim/isaac_sim.md``)::

    source ~/isaac-venv/bin/activate && python ~/lerobot/isaac/sim_server.py --headless --with-bin
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import requests  # type: ignore[import-untyped]  # no stubs; lab/history/isaac_sim/sim_client.py uses it too

LAB = Path(__file__).resolve().parents[1]
# lab/history/isaac_sim/ is a plain directory of scripts, not a package: add it to the path the same way
# its teleop_record.py does, so `sim_client` imports.
sys.path.insert(0, str(LAB / "history" / "isaac_sim"))

from sim_client import SimClient  # noqa: E402  (needs the sys.path line above)

# The sim's joint order, matching lab/history/isaac_sim/sim_config.py JOINT_NAMES and the real follower.
SIM_JOINTS = ["shoulder_pan", "shoulder_lift", "elbow_flex", "wrist_flex", "wrist_roll", "gripper"]


class SimRobot:
    """Makes ``lab/history/isaac_sim/sim_server.py`` look like the lerobot follower to ``setup_quest()``.

    Only the surface the Quest control loop actually touches is implemented: ``name``/``id``
    (the reset-pose cache path), ``action_features`` (how ``build_device`` derives motor
    names), ``get_observation`` / ``send_action`` (the loop), and connect/disconnect.

    ``get_observation`` deliberately does NOT use :meth:`SimClient.obs`, which also base64-
    decodes and JPEG-decodes three camera frames. The control loop needs joint angles only,
    and at 30 Hz those three decodes per frame are pure waste. The images are still available
    through :meth:`observe_with_images` for the recording path.
    """

    name = "so101_follower_sim"  # matches the robot_type lab/history/isaac_sim/teleop_record.py writes

    def __init__(self, host: str = "127.0.0.1", port: int = 6060, robot_id: str = "sim"):
        self.id = robot_id
        self.client = SimClient(host, port)
        self._base = f"http://{host}:{port}"
        self._session = requests.Session()
        self._connected = False

    # ------------------------------------------------------------------ lifecycle

    def connect(self) -> None:
        """Verify the sim server is up — it takes minutes to boot, so fail loudly here."""
        try:
            info = self.client.ping()
        except requests.RequestException as e:
            raise ConnectionError(
                f"No Isaac sim server at {self._base}. Start it first (in the isaac-venv):\n"
                f"    python ~/lerobot/isaac/sim_server.py --headless --with-bin\n"
                f"and wait for it to finish building the scene. Original error: {e}"
            ) from e
        self._connected = True
        print(f"sim server ok: {info}")

    def disconnect(self) -> None:
        self._connected = False

    @property
    def is_connected(self) -> bool:
        return self._connected

    # ------------------------------------------------------------------ features

    @property
    def action_features(self) -> dict[str, type]:
        return {f"{j}.pos": float for j in SIM_JOINTS}

    @property
    def observation_features(self) -> dict[str, type]:
        return {f"{j}.pos": float for j in SIM_JOINTS}

    @property
    def cameras(self) -> dict:
        # The sim renders its cameras itself; the recording path reads them from /obs rather
        # than through a lerobot camera object, so there is nothing to expose here.
        return {}

    # ------------------------------------------------------------------ control

    def get_observation(self) -> dict[str, float]:
        """Joint angles only (degrees; gripper 0..100), skipping the camera decode."""
        r = self._session.get(f"{self._base}/obs", timeout=5.0)
        r.raise_for_status()
        return {k: float(v) for k, v in r.json()["state"].items()}

    def observe_with_images(self) -> tuple[dict[str, float], dict[str, Any]]:
        """Joints plus the three decoded camera frames — for the recording path."""
        return self.client.obs()

    def send_action(self, action: dict[str, float]) -> dict[str, float]:
        self.client.act({k: float(v) for k, v in action.items()})
        return action

    def home(self) -> None:
        self.client.home()

    def reset_episode(self, episode: int, v4: bool = False) -> dict:
        """Stage the sheet episode (vials teleported into slots, arm homed)."""
        return self.client.reset(episode=episode, v4=v4)
