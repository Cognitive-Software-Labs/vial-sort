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

"""One-euro filter for the controller pose.

Measured on this arm: the IK turns ~1 mm of hand tracking noise into ~3 deg of joint motion
near the working pose, so a few mm of normal hand tremor becomes a 10 deg/frame snap. A plain
low-pass would cost lag exactly when the operator moves fast, which is the worst trade for
teleoperation. The one-euro filter adapts instead — heavy smoothing while the hand is nearly
still, light smoothing while it moves — which is the same filter ``lab/history/thor/vla_server.py`` already
uses on this rig (``euro_min_cutoff`` / ``euro_beta``).

Reference: Casiez, Roussel & Vogel, "1 Euro Filter" (CHI 2012).
"""

from __future__ import annotations

import math

import numpy as np


class _LowPass:
    """Exponential smoothing that remembers its last output."""

    def __init__(self) -> None:
        self.y: np.ndarray | None = None

    def __call__(self, x: np.ndarray, alpha: float) -> np.ndarray:
        self.y = x if self.y is None else alpha * x + (1.0 - alpha) * self.y
        return self.y

    def reset(self) -> None:
        self.y = None


def _alpha(cutoff: float, dt: float) -> float:
    tau = 1.0 / (2.0 * math.pi * cutoff)
    return 1.0 / (1.0 + tau / dt)


class OneEuroFilter:
    """Adaptive low-pass for a vector signal.

    Args:
        min_cutoff: cutoff [Hz] as the signal approaches rest — lower smooths more.
        beta: how much the cutoff opens up with speed — higher means less lag when moving.
        d_cutoff: cutoff [Hz] of the derivative estimate itself.
    """

    def __init__(self, min_cutoff: float = 1.0, beta: float = 0.3, d_cutoff: float = 1.0):
        self.min_cutoff = float(min_cutoff)
        self.beta = float(beta)
        self.d_cutoff = float(d_cutoff)
        self._x = _LowPass()
        self._dx = _LowPass()
        self._prev: np.ndarray | None = None
        self._t_prev: float | None = None

    def reset(self) -> None:
        """Forget the history — call on a re-clutch so the filter does not drag the new pose."""
        self._x.reset()
        self._dx.reset()
        self._prev = None
        self._t_prev = None

    def __call__(self, x: np.ndarray, t: float) -> np.ndarray:
        x = np.asarray(x, dtype=float)
        if self._t_prev is None or self._prev is None:
            self._t_prev, self._prev = t, x
            self._x(x, 1.0)
            return x
        dt = t - self._t_prev
        if dt <= 0.0:  # duplicate timestamp: nothing new to filter
            dt = 1e-3
        self._t_prev = t

        speed = (x - self._prev) / dt
        self._prev = x
        speed_hat = self._dx(speed, _alpha(self.d_cutoff, dt))
        cutoff = self.min_cutoff + self.beta * float(np.linalg.norm(speed_hat))
        return self._x(x, _alpha(cutoff, dt))


class QuatOneEuro:
    """One-euro on a quaternion, component-wise with hemisphere alignment.

    Component-wise filtering is valid for the small frame-to-frame changes a hand makes, but
    ``q`` and ``-q`` are the same rotation: without aligning the sign to the previous sample a
    sign flip would be smoothed as a 180 deg swing. Renormalised on the way out.
    """

    def __init__(self, min_cutoff: float = 1.0, beta: float = 0.3):
        self._f = OneEuroFilter(min_cutoff, beta)
        self._last: np.ndarray | None = None

    def reset(self) -> None:
        self._f.reset()
        self._last = None

    def __call__(self, q: np.ndarray, t: float) -> np.ndarray:
        q = np.asarray(q, dtype=float)
        if self._last is not None and float(np.dot(q, self._last)) < 0.0:
            q = -q
        out = self._f(q, t)
        norm = float(np.linalg.norm(out))
        out = out / norm if norm > 1e-9 else np.array([0.0, 0.0, 0.0, 1.0])
        self._last = out
        return out
