# Capability map

This map lists what the project's tooling does, one need per row, so that a
need is solved once and found again. Read it before building tooling, a
harness or other supporting code. **Name the need first** and **The
capability map** in `.docs-kit/rules/engineering/code.md` say how to use it
and what each column holds.

The Imported by column is generated from Python imports; never type it.
`python .docs-kit/docsite.py capability-map --project .` rewrites it.

All scripts except `check_text.py`, `shoot.mjs` and `docs_figures/` read the data folder, the
workstation's `~/lerobot`, with its datasets, recordings and outputs. Since
2026-12-05 the project's own code moves into `lab/`, one folder at a time
([`lab/lab.md`](../lab/lab.md)); the rows below for `lab/` were run there.

## Capabilities

| Need | Code | State | Imported by |
|---|---|---|---|
| Turn evaluation sheets, training logs and rollout reports into the JSON the pages read | [`scripts/build_data.py`](../scripts/build_data.py) | exists | no Python imports |
| Count the 220-demonstration set per move and per recording batch | [`scripts/build_ws220.py`](../scripts/build_ws220.py) | exists | no Python imports |
| Turn the operator's notes from an arm test into the yaml a model is scored from | [`scripts/notes_to_yaml.py`](../scripts/notes_to_yaml.py) | exists | no Python imports |
| Cut the site's videos and posters from the recordings and record their size and timing | [`scripts/make_clips.py`](../scripts/make_clips.py) | exists | no Python imports |
| One frame from each of the five cameras at the same instant | [`scripts/make_cams.py`](../scripts/make_cams.py) | exists | no Python imports |
| Label the photo of the rig | [`scripts/annotate_setup.py`](../scripts/annotate_setup.py) | exists | no Python imports |
| Draw the documentation pages' figures from the site's data and check the numbers they state, built on Sari Abdan's decision of 2026-12-12 with the approved rebuild of the documentation: "the diagrams that can are editable like u can see this model and its loss graph" | [`scripts/docs_figures/`](../scripts/docs_figures/) | exists | no Python imports |
| Run the whole path from notes to a rebuilt, published site with the checks between | [`scripts/update_site.py`](../scripts/update_site.py) | exists | no Python imports |
| Publish checkpoints and robot sessions to Hugging Face | [`scripts/upload_hf.py`](../scripts/upload_hf.py) | exists | no Python imports |
| Catch glued words and leaked private paths in the built pages | [`scripts/check_text.py`](../scripts/check_text.py) | exists | no Python imports |
| Screenshot the built site in light and dark, desktop and phone width, and report console errors and sideways scroll | [`scripts/shoot.mjs`](../scripts/shoot.mjs) | exists | not scanned: no Python code |
| Score each recorded rollout from the arm's motion: where it grasped and let go, and whether that was what the command asked | [`lab/evaluation/assess_rollouts.py`](../lab/evaluation/assess_rollouts.py) | exists | `lab/evaluation/probes/` |
| Turn a command into the move it names, and a move into its command | [`lab/evaluation/vial_prompts.py`](../lab/evaluation/vial_prompts.py) | exists | `lab/evaluation/assess_rollouts.py`, `lab/evaluation/probes/`, `lab/publishing/upload_session.py`, `lab/rollout/rollout_logged.py`, `scripts/build_data.py` |
| Test a π0.5 checkpoint offline: whether it leaves home, reads the slot digits, and follows the command rather than the scene | [`lab/evaluation/probes/`](../lab/evaluation/probes/) | exists | no Python imports |
| Test an Isaac 0.5 checkpoint offline on the 8 demonstrations set aside from training: its first second of actions against the recorded ones | [`lab/evaluation/isaac/`](../lab/evaluation/isaac/) | exists | no Python imports |
| Read a recording sheet, and rewrite a recorded dataset's commands from it | [`lab/recording/relabel_positions.py`](../lab/recording/relabel_positions.py) | exists | `lab/evaluation/assess_rollouts.py`, `lab/evaluation/probes/`, `lab/recording/build_ws220.py`, `lab/recording/relabel_prompts.py`, `scripts/build_data.py` |
| Record a dataset on the workstation rig with the leader arm, the five cameras and the depth stream | [`lab/recording/record_ws.sh`](../lab/recording/record_ws.sh) | exists | not scanned: no Python code |
| Record the 220's first demonstrations one run of five at a time, walking the recording sheet | [`lab/recording/record_sort_ws.sh`](../lab/recording/record_sort_ws.sh) | exists | not scanned: no Python code |
| Record the contrast demonstrations one layout of three at a time, walking their sheet, and log each run | [`lab/recording/record_contrast.sh`](../lab/recording/record_contrast.sh) | exists | not scanned: no Python code |
| Write the recording sheet of the workstation's demonstrations, the same every time | [`lab/recording/gen_sort_sheet_ws.py`](../lab/recording/gen_sort_sheet_ws.py) | exists | no Python imports |
| Write the recording sheet of the contrast demonstrations, the same every time | [`lab/recording/gen_sort_sheet_contrast.py`](../lab/recording/gen_sort_sheet_contrast.py) | exists | no Python imports |
| Find where the bin was in each block of demonstrations, from the recorded video, and note it in the sheet | [`lab/recording/bin_frames.py`](../lab/recording/bin_frames.py) | exists | no Python imports |
| Copy a dataset with every command rewritten from the sheet as one sentence per move | [`lab/recording/relabel_prompts.py`](../lab/recording/relabel_prompts.py) | exists | no Python imports |
| Rewrite a dataset's commands in other words, so a model cannot key on one wording | [`lab/recording/paraphrase_tasks.py`](../lab/recording/paraphrase_tasks.py) | exists | no Python imports |
| Copy a dataset without some episodes, videos hard-linked | [`lab/recording/drop_episodes.py`](../lab/recording/drop_episodes.py) | exists | no Python imports |
| Copy a dataset with the idle start and the return home of every episode cut off | [`lab/recording/trim_idle.py`](../lab/recording/trim_idle.py) | exists | no Python imports |
| Rebuild the per-episode index rows that a killed recording never wrote | [`lab/recording/rebuild_episode_index.py`](../lab/recording/rebuild_episode_index.py) | exists | no Python imports |
| Rebuild the footer of a parquet file whose writer died before closing it | [`lab/recording/repair_parquet_footer.py`](../lab/recording/repair_parquet_footer.py) | exists | no Python imports |
| Build the training sets from the recordings, ending with the 220 and its trimmed copy, with checks at each step | [`lab/recording/build_ws220.py`](../lab/recording/build_ws220.py) | exists | no Python imports |
| Start the build of the 220 with the lab environment, in the data folder | [`lab/recording/build_ws220.sh`](../lab/recording/build_ws220.sh) | exists | not scanned: no Python code |
| Record which move each demonstration was | [`lab/recording/sheets/`](../lab/recording/sheets/) | exists | not scanned: no Python code |
| Drive the follower arm from the leader arm, with the cameras on screen | [`lab/rig/teleop_ws.sh`](../lab/rig/teleop_ws.sh) | exists | not scanned: no Python code |
| Find the arms' serial ports, the cameras and the calibration, whatever order the USB devices came up in | [`lab/rig/ws_devices.sh`](../lab/rig/ws_devices.sh) | exists | not scanned: no Python code |
| Resolve each named camera to its device by its physical identity, and pin it again after its cable moves | [`lab/rig/ws_cams.py`](../lab/rig/ws_cams.py) | exists | `lab/rig/cam_align.py` |
| List every arm and camera attached, with the identity the device lookup matches on | [`lab/rig/ws_scan.sh`](../lab/rig/ws_scan.sh) | exists | not scanned: no Python code |
| Drive the follower to the pose the demonstrations start from, or only report how far it is from it | [`lab/rig/home_arm.py`](../lab/rig/home_arm.py) | exists | no Python imports |
| Measure how far a camera has moved since the training data was recorded, live while it is adjusted | [`lab/rig/cam_align.py`](../lab/rig/cam_align.py) | exists | no Python imports |
| Show a camera's live picture beside a recorded first frame in the browser, to put the camera back | [`lab/rig/cam_realign_web.py`](../lab/rig/cam_realign_web.py) | exists | no Python imports |
| The browser page of the camera realignment view | [`lab/rig/cam_realign_web.html`](../lab/rig/cam_realign_web.html) | exists | not scanned: no Python code |
| Show exactly the picture FLUX 3 Action gets from the cameras, live or from a recorded episode | [`lab/rig/flux_view.py`](../lab/rig/flux_view.py) | exists | no Python imports |
| Pick a trained model and checkpoint from numbered lists and run it on the arm | [`lab/rollout/rollout.sh`](../lab/rollout/rollout.sh) | exists | not scanned: no Python code |
| List the checkpoints that can run on the rig, and start the chosen one with its family's launcher | [`lab/rollout/rollout_menu.py`](../lab/rollout/rollout_menu.py) | exists | no Python imports |
| Run a π0.5 checkpoint on the arm in a logged session, and upload the recording when it ends | [`lab/rollout/pi05.sh`](../lab/rollout/pi05.sh) | exists | not scanned: no Python code |
| Run a FLUX 3 Action checkpoint on the arm in a logged session | [`lab/rollout/flux.sh`](../lab/rollout/flux.sh) | exists | not scanned: no Python code |
| Run an Isaac 0.5 checkpoint on the arm in a logged session, and upload the recording when it ends | [`lab/rollout/isaac.sh`](../lab/rollout/isaac.sh) | exists | not scanned: no Python code |
| Log what a robot session does: its settings, every command, take and note, and its console | [`lab/rollout/rollout_logged.py`](../lab/rollout/rollout_logged.py) | exists | no Python imports |
| Serve Isaac 0.5's actions from its own environment to a robot session in ours | [`lab/rollout/isaac/`](../lab/rollout/isaac/) | exists | no Python imports |
| Publish a recorded robot session to Hugging Face with a card that links the model's other sessions | [`lab/publishing/upload_session.py`](../lab/publishing/upload_session.py) | exists | no Python imports |
| Upload a local dataset to Hugging Face, private unless asked otherwise | [`lab/publishing/push_hf.sh`](../lab/publishing/push_hf.sh) | exists | not scanned: no Python code |
| Back up a checkpoint's weights to a private Hugging Face repository with a card, and get them back | [`lab/publishing/backup_model_hf.py`](../lab/publishing/backup_model_hf.py) | exists | no Python imports |
| The backups of 3 Dec 2026: the checkpoints that had no copy on Hugging Face | [`lab/publishing/backup_models_3dec.sh`](../lab/publishing/backup_models_3dec.sh) | exists | not scanned: no Python code |
| Put the trained part of each Isaac 0.5 Expert checkpoint on Hugging Face, one private repository each | [`lab/publishing/hf_publish_expert.py`](../lab/publishing/hf_publish_expert.py) | exists | no Python imports |
| The Quest teleoperation as a Python package: how to run it is in its guide | [`lab/quest/__init__.py`](../lab/quest/__init__.py) | exists | no Python imports |
| How to set up and run the Meta Quest teleoperation, recording and simulator mode | [`lab/quest/quest.md`](../lab/quest/quest.md) | exists | not scanned: no Python code |
| The Quest's own parts: the WebXR bridge to the headset, the clutch, filters and joint limits, and the teleoperator | [`lab/quest/quest/`](../lab/quest/quest/) | exists | `lab/quest/common.py`, `lab/quest/record.py`, `lab/quest/selftest.py`, `lab/quest/selftest_sim.py`, `lab/quest/teleoperate.py`, `lab/quest/teleoperate_sim.py` |
| What the Quest scripts share: the devices, the arm's 3D model and the control loop | [`lab/quest/common.py`](../lab/quest/common.py) | exists | `lab/quest/record.py`, `lab/quest/selftest.py`, `lab/quest/selftest_sim.py`, `lab/quest/teleoperate.py`, `lab/quest/teleoperate_sim.py` |
| Drive the follower arm with a Meta Quest controller | [`lab/quest/teleoperate.py`](../lab/quest/teleoperate.py) | exists | no Python imports |
| Record a dataset while driving the arm with a Meta Quest | [`lab/quest/record.py`](../lab/quest/record.py) | exists | no Python imports |
| Start the Quest teleoperation with the rig's devices | [`lab/quest/run_teleop.sh`](../lab/quest/run_teleop.sh) | exists | not scanned: no Python code |
| Start a Quest recording with the rig's devices | [`lab/quest/run_record.sh`](../lab/quest/run_record.sh) | exists | not scanned: no Python code |
| Let the headset reach the workstation over USB instead of Wi-Fi | [`lab/quest/quest_adb.sh`](../lab/quest/quest_adb.sh) | exists | not scanned: no Python code |
| Check the whole Quest path with a synthetic headset: no robot, no browser, no motors | [`lab/quest/selftest.py`](../lab/quest/selftest.py) | exists | no Python imports |
| Drive the simulated arm in Isaac Sim with the Quest instead of the real one | [`lab/quest/sim.py`](../lab/quest/sim.py) | exists | `lab/quest/selftest_sim.py`, `lab/quest/teleoperate_sim.py` |
| Practise with the simulated arm: the Quest drives Isaac Sim | [`lab/quest/teleoperate_sim.py`](../lab/quest/teleoperate_sim.py) | exists | no Python imports |
| Check the Quest to Isaac Sim chain with a synthetic headset | [`lab/quest/selftest_sim.py`](../lab/quest/selftest_sim.py) | exists | no Python imports |
| Serve the 3D arm viewer: the SO-101 model, FLUX 3 Action's view of the joints, and the real arm's pose | [`lab/arm_lab/server.py`](../lab/arm_lab/server.py) | exists | no Python imports |
| The 3D arm viewer's page, with the vendored three.js | [`lab/arm_lab/static/`](../lab/arm_lab/static/) | exists | not scanned: no Python code |
| Fetch the arm's 3D model at a fixed commit of its public repository, and check it | [`lab/arm_lab/fetch_so101.sh`](../lab/arm_lab/fetch_so101.sh) | exists | not scanned: no Python code |
| Pick a model, a dataset folder and a recipe, check them, and start the training as a systemd unit | [`lab/training/train_menu.py`](../lab/training/train_menu.py) | exists | no Python imports |
| Start the training menu with the lab environment | [`lab/training/train_menu.sh`](../lab/training/train_menu.sh) | exists | not scanned: no Python code |
| Train π0.5 on a dataset, full fine-tune: camera subset, idle trim, the swap that hides the operator at the start, progress, stopping at a step | [`lab/training/pi05/`](../lab/training/pi05/) | exists | no Python imports |
| Train a FLUX 3 Action adapter: the base normalised with the dataset's ranges, the camera ablation and resuming a run | [`lab/training/flux/`](../lab/training/flux/) | exists | no Python imports |
| Fine-tune Isaac 0.5's action expert on the workstation, and convert datasets, camera packages and trained experts for it | [`lab/training/isaac/`](../lab/training/isaac/) | exists | no Python imports |
| Set a dataset's or checkpoint's percentiles to a reference's, so a model keeps the joint ranges it learned | [`lab/training/pin_quantiles.py`](../lab/training/pin_quantiles.py) | exists | no Python imports |
| Run the π0.5 and Isaac 0.5 trainings and the probes on the university cluster, in chained 12-hour jobs, and follow them from the workstation | [`lab/training/cluster/`](../lab/training/cluster/) | exists | not scanned: no Python code |

## Seen but not built

- A check in the deploy workflow that the built pages pass `scripts/check_text.py`. Seen 2026-11-28 while documenting the build: the workflow builds and publishes without it. No decision yet.
- Record one camera of the rig at its full resolution beside a robot session, with wall-clock times, so a take can be cut from it later. Seen 2026-12-04 for the hero video: the session recordings hold every camera at 640 × 480. Sari Abdan chose to record the hero this way. Built as the minimum: one `ffmpeg` command in the [website record](topics/website/website.md#hero-video), not a tool.
