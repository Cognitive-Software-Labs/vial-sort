"""The pi05 no-operator-start fix (lab/training/pi05/noop_start.py) for the 2-camera Isaac datasets.

Same idea and the same numbers as for pi05: home-pose start frames sometimes get their wrist image
replaced by a view of the arm at home with nobody leaning in, so "a face between the jaws" stops
meaning GO. pi05 swaps wrist + left_bottom; the Isaac copies have no left_bottom (they keep wrist and
top_down), so only the wrist is swapped. Lives in its own module so DataLoader workers can unpickle it.
"""
import sys
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pi05"))
from noop_start import NoOperatorStart  # noqa: E402

SWAP_CAMS = ("wrist",)


class NoOperatorStartWrist(NoOperatorStart):
    def _swap(self, item, idx):
        if idx in self._noop_home_set and float(torch.rand(())) < self._noop_swap:
            dataset, frames, _ = self._noop_pools[int(torch.multinomial(self._noop_weights, 1))]
            donor = dataset[self._pick(frames)]
            for cam in SWAP_CAMS:
                item[f"observation.images.{cam}"] = donor[f"observation.images.{cam}"]
        return item
