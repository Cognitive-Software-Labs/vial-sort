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

"""Joint-space rate limit — the last line of defence against a snap.

``EEBoundsAndSafety`` already caps the *Cartesian* step, but near the arm's working pose the
IK turns a small Cartesian move into a large joint move (measured: ~3 deg of joint per 1 mm of
hand), so an EE limit alone still permits a violent joint snap. ``lab/arm_lab/server.py``
solves the same problem on this rig by walking the commanded goal at most ``max_step`` per
30 Hz tick; this is that idea as a pipeline step, so both the sim and the real arm get it.

It is a safety net, not the smoother: the one-euro filter on the controller pose
(:mod:`quest.quest.filters`) is what makes motion feel good. This only clips what is
left, so in normal use it should rarely engage.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from lerobot.configs.types import FeatureType, PipelineFeatureType, PolicyFeature
from lerobot.lerobot_types import RobotAction
from lerobot.processor import ProcessorStepRegistry, RobotActionProcessorStep


@ProcessorStepRegistry.register("quest_joint_rate_limit")
@dataclass
class JointRateLimit(RobotActionProcessorStep):
    """Clamp how far any joint target may move per control tick.

    Attributes:
        motor_names: joints to limit, in action order.
        max_step_deg: largest change per tick for the arm joints. At 30 Hz, 3.0 is
            90 deg/s — the value ``lab/arm_lab`` runs the real follower at.
        max_gripper_step: the jaw is RANGE_0_100, not degrees, and it needs to close fast to
            grasp, so it gets its own (looser) limit.
    """

    motor_names: list[str]
    max_step_deg: float = 3.0
    max_gripper_step: float = 10.0
    _prev: dict[str, float] | None = field(default=None, init=False, repr=False)

    def action(self, action: RobotAction) -> RobotAction:
        if self._prev is None:  # first engaged frame: accept it, the clutch guarantees no jump
            self._prev = {f"{n}.pos": float(action[f"{n}.pos"]) for n in self.motor_names}
            return action

        for name in self.motor_names:
            key = f"{name}.pos"
            if key not in action:
                continue
            limit = self.max_gripper_step if name == "gripper" else self.max_step_deg
            previous = self._prev[key]
            delta = float(action[key]) - previous
            if delta > limit:
                delta = limit
            elif delta < -limit:
                delta = -limit
            value = previous + delta
            action[key] = value
            self._prev[key] = value
        return action

    def reset(self) -> None:
        """Drop the history — the clutch re-latches on engage, so the next frame starts fresh."""
        self._prev = None

    def transform_features(
        self, features: dict[PipelineFeatureType, dict[str, PolicyFeature]]
    ) -> dict[PipelineFeatureType, dict[str, PolicyFeature]]:
        for name in self.motor_names:
            features[PipelineFeatureType.ACTION][f"{name}.pos"] = PolicyFeature(
                type=FeatureType.ACTION, shape=(1,)
            )
        return features
