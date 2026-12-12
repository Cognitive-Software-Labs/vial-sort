# Lab notes

Dated records of arm tests and retrains, each written at the time of the session. They cover the work after the October pages of the website: demonstrations recorded so the destination comes from the command, two retrains of π0.5 and how each one did on the arm, and Isaac Apple, the five-camera Isaac fine-tune, against the two-camera one.

Newest first:

| Date | Note | What it records |
|---|---|---|
| 2026-12-04 | [Arm test: Isaac 0.5 Expert on five cameras, 26,000 steps](2026-12-04-isaac-5cam-arm-test/isaac-5cam-arm-test.md) | The five-camera fine-tune, Isaac Apple: the plan, the offline check and the test of 7 Dec against Isaac 0.5 Expert, 17 against 20 of 42 moves in the asked slot |
| 2026-11-09 | [Arm test: π0.5 A at 16000 steps, against B](2026-11-09-a16000-arm-test/a16000-arm-test.md) | A, trained from the pi05 base, on the same 31 moves as B; the probes and the camera check |
| 2026-11-08 | [Arm test: π0.5 B at 16000 steps](2026-11-08-b16000-arm-test/b16000-arm-test.md) | B at 16000 steps on the arm |
| 2026-11-07 | [Retraining π0.5 on a university cluster](2026-11-07-retrains-on-the-cluster/retrains-on-the-cluster.md) | The two full fine-tunes on the 220 demonstrations |
| 2026-11-04 | [Arm test: π0.5 B at 4000 steps](2026-11-04-b4000-arm-test/b4000-arm-test.md) | B at 4000 steps on the arm |

A and B are the names the notes use. The website calls A "Plain Bagel" and B "Mango Pudding"; each note states its models under its title.

## Where they came from

Until 2026-11-28 these four notes were pages of the public website, written as Markdown with YAML frontmatter under `src/pages/docs/` and shown at `/vial-sort/docs/<name>/`. They moved here unchanged in their body. The frontmatter became the opening of each file: the title, the date and description, the models, and the list "In short". Links between the notes now point at the files. The old addresses redirect to the new pages; `public/docs/<name>/index.html` holds each redirect.

On 2026-12-06 each note was compared line by line with its page before the move, and Sari Abdan accepted the result ("lab notes checked"). The text is the same, apart from three links that now point at the files, and a typo the pages already had, "it rollouts a" for "it takes a", corrected on 2026-12-04.

## What these records lack

A record of an experiment keeps its protocol, producing code, inputs and run output in its own folder, so that a claim can be checked again. These four hold the write-up. Since 2026-12-04 each also has a section "Inputs and run output" and a list, `inputs-and-run-output.sha256`, giving where each file the note rests on is on the workstation, in `~/lerobot`, and its SHA-256.

| Cited in the notes | State on 2026-12-04 |
|---|---|
| `ee/ROLLOUT_ws220_B16000_8nov.md`, `ee/CLUSTER_CLAUSTHAL.md` | On the workstation in `~/lerobot/ee/`, listed in the 8 Nov and 7 Nov folders. The cluster notes hold access details and stay out of this repository |
| `tools/assess_rollouts.py`, `tools/pin_quantiles.py` | On the workstation in `~/lerobot/tools/`. `assess_rollouts.py` changed on 25 Nov, after the notes; the version that ran is not kept |
| `outputs/pi05_full_vial-sort-ws220_canon_base16k/checkpoints/016000` and the two `…_ft012000…` checkpoints | On the workstation, and the same files as the Hugging Face models each note names |
| The session logs and recordings each note counts rollouts from | The recordings are on the workstation and the same files as on Hugging Face. The session logs and the scoring of each rollout are on the workstation only |

What is still missing:

- The files that exist only on the workstation are not in this repository: session logs, scoring, operator notes, job logs and code, from 0.16 MB to 2.8 MB of text per note. Sari Abdan decided on 2026-12-04 to keep them on the workstation; each note's list says where they are and how to check they are the same files.
- Some output was never kept, such as the probe logs that stayed on the cluster. Each note's section lists what.
- Some of the code that produced the run output changed later, so the lists hash today's files.

The notes are kept as written. Where their counts differ from the site's data, the records for [evaluation](../topics/evaluation/evaluation.md#where-sources-disagree) and [results](../topics/results/results.md#where-sources-disagree) say why. The [code migration](../topics/code-migration/code-migration.md#step-4-move-in-slices) brings the evaluation tools and sheets into this repository.

## Writing a new note

One folder per session, `docs/experiments/<date>-<subject>/`, with the note named after its subject. Read `.docs-kit/rules/experiments/workflow.md` before designing a session and `.docs-kit/rules/records.md` before writing it up. Add the note to the table above and register it in `docs/site/site.toml` so it has a stable address.

## Step back across experiments

The kit asks for a review across experiments after every third finished one ("Step back across experiments" in `.docs-kit/rules/experiments/workflow.md`): a fresh agent reads the capability map, the experiment records with their totals, the tooling tree and the worklog, changes nothing, and says which needs were solved more than once, what the person keeps doing by hand, and what the totals show.

Counted on 2026-12-07: five experiments are finished, the Lab notes of 4, 7, 8 and 9 Nov and the five-camera arm test, and none has been reviewed this way. Asked of Sari Abdan on 2026-12-07:

- **Question.** Run the review now, once this test has landed?
- **Recommendation.** Yes: one read-only review, whose findings go to Sari Abdan and into the [capability map](../CAPABILITY_MAP.md#seen-but-not-built), each with its decision open.
- **The case against.** Only the five-camera arm test records the totals the review reads; the four notes of November were written before the kit asked for them, so the review can say little about totals.
- **What waits.** Nothing is blocked. The capability map's list of needs seen but not built waits for it.

