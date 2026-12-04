# Retraining π0.5 on a university cluster, 6–7 Nov

Dated 2026-11-07. Two full fine-tunes on the 220 contrastive demonstrations, one from the earlier checkpoint and one from the pi05 base, trained side by side on two 80 GB A100 GPUs in 12-hour jobs.

Models in this note, by the name the website uses: Plain Bagel (called "A" here); Mango Pudding (called "B" here).

## In short

- Two full fine-tunes of π0.5 on the same 220 demonstrations, 16,000 steps each: B from the 12k checkpoint of the 100-demonstration run, A from the public pi05_base.
- Both finished at a loss of about 0.009.
- Both use the original normalisation percentiles, pinned for all six joints.
- 4.8 seconds per step on one 80 GB A100; each run took two chained 12-hour jobs.
- The offline probes were flat across checkpoints, so none beat the final one.

## Session
## The two runs

Both train every weight of π0.5 on the same 220 demonstrations (113,010 frames after the idle start and end are trimmed), with the operator-free starts, batch 16, 16,000 steps (2.3 passes over the data) and a checkpoint every 1,000 steps. The image colour and shift augmentations are the same as before.

| run | starts from | learning rate | started | finished |
|---|---|---|---|---|
| **B** | the 12k checkpoint of the earlier 100-demonstration run | 1e-5 | Fri 6 Nov, 13:41 | Sat 7 Nov, 11:18 |
| **A** | the public `pi05_base` | 2.5e-5 | Sat 7 Nov, 01:34 | Sat 7 Nov, 23:10 |

Both finished at a loss of about 0.009 (0.085 and 0.099 after 100 steps). Loss says how well the model fits the recorded actions, not how it behaves on the arm; the arm tests are on the other pages in this section.

## The normalisation fix

B had first been trained for 4,000 steps on the merged dataset and lost its grasp on the arm. State and action are scaled by the 1st and 99th percentile of the training data, and merging datasets had widened the gripper range from 37.4° to 50.8°. A fine-tune inherits the scale of the model it starts from, so every gripper command came out about 36% too wide. Both runs here use the original percentiles, pinned in the dataset before training, for all six joints. The details are in the 4 Nov arm test.

## Running it on the cluster

- **GPUs:** the account may use only the A100 nodes, two 80 GB cards. Both were used at once, one per run. A pi05 full fine-tune peaks at about 38 GiB at batch 16, so it fits with room to spare.
- **12-hour jobs:** each job saves a checkpoint, works out whether the next one would still fit in its time limit, and if not stops and hands over to a job it queued beforehand, which resumes from the last checkpoint. B took two jobs (steps 0 to 8,000, then 8,000 to 16,000) and so did A. A chained test with 40 steps was run first.
- **Speed:** 4.8 seconds per step on one A100, limited by the GPU rather than by loading data, so the two runs did not slow each other down.
- **Memory:** the default AdamW update briefly needs an extra copy of the weights (about 37 GiB at any batch size). The fused AdamW implementation does the same arithmetic without it, which is why it was switched on.
- **Video decoding:** the cluster has no FFmpeg libraries for torchcodec, so frames are decoded with PyAV. The frames are the same.
- **Offline checks:** after training, three probes ran on checkpoints 8,000 and 10,000 to 16,000 of both runs, on the cluster, in about 80 minutes each. They were flat across checkpoints, so none beat the final one.

## Reading list

- [Arm test, 4 Nov: B at 4000 steps](../2026-11-04-b4000-arm-test/b4000-arm-test.md)
- [Arm test, 8–9 Nov: B at 16000 steps](../2026-11-08-b16000-arm-test/b16000-arm-test.md)
- [Arm test, 9 Nov: A at 16000 steps, against B](../2026-11-09-a16000-arm-test/a16000-arm-test.md)

## Data and models on Hugging Face

- [`vial-sort-slots-220`](https://huggingface.co/datasets/sari-abdan/vial-sort-slots-220): the 220 demonstrations both runs trained on
- [`vial-sort-contrast-51`](https://huggingface.co/datasets/sari-abdan/vial-sort-contrast-51) and [`vial-sort-contrast-99-depth`](https://huggingface.co/datasets/sari-abdan/vial-sort-contrast-99-depth): the 150 new demonstrations on their own, the second sitting with depth
- [`vial-sort-pi05-ws220-a-16000`](https://huggingface.co/sari-abdan/vial-sort-pi05-ws220-a-16000) (A) and [`vial-sort-pi05-ws220-b-16000`](https://huggingface.co/sari-abdan/vial-sort-pi05-ws220-b-16000) (B)


## Inputs and run output

Added on 2026-12-04. Everything above is as written on 7 Nov.

The files this note rests on are on the workstation, in its `~/lerobot` checkout; none of them is in this repository. [`inputs-and-run-output.sha256`](inputs-and-run-output.sha256), in this folder, lists the 77 files with their SHA-256 as read on 2026-12-04. To check them, run `sha256sum -c` with that list from `~/lerobot`.

| What | Where, in `~/lerobot` | On Hugging Face |
|---|---|---|
| B at 16,000 steps (Mango Pudding) | `outputs/pi05_full_vial-sort-ws220_canon_ft012000_v2/checkpoints/016000/pretrained_model` | [`sari-abdan/vial-sort-pi05-ws220-b-16000`](https://huggingface.co/sari-abdan/vial-sort-pi05-ws220-b-16000) |
| A at 16,000 steps (Plain Bagel) | `outputs/pi05_full_vial-sort-ws220_canon_base16k/checkpoints/016000/pretrained_model` | [`sari-abdan/vial-sort-pi05-ws220-a-16000`](https://huggingface.co/sari-abdan/vial-sort-pi05-ws220-a-16000) |
| B's starting point, base12k at 12,000 steps | `outputs/pi05_full_vial-sort-ws100_canon_base12k/checkpoints/012000/pretrained_model` | [`sari-abdan/vial-sort-pi05-ws100-canon-12000`](https://huggingface.co/sari-abdan/vial-sort-pi05-ws100-canon-12000). A started from the public `lerobot/pi05_base`, which is not listed |
| The training data | `data/vial-sort-ws220_canon_trim/`: its statistics, pinned on 5 Nov, and its list of commands are in the list; it is the trimmed copy of `data/vial-sort-ws220_canon` | The trimmed copy is not. Its parent is the same 336 files as [`sari-abdan/vial-sort-slots-220`](https://huggingface.co/datasets/sari-abdan/vial-sort-slots-220) |
| The rollouts whose start frames replace the operator in training | `outputs/pi05_rollouts/007000_20261016_122204`, `012000_20261019_132219` and `009000_20261019_152150`, rollouts where π0.5 sat at home | `sari-abdan/rollout_pi05_<session>`, one dataset each |
| The job logs, copied from the cluster on 10 Nov | `outputs/cluster_logs/slurm-pi05-b-37157.out` and `-37256.out` (B), `slurm-pi05-a-37335.out` and `-37336.out` (A) | No |
| The cluster notes | `ee/CLUSTER_CLAUSTHAL.md` | No |
| Code | `tools/pi05/`: `train.sh`, `train_noop.py`, `noop_start.py`, `slurm_train_a.sbatch`, `slurm_train_b.sbatch`, `slurm_probes.sbatch`, `progress_cluster.sh` and `probe_*.py`; `tools/build_ws220.py` and `.sh`; `outputs/_memtest/memtest.py` | No |

Checked on 2026-12-04:

- Every model and recording file in the table is the same file as on Hugging Face, by SHA-256. Hugging Face adds only its own `README.md`, `.gitattributes` and, for models, `NOTICE`. The same holds for the 220 demonstrations and the three rollouts.
- The job logs agree with the run times, speed and memory above. Each run logged 21.5 hours of training steps, with a median of 4.81 seconds a step and a peak of 37.84 GB (`mem_gb` in the log). The start and finish times in the table add about 7 minutes to that, for starting the first job and handing over to the second.
- `tools/pi05/noop_start.py` changed on 25 Nov, after these runs. The version that trained is not kept, so the list holds today's file.

Not on the workstation: the logs of each run's job chain and of the 40-step test jobs, the probe logs, the memory test's output (only its table in the cluster notes), and checkpoints 1,000 to 15,000 of both runs. They were left on the cluster or not kept. "The offline probes were flat across checkpoints" rests on the probe logs.

The files that exist only on the workstation stay there: Sari Abdan decided on 2026-12-04 not to copy them into this repository. The list above names them and lets anyone on the workstation check they are still the same files.
