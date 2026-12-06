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

"""Config for the Meta Quest (WebXR) teleoperator.

Mirrors upstream's ``XRControllerConfig`` field-for-field where the meaning is the same
(``hand_side``, ``clutch_threshold``, ``base_T_anchor``) so the downstream clutch/IK code is
a drop-in, and replaces the CloudXR knobs with the browser-bridge ones (``port``, ``tls``).
"""

from __future__ import annotations

from dataclasses import dataclass, field

from lerobot.teleoperators.config import TeleoperatorConfig

# Static rebase from the WebXR/OpenXR controller frame (X=Right, Y=Up, Z=Backward) into the
# robot base frame (X=Forward, Y=Left, Z=Up). A proper rotation (det=+1): controller motion
# forward -> robot +X, right -> robot -Y, up -> robot +Z. Identical to upstream's
# _DEFAULT_BASE_T_ANCHOR — WebXR shares OpenXR's handedness, so the matrix carries over.
_DEFAULT_BASE_T_ANCHOR: list[list[float]] = [
    [0.0, 0.0, -1.0, 0.0],
    [-1.0, 0.0, 0.0, 0.0],
    [0.0, 1.0, 0.0, 0.0],
    [0.0, 0.0, 0.0, 1.0],
]


@TeleoperatorConfig.register_subclass("quest")
@dataclass(kw_only=True)
class QuestConfig(TeleoperatorConfig):
    """Meta Quest controller over WebXR (the headset's own browser; no app, no CloudXR)."""

    hand_side: str = "right"
    """Which controller drives the arm: ``"left"`` or ``"right"``. A plain ``str`` (validated
    in ``__post_init__``) because draccus cannot decode ``Literal``-typed fields from the CLI."""

    clutch_threshold: float = 0.5
    """Squeeze value above which the loop's clutch engages (held-to-enable deadman)."""

    port: int = 8443
    """TCP port the bridge serves the WebXR page and its WebSocket on (one origin for both,
    so the headset accepts the self-signed cert once)."""

    host: str = "0.0.0.0"  # nosec B104  - see `tls` and quest.md
    """Bind address. ``0.0.0.0`` is required for the Wi-Fi path (the headset connects over the
    LAN). Use ``127.0.0.1`` with the ``adb reverse`` USB path to keep the arm off the network."""

    tls: bool = True
    """Serve HTTPS. WebXR needs a secure context, so this is required over the LAN. Set False
    ONLY for the ``adb reverse`` path, where the headset loads ``http://localhost:<port>``
    (a secure context by definition) — see ``lab/quest/quest_adb.sh``."""

    cert_dir: str | None = None
    """Where to keep the generated self-signed cert. ``None`` -> ``lab/quest/certs/``."""

    filter_min_cutoff: float = 1.0
    """One-euro cutoff [Hz] as the hand approaches rest. Lower = smoother but laggier.
    0 disables the filter entirely (raw tracking, measured at ~10 deg/frame joint snaps)."""

    filter_beta: float = 0.3
    """How fast the one-euro cutoff opens with hand speed. Higher = less lag on fast moves,
    at the cost of letting more noise through while moving."""

    camera_proxy_url: str | None = None
    """Base URL of an MJPEG source to relay into the headset, e.g. the Isaac sim server
    ``http://127.0.0.1:6060``. The page is served over HTTPS, so it cannot load an ``http://``
    image directly (mixed content) — and the sim may not even be reachable from the headset.
    Relaying through the bridge solves both. ``None`` -> no camera panel (the real-arm case,
    where passthrough already shows the operator the actual robot)."""

    stale_after_s: float = 0.3
    """Treat the controller as disengaged if no frame has arrived for this long — the deadman
    for a dropped Wi-Fi link or a headset the operator took off. ``lab/arm_lab`` uses 0.5 s
    for the same job; this is tighter because the clutch already freezes the arm on release."""

    base_T_anchor: list[list[float]] = field(  # noqa: N815  (frameA_T_frameB convention)
        # Fresh copy per instance: returning the module-level list itself would alias one
        # mutable matrix across every config.
        default_factory=lambda: [row.copy() for row in _DEFAULT_BASE_T_ANCHOR]
    )
    """Static 4x4 [row-major] transform rebasing the WebXR controller frame into the robot
    base frame. Defaults to WebXR (X=Right, Y=Up, Z=Backward) -> robot (X=Forward, Y=Left,
    Z=Up). Plain nested lists so the config stays serializable."""

    def __post_init__(self):
        if self.hand_side not in ("left", "right"):
            raise ValueError(f"hand_side must be 'left' or 'right', got {self.hand_side!r}")
