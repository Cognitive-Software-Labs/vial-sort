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
```

## What is where

| Folder | What it does |
|---|---|
| `evaluation/` | Scores recorded rollouts from the arm's motion (`assess_rollouts.py`), reads the move out of a command (`vial_prompts.py`), and tests π0.5 checkpoints offline (`probes/`) |
| `recording/` | The recording sheets (`sheets/`), and reading a sheet into a dataset's commands (`relabel_positions.py`) |
| `history/` | Results of the first campaign that the website still reads: `robometer/robometer_runs.csv` and `thor/eval_runs_v5.csv` |

Still to come, in this order:
1. `config/`, `rig/`, `quest/` and `rollout/`;
2. `training/`;
3. the rest of `recording/`, then `publishing/`, `arm_lab/` and the rest of `history/`.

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

Each file is the same as its source except for paths: to other files of `lab/`, to the environment, and to the data folder.
