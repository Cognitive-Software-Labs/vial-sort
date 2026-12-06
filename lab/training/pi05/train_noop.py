"""lerobot-train with NoOperatorStart swapped in for the training dataset.

    NOOP_DONOR_ROOT=data/vial-sort-ws100 lab/.venv/bin/python lab/training/pi05/train_noop.py <lerobot-train args>

Takes exactly the lerobot-train arguments; lab/training/pi05/train.sh calls it when NOOP=1, from the data folder.
Env: NOOP_DONOR_ROOT (untrimmed dataset that still has the parked end frames),
NOOP_ROLLOUT_ROOTS (comma list of rollout recordings where the arm sat at home --
NOT the sessions probe_go.py tests on), NOOP_REDIRECT (fraction of samples sent to
home-start frames, default 0.08), NOOP_SWAP (fraction of those that get the
no-operator wrist/left_bottom, default 0.75).
See noop_start.py for why.

FUSED_ADAMW=1 builds torch's fused AdamW: the same update math in one kernel. The default
(foreach) AdamW allocates about one extra full-size copy of the model during the update, so a
pi05 full fine-tune peaks at ~37 GiB at ANY batch size -- too much for a 40 GB A100. Fused cuts
the update to 30 GiB; batch 8 then peaks at 35.6 GiB reserved (measured 2026-11-05).
"""
import logging
import os

import lerobot.scripts.lerobot_train as lerobot_train
from noop_start import NoOperatorStart

_make = lerobot_train.make_train_eval_datasets


def _make_noop(cfg):
    dataset, eval_dataset = _make(cfg)
    dataset.__class__ = NoOperatorStart
    rollouts = [r for r in os.environ.get("NOOP_ROLLOUT_ROOTS", "").split(",") if r]
    logging.info(dataset.noop_setup(os.environ["NOOP_DONOR_ROOT"],
                                    float(os.environ.get("NOOP_REDIRECT", "0.08")),
                                    float(os.environ.get("NOOP_SWAP", "0.75")), rollouts))
    return dataset, eval_dataset


lerobot_train.make_train_eval_datasets = _make_noop

if os.environ.get("FUSED_ADAMW") == "1":
    import torch

    _adamw_init = torch.optim.AdamW.__init__

    def _fused_init(self, params, *args, **kwargs):
        kwargs.setdefault("fused", True)
        _adamw_init(self, params, *args, **kwargs)

    torch.optim.AdamW.__init__ = _fused_init
    print("FUSED_ADAMW=1: AdamW will be built with fused=True", flush=True)  # logging is not set up yet here

if __name__ == "__main__":
    lerobot_train.main()
