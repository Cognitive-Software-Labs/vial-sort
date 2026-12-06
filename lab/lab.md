# The lab code

`lab/` holds the project's own code: the code that records demonstrations, trains the models, runs them on the arm and scores the rollouts. The website is the rest of this repository.

The code comes from `Cognitive-Software-Labs/lerebot`, branch `workstation-state-2026-12-04`, commit `7f75b99a`; that repository is private since 2026-12-06. It is reorganised by what it does, as Sari Abdan decided on 2026-12-05 ([code migration](../docs/topics/code-migration/code-migration.md#step-3-decisions-for-the-person)). Since 2026-12-06 all of it is here. What stays in the workstation's `~/lerobot` is the data, the media, some working notes of November, and the Isaac Sim server the Quest's simulator mode talks to.

## Set up

On Linux, x86-64, with an NVIDIA GPU:

```sh
cd lab
uv sync
```

This builds `lab/.venv` from `pyproject.toml` and `uv.lock`:

- Python 3.12;
- LeRobot from the fork `lerebot` at `7f75b99a`;
- every other package at the version the workstation's `~/lerobot/.venv` had on 2026-12-05, torch and torchvision as CUDA 12.8 builds.

On 2026-12-05 the new environment held exactly those packages and versions: only LeRobot's source line differs.

`lerebot` is private, so `uv sync` needs a GitHub login with access to it; without one it stops at LeRobot.

The arm's 3D model, which the 3D viewer draws and the Quest teleoperation needs, is fetched once, into `lab/arm_lab/SO101/` (kept out of Git):

```sh
bash lab/arm_lab/fetch_so101.sh
```

It is the public model of `TheRobotStudio/SO-ARM100` at a fixed commit; the script checks its files against the workstation's copy.

The Isaac 0.5 code runs in a second environment: Perceptron's LeRobot, installed in `~/isaac/lerobot` from `https://github.com/perceptron-ai-inc/lerobot` at commit `7c129e7c` (2026-11-19).

## The data folder

Datasets, recordings, checkpoints and logs are not in this repository. They stay in the workstation's `~/lerobot`, under `data/` and `outputs/`, and on Hugging Face.

- `LAB_DATA` names that folder; it defaults to `~/lerobot`.
- A script treats the relative paths it is given, such as `data/…` or `outputs/…`, as inside that folder, as when it ran from `~/lerobot`.
- The website's scripts call the same folder `LEROBOT`.

Run the scripts from the repository root, for example:

```sh
lab/.venv/bin/python lab/evaluation/assess_rollouts.py --day 20261109 --json
bash lab/rig/teleop_ws.sh                     # the leader arm drives the follower
bash lab/rollout/rollout.sh                   # pick a model and a checkpoint, then run it on the arm
bash lab/training/train_menu.sh               # pick a model, a dataset and a recipe, then train
RUN_DIR=outputs/isaac_expert_ws212_5cam_b12_26000 bash lab/rollout/isaac.sh 26000
```

The launchers in `rig/`, `rollout/` and `training/` take their code from `lab/` and work in the data folder, so a `RUN_DIR` under `outputs/`, the recordings and the checkpoints stay where they were. A training that runs as a systemd unit gets `LAB_DATA` passed on.

## What is where

| Folder | What it does |
|---|---|
| `evaluation/` | Scores recorded rollouts from the arm's motion (`assess_rollouts.py`), reads the move out of a command (`vial_prompts.py`), tests π0.5 checkpoints offline (`probes/`), and Isaac 0.5 checkpoints on the 8 demonstrations set aside (`isaac/offline_check.py`, run with the Isaac environment) |
| `recording/` | Recording demonstrations (`record_ws.sh`, `record_sort_ws.sh` and `record_contrast.sh`, which walk a sheet); the sheets (`sheets/`) and their generators (`gen_sort_sheet_ws.py`, `gen_sort_sheet_contrast.py`); the reference frames for the bin (`bin_frames.py`); the commands: reading a sheet into a dataset's commands (`relabel_positions.py`), one sentence per move (`relabel_prompts.py`), paraphrases (`paraphrase_tasks.py`); fixing datasets (`drop_episodes.py`, `trim_idle.py`, `rebuild_episode_index.py`, `repair_parquet_footer.py`); building the 220 (`build_ws220.sh`) |
| `history/` | The first campaign on the Jetson Thor rig, as it was ([its guide](history/history.md)): scripts, working notes, Robometer and Isaac Sim, with the results the website still reads (`robometer/robometer_runs.csv`, `thor/eval_runs_v5.csv`); and the first FLUX 3 Action scripts (`flux_five/`) |
| `config/` | Which camera is which (`cameras.json`), and the arms' calibration (`calibration/`) |
| `rig/` | Teleoperation (`teleop_ws.sh`); finding the arms and cameras (`ws_devices.sh`, `ws_cams.py`, `ws_scan.sh`); driving the arm to its start pose (`home_arm.py`); putting a camera back where it was (`cam_align.py`, `cam_realign_web.py`); the picture FLUX 3 Action gets from the cameras (`flux_view.py`) |
| `rollout/` | Running a model on the arm: the menu (`rollout.sh`), one launcher per model family (`pi05.sh`, `flux.sh`, `isaac.sh`), the session log (`rollout_logged.py`) and the Isaac 0.5 server (`isaac/`) |
| `publishing/` | Uploading a recorded session to Hugging Face (`upload_session.py`), which the launchers do after `/stop`; datasets (`push_hf.sh`); backing up model checkpoints with their cards (`backup_model_hf.py`, `backup_models_3dec.sh`); publishing Isaac 0.5 Expert's trained part (`hf_publish_expert.py`) |
| `quest/` | Teleoperation and recording with a Meta Quest headset instead of the leader arm, in the browser of the headset, and a simulator mode ([its guide](quest/quest.md)) |
| `arm_lab/` | The 3D arm viewer in the browser: the arm's live pose and a dataset's episodes on the 3D model |
| `training/` | The training menu (`train_menu.sh`); one folder per model family: π0.5 (`pi05/`: `train.sh`, the no-operator swap, progress, stopping at a step), FLUX 3 Action (`flux/`: `train.sh`, the normalisation of the base, the camera ablation and resume), Isaac 0.5 (`isaac/`: the fine-tune, its launcher, the dataset and camera-package conversions, exporting the trained expert); pinning a dataset's percentiles (`pin_quantiles.py`); the cluster jobs (`cluster/`) |

The Quest runs as a Python package from `lab/`: `PYTHONPATH=lab lab/.venv/bin/python -m quest.teleoperate`, or its launchers `quest/run_teleop.sh` and `run_record.sh`. Over Wi-Fi it makes a self-signed certificate on its first run, in `lab/quest/certs/`, which `.gitignore` keeps out; over USB it needs none.

Left in `~/lerobot`: the working notes of November that the Lab notes cite with their SHA-256 (`ee/ROLLOUT_*.md`, `ee/PLAN_CONTRAST.md`, `ee/PLAN_ISAAC.md`, `ee/MODELS_SEP_OCT_2026.md`) and the cluster notes, which hold access details; the media; and the Isaac Sim server, `isaac/sim_server.py`, which the Quest's simulator mode talks to and which cannot run from `lab/history/`.

## Training on the cluster

The jobs in `training/cluster/` run on the university cluster's A100s. On the cluster, clone this repository to `~/vial-sort`, run `uv sync` in `lab/`, and keep the data in `~/lerobot`. Submit from the data folder:

```sh
cd ~/lerobot && sbatch ~/vial-sort/lab/training/cluster/slurm_train_b.sbatch
```

A job finds the code through `LAB`, which defaults to `~/vial-sort/lab` and passes on to the job it chains to. The jobs name no host. `progress_cluster.sh` runs on the workstation and reads the cluster's ssh host and GPU node from `training/cluster/cluster.env`, a local file that `.gitignore` keeps out of the repository; `cluster.env.example` shows what goes in it.

## Known problems

- `training/pi05/train.sh` stops without a message when `NOOP=0`: `set -e` ends it at the line that names the run, because the test for `NOOP=1` there fails. The training menu sets `NOOP=0` for a dataset that has no untrimmed copy. The original had the same problem; found on 2026-12-06 and not fixed.

## Old path, new path

| In `lerebot` and `~/lerobot` | Here |
|---|---|
| `tools/assess_rollouts.py` | `lab/evaluation/assess_rollouts.py` |
| `tools/vial_prompts.py` | `lab/evaluation/vial_prompts.py` |
| `tools/pi05/probe_go.py`, `probe_digits.py`, `probe_shortcut.py` | `lab/evaluation/probes/` |
| `ee/relabel_positions.py` | `lab/recording/relabel_positions.py` |
| `ee/SORT_SHEET_WS.txt`, `ee/SORT_SHEET_v5.md` | `lab/recording/sheets/` |
| `ee/robometer_runs.csv` | `lab/history/robometer/robometer_runs.csv` |
| `ee/eval_runs_v5.csv` | `lab/history/thor/eval_runs_v5.csv` |
| `ee/cams.json` | `lab/config/cameras.json` |
| `calibration/`, its four `.json` files | `lab/config/calibration/` |
| `ee/teleop_ws.sh`, `ee/ws_devices.sh`, `ee/ws_cams.py`, `ee/ws_scan.sh` | `lab/rig/` |
| `tools/home_arm.py`, `tools/cam_align.py`, `ee/cam_realign_web.py` and `.html` | `lab/rig/` |
| `rollout.sh`, `tools/rollout_menu.py`, `tools/rollout_logged.py` | `lab/rollout/` |
| `tools/pi05/rollout.sh`, `tools/flux/rollout.sh`, `tools/isaac/rollout.sh` | `lab/rollout/pi05.sh`, `flux.sh`, `isaac.sh` |
| `tools/isaac/isaac_server.py`, `isaac_unlock.py`, `rollout_isaac.py` and `isaac_remote/` | `lab/rollout/isaac/` |
| `tools/upload_session.py` | `lab/publishing/upload_session.py` |
| `tools/pi05/train.sh`, `train_noop.py`, `noop_start.py`, `progress.sh`, `stop_at.sh` | `lab/training/pi05/` |
| `tools/flux/train.sh`, `train_ws100_cam.sh`, `resume_ws100.sh`, `prepare_base.py` | `lab/training/flux/` |
| `tools/isaac/finetune.py`, `train_expert_ws.sh`, `make_isaac_dataset.py`, `make_cam_package.py`, `expert_export.py`, `noop_isaac.py` | `lab/training/isaac/` |
| `tools/isaac/offline_check.py` | `lab/evaluation/isaac/offline_check.py` |
| `tools/train_menu.py`, `tools/train_menu.sh`, `tools/pin_quantiles.py` | `lab/training/` |
| `tools/flux_view.py` | `lab/rig/flux_view.py` |
| `ee/record_ws.sh`, `record_sort_ws.sh`, `record_contrast.sh`, `gen_sort_sheet_ws.py`, `gen_sort_sheet_contrast.py`, `bin_frames.py`, `paraphrase_tasks.py` | `lab/recording/` |
| `tools/relabel_prompts.py`, `drop_episodes.py`, `trim_idle.py`, `rebuild_episode_index.py`, `repair_parquet_footer.py`, `build_ws220.py`, `build_ws220.sh` | `lab/recording/` |
| `ee/SORT_SHEET_WS_CONTRAST.txt`, `ee/RECORDING_LOG_CONTRAST.csv`, `ee/EPISODE_SOURCES_ws220.csv` (on the workstation only) | `lab/recording/sheets/` |
| `tools/backup_model_hf.py`, `backup_models_3dec.sh`, `push_hf.sh`, `tools/isaac/hf_publish_expert.py` | `lab/publishing/` |
| `meta_quest/`, its `README.md` as `quest.md`, without `certs/` | `lab/quest/` |
| `tools/arm_lab/` | `lab/arm_lab/` |
| `SO101/` (not on the branch) | fetched by `lab/arm_lab/fetch_so101.sh` |
| the first campaign's `ee/` scripts; its notes and tables; `docs/sections/` and the report's other write-ups; `ee/robometer_*.py`; `isaac/` without its media | `lab/history/thor/`, `notes/`, `notes/docs/`, `robometer/`, `isaac_sim/` ([the history guide](history/history.md)) |
| `ee/train_flux.sh`, `ee/rollout_flux.sh` | `lab/history/flux_five/` |
| `tools/pi05/slurm_train_a.sbatch`, `slurm_train_b.sbatch`, `slurm_train_2cam.sbatch`, `slurm_probes.sbatch`, `progress_cluster.sh`; `tools/isaac/slurm_isaac_expert.sbatch`, `slurm_isaac_smoke.sbatch` (on the workstation only, not on the branch) | `lab/training/cluster/` |

Each file is the same as its source except for paths: to other files of `lab/`, to the environment, and to the data folder. A tool that takes paths such as `data/…` moves into the data folder after reading its arguments. The exceptions:

- Four Isaac files, `isaac_server.py` and three in `isaac_remote/`, come from the workstation's copy, not the branch. They hold the changes of 2026-12-04 for five cameras, made after the push, and match the SHA-256 the [five-camera Lab note](../docs/experiments/2026-12-04-isaac-5cam-arm-test/isaac-5cam-arm-test.md) recorded.
- `ws_cams.py` and `cam_realign_web.py` gained `import os`, which their path to the data folder needs.
- The cluster jobs no longer name the cluster's hosts: their comments say "the login node" and "the GPU node", and `progress_cluster.sh` reads both names from `cluster.env`. They find the code through `LAB` and check for it where they checked for the old repository.
- `finetune.py` and `offline_check.py` import the GPU unlock `isaac_unlock.py` from `lab/rollout/isaac/`, where the Isaac 0.5 server has it, instead of from their own folder.
- The systemd units that `train_menu.py`, `train_expert_ws.sh` and `train_ws100_cam.sh` start get `LAB_DATA`, so a training started for another data folder works in that folder.
- `offline_check.py` comes from the workstation, as on 2026-12-04, not from the branch; it matches the SHA-256 the five-camera Lab note recorded.
- The Quest's package is `quest`, after its folder, not `meta_quest`; its launchers set `PYTHONPATH`, and its commands use `lab/.venv/bin/python` instead of `uv run`. Its simulator commands point at `~/lerobot/isaac/sim_server.py`. Its message for a missing 3D model says to run `fetch_so101.sh`.
- Scripts that read a sheet, `relabel_positions.py`, `relabel_prompts.py`, `bin_frames.py` and `probe_shortcut.py`, take a relative `--sheet` from where they are run, because the sheets are in `lab/`; other relative paths are in the data folder. The sheet generators write the sheets' new paths into the commands they print.
- New imports where a path line needs them (`import os`, `from pathlib import Path`). `paraphrase_tasks.py` no longer puts the old checkout's `src/` on the import path.
- In `lab/history/`, nothing changed but two names, `isaac_sim/isaac_sim.md` and `notes/docs/imgs/imgs.md` for the two `README.md`, and paths in 10 files: a path in the workstation's checkout is written relative to it, without the folder it sits in. In 33 files the machines' local network addresses are written `<thor>` and `<workstation>`, and a login name before them `<user>`. In `thor/annotate_scene_v5.py` a scratch file in an AI agent's session folder is written `/tmp/_frame.png`. One working note on connecting the Thor to the workstation stays in `~/lerobot`.
- `server.py` of the 3D viewer writes its login hint as `<user>@<workstation>`, without the workstation's address.
- Every copy keeps its source's modification time, so `train.sh` does not take the moved `trim_idle.py` for a changed trimming rule.
