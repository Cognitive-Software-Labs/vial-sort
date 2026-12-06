# Moving the project's code into this repository

## Scope

A plan. The project owner decided on 2026-11-28 that the project's code moves into this repository and is documented here, in their words: "all the code from the repo needs to be moved and dcoumented here (big task break it down a bit)". This document breaks that into steps and names the decisions that are the person's. It is deleted when the move has landed and its lasting content is in the owning records.

Steps 1 and 2 were done on 2026-12-04, step 3 on 2026-12-05. Steps 4 and 5 are under way.

## What is known

Read from the remote repository `https://github.com/Cognitive-Software-Labs/lerebot` on 2026-11-28, at commit `8c0fb52` on `main`, its only branch. Only the file list, the commit log and the top of its README were read, not the code.

- It is a fork of LeRobot with 1,136 files. The largest folders: `src` 471, `tests` 217, `ee` 136, `docs` 110, `.agents` 54, `examples` 43, `isaac` 43.
- It has four commits; the last is from 2026-09-22.
- The project's own work appears to sit in `ee/`, `isaac/`, `calibration/` and parts of `docs/`. Which files under `src/` and `tests/` the project changed is not known.
- Its README describes the first campaign: ACT on the Jetson Thor rig with a fixed destination.

Files this repository's scripts read from the `~/lerobot` checkout, and whether the remote has them:

| File | In the remote |
|---|---|
| `ee/robometer_runs.csv` | yes |
| `ee/extract_episode_clips.py` | yes |
| `ee/eval_runs_v5.csv` | no |
| `ee/annotate_setup_v5.py` | no |
| `tools/assess_rollouts.py` | no; the remote has no `tools/` folder |

So the remote is behind the workstation. On 2026-12-04 the workstation's `~/lerobot` checkout was checked: it held two commits and 77 untracked entries the remote lacked, among them `tools/` ([website record](../website/website.md#checked-on-the-workstation)). Step 1 has put its code on the remote.

## Step 1: publish the current state

Push the workstation's `~/lerobot` checkout to GitHub as it is, on a branch if `main` should stay untouched. Until this is done nothing else can be inventoried or moved from another machine.

Before pushing, check what is untracked or ignored there: recordings, checkpoints, tokens and machine-specific paths must not go up. Datasets and checkpoints stay on Hugging Face.

Done when: the remote has the files in the table above and the October training and evaluation scripts.

**Done on 2026-12-04.** Sari Abdan chose to publish the code only, on a new branch, and to keep the cluster scripts out. The branch is [`workstation-state-2026-12-04`](https://github.com/Cognitive-Software-Labs/lerebot/tree/workstation-state-2026-12-04) of `Cognitive-Software-Labs/lerebot`; `main` is unchanged. Sari Abdan made `lerebot` private on 2026-12-06, so the link opens only for those with access. It adds two commits to `main` (`8c0fb52`):

- `e90bedd2`: the workstation's commit `f0734d91`, LeRobot 0.6.2 with FLUX 3 Action support, with its author and date (2026-09-30).
- `7f75b99a`: 114 files, 3.52 MB, copied from `~/lerobot` as they were on 2026-12-04, each the same bytes as the workstation's file: `tools/` (65 files), the scripts and sheets of `ee/` (22), `meta_quest/` (22), `vla_server.py`, `rollout.sh`, `pyproject.toml`, `uv.lock` and `src/lerobot/scripts/lerobot_record.py`.

Left out:

- datasets, training outputs and checkpoints, videos, and the backup folders;
- the Meta Quest app's TLS key and certificate (`meta_quest/certs/`);
- a folder of an AI agent's working files;
- the newer paper draft, commit `4fa289b3`;
- seven cluster job scripts that name the cluster's hosts: `tools/isaac/slurm_isaac_expert.sbatch` and `slurm_isaac_smoke.sbatch`, and in `tools/pi05/` `progress_cluster.sh`, `slurm_probes.sbatch`, `slurm_train_2cam.sbatch`, `slurm_train_a.sbatch` and `slurm_train_b.sbatch`.

Before the push, every file that differs from `main`, 557 of them, was scanned for:

- private keys, access tokens and passwords;
- e-mail addresses;
- the cluster's account and host names;
- the workstation's host name;
- network addresses.

No key, token or password was found. The only e-mail addresses are those of LeRobot's authors in `pyproject.toml`. Network addresses were left in, because files on `main` already carried them; on 2026-12-06 Sari Abdan asked for no addresses in public, made `lerebot` private, and the copies in `lab/` write them as placeholders (Landing 4). After the push, the five files in the table above were read back from GitHub, and `tools/pi05/`, `tools/flux/` and `tools/isaac/` are on the branch.

## Step 2: inventory

Sort every folder of the pushed state into one of four kinds:

- The project's own code: training and evaluation scripts, robot runtime and recording, calibration, the Isaac work, tools.
- Upstream LeRobot, unchanged.
- Upstream LeRobot, changed by the project. Each change needs a line saying what and why.
- Documents: the working notes under `ee/` and the write-ups under `docs/sections/`, each marked current or historical.

Also list which files this repository's scripts read, with the script that reads them.

Done when: the inventory is a table in this document, and the size of each kind is known in files and megabytes.

**Done on 2026-12-04**, on the pushed branch (`7f75b99a`, 1,408 files). Upstream is `huggingface/lerobot` at `fec0973f` (2026-09-29): of the last 700 commits on its `main`, it is the one closest to the branch's `src/`. Files stored with Git LFS count at their full size.

| Kind | Files | MB |
|---|---|---|
| Upstream LeRobot, unchanged, as at `fec0973f` | 829 | 84.47 |
| Upstream LeRobot, unchanged, as at another upstream commit | 203 | 2.70 |
| Upstream LeRobot, changed by the project | 8 | 1.26 |
| The project's own code and data | 257 | 61.41 |
| The project's documents and tables (`.md`, `.txt`, `.csv`) | 111 | 0.61 |
| Total | 1,408 | 150.45 |

"As at another upstream commit" means the file's exact content is somewhere in upstream's history, but not at `fec0973f`: the branch's LeRobot is a few weeks older in places.

By folder, as files / MB:

| Folder | Upstream, unchanged | Upstream, changed | Project code and data | Project documents |
|---|---|---|---|---|
| `src/lerobot/` | 618 / 7.24 | 3 / 0.06 | | |
| `tests/` | 225 / 74.68 | | | |
| `examples/`, `docker/`, `.github/`, `scripts/` | 76 / 0.47 | | | |
| `media/` | 4 / 3.87 | | | |
| `docs/` | 91 / 0.80 | 1 / 0.00 | 10 / 2.15 | 8 / 0.03 |
| top level | 18 / 0.11 | 4 / 1.20 | 3 / 0.08 | |
| `ee/` | | | 113 / 28.76 | 45 / 0.48 |
| `isaac/` | | | 41 / 28.37 | 2 / 0.01 |
| `tools/` | | | 64 / 1.91 | 1 / 0.00 |
| `meta_quest/` | | | 21 / 0.14 | 1 / 0.02 |
| `calibration/` | | | 5 / 0.00 | |
| `.agents/` | | | | 54 / 0.07 |

`.agents/` holds a skill for AI agents that makes slides with Slidev, not the project's notes.

The 8 upstream files the project changed, against the last upstream version of each:

| File | What changed, and why |
|---|---|
| `src/lerobot/scripts/lerobot_record.py` | The environment variable `LEROBOT_EPISODE_OFFSET` makes the spoken episode number follow a recording sheet that spans several datasets, and the per-episode timing line is gone, because it described the previous episode while the next was recording |
| `src/lerobot/policies/groot/groot_n1.py` and `src/lerobot/policies/groot/eagle2_hg_model/modeling_eagle2_5_vl.py` | Upstream removed both on 2026-07-03 with GR00T N1.7; the project keeps them for the August GR00T policy. Both fall back to PyTorch's own attention when flash-attn is missing, which has no build for the workstation's torch 2.11 and CUDA 13 |
| `pyproject.toml` | Waives the missing-docstring lint rules for `meta_quest/**`, the Quest teleoperation app |
| `uv.lock` | Locked on the workstation: the same 335 packages save one, 129 of them at older versions than upstream's lock |
| `.gitignore` | Ignores the Robometer runs and caches, `unsloth_compiled_cache/` and `.claude/`, as too large, generated or personal |
| `README.md` | The project's README in place of LeRobot's |
| `docs/README.md` | Describes the project's LaTeX report in `docs/` in place of LeRobot's documentation guide |

The project's documents, current or historical:

- **Current**, about the rig and data the November work uses:
  - `ee/SORT_SHEET_WS.txt`, the recording sheet of the 220 demonstrations;
  - `meta_quest/README.md`;
  - the license notice of the vendored three.js, `tools/arm_lab/static/vendor/NOTICE.md`.
- **Historical: all the others**, last changed from June to early September 2026. They cover the first campaign on the Jetson Thor rig (ACT, GR00T and π0, versions 1 to 5):
  - the other 44 working notes and tables of `ee/`, of which `ee/robometer_runs.csv` and `ee/eval_runs_v5.csv` still feed the site's August results;
  - the write-ups `docs/sections/01_system_setup.md` to `05_experiments.md`, with `docs/claude_pi05_robometer_integration.md`, `docs/imgs/README.md` and `docs/imgs_links/figures.md`;
  - `isaac/README.md` and `isaac/out/groot_v4/manifest.csv`.

Files this repository's scripts read from `~/lerobot`, other than datasets and run output:

| File | Read by | On the branch |
|---|---|---|
| `ee/relabel_positions.py`, `tools/vial_prompts.py` | `scripts/build_data.py` imports them | yes |
| `ee/SORT_SHEET_WS.txt`, `ee/robometer_runs.csv`, `ee/eval_runs_v5.csv` | `scripts/build_data.py` | yes |
| `ee/robometer_runs/<run>/series.json` and `video.mp4` | `scripts/build_data.py` | no: run output, left out by `.gitignore` |
| `tools/assess_rollouts.py`, run with `~/lerobot/.venv` | `scripts/update_site.py` | yes |
| `tools/flux/prepare_base.py` | `scripts/upload_hf.py` uploads it with the FLUX model | yes |
| `oct_sep_setup.jpeg`, the rig photo | `scripts/annotate_setup.py` | no |

`ee/extract_episode_clips.py` and `ee/annotate_setup_v5.py`, in the table at the top, are named only in comments of `scripts/make_clips.py` and `scripts/annotate_setup.py`, as the scripts they follow; nothing reads them. Recordings, checkpoints, logs and rollout reports under `outputs/` and `data/` are read too and stay on the workstation and Hugging Face.

## Step 3: decisions for the person

Each is a choice that shapes the rest; none is made.

- **What moves.** Only the project's own code, or the whole fork with LeRobot's source and tests. The inventory gives the sizes.
- **How LeRobot is depended on.** A pinned upstream version plus the project's changes as patches or a small fork, or the full fork vendored here.
- **History.** Bring the old repository's commits along, or copy the files and cite the old repository's commit as the source.
- **Layout.** Where the code sits beside the site, for example `site/` and `robot/`, or the site stays at the root and code goes under named folders. Moving the site changes the deploy workflow and every path in these records.
- **Repository name.** This repository is called `vial-sort` and is published as a site at `/vial-sort/`. Holding all code here keeps that name and address.
- **The old documents.** Which of the working notes become topic records here, and which stay behind as history.

**Decided on 2026-12-05** by Sari Abdan:

| Question | Decision |
|---|---|
| What moves | The project's own code, reorganised by what it does, in this repository, and runnable from here. In their words: "i would want a restructuring of everything cuz ee is endeffector and i want teh files to be in a dir in which it would make sense and the whole thing wont be like a spaghetti, adn also i want teh files that would make this runnable! so u can do this in /vial-sort as a subdir inside so that i do a repo for both of em". LeRobot's own source and tests are not copied |
| How LeRobot is depended on | The exact fork the workstation runs: `lerebot` at commit `7f75b99a`, declared in `lab/pyproject.toml` |
| History | The files are copied, and `lerebot` at `7f75b99a` is cited as their source; its own history stays there |
| Layout | The site stays at the root; the code goes in `lab/`, in the layout below |
| Cluster job scripts | Included, with the cluster's account and host names in a local settings file that is never committed |
| Repository name | `vial-sort`, unchanged |
| The old documents | The 44 old working notes go to `lab/history/notes/`, marked historical. The documents still in use go with their code. The old media (alignment pictures, episode clips, presentation videos, 28 MB) stay in `lerebot`, cited, because nothing runs from them |

```
lab/
  README.md        setup, how to run, old path -> new path
  pyproject.toml + uv.lock   LeRobot pinned to lerebot@7f75b99a
  config/          cameras.json, calibration/
  rig/             ws_cams, ws_devices, teleop_ws.sh, home_arm, camera alignment
  quest/           Meta Quest teleoperation (was meta_quest/)
  recording/       record_*.sh, sort sheets and generators, relabel and paraphrase prompts,
                   dataset fixes, build_ws220
  training/        pi05/  flux/  isaac/  cluster/
  rollout/         rollout.sh menu, rollout_logged, pi05.sh, flux.sh, isaac.sh and the Isaac server
  evaluation/      assess_rollouts, vial_prompts, probes, the Isaac offline check
  publishing/      Hugging Face uploads and backups
  arm_lab/         the 3D arm viewer
  history/         thor/  isaac_sim/  robometer/  notes/   (the first campaign, as it was)
```

Datasets, recordings, checkpoints and logs stay in the workstation's `~/lerobot` and on Hugging Face; one setting, `LAB_DATA`, names that folder. The Isaac 0.5 environment is Perceptron's LeRobot (`perceptron-ai-inc/lerobot` at `7c129e7c`), installed in its own folder and documented, not copied.

## Step 4: move in slices

Each slice is one deliverable: the code, its record under `docs/topics/<topic>/`, its rows in the [capability map](../../CAPABILITY_MAP.md) and a worklog entry. A slice lands only when what it needs runs from this repository.

1. **Evaluation and scoring.** The evaluation sheets, the rollout assessment tool and what `scripts/build_data.py` reads. After it, the site's data rebuilds from one repository.
2. **Training.** Training scripts and configurations for π0.5, FLUX 3 Action and Isaac 0.5, with the cluster commands.
3. **Robot runtime.** Running a model on the arm, recording, the camera setup and calibration.
4. **Data collection.** Demonstration recording, the command wording and dataset preparation.
5. **Isaac.** The `isaac/` folder.
6. **Earlier campaigns.** The August Thor work, kept as history with its original commands and results.

The order puts first what removes the dependency of the site on a second checkout.

After the decisions of 2026-12-05 the slices follow the layout of `lab/`, in five landings:

| # | Landing | State |
|---|---|---|
| 0 | `lab/` with its guide `lab/lab.md`, its environment (`pyproject.toml`, `uv.lock`) and the data folder setting `LAB_DATA` | done 2026-12-05 |
| 1 | `evaluation/`, and the files the site reads: the recording sheets, `relabel_positions.py`, `robometer_runs.csv`, `eval_runs_v5.csv` | done 2026-12-05 |
| 2 | `config/`, `rig/` and `rollout/`, with the session upload in `publishing/` | done 2026-12-06 |
| 3 | `training/`, the cluster jobs with their settings kept out of Git | done 2026-12-06 |
| 4 | the rest of `recording/`, `quest/`, the rest of `publishing/`, `arm_lab/` and `history/` | done 2026-12-06 |

**Landing 0.** `uv sync` in `lab/` built `lab/.venv`, and `uv pip freeze` shows the same 180 packages at the same versions as the workstation's `~/lerobot/.venv`. Only LeRobot's line differs: the fork at `7f75b99a` instead of the local checkout. torch 2.11 sees the GPU, and the RealSense, NATTEN and Feetech packages import.

**Landing 1.** Ten files moved, each the same bytes as on the branch before its paths were changed: `assess_rollouts.py`, `vial_prompts.py` and the three probes into `lab/evaluation/`; `relabel_positions.py` and the two recording sheets into `lab/recording/`; `robometer_runs.csv` and `eval_runs_v5.csv` into `lab/history/`. `scripts/build_data.py` and `scripts/update_site.py` take them from `lab/`, and `update_site.py` runs the scorer with `lab/.venv`. Checks:

- The moved scorer and the original scored the recordings of 9 Nov, each into its own empty output folder. All 68 files they wrote, the reports and every take's frame strip, are the same byte for byte.
- `scripts/update_site.py --no-deploy`, run with `lab/.venv` in a clean copy of the repository, passed every step. Of what it writes, `src/data/`, `notes/` and `public/media/` came out as the repository holds them. The one exception is the list of model repositories in `src/data/datasets.json`, which no page reads: Hugging Face holds 21 now, the committed file 9.

**Landing 2.** 28 files moved on 2026-12-06:

- the camera map and the four calibration files into `lab/config/`;
- teleoperation, the device and camera lookup, driving the arm to its start pose and the camera alignment tools into `lab/rig/`;
- the rollout menu, the three launchers, the session log and the Isaac 0.5 server into `lab/rollout/`;
- the session upload into `lab/publishing/`, because the launchers run it after `/stop`.

The launchers take their code from `lab/` and work in the data folder, as they did in `~/lerobot`. Four Isaac files were copied from the workstation, not the branch: their changes of 2026-12-04 for five cameras came after the push. The files they were copied from match the SHA-256 that the [five-camera Lab note](../../experiments/2026-12-04-isaac-5cam-arm-test/isaac-5cam-arm-test.md) recorded for its offline check. Checks:

- From `lab/`, the arms, the five cameras and the depth stream resolve to the same devices as from `~/lerobot`, and the calibration files are the same bytes.
- Run dry, the π0.5 launcher prints the same command as the original, apart from where the code is. The menu lists the same runs, the five-camera checkpoint asks for all five cameras, and a dry run of the upload finds its session and its Hugging Face address.
- At the arm with Sari Abdan, on 2026-12-06: teleoperation worked, and the five-camera Isaac 0.5 Expert at 26,000 steps and Plain Bagel each ran a rollout without a recording. Both ran slower than usual, because another user's jobs held the GPU at 100% from 02:20:35, and the first tries met USB dropouts. Neither comes from the move; the [five-camera Lab note](../../experiments/2026-12-04-isaac-5cam-arm-test/isaac-5cam-arm-test.md#tries-on-6-december-before-the-test) has the details.

The Meta Quest teleoperation moves with landing 4. It needs the arm's 3D model, `SO101/` (31 MB, not on the branch), which the 3D arm viewer needs too, and its simulator needs the first campaign's `isaac/` folder.

The files the site's scripts read from the data folder stay there: the Robometer captures in `ee/robometer_runs/`, the recordings, logs and reports in `outputs/`, the datasets in `data/` and the rig photo.

**Landing 3.** 27 files moved on 2026-12-06:

- the training of π0.5, FLUX 3 Action and Isaac 0.5 into `lab/training/pi05/`, `flux/` and `isaac/`, with the training menu and the percentile pinning in `lab/training/`;
- the seven cluster jobs into `lab/training/cluster/`. They were left off the branch because they name the cluster's hosts; the copies name none, and the one script that needs the names reads them from `cluster.env`, which `.gitignore` keeps out;
- the Isaac 0.5 offline check into `lab/evaluation/isaac/`, from the workstation, matching the SHA-256 the five-camera Lab note recorded;
- the view of what FLUX 3 Action sees into `lab/rig/`.

Checks, without the GPU, which another user's jobs held:

- Run dry with Plain Bagel's recipe, the π0.5 `train.sh` prints the same training command as the original, apart from where the code is; so does the FLUX `train.sh` with the top-down camera on the 100. Neither created or rebuilt a dataset.
- The Isaac 0.5 launcher, the FLUX camera ablation and resume, and the training menu ran with stand-ins for `systemctl` and `systemd-run`: they would start the same jobs and write the same unit, apart from where the code is and the data folder they pass on.
- The percentile pinning, run dry, gives the original's output byte for byte. The other tools print their help; the Isaac 0.5 fine-tune loads in its environment and finds the GPU unlock in `lab/rollout/isaac/`.
- `progress_cluster.sh` with a stand-in for `ssh` fills in the host and GPU node from `cluster.env`. The cluster jobs pass `bash -n`; they were not run on the cluster.

`train.sh` rebuilds a trimmed dataset when the trimming script is newer than it, so the trimming script keeps its original date when it moves.

**Landing 4.** 197 files, 3.2 MB, moved on 2026-12-06, each keeping its source's modification time:

- recording, the sheet generators, the command rewriting, the dataset fixes and the build of the 220 into `lab/recording/`, and three files of the workstation only, the contrast sheet, its recording log and the 220's episode sources, into `lab/recording/sheets/`;
- the dataset and model uploads and backups into `lab/publishing/`;
- the Meta Quest teleoperation into `lab/quest/`, its README as `quest.md`, without its certificate and key, which it makes on its first run;
- the 3D arm viewer into `lab/arm_lab/`. The arm's 3D model, `SO101/` in `~/lerobot`, is the public model of `TheRobotStudio/SO-ARM100`, unchanged: its URDF and 13 meshes are the same bytes in every commit from `385e8d7c` to `141aea7b`. `lab/arm_lab/fetch_so101.sh` fetches it at `aec17bbc` and checks those files, so it is not committed;
- the first campaign into `lab/history/`, as it was, with [its guide](../../../lab/history/history.md); and the first FLUX 3 Action scripts into `lab/history/flux_five/`. In 10 history files a path in the workstation's checkout is written relative to it; in 33 files, and in the 3D viewer's `server.py`, the machines' local network addresses are written `<thor>` and `<workstation>` and login names `<user>`; a scratch file in an AI agent's session folder is written `/tmp/_frame.png`; one working note on connecting the Thor to the workstation stays in `~/lerobot`.

Left in `~/lerobot`: the media (`ee/align/`, `ee/episode_clips/`, `ee/presentation/`, the pictures and videos of `isaac/out/`), the Robometer checkout `ee/robometer/`, the working notes of November that the Lab notes cite with their SHA-256, the cluster notes, and the Isaac Sim server, which the Quest's simulator mode talks to.

Checks:

- Every shell file passes `bash -n`, every Python file compiles, and the scripts that have one print their help. Every path in `lab/` that the moved files name exists.
- The Quest's self-test, which needs no robot and no headset, passed with the fetched 3D model, and the fetch matched the workstation's copy.
- The two sheet generators, run into scratch folders, write the same sheets as the originals apart from the paths in the commands they print. `relabel_positions.py` reads a sheet given from the repository root.
- Not run: recording, the uploads and backups, the 3D viewer's server, the Quest on the arm and in the simulator, and the rerun of the 220's build. With every step present that rerun only checks, but it rewrites its list of episode sources, so it waits for Sari Abdan.

## Step 5: repoint and retire

- Replace the `~/lerobot` defaults in `scripts/*.py` with paths inside this repository.
- Point the "Code on GitHub" link in `src/lib/site.ts` at this repository. Done on 2026-12-06: it opens `lab/`.
- Correct the deploy workflow's comment and decide whether the workflow runs the checks.
- Rewrite `README.md` and the [project context](../../PROJECT_CONTEXT.md) for a repository that holds code and site.
- Decide what happens to `Cognitive-Software-Labs/lerebot`: archived with a pointer here, or deleted. Archiving or deleting it is the person's action. Sari Abdan made it private on 2026-12-06; whether it stays so is open.

## Risks

- A push to `main` here publishes the site. Code slices should not ride along with unfinished site changes.
- Large files: recordings and checkpoints must not enter Git history, where they stay even after deletion.
- Paths of the workstation and the cluster, and any token, must be removed or made configurable before code is public. `scripts/check_text.py` checks the built site for these, not source files.
