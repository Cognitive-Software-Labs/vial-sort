"""Training-time fix for "the operator's face in the wrist camera means GO".

In the SO-101 vial-sort recordings the operator leans over the robot at the
start of every episode, so the wrist camera at home shows a face between the
gripper jaws and left_bottom shows a person beside the arm. At the end of the
episode the operator has stepped back. pi05 learned that as its GO signal and
sits at home in every rollout, where nobody leans in (probes 2026-10-19:
swapping in a training START wrist image makes a frozen rollout frame go in
4/4, the END wrist image of the same episode keeps it frozen).

NoOperatorStart is a LeRobotDataset whose home-pose start frames sometimes get
their wrist + left_bottom images replaced by a donor view of the arm at home
with nobody leaning in: half from parked END frames of the training episodes
(the operator has mostly stepped back by then), half from rollout recordings
where pi05 sat at home -- the exact deployment view. Keep the rollout sessions
that lab/evaluation/probes/probe_go.py tests on OUT of the donors. Everything else of the
sample is untouched: state, the other cameras (vial still at the source), and
the real 50-step action chunk that leaves home. A fraction of all samples is
redirected to those home-start frames so they are seen often enough.

Lives in its own module so DataLoader workers (spawn) can unpickle the class.
"""
import glob

import numpy as np
import pandas as pd
import torch

from lerobot.datasets.lerobot_dataset import LeRobotDataset

SWAP_CAMS = ("wrist", "left_bottom")
HOME_DEG = 5.0          # a start frame counts as "at home" while the state is this close to the episode's first state
PARK_DEG = 2.0          # a training donor frame is "parked" this close to the episode's final state
ROLLOUT_HOME_DEG = 8.0  # a frozen rollout drifts a few degrees; within this of the take's first state is "at home"


def _rows(root):
    df = pd.concat(pd.read_parquet(f) for f in sorted(glob.glob(f"{root}/data/chunk-*/*.parquet")))
    df = df.sort_values("index")
    if not (df["index"].to_numpy() == np.arange(len(df))).all():
        raise ValueError(f"{root}: `index` is not 0..N-1, relative and absolute indices would differ")
    return df


def _frames(root, ref):
    """`index` of every frame within the pool's degree limit of its episode's reference state."""
    out = []
    for _, g in _rows(root).groupby("episode_index"):
        s = np.stack(g["observation.state"].to_numpy())[:, :5]
        out.extend(g["index"].to_numpy()[ref(s)].tolist())
    return np.asarray(out, dtype=np.int64)


class NoOperatorStart(LeRobotDataset):
    def noop_setup(self, donor_root: str, redirect: float, swap: float, rollout_roots=()) -> str:
        if self.episodes is not None and len(self.episodes) != self.meta.total_episodes:
            raise ValueError("NoOperatorStart assumes the full dataset (relative index == `index`)")
        home = []
        for _, g in _rows(self.root).groupby("episode_index"):
            s = np.stack(g["observation.state"].to_numpy())[:, :5]
            near = np.abs(s - s[0]).max(1) < HOME_DEG
            n = len(near) if near.all() else int(np.argmin(near))
            home.extend(g["index"].to_numpy()[:n].tolist())
        self._noop_home = np.asarray(home, dtype=np.int64)
        self._noop_home_set = frozenset(home)
        self._noop_redirect, self._noop_swap = float(redirect), float(swap)

        def donor(root):
            # same decoding + augmentation as the training samples, no action chunk needed
            return LeRobotDataset(self.repo_id, root=root, image_transforms=self.image_transforms,
                                  video_backend=self._video_backend, return_uint8=self._return_uint8,
                                  tolerance_s=self.tolerance_s)

        # [(dataset, frame indices, share of all swaps)]: training parked ends, then rollouts by size
        parked = _frames(donor_root, lambda s: np.abs(s - s[-1]).max(1) < PARK_DEG)
        rolls = [(r, _frames(r, lambda s: np.abs(s - s[0]).max(1) < ROLLOUT_HOME_DEG)) for r in rollout_roots]
        rolls = [(r, f) for r, f in rolls if len(f)]
        n_roll = sum(len(f) for _, f in rolls)
        self._noop_pools = [(donor(donor_root), parked, 1.0 if not n_roll else 0.5)]
        self._noop_pools += [(donor(r), f, 0.5 * len(f) / n_roll) for r, f in rolls]
        self._noop_weights = torch.tensor([w for *_, w in self._noop_pools])
        pools = ", ".join(f"{len(f)} from {d.root.name} ({w:.0%})" for d, f, w in self._noop_pools)
        return (f"NoOperatorStart: {len(home)} home-start frames; donors {pools}; "
                f"redirect {redirect:.0%} of samples, swap {swap:.0%} of "
                f"{tuple(c for c in SWAP_CAMS if f'observation.images.{c}' in self.meta.features)} on them")

    # torch seeds its own RNG per DataLoader worker (numpy's would repeat across workers)
    def _pick(self, arr):
        return int(arr[int(torch.randint(len(arr), ()))])

    def _redirect(self, idx):
        return self._pick(self._noop_home) if float(torch.rand(())) < self._noop_redirect else idx

    def _swap(self, item, idx):
        if idx in self._noop_home_set and float(torch.rand(())) < self._noop_swap:
            dataset, frames, _ = self._noop_pools[int(torch.multinomial(self._noop_weights, 1))]
            donor = dataset[self._pick(frames)]
            for cam in SWAP_CAMS:
                key = f"observation.images.{cam}"
                if key in item:            # 2-camera copies (wrist + top_down) have no left_bottom: swap what exists
                    item[key] = donor[key]
        return item

    def __getitem__(self, idx):
        if isinstance(idx, slice):
            return super().__getitem__(idx)
        idx = self._redirect(int(idx))
        return self._swap(super().__getitem__(idx), idx)

    def __getitems__(self, indices):
        indices = [self._redirect(int(i)) for i in indices]
        return [self._swap(item, i) for item, i in zip(super().__getitems__(indices), indices)]
