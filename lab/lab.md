# The lab code

`lab/` holds the project's own code: the code that records demonstrations, trains the models, runs them on the arm and scores the rollouts. The website is the rest of this repository.

The code comes from `Cognitive-Software-Labs/lerebot`, branch `workstation-state-2026-12-04`, commit `7f75b99a`. It is reorganised by what it does, as Sari Abdan decided on 2026-12-05 ([code migration](../docs/topics/code-migration/code-migration.md#step-3-decisions-for-the-person)). The move is under way, one folder at a time. Until a folder is here, its code still runs from the workstation's `~/lerobot`.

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
RUN_DIR=outputs/isaac_expert_ws212_5cam_b12_26000 bash lab/rollout/isaac.sh 26000
```

The launchers in `rig/` and `rollout/` take their code from `lab/` and work in the data folder, so a `RUN_DIR` under `outputs/` and the recordings stay where they were.

## What is where

| Folder | What it does |
|---|---|
| `evaluation/` | Scores recorded rollouts from the arm's motion (`assess_rollouts.py`), reads the move out of a command (`vial_prompts.py`), and tests π0.5 checkpoints offline (`probes/`) |
| `recording/` | The recording sheets (`sheets/`), and reading a sheet into a dataset's commands (`relabel_positions.py`) |
| `history/` | Results of the first campaign that the website still reads: `robometer/robometer_runs.csv` and `thor/eval_runs_v5.csv` |
| `config/` | Which camera is which (`cameras.json`), and the arms' calibration (`calibration/`) |
| `rig/` | Teleoperation (`teleop_ws.sh`); finding the arms and cameras (`ws_devices.sh`, `ws_cams.py`, `ws_scan.sh`); driving the arm to its start pose (`home_arm.py`); putting a camera back where it was (`cam_align.py`, `cam_realign_web.py`) |
| `rollout/` | Running a model on the arm: the menu (`rollout.sh`), one launcher per model family (`pi05.sh`, `flux.sh`, `isaac.sh`), the session log (`rollout_logged.py`) and the Isaac 0.5 server (`isaac/`) |
| `publishing/` | Uploading a recorded session to Hugging Face (`upload_session.py`), which the launchers do after `/stop` |

Still to come, in this order:
1. `training/`;
2. the rest of `recording/`, then `quest/`, the rest of `publishing/`, `arm_lab/` and the rest of `history/`.

The Meta Quest teleoperation, `quest/`, waits for the arm's 3D model `SO101/` (31 MB, not on the `lerebot` branch), which `arm_lab/` needs too.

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

Each file is the same as its source except for paths: to other files of `lab/`, to the environment, and to the data folder. Two exceptions:

- Four Isaac files, `isaac_server.py` and three in `isaac_remote/`, come from the workstation's copy, not the branch. They hold the changes of 2026-12-04 for five cameras, made after the push, and match the SHA-256 the [five-camera Lab note](../docs/experiments/2026-12-04-isaac-5cam-arm-test/isaac-5cam-arm-test.md) recorded.
- `ws_cams.py` and `cam_realign_web.py` gained `import os`, which their path to the data folder needs.
