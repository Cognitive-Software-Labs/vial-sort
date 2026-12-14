"""Perceptron's isaac/scripts/finetune.py, plus our opt-ins.

Launch with the Isaac venv's torchrun from the data folder (~/lerobot); all arguments go to lerobot-train:

    ~/isaac/lerobot/.venv/bin/torchrun --standalone --nproc_per_node=2 ~/vial-sort/lab/training/isaac/finetune.py <lerobot-train args>

Like theirs: one process per GPU, a CPU (gloo) + CUDA (nccl) process group so FSDP2 can offload to
the CPU, then lerobot.scripts.lerobot_train. Added:

- isaac_unlock: the loader accepts the A100s / RTX PRO 6000 (it only allows H100s).
- ISAAC_TRAIN=expert: train only the 0.58B flow/DiT action expert, backbone frozen. Perceptron's
  config rejects train_expert_only ("only dense training"), but their freezing code supports it
  (setup_qwen35_vla_for_training(train_expert_only=True)). Their report (arXiv v2, Section 7.1) says
  expert-only training gave no better final policy than full fine-tuning, which stays their default;
  no measurement of it was found there. The frozen backbone then loads in BF16 through the inference
  path (72 GB instead of 572 GB of FP32 training state); only the expert gets FP32 masters and AdamW
  moments.
- NOOP=1 (+ NOOP_DONOR_ROOT, NOOP_ROLLOUT_ROOTS, NOOP_REDIRECT, NOOP_SWAP): the pi05 no-operator
  start swap: wrist only on the 2-camera copies (noop_isaac.py), wrist + left_bottom on 5-camera ones
  (lab/training/pi05/noop_start.py, as for pi05).
"""
import logging
import os
import runpy
import sys
from pathlib import Path

import torch
import torch.distributed as dist

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "rollout" / "isaac"))  # isaac_unlock, shared with the server
import isaac_unlock  # noqa: F401,E402


def _expert_only() -> None:
    from lerobot.policies.perceptron_isaac import modeling_perceptron_isaac as mpi
    from lerobot.policies.perceptron_isaac import modeling_qwen35_vla as q35

    setup = q35.setup_qwen35_vla_for_training

    def setup_expert_only(model, **kwargs):
        kwargs["train_expert_only"] = True
        return setup(model, **kwargs)

    # _configure_training_parameters imports this name at call time, so the module attribute is what it gets
    q35.setup_qwen35_vla_for_training = setup_expert_only
    # FP32 master loading is only for dense training; the frozen backbone takes the BF16 path
    mpi.PerceptronIsaacPolicy._loads_native_f32_masters = lambda self, *, training, storage_dtypes: False

    # Their guard admits training only under a live FSDP2 split over >= 2 processes, because DENSE
    # training cannot fit one GPU. Expert-only on one GPU without FSDP does: the backbone then loads
    # straight onto the GPU in BF16 (as for inference) and the expert is promoted to FP32 in place.
    guard = mpi.PerceptronIsaacPolicy._require_native_training_supported

    def guard_expert_only(self):
        if mpi.detect_full_shard_topology() is None:
            return
        return guard(self)

    mpi.PerceptronIsaacPolicy._require_native_training_supported = guard_expert_only

    # The BF16 load path rounds every tensor to BF16, the expert included -- although the base package
    # stores it in FP32, and so does every checkpoint we save (backbone BF16, expert F32). Promoting
    # back to FP32 cannot undo that rounding, and each resume would round again. So after promotion
    # the trainable tensors are copied exactly from the files they were loaded from.
    promote = mpi.PerceptronIsaacPolicy._promote_trainable_parameters_to_fp32

    def promote_and_restore(self, module):
        promote(self, module)
        if getattr(self, "_exact_f32_restored", False):
            return
        import json
        from pathlib import Path

        from safetensors import safe_open

        trainable = {n: p for n, p in module.named_parameters() if p.requires_grad}
        for p in trainable.values():   # under FSDP2 the original defers this to accelerate; do it here
            if p.is_floating_point() and p.dtype != torch.float32:
                p.data = p.data.to(torch.float32)
        root = Path(self.config.hf_model_path)
        weight_map = json.loads((root / "model.safetensors.index.json").read_text())["weight_map"]
        by_file, restored, not_f32 = {}, 0, []
        for name in trainable:
            if name not in weight_map:
                raise RuntimeError(f"trainable {name} not in {root}; cannot restore its FP32 values")
            by_file.setdefault(weight_map[name], []).append(name)
        with torch.no_grad():
            for fname, names in by_file.items():
                with safe_open(str(root / fname), framework="pt", device="cpu") as sf:
                    for name in names:
                        if sf.get_slice(name).get_dtype() != "F32":
                            not_f32.append(name)
                            continue
                        trainable[name].data.copy_(sf.get_tensor(name))
                        restored += 1
        self._exact_f32_restored = True
        print(f"finetune.py: {restored}/{len(trainable)} trainable tensors restored exactly from F32 in {root}"
              + (f"; not stored as F32: {not_f32[:3]}" if not_f32 else ""), flush=True)

    mpi.PerceptronIsaacPolicy._promote_trainable_parameters_to_fp32 = promote_and_restore
    print("finetune.py: ISAAC_TRAIN=expert -> only model.action_expert.* trains", flush=True)


def _noop() -> None:
    import lerobot.datasets.factory as factory
    from noop_isaac import NoOperatorStart, NoOperatorStartWrist

    make = factory.make_train_eval_datasets

    def make_noop(cfg, *args, **kwargs):
        dataset, eval_dataset = make(cfg, *args, **kwargs)
        # 5-camera copies swap wrist + left_bottom, as the pi05 runs do; 2-camera copies only the wrist
        five = "observation.images.left_bottom" in dataset.meta.features
        dataset.__class__ = NoOperatorStart if five else NoOperatorStartWrist
        rollouts = [r for r in os.environ.get("NOOP_ROLLOUT_ROOTS", "").split(",") if r]
        msg = dataset.noop_setup(os.environ["NOOP_DONOR_ROOT"], float(os.environ.get("NOOP_REDIRECT", "0.08")),
                                 float(os.environ.get("NOOP_SWAP", "0.75")), rollouts)
        logging.info(msg)
        print(msg, flush=True)
        return dataset, eval_dataset

    # lerobot_train does `from lerobot.datasets.factory import make_train_eval_datasets` when runpy runs it
    factory.make_train_eval_datasets = make_noop


def main() -> None:
    if os.environ.get("ISAAC_TRAIN", "dense") == "expert":
        _expert_only()
    if os.environ.get("NOOP") == "1":
        _noop()
    device = torch.device("cuda", int(os.environ["LOCAL_RANK"]))
    torch.cuda.set_device(device)
    dist.init_process_group(backend="cpu:gloo,cuda:nccl", device_id=device)
    try:
        runpy.run_module("lerobot.scripts.lerobot_train", run_name="__main__", alter_sys=True)
    finally:
        if dist.is_initialized():
            dist.destroy_process_group()


if __name__ == "__main__":
    main()
