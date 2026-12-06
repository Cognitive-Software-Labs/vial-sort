# The first campaign's files

These are the files of the first campaign: the Jetson Thor rig, from June to early September 2026, with ACT, GR00T, π0 and π0.5 (versions 1 to 5). They come from `Cognitive-Software-Labs/lerebot`, commit `7f75b99a`, and are copied as they were, except for paths in 10 files and addresses in 33. A path in the workstation's checkout is written relative to it, without the folder it sits in. The machines' local network addresses are written `<thor>` and `<workstation>`, and a login name before them `<user>`; to run a command, put in the machine's address. In `thor/annotate_scene_v5.py` a scratch file in an AI agent's session folder is written `/tmp/_frame.png`. The originals are in `~/lerobot`.

So they still name the old places: `ee/`, `isaac/`, `SO101/`, `data/` and `outputs/` inside `~/lerobot`, and some name full paths of the machines they ran on. Most of them also need the Thor rig. They are here to be read; to run one, run it from a `~/lerobot` checkout of `lerebot` on that rig.

| Folder | What it holds | Was |
|---|---|---|
| `thor/` | The Thor rig's scripts: recording, training, the model server (`vla_server.py`) and rollouts, dataset conversion and merging, camera tools, the v5 sheet generator (`gen_sort_sheet.py`), the report's v5 figures; `eval_runs_v5.csv`, which the website reads | `ee/` |
| `notes/` | 40 working notes and tables of `ee/` | `ee/*.md`, `*.txt`, `*.csv`, `ee/boss_slides/slides.md` |
| `notes/docs/` | The write-ups of the LaTeX report, its figure lists, and the script that draws its π0.5 architecture figure (`plot_architecture.py`) | `docs/sections/`, `docs/claude_pi05_robometer_integration.md`, `docs/imgs/`, `docs/imgs_links/`, `ee/plot_architecture.py` |
| `robometer/` | Scoring recordings with Robometer: the server, the batch scorer, the scoreboard and the demonstrations' scores; `robometer_runs.csv`, which the website reads | `ee/robometer_*.py`, `ee/assess_robometer.py`, `ee/demo_scores.jsonl`, `ee/robometer_runs.csv` |
| `isaac_sim/` | The Isaac Sim work of July 2026: the scene, the sim server and client, teleoperation and evaluation in the simulator, and the GR00T v4 evaluation records | `isaac/` |
| `flux_five/` | Not the Thor rig: the first FLUX 3 Action scripts on the workstation, from late September and early October (Flux five), training and running on the arm. `lab/training/flux/train.sh` and `lab/rollout/flux.sh` replaced them | `ee/train_flux.sh`, `ee/rollout_flux.sh` |

Two files have new names, because this repository has one `README.md`: `isaac/README.md` is `isaac_sim/isaac_sim.md`, and `docs/imgs/README.md` is `notes/docs/imgs/imgs.md`.

Left in `lerebot` and `~/lerobot`: the media (the alignment pictures in `ee/align/`, `ee/episode_clips/`, the videos in `ee/presentation/`, and the pictures and rollout videos in `isaac/out/`) the Robometer checkout `ee/robometer/`, which was never on the branch, and the note on connecting the Thor to the workstation, `ee/CONNECT_THOR.txt`.

One file here is still used: the Quest's simulator mode, `lab/quest/sim.py`, imports `isaac_sim/sim_client.py`. The sim server it talks to runs from `~/lerobot/isaac/`.
