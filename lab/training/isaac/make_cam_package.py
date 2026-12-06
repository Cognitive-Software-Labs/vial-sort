"""Make a copy of an Isaac 0.5 package that takes more cameras (e.g. all 5 of the vial-sort rig).

    ~/isaac/lerobot/.venv/bin/python lab/training/isaac/make_cam_package.py \
        ~/isaac/ckpt/Isaac-0.5-SO100_101/recorded_policy ~/isaac/ckpt/Isaac-0.5-SO100_101_5cam/recorded_policy \
        top side left_top left_bottom right

WHY. The released SO-100/101 package is built for two cameras (camera_order top, side), and the package
checks that its config, render metadata, deployment adapter and preprocessor all agree on that list.
The model itself takes any number of images (each camera is one more image in the prompt, labelled with
its name), so a fine-tune can use all 5 cameras once the package lists them.

HOW. The copy hard-links every file (the 134 GB of weights take no extra disk), then REPLACES -- never
edits in place, which would change the original through the shared inode -- the 4 files that name the
cameras: config.json (camera_order + input_features), native_render_metadata.json, the deployment
adapter and policy_preprocessor.json (camera_order / camera_views / image_keys). Then the package's
own code rewrites its checksum manifest and the config's digests, exactly as a saved fine-tune does.
The weights are untouched; the new cameras are just more images for the frozen backbone to read.
"""
import argparse
import json
import os
import subprocess
from pathlib import Path

from lerobot.policies.perceptron_isaac.checkpoint_integrity import file_sha256
from lerobot.policies.perceptron_isaac.trained_package import (
    CANONICAL_INNER_MODEL_STORAGE,
    MK1_CANONICAL_TRAINED_PACKAGE_MANIFEST_SCHEMA,
    MK1_TRAINED_PACKAGE_MANIFEST_DIGEST_FIELD,
    MK1_TRAINED_PACKAGE_MANIFEST_FILENAME,
    write_trained_package_manifest,
)


def replace_json(path: Path, obj) -> None:
    tmp = path.with_suffix(path.suffix + ".new")
    tmp.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)        # new inode: the hard-linked original keeps its content


def swap_lists(obj, old: list[str], cams: list[str]):
    """Every camera_order / camera_views equal to the old list, and image_keys, become the new list."""
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if k in ("camera_order", "camera_views") and v == old:
                out[k] = list(cams)
            elif k == "image_keys" and v == [f"observation.images.{c}" for c in old]:
                out[k] = [f"observation.images.{c}" for c in cams]
            else:
                out[k] = swap_lists(v, old, cams)
        return out
    if isinstance(obj, list):
        return [swap_lists(v, old, cams) for v in obj]
    return obj


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("cams", nargs="+", help="new camera_order; must start with the package's own cameras")
    a = ap.parse_args()
    src, dst = Path(a.src).expanduser().resolve(), Path(a.dst).expanduser()
    if dst.exists():
        raise SystemExit(f"{dst} exists")
    cfg = json.loads((src / "config.json").read_text())
    old = list(cfg["camera_order"])
    if a.cams[: len(old)] != old:
        raise SystemExit(f"new cameras {a.cams} must start with the package's own {old}")

    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["cp", "-al", str(src), str(dst)], check=True)
    dst = dst.resolve()

    for name in ("native_render_metadata.json", "isaac_deployment_adapter.json", "policy_preprocessor.json"):
        replace_json(dst / name, swap_lists(json.loads((dst / name).read_text()), old, a.cams))

    shape = next(v["shape"] for k, v in cfg["input_features"].items() if v["type"] == "VISUAL")
    for c in a.cams[len(old):]:
        cfg["input_features"][f"observation.images.{c}"] = {"type": "VISUAL", "shape": shape}
    cfg = swap_lists(cfg, old, a.cams)
    cfg["deployment_adapter_sha256"] = file_sha256(dst / "isaac_deployment_adapter.json")
    cfg[MK1_TRAINED_PACKAGE_MANIFEST_DIGEST_FIELD] = None
    replace_json(dst / "config.json", cfg)

    manifest = json.loads((src / MK1_TRAINED_PACKAGE_MANIFEST_FILENAME).read_text())
    if manifest["schema"] != MK1_CANONICAL_TRAINED_PACKAGE_MANIFEST_SCHEMA:
        raise SystemExit(f"unexpected manifest schema {manifest['schema']}")
    os.unlink(dst / MK1_TRAINED_PACKAGE_MANIFEST_FILENAME)  # drop the hard link before it is rewritten
    print("hashing the package (134 GB of weights, a few minutes) ...", flush=True)
    digest = write_trained_package_manifest(
        dst,
        label="MK1 canonical trained package",
        manifest_filename=MK1_TRAINED_PACKAGE_MANIFEST_FILENAME,
        manifest_schema=MK1_CANONICAL_TRAINED_PACKAGE_MANIFEST_SCHEMA,
        digest_field=MK1_TRAINED_PACKAGE_MANIFEST_DIGEST_FIELD,
        identity={
            "artifact_kind": cfg["artifact_kind"],
            "mk1_source_model_import_sha256": cfg["mk1_source_model_import_sha256"],
        },
        metadata={"model_storage": CANONICAL_INNER_MODEL_STORAGE, "metadata": manifest["metadata"]},
        delegated_directory=None,
    )
    cfg[MK1_TRAINED_PACKAGE_MANIFEST_DIGEST_FIELD] = digest
    replace_json(dst / "config.json", cfg)

    new = json.loads((dst / MK1_TRAINED_PACKAGE_MANIFEST_FILENAME).read_text())["files_sha256"]
    changed = sorted(k for k in new if manifest["files_sha256"].get(k) != new[k])
    print(f"wrote {dst}: camera_order {a.cams}; files changed vs the original: {changed}")


if __name__ == "__main__":
    main()
