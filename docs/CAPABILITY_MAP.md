# Capability map

This map lists what the project's tooling does, one need per row, so that a
need is solved once and found again. Read it before building tooling, a
harness or other supporting code. **Name the need first** and **The
capability map** in `.docs-kit/rules/engineering/code.md` say how to use it
and what each column holds.

The Imported by column is generated from Python imports; never type it.
`python .docs-kit/docsite.py capability-map --project .` rewrites it.

All scripts except `check_text.py` and `shoot.mjs` read the data folder, the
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
| Run the whole path from notes to a rebuilt, published site with the checks between | [`scripts/update_site.py`](../scripts/update_site.py) | exists | no Python imports |
| Publish checkpoints and robot sessions to Hugging Face | [`scripts/upload_hf.py`](../scripts/upload_hf.py) | exists | no Python imports |
| Catch glued words and leaked private paths in the built pages | [`scripts/check_text.py`](../scripts/check_text.py) | exists | no Python imports |
| Screenshot the built site in light and dark, desktop and phone width, and report console errors and sideways scroll | [`scripts/shoot.mjs`](../scripts/shoot.mjs) | exists | not scanned: no Python code |
| Score each recorded rollout from the arm's motion: where it grasped and let go, and whether that was what the command asked | [`lab/evaluation/assess_rollouts.py`](../lab/evaluation/assess_rollouts.py) | exists | `lab/evaluation/probes/` |
| Turn a command into the move it names, and a move into its command | [`lab/evaluation/vial_prompts.py`](../lab/evaluation/vial_prompts.py) | exists | `lab/evaluation/assess_rollouts.py`, `lab/evaluation/probes/`, `lab/publishing/upload_session.py`, `lab/rollout/rollout_logged.py`, `scripts/build_data.py` |
| Test a π0.5 checkpoint offline: whether it leaves home, reads the slot digits, and follows the command rather than the scene | [`lab/evaluation/probes/`](../lab/evaluation/probes/) | exists | no Python imports |
| Read a recording sheet, and rewrite a recorded dataset's commands from it | [`lab/recording/relabel_positions.py`](../lab/recording/relabel_positions.py) | exists | `lab/evaluation/assess_rollouts.py`, `lab/evaluation/probes/`, `scripts/build_data.py` |
| Record which move each demonstration was | [`lab/recording/sheets/`](../lab/recording/sheets/) | exists | not scanned: no Python code |
| Drive the follower arm from the leader arm, with the cameras on screen | [`lab/rig/teleop_ws.sh`](../lab/rig/teleop_ws.sh) | exists | not scanned: no Python code |
| Find the arms' serial ports, the cameras and the calibration, whatever order the USB devices came up in | [`lab/rig/ws_devices.sh`](../lab/rig/ws_devices.sh) | exists | not scanned: no Python code |
| Resolve each named camera to its device by its physical identity, and pin it again after its cable moves | [`lab/rig/ws_cams.py`](../lab/rig/ws_cams.py) | exists | `lab/rig/cam_align.py` |
| List every arm and camera attached, with the identity the device lookup matches on | [`lab/rig/ws_scan.sh`](../lab/rig/ws_scan.sh) | exists | not scanned: no Python code |
| Drive the follower to the pose the demonstrations start from, or only report how far it is from it | [`lab/rig/home_arm.py`](../lab/rig/home_arm.py) | exists | no Python imports |
| Measure how far a camera has moved since the training data was recorded, live while it is adjusted | [`lab/rig/cam_align.py`](../lab/rig/cam_align.py) | exists | no Python imports |
| Show a camera's live picture beside a recorded first frame in the browser, to put the camera back | [`lab/rig/cam_realign_web.py`](../lab/rig/cam_realign_web.py) | exists | no Python imports |
| The browser page of the camera realignment view | [`lab/rig/cam_realign_web.html`](../lab/rig/cam_realign_web.html) | exists | not scanned: no Python code |
| Pick a trained model and checkpoint from numbered lists and run it on the arm | [`lab/rollout/rollout.sh`](../lab/rollout/rollout.sh) | exists | not scanned: no Python code |
| List the checkpoints that can run on the rig, and start the chosen one with its family's launcher | [`lab/rollout/rollout_menu.py`](../lab/rollout/rollout_menu.py) | exists | no Python imports |
| Run a π0.5 checkpoint on the arm in a logged session, and upload the recording when it ends | [`lab/rollout/pi05.sh`](../lab/rollout/pi05.sh) | exists | not scanned: no Python code |
| Run a FLUX 3 Action checkpoint on the arm in a logged session | [`lab/rollout/flux.sh`](../lab/rollout/flux.sh) | exists | not scanned: no Python code |
| Run an Isaac 0.5 checkpoint on the arm in a logged session, and upload the recording when it ends | [`lab/rollout/isaac.sh`](../lab/rollout/isaac.sh) | exists | not scanned: no Python code |
| Log what a robot session does: its settings, every command, take and note, and its console | [`lab/rollout/rollout_logged.py`](../lab/rollout/rollout_logged.py) | exists | no Python imports |
| Serve Isaac 0.5's actions from its own environment to a robot session in ours | [`lab/rollout/isaac/`](../lab/rollout/isaac/) | exists | no Python imports |
| Publish a recorded robot session to Hugging Face with a card that links the model's other sessions | [`lab/publishing/upload_session.py`](../lab/publishing/upload_session.py) | exists | no Python imports |

## Seen but not built

- A check in the deploy workflow that the built pages pass `scripts/check_text.py`. Seen 2026-11-28 while documenting the build: the workflow builds and publishes without it. No decision yet.
- Record one camera of the rig at its full resolution beside a robot session, with wall-clock times, so a take can be cut from it later. Seen 2026-12-04 for the hero video: the session recordings hold every camera at 640 × 480. Sari Abdan chose to record the hero this way. Built as the minimum: one `ffmpeg` command in the [website record](topics/website/website.md#hero-video), not a tool.
