# Arm test: Isaac 0.5 Expert on five cameras, 26,000 steps

Dated 2026-12-04; the test ran on 2026-12-07. The plan of the first arm test of the five-camera fine-tune, written before the session, its offline check and the test: the vial ended in the asked slot in 17 of 42 moves, against 20 of 42 for the two-camera model, so five cameras did not help on these moves.

Models in this note, by the name the website uses: Isaac Apple, the five-camera fine-tune (run `isaac_expert_ws212_5cam_b12_26000`, trained 27 to 29 Nov), called "the five-camera fine-tune" here and "I5 26000" in its notes; it was named on 2026-12-07, after the test ([models record](../../topics/models/models.md#isaac-apple)). Isaac 0.5 Expert, the two-camera fine-tune at 21,000 steps, as the baseline.

## In short

Added on 2026-12-07, after the test. The sections before [the test](#the-test-7-december) are as written before it.

- The vial ended in the asked slot in 17 of 42 moves; with the two-camera model, on the same moves, in 20.
- Three moves differ, all in the two-camera model's favour and all to a trained slot: #7 R1 → L3 and #22 L4 → R1, where the vial fell in front of the asked slot, and #40 R6 → L3, put in L2.
- To slot 2 in 9 of 10, and to slots 4 and 5 in 0 of 20, the same as the two-camera model. The vial never went to slot 5.
- It picked up the right vial in 40 of 42; twice it never picked the vial up.
- Five cameras make each chunk slower to predict, 0.62 s against 0.46 to 0.48 s, so the arm runs at about 18.5 actions a second against about 20.5.
- The five-camera rollout path works on the arm: 43 rollouts with all five cameras, and no error in the session logs.
- Further Isaac work starts from the two-camera model ([what it shows](#what-it-shows)).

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

## The test, 7 December

Run by Sari Abdan at the arm from 14:43 to 15:57, in three sessions, with `RUN_DIR=outputs/isaac_expert_ws212_5cam_b12_26000 bash lab/rollout/isaac.sh 26000` from the repository root at commit `760d5ad`: sync mode, 30 of each 60 actions run before the next chunk, at most 60 s a rollout, the 42 moves in the order of `notes/I5_26000.txt`. There were 43 rollouts: the 42 moves and one restart.

| Session | Time | Moves | Rollouts | GPU | Time per chunk: median (range) | Arm, actions a second (range over the rollouts) |
|---|---|---|---|---|---|---|
| `026000_20261207_144308` | 14:43 to 14:57 | 1 to 5 | 5 | shared with another user's simulation | 1,000 ms (611 to 1,356) | 13.7 to 16.8 |
| `026000_20261207_150423` | 15:04 to 15:38 | 6 to 30 | 26, one of them a restart | free | 623 ms (606 to 652) | 18.1 to 18.6 |
| `026000_20261207_154114` | 15:41 to 15:57 | 31 to 42 | 12 | free | 627 ms (601 to 649) | 18.4 to 18.6 |

The times per chunk are the `chunk` lines of each session's `isaac_server.log`; the arm's rate is the "effective cadence" of each rollout in its `console.log`. Read the same way, the four counted sessions of the two-camera test, 25 to 27 Nov, ran at 457 to 477 ms a chunk and 20.5 to 20.8 actions a second, as medians per session.

### What happened

- **Block 1 ran on a shared GPU**, against the budget. At 14:36 another user's simulation was using the GPU at 50 to 66%; the session started at 14:43, and at 14:53 the simulation was still running. Each chunk took about 1.0 s instead of 0.62 s, and the arm ran at 13.7 to 16.8 actions a second. Three of the five moves ended in the asked slot, as with the two-camera model. Whether the slower arm changed any of the five outcomes is not known. From block 2 the GPU was free, in Sari Abdan's words before the second session "the gpu is free now", and the chunk times match the offline check's 601 ms.
- **Three sessions, not one.** Each `/stop` ends a session and uploads its recording. Sari Abdan stopped after block 1, as the agent running the test had told them to, wrongly: one session can hold all eight blocks. They stopped again after block 6.
- **A restart before #12.** After #11 the operator typed `/go R3 L6`, which is #17, instead of #12's `L3 R6`, on the scene set up for #12, with no vial at R3 (session 2, rollout 6). They set the scene up again and ran L3 → R6 (rollout 7). Line 12 of the notes says so: "success (restart: typed R3 L6 by mistake, no vial at R3)". The rollout is left out as a restart, like the restarts of earlier tests. Until 2026-12-07, `scripts/notes_to_yaml.py` and `scripts/build_data.py` took a restart only of the note's own move; they now also take another move when the note says "(restart: …)".
- **Pasted notes.** At 15:06:41 and 15:44:27 the notes file was pasted into the running session. Its first line went in as a `/go` without a move, which started nothing, and the other lines were logged as notes on the rollout before, #6 and #32. The score is read from `notes/I5_26000.txt`, not from these lines, and no page shows them.
- **`/reset` twice.** After #4 and #7, and once before the restarted #12, the operator sent `/reset` twice in a row. A second `/reset` moves the arm home again and starts no rollout.
- **The stopping rules.** In block 1 the arm picked up the vial in 4 of 5 moves and moved safely, so the test went on. The check after block 4 in the notes file, stop at 3 or fewer of the 16 moves to slots 2, 4 and 5 in the asked slot, read 6 of 16.
- **The hero video** was filmed on 4 Dec, after this plan was written and before the test, from the two-camera model ([website record](../../topics/website/website.md#hero-video)). It is not part of this test.

### The 42 moves, in the operator's words

From `notes/I5_26000.txt` and, for the two-camera model, `notes/I_21000.txt`. "success" is a move whose vial ended in the asked slot.

| # | Move | Five cameras, 7 Dec | Two cameras, 25 to 27 Nov |
|---|---|---|---|
| 1 | L1 → R2 | success | success |
| 2 | L1 → R3 | success | success |
| 3 | L1 → R4 | put in R2 | put in R3 |
| 4 | L1 → R5 | didn't grasp | wrong vial (took L3), put in R4 |
| 5 | L1 → R2 | success | success |
| 6 | R1 → L2 | success | success |
| 7 | R1 → L3 | missed drop in front of L3 | success |
| 8 | R1 → L4 | missed drop in front of L2 | missed drop (dropped in front of L3) |
| 9 | R1 → L5 | put in L3 | put in L3 |
| 10 | R1 → L2 | success | success |
| 11 | L3 → R2 | success | success |
| 12 | L3 → R6 | success (restart: typed R3 L6 by mistake, no vial at R3) | success |
| 13 | L3 → R4 | put in R3 | missed drop in front of R3 |
| 14 | L3 → R5 | put in R4 | missed drop in front of R4 |
| 15 | L3 → R4 | put in R3 | missed drop in front of R3 |
| 16 | R3 → L2 | success | success |
| 17 | R3 → L6 | success | success |
| 18 | R3 → L4 | put in L2 | put in L3 |
| 19 | R3 → L5 | put in L3 | put in L3 |
| 20 | R3 → L4 | put in L2 | put in L3 |
| 21 | L4 → R2 | success | success |
| 22 | L4 → R1 | missed drop in front of R1 | success |
| 23 | L4 → R4 | put in R3 | dropped behind R4 |
| 24 | L4 → R5 | missed drop in front of R3 | missed drop in front of R3 |
| 25 | L4 → R5 | put in R3 | put in R3 |
| 26 | R4 → L2 | success | success |
| 27 | R4 → L1 | success | success |
| 28 | R4 → L4 | put in L3 | put in L3 |
| 29 | R4 → L5 | put in L3 | put in L3 |
| 30 | R4 → L5 | put in L3 | put in L4 |
| 31 | L6 → R2 | missed drop in front of R2 | missed drop in front of R2 |
| 32 | L6 → R1 | success | success |
| 33 | L6 → R4 | missed drop in front of R3 | missed drop in front of R3 |
| 34 | L6 → R3 | missed drop in front of R3 | missed drop in front of R3 |
| 35 | L6 → R5 | put in R4 | missed drop in front of R3 |
| 36 | L6 → R6 | success | success |
| 37 | R6 → L2 | success | success |
| 38 | R6 → L1 | success | success |
| 39 | R6 → L4 | didn't grasp | put in L3 |
| 40 | R6 → L3 | put in L2 | success |
| 41 | R6 → L5 | put in L3 | dropped behind L4 |
| 42 | R6 → L6 | success | success |

### Tally

| Outcome, from the notes | Five cameras | Two cameras |
|---|---|---|
| In the asked slot | 17 | 20 |
| Fell in front of or behind the asked slot | 4: #7, #22, #31, #34 | 3: #23, #31, #34 |
| Fell in front of or behind another slot | 3: #8, #24, #33 | 8: #8, #13, #14, #15, #24, #33, #35, #41 |
| Put in another slot | 16 | 10 |
| Never picked the vial up | 2: #4, #39 | 0 |
| Picked up another vial | 0 | 1: #4, put in R4 |
| All | 42 | 42 |

| Asked slot | Moves | Five cameras: in the asked slot | Two cameras |
|---|---|---|---|
| 1, 3 and 6, the trained ones | 12 | 8 | 11 |
| 2 | 10 | 9 | 9 |
| 4 and 5 | 20 | 0 | 0 |
| All, the right vial picked up | 42 | 40 | 41 |

Where the vial ended when slot 4 or 5 was asked, counting a vial that fell in front of or behind a slot at that slot:

| Ended at | Five cameras | Two cameras |
|---|---|---|
| Slot 3 | 12 | 15 |
| Slot 2 | 4, all asked for slot 4: #3, #8, #18, #20 | 0 |
| Slot 4 | 2, both asked for slot 5: #14, #35 | 5: three times asked for slot 5 (#14, #30, #41), once behind the asked R4 (#23), once the wrong vial (#4) |
| Slot 5 | 0 | 0 |
| Never picked up | 2: #4, #39 | 0 |

The site's score of a run is the mean, over the 12 rack slots, of the share of moves to that slot that ended in it (`src/lib/score.ts`). For the five-camera model it is 67% on the trained slots, 30% on the held-out ones and 48% in all; for the two-camera model 92%, 30% and 61%. Read from `src/data/results.json` on 2026-12-07, 61% is the highest of the 23 runs on the site.

### What it shows

An exploratory comparison with no pass mark, read on 2026-12-07.

- **Five cameras did not help on these moves**: 17 of 42 against 20 of 42. The three moves that differ all go the two-camera model's way. Three is too few to call five cameras worse: if both models were equally good, all three going the same way would happen one time in four.
- **Slots 4 and 5 stay out of reach.** Neither model put the vial in slot 4 or 5 once in 20 moves, and seeing all five cameras did not change that. Asked for slot 4, the five-camera model went to slot 2 four times, which the two-camera model never did.
- **Its misses are more often in another slot.** 16 against 10 put in another slot; 7 against 11 fell in front of or behind a slot.
- **Five cameras cost time.** 0.62 s a chunk against 0.46 to 0.48 s, so the arm moves at about 18.5 actions a second against about 20.5.

What it answers, from [the plan](#the-plan):

- **Further Isaac work starts from the two-camera model.** Sari Abdan approved this reading with the plan to put the test on the site, on 2026-12-07. Its weakness: 42 moves, of which three differ.
- **The five-camera rollout path works on the arm.** All 43 rollouts ran with the five cameras, without an error in the session logs, at about 18.5 actions a second on a free GPU.

### Caveats

- One rollout of each move for each model, on different days: 25 to 27 Nov and 7 Dec. Whether the cameras or the light changed in between was not checked.
- Block 1 ran on a shared GPU, with the arm slower than in the rest of the test.
- The score is one person's notes, as in every noted test ([evaluation record](../../topics/evaluation/evaluation.md#from-the-operators-notes)).

### Next

- Further Isaac work starts from the two-camera model. For both models, slots 4 and 5 are the open problem.
- The Hugging Face cards of the three recordings name no model: `lab/publishing/upload_session.py`, which writes them, does not recognise the path of an Isaac checkpoint.

## Data and model

- The model: [`sari-abdan/vial-sort-isaac05-ws212-5cam-expert-26000`](https://huggingface.co/sari-abdan/vial-sort-isaac05-ws212-5cam-expert-26000) (Isaac Apple on the site), the trained part only
- What it trained on: [`sari-abdan/vial-sort-slots-220`](https://huggingface.co/datasets/sari-abdan/vial-sort-slots-220), minus 8 set aside for the offline check
- The recordings of the test: [`rollout_isaac_026000_20261207_144308`](https://huggingface.co/datasets/sari-abdan/rollout_isaac_026000_20261207_144308), [`rollout_isaac_026000_20261207_150423`](https://huggingface.co/datasets/sari-abdan/rollout_isaac_026000_20261207_150423) and [`rollout_isaac_026000_20261207_154114`](https://huggingface.co/datasets/sari-abdan/rollout_isaac_026000_20261207_154114), public

## Inputs and run output

Added on 2026-12-07.

[`inputs-and-run-output.sha256`](inputs-and-run-output.sha256), in this folder, lists the 104 files of the test on the workstation, in its `~/lerobot` checkout, with their SHA-256 as read on 2026-12-07. To check them, run `sha256sum -c` with that list from `~/lerobot`.

| What | Where, in `~/lerobot` | On Hugging Face |
|---|---|---|
| The checkpoint, Isaac Apple | `outputs/isaac_expert_ws212_5cam_b12_26000/checkpoints/026000/pretrained_model`: 44 files, 68 GB | Its 27 files besides the 17 weight shards are the same files, under `pretrained_model/` of the model. The shards hold the whole model; Hugging Face keeps the trained part, `expert.safetensors` |
| The recordings | `outputs/isaac_rollouts/026000_20261207_144308`, `…_150423` and `…_154114` | The same files, in the three datasets above |
| The session logs | `outputs/isaac_rollouts/_sessions/`, under the same three names: 27 files, 1.2 MB. Copied into this folder, [`session-logs/`](session-logs/), on 2026-12-09 | No |
| The operator's notes | In this repository: `notes/I5_26000.txt`, matched to the recordings in `notes/I5_26000.yaml`; the baseline's are `notes/I_21000.txt` | No |
| The rollout code | In this repository: `lab/rollout/isaac.sh`, `lab/rollout/isaac/` and the calibration in `lab/config/calibration/`, at commit `760d5ad`, the commit checked out when the test ran. `lab/` has not changed since | No |

"The same files" was checked on 2026-12-07: by SHA-256 for the files Hugging Face stores with Git LFS, and by Git's blob id for the small ones. Hugging Face adds only its own `README.md` and `.gitattributes`.

### The session logs in this folder

The session logs are run output: the session times, the chunk times, the arm's rate and the restart above rest on them. Sari Abdan chose on 2026-12-09 to keep a copy here, in their words: "how long for a and b if we wanna put the logs?". [`session-logs/`](session-logs/) holds the 27 files of the three sessions, 1.1 MB, with 15 lines changed for privacy: in 12, a path on the workstation is written relative to its folder (`~/lerobot/`, the repository, or `<isaac>/` for the folder of Isaac's starting packages), and in 3, the `host` of `session.json` is written `<workstation>`. Every other line is the same as in the originals, whose SHA-256 are in `inputs-and-run-output.sha256`. Known weakness: the copies do not match those hashes; compare them line by line instead.

Total after attempt 2: 2 attempts, 2 usable results; supporting code: the 57 lines and 94 changed lines of attempt 1, and 22 changed lines in `scripts/notes_to_yaml.py` and `scripts/build_data.py` to score this test (the added and removed lines of `git diff -U0 760d5ad e97a6c3 -- scripts/notes_to_yaml.py scripts/build_data.py` in the hunks for the restart and the run), no tests; 74 minutes of the person's time at the arm, from the first session's start at 14:43 to the last one's end at 15:57, by the session logs. The time spent filling in the notes and answering in chat is not recorded.
