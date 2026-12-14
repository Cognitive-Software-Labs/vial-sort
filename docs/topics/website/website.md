# The website

## Scope

This record owns how the public site is built, where its numbers come from, the conventions its pages follow, and how it is published. It also owns the [known defects](#known-defects) of the website, of the scripts that feed it and of the documentation site published beside it. Terms that are named in more than one way are in the [development conventions](../../development/conventions.md#terms). It does not own the experiments themselves: what was trained and tested is reported on the site's pages and in the [Lab notes](../../experiments/experiments.md).

## How the site is built

The site is static. Astro 7 turns the `.astro` pages under `src/pages/` into HTML at build time; there is no server at runtime. `astro build` wrote 12 pages on 2026-11-28, after the Lab notes moved to the documentation. The base path is `/vial-sort`, set in `astro.config.mjs`, so every internal address goes through `url()` in `src/lib/site.ts`.

There is no theme and no UI library. The look comes from `src/styles/global.css` and the scoped styles of each component. The only visual dependencies are the Archivo font, Observable Plot and D3 for charts, and KaTeX for formulas.

Astro 7 processes Markdown with its own processor: `markdown.rehypePlugins` in the configuration is rejected unless `@astrojs/markdown-remark` is installed. The site has no Markdown pages since 2026-11-28, so this matters only if one is added again.

## Where the numbers come from

Every number on the site is computed when the data is built, from the project's evaluation sheet, training logs and robot recordings. None is typed into a page.

1. The operator writes one line per move at the robot into `notes/<name>.txt`.
2. `scripts/notes_to_yaml.py` turns each notes file into the yaml a model is scored from.
3. `scripts/build_data.py` reads those, the training logs and the rollout reports from the `~/lerobot` checkout and writes `src/data/*.json`.
4. `scripts/make_clips.py` cuts the videos and posters named in `curation.yaml` into `public/media/` and writes `src/data/media.json`.
5. The pages import the JSON and render it.
6. Since 2026-12-12, `scripts/docs_figures` draws the documentation site's figures from the same `src/data/*.json` into `docs/site/fragments/`, checks each number they print against the data, and checks the page sentences it lists. Since 2026-12-13 it also reads records: a date, phrase or quote a figure prints from a record, such as on the Overview pages How the project got here and Who decided what, and why, is checked word for word in that record, and the record is listed as the figure's input in the manifest; a sentence the new data no longer gives is a warning, not a stop. `--check` compares without writing.

`scripts/update_site.py` runs these steps in order with checks between them and, unless told otherwise, pushes to `main`, with the redrawn `docs/site/fragments/`. `src/data/*.json` and `public/media/` are tracked, because the deploy builds from what is in Git and regenerates nothing.

That is the planned route, but Sari Abdan has not published with it. In their words of 2026-12-06: "this is the plan but i didnt use the .py till now and i used the py once but it didnt work idk why". Its five publishing runs, three on 2026-11-24 and two on 2026-11-27, were started from Claude Code sessions, and the one data update since, on 2026-12-04, was committed by hand from one. No log or chat records Sari Abdan's run, so why it failed is not known. On 2026-11-27 they asked for its commands, to publish Isaac 0.5 Expert's notes, and until that model was added to `models.yaml` that afternoon the script stopped with the wrong reason ([known defects](#the-site-script-stops-on-notes-for-a-model-the-site-lacks)).

A change to a number is therefore made in the notes, the yaml or a script, never in `src/data/`. The Windows development machine has no `~/lerobot` checkout, so the data cannot be rebuilt there; layout and text work can be.

The score of a run is defined once, in `src/lib/score.ts` (`scoreRun`): the mean over the 12 rack slots of the share of rollouts that ended in the asked slot. The Testing page (`src/pages/method.astro`) explains it for readers.

Sari Abdan asked for this path from notes to site on 2026-11-24, in their words: "how about we do a pipeline". Known weakness: it runs only on the workstation, where the recordings are, and stops on notes for a model the site does not have yet ([known defects](#the-site-script-stops-on-notes-for-a-model-the-site-lacks)).

## Page conventions

The site is read in a browser pane of about 1024×768. A page is judged by what fits on one screen there, so the pages prefer tabs, rows and folded detail to stacked sections. Layout changes are checked at 1024×768, at a wide width and at phone width.

- **Panel pages** (Results, Data, Models, Training, Testing): a list or picker on the left and a tabbed view on the right. Classes `.panel-page`, `.panel-head`, `.tabstrip`, `.panel-split` in `global.css`.
- **Tabs**: any element with `data-tabset` holds buttons with `data-t` and panels with `data-p`; the script in `src/layouts/Base.astro` switches them and keeps the tab in the address. `data-tabset="quiet"` leaves the address alone.
- **Points and steps**: `.points` for parallel statements (`pass`, `fail`, `quiet` set the top edge) and `.flow` for a sequence. A long paragraph becomes one of these or a figure, without dropping content; where no structure fits, sentences stay.
- **Vials**: `src/components/SlotVials.astro` draws one glass tube per rack slot, filled to the share of rollouts that got through, on a rack tray. Its size comes from the page through `--vw`, `--vh`, `--vgap` and `--vbin`. Runs are rows, never columns.
- **Rollout videos**: `src/components/Clip.astro` is a card with the outcome and the asked move on one line, the video, the rack diagram and the note. The full-screen control is a corner icon, styled as `.fs` in `global.css` and added to every video by the script in `Base.astro`. The Results page shows at most two cards per row.
- **First paint**: the document gets the class `js` in the head. Elements a script will hide carry `data-init-off`, and a view that a script fills carries `data-await`; the script removes both once it has drawn. Without this a page first shows every row.
- **The home page** keeps its hero and tells the story in numbered chapters (`src/components/Chapter.astro`). The hero fits one screen at 1024×768.
- **Starting state**: the Results page opens on the run with the highest score (`topRunKey` in `src/lib/score.ts`). The home page's "In short" band and its chapter 04 clips describe the run of the model named by `headline` in `curation.yaml`, its sync run without EMA weights at the most steps: since 2026-12-07 Isaac 0.5 Expert · 21k · sync, called "the best-scoring model so far". Sari Abdan approved this on 2026-12-07, when the newer Isaac Apple scored lower, 48% against 61%. Without the key the band describes the run with the latest test day, called "the newest model". `scripts/build_data.py` stops when a run of 20 rollouts or more scores higher than the headline run, so the words stay true; a run with fewer is not checked.

On 2026-12-12 Sari Abdan chose to leave the website as it is and to rebuild the documentation site instead, in their words: the website is "more than perfect" ([who the documentation is for](../../PROJECT_CONTEXT.md#project-choices)).

## Publishing

`.github/workflows/deploy.yml` runs on every push to `main`. It builds the website with Node 24 into `dist/`, builds and strictly lints this documentation with Python 3.12, exports it with `docsite.py publish`, copies the export into `dist/docs/` and publishes `dist/` to GitHub Pages.

| Address | What is there |
|---|---|
| `https://cognitive-software-labs.github.io/vial-sort/` | The website |
| `…/vial-sort/docs/` | This documentation; every file under `docs/` is public, by the owner's decision of 2026-11-28 ("its public is fine"), which Sari Abdan confirmed on 2026-12-06 ("docs can also be public") |
| `…/vial-sort/docs/lab-notes.html` | The Lab notes |
| `…/vial-sort/docs/<old name>/` | Redirects from the four Lab-note addresses used until 2026-11-28, kept in `public/docs/` |

A failing documentation lint therefore stops the publication of the website too.

The local dev server (`npm run dev`) serves only the website: `/vial-sort/docs/` exists only in a built and merged `dist/`. The [project context](../../PROJECT_CONTEXT.md#the-combined-site) has the commands.

## Hero video

The video at the top of the home page is too low in resolution and needs replacing. Decided by the project owner on 2026-11-28, in their words: "the res of the hero video si terrible and need to be replaced". Replaced on 2026-12-04, on Sari Abdan's choices below:

| Property | Since 2026-12-04 |
|---|---|
| File | `public/media/hero.mp4`, 8,259,268 bytes, 25.0 s; poster `public/media/hero.jpg` at 11.1 s |
| Frame size | 1,920 × 1,080 px, the whole frame of the camera, nothing blurred |
| Source | the first 25 s of `outputs/hero_capture/right_1080p_20261204_180508.mkv` in `~/lerobot`, chosen by Sari Abdan: the first of three takes of R6 → L1 by the two-camera Isaac 0.5 Expert at 21,000 steps, from the lift to the arm holding still over L1 |
| Rack animation | grasp at 0.5 s and release at 10.5 s, read off the video: the vial is in L1 at about 10 s and the gripper opens by 11 s |
| Encoding | H.264 at CRF 23, by `scripts/make_clips.py` from the `hero` entry of `curation.yaml` |

At 1,024 × 768 the page shows it 533 px wide, at 1,920 × 1,080 770 px, on a phone 358 px: smaller than the file everywhere, so the browser never enlarges it. All three takes of the session put the vial in L1.

The hero until 2026-12-04, kept here as the problem it solved:

What the file was, read from `src/data/media.json`, `curation.yaml` and `scripts/make_clips.py` on 2026-11-28, and confirmed with `ffprobe` on the file and on its source recording on 2026-12-04 (H.264, 30 frames a second, 826 frames; the source is 640 × 480 AV1):

| Property | Value |
|---|---|
| File | `public/media/hero.mp4`, 789,816 bytes, 27.53 s |
| Frame size | 422 × 344 px |
| Source | take `012000_20261021_152757_t2`, camera `right`, a 640 × 480 recording |
| Crop | 66% of the width and 72% of the height, set in `curation.yaml` to keep the operator out of the frame |
| Encoding | H.264 at CRF 23 |

The page shows it about 540 px wide at 1024×768 and wider on a large screen, so the browser enlarges it. The crop of a 640 × 480 recording is the limit: re-encoding the same take cannot add detail.

Options, as listed on 2026-11-28:

- Another take or camera where the arm fills more of the frame, so less is cropped away.
- A new recording made for the purpose at a higher camera resolution.
- The five-camera mosaic the rollout cards already use, which is sharper per pixel shown but busier.

The cameras can record more than the rig uses. On 2026-12-04, `v4l2-ctl --list-formats-ext` on the workstation listed 1,920 × 1,080 at 30 frames a second for every rig camera: MJPG on the two ELP cameras (`right`, `left_top`) and the two Waveshare cameras (`top_down`, `wrist`), which also offer 2,592 × 1,944, and YUYV on the RealSense colour sensor (`left_bottom`). Every camera records 640 × 480 because the models read that size (`lab/config/cameras.json`; until 2026-12-06 `ee/cams.json` in `~/lerobot`). Every π0.5 model reads all five cameras, so during their rollouts none is free to record at a larger size; Isaac 0.5 Expert reads two, `wrist` and `top_down`, and leaves `right`, `left_top` and `left_bottom` free. Which cameras each model reads is `input_features` in its checkpoint's `config.json`.

**Chosen on 2026-12-04:** Sari Abdan chose a new recording from the rig's own camera at full resolution, in their words "do it as the rig's own camera at full resolution, see the best and use it". A run of the 2-camera Isaac 0.5 Expert opens only `wrist` and `top_down` (`ONLY_CAMS` in `tools/isaac/rollout.sh` of `~/lerobot`), so `right`, `left_top` and `left_bottom` are free during it. A still from each of the three at 1,920 × 1,080, taken on 2026-12-04, decided the camera:

| Camera | At 1,920 × 1,080 |
|---|---|
| `right` | Both racks with every slot, the bin and the arm. A crop of about 1,000 × 780 px keeps the room and the people at the back desks out: about 2.4 times the width of today's hero |
| `left_top` | The near rack is cut off at the bottom edge |
| `left_bottom` | Too low to see into the slots, and the bin hides part of the arm |

`right` it is. It shares a USB hub with `wrist`, so all three cameras a session would use were streamed together for 10 s: `wrist` and `top_down` at 640 × 480 MJPG, as the rollout opens them, and `right` at 1,920 × 1,080 MJPG. They gave 301, 301 and 299 frames, with no errors. `right` at 1080p is about 7 MB a second.

The recording runs beside the rollout, as five-minute files named by the wall-clock time they start. The rollout's session log stamps every take with the wall-clock time too, which is how a take is found in them:

```
ffmpeg -f v4l2 -input_format mjpeg -video_size 1920x1080 -framerate 30 \
  -i /dev/v4l/by-path/pci-0000:11:00.4-usb-0:2.2:1.0-video-index0 \
  -c:v copy -f segment -segment_time 300 -reset_timestamps 1 -strftime 1 \
  ~/lerobot/outputs/hero_capture/right_1080p_%Y%m%d_%H%M%S.mkv
```

The files show the whole room, so they stay on the workstation; only the hero cut from them is published. Sari Abdan agreed on 2026-12-04 to be in the frame and to have the whole frame used, in their words "i guess i can be in the frame, it is ok for me and u can take teh whole cam feed for the resolution", and chose the full frame "without blurring anytihng". They are the only person in it, and the whiteboard's writing cannot be read at this resolution.

**When:** on Sari Abdan's choice of 2026-12-04, after the arm test of the five-camera Isaac 0.5 Expert. That model reads all five cameras, `right` included, so the hero comes from two or three extra rollouts of the two-camera model at 21,000 steps, run with `--no-record`. They are not part of any test. In Sari Abdan's words: "we cant do a lot of rollouts, cuz i dont wanna count them in those times that we need to record at, cuz it may interfere w the computing of teh inferencing". Without a recording of its own, a take is found in the 1080p files by the wall-clock times in its session log, and the rack animation's grasp and release times are read off the video. Done on 2026-12-04: the session at 18:03, three takes of R6 → L1, all in the asked slot; the cut Sari Abdan chose; and `scripts/make_clips.py`, which now cuts the hero from such a file when the `hero` entry of `curation.yaml` names a `source`, with the span, model, move and the grasp and release times.

Whichever is chosen, the change is made in `curation.yaml` (the `hero` entry) and `scripts/make_clips.py`, then rebuilt on the workstation. The hero's rack animation needs the grasp and release times of the new take, which `make_clips.py` reads from `src/data/rollouts.json`.

## Known defects

Things that are wrong in the website, the scripts or the documentation site and are not fixed yet. Each has its own line in [open work](../../open/OPEN.md). A fixed defect is removed here and from open work, and the worklog records the fix. Terms that are named in more than one way are not listed here; they are in the [development conventions](../../development/conventions.md#terms).

The first was found on 2026-11-28, while the documentation was written, and the second on 2026-12-06, in the review. "Fixable here" means the data in this repository settles what is right.

### The model accounts and the generated data disagree

The Models page shows the accounts in `models.yaml`. Seventeen of them stated counts that differ from the generated data the Results page shows, or from the Lab notes. On 2026-12-04 each was traced on the workstation. In 5, one side was wrong and has been corrected. In 10, both sides were right but counted different things, and the accounts now say what they count. Two needed Sari Abdan. The 12-move gate is now restated under the rule of 24 Nov, on their decision. The later runs kept the validation split off for no recorded reason, which the Training page now says.

The tracing found two more defects. The operator's 4 Nov notes were partly on the wrong rollouts in `curation.yaml`; they now follow the moves and end frames. And the scorer had missed the grasp in two rollouts, which the data showed as never picked up; `curation.yaml` can now correct that (`picked_up`), and both are corrected.

Every case is in a table under "Where sources disagree" in the records for [models](../models/models.md#where-sources-disagree), [training](../training/training.md#where-sources-disagree), [evaluation](../evaluation/evaluation.md#where-sources-disagree) and [results](../results/results.md#where-sources-disagree).

### The site script stops on notes for a model the site lacks

`scripts/update_site.py` reads every `notes/*.txt` and takes each file's model from its first line. When no model in `models.yaml` has that name and the file has no yaml yet, it stops at step 3 with "put the model's name on the first line", although the name is there. It does not say that the site lacks the model.

- On 2026-11-27 this stopped it on `notes/I_21000.txt`, until Isaac 0.5 Expert was added to `models.yaml` that afternoon.
- On 2026-12-06 it stops it on `notes/I5_26000.txt`, the sheet of the [five-camera arm test](../../experiments/2026-12-04-isaac-5cam-arm-test/isaac-5cam-arm-test.md), which is not committed. Its first line names "isaac 0.5 expert, five cameras", which `models.yaml` does not have. Its lines have no results yet either, and `scripts/notes_to_yaml.py` stops on a line without one. So no run on the workstation gets past step 3 until the test is noted and its model is on the site.
- Since 2026-12-07 no sheet stops it: `notes/I5_26000.txt` is filled in, its first line reads "I5 26000: isaac apple", and Isaac Apple is in `models.yaml`. `scripts/update_site.py --no-deploy` ran through on 2026-12-07. The defect itself is not fixed: the next notes file for a model the site lacks will stop it the same way.

## Checked on the workstation

Until 2026-12-04 this section listed what could not be checked on the Windows development machine, because the `~/lerobot` checkout, the recordings, ffmpeg and the workstation's Python environment are not there. On 2026-12-04 each item was checked on the workstation against commit `2ddc7d2`:

- **The data pipeline.** `scripts/update_site.py --no-deploy`, run with the `~/lerobot` venv's Python in a separate worktree of `2ddc7d2`, passed every step: no rollout day needed a new report, every noted move matched a recorded take, and each noted model's numbers on the site equal its notes. What it wrote (`notes/*.yaml`, `src/data/`, `public/media/`) is the same as the repository holds, except the `models` list of `src/data/datasets.json`, which no page reads: Hugging Face held 12 more model repositories, the checkpoint backups uploaded on 2026-12-03. It printed 29 warnings of the kinds its docstring lists: note numbers used twice or skipped, and notes that disagree with the arm's measured release.
- **`scripts/check_text.py`** found nothing on that build ("text check: clean"), run by the pipeline and again on its own.
- **The hero video**, probed with `ffprobe`: see [hero video](#hero-video).
- **The summary band's split for Isaac 0.5 Expert.** The destinations of its training copy, and of the other two training sets, were counted from the datasets themselves; no demonstration ends at slot 2, 4 or 5, and the counts equal `demo_sets` ([evaluation record](../evaluation/evaluation.md#the-fixed-slot-split-and-the-training-sets)).
- **"Trained from the base model on the 220"**, the home page's fixed sentence about Plain Bagel, is right. The first cluster job of its run (`outputs/cluster_logs/slurm-pi05-a-37335.out` in `~/lerobot`) started from `lerobot/pi05_base` with `resume` false, and later jobs resumed it; its checkpoint's `train_config.json` names the dataset `vial-sort-ws220_canon_trim`, 220 episodes, and 16,000 steps at batch 16.
- **Where the current code is.** On 2026-12-04 the workstation's `~/lerobot` held two commits the remote lacks (LeRobot 0.6.2 with FLUX 3, and a paper draft), 7 changed files and 77 untracked entries, among them `tools/` with 104 files. Its code went up the same day, on the branch `workstation-state-2026-12-04` of the remote, and "Code on GitHub" now opens that branch ([code migration, step 1](../code-migration/code-migration.md#step-1-publish-the-current-state)).
- **The full-screen icon's hover state**, in headless Chromium (Playwright) at 1,024 × 768 on the Results page, with the pointer moved by the mouse: at rest the icon is at opacity 0.55 on a 60% black square; with the pointer over the video it is at opacity 1; with the pointer over the icon the square darkens to 85% black and grows to 1.08 times. That is what `.fs` in `global.css` sets.
- **Wide tables in the documentation reader.** On 2026-11-28 a page with wide tables scrolled sideways by about 100 px at a pane 1,000 px wide, on `a16000-arm-test-9nov.html` and `results.html`. On 2026-12-04 no page of the documentation build (`.build/docs/html/`, 28 pages) scrolled sideways in headless Chromium at any of the widths 390, 1,000, 1,024, 1,100, 1,200, 1,280, 1,366, 1,440, 1,600 and 1,920 px, and no element other than a table's own scroll box or a code block overflowed. At 390 px the eight tables of `a16000-arm-test-9nov.html` scroll inside their own box (`div.scroll`), as the kit designs. The browser and window of the 2026-11-28 observation were not recorded, so it was not reproduced under the same conditions.

These checks used one browser engine, Chromium, on Linux. The Lab notes' numbers are not covered here; [what these records lack](../../experiments/experiments.md#what-these-records-lack) owns them.

Sari Abdan reviewed this record on 2026-12-06. The pipeline and the publishing it describes are the planned route, though they have not published with `scripts/update_site.py` themselves ([where the numbers come from](#where-the-numbers-come-from)). Everything under `docs/` stays public.
