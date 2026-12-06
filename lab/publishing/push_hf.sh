#!/usr/bin/env bash
# ============================================================================
#  Upload a local dataset to Hugging Face -- PRIVATE unless PUBLIC=1 -- then
#  check the hub copy file by file (sha256). Only after "SAFE TO DELETE" may
#  the local copy go, and you run the rm yourself.
#
#      bash lab/publishing/push_hf.sh data/vial-sort-ws-contrast-depth
#      bash lab/publishing/push_hf.sh data/vial-sort-ws100 sari-abdan/vial-sort-slots-100  # other repo name
#      CHECK=1 bash lab/publishing/push_hf.sh data/vial-sort-ws220_canon    # only compare, upload nothing
#      PUBLIC=1 bash lab/publishing/push_hf.sh data/...                     # a public repo
#
#  Repo = sari-abdan/<folder name> unless given. Already on the hub and identical
#  -> nothing is sent. Interrupted (Ctrl-C, network)? Run the same command again:
#  it continues where it stopped (upload_large_folder).
#
#  Get it back later, by repo id (downloads into ~/.cache/huggingface/lerobot/...):
#      LeRobotDataset("sari-abdan/<name>")
#  or as a folder under data/ again:
#      hf download sari-abdan/<name> --repo-type dataset --local-dir data/<name>
#  (Private repos need the login this machine already has: hf auth whoami)
# ============================================================================
set -euo pipefail
LAB="$(cd "$(dirname "$0")/.." && pwd)"     # lab/: the code
cd "${LAB_DATA:-$HOME/lerobot}"             # the data folder: data/ and outputs/ resolve here, as before
ROOT="${1:?usage: bash lab/publishing/push_hf.sh data/<dataset> [sari-abdan/<repo name>]}"
ROOT="${ROOT%/}"
REPO="${2:-sari-abdan/$(basename "$ROOT")}"
[ -f "$ROOT/meta/info.json" ] || { echo "no dataset at $ROOT"; exit 1; }
if pgrep -f lerobot-record >/dev/null; then
  echo "lerobot-record is running -- upload after the recording (it reads every file and uses the network)"; exit 1
fi
exec "$LAB"/.venv/bin/python - "$ROOT" "$REPO" "${CHECK:-0}" "${PUBLIC:-0}" <<'PYEOF'
import hashlib, json, os, sys
from pathlib import Path

from huggingface_hub import HfApi
from huggingface_hub.utils import RepositoryNotFoundError

root, repo, check_only, public = Path(sys.argv[1]), sys.argv[2], sys.argv[3] == "1", sys.argv[4] == "1"
api = HfApi()
SKIP_LOCAL = (".cache/", "images/")          # upload_large_folder's resume cache; raw frames are never pushed
SKIP_HUB = (".gitattributes", "README.md")   # the hub adds these


def finish(code):
    sys.stdout.flush(); sys.stderr.flush(); os._exit(code)


def local_files():
    return {str(p.relative_to(root)): p for p in sorted(root.rglob("*"))
            if p.is_file() and not str(p.relative_to(root)).startswith(SKIP_LOCAL)}


def hub_files():
    try:
        sib = api.dataset_info(repo, files_metadata=True).siblings
    except RepositoryNotFoundError:
        return None
    return {s.rfilename: s for s in sib if s.rfilename not in SKIP_HUB}


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""):
            h.update(b)
    return h.hexdigest()


def git_blob(p):
    data = p.read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def compare(hub):
    """[] when the hub has every local file with the same content (and nothing extra)."""
    loc = local_files()
    bad = [f"only local: {f}" for f in loc if f not in hub] + [f"only on the hub: {f}" for f in hub if f not in loc]
    for f in sorted(set(loc) & set(hub)):
        s, p = hub[f], loc[f]
        if s.size != p.stat().st_size:
            bad.append(f"size differs: {f}")
        elif s.lfs is not None and s.lfs.sha256 != sha256(p):
            bad.append(f"content differs: {f}")
        elif s.lfs is None and s.blob_id != git_blob(p):
            bad.append(f"content differs: {f}")
    return bad


info = json.loads((root / "meta/info.json").read_text())
gb = sum(p.stat().st_size for p in local_files().values()) / 1e9
cams = [k.split(".")[-1] for k, v in info["features"].items() if v.get("dtype") == "video"]
print(f"{root}: {info['total_episodes']} episodes, {info['total_frames']} frames, {gb:.1f} GB, videos: {', '.join(cams)}")
hub = hub_files()
if hub is not None:
    bad = compare(hub)
    if not bad:
        vis = "private" if api.dataset_info(repo).private else "public"
        print(f"already on the hub, identical: {repo} ({vis})")
        print(f"\nSAFE TO DELETE the local copy if you want the space:  rm -rf {root}")
        finish(0)
    print(f"{repo} exists but differs ({len(bad)}): " + "; ".join(bad[:5]))
if check_only:
    print("CHECK=1: nothing uploaded" + ("" if hub is not None else f" ({repo} does not exist)"))
    finish(1)

from lerobot.datasets.lerobot_dataset import LeRobotDataset  # noqa: E402

print(f"\nuploading -> {repo}  ({'PUBLIC' if public else 'private'}); Ctrl-C is safe, rerun to continue")
ds = LeRobotDataset(repo, root=root)
ds.push_to_hub(private=not public, upload_large_folder=True)
hub = hub_files()
bad = compare(hub) if hub is not None else ["repo missing after the upload"]
tags = [t.name for t in api.list_repo_refs(repo, repo_type="dataset").tags]
if bad:
    print(f"\n!! hub copy does NOT match ({len(bad)}): " + "; ".join(bad[:8]) + "\n   KEEP the local copy, run again.")
    finish(1)
print(f"\nhub copy verified: every file, same sha256 ({len(hub)} files, tags {tags})")
print(f"  https://huggingface.co/datasets/{repo}")
print(f"\nSAFE TO DELETE the local copy if you want the space:  rm -rf {root}")
finish(0)
PYEOF
