# Architecture

## Scope

This record owns how the project's code fits together:

- the path from a command typed at the robot to the arm's motion, for each model family;
- the data path from the arms to Hugging Face, to training, back to the arm, and from the operator's notes to the website;
- the code map: what each top-level folder of `lab/`, `scripts/`, `src/`, `public/`, `docs/` and `notes/` is for;
- the how-tos: run a rollout, write the operator's notes, update the site, train.

It was written from the code on 2026-12-13. Each fact names its evidence as `path:line` or a file path.

Other records own the rest, and this one links to them instead of repeating them:

| Subject | Owner |
|---|---|
| Setting up `lab/`, the data folder, the folder list, training on the cluster, the old and new paths of each file, and the known problems of the lab code | [the lab guide](../../../lab/lab.md) |
| What each tool does and its state | [the capability map](../../CAPABILITY_MAP.md) |
| The Meta Quest teleoperation | [its guide](../../../lab/quest/quest.md) |
| How the website is built, checked and published, and its known defects | [the website record](../website/website.md) |
| Moving the code into this repository | [the code migration](../code-migration/code-migration.md) |
| How a rollout is run, noted and scored, and the rates measured on the arm | [the evaluation record](../evaluation/evaluation.md) |
| The models, the training runs, the demonstrations, the arm and the cameras | [models](../models/models.md), [training](../training/training.md), [demonstrations](../demonstrations/demonstrations.md), [task and rig](../task-and-rig/task-and-rig.md) |

## Where these facts come from

The code in `lab/` and `scripts/` at commit `190d318` (2026-12-13). `lab/` has not changed since that commit, except for one comment in `lab/training/isaac/finetune.py`. Nothing was run to write this record: no rollout, no training and no upload. What the code shows is what the code says it does. LeRobot itself is not in this repository: `lab/pyproject.toml` installs it from the fork `lerebot` ([the lab guide, set up](../../../lab/lab.md#set-up)). So the parts of a rollout that LeRobot runs are described from the arguments the launchers pass to it, not from its code. [Not verified](#not-verified) lists what that leaves open.

## The machines

| Machine | What runs there | Evidence |
|---|---|---|
| The workstation, `<workstation>` | The arm pair, the five cameras, its RTX PRO 6000 GPU, every rollout, the trainings started from the menu, the data folder `~/lerobot`, and the site's data scripts | `lab/rig/ws_devices.sh:1-9`; [task and rig, the arm](../task-and-rig/task-and-rig.md#the-arm); `lab/training/train_menu.py:1-16` |
| The university cluster, `<cluster>` | The π0.5 retrains, Plain Bagel and Mango Pudding, in chained 12-hour jobs on A100s, and the offline probes. A chained job for Isaac 0.5 exists too, but both Isaac models trained on the workstation ([training, the runs](../training/training.md#the-runs)) | `lab/training/cluster/slurm_train_b.sbatch:1-24`; [the lab guide, training on the cluster](../../../lab/lab.md#training-on-the-cluster) |
| A Meta Quest headset | The headset's browser page for teleoperation; it reaches the workstation over Wi-Fi or USB | `lab/quest/quest.md` |
| Hugging Face | Published datasets, rollout recordings and checkpoint backups | `lab/publishing/push_hf.sh:1-20`, `lab/publishing/upload_session.py:1-20`, `lab/publishing/backup_model_hf.py` |
| GitHub | This repository; every push to `main` builds both sites and publishes them to GitHub Pages | `.github/workflows/deploy.yml:7`, `:39-50` |
| The Jetson Thor, `<thor>` | Nothing today. The first campaign's rig, June to early September 2026; its files are an archive in `lab/history/` | `lab/history/history.md`; `lab/history/thor/vla_server.py:1-35` |

## From a typed command to arm motion

Every rollout runs on the workstation. The arm and the cameras are on its USB ports, the policy is on its GPU, and the session reads what the operator types in its terminal. Nothing the policy reads or sends crosses the network while the arm moves; only the terminal may be reached over ssh ([not verified](#not-verified)). After the session, the π0.5 and Isaac 0.5 launchers upload the recording to Hugging Face; the FLUX 3 Action launcher has no upload step ([known problems](#known-problems)).

### The path, stage by stage

| Stage | File | What it hands on |
|---|---|---|
| Menu | `lab/rollout/rollout.sh` runs `lab/rollout/rollout_menu.py` (`rollout.sh:7-8`) | It lists every run under `outputs/` that has a checkpoint, newest first, and offers those whose cameras are all in `lab/config/cameras.json` (`rollout_menu.py:53-88`, `:106-128`). It then replaces itself with `RUN_DIR=<run> bash <launcher> <step>` (`rollout_menu.py:156-159`) |
| Launcher | `lab/rollout/pi05.sh`, `isaac.sh` or `flux.sh`, picked by the checkpoint's policy type (`rollout_menu.py:27-28`) | It works in the data folder (`pi05.sh:70`), finds the checkpoint, the cameras and the arm, and builds the session's arguments (`pi05.sh:147-158`) |
| Devices | `lab/rig/ws_devices.sh`, sourced by the launcher, with `lab/rig/ws_cams.py` | The follower's serial port, its calibration folder and the cameras the checkpoint needs, as `FOLLOWER`, `CALIB_FOLLOWER` and `CAMS` (`pi05.sh:128-143`; `ws_devices.sh:19-40`) |
| Home pose | `lab/rig/home_arm.py` | The arm at the pose every demonstration started from; the launcher stops if it is not there (`pi05.sh:205-209`) |
| Session | `lab/rollout/rollout_logged.py`, LeRobot's interactive rollout with a session log; Isaac 0.5 enters it through `lab/rollout/isaac/rollout_isaac.py` | The typed lines, checked, and the task the policy reads (`rollout_logged.py:1-30`; `rollout_isaac.py:1-17`) |
| Policy | π0.5 and FLUX 3 Action: the checkpoint, on the GPU, inside the session's process. Isaac 0.5: a stand-in policy, `isaac_remote`, on the CPU, which asks `lab/rollout/isaac/isaac_server.py` in a second process | A chunk of joint targets (`pi05.sh:151-153`; `isaac.sh:131-137`; `modeling_isaac_remote.py:1-9`) |
| Arm | The SO-101 follower, `--robot.type=so101_follower` on the serial port | One joint target per tick, 30 ticks a second (`pi05.sh:148`, `:155`) |

The menu warns and asks before it starts a rollout while a training runs on the GPU (`rollout_menu.py:39-50`, `:148-154`). Rollouts and training must not overlap, as its message says.

### Before the arm moves

Each launcher stops at the first check that fails, in this order:

| Check | Families | Evidence |
|---|---|---|
| The checkpoint has a `config.json` | all three | `pi05.sh:113-116`; `isaac.sh:87-90`; `flux.sh:126-128` |
| The checkpoint holds the model's weights, in `hf_model/` | Isaac 0.5 | `isaac.sh:91-95` |
| At least 70,000 MiB of the GPU are free | Isaac 0.5 | `isaac.sh:99-105` |
| The follower arm is found | all three | `pi05.sh:132-136`; `isaac.sh:112-116`; `flux.sh:136-140` |
| Every camera the checkpoint names is resolved | π0.5 and Isaac 0.5 | `pi05.sh:137-143`; `isaac.sh:117-123` |
| The scene camera and `wrist` are resolved | FLUX 3 Action | `flux.sh:132`, `:141-143` |
| The arm reaches the home pose | all three, unless `--no-home` | `pi05.sh:205-209`; `isaac.sh:176-180`; `flux.sh:208-212` |

Then the session loads the model once, and the arm does not move until the operator types `/start` or `/go` (`pi05.sh:41`). For Isaac 0.5 the model loads in the server, which the stand-in waits for ([the Isaac server](#the-isaac-server-a-second-process-not-a-second-machine)).

### Each family's settings

These are the defaults the launchers and configs set. They are settings, not measurements. The rates measured on the arm are in [the evaluation record, execution modes and replanning](../evaluation/evaluation.md#execution-modes-and-replanning).

| Setting | pi05 | Isaac | FLUX |
|---|---|---|---|
| Launcher | `lab/rollout/pi05.sh` | `lab/rollout/isaac.sh` | `lab/rollout/flux.sh` |
| Where the policy runs | in the session's process, `--policy.device=cuda` (`pi05.sh:152`) | in `isaac_server.py`, a second process in the environment `~/isaac/lerobot/.venv`, on the GPU; the session's stand-in runs on the CPU, `--policy.device=cpu` (`isaac.sh:136`; `modeling_isaac_remote.py:36-53`) | in the session's process, `--policy.device=cuda` (`flux.sh:155`) |
| Cameras it reads | the five the checkpoint names: `top_down`, `left_top`, `left_bottom`, `right`, `wrist` (`pi05.sh:34-37`, `:119-123`) | the checkpoint's `camera_order`: `wrist` as Isaac's `top`, `top_down` as `side`, and in the five-camera fine-tune `left_top`, `left_bottom` and `right` under their own names (`proxy.py:27-34`; `isaac_server.py:8-9`) | one scene camera, renamed `scene`, and `wrist`; the scene camera is `top_down` unless the run's `rename_map` names another (`flux.sh:16`, `:132`, `:145-146`; `rollout_menu.py:64-67`, `:143`) |
| Actions in a chunk | 50, the checkpoint's own (`pi05.sh:14-15`) | 60 (`configuration_isaac_remote.py:20-21`; `proxy.py:58`) | not set by the launcher; 42, the checkpoint's own ([models, readings from the checkpoints](../models/models.md#readings-of-2026-12-13-from-the-checkpoints)) |
| Actions run before the next chunk | 15 (`pi05.sh:76`), changed with `-n` | 30 (`isaac.sh:54`), changed with `-n` | 32, as the comment at `flux.sh:28-29` says; the launcher passes no action-step flag, so the checkpoint's own setting holds |
| Ticks a second | 30 (`pi05.sh:155`) | 30 (`isaac.sh:139`) | 30 (`flux.sh:158`) |
| Seconds per take | 60 (`pi05.sh:75`) | 60 (`isaac.sh:53`) | 60 (`flux.sh:77`); the menu passes 90 unless `-d` is given (`rollout_menu.py:144-145`) |
| Real-time chunking | `--rtc` turns it on (`pi05.sh:89`, `:159`) | refused: "Isaac has no RTC" (`isaac.sh:66`) | no flag |
| What the script's comment says of its timing | sync "stalls ~0.3 s on every replan", "sync mode measured ~24 Hz" (`pi05.sh:18-20`) | "Every new chunk holds the arm ~0.5 s"; loading "takes ~1 min and 67 GiB of the GPU" (`isaac.sh:17`, `:22-24`) | 4 denoising steps with guidance 3 make 8 passes, "measured here at ~1.3 s", every 32 actions (`flux.sh:27-32`) |
| GPU check before the arm moves | none in the launcher | stops when fewer than 70,000 MiB are free (`isaac.sh:99-105`) | none in the launcher |
| Upload after `/stop` | yes (`pi05.sh:218-226`) | yes (`isaac.sh:184-192`) | no: `flux.sh` ends with `exec` and never calls the upload (`flux.sh:217`) |

A comment's timing is what the script's author wrote down, not a measurement this record checked.

### How the typed command reaches the policy

The operator types into LeRobot's interactive session. `rollout_logged.py` hooks in before LeRobot reads the line (`rollout_logged.py:211-226`):

| Typed | What happens | Evidence |
|---|---|---|
| `/t R3 L1` | The two slot codes become a move. The task becomes the training sentence for that move, "Move the vial from position 3 of the right rack to slot 1 of the left rack.", and the move is echoed as a code with how many training episodes it had | `rollout_logged.py:163-178`; `lab/evaluation/vial_prompts.py:54-57` |
| `/go R3 L1` | The same, then `/start` | `rollout_logged.py:171-178`, `:205` |
| `/subtask <text>` | The move is read from the text. If one is read, the text is replaced by the training sentence and an untrained move is flagged; if none is read, nothing is sent | `rollout_logged.py:216-225`; `:78-104` |
| `/raw <text>` | The text is sent exactly as typed, unchecked | `rollout_logged.py:190-192` |
| `/note <text>`, or any line without `/` | A note on the last take, written to the session log | `rollout_logged.py:181-187`, `:214-215` |
| `/start` | One take, until its seconds run out or `/reset` | `pi05.sh:42` |
| `/reset` | Stops the take and drives the arm back to the home pose | `pi05.sh:44` |
| `/stop` | Ends the session: the arm returns, then its torque goes off | `pi05.sh:45` |

The new task reaches LeRobot as a `/subtask` command, without reloading the model (`rollout_logged.py:168`; `pi05.sh:43`). The training sentence comes from the checkpoint's own training data when it is on disk: `train_config.json` names the dataset, and its episodes' tasks are counted (`rollout_logged.py:62-71`). π0.5 and FLUX 3 Action read the task inside the session's process. For Isaac 0.5 the stand-in sends it to the server with each request (`modeling_isaac_remote.py:142-151`).

### One control step

At 30 ticks a second, the session reads the frame of every camera the policy names and the six joint positions, asks the policy for one action and sends it to the arm. Every camera is opened at 640 × 480 pixels, 30 frames a second (`lab/config/cameras.json`). At 30 ticks a second, 15 actions last half a second, 30 one second, 45 one and a half and 60 two seconds; 32 last a little over one (arithmetic for this record). The policy keeps a queue of actions. When the queue is empty, it predicts a new chunk and queues its first actions: 15 of 50 for π0.5, 30 of 60 for Isaac 0.5 (`isaac.sh:22-24`).

For Isaac 0.5 the code is in this repository: `select_action` sets Isaac's clock to the frames since the take started divided by 30, asks the server when the queue is empty, queues the first `n_action_steps` actions and returns one (`modeling_isaac_remote.py:160-171`). For π0.5 and FLUX 3 Action the queue is LeRobot's own and is not in this repository.

In sync mode the loop waits while a chunk is predicted: the π0.5 launcher prints "sync -- loop stalls on each replan" (`pi05.sh:186`). With real-time chunking the next chunk is computed in a background thread while the arm moves (`pi05.sh:18-20`).

### The Isaac server: a second process, not a second machine

Isaac 0.5 runs only in Perceptron's LeRobot, with its own torch and transformers, so it cannot load in the session's environment (`lab/rollout/isaac/isaac_remote/__init__.py:1-7`). The session therefore runs a stand-in policy, `isaac_remote`, that starts the real model in a second process on the same workstation:

1. `isaac.sh` writes the stand-in's config for the checkpoint into the session folder (`isaac.sh:129`, `:175`; `proxy.py:43-71`).
2. The stand-in starts `isaac_server.py` with `~/isaac/lerobot/.venv/bin/python`, in its own process group, with `HF_HUB_OFFLINE=1` (`modeling_isaac_remote.py:37-53`).
3. The two talk over a Unix-domain socket in a temporary folder, with a random 32-byte key; no network port is opened (`modeling_isaac_remote.py:43-45`, `:67`; `isaac_server.py:114`).
4. The server loads the checkpoint, makes one throwaway chunk so the first take does not pay for warming up, and waits (`isaac_server.py:101-115`). The stand-in waits up to 900 s for it (`configuration_isaac_remote.py:25`).
5. Each request is `{"op": "chunk"}` with Isaac's clock `t`, the task, the six joint positions and one raw frame per image slot. The answer is a 60 × 6 chunk in degrees, in the project's joint convention, and the milliseconds it took (`modeling_isaac_remote.py:142-158`; `isaac_server.py:70-82`, `:137-146`).
6. The server converts the joints to Isaac's convention and back, with signs `[1, -1, 1, 1, 1, 1]` and offsets `[0, 90, 90, 0, 0, 0]` (`isaac_server.py:25-26`, `:40-51`).
7. It exits on `{"op": "close"}`, or when the process that started it is gone (`isaac_server.py:85-90`, `:126-130`; `modeling_isaac_remote.py:94-104`).

Every chunk is logged to `isaac_server.log` in the session folder (`isaac.sh:39-40`).

### How a rollout stops and what is saved

A take ends when its seconds run out or at `/reset`. The session ends at `/stop`, or at one Ctrl-C, which LeRobot handles cleanly (`pi05.sh:214-215`). The arm returns home and its torque goes off (`pi05.sh:45`).

What is saved, under the data folder:

| What | Where | Evidence |
|---|---|---|
| The recording: a LeRobot dataset, one episode per take, with the cameras the policy uses, the joint states and the actions sent | `outputs/pi05_rollouts/`, `outputs/isaac_rollouts/` or `outputs/flux_rollouts/`, one folder per session named by checkpoint and start time | `pi05.sh:161-176`; `isaac.sh:125-153`; `flux.sh:57-60`, `:168-182` |
| The session log: `session.json` (checkpoint, mode, action steps, cameras, start time), `events.jsonl` (every typed line, task change, take, reset, failure and note), `console.log`, `lerobot.log`, `stderr.log`, `home_arm.log` | `outputs/<family>_rollouts/_sessions/<session>/` | `rollout_logged.py:13-20`; `pi05.sh:52-55` |
| For Isaac 0.5 also `isaac_server.log` and the stand-in's config, `policy/` | the same session folder | `isaac.sh:39-40` |

`--no-record` saves no recording (`pi05.sh:21`). After the session, `pi05.sh` and `isaac.sh` run `lab/publishing/upload_session.py` on the recording. It creates a public dataset repository, uploads the folder, writes a card that links the checkpoint's other sessions, and checks every file arrived (`upload_session.py:1-20`). Nothing uploads during a session: on 24 November a background upload held the arm still for minutes (`pi05.sh:165-167`). `--no-upload` skips it, and a failed upload can be run again by hand (`pi05.sh:22-24`, `:222-224`). `flux.sh` has no upload ([known problems](#known-problems)). That every recorded session goes to Hugging Face, public, is Sari Abdan's decision of 2026-11-24 ([evaluation record, how a rollout is run](../evaluation/evaluation.md#how-a-rollout-is-run)).

`lab/evaluation/assess_rollouts.py` reads the session logs together with the recordings to score the takes from the arm (`pi05.sh:56`).

## The data path

### From the arms to a trained model

| Step | Code | Runs on | Writes |
|---|---|---|---|
| Teleoperate | The leader arm drives the follower: `lab/rig/teleop_ws.sh`. Or a Meta Quest controller, through the headset's browser: `lab/quest/` | the workstation | nothing |
| Record | `lab/recording/record_ws.sh`, `record_sort_ws.sh` and `record_contrast.sh` walk a recording sheet with the leader arm; `lab/quest/record.py` records with the Quest, with the same joint-position actions | the workstation | a LeRobot dataset under `data/` (`record_ws.sh:22-24`; `lab/quest/quest.md`, "Record a dataset") |
| Fix and build | Rewrite the commands from the sheet (`relabel_positions.py`, `relabel_prompts.py`, `paraphrase_tasks.py`); drop episodes, trim the idle start and end, rebuild a missing index, repair a parquet footer; build the 220 with checks (`build_ws220.sh`) | the workstation, CPU only | new copies under `data/`, never changing their inputs (`build_ws220.py:1-25`) |
| Publish the data | `lab/publishing/push_hf.sh`: private unless `PUBLIC=1`, checked file by file | the workstation | a Hugging Face dataset (`push_hf.sh:1-20`) |
| Train | `lab/training/train_menu.sh` for π0.5 and FLUX 3 Action; `lab/training/isaac/train_expert_ws.sh` for Isaac 0.5; the jobs in `lab/training/cluster/` | the workstation, or the cluster | checkpoints under `outputs/<run>/checkpoints/<step>/` |
| Back up | `lab/publishing/backup_model_hf.py` for checkpoints; `hf_publish_expert.py` for Isaac 0.5 Expert's trained part | the workstation | private Hugging Face repositories (`docs/CAPABILITY_MAP.md`) |
| Run on the arm | `lab/rollout/rollout.sh`, as [above](#from-a-typed-command-to-arm-motion) | the workstation | recordings and session logs under `outputs/` |

Every training set so far was recorded with the leader arm ([demonstrations record, what a demonstration is](../demonstrations/demonstrations.md#what-a-demonstration-is)). The Quest is an alternative input whose episodes "can be appended to an existing dataset" (`lab/quest/quest.md`, "Record a dataset").

### From the arm test to the website

| Step | Code | Writes |
|---|---|---|
| Note each move at the robot | the operator, by hand | `notes/<name>.txt` |
| Score from the arm | `lab/evaluation/assess_rollouts.py --day <day> --json` | `outputs/rollout_reports/<day>/report.json` in the data folder (`scripts/build_data.py:11-13`) |
| Read the notes | `scripts/notes_to_yaml.py` | `notes/<name>.yaml` |
| Build the data | `scripts/build_data.py`, from the notes' yaml, the training logs, the reports and the recordings | `src/data/*.json` |
| Cut the videos | `scripts/make_clips.py`, from `curation.yaml` | `public/media/`, `src/data/media.json` |
| Build the website | `npm run build`, Astro | `dist/` |
| Draw the documentation's figures | `scripts/docs_figures`, from `src/data/*.json` and the records | `docs/site/fragments/` |
| Publish | a push to `main`; `.github/workflows/deploy.yml` builds both sites | GitHub Pages |

`scripts/update_site.py` runs these steps in order, with checks between them, and pushes to `main` unless given `--no-deploy` (`update_site.py:1-24`). The [website record, where the numbers come from](../website/website.md#where-the-numbers-come-from) owns the details. It also records that Sari Abdan has not published with this script yet.

### Two sites

"The site" means two things in this project:

| | The website | The documentation site |
|---|---|---|
| What it is | The public pages: home, data, training, models, testing, results, glossary | These records, and the pages that explain them |
| Source | `src/`, `public/` | `docs/`, built by the documentation kit `.docs-kit/` |
| Built by | `npm run build` (Astro) into `dist/` | `.docs-kit/docsite.py build` into `.build/docs/html/`; `docsite.py publish` exports it |
| Its figures | drawn in the browser from `src/data/*.json` | drawn by `scripts/docs_figures` into `docs/site/fragments/` |
| Address | `/vial-sort/` | `/vial-sort/docs/` |

The deploy builds the website with Node 24, builds and strictly lints the documentation with Python 3.12, copies the documentation's export into `dist/docs/` and publishes `dist/` (`.github/workflows/deploy.yml:22-50`). A lint error in the documentation therefore stops the website's publication too ([website record, publishing](../website/website.md#publishing)).

### Where each kind of file lives

| Kind | Where | Evidence |
|---|---|---|
| Code, records, notes, the website's generated data and media | this repository | [project context, repository map](../../PROJECT_CONTEXT.md#repository-map) |
| Datasets, recordings, checkpoints, training logs | the workstation's data folder `~/lerobot`, under `data/` and `outputs/`; `LAB_DATA` names it | [the lab guide, the data folder](../../../lab/lab.md#the-data-folder) |
| Published datasets, rollout recordings, checkpoint backups | Hugging Face | `lab/publishing/` |
| The cluster's copy | a clone of this repository at `~/vial-sort` and the data in `~/lerobot`, on the cluster | `lab/lab.md:77` |
| Perceptron's LeRobot, which Isaac 0.5 needs | `~/isaac/lerobot` on the workstation | `lab/lab.md:34` |
| The built sites | GitHub Pages | `.github/workflows/deploy.yml` |

## The code map

The number of tracked files of each folder is in [the readings of 2026-12-13](#readings-of-2026-12-13-from-the-code). The lab guide's [what is where](../../../lab/lab.md#what-is-where) lists every folder of `lab/` with its files, and the [capability map](../../CAPABILITY_MAP.md) every tool.

| Folder | What it is for | Start with |
|---|---|---|
| `lab/rollout/` | Running a model on the arm | `rollout.sh`, `rollout_menu.py`, `rollout_logged.py`, `pi05.sh`, `isaac.sh`, `flux.sh`, `isaac/` |
| `lab/training/` | Training the three families, on the workstation and on the cluster | `train_menu.sh`, `pi05/train.sh`, `flux/train.sh`, `isaac/train_expert_ws.sh`, `cluster/` |
| `lab/recording/` | Recording demonstrations, their sheets, and fixing and building datasets | `record_ws.sh`, `build_ws220.py`, `sheets/` |
| `lab/evaluation/` | Scoring rollouts from the arm, reading commands, offline probes | `assess_rollouts.py`, `vial_prompts.py`, `probes/`, `isaac/offline_check.py` |
| `lab/rig/` | Teleoperation, finding the arms and cameras, the home pose, camera alignment | `teleop_ws.sh`, `ws_devices.sh`, `ws_cams.py`, `home_arm.py` |
| `lab/publishing/` | Uploading sessions, datasets and checkpoint backups to Hugging Face | `upload_session.py`, `push_hf.sh`, `backup_model_hf.py` |
| `lab/quest/` | Teleoperation and recording with a Meta Quest, and its simulator mode | `quest.md`, `run_teleop.sh`, `record.py` |
| `lab/arm_lab/` | The 3D arm viewer in the browser | `server.py`, `fetch_so101.sh` |
| `lab/config/` | Which camera is which, and the arms' calibration | `cameras.json`, `calibration/` |
| `lab/history/` | An archive: the first campaign on the Jetson Thor rig and the first FLUX 3 Action scripts, kept to be read; the website still reads two of its tables | `history.md` |
| `lab/` (its own files) | The lab guide and the environment | `lab.md`, `pyproject.toml`, `uv.lock` |
| `scripts/docs_figures/` | The documentation's figures, drawn from the site's data and the records | `__main__.py`, `core.py` |
| `scripts/` (its own files) | The website's data and media pipeline and its checks | `update_site.py`, `notes_to_yaml.py`, `build_data.py`, `make_clips.py`, `check_text.py`, `upload_hf.py` |
| `src/` | The website's pages, components, styles, helpers and generated data | `pages/`, `data/`, `lib/score.ts` |
| `public/` | The website's videos, posters, images, and the redirects of the old Lab-note addresses | `media/`, `img/`, `docs/` |
| `docs/` | The records, the Lab notes and the documentation site's configuration | `PROJECT_CONTEXT.md`, `index.md`, `topics/`, `experiments/`, `site/site.toml` |
| `notes/` | The operator's notes of the arm tests and the yaml made from them | `I5_26000.txt` |

### Who calls whom across folders

| From | Calls or reads | Evidence |
|---|---|---|
| `lab/rollout/rollout_menu.py` | `lab/rollout/pi05.sh`, `isaac.sh`, `flux.sh`; `lab/config/cameras.json` | `rollout_menu.py:27-28`, `:108` |
| `lab/rollout/pi05.sh`, `isaac.sh`, `flux.sh` | `lab/rig/ws_devices.sh`, `lab/rig/home_arm.py`, `lab/rollout/rollout_logged.py` | `pi05.sh:130`, `:145`, `:206`; `flux.sh:134`, `:148`, `:209` |
| `lab/rollout/pi05.sh`, `isaac.sh` | `lab/publishing/upload_session.py` | `pi05.sh:222`; `isaac.sh:188` |
| `lab/rig/ws_devices.sh` | `lab/rig/ws_cams.py`, `lab/config/cameras.json`, `lab/config/calibration/` | `ws_devices.sh:19-20`, `:32-40` |
| `lab/rollout/rollout_logged.py`, `lab/publishing/upload_session.py`, `lab/evaluation/assess_rollouts.py`, `scripts/build_data.py` | `lab/evaluation/vial_prompts.py` | `rollout_logged.py:48-49`; `upload_session.py:37`; `assess_rollouts.py:39`; `build_data.py:41` |
| `lab/evaluation/assess_rollouts.py`, `scripts/build_data.py` | `lab/recording/relabel_positions.py`, which reads the recording sheets | `assess_rollouts.py:44`; `build_data.py:40` |
| `lab/training/train_menu.py` | `lab/training/pi05/train.sh`, `lab/training/flux/train.sh` | `train_menu.py:200`, `:214` |
| `lab/training/cluster/slurm_probes.sbatch` | `lab/evaluation/probes/` | `slurm_probes.sbatch:47-49` |
| `lab/training/isaac/finetune.py`, `lab/evaluation/isaac/offline_check.py` | `lab/rollout/isaac/isaac_unlock.py` | `finetune.py:31`; `offline_check.py:62-63` |
| `scripts/build_data.py` | `lab/history/thor/eval_runs_v5.csv`, `lab/history/robometer/robometer_runs.csv`, `lab/recording/sheets/SORT_SHEET_WS.txt` | `build_data.py:7-10` |
| `scripts/update_site.py` | `lab/evaluation/assess_rollouts.py`, `scripts/build_data.py`, `scripts/notes_to_yaml.py`, `scripts/docs_figures`, `scripts/make_clips.py`, `scripts/check_text.py` | `update_site.py:273-310` |

## How-tos

Four how-tos follow: run a rollout, write the operator's notes, update the site, train. Each gives the commands as the code and the records have them. Run them from the repository root on the workstation unless a step says otherwise.

### Run a rollout

| Step | Command | Where |
|---|---|---|
| Pick a model and a checkpoint | `bash lab/rollout/rollout.sh` | the workstation |
| Or start a launcher directly | `RUN_DIR=outputs/isaac_expert_ws212_5cam_b12_26000 bash lab/rollout/isaac.sh 26000` | the workstation |
| See the command without running it | `DRY_RUN=1 bash lab/rollout/rollout.sh` | the workstation |
| Set the move and start a take | `/go R3 L1` | in the session |
| Note what happened | `/note <what happened>` | in the session |
| Back to the home pose | `/reset` | in the session |
| End the session | `/stop` | in the session |
| Upload a recording again | `lab/.venv/bin/python lab/publishing/upload_session.py <recording folder>` | the workstation |

What the menu asks, in order (`rollout_menu.py:116-159`):

| Step | What the menu shows or asks | Evidence |
|---|---|---|
| Model | Every runnable run, newest first, with its cameras, its dataset and its last checkpoint; Enter picks the newest. Runs it cannot start are listed underneath with the reason | `rollout_menu.py:116-129` |
| Checkpoint | The run's checkpoints; Enter picks the last | `rollout_menu.py:131-136` |
| Weights | For FLUX 3 Action only, when the checkpoint has them: raw or EMA weights | `rollout_menu.py:139-142` |
| Training | When a training is on the GPU, it lists it and asks "run anyway?" | `rollout_menu.py:148-154` |
| Start | It prints the command, `-> RUN_DIR=<run> bash <launcher> <step>`, and runs it in the data folder | `rollout_menu.py:156-159` |

Sources: `lab/lab.md:49-51`; `rollout.sh:3-5`; `pi05.sh:41-48`, `:222-224`. The arm starts every rollout from the home pose, and the operator puts the vials back by hand before each one ([evaluation record, resets, restarts and retries](../evaluation/evaluation.md#resets-restarts-and-retries)). The arm tests of the Isaac models ran their 42 moves in eight blocks of five or six, each from one source slot ([evaluation record, session settings](../evaluation/evaluation.md#session-settings-recorded-in-the-lab-notes)).

### Write the operator's notes

| Step | What | Where | Evidence |
|---|---|---|---|
| Name the model | The first line of `notes/<name>.txt` names it, such as `A 16000: plain bagel` | at the robot | `scripts/update_site.py:7-8` |
| One line per move | `<n>: <source> <destination>: <what happened>`, such as `1: L1 R2: success` | at the robot | [evaluation record, the notes format](../evaluation/evaluation.md#the-notes-format) |
| Read them into yaml | `scripts/notes_to_yaml.py notes/<name>.txt --model <model>`; `scripts/update_site.py` runs it with `--force` | the workstation | `notes_to_yaml.py:4-5`; `update_site.py:287` |

The operator writes the notes at the robot, one line per move ([evaluation record, the notes format](../evaluation/evaluation.md#the-notes-format)). The usage lines of `notes_to_yaml.py` run it with the Python environment of `~/lerobot`, on the workstation (`notes_to_yaml.py:4-5`).

The evaluation record owns the writing guide, the rules that turn a note into an outcome, and how a run is scored from the notes ([from the operator's notes](../evaluation/evaluation.md#from-the-operators-notes)).

### Update the site

| Step | Command | Where |
|---|---|---|
| Check and rebuild, publish nothing | `lab/.venv/bin/python scripts/update_site.py --no-deploy` | the workstation |
| Check, rebuild and publish by a push to `main` | `lab/.venv/bin/python scripts/update_site.py` | the workstation |
| Redraw the documentation's figures | `python3 scripts/docs_figures` | any machine with the repository |
| Check the figures without writing | `python3 scripts/docs_figures --check` | any machine with the repository |
| Build and lint the documentation | `.build/docs-env/bin/python .docs-kit/docsite.py build --project .`, then `lint --project . --strict` | any machine with Python 3.12 |

Sources: `update_site.py:3-4`; `scripts/docs_figures/__main__.py:3-5`; [project context, the documentation site](../../PROJECT_CONTEXT.md#the-documentation-site). `update_site.py` needs the data folder with the recordings, so it runs on the workstation ([project context, the site's data](../../PROJECT_CONTEXT.md#the-sites-data)). A push is a publication, so it needs the person's go for that push ([project context, publishing](../../PROJECT_CONTEXT.md#publishing)).

### Train

| What | Command | Where |
|---|---|---|
| π0.5 or FLUX 3 Action, from the menu | `bash lab/training/train_menu.sh` | the workstation |
| Walk the menu without starting anything | `DRY=1 bash lab/training/train_menu.sh` | the workstation |
| π0.5 directly | `bash lab/training/pi05/train.sh <DATASET_REPO_ID> <DATASET_ROOT>` | the workstation |
| Isaac 0.5, the action expert only | `CAMS=5 STEPS=... BATCH=... bash lab/training/isaac/train_expert_ws.sh` | the workstation |
| Stop the Isaac 0.5 training for good | `systemctl --user disable --now isaac-expert` | the workstation |
| A π0.5 retrain on the cluster | `cd ~/lerobot && sbatch ~/vial-sort/lab/training/cluster/slurm_train_b.sbatch` | the cluster's login node |
| Isaac 0.5 on the cluster | `sbatch ~/vial-sort/lab/training/cluster/slurm_isaac_expert.sbatch`, from `~/lerobot` | the cluster's login node |
| Follow the cluster's trainings | `bash lab/training/cluster/progress_cluster.sh` | the workstation |

Sources: `train_menu.py:1-16`; `pi05/train.sh:3-6`; `isaac/train_expert_ws.sh:3-11`; `slurm_train_b.sbatch:3-6`; `slurm_isaac_expert.sbatch:4-8`; `progress_cluster.sh:2-4`. `lab/training/cluster/` holds no job for FLUX 3 Action: its jobs are the π0.5 trainings, the Isaac 0.5 fine-tune and the probes. The menu offers π0.5, FLUX 3 Action and a depth placeholder, not Isaac 0.5 (`train_menu.py:5-10`). It starts the training as a systemd user unit, so it survives a closed terminal, and it refuses while a recording, a rollout or another training runs (`train_menu.py:12-15`). The Isaac 0.5 training is the systemd user service `isaac-expert`, which restarts after a crash or a reboot (`isaac/train_expert_ws.sh:13-18`). The cluster jobs and their 12-hour chain are in the [lab guide](../../../lab/lab.md#training-on-the-cluster) and the [training record](../training/training.md#the-retrains-on-the-university-cluster).

## Known problems

None of these is fixed. Four are recorded elsewhere, and linked here:

- `lab/training/pi05/train.sh` stops without a message when `NOOP=0` ([the lab guide, known problems](../../../lab/lab.md#known-problems)).
- `scripts/update_site.py` stops for the wrong reason on notes whose model the site lacks ([website record, known defects](../website/website.md#the-site-script-stops-on-notes-for-a-model-the-site-lacks)).
- The Hugging Face cards of the Isaac rollout recordings name no model ([open work](../../open/OPEN.md)).
- The site's scripts still read the data, and some code, from `~/lerobot`; repointing them is step 5 of the [code migration](../code-migration/code-migration.md#step-5-repoint-and-retire).

Seven were found in the code while this record was written, on 2026-12-13, and are not fixed:

| What | Evidence |
|---|---|
| `flux.sh` does not upload its recording after `/stop`: it has no upload step and ends with `exec`. The lab guide says the launchers upload after `/stop`; the capability map's row for `flux.sh` names no upload | `flux.sh:217`; `lab/lab.md:66`; `docs/CAPABILITY_MAP.md` |
| `flux.sh` also does not pass `--strategy.upload_every_n_episodes=100000`, which `pi05.sh` and `isaac.sh` pass so that no background upload holds the arm during a session | `flux.sh:175-181`; `pi05.sh:165-169`; `isaac.sh:144-146` |
| Comments and messages still name paths of the old repository: `tools/isaac/expert_export.py`, `tools/isaac/finetune.py`, `tools/isaac/offline_check.py`, `tools/repair_parquet_footer.py`, and `bash rollout.sh` | `isaac.sh:4`, `:14`, `:93`; `modeling_isaac_remote.py:6`, `:42`; `configuration_isaac_remote.py:45`; `isaac_server.py:6`; `upload_session.py:13` |
| `isaac.sh` says its checkpoint reads "the two it was trained on, wrist and top_down"; the five-camera checkpoint reads five, and the code takes them from the checkpoint | `isaac.sh:34`; `proxy.py:27-34` |
| `upload_session.py` says `pi05.sh` runs it and names its repositories `rollout_pi05_…` or `rollout_flux_…`; `isaac.sh` runs it too, and its recordings are named `rollout_isaac_…` | `upload_session.py:7`, `:10`; `isaac.sh:147`, `:188` |
| The training menu's check for a running rollout looks for `rollout_logged.py`, `pi05.sh`, `flux.sh` and `rollout_menu.py`, not for `isaac.sh` or `rollout_isaac.py`, so it does not see an Isaac 0.5 rollout. It only prints the GPU memory in use | `train_menu.py:119-130` |
| The evaluation record says the scorer and the rollout program are in the `~/lerobot` checkout, outside this repository; since 2026-12-06 both are in `lab/`. The evaluation record says so since 2026-12-13 | [evaluation record, where these facts come from](../evaluation/evaluation.md#where-these-facts-come-from); `lab/evaluation/assess_rollouts.py`; `lab/rollout/` |

## Readings of 2026-12-13 from the code

Read on 2026-12-13 from commit `190d318` with `git ls-tree -r --name-only 190d318 <folder> | wc -l`. They rerun nothing and change no earlier conclusion. `lab/` has not changed since that commit except for one comment in `lab/training/isaac/finetune.py`. The working tree holds more files under `docs/` and `scripts/docs_figures/`, not yet committed; they are not counted. The figures of the Architecture pages read this table, not the live tree.

| Folder | Tracked files |
|---|---|
| `lab/arm_lab/` | 14 |
| `lab/config/` | 5 |
| `lab/evaluation/` | 6 |
| `lab/history/` | 142 |
| `lab/publishing/` | 5 |
| `lab/quest/` | 22 |
| `lab/recording/` | 20 |
| `lab/rig/` | 9 |
| `lab/rollout/` | 14 |
| `lab/training/` | 26 |
| `lab/` (its own files) | 3 |
| `scripts/docs_figures/` | 6 |
| `scripts/` (its own files) | 10 |
| `src/` | 57 |
| `public/` | 262 |
| `docs/` | 96 |
| `notes/` | 8 |

Arithmetic for this record: `lab/` holds 266 files (14 + 5 + 6 + 142 + 5 + 22 + 20 + 9 + 14 + 26 + 3), of which `lab/history/` holds 142, more than half; besides `lab/history/`, `lab/` has nine folders and three files of its own; `scripts/` holds 16. The commit tracks 723 files in all. Inside `lab/history/`: `thor/` 59, `notes/` 49, `isaac_sim/` 26, `robometer/` 5, `flux_five/` 2 and `history.md`. Inside `public/`: `media/` 248.

## Not verified

- **LeRobot's own loop.** The rollout loop of π0.5 and FLUX 3 Action, their action queue, the wait in sync mode and the background thread of real-time chunking are in the `lerebot` fork, not in this repository. They are described from the launchers' arguments and comments.
- **FLUX 3 Action's chunk.** Only a comment says it replans every 32 actions (`flux.sh:28-29`); the checkpoints' configs are in the data folder, not here.
- **How the data reaches the cluster.** No script in `lab/` copies datasets or checkpoints between the workstation and the cluster.
- **Where the operator types.** The launchers turn the viewer off "over ssh" (`pi05.sh:104-105`), so a session can be run from another machine's terminal; whether the tests were is not recorded here.
- **The device names.** `ws_devices.sh` prefers names from a udev rules file that is not in this repository (`ws_devices.sh:5-8`).
- **Background uploads during a FLUX 3 Action session.** `pi05.sh` says that `--dataset.push_to_hub=false` only skips the final push, and that LeRobot's recording strategy also pushes in the background every `upload_every_n_episodes` (`pi05.sh:165-167`). `flux.sh` does not set that interval, so whether a FLUX 3 Action session pushes its recording in the background, at LeRobot's default interval, is not verified.
- **Whether the code works today.** Nothing was run for this record.
