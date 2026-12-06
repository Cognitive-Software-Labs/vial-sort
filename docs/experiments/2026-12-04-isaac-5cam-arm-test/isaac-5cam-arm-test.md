# Arm test: Isaac 0.5 Expert on five cameras, 26,000 steps

Dated 2026-12-04. The plan of the first arm test of the five-camera fine-tune, written before the session, and its offline check.

Models in this note: the five-camera fine-tune of Isaac 0.5 Expert (run `isaac_expert_ws212_5cam_b12_26000`, trained 27 to 29 Nov), which has no website name yet; Isaac 0.5 Expert, the two-camera fine-tune at 21,000 steps, as the baseline.

## The plan

Agreed with Sari Abdan on 2026-12-04: "yes 5 cam 26000, go ahead".

- **Question.** Does reading all five cameras help the arm? The two-camera model put the vial in the asked slot in 20 of 42 moves. It went to slots 1, 3 and 6 in 11 of 12 and to slot 2 in 9 of 10, but to slots 4 and 5 in 0 of 20 (`notes/I_21000.txt`).
- **Kind.** An exploratory investigation: a comparison move by move, with no pass mark fixed before the run.
- **Decision it informs.** Whether further Isaac work starts from the five-camera fine-tune or the two-camera one, and whether the five-camera rollout path works on the arm.
- **Baseline.** Isaac 0.5 Expert at 21,000 steps on 25 to 27 Nov, the same 42 moves.
- **Workload.** The 42 moves of the two-camera test, in the same order and the same eight blocks, from `notes/I5_26000.txt`; sync mode, 30 of each 60 actions run before the next chunk, at most 60 s a rollout. Scored from the operator's notes, as the two-camera test was. Run with `RUN_DIR=outputs/isaac_expert_ws212_5cam_b12_26000 bash lab/rollout/isaac.sh 26000` from the repository root; until 2026-12-06 the same code ran as `tools/isaac/rollout.sh` in `~/lerobot`.
- **Budget.** One session at the arm, about one and a half to two hours, with nothing else on the GPU.
- **Stopping.** After the 42 moves. Earlier if the arm moves unsafely, or if the first block of five gives no grasp at all; then back to the offline check.
- **Not counted.** The hero video is filmed after the test from two or three rollouts of the two-camera model, run without a recording ([website record](../../topics/website/website.md#hero-video)). They are not part of this test.

## What changed in the rollout

Until 2026-12-04 the Isaac rollout sent the model two cameras, `wrist` into Isaac's `top` slot and `top_down` into `side`, as the two-camera fine-tune reads them. The five-camera fine-tune reads `top`, `side`, `left_top`, `left_bottom` and `right`, in that order (`camera_order` in its `config.json`). Five files under `tools/isaac/` in `~/lerobot` now take the cameras from the checkpoint's own `camera_order`:

- `isaac_remote/proxy.py` writes the list;
- `isaac_remote/configuration_isaac_remote.py` holds it;
- `isaac_remote/modeling_isaac_remote.py` sends a frame for every slot;
- `isaac_server.py` checks the slots against the checkpoint and feeds them all;
- `offline_check.py` feeds them all too.

Since 2026-12-06 the first four are in `lab/rollout/isaac/`, the same files apart from paths; `offline_check.py` followed the same day, to `lab/evaluation/isaac/`, the same file apart from paths. For the two-camera checkpoints the list is `top`, `side`, as before. All five cameras resolve on the rig at 640 × 480 and 30 frames a second, as in the recordings the model trained on.

## The offline check, before the arm

Run on 2026-12-04 from 17:32 to 17:41 on the workstation's GPU, with nothing else on it. `tools/isaac/offline_check.py` gave each checkpoint 76 moments from the 8 demonstrations set aside from training, one every 2 s, and compared its first second of predicted actions with the recorded ones. The two-camera checkpoint ran again first, to show the new code gives it the same predictions as on 25 Nov.

| Checkpoint | Image slots | Mean error over the first second | Holding still instead | Gripper moved the right way | Time per chunk |
|---|---|---|---|---|---|
| Two cameras, 21,000 steps, run again | 2 | 2.79° | 5.2° | 19 of 21 | 456 ms |
| Five cameras, 13,000 steps | 5 | 2.94° | 5.2° | 19 of 21 | 604 ms |
| Five cameras, 26,000 steps | 5 | 2.83° | 5.2° | 19 of 21 | 601 ms |

- The two-camera checkpoint's predictions are the same as on 25 Nov to the last digit: the largest difference in a first action is 0.0°, over all 76 moments (`outputs/isaac/offline_ft_021000.json` against the run of 4 Dec).
- The five-camera checkpoint at 26,000 steps is as close to the demonstrations as the two-camera one, and no closer. This check measures the first second of the move, not where the vial goes, so it does not answer the question; the arm does.
- Five cameras make each chunk about a third slower to predict, 601 ms against 456 ms. In sync mode the arm waits that long for each new chunk.
- The rollout's own path was checked the same way. The same 76 moments went through the stand-in policy and `isaac_server.py`, as on the arm, and gave the same predictions as the offline check: the largest difference in a first action is 0.0°, and the mean error 2.83° both ways.

Files in [`offline-check/`](offline-check/):

- the four results, as JSON;
- `run_offline.sh`, which ran the three offline checks;
- `remote_check.py`, which ran the stand-in check;
- `code.sha256`, the SHA-256 of the rollout files of `~/lerobot` that ran.

## Tries on 6 December, before the test

On 2026-12-06, from 02:08 to 02:22, Sari Abdan started the five-camera model at 26,000 steps on the arm four times without a recording, to check the rollout code moved into `lab/` ([code migration, landing 2](../../topics/code-migration/code-migration.md#step-4-move-in-slices)). None of these rollouts is part of the test. Their session logs are under `outputs/isaac_rollouts/_sessions/norec_026000_20261206_*` in `~/lerobot`.

- **USB dropouts.** At 02:10:42 the follower stopped answering mid-rollout (`Failed to sync read 'Present_Position'`), and at 02:10:54 both arms and two cameras reconnected on the USB. The next try could not open the follower's port. The third stopped when the wrist camera failed to read, and at 02:14:48 two cameras reconnected. These are the symptoms of the USB problem of 4 Nov ([task and rig](../../topics/task-and-rig/task-and-rig.md#wiring-incidents-recorded-in-the-lab-notes)). The times of the reconnections are those of the device files; the kernel log was not readable.
- **A shared GPU.** On a free GPU a chunk took 612 to 628 ms, as in the offline check. The fourth try ran 9 chunks of 3.2 s each, so the arm moved at 7.2 actions a second instead of 30: five jobs of another user started on the GPU at 02:20:35, 10 s after the server was ready, and held it at 100%. A Plain Bagel rollout run after it was slowed too, to 13.8 actions a second.

So the test needs the GPU to itself, as the budget says, and the USB checked first. The `loaded in …, 0.0 GiB on the GPU` line of the server's log says 0.0 GiB for the two-camera sessions as well, which ran at 457 to 490 ms a chunk, so it does not show where the model ran.

Total after attempt 1: 1 attempt, 1 usable result, 57 lines of supporting code (the two scripts) and 94 changed lines in `tools/isaac/`, no tests, none of the person's minutes at the arm.
