#!/usr/bin/env python3
"""Put the trained part of each Isaac expert-only checkpoint on Hugging Face: one PRIVATE model repo per checkpoint.

    lab/.venv/bin/python lab/publishing/hf_publish_expert.py                 # every exported step
    lab/.venv/bin/python lab/publishing/hf_publish_expert.py 021000          # one step
    lab/.venv/bin/python lab/publishing/hf_publish_expert.py --dry-run       # build the folders and cards, upload nothing

Input: outputs/isaac_export/isaac05_so101_vialsort_ws212_expert/<step>/, made by `lab/training/isaac/expert_export.py export`
and proven bit-identical to the checkpoint by its `verify` (25 Nov: all four, 1616 tensors each). Each repo
sari-abdan/vial-sort-isaac05-ws212-expert-<step> gets expert.safetensors, pretrained_model/ (the small files),
training_state/, expert_export.py (to rebuild), offline_check.json, LICENSE, NOTICE and a card. Private, as asked on
25 Nov (they can be made public later on the Hub). A repo that already exists and is public is not touched.
After the upload every file is checked on the Hub: same size, and the same sha256 for the large ones.
Re-running is safe: the large-folder upload resumes and skips what is already there.
"""

import argparse
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
REPO = Path(os.environ.get("LAB_DATA", Path.home() / "lerobot")).expanduser()  # the data folder, with outputs/
EXPORT = REPO / "outputs/isaac_export/isaac05_so101_vialsort_ws212_expert"
STAGE = REPO / "outputs/isaac_export/hf"
BASE_DIR = Path.home() / "isaac/ckpt/Isaac-0.5-SO100_101"
USER = "sari-abdan"
DATASET = "sari-abdan/vial-sort-slots-220"
HELD_OUT = [7, 34, 61, 88, 115, 142, 169, 196]


def name_of(step: str) -> str:
    return f"vial-sort-isaac05-ws212-expert-{int(step)}"


def offline(step: str) -> dict:
    p = REPO / f"outputs/isaac/offline_ft_{step}.json"
    d = json.loads(p.read_text())
    return d.get("summary", d)


def card(step: str, steps: list[str], info: dict) -> str:
    S = int(step)
    rows = []
    for s in steps:
        o = offline(s)
        cells = f"{int(s):,} steps | {o['mae_mean']:.2f}° | {o['gripper_direction_right']} / {o['gripper_moves']}"
        rows.append(f"| **{cells.replace(' | ', '** | **')}** |" if s == step else f"| {cells} |")
    zs = json.loads((REPO / "outputs/isaac/offline_zero_shot.json").read_text())
    zs = zs.get("summary", zs)
    o = offline(step)
    others = "\n".join(f"- [`{USER}/{name_of(s)}`](https://huggingface.co/{USER}/{name_of(s)})"
                       + (" (this one)" if s == step else "") for s in steps)
    return f"""---
license: apache-2.0
library_name: lerobot
pipeline_tag: robotics
base_model: PerceptronAI/Isaac-0.5-SO100_101
datasets:
- {DATASET}
tags:
- lerobot
- robotics
- vision-language-action
- isaac-0.5
- so101
---

# Isaac 0.5 on 212 vial-sorting demonstrations, action expert only, {S:,} steps

Perceptron's Isaac 0.5 (a 35.7B-parameter mixture-of-experts vision-language-action model, about 2.5B active per token),
fine-tuned to move a vial from one named slot to another, or into a bin, with a low-cost SO-101 arm. Only its 0.58B
action expert was trained; the backbone is Perceptron's, frozen. It is a research checkpoint, not a product, and
**it has not been run on the robot yet**: the only result so far is the offline test below.

## This repo holds only the trained part

A full checkpoint of this run is 72 GB, and 70 GB of that is the public base model, unchanged. This repo has what
training changed, plus what is needed to put the checkpoint back together:

| | |
|---|---|
| `expert.safetensors` | the trained action expert: {info['trained_tensors']} tensors, {info['trained_params']:,} parameters, float32 (2.3 GB) |
| `pretrained_model/` | every small file of the checkpoint: configs, processors and their statistics, tokenizer, shard index |
| `training_state/` | optimizer, scheduler and RNG state at step {S:,}, to continue training (4.6 GB) |
| `expert_export.py` | rebuilds the full checkpoint (needs `torch` and `safetensors`) |
| `offline_check.json` | the held-out test below, sample by sample |

```bash
hf download PerceptronAI/Isaac-0.5-SO100_101 --revision {info['base_revision']} --local-dir isaac05-base   # 143 GB
hf download {USER}/{name_of(step)} --local-dir export
python export/expert_export.py rebuild export --base isaac05-base/recorded_policy --out rebuilt          # writes 68 GB
```

`rebuilt/pretrained_model` then loads with Perceptron's LeRobot fork
([perceptron-ai-inc/isaac](https://github.com/perceptron-ai-inc/isaac)). The frozen tensors are the base's float32
weights cast to bfloat16, which is how the trainer saved them. The rebuild gives back the original checkpoint bit for
bit: this was checked for all four checkpoints of the run, 1616 tensors each, and a rebuilt copy made the same
predictions on the held-out test.

## Training

| | |
|---|---|
| Starting weights | [`PerceptronAI/Isaac-0.5-SO100_101`](https://huggingface.co/PerceptronAI/Isaac-0.5-SO100_101), Perceptron's SO-100/101 checkpoint (revision `{info['base_revision'][:7]}`) |
| Trained | the action expert only (a flow-matching transformer, float32 master weights). Vision encoder and language backbone frozen in bfloat16. Perceptron's trainer only offers training every weight, about 572 GB of training state; our launcher forces the expert-only path, so `train_expert_only` in the saved config still says `false` |
| Data | 212 of the 220 demonstrations of [`{DATASET}`](https://huggingface.co/datasets/{DATASET}) (episodes {', '.join(map(str, HELD_OUT[:-1]))} and {HELD_OUT[-1]} held out for testing), idle start and end trimmed (108,253 frames), operator-free start frames on the wrist camera, one sentence per move, image augmentation |
| Joints and statistics | stored in Isaac's joint convention (signs [1, −1, 1, 1, 1, 1], offsets [0, 90, 90, 0, 0, 0] degrees, converted back at inference). Normalisation keeps Isaac's pooled SO-100/101 percentiles, widened only where ours go further (wrist flex +15 %, elbow +3 %) |
| Steps | {S:,} of a 21,000-step run at batch size 12 (21,000 steps = 2.3 passes); AdamW (β 0.9/0.95, no weight decay, gradient clip 1.0), expert learning rate 5e-05 after 200 warm-up steps, cosine decay to 5e-06; bfloat16 |
| Inputs | wrist camera → Isaac's `top` slot, overhead (`top_down`) camera → its `side` slot, both 640×480; the 6 joint positions; the prompt |
| Output | 6 absolute joint targets, chunks of 60 steps at 30 fps |
| Hardware | one RTX PRO 6000 Blackwell (96 GB): 2.24 s per step, 88 GiB, 13 hours for 21,000 steps |

Perceptron's loader accepts only H100 GPUs. We dropped that check alone (the torch/CUDA version check stays), so the
outputs on our GPU are not verified by Perceptron; the test below is ours.

## Held-out test (offline, not on the robot)

At 76 moments, every 2 seconds of the 8 held-out demonstrations, the model gets the two images, the joints and the
prompt and predicts a chunk. Its first second is compared with what the operator did next. "Gripper" counts, over the
21 moments where the operator's gripper opened or closed by more than 5°, how often the model's moved the same way.

| | mean joint error | gripper |
|---|---|---|
| Isaac 0.5 before fine-tuning | {zs['mae_mean']:.1f}° | {zs['gripper_direction_right']} / {zs['gripper_moves']} |
| holding still | {o['hold_still_mean']:.1f}° | – |
{chr(10).join(rows)}

This checkpoint, per joint (shoulder pan, shoulder lift, elbow, wrist flex, wrist roll, gripper):
{', '.join(f"{v:.1f}°" for v in o['mae_deg'].values())}. The test is open loop: the model never sees the result of
its own actions, so it says little about whether a grasp succeeds.

## Prompt grammar

> Move the vial from position 3 of the right rack to slot 6 of the left rack.
> Move the vial from position 4 of the left rack to the bin.

Left and right are read from the follower arm: the left rack is the rack to the left of the arm, which is the top rack
in the overhead camera. Source slots in training are 1, 3, 4 and 6; destination slots 1, 3 and 6, or the bin. Slots
2 and 5 appear in no training prompt, on purpose.

## Checkpoints of this run

{others}

## License

Apache-2.0, like the base model. This is a modified version of Isaac 0.5 for SO-100 and SO-101 by Perceptron AI: the
action expert's weights were fine-tuned and the policy's normalisation statistics replaced, as described above.
"""


NOTICE = """This repository contains a modified version of "Isaac 0.5 for SO-100 and SO-101"
(https://huggingface.co/PerceptronAI/Isaac-0.5-SO100_101) by Perceptron AI, licensed under the Apache License 2.0
(see LICENSE). Changes: the weights of the action expert were fine-tuned on vial-sorting demonstrations with an SO-101
arm, and the policy's normalisation statistics were replaced. Only the changed weights are included here.
"""


def link(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        dst.unlink()
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def stage(step: str, steps: list[str]) -> Path:
    src, dst = EXPORT / step, STAGE / name_of(step)
    info = json.loads((src / "EXPORT.json").read_text())
    for p in sorted(src.rglob("*")):
        if p.is_file():
            link(p, dst / p.relative_to(src))
    link(LAB / "training/isaac/expert_export.py", dst / "expert_export.py")
    link(REPO / f"outputs/isaac/offline_ft_{step}.json", dst / "offline_check.json")
    link(BASE_DIR / "LICENSE", dst / "LICENSE")
    (dst / "NOTICE").write_text(NOTICE)
    (dst / "README.md").write_text(card(step, steps, info))
    return dst


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""):
            h.update(b)
    return h.hexdigest()


def publish(folder: Path, repo: str) -> None:
    from huggingface_hub import HfApi
    api = HfApi()
    api.create_repo(repo, repo_type="model", private=True, exist_ok=True)
    if not api.model_info(repo).private:
        sys.exit(f"{repo} exists and is PUBLIC -- not uploading into it; check it on the Hub first")
    print(f"uploading {folder.name} -> {repo} (private)", flush=True)
    api.upload_large_folder(repo_id=repo, folder_path=str(folder), repo_type="model", private=True,
                            print_report_every=120)
    remote = {s.rfilename: s for s in api.model_info(repo, files_metadata=True).siblings}
    local = {str(p.relative_to(folder)): p for p in folder.rglob("*")
             if p.is_file() and ".cache" not in p.relative_to(folder).parts}
    bad = []
    for rel, p in sorted(local.items()):
        r = remote.get(rel)
        if r is None or r.size != p.stat().st_size:
            bad.append(f"{rel}: {'missing' if r is None else f'size {r.size} != {p.stat().st_size}'}")
        elif r.lfs is not None and r.lfs.sha256 != sha256(p):
            bad.append(f"{rel}: sha256 differs")
    if bad:
        sys.exit(f"{repo}: the Hub does not match the disk: {bad[:5]}")
    print(f"private: https://huggingface.co/{repo}  ({len(local)} files, every one checked: size, and sha256 of the "
          f"{sum(1 for r in local if remote[r].lfs is not None)} large ones)", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("steps", nargs="*", help="e.g. 021000; default: every exported step")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    every = sorted(p.name for p in EXPORT.iterdir() if (p / "EXPORT.json").is_file())
    for step in a.steps or every:
        folder = stage(step, every)
        if a.dry_run:
            print(f"staged {folder} -> {USER}/{name_of(step)} (dry run, nothing uploaded)")
            continue
        publish(folder, f"{USER}/{name_of(step)}")


if __name__ == "__main__":
    main()
