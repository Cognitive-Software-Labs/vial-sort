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

"""Meta Quest controller teleoperator over WebXR.

A deliberately thin reader, matching upstream ``XRController``'s contract exactly
(``grip_pos``, ``grip_quat``, ``squeeze``, ``trigger`` — pose already in the robot base
frame, analogs in [0, 1]) so the clutch, processor and IK downstream are drop-in copies of
the official Isaac Teleop example. The only difference is the transport: the pose arrives
from the headset's browser over a WebSocket (:mod:`.bridge`) instead of CloudXR/OpenXR.

Stateless across frames: no clutch here, no gripper mapping — both live in the owning loop.
"""

from __future__ import annotations

import logging
import time
from pathlib import Path
from typing import Any

import numpy as np

from lerobot.lerobot_types import RobotAction
from lerobot.teleoperators.teleoperator import Teleoperator
from lerobot.utils.errors import DeviceNotConnectedError
from lerobot.utils.rotation import Rotation

from .bridge import QuestBridge
from .config_quest import QuestConfig
from .filters import OneEuroFilter, QuatOneEuro

logger = logging.getLogger(__name__)

# Identity pose returned while the controller is not tracked. Paired with squeeze/trigger =
# 0.0 so the owning loop disengages the clutch and freezes the arm.
_IDENTITY_POS = np.zeros(3, dtype=np.float32)
_IDENTITY_QUAT = np.array([0.0, 0.0, 0.0, 1.0], dtype=np.float32)


class Quest(Teleoperator):
    """Meta Quest controller read over WebXR from the headset's own browser.

    No app on the headset and no CloudXR: :meth:`connect` starts a local HTTPS server, the
    operator opens it in the Quest browser and presses Enter, and the page streams the grip
    pose + buttons back over a WebSocket.
    """

    config_class = QuestConfig
    name = "quest"

    def __init__(self, config: QuestConfig):
        super().__init__(config)
        self.config: QuestConfig = config
        self._bridge = QuestBridge(
            host=config.host,
            port=config.port,
            tls=config.tls,
            cert_dir=Path(config.cert_dir) if config.cert_dir else None,
            camera_proxy_url=config.camera_proxy_url,
        )
        # Rotation/translation of the static WebXR-anchor -> robot-base rebase, split once.
        anchor = np.asarray(config.base_T_anchor, dtype=float)
        self._anchor_rot = anchor[:3, :3]
        self._anchor_pos = anchor[:3, 3]
        self._is_tracking = False
        self._connected = False
        # Signal conditioning on a noisy sensor: without it the IK amplifies a few mm of hand
        # tremor into ~10 deg/frame joint snaps (measured on this arm).
        self._pos_filter = (
            OneEuroFilter(config.filter_min_cutoff, config.filter_beta)
            if config.filter_min_cutoff > 0
            else None
        )
        self._rot_filter = (
            QuatOneEuro(config.filter_min_cutoff, config.filter_beta)
            if config.filter_min_cutoff > 0
            else None
        )
        # Rising-edge bookkeeping for the operator-facing log line only (the clutch itself
        # lives in the loop).
        self._prev_squeeze_engaged = False

    # ------------------------------------------------------------------ lifecycle

    @property
    def is_connected(self) -> bool:
        return self._connected

    def connect(self, calibrate: bool = True) -> None:  # noqa: ARG002  (XR self-calibrates)
        if self._connected:
            return
        self._bridge.start()
        self._connected = True
        self._bridge.print_connect_help()

    def disconnect(self) -> None:
        if not self._connected:
            return
        self._bridge.stop()
        self._connected = False

    @property
    def is_calibrated(self) -> bool:
        """Always True: XR controllers are self-calibrating.

        The clutch re-centers on every engage, so there is nothing to capture up front.
        """
        return True

    def calibrate(self) -> None:
        """No-op (see :attr:`is_calibrated`)."""

    def configure(self) -> None:
        """No-op: nothing to configure on the headset side."""

    # ------------------------------------------------------------------ features

    @property
    def action_features(self) -> dict:
        return {
            "grip_pos": {"dtype": "float32", "shape": (3,), "names": {"x": 0, "y": 1, "z": 2}},
            "grip_quat": {
                "dtype": "float32",
                "shape": (4,),
                "names": {"qx": 0, "qy": 1, "qz": 2, "qw": 3},
            },
            # get_action returns scalars for these two, so the advertised shape is () (0-d).
            "squeeze": {"dtype": "float32", "shape": (), "names": None},
            "trigger": {"dtype": "float32", "shape": (), "names": None},
        }

    @property
    def feedback_features(self) -> dict:
        return {}

    def send_feedback(self, feedback: dict[str, float]) -> None:
        # The page can pulse the controller's haptics locally (on the clutch edge); there is
        # no robot->headset feedback channel yet.
        raise NotImplementedError

    # ------------------------------------------------------------------ state

    @property
    def is_tracking(self) -> bool:
        """Whether the last :meth:`get_action` read a live, non-stale controller frame.

        ``False`` until the operator opens the page and enters the immersive session; the
        owning loop polls it to wait for them before commanding the arm.
        """
        return self._is_tracking

    def print_connect_help(self) -> None:
        """Print the URL(s) to open in the headset (re-printed while waiting for it)."""
        self._bridge.print_connect_help()

    @property
    def n_clients(self) -> int:
        """How many browser pages are connected (0 = headset not on the page yet)."""
        return self._bridge.n_clients

    @property
    def raw_inputs(self) -> dict[str, Any]:
        """The newest raw button/stick dict for the configured hand (diagnostics, --dry-run).

        Not part of the teleop contract — :meth:`get_action` deliberately exposes only what
        upstream's XRController does, so the downstream code stays a drop-in.
        """
        frame = self._bridge.read()
        if frame is None:
            return {}
        return dict(frame.hands.get(self.config.hand_side) or {})

    # ------------------------------------------------------------------ action

    def get_action(self) -> RobotAction:
        """Return the raw base-frame grip pose for the configured hand.

        When the controller is missing, untracked, or its last frame is older than
        ``stale_after_s``, returns an identity pose with squeeze/trigger = 0.0 so the owning
        loop disengages the clutch and freezes the arm (the deadman for a dropped link).

        Returns:
            ``{"grip_pos": (3,) [m], "grip_quat": (4,) [qx,qy,qz,qw], "squeeze": float,
            "trigger": float}`` — pose in the robot base frame; analogs in ``[0, 1]``.
        """
        if not self._connected:
            raise DeviceNotConnectedError(f"{self} is not connected. Run `.connect()` first.")

        hand = self._read_live_hand()
        self._is_tracking = hand is not None
        if hand is None and self._pos_filter is not None and self._rot_filter is not None:
            # Link dropped or headset put down: forget the history so the next engage starts
            # from the fresh pose instead of being dragged toward a stale one.
            self._pos_filter.reset()
            self._rot_filter.reset()

        grip_pos, grip_quat = _IDENTITY_POS.copy(), _IDENTITY_QUAT.copy()
        squeeze = trigger = 0.0
        if hand is not None:
            # Read every field into locals BEFORE committing any of them: a malformed frame
            # must not mix live values with the safe defaults (a live squeeze paired with a
            # defaulted trigger would keep the clutch engaged while the jaw snapped open).
            try:
                pos = np.asarray(hand["p"], dtype=float)
                quat = np.asarray(hand["q"], dtype=float)
                squeeze_live = float(hand["squeeze"])
                trigger_live = float(hand["trigger"])
                if pos.shape != (3,) or quat.shape != (4,) or not np.isfinite(pos).all():
                    raise ValueError("bad pose shape or non-finite position")
                # Rebase the WebXR anchor frame into the robot base frame (one matrix
                # multiply of the homogeneous transforms): base_T_ctrl = base_T_anchor @ ctrl.
                if self._pos_filter is not None and self._rot_filter is not None:
                    now = time.perf_counter()
                    pos = self._pos_filter(pos, now)
                    quat = self._rot_filter(quat, now)
                pos_base = self._anchor_rot @ pos + self._anchor_pos
                rot_base = self._anchor_rot @ Rotation.from_quat(quat).as_matrix()
            except (KeyError, TypeError, ValueError) as e:
                logger.warning("ignoring malformed controller frame: %s", e)
                self._is_tracking = False
            else:
                grip_pos = pos_base.astype(np.float32)
                grip_quat = Rotation.from_matrix(rot_base).as_quat().astype(np.float32)
                squeeze, trigger = squeeze_live, trigger_live

        self._log_clutch_edge(squeeze)
        return {
            "grip_pos": grip_pos,
            "grip_quat": grip_quat,
            "squeeze": squeeze,
            "trigger": trigger,
        }

    # ------------------------------------------------------------------ helpers

    def _read_live_hand(self) -> dict[str, Any] | None:
        """The configured hand's newest state, or None if absent/stale/not immersive."""
        frame = self._bridge.read()
        if frame is None:
            return None
        if time.perf_counter() - frame.t_recv > self.config.stale_after_s:
            return None
        hand = frame.hands.get(self.config.hand_side)
        return hand if isinstance(hand, dict) else None

    def _log_clutch_edge(self, squeeze: float) -> None:
        """One line per clutch engage/release, so the terminal shows what the operator did."""
        engaged = squeeze > self.config.clutch_threshold
        if engaged != self._prev_squeeze_engaged:
            logger.info("clutch %s", "ENGAGED" if engaged else "released")
        self._prev_squeeze_engaged = engaged
