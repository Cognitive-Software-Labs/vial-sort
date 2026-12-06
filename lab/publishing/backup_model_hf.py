#!/usr/bin/env python3
"""Back up a checkpoint's WEIGHTS to Hugging Face (one private model repo per checkpoint) and get it back later.

    PY=lab/.venv/bin/python
    # pi05 / FLUX (any lerobot checkpoint): pretrained_model/ -> repo root, pretrained_model_ema/ -> ema/
    $PY lab/publishing/backup_model_hf.py push outputs/<run>/checkpoints/<step> --repo vial-sort-pi05-<...>-<step> --note "..."
    #   --variant outputs/<run>/checkpoints/004000_q37  a patched copy of the same checkpoint: only its files that
    #                                                   differ go up, under variants/004000_q37/
    #   --dry-run   build the folder and the card, send nothing        --public   public repo (default: private)
    # Isaac expert-only: export + verify with lab/training/isaac/expert_export.py (export --no-state) first, then
    $PY lab/publishing/backup_model_hf.py push <export dir> --repo <...> --isaac-base ~/isaac/ckpt/<package>/recorded_policy

    # get it back where it came from (bash lab/rollout/rollout.sh lists it again); Isaac: prints the rebuild command
    $PY lab/publishing/backup_model_hf.py pull sari-abdan/<repo>  [--out outputs/<run>/checkpoints/<step>]

Left out on purpose: training_state/ (optimizer, scheduler, RNG). A pulled checkpoint runs on the arm and can start
a NEW fine-tune, but its own training can't be resumed.
After the upload every file is compared with the hub copy (size, and sha256 / git hash); only then: VERIFIED.
Staging = hard links under outputs/hf_stage/<repo>/ (no extra space). Interrupted? Run the same command again: the
upload resumes. A repo that exists and is public is never uploaded into unless --public is given.
"""

import argparse
import datetime
import filecmp
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
REPO = Path(os.environ.get("LAB_DATA", Path.home() / "lerobot")).expanduser()  # the data folder, with outputs/
STAGE = REPO / "outputs/hf_stage"
PULL = REPO / "outputs/hf_pull"
USER = "sari-abdan"
META = "BACKUP.json"
OURS = {"README.md", "NOTICE", "LICENSE", "LICENSE.md", META}  # written by this tool at the repo root
SKIP = (".cache/",)  # resume/download metadata of huggingface_hub
ISAAC_BASE = Path.home() / "isaac/ckpt/Isaac-0.5-SO100_101"
FLUX_LICENSE = sorted((Path.home() / ".cache/huggingface/hub/models--black-forest-labs--flux-3-action-so101").glob(
    "snapshots/*/LICENSE.md"))

NOTICE = {
    "pi05": "Gemma is provided under and subject to the Gemma Terms of Use found at https://ai.google.dev/gemma/terms\n\n"
            "This is a modified version of π0.5 (lerobot/pi05_base, itself built on PaliGemma and Gemma), fine-tuned "
            "by Sari Abdan on vial-sorting demonstrations. It is not made or endorsed by Google or Physical "
            "Intelligence.\n",
    "flux3": "This FLUX Model is licensed by Black Forest Labs Inc. under the FLUX Kommunity License. Copyright Black "
             "Forest Labs Inc. IN NO EVENT SHALL BLACK FOREST LABS INC. BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER "
             "LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION "
             "WITH USE OF THIS MODEL.\n\nThis is a modified version of the FLUX Model: a LoRA adapter, fine-tuned by "
             "Sari Abdan, with normalisation files rewritten for the vial-sorting dataset. Black Forest Labs Inc. did "
             "not make or endorse it.\n",
    "perceptron_isaac": 'This repository contains a modified version of "Isaac 0.5 for SO-100 and SO-101" by Perceptron '
                        "AI (PerceptronAI/Isaac-0.5-SO100_101), licensed under the Apache License 2.0 (see LICENSE). "
                        "Changes: the weights of the action expert were fine-tuned by Sari Abdan on vial-sorting "
                        "demonstrations with an SO-101 arm. Perceptron AI did not make or endorse it.\n",
}
CARD_LICENSE = {"pi05": "license: gemma", "perceptron_isaac": "license: apache-2.0",
                "flux3": "license: other\nlicense_name: flux-kommunity-license\nlicense_link: LICENSE.md"}


# ---------------------------------------------------------------------------------------------------- helpers
def files_of(d: Path) -> dict[str, Path]:
    return {str(p.relative_to(d)): p for p in sorted(d.rglob("*"))
            if p.is_file() and not str(p.relative_to(d)).startswith(SKIP)}


def link(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() or dst.is_symlink():
        dst.unlink()
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def same(a: Path, b: Path) -> bool:
    return os.path.samefile(a, b) or (a.stat().st_size == b.stat().st_size and filecmp.cmp(a, b, shallow=False))


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""):
            h.update(b)
    return h.hexdigest()


def git_blob(p: Path) -> str:
    data = p.read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def rel_home(p: Path) -> str:
    p = p.resolve()
    if p.is_relative_to(REPO):
        return str(p.relative_to(REPO))
    return "~/" + str(p.relative_to(Path.home())) if p.is_relative_to(Path.home()) else str(p)


def gb(files) -> float:
    return sum(p.stat().st_size for p in files) / 1e9


def fresh(out: Path) -> None:
    """Empty a staging folder but keep upload_large_folder's resume cache."""
    out.mkdir(parents=True, exist_ok=True)
    for p in out.iterdir():
        if p.name != ".cache":
            shutil.rmtree(p) if p.is_dir() and not p.is_symlink() else p.unlink()


def saved_at(p: Path) -> str:
    return datetime.datetime.fromtimestamp(p.stat().st_mtime).strftime("%Y-%m-%d %H:%M")


# ---------------------------------------------------------------------------------------------------- staging
def stage_lerobot(ck: Path, name: str, variants: list[Path]) -> tuple[Path, dict]:
    pm = ck / "pretrained_model"
    if not (pm / "config.json").is_file():
        sys.exit(f"{pm}/config.json missing: not a lerobot checkpoint")
    cfg = json.loads((pm / "config.json").read_text())
    tc = json.loads((pm / "train_config.json").read_text()) if (pm / "train_config.json").is_file() else {}
    out = STAGE / name
    fresh(out)
    base = files_of(pm)
    renamed = {}
    for rel, p in base.items():
        dst = rel if rel not in OURS else f"orig_{rel}"  # e.g. FLUX's own README.md
        if dst != rel:
            renamed[dst] = rel
        link(p, out / dst)
    ema = ck / "pretrained_model_ema"
    if (ema / "config.json").is_file():
        for rel, p in files_of(ema).items():
            link(p, out / "ema" / rel)
    var = {}
    for v in variants:
        vf = files_of(v / "pretrained_model")
        missing = [r for r in base if r not in vf]
        if missing:
            sys.exit(f"variant {v.name} lacks {missing[:3]}: not a patched copy of {ck.name}")
        diff = [r for r, p in vf.items() if r not in base or not same(p, base[r])]
        for r in diff:
            link(vf[r], out / "variants" / v.name / r)
        var[v.name] = {"source": rel_home(v), "files": diff}
    ds = tc.get("dataset") or {}
    meta = {"kind": "lerobot", "policy": cfg.get("type"), "source": rel_home(ck), "step": ck.name,
            "ema": (out / "ema").is_dir(), "variants": var, "renamed": renamed,
            "job_name": tc.get("job_name"), "steps": tc.get("steps"), "batch_size": tc.get("batch_size"),
            "dataset": ds.get("repo_id"), "dataset_root": ds.get("root"),
            "started_from": (tc.get("policy") or {}).get("pretrained_path") or cfg.get("pretrained_path"),
            "flux_base": cfg.get("pretrained_path") if cfg.get("type") == "flux3" else None,
            "saved": saved_at(pm / "config.json"), "left_out": ["training_state"],
            "made": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "tool": "lab/publishing/backup_model_hf.py"}
    if cfg.get("type") == "flux3" and (LAB / "training/flux/prepare_base.py").is_file():
        link(LAB / "training/flux/prepare_base.py", out / "prepare_base.py")
    return out, meta


def stage_isaac(exp: Path, name: str, pkg: Path) -> tuple[Path, dict]:
    info = json.loads((exp / "EXPORT.json").read_text())
    if not (pkg / "hf_model").is_dir():
        sys.exit(f"--isaac-base {pkg}: no hf_model/ inside (give the package's recorded_policy folder)")
    out = STAGE / name
    fresh(out)
    for rel, p in files_of(exp).items():
        if not rel.startswith("training_state/"):
            link(p, out / rel)
    link(LAB / "training/isaac/expert_export.py", out / "expert_export.py")
    for rel, p in files_of(pkg).items():  # the package's small files (configs, camera list); shards = the base's
        if not (rel.startswith("hf_model/model-") and rel.endswith(".safetensors")):
            link(p, out / "base_package" / rel)
    if pkg.resolve() != (ISAAC_BASE / "recorded_policy").resolve() and (LAB / "training/isaac/make_cam_package.py").is_file():
        link(LAB / "training/isaac/make_cam_package.py", out / "make_cam_package.py")
    ck = Path(info["source"])
    ck = ck if ck.is_absolute() else REPO / ck
    tc_p = ck / "pretrained_model/train_config.json"
    tc = json.loads(tc_p.read_text()) if tc_p.is_file() else {}
    meta = {"kind": "isaac-expert", "policy": "perceptron_isaac", "source": rel_home(ck), "step": info["step"],
            "base_package": rel_home(pkg), "base_repo": info["base_repo"], "base_revision": info["base_revision"],
            "trained_params": info["trained_params"], "job_name": tc.get("job_name"), "steps": tc.get("steps"),
            "batch_size": tc.get("batch_size"), "dataset": (tc.get("dataset") or {}).get("repo_id"),
            "dataset_root": (tc.get("dataset") or {}).get("root"),
            "started_from": (tc.get("policy") or {}).get("pretrained_path"),
            "saved": saved_at(ck / "pretrained_model") if ck.exists() else None, "left_out": ["training_state"],
            "made": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "tool": "lab/publishing/backup_model_hf.py"}
    return out, meta


def card(repo: str, m: dict, note: str) -> str:
    pol = m["policy"]
    yaml = [CARD_LICENSE.get(pol, "license: other"), "library_name: lerobot", "pipeline_tag: robotics"]
    if pol == "flux3":
        yaml.append("base_model: black-forest-labs/flux-3-action-so101")
    elif pol == "perceptron_isaac":
        yaml.append(f"base_model: {m['base_repo']}")
    elif (m.get("started_from") or "").count("/") == 1 and not m["started_from"].startswith(("outputs", "/")):
        yaml.append(f"base_model: {m['started_from']}")
    yaml.append("tags:\n- lerobot\n- robotics\n- so101\n- " + str(pol) + "\n- backup")
    rows = [("Policy", f"`{pol}`"), ("Was on disk at", f"`{m['source']}` (saved {m['saved']})"),
            ("Run", f"`{m['job_name']}`, step {int(m['step']):,} of {m['steps']:,}, batch {m['batch_size']}"
             if m.get("steps") else f"`{m['job_name']}`"),
            ("Data", f"`{m['dataset']}` (local `{m['dataset_root']}`)"),
            ("Started from", f"`{m['started_from']}`")]
    rows = "\n".join(f"| {a} | {b} |" for a, b in rows)
    if m["kind"] == "isaac-expert":
        what = (f"- `expert.safetensors`: the trained action expert ({m['trained_params']:,} parameters, float32). "
                "Every other tensor is the public base cast to bfloat16, unchanged.\n"
                "- `pretrained_model/`: every small file of the checkpoint (configs, processors, statistics, shard index)\n"
                f"- `base_package/`: the small files of the base package it was trained from (`{m['base_package']}`); "
                "its weight shards are the public base's, unchanged\n"
                "- `expert_export.py`: rebuilds the full checkpoint (`torch` + `safetensors`)\n"
                + ("- `make_cam_package.py`: the script that made that package\n" if "5cam" in m["base_package"] else ""))
        back = (f"```bash\nlab/.venv/bin/python lab/publishing/backup_model_hf.py pull {repo}      # downloads, prints the rebuild\n"
                f"# by hand:\nhf download {repo} --local-dir export\n"
                f"~/isaac/lerobot/.venv/bin/python export/expert_export.py rebuild export \\\n"
                f"    --base ~/isaac/ckpt/Isaac-0.5-SO100_101/recorded_policy --out {m['source']}   # writes ~68 GB\n```\n"
                f"The base: `hf download {m['base_repo']} --revision {m['base_revision']}` (143 GB) if "
                "`~/isaac/ckpt/Isaac-0.5-SO100_101` is gone. To train or serve with the same camera set, restore "
                f"`base_package/` as `{m['base_package']}` with hard links to the base's `hf_model/` shards.\n")
    else:
        what = ("- the repo root = the checkpoint's `pretrained_model/` (config, weights, processors with their "
                "normalisation statistics, train_config)\n")
        if m["renamed"]:
            what += "".join(f"- `{a}` = the checkpoint's own `{b}`\n" for a, b in m["renamed"].items())
        if m["ema"]:
            what += "- `ema/` = `pretrained_model_ema/`\n"
        for v, d in m["variants"].items():
            what += (f"- `variants/{v}/` = the files of `{d['source']}` that differ from this checkpoint "
                     f"({', '.join(f'`{f}`' for f in d['files'])}); everything else is identical\n")
        if m.get("flux_base"):
            what += (f"- `prepare_base.py`: the LoRA sits on `{m['flux_base']}`, which this script builds from "
                     "`black-forest-labs/flux-3-action-so101` (not included here)\n")
        back = (f"```bash\nlab/.venv/bin/python lab/publishing/backup_model_hf.py pull {repo}\n```\n"
                f"puts it back at `{m['source']}` (and the variants next to it), so `bash lab/rollout/rollout.sh` lists it again. "
                f"By hand: `hf download {repo} --local-dir <dir>`.\n")
    return (f"---\n" + "\n".join(yaml) + f"\n---\n\n# {repo.split('/')[1]}\n\n"
            f"Weights-only backup of a vial-sorting checkpoint (SO-101 arm). A research checkpoint, not a product.\n\n"
            f"{note.strip()}\n\n| | |\n|---|---|\n{rows}\n\n## What is here\n\n{what}\n"
            f"Not included: `training_state/` (optimizer, scheduler, RNG). It runs and can start a new fine-tune, "
            f"but its training can't be resumed.\n\n## Get it back\n\n{back}")


# ---------------------------------------------------------------------------------------------------- hub
def compare(api, repo: str, local: dict[str, Path]) -> list[str]:
    remote = {s.rfilename: s for s in api.model_info(repo, files_metadata=True).siblings
              if s.rfilename != ".gitattributes"}
    bad = [f"only local: {f}" for f in local if f not in remote] + [f"only on the hub: {f}" for f in remote if f not in local]
    for f in sorted(set(local) & set(remote)):
        r, p = remote[f], local[f]
        if r.size != p.stat().st_size:
            bad.append(f"size differs: {f}")
        elif r.lfs is not None and r.lfs.sha256 != sha256(p):
            bad.append(f"sha256 differs: {f}")
        elif r.lfs is None and r.blob_id != git_blob(p):
            bad.append(f"content differs: {f}")
    return bad


def cmd_push(a) -> None:
    src = Path(a.src).resolve()
    repo = a.repo if "/" in a.repo else f"{USER}/{a.repo}"
    name = repo.split("/")[1]
    if (src / "EXPORT.json").is_file():
        if not a.isaac_base:
            sys.exit("Isaac export: give --isaac-base <package>/recorded_policy")
        out, meta = stage_isaac(src, name, Path(a.isaac_base).expanduser())
    else:
        out, meta = stage_lerobot(src, name, [Path(v).resolve() for v in a.variant])
    pol = meta["policy"]
    (out / META).write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n")
    (out / "README.md").write_text(card(repo, meta, a.note))
    if pol in NOTICE:
        (out / "NOTICE").write_text(NOTICE[pol])
    if pol == "flux3" and FLUX_LICENSE:
        link(FLUX_LICENSE[-1], out / "LICENSE.md")
    if pol == "perceptron_isaac" and (ISAAC_BASE / "LICENSE").is_file():
        link(ISAAC_BASE / "LICENSE", out / "LICENSE")
    local = files_of(out)
    print(f"{rel_home(src)} -> {repo}: {len(local)} files, {gb(local.values()):.2f} GB, staged in {rel_home(out)}",
          flush=True)
    if a.dry_run:
        print("dry run: nothing uploaded")
        return
    from huggingface_hub import HfApi
    from huggingface_hub.utils import RepositoryNotFoundError

    api = HfApi()
    try:
        if not api.model_info(repo).private and not a.public:
            sys.exit(f"{repo} exists and is PUBLIC: not uploading into it (check it on the hub, or pass --public)")
    except RepositoryNotFoundError:
        pass
    api.create_repo(repo, repo_type="model", private=not a.public, exist_ok=True)
    api.upload_large_folder(repo_id=repo, folder_path=str(out), repo_type="model", private=not a.public,
                            print_report=False)
    bad = compare(api, repo, local)
    if bad:
        print(f"!! {repo}: hub copy does NOT match ({len(bad)}): " + "; ".join(bad[:8]) + "\n   run the same command again")
        sys.exit(1)
    vis = "private" if api.model_info(repo).private else "PUBLIC"
    print(f"VERIFIED {repo} ({vis}): all {len(local)} files on the hub, same size and hash  "
          f"https://huggingface.co/{repo}", flush=True)


def cmd_pull(a) -> None:
    repo = a.repo if "/" in a.repo else f"{USER}/{a.repo}"
    tmp = PULL / repo.split("/")[1]
    if a.from_dir:  # test the restore from a staged folder, no download
        for rel, p in files_of(Path(a.from_dir)).items():
            link(p, tmp / rel)
    else:
        from huggingface_hub import snapshot_download

        snapshot_download(repo_id=repo, repo_type="model", local_dir=str(tmp))
    m = json.loads((tmp / META).read_text())
    target = Path(a.out).resolve() if a.out else (REPO / m["source"])
    if m["kind"] == "isaac-expert":
        print(f"downloaded the expert export to {rel_home(tmp)}. Full checkpoint (~68 GB, needs the Isaac base):\n"
              f"  ~/isaac/lerobot/.venv/bin/python lab/training/isaac/expert_export.py rebuild {rel_home(tmp)} \\\n"
              f"      --base ~/isaac/ckpt/Isaac-0.5-SO100_101/recorded_policy --out {rel_home(target)}\n"
              f"trained with the package {m['base_package']}; its small files are in {rel_home(tmp)}/base_package/")
        return
    pm = target / "pretrained_model"
    if pm.exists():
        sys.exit(f"{pm} exists: not overwriting (give --out somewhere else)")
    skip = OURS | {"prepare_base.py", ".gitattributes"}  # .gitattributes: added by the hub
    for rel, p in files_of(tmp).items():
        top = rel.split("/")[0]
        if rel in skip or top in ("ema", "variants"):
            continue
        dst = pm / m["renamed"].get(rel, rel)
        dst.parent.mkdir(parents=True, exist_ok=True)
        p.rename(dst)
    if m["ema"]:
        for rel, p in files_of(tmp / "ema").items():
            (target / "pretrained_model_ema" / rel).parent.mkdir(parents=True, exist_ok=True)
            p.rename(target / "pretrained_model_ema" / rel)
    done = [rel_home(target)]
    for v in m["variants"]:
        vpm = target.parent / v / "pretrained_model"
        if vpm.exists():
            print(f"{vpm} exists: variant {v} left alone")
            continue
        for rel, p in files_of(pm).items():
            link(p, vpm / rel)  # hard links, like the original copies
        for rel, p in files_of(tmp / "variants" / v).items():
            (vpm / rel).unlink(missing_ok=True)  # never write through a hard link into the main checkpoint
            (vpm / rel).parent.mkdir(parents=True, exist_ok=True)
            p.rename(vpm / rel)
        done.append(rel_home(target.parent / v))
    shutil.rmtree(tmp)
    print("restored (weights only, no training_state): " + ", ".join(done))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("push")
    p.add_argument("src", help="outputs/<run>/checkpoints/<step>, or an Isaac expert export folder")
    p.add_argument("--repo", required=True)
    p.add_argument("--note", default="", help="a paragraph for the card: what this model is, how it did")
    p.add_argument("--variant", action="append", default=[], help="patched copy of the same checkpoint")
    p.add_argument("--isaac-base", help="the Isaac package's recorded_policy folder the run started from")
    p.add_argument("--public", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p = sub.add_parser("pull")
    p.add_argument("repo")
    p.add_argument("--out", help="checkpoint folder to restore into (default: where it came from)")
    p.add_argument("--from-dir", help=argparse.SUPPRESS)
    a = ap.parse_args()
    os.chdir(REPO)  # the paths given (outputs/...) are inside the data folder, as before
    cmd_push(a) if a.cmd == "push" else cmd_pull(a)
    sys.stdout.flush()
    os._exit(0)  # skip interpreter teardown (see the torch+pyarrow exit abort in this venv)


if __name__ == "__main__":
    main()
