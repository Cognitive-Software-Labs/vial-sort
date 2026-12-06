<h1 align="center">Vial sort</h1>

<p align="center">
  <b>A 3D-printed robot arm that moves vials between two racks and a bin, as a written command asks.</b><br>
  The models learn from recorded demonstrations and are tested on the real arm.
</p>

<p align="center">
  <a href="https://cognitive-software-labs.github.io/vial-sort/"><b>Website</b></a> ·
  <a href="https://cognitive-software-labs.github.io/vial-sort/results/">Results</a> ·
  <a href="https://cognitive-software-labs.github.io/vial-sort/docs/">Documentation</a> ·
  <a href="https://huggingface.co/sari-abdan">Data and models on Hugging Face</a> ·
  <a href="lab/lab.md">The lab code</a>
</p>

<p align="center">
  <img src=".github/readme/rollout.gif" width="600" alt="The follower arm lifts a red vial out of the far rack, carries it across the table and lowers it into a slot of the near rack.">
  <br>
  <sub>Isaac 0.5 Expert after 21,000 training steps, 4 December 2026, told: “Move the vial from position 6 of the right rack to slot 1 of the left rack.” The model drives the arm alone. Twice real speed.</sub>
</p>

## Contents

1. [The task](#the-task)
2. [The rig](#the-rig)
3. [From demonstration to model](#from-demonstration-to-model)
4. [What the tests show](#what-the-tests-show)
5. [What is in this repository](#what-is-in-this-repository)
6. [Run the website](#run-the-website)
7. [Run the lab code](#run-the-lab-code)
8. [Documentation](#documentation)
9. [The first campaign](#the-first-campaign)
10. [Before changing anything](#before-changing-anything)

## The task

**One command names a vial and where it goes; the arm has to do exactly that move.**

There are two racks of six slots each, and a bin. A command names the slot the vial is in and the slot it goes to, for example *“Move the vial from position 6 of the right rack to slot 1 of the left rack.”* The documentation writes that move as `R6 → L1`. The vials are translucent plastic, red, cyan and green; the command names positions, never colours.

## The rig

**An SO-101 arm, five cameras and 220 demonstrations.**

<table>
  <tr>
    <td width="45%" valign="top">
      <img src="public/img/setup_current.webp" width="100%" alt="The current rig, labelled: the right, top-down, left-top and left-bottom cameras on stands and an arm above the table, the wrist camera on the follower arm, two racks with coloured vials, the bin, the follower arm on the left and the leader arm in the foreground.">
    </td>
    <td valign="top">
      <p>The SO-101 is a 3D-printed arm with six joints, built twice: the <b>leader</b>, which a person moves by hand, and the <b>follower</b>, which copies it and does the work.</p>
      <p>Five cameras watch the table: one overhead, two across it (one high, one near table level), one from the side and one on the gripper.</p>
      <p>
        <b>220</b> demonstrations<br>
        <b>48</b> different moves<br>
        <b>79</b> minutes of recording<br>
        <b>30</b> frames a second from each camera
      </p>
      <p><a href="https://cognitive-software-labs.github.io/vial-sort/datasets/">The data in full →</a></p>
    </td>
  </tr>
</table>

What the five cameras see:

<table>
  <tr>
    <td align="center"><img src="public/img/cams/top_down.webp" width="160" alt="The overhead camera's view of the table"><br><sub>Overhead</sub></td>
    <td align="center"><img src="public/img/cams/left_top.webp" width="160" alt="The view across the table"><br><sub>Across the table</sub></td>
    <td align="center"><img src="public/img/cams/left_bottom.webp" width="160" alt="The view across the table near table level"><br><sub>Near table level</sub></td>
    <td align="center"><img src="public/img/cams/right.webp" width="160" alt="The side camera's view of the table"><br><sub>From the side</sub></td>
    <td align="center"><img src="public/img/cams/wrist.webp" width="160" alt="The gripper camera's view"><br><sub>On the gripper</sub></td>
  </tr>
</table>

<p align="center">
  <img src=".github/readme/demonstration.gif" width="800" alt="One demonstration in five views at once: the overhead view on the left, the four other cameras on the right, while the arm moves a vial.">
  <br>
  <sub>One demonstration, seen by all five cameras at once. A person drives the leader arm; the follower copies it. Twice real speed.</sub>
</p>

## From demonstration to model

**Every model came out of the same loop: demonstrate, train, run on the arm, score.**

```mermaid
flowchart LR
  A["<b>Demonstrate</b><br/>a person moves the leader arm,<br/>five cameras record"] --> B["<b>Datasets</b><br/>on Hugging Face"]
  B --> C["<b>Train</b><br/>π0.5 · FLUX 3 Action · Isaac 0.5"]
  C --> D["<b>Run on the arm</b><br/>the model reads the cameras<br/>and drives the six joints"]
  D --> E["<b>Score</b><br/>from the operator's notes<br/>or the arm's motion"]
  E --> F["<b>Website</b><br/>results, videos, Lab notes"]
  D -.->|each rollout is recorded| B
```

Three kinds of model learn from the demonstrations: π0.5, FLUX 3 Action and Isaac 0.5. Each trained model has a name of its own, such as Plain Bagel or Isaac 0.5 Expert; the [Models page](https://cognitive-software-labs.github.io/vial-sort/models/) says what each started from, what it saw and its settings.

## What the tests show

**With demonstrations that vary the destination, the arm follows the command; slots never used as a destination are still open.**

1. **The first models read the destination off the picture.** The first 100 demonstrations were recorded one destination per sitting. A model trained on them reached for the vial the command named, but took where to put it from the camera images, which say which sitting a frame is from.
2. **The newer demonstrations make the command necessary.** In the 220, one layout is recorded three times, to three different destinations, so only the command can tell them apart. Trained on them, the models put the vial in the asked slot more often.
3. **What is not solved.** The models do much worse on the slots no demonstration used as a destination. The runs are development tests with few rollouts each, not a planned evaluation.

The [Results page](https://cognitive-software-labs.github.io/vial-sort/results/) has every model and checkpoint on the arm, slot by slot and move by move, with videos. The [Testing page](https://cognitive-software-labs.github.io/vial-sort/method/) says how a rollout is scored and what the numbers cannot say.

## What is in this repository

**The website, its data, the project's records and the code that drives the arm.**

```
vial-sort/
├── src/              the website (Astro): pages, components, charts
│   └── data/         the numbers on the pages, made by scripts/; never edited by hand
├── public/           the videos, posters and pictures the pages show
├── scripts/          builds the site's data and media from the recordings; checks the built pages
├── notes/            the operator's notes from each arm test, the source of the scores
├── models.yaml       what each model is
├── curation.yaml     which recordings the pages show
├── docs/             the project's records and the dated Lab notes, published as the documentation
├── lab/              the robot code: recording, training, running on the arm, scoring
└── .docs-kit/        the documentation kit, a Git submodule
```

Datasets, recordings and checkpoints are not in Git. They are on [Hugging Face](https://huggingface.co/sari-abdan) and in the workstation's data folder.

## Run the website

Needs Node.js 22.23.4 or later.

```sh
npm install
npm run dev      # http://localhost:4321/vial-sort/
npm run build    # writes dist/
```

Every push to `main` publishes the site and the documentation to GitHub Pages.

## Run the lab code

Needs Linux on x86-64, an NVIDIA GPU and [uv](https://docs.astral.sh/uv/).

```sh
cd lab && uv sync && cd ..            # builds lab/.venv with LeRobot and the pinned packages
bash lab/arm_lab/fetch_so101.sh        # fetches the arm's 3D model, once
```

`uv sync` installs LeRobot from the project's fork, `lerebot`, which is private: it needs a GitHub login with access to it.

Then, from the repository root:

```sh
bash lab/rig/teleop_ws.sh              # the leader arm drives the follower
bash lab/rollout/rollout.sh            # pick a model and a checkpoint, then run it on the arm
bash lab/training/train_menu.sh        # pick a model, a dataset and a recipe, then train
```

The code works in a data folder, `LAB_DATA`, which defaults to `~/lerobot`.

| Folder | What it does |
|---|---|
| [`lab/recording/`](lab/recording/) | Records demonstrations from a sheet of moves, writes their commands, fixes datasets |
| [`lab/training/`](lab/training/) | Trains π0.5, FLUX 3 Action and Isaac 0.5, on the workstation or the cluster |
| [`lab/rollout/`](lab/rollout/) | Runs a model on the arm and logs the session |
| [`lab/evaluation/`](lab/evaluation/) | Scores rollouts, tests checkpoints offline |
| [`lab/rig/`](lab/rig/), [`lab/config/`](lab/config/) | Teleoperation, cameras, calibration, the start pose |
| [`lab/publishing/`](lab/publishing/) | Uploads to Hugging Face and backups |
| [`lab/quest/`](lab/quest/quest.md) | Teleoperation with a Meta Quest headset |
| [`lab/arm_lab/`](lab/arm_lab/) | The arm in 3D in the browser |
| [`lab/history/`](lab/history/history.md) | The first campaign's files, as they were |

The [lab guide](lab/lab.md) has the full setup, every folder and the old path of every file.

## Documentation

**The records hold what is known and where each fact comes from; the website shows it.**

| Subject | Record |
|---|---|
| The task, the arm, the racks and the cameras | [Task and rig](docs/topics/task-and-rig/task-and-rig.md) |
| The recorded demonstrations and their commands | [Demonstrations](docs/topics/demonstrations/demonstrations.md) |
| Every model: what it started from, what it saw, its settings | [Models](docs/topics/models/models.md) |
| The training runs and the offline probes | [Training](docs/topics/training/training.md) |
| How a model is tested on the arm and scored | [Evaluation](docs/topics/evaluation/evaluation.md) |
| What came out, run by run | [Results](docs/topics/results/results.md) |
| Dated arm tests and retrains | [Lab notes](docs/experiments/experiments.md) |
| The website: how it is built and published | [Website](docs/topics/website/website.md) |

All of them, rendered: [the documentation site](https://cognitive-software-labs.github.io/vial-sort/docs/).

## The first campaign

**From June to early September 2026 the project ran on a different rig, with a Jetson Thor.**

<p align="center">
  <img src="public/img/setup_annotated.webp" width="640" alt="The first campaign's rig, labelled: the top and side cameras, the follower arm between two racks of coloured vials, the blue discard bin, and the leader arm in the foreground.">
</p>

It trained ACT, GR00T, π0 and π0.5, over five versions of its demonstrations. Its evaluation, datasets and report are on the [Previous work page](https://cognitive-software-labs.github.io/vial-sort/previous/), and its files are in [`lab/history/`](lab/history/history.md).

## Before changing anything

- The numbers on the pages come from `src/data/*.json`, which scripts generate. Do not edit those files by hand.
- [`docs/PROJECT_CONTEXT.md`](docs/PROJECT_CONTEXT.md) has the repository map and every command; the [website record](docs/topics/website/website.md) explains how the site is built and its conventions.
- [`AGENTS.md`](AGENTS.md) tells coding agents which rule to read before each kind of action. The rules come from the documentation kit in `.docs-kit/`, a Git submodule: run `git submodule update --init` after cloning.
