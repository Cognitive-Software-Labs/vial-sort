"""Keep (or publish) only the trained part of an Isaac 0.5 expert-only fine-tune, and rebuild full checkpoints from it.

An expert-only run (lab/training/isaac/finetune.py, ISAAC_TRAIN=expert) trains just the 0.58B action expert: 588 tensors,
579,186,496 parameters, saved in F32. The other 1028 tensors of every checkpoint are Perceptron's base
`PerceptronAI/Isaac-0.5-SO100_101` (subfolder recorded_policy/hf_model, F32 on the Hub) cast to BF16, unchanged.
So a 72 GB checkpoint = 2.3 GB of trained weights + the public base model + a few small config files.

    PY=~/isaac/lerobot/.venv/bin/python      # any venv with torch + safetensors
    # 1. trained part of a checkpoint: expert.safetensors + every small file + training_state (hard links)
    $PY lab/training/isaac/expert_export.py export outputs/<run>/checkpoints/021000 outputs/isaac_export/<name>/021000
    # 2. prove that base + export == the original checkpoint, tensor for tensor (several pairs share one pass)
    $PY lab/training/isaac/expert_export.py verify --base ~/isaac/ckpt/Isaac-0.5-SO100_101/recorded_policy \
        outputs/isaac_export/<name>/021000=outputs/<run>/checkpoints/021000 ...
    # 3. full loadable checkpoint again (pretrained_model/ + training_state/, ready for offline_check or the arm)
    $PY lab/training/isaac/expert_export.py rebuild outputs/isaac_export/<name>/021000 \
        --base ~/isaac/ckpt/Isaac-0.5-SO100_101/recorded_policy --out outputs/<run>/checkpoints/021000

`--base` is the base model's `recorded_policy` folder, e.g. from
`hf download PerceptronAI/Isaac-0.5-SO100_101 --revision 4626bb822c5803dbb35d10de9ed37a0881dcbb5b`.
"""

import argparse
import filecmp
import json
import os
import shutil
import sys
import time
from collections import defaultdict
from pathlib import Path

import torch
from safetensors import safe_open
from safetensors.torch import save_file

BASE_REPO = "PerceptronAI/Isaac-0.5-SO100_101"
BASE_REVISION = "4626bb822c5803dbb35d10de9ed37a0881dcbb5b"
BASE_SUBFOLDER = "recorded_policy/hf_model"
EXPERT_PREFIX = "model.action_expert."
INDEX = "model.safetensors.index.json"


def weight_map(hf_dir: Path) -> dict[str, str]:
    return json.loads((hf_dir / INDEX).read_text())["weight_map"]


def is_shard(p: Path) -> bool:
    return p.name.startswith("model-") and p.name.endswith(".safetensors")


class Shards:
    """Lazy tensor access to a sharded safetensors folder."""

    def __init__(self, hf_dir: Path):
        self.dir, self.map, self.open = hf_dir, weight_map(hf_dir), {}

    def get(self, name: str) -> torch.Tensor:
        f = self.map[name]
        if f not in self.open:
            self.open[f] = safe_open(str(self.dir / f), framework="pt")
        return self.open[f].get_tensor(name)

    def dtype_of(self, name: str) -> str:
        f = self.map[name]
        if f not in self.open:
            self.open[f] = safe_open(str(self.dir / f), framework="pt")
        return str(self.open[f].get_slice(name).get_dtype())


def copy_small(src: Path, dst: Path) -> list[str]:
    """Every file of a pretrained_model folder except the weight shards; returns the relative paths."""
    out = []
    for p in sorted(src.rglob("*")):
        if p.is_dir() or is_shard(p):
            continue
        rel = p.relative_to(src)
        (dst / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dst / rel)
        out.append(str(rel))
    return out


def link_tree(src: Path, dst: Path) -> None:
    for p in sorted(src.rglob("*")):
        if p.is_dir():
            continue
        q = dst / p.relative_to(src)
        q.parent.mkdir(parents=True, exist_ok=True)
        try:
            os.link(p, q)
        except OSError:
            shutil.copy2(p, q)


def cmd_export(a) -> None:
    src, out = Path(a.ckpt), Path(a.out)
    pm, hf = src / "pretrained_model", src / "pretrained_model" / "hf_model"
    if out.exists():
        sys.exit(f"{out} exists")
    sh = Shards(hf)
    trained = [n for n in sh.map if sh.dtype_of(n) == "F32"]
    others = [n for n in sh.map if n not in set(trained)]
    bad = [n for n in trained if not n.startswith(EXPERT_PREFIX)]
    if bad or not trained:
        sys.exit(f"unexpected F32 tensors outside {EXPERT_PREFIX}: {bad[:5]} (is this an expert-only run?)")
    nb = [n for n in others if sh.dtype_of(n) != "BF16"]
    if nb:
        sys.exit(f"frozen tensors that are not BF16: {nb[:5]}")
    small = copy_small(pm, out / "pretrained_model")
    tensors = {n: sh.get(n).contiguous() for n in trained}
    params = sum(t.numel() for t in tensors.values())
    meta = {"format": "pt", "base_repo": BASE_REPO, "base_revision": BASE_REVISION,
            "base_subfolder": BASE_SUBFOLDER, "frozen_dtype": "bfloat16"}
    save_file(tensors, str(out / "expert.safetensors"), metadata=meta)
    if (src / "training_state").is_dir() and not a.no_state:
        link_tree(src / "training_state", out / "training_state")
    info = dict(meta, source=str(src), step=src.name, trained_tensors=len(trained),
                trained_params=params, frozen_tensors=len(others), small_files=small,
                training_state=(out / "training_state").is_dir())
    (out / "EXPORT.json").write_text(json.dumps(info, indent=1) + "\n")
    print(f"{src.name}: {len(trained)} trained tensors ({params:,} params) + {len(small)} small files"
          f"{' + training_state' if info['training_state'] else ''} -> {out}", flush=True)


def expected(name: str, expert: dict, base: Shards) -> torch.Tensor:
    return expert[name] if name in expert else base.get(name).to(torch.bfloat16)


def load_expert(export: Path) -> dict:
    with safe_open(str(export / "expert.safetensors"), framework="pt") as f:
        return {k: f.get_tensor(k) for k in f.keys()}


def cmd_verify(a) -> None:
    """base + export == checkpoint, for every tensor and every small file; one pass over the base for all pairs."""
    base = Shards(Path(a.base) / "hf_model")
    pairs = []
    for spec in a.pairs:
        e, c = spec.split("=", 1)
        e, c = Path(e), Path(c)
        pairs.append((e, Shards(c / "pretrained_model" / "hf_model"), load_expert(e), c))
    bad = 0
    for e, ck, ex, c in pairs:
        if set(ck.map) != set(base.map):
            print(f"FAIL {c}: tensor names differ from the base"); bad += 1
        for rel in json.loads((e / "EXPORT.json").read_text())["small_files"]:
            if not filecmp.cmp(e / "pretrained_model" / rel, c / "pretrained_model" / rel, shallow=False):
                print(f"FAIL {c}: small file differs: {rel}"); bad += 1
    by_file = defaultdict(list)
    for n, f in base.map.items():
        by_file[f].append(n)
    t0, done = time.time(), 0
    for f in sorted(by_file):
        for n in by_file[f]:
            b16 = None if all(n in ex for _, _, ex, _ in pairs) else base.get(n).to(torch.bfloat16)
            for e, ck, ex, c in pairs:
                want = ex[n] if n in ex else b16
                got = ck.get(n)
                if got.dtype != want.dtype or got.shape != want.shape or not torch.equal(got, want):
                    print(f"FAIL {c.name}: {n} differs ({got.dtype} vs {want.dtype})"); bad += 1
            done += 1
        base.open.pop(f, None)
        print(f"  {f}: ok so far ({done}/{len(base.map)} tensors, {time.time() - t0:.0f} s)", flush=True)
    for e, ck, ex, c in pairs:
        print(f"{'FAIL' if bad else 'OK  '} {e} == base + export for {c}")
    if bad:
        sys.exit(f"{bad} mismatches")
    print(f"VERIFIED: {len(pairs)} checkpoint(s), {len(base.map)} tensors each, bit-identical")


def cmd_rebuild(a) -> None:
    exp, out = Path(a.export), Path(a.out)
    if (out / "pretrained_model").exists():
        sys.exit(f"{out}/pretrained_model exists")
    base = Shards(Path(a.base) / "hf_model")
    expert = load_expert(exp)
    copy_small(exp / "pretrained_model", out / "pretrained_model")
    hf = out / "pretrained_model" / "hf_model"
    files = defaultdict(list)
    for n, f in weight_map(hf).items():          # the original shard layout, kept in the exported index
        files[f].append(n)
    for i, f in enumerate(sorted(files), 1):
        save_file({n: expected(n, expert, base).contiguous() for n in files[f]}, str(hf / f),
                  metadata={"format": "pt"})
        print(f"  [{i}/{len(files)}] {f}", flush=True)
    if (exp / "training_state").is_dir() and not (out / "training_state").exists():
        link_tree(exp / "training_state", out / "training_state")
    print(f"rebuilt {out}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("export"); p.add_argument("ckpt"); p.add_argument("out")
    p.add_argument("--no-state", action="store_true", help="leave training_state out")
    p = sub.add_parser("verify"); p.add_argument("--base", required=True); p.add_argument("pairs", nargs="+")
    p = sub.add_parser("rebuild"); p.add_argument("export"); p.add_argument("--base", required=True)
    p.add_argument("--out", required=True)
    a = ap.parse_args()
    os.chdir(Path(os.environ.get("LAB_DATA", Path.home() / "lerobot")).expanduser())  # relative paths are in the data folder
    {"export": cmd_export, "verify": cmd_verify, "rebuild": cmd_rebuild}[a.cmd](a)
    sys.stdout.flush()
    os._exit(0)   # torch + pyarrow can abort at interpreter exit (memory torch-pyarrow-exit-abort)


if __name__ == "__main__":
    main()
