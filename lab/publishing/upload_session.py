#!/usr/bin/env python3
"""Put one recorded rollout session on Hugging Face, public, with a card that links the checkpoint's other sessions.

    lab/.venv/bin/python lab/publishing/upload_session.py outputs/pi05_rollouts/016000_20261124_171208
    lab/.venv/bin/python lab/publishing/upload_session.py outputs/pi05_rollouts/<session> --dry-run   # print the card, upload nothing

lab/rollout/pi05.sh runs this by itself right after a session ends (--no-upload skips it), when the arm is home and
the recording is closed. Nothing uploads during a session any more: on 24 Nov a background upload made the arm hold
position for minutes. Re-running is safe: only changed files go up.

The repo is sari-abdan/rollout_<pi05|flux>_<session folder>, the name scripts/upload_hf.py (in the vial-sort site repo)
gives the sessions it publishes, so that script sees these as already public. Steps, as in that script's publish():
  - refuse a recording that was not closed (a parquet file without its footer, or tmp* folders of an unsaved take):
    tools/repair_parquet_footer.py and tools/rebuild_episode_index.py fix those,
  - create the repo public, upload the folder (the repo mirrors data/, meta/ and videos/; stale files there go),
  - write the card (README.md), move the version tag LeRobot loads datasets by (codebase_version, e.g. v3.0) to it,
  - check every local file is on the Hub with the same size.
The card lists every session of the same checkpoint that is on the Hub (from the session logs in
outputs/<policy>_rollouts/_sessions/), so a model's sessions link each other. When a new one goes up, the cards this
script wrote for the others are re-rendered to include it; cards written by other tools are left alone.
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

import pyarrow.parquet as pq
import yaml
from huggingface_hub import HfApi, hf_hub_download

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "evaluation"))
from vial_prompts import code, parse_move  # noqa: E402

USER = "sari-abdan"
SITE = Path(os.environ.get("VIAL_SORT_SITE", Path.home() / "vial-sort"))  # for the model names in models.yaml
SITE_RESULTS = "https://sariabdan.github.io/vial-sort/results/"
MARKER = "<!-- upload_session.py: this card is re-rendered when another session of the same checkpoint is uploaded -->"
STAMP = re.compile(r"_(\d{8})_(\d{6})$")


def policy_of(folder):
    return folder.parent.name.split("_rollouts")[0]  # outputs/pi05_rollouts/<name> -> pi05


def repo_of(folder):
    return f"{USER}/rollout_{policy_of(folder)}_{folder.name}"


def session_log(folder):
    p = folder.parent / "_sessions" / folder.name / "session.json"
    return json.loads(p.read_text()) if p.exists() else {}


def check_closed(folder):
    """Stop unless the recording was closed properly (the way LeRobot leaves it after /stop)."""
    info_p = folder / "meta/info.json"
    if not info_p.exists():
        sys.exit(f"{folder}: no meta/info.json, nothing was recorded")
    info = json.loads(info_p.read_text())
    if not info.get("total_episodes"):
        sys.exit(f"{folder}: 0 takes recorded, nothing to upload")
    left = sorted(p.name for p in folder.glob("tmp*") if p.is_dir())
    if left:
        sys.exit(f"{folder}: leftover {', '.join(left)} (an unsaved take): the session did not close properly")
    for p in sorted(folder.glob("data/*/*.parquet")) + sorted(folder.glob("meta/episodes/*/*.parquet")):
        try:
            pq.read_metadata(p)
        except Exception:
            sys.exit(f"{p}: cannot be read (no footer: the session was killed before it closed its files).\n"
                     f"  Repair it first: tools/repair_parquet_footer.py, then tools/rebuild_episode_index.py")
    eps = sum(pq.read_metadata(p).num_rows for p in folder.glob("meta/episodes/*/*.parquet"))
    rows = sum(pq.read_metadata(p).num_rows for p in folder.glob("data/*/*.parquet"))
    if eps != info["total_episodes"] or rows != info["total_frames"]:
        sys.exit(f"{folder}: info.json says {info['total_episodes']} takes / {info['total_frames']} frames, the files hold "
                 f"{eps} / {rows}: not uploading a recording that does not add up")
    return info


def model_of(checkpoint):
    """(name, hub repo, training data) of the model whose train_config.json sits in this checkpoint, from models.yaml."""
    try:
        models = yaml.safe_load((SITE / "models.yaml").read_text())["models"]
    except (OSError, KeyError, TypeError):
        return None
    ck = checkpoint.split("outputs/")[-1].rstrip("/")
    for m in models:
        if m.get("config") and str(Path(m["config"]).parent) == ck:
            data = (m.get("data") or "").split(",")[0].strip()
            return {"name": m["name"], "hub": m.get("hub"), "data": data if data.startswith("vial-sort") else None}
    return None


def siblings(folder, api):
    """Every session of the same checkpoint with a recording on disk, oldest first, and whether its repo is on the Hub."""
    ck = session_log(folder).get("checkpoint")
    if not ck:
        return [folder]
    out = []
    for log in sorted((folder.parent / "_sessions").glob("*/session.json")):
        rec = folder.parent / log.parent.name
        if json.loads(log.read_text()).get("checkpoint") == ck and (rec / "meta/info.json").exists():
            out.append(rec)
    return sorted(out, key=lambda r: STAMP.search(r.name).groups() if STAMP.search(r.name) else ("", ""))


def day_of(name):
    m = STAMP.search(name)
    return datetime.strptime(m.group(1), "%Y%m%d").strftime("%-d %b %Y") if m else "?"


def card(folder, on_hub):
    info = json.loads((folder / "meta/info.json").read_text())
    log = session_log(folder)
    fps = info["fps"]
    cams = [k.split(".")[-1] for k, v in info["features"].items() if v.get("dtype") == "video"]
    eps = sorted((r for p in sorted(folder.glob("meta/episodes/*/*.parquet"))
                  for r in pq.read_table(p, columns=["episode_index", "tasks", "length"]).to_pylist()),
                 key=lambda r: r["episode_index"])
    model = model_of(log.get("checkpoint", ""))
    step = int(log["step"]) if str(log.get("step", "")).isdigit() else None
    pol = {"pi05": "π0.5", "isaac": "Isaac 0.5"}.get(policy_of(folder), "FLUX 3 Action")
    who = f"{model['name']} ({pol}{f', {step:,} steps' if step else ''})" if model else f"{pol}{f' at {step:,} steps' if step else ''}"

    # The task a take was asked is the one most of its frames carry: a take can end with one frame labelled with the
    # session's default task (seen on 9 and 24 Nov), and the index row lists both in no fixed order.
    data = pq.read_table(sorted(folder.glob("data/*/*.parquet")), columns=["episode_index", "task_index"]).to_pandas()
    text = {int(v): k for k, v in pq.read_table(folder / "meta/tasks.parquet").to_pandas()["task_index"].items()}
    asked = {int(ep): text[int(g.mode().iloc[0])] for ep, g in data.groupby("episode_index")["task_index"]}

    def move(task):
        mv = parse_move(task or "")
        return code(mv).replace(" -> ", " → ") if mv else "unreadable"

    takes = "\n".join(f"| {e['episode_index']} | {move(asked.get(e['episode_index']))} | {e['length'] / fps:.0f} s |" for e in eps)
    sess = []
    for s in on_hub:
        n = json.loads((s / "meta/info.json").read_text())["total_episodes"]
        link = f"**{repo_of(s).split('/')[1]}** (this one)" if s == folder else \
            f"[{repo_of(s).split('/')[1]}](https://huggingface.co/datasets/{repo_of(s)})"
        sess.append(f"| {link} | {day_of(s.name)} | {n} |")
    policy = f"[`{USER}/{model['hub']}`](https://huggingface.co/{USER}/{model['hub']})" if model and model.get("hub") else \
        f"checkpoint `{log.get('checkpoint', '?')}`"
    mode = log.get("inference")
    data = f" The training data is [`{USER}/{model['data']}`](https://huggingface.co/datasets/{USER}/{model['data']})." \
        if model and model.get("data") else ""
    return f"""---
license: apache-2.0
task_categories:
- robotics
tags:
- LeRobot
configs:
- config_name: default
  data_files: data/*/*.parquet
---

{MARKER}

# Rollout: {who}, {day_of(folder.name)}, session {folder.name}

Autonomous rollouts of a vial-sorting policy on an SO-101 arm, recorded by `lerobot-rollout`: **{len(eps)} take{'' if len(eps) == 1 else 's'}**
(one episode each), {len(cams)} cameras (`{", ".join(cams)}`), {fps} frames a second. These are the policy's attempts, not
demonstrations.

- **Policy:** {who}: {policy}.
- **Inference mode:** {mode or "not logged"}{f", {log['n_action_steps']} actions per replan" if mode and log.get("n_action_steps") else ""}.
- **Scores:** the operator's notes at the robot score these takes; the results are on the [project site]({SITE_RESULTS}).

## All sessions of this checkpoint

{"This session complements the others: together they are " + model["name"] + "'s rollouts." if model else "Together they are this checkpoint's rollouts."}

| Session | Date | Takes |
|---|---|---|
{chr(10).join(sess)}

## Takes

| Take | Asked move | Length |
|---|---|---|
{takes}

Moves are source → destination: `R3` is slot 3 of the right rack. Left and right are read from the follower arm (the left
rack is the top rack in the overhead camera). People are visible in some camera views.{data}
"""


def upload(api, folder, dry=False):
    folder = folder.resolve()
    info = check_closed(folder)
    repo = repo_of(folder)
    sibs = siblings(folder, api)
    existing = {d.id for d in api.list_datasets(author=USER, search="rollout_")}
    on_hub = [s for s in sibs if s == folder or repo_of(s) in existing]
    text = card(folder, on_hub)
    if dry:
        print(f"would upload {folder} -> https://huggingface.co/datasets/{repo} (public)\n\n{text}")
        return
    print(f"uploading {folder.name}: {info['total_episodes']} takes -> {repo}", flush=True)
    api.create_repo(repo, repo_type="dataset", private=False, exist_ok=True)
    api.upload_folder(folder_path=str(folder), repo_id=repo, repo_type="dataset", commit_message=f"Session {folder.name}",
                      delete_patterns=["data/*", "meta/*", "videos/*"])
    api.upload_file(path_or_fileobj=text.encode(), path_in_repo="README.md", repo_id=repo, repo_type="dataset",
                    commit_message="Card")
    tag = info.get("codebase_version", "v3.0")
    if any(t.name == tag for t in api.list_repo_refs(repo, repo_type="dataset").tags):
        api.delete_tag(repo, tag=tag, repo_type="dataset")
    api.create_tag(repo, tag=tag, repo_type="dataset")  # LeRobot loads a dataset at this tag
    remote = {f.rfilename: f.size for f in api.dataset_info(repo, files_metadata=True).siblings}
    local = {str(p.relative_to(folder)): p.stat().st_size for p in folder.rglob("*") if p.is_file()}
    wrong = [f for f, size in local.items() if remote.get(f) != size]
    stale = [f for f in remote if f.split("/")[0] in ("data", "meta", "videos") and f not in local]
    if wrong or stale:
        sys.exit(f"{repo}: the Hub does not match the disk: {len(wrong)} files missing or a different size "
                 f"{wrong[:3]}, {len(stale)} stale {stale[:3]}")
    api.update_repo_settings(repo, repo_type="dataset", private=False)
    print(f"public: https://huggingface.co/datasets/{repo}  ({len(local)} files, every one checked; tag {tag})", flush=True)
    # the other sessions of this checkpoint whose card this script wrote gain the new one
    for s in on_hub:
        if s == folder:
            continue
        r = repo_of(s)
        try:
            old = Path(hf_hub_download(r, "README.md", repo_type="dataset", force_download=True)).read_text()
        except Exception:
            continue
        if MARKER not in old:
            continue
        new = card(s, on_hub)
        if new != old:
            api.upload_file(path_or_fileobj=new.encode(), path_in_repo="README.md", repo_id=r, repo_type="dataset",
                            commit_message=f"Card: link {folder.name}")
            print(f"card updated: https://huggingface.co/datasets/{r}", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("session", type=Path, help="the recording folder, e.g. outputs/pi05_rollouts/016000_20261124_171208")
    ap.add_argument("--dry-run", action="store_true", help="check the recording and print the card; upload nothing")
    a = ap.parse_args()
    os.chdir(Path(os.environ.get("LAB_DATA", Path.home() / "lerobot")).expanduser())  # session folders are given inside the data folder, as before
    upload(HfApi(), a.session, dry=a.dry_run)


if __name__ == "__main__":
    main()
