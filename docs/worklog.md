# Worklog

Append-only chronology, newest entries first. Keep detailed evidence in its producing experiment or topic.

## 2026-12-14: The documentation site gets Related work, Architecture, a primer, a new Overview and changeable figures on every page

After the first part was published, Sari Abdan asked for the rest: "the no. of figures is not the same as "adapt" but w similar frequency!!! and also we really want the graphs that are interactive to be filling the site, and then do ur thingy with related work and etc". On related work: "see also the flux, pi0,pi05 and also the things we used, for example the rtc paper and so on" and "maybe 50 or 60 is a bit too much, but those related 19 or 30 papers should really be shown right!". From then on Sari Abdan reviewed the pages by eye, and the agents checked them by numbers at laptop width only, their choice of 2026-12-13.

- **The study and the test bed.** Models, Training, Results, Task and rig, Demonstrations and Evaluation have figures at about the adapt site's rate, most of them changeable: pick a model to see its card and loss curve, a run to see its slots, a move to see its command. Each page's figures read their numbers from `src/data/*.json` or from a new dated section of their record, "Readings of 2026-12-13 for the documentation's figures", which reruns nothing.
- **Related work** is a new record, [related work](topics/related-work/related-work.md): 32 works in four groups, each opened at its source, with the numbers the pages redraw and each paper's licence. Three pages explain it, in a new sidebar group, gold by Sari Abdan's approval ("gold is ok"). Eight original figures of papers under CC BY 4.0 are shown with their credit; the others are redrawn from their reported numbers.
- **Architecture** is a new record, [architecture](topics/architecture/architecture.md), written from the code: from a typed command to arm motion for each family, the data path, the code map and the how-tos. Three pages explain it. Writing it found seven problems in the code, listed in its known problems and not fixed. It also found that the Isaac model runs as a second process on the workstation, not on another machine. The related-work record has its own address, `related-work-record.html`; its two π headings carry ASCII ids, because the kit's lint does not decode a π in a link within one page.
- **Methods** gets a primer, "Learning from demonstrations, the basics", to read first when coming back to the project.
- **The Overview group is rebuilt**, at Sari Abdan's request of 2026-12-14: "restructure the whole overview man!!! also add figures and whatnot to it. try making the overview tabs like the 'adapt' tabs in teh name". Six pages named, as on the adapt site, by what they answer: Where the project stands, What was tried and what came of it, and What went wrong and how it was found are new; the Timeline, Decisions and Glossary are now How the project got here, Who decided what and why, and What every name means, at their old addresses. 29 new figures, 7 made changeable, 36 of the 38 changeable; every status, number and quote they show is checked against its record. The Decisions page gains four decisions of 2026-12-13, 41 in all; the home page's reading paths lead to the new pages.
- **Figures sized for a laptop with the sidebar open.** Sari Abdan, 2026-12-14: "the whole thing looks pretty big, and not like "adapt" … the left sidebar would always be opened … if the figure needs the whole page/part of page, to be smaller". Measured at 1,440 × 900, a whole figure (buttons, drawing and caption) had a median height of 584 px, and 50 figures were taller than the screen shows; the adapt site's median is 403. Cards now stand beside their drawings, small figures are drawn narrower (`core.wide`) or two side by side (`.vs-pair`), and the buttons, cards and captions are tighter while the buttons stay 44 px tall: the median is now 547 px, and one figure, the settings of two models side by side, is still taller than the screen.
- **Phones.** Sari Abdan offered on 2026-12-14 to check the phone layouts by eye too ([project context](PROJECT_CONTEXT.md#the-documentation-site)). Every figure of every page was then clicked through in every state at 390 and 1,440 px; eight figures had labels that overlapped, left their drawing or fell under 11 px on a phone, and were fixed.
- **The figures** can now have on/off buttons, layers inside one drawing and clickable marks that work from the keyboard (`scripts/docs_figures/core.py`, `docs/site/components/vs-explore.js`). A figure that depends on a record stops the build when the record no longer says what it draws.
- **Facts added at Sari Abdan's questions**, each in its record first: both arms are in every demonstration, the leader as `action` and the follower as `observation.state`, and a demonstration usually lasts 15 to 20 seconds ([demonstrations](topics/demonstrations/demonstrations.md#readings-of-2026-12-13-from-the-data-folders)); the gripper is recorded on a 0 to 100 scale of its calibrated range, 0 closed, not in degrees; π0.5's checkpoint holds about 3.6 billion parameters, and the FLUX chunk is 42 actions, of which 32 run, not 50 ([models](topics/models/models.md#readings-of-2026-12-13-from-the-checkpoints)).
- **Fixed on the way.** The comment in `lab/training/isaac/finetune.py` cited a measurement the Isaac report does not contain; at Sari Abdan's request it now says what the report's Section 7.1 says. The evaluation record no longer says that hand fixes in the notes' yaml survive: `scripts/update_site.py` writes every yaml again, and the four in `notes/` were checked to be unchanged by it. Task and rig lost one of its two figures on the same move, at Sari Abdan's choice ("keep the more important"). The task-and-rig record keeps three early-October rollout recordings where the data lists four, also their choice, and says so.

Checks: `scripts/docs_figures --check` ("167 figures and 133 claims are current"; 142 of the 167 can be changed by the reader), `docsite.py build`, `lint --strict` (0 warnings) and `build --check-reader` (19 pages) passed, also in a clean checkout of exactly what this commit holds; every changed page loads at 1,440 px with no console error and no figure wider than its card. `scripts/check_text.py` on the published docs gave 216 findings, all of the three known kinds that do not apply to the docs (file and model names read as glued words, "take" from the website's October pages, `topics/home/` read as a home folder).

These records and pages: the commit that contains this entry.

## 2026-12-13: The documentation site gets an Overview, a Start-here home page and its first generated figures

Sari Abdan asked on 2026-12-12 for the documentation pages to be structured like the adapt project's, with "diagrams that can are editable like u can see this model and its loss graph", and said what they are for: "this /docs is gonna be for me to get back to it later to remember so that i wont forget and that i would understand it fast" ([project choices](PROJECT_CONTEXT.md#project-choices)). This is the first part of that rebuild, approved as a plan the same day; the kit stays at 6.0.0.

- **The sidebar** has the groups Home, Overview, Methods, Test bed, The study, Lab notes (folded) and the repository. No page address changed.
- **The Overview group** is new: Timeline, Decisions and Glossary. They are `page_only`: the decisions stay beside their subjects in the records, the dates in their records and this worklog, the names in the [development conventions](development/conventions.md). Decisions about privacy are left out of the Decisions page.
- **Decisions made in chat are now in their records**, with date, who decided, the words and the known weakness where one was recorded: scoring in the evaluation record, Plain Bagel's second round in the models record, the held-out slots in the results record, the five-camera run in the training record, and the site update pipeline and the verdict on the website ("more than perfect") in the website record.
- **Every study and test-bed page** opens with a chapter saying what it is, which record it explains and its plan, and ends with what is left open. The home page is now "Start here": the project in six sections, each with a figure, the page with the detail and its limit.
- **Figures** are drawn by `scripts/docs_figures` from `src/data/*.json` and the records, a wide and a phone drawing each, into `docs/site/fragments/`. It checks every number a figure prints and the page sentences it lists; `--check` compares without writing, and `scripts/update_site.py` runs it. 17 figures so far, two of them changeable: on Training, pick a model to see its loss curve beside its rollouts on the arm; on Results, pick a run, or two, to see the share in the asked slot at each of the 12 rack slots. `docs/site/components/vs-explore.js` switches the pre-drawn panels; without JavaScript the default one shows.
- **One colour per meaning**, in the [development conventions](development/conventions.md#colours-in-the-documentations-figures): the website's family hues (π0.5 blue, Isaac 0.5 violet, FLUX 3 Action orange), held-out slots hatched rather than given a hue, and Mango Pudding in a darker blue than Plain Bagel; proposed by the assistant and approved by Sari Abdan on 2026-12-13: "approve the colours". The docs home page keeps the trained and held-out shares in its Figure 3, as Sari Abdan chose the same day: "keep figure 3" ([decisions behind the scoring](topics/evaluation/evaluation.md#decisions-behind-the-scoring)). The hand-drawn figures of Training and Results were recoloured to match.
- **Fixed on the way**: the demonstrations record no longer contradicts itself on the 8 demonstrations set aside; the task-and-rig record names the workstation's GPU; the evaluation page no longer says the scorer is outside this repository.

Checks: `scripts/docs_figures --check` ("17 figures and 41 claims are current"), `docsite.py build`, `lint --strict` (0 warnings) and `build --check-reader` (9 pages) passed. `scripts/check_text.py` on the published docs gave 57 findings, all of three known kinds that do not apply to the docs: the website-only rule on "take", words it guesses are glued, and `topics/home/` read as a home folder. A scan of every changed file found no home path, address or host name, and no account name other than the Hugging Face account `sari-abdan`, which the pages name on purpose.

These records and pages: the commit that contains this entry.

## 2026-12-07: Isaac Apple, the five-camera Isaac fine-tune, is on the site after its arm test

Sari Abdan ran the five-camera fine-tune at 26,000 steps on the arm on 2026-12-07, on the 42 moves of the two-camera test, and asked to put it on the site and to name it: "lets do the whole things to put it on the site and what should we name it? ... how about isaac apple :)".

- **The test** ([Lab note](experiments/2026-12-04-isaac-5cam-arm-test/isaac-5cam-arm-test.md#the-test-7-december)): the vial ended in the asked slot in 17 of 42 moves, against 20 for Isaac 0.5 Expert. To slots 1, 3 and 6 in 8 of 12 against 11 of 12; to slot 2 in 9 of 10 and to slots 4 and 5 in 0 of 20, for both. The site's score is 48% against 61%. A chunk takes 0.62 s against 0.46 to 0.48 s, so the arm runs at about 18.5 actions a second against 20.5. The Lab note is closed with the three sessions, the 42 moves beside the two-camera ones, the reading, its inputs and run output, and the total after attempt 2. `inputs-and-run-output.sha256` in its folder lists the 104 files on the workstation by SHA-256; the recordings and the checkpoint's small files are the same files as on Hugging Face.
- **The name.** Isaac Apple, Sari Abdan's choice; the two-camera model keeps Isaac 0.5 Expert ([models record](topics/models/models.md#isaac-apple)).
- **The site.** `models.yaml` has Isaac Apple as its first entry. `scripts/build_data.py` maps the checkpoint `isaac_expert_ws212_5cam_b12_26000` to its run, counts its 212 demonstrations as Isaac 0.5 Expert's, and writes its cameras setting from the checkpoint's camera slots. `notes/I5_26000.txt` and its yaml are committed, and three clips of the test are cut, one per outcome.
- **The restart before #12.** The operator typed R3 → L6 by mistake on the scene set up for L3 → R6 and wrote so in the note, "(restart: …)". `scripts/notes_to_yaml.py` and `scripts/build_data.py` now take such a take of another move as a restart when the note says so. No other notes file has "(restart", so their yamls are unchanged.
- **The home page** keeps leading with Isaac 0.5 Expert, as Sari Abdan approved on 2026-12-07: `headline: isaac-expert` in `curation.yaml`, and the "In short" band calls it "the best-scoring model so far". `scripts/build_data.py` stops if a run of 20 rollouts or more scores higher. Without the key the band would show the newest run, Isaac Apple.
- **Records.** The records for models, training, evaluation, results, task and rig, and the website add Isaac Apple; the models, training and results records add readings of 2026-12-07; the list of Lab notes no longer calls the test still to come.
- **Open work.** The arm-test line is done and deleted. The test's session logs were copied into the Lab note's folder on 2026-12-09, as Sari Abdan chose, with 15 lines changed for privacy. Added: the step back across experiments, and the Hugging Face cards of Isaac recordings, which name no model.

Finished experiments, counted for the step back across experiments: five, the Lab notes of 4, 7, 8 and 9 Nov and the five-camera arm test. None has been reviewed that way; the review was asked of Sari Abdan on 2026-12-07 ([Lab notes](experiments/experiments.md#step-back-across-experiments)).

Two landings, not one. The website part landed first, as `e97a6c3` on 2026-12-07, because Sari Abdan asked for it alone: "lets update the main site of vial sort and not the docs of vial sort site rn and the others we can do later", then "commit and publish for the website". The kit keeps code and its documentation in one commit; these records and pages follow in the commit that contains this entry.

Checks of `e97a6c3`: `scripts/update_site.py --no-deploy` passed, with every noted model's numbers on the site equal to its notes ("isaac-apple: 42 noted tries in 42 moves = the site's numbers"), and `scripts/build_data.py --offline` wrote the same data twice. On a clean copy of the commit, the data and `notes/I5_26000.yaml` came out identical, and `astro build`, `scripts/check_text.py`, `docsite.py build`, `lint --strict` and `build --check-reader` passed. The deploy succeeded, and the live pages showed Isaac Apple on Results, Models, Testing and Data and Isaac 0.5 Expert in the home page's band.

The website: `e97a6c3`. These records: the commit that contains this entry.

## 2026-12-06: A README for the whole repository, with pictures

Sari Abdan asked for "a readme file for the whole repo with an index and photos so that we make it looking good". `README.md` now opens with a rollout of Isaac 0.5 Expert and has a contents list and sections: the task, the rig with its photo and the five camera views, a demonstration seen by all five cameras, a diagram of how a model is made, what the tests show, the repository's folders, running the website and the lab code, the records, and the first campaign with its rig's photo.

- The two animations are in `.github/readme/`, so the site does not ship them. `rollout.gif` is the site's hero video, `public/media/hero.mp4`, from 0 to 12 s, cropped to the table without the person beside it, at twice real speed, 10 frames a second, 600 pixels wide. `demonstration.gif` is `public/media/demo_ws100.mp4` from 2 to 18 s, at twice real speed, 12 frames a second, 800 pixels wide. Both were made with ffmpeg; they are 3.5 and 3.4 MB.
- The photos are the site's own: `public/img/setup_current.webp`, the five `public/img/cams/` views, and the first campaign's `public/img/setup_annotated.webp`, which no page shows today.
- The facts are those of the records and the home page; the README gives no score, since scores change with each arm test, and points to the Results page instead. The demonstration's burned-in label still says "Near eye level", as on the site's clips cut before the camera was renamed.
- The [project context](PROJECT_CONTEXT.md) no longer says the code is elsewhere; its map lists `lab/` and `.github/`.

Checks: every local link and picture of the README exists, every contents entry matches a heading, and the external links answered 200. A local render in GitHub's style, with the Mermaid diagram drawn, was looked at whole. Not checked: GitHub's own rendering, which follows the push.

The commit that contains this entry is its identity.

## 2026-12-06: Landing 4: the rest of the code is in lab/

Landing 4, the last of the [code migration](topics/code-migration/code-migration.md#step-4-move-in-slices)'s step 4, moved 197 files, 3.2 MB, each keeping its source's modification time:
- `lab/recording/`: recording, the sheet generators, the command rewriting, the dataset fixes and the build of the 220; the contrast sheet, its recording log and the 220's episode sources into `sheets/`;
- `lab/publishing/`: the dataset and model uploads and backups;
- `lab/quest/`: the Meta Quest teleoperation, its README as `quest.md`. Its certificate and key stay out; it makes new ones on its first run, and `.gitignore` keeps them out;
- `lab/arm_lab/`: the 3D arm viewer. The arm's 3D model is the public SO-ARM100 model, unchanged, so `fetch_so101.sh` fetches and checks it instead of committing 16 MB;
- `lab/history/`: the first campaign as it was, with [its guide](../lab/history/history.md), and the first FLUX 3 Action scripts. In 10 of its files a path in the workstation's checkout is written relative to it, and in 33 the machines' local network addresses are written `<thor>` and `<workstation>` and login names `<user>`, as in the 3D viewer's `server.py`, and one scratch file in an AI agent's session folder is written `/tmp/_frame.png`; one working note on connecting the Thor to the workstation stays in `~/lerobot`.

Sari Abdan made `Cognitive-Software-Labs/lerebot` private on 2026-12-06 and asked that no home-folder path and no network address be published. The site's "Code on GitHub" link now opens `lab/` in this repository instead of the `lerebot` branch, and the lab guide says `uv sync` needs access to `lerebot`.

`relabel_positions.py` and `probe_shortcut.py`, moved on 2026-12-05, now take a relative `--sheet` from where they are run, as the scripts moved today do, because the sheets are in `lab/`.

The lab guide, the capability map (35 rows, the tooling roots `lab/quest/` and `lab/arm_lab/`), the history guide and the records for demonstrations and the code migration now point to `lab/`. Step 4 leaves [open work](open/OPEN.md); step 5 is next.

Checks:
- Every shell file passes `bash -n` and every Python file compiles; the scripts that have one print their help; every `lab/` path the files name exists.
- The Quest's self-test passed with the fetched model, which matched the workstation's copy. The two sheet generators write the same sheets as the originals, apart from paths.
- Not run: recording, uploads and backups, the 3D viewer's server, the Quest on the arm or in the simulator, and the rerun of the 220's build, which would rewrite its list of episode sources; Sari Abdan runs that one.
- `docsite.py build`, `lint --strict` with 0 warnings, and `build --check-reader`.

probed whether the arm's 3D model can be fetched instead of committed → it is the public SO-ARM100 model: its URDF and 13 meshes are the same bytes in every commit from 385e8d7c to 141aea7b; pinned at aec17bbc, 15 min.

probed the history copies for private text → 10 files gave full paths into the workstation's checkout, written relative to it in the copies, and one note held connection details and stays in `~/lerobot`; the originals are unchanged, 5 min.

The commit that contains this entry is its identity.

## 2026-12-06: Landing 3: the training code is in lab/

Landing 3 of the [code migration](topics/code-migration/code-migration.md#step-4-move-in-slices) moved 27 files, each the same as its source apart from paths and the exceptions [the lab guide](../lab/lab.md#old-path-new-path) lists:
- `lab/training/`: the training of π0.5, FLUX 3 Action and Isaac 0.5, one folder each, with the training menu and the percentile pinning;
- `lab/training/cluster/`: the seven cluster jobs, which the branch left out because they name the cluster's hosts. The copies name none; `progress_cluster.sh` reads the names from `cluster.env`, which `.gitignore` keeps out, and `cluster.env.example` is committed in its place;
- `lab/evaluation/isaac/offline_check.py`, from the workstation, matching the SHA-256 in the five-camera Lab note;
- `lab/rig/flux_view.py`, the picture FLUX 3 Action gets from the cameras.

The lab guide, the capability map (9 rows, the tooling root `lab/training/`) and the records for training, models, demonstrations and the five-camera Lab note now point to `lab/`. The task and rig record and its page no longer say the robot code is not in this repository.

Checks, without the GPU, which another user's jobs held:
- Run dry, the π0.5 `train.sh` with Plain Bagel's recipe and the FLUX `train.sh` with the top-down camera print the same commands as the originals, apart from where the code is.
- With stand-ins for `systemctl`, `systemd-run` and `ssh`, the Isaac 0.5 launcher, the FLUX camera ablation and resume, the training menu and `progress_cluster.sh` would start the same jobs, apart from where the code is and the data folder their units get. The real unit file of the five-camera run is untouched.
- `pin_quantiles.py --dry-run` gives the original's output byte for byte; the other tools print their help; the Isaac 0.5 fine-tune loads in its environment.
- `docsite.py build`, `lint --strict` with 0 warnings, and `build --check-reader`.

probed why a π0.5 dry run with `NOOP=0` printed nothing → `set -e` ends `train.sh` at the line that names the run when `NOOP` is not 1; the original does the same. Recorded as a known problem in the lab guide, not fixed, 10 min.

probed whether moving the trimming script could rebuild a dataset → yes: `train.sh` deletes and rebuilds a trimmed copy when `trim_idle.py` is newer than it, so the moved script keeps its original date, 5 min.

The commit that contains this entry is its identity.

## 2026-12-06: Landing 2: the rig and the rollout run from lab/

Landing 2 of the [code migration](topics/code-migration/code-migration.md#step-4-move-in-slices) moved 28 files into `lab/`, each the same as its source apart from paths; two also gained the `import os` their new path line needs:
- `lab/config/`: the camera map and the four calibration files;
- `lab/rig/`: teleoperation, the device and camera lookup, driving the arm to its start pose, and the camera alignment tools;
- `lab/rollout/`: the menu, the π0.5, FLUX and Isaac 0.5 launchers, the session log, and the Isaac 0.5 server with its five-camera changes of 4 Dec, which came from the workstation because they postdate the branch;
- `lab/publishing/upload_session.py`, which the launchers run after `/stop`.

The Meta Quest teleoperation moves with landing 4 instead. It needs the arm's 3D model `SO101/`, 31 MB and not on the branch, and the first campaign's `isaac/` folder.

The lab guide, the capability map (16 rows, three new tooling roots), and the records for task and rig, evaluation and the website now point to `lab/`, and so does the five-camera Lab note's run command. The task and rig record no longer calls the USB problem of 4 Nov simply resolved: its symptoms came back today.

Checks:
- From `lab/`, the arms and cameras resolve to the same devices as from `~/lerobot`, and the calibration files are the same bytes. Run dry, the π0.5 launcher prints the same command, apart from where the code is. The menu, the checkpoint lists and a dry run of the upload work.
- At the arm with Sari Abdan, teleoperation worked. The five-camera Isaac 0.5 Expert at 26,000 steps and Plain Bagel each ran a rollout from `lab/` without a recording. Both ran slowly, because another user's jobs held the GPU at 100% from 02:20:35, and the first tries met USB dropouts. The [five-camera Lab note](experiments/2026-12-04-isaac-5cam-arm-test/isaac-5cam-arm-test.md#tries-on-6-december-before-the-test) records both. Its test waits for a free GPU.
- `docsite.py build`, `lint --strict` with 0 warnings, and `build --check-reader`.

probed why the five-camera rollout was slow → another user's five GPU jobs, started at 02:20:35, held the GPU at 100%, so a chunk took 3.2 s instead of 0.6 s; not the move, 10 min.

The commit that contains this entry is its identity.

## 2026-12-06: Lab notes and Website reviewed by Sari Abdan

Sari Abdan reviewed the [Lab notes](experiments/experiments.md) and the [Website record](topics/website/website.md) in chat on 2026-12-06, and both leave the [review list](open/human-review.md#what-to-review). Only the code migration is left there, for after the code has moved.
- **Lab notes.** Each of the four notes was compared line by line with its page from before the move of 2026-11-28. The text is the same, apart from three links that now point at the files, and a typo the pages already had, corrected on 2026-12-04. Sari Abdan accepted that: "lab notes checked".
- **Website.** The pipeline and the publishing the record describes are the planned route, but Sari Abdan has not published with `scripts/update_site.py`: "this is the plan but i didnt use the .py till now and i used the py once but it didnt work idk why". Its five publishing runs, on 24 and 27 Nov, were started from Claude Code sessions. Everything under `docs/` stays public: "docs can also be public".
- **A defect found on the way.** When the first line of a notes file names a model that `models.yaml` lacks, the script stops with "put the model's name on the first line", although the name is there. That would have stopped a run on 27 Nov, before Isaac 0.5 Expert was added. It stops every run today, on the uncommitted sheet of the five-camera test. It is a [known defect](topics/website/website.md#the-site-script-stops-on-notes-for-a-model-the-site-lacks) with a line in [open work](open/OPEN.md).
- **Two fixes.** Run without the lab venv, `scripts/update_site.py` now points at `lab/lab.md`, not at a `lab/README.md` that does not exist. The Task and rig page still said no person had reviewed it; it now says Sari Abdan did, on 5 Dec. The review list, open work and the documentation index now say one record is left.

probed the logs for Sari Abdan's run of `scripts/update_site.py` → not recorded: the shell history keeps only older commands, the earlier chats hold only the request for its commands on 27 Nov, and the five commits it made carry a Claude co-author line, 15 min.

Checks: `docsite.py build`, `lint --strict` with 0 warnings, and `build --check-reader`.

The commit that contains this entry is its identity.

## 2026-12-06: Results reviewed by Sari Abdan

Sari Abdan reviewed the [Results record](topics/results/results.md) in chat on 2026-12-06 and asked for the files to be checked. It leaves the [review list](open/human-review.md#what-to-review).
- **Isaac at slots 4 and 5**, checked against `notes/I_21000.yaml`, which Sari Abdan is sure of: of 20 moves asked for slot 4 or 5, none ended in the asked slot, 15 ended at slot 3, and none at slot 5.
- **Plain Bagel's right rack**, against `notes/A_16000.yaml`: asked for R4, it went to R3 in 4 of 5 moves; asked for R2, to R1 in 3 of 3.
- **The same 31 moves**, against both notes files: the same moves in the same order, 21 against 11 in the asked slot, and grasp failures 1 against 7, four of the seven from slot 6.
- **Mango Rice reading the destination off the picture** rests on the offline probe of 21 Oct. On the robot it had too few rollouts to show it: from R3, asked for L1 it went to L3, asked for L3 it went to L3, and asked for L6 it held the vial over L6. The record now says so.
- **Mango Sorbet, 4 Nov, "the middle of the rack whatever the digit"**: the Lab note based it on four rollouts on the left rack. The arm logs show that, asked for R6, it reached R6 all three times, and asked for R1 it went to R5. Corrected:
  - the Models record, its page and `models.yaml`'s story now say "on the left rack";
  - so do the Training table and the Results page;
  - the Lab note stays as written.

checked the Results record's robot claims against the notes files and the arm logs → four hold; the 4 Nov "whatever the digit" holds on the left rack only, 20 min.

## 2026-12-06: Evaluation reviewed by Sari Abdan; a failed first try now counts

Sari Abdan reviewed the [Evaluation record](topics/evaluation/evaluation.md) in chat on 2026-12-06, and it leaves the [review list](open/human-review.md#what-to-review).
- **Confirmed.** The arm goes home before each rollout, and they put the vials back by hand. They type the short command, `/go R1 L6`. They check where the vial ended in each rollout; a few eye checks may be an AI agent's.
- **Restarts.** They do not write the notes guide's `(restart: <why>)`. The restarts the notes do not mention are takes they started again because they had set the scene up wrong: "i stopped em cuz i would set the scenario in a wrong way!". These stay out of the counts, as before.
- **Retries, decided.** "both tries should count, once as success and once as failure". So a first try the note says failed, recorded as its own take, now counts as a failure:
  - `scripts/notes_to_yaml.py` writes it as `first_try`;
  - `scripts/build_data.py` scores it on the take before the move's last;
  - `scripts/update_site.py` checks the site against both tries.

  A recovery within one rollout, such as "didnt grasp it at first but then grasp and success", has no take of its own and still counts once.
- **The 12-move gate.** They do not remember whether the vials stayed in place within each block. Both sessions' notes open with the gate's 12 commands in order.

What the new rule changed, after `notes/*.yaml` were regenerated (identical except the new `first_try` lines and header) and the data rebuilt:
- Four takes moved from restarts to scored rollouts: Plain Bagel's #26b and #30, and Mango Pudding's #12 and #24.
- Plain Bagel: 82 → 84 rollouts, still 51 in the asked slot.
- Mango Pudding: 31 → 33, still 11.
- Isaac 0.5 Expert: no change; its three earlier takes were false starts under 3 s.
- Restarts: 20 → 16. Scored rollouts in all: 287 → 291.
- Plain Bagel's R6 now has 10 rollouts, the first rack slot of any run to reach the pass rule's minimum. Every run is still disqualified.

The Results and Home numbers follow from the data. The Testing page's description, Results' move cards ("first try", "second try", restarts left out), the Evaluation and Models records, their pages and `models.yaml`'s two stories now say so. Readings pinned to commit `8065309` and the Lab notes stay as written.

From the files, before the questions:
- The time per take: 60 s in every session with a session record (FLUX 90 s), 90 s in the October commands kept in the shell history.
- π0.5's October replan interval is the script's default.
- The three notes yaml files were exactly what `scripts/notes_to_yaml.py` writes, with no hand fixes.
- The 24 Nov rule's wording was found in that day's chat.
- The supervisor agreement behind the score is in the chat of the same evening.

regenerated the notes yaml and rebuilt the data with first tries counted → only the four first-try takes changed; Plain Bagel 84, Mango Pudding 33, Isaac unchanged; the site equals the notes, 40 min.

## 2026-12-06: Training reviewed by Sari Abdan

Sari Abdan reviewed the [Training record](topics/training/training.md) in chat on 2026-12-06, and it leaves the [review list](open/human-review.md#what-to-review). They did not know most of what was asked; the files settled most of it.
- **The two cluster retrains ran at the same time.** By their logs, B's second job (7 Nov, 00:30 to 11:18) and A's first (01:34 to 12:21) overlapped for almost ten hours. The cluster notes record that the account may use only the two A100s, and each job asks for one.
- **Plain Bagel was the run Sari Abdan asked for.** On 3 Nov, in a chat with an AI agent, they wrote: "btw for teh training didnt we say that we will do it on pi05 on the real base w trimmed episodes, or?". The Models record now quotes it.
- **Spicy Chicken's reboot is in the workstation's boot record**, at 18:31 on 16 Oct. Training resumed at 18:33 and finished at 12,000 steps at 22:25. Between the first stretch and the second, its 7,000-step checkpoint was run on the robot. Why it stopped at 7,000 and why the workstation rebooted, Sari Abdan does not know.
- **Sweet Corn's shared GPU.** Sari Abdan thinks another person was teleoperating a Unitree G1 robot on the workstation at the time.
- **Not remembered, and no log found:** Crispy Falafel's three problems of 14 Oct, Pretzel One's early let-go on the robot, and whether the probes planned for Mango Lassi were run. The record says so.

From the files alone, before the questions:
- The dates of Mango Rice, Mango Lassi and Sweet Corn now come from their logs.
- The Pretzels' logs survive, so their settings now rest on them, and they used the same augmentation as the other runs.
- The cluster runs' same augmentation, PyAV video decoding, 12-hour jobs and fused AdamW are confirmed in their configs and job scripts.
- The reason for one sentence per move is given, as settled in the Demonstrations review.
- The memory line now says that 37 GiB is the peak, not the extra copy.
- Pretzel One's 3 robot rollouts are counted: 1 carried the vial, 2 never grasped it.

checked the Training record against the logs, job scripts, cluster notes, boot record and earlier chats → the retrains overlapped, the 3 Nov request and the 16 Oct reboot are on record, 30 min.

## 2026-12-06: Models reviewed by Sari Abdan

Sari Abdan reviewed the [Models record](topics/models/models.md) in chat on 2026-12-06, and it leaves the [review list](open/human-review.md#what-to-review).
- They confirmed the August policies.
- They did not know the time budget that stopped Spicy Chicken at 7,000 steps.
- For the other models they did not know or were not sure, and asked for the logs to be checked.

So every run with a surviving training log or config was checked against it on the workstation: its starting weights, data, frame count, steps, batch size and start time. The three π0.5 runs on the 220 were also checked for their five cameras, and Mango Sorbet and Mango Chutney for their gripper and wrist ranges. All agree with the record, which now cites each check. The check found two errors:
- Pretzel One's log, `pi05_train_noop.log`, survives, with a loss of 0.022 at step 100 and 0.015 at steps 200 and 300. The record had said no loss curve survives. Its settings, and Pretzel Two's, now rest on their logs rather than the project notes.
- Sweet Corn's dataset words its one task "Move the vial from position 3 of the rack to the bin.", not "take the vial …". This is corrected in the record and in `models.yaml`, and through it on the Models page.

The 8 demonstrations left out of Isaac 0.5 Expert's training are kept out so the offline check scores it on demonstrations it never saw, on the same frames as Perceptron's checkpoint before training (`HOLDOUT` in `tools/isaac/offline_check.py`). The record and its page now say so. Isaac's log counts 579 million trained parameters of 36 billion, the action expert. Flux five's starting weights stay unknown: no log of it survives.

checked each model's training log and saved config against the Models record → all agree; Pretzel One has a short loss curve; Sweet Corn's command was misquoted, 25 min.

## 2026-12-05: Task and rig, and Demonstrations, reviewed by Sari Abdan

Sari Abdan reviewed the [Task and rig record](topics/task-and-rig/task-and-rig.md) on 2026-12-05, statement by statement in chat, and it leaves the [review list](open/human-review.md#what-to-review). Their corrections:
- The August rig on the Jetson Thor was a different setup, with three cameras.
- `left_top` is not exactly back since it was bumped on 4 Nov, and its USB port probably changed.
- The early-October `left` camera is today's `left_top`.
- The RealSense depth stream sees the vials, but not clearly.
- The USB problem of 4 Nov is resolved.
- At the robot, they type `/go`, `/note` and `/stop`, not `/t`.

The same day they reviewed the [Demonstrations record](topics/demonstrations/demonstrations.md). Its counts of the 100 were checked against the recording sheet episode by episode, and it leaves the review list too. Corrections:
- The operator does not lean over the robot. They stand at the leader arm, in the wrist camera's view at the start. This is corrected on the site (the Data page, the glossary, the Training page), in `models.yaml`, in the Hugging Face card text of `scripts/upload_hf.py` and in five records.
- The 100 were recorded on 14 Oct, by their files' dates.
- `relabel_positions.py` wrote their varied commands, by the sheet's own instructions.
- L1 → L6 and L4 → L3 are missing from the 220, not on purpose.
- The published 220 use one sentence per move, and the record says why.
- The "ep-141 label correction" was run 48's first episode, carried R4 → R3 by mistake and relabelled to match. That is episode 211 of the 220.

With Sari Abdan's go-ahead, the card of `sari-abdan/vial-sort-pi05-ws100-canon-12000` (Mango Rice) on Hugging Face was regenerated by `scripts/upload_hf.py` and uploaded alone, in Hugging Face commit `e2ba949`. It now says where the operator stands, and gives the site's current numbers: 10 scored takes, the right vial gripped in 6, in the asked slot in 2. The old card said 9 takes, gripped in 8.

probed the first frames of demonstrations 10, 40 and 70 → no leaning over the robot, the operator stands at the leader arm and shows between the gripper jaws in the wrist view at the start, 5 min.

probed the RealSense depth on the vials → visible but unclear, each vial a rough column with ragged edges and gaps in a 640 × 480 depth frame of 2026-12-05 scaled to 0.35–1.1 m, 5 min.

Checks: `docsite.py build`, `lint --strict` with 0 warnings, and `build --check-reader`.

The commit that contains this entry is its identity.

## 2026-12-05: The code starts moving into lab/: decisions, environment, evaluation

Sari Abdan decided step 3 of the [code migration](topics/code-migration/code-migration.md#step-3-decisions-for-the-person):
- the project's own code, reorganised by what it does, goes into `lab/` of this repository, runnable from there;
- LeRobot stays the fork the workstation runs, pinned to `lerebot` at `7f75b99a`;
- files are copied, with that commit cited as their source.

Two landings of step 4 followed:

- **`lab/` and its environment.** `lab/pyproject.toml` and `uv.lock` pin LeRobot to the fork, and every other package to the version on the workstation. `lab/.venv` came out the same as `~/lerobot/.venv`, package for package, except for LeRobot's source. `LAB_DATA` names the data folder. The guide is [`lab/lab.md`](../lab/lab.md).
- **Evaluation.** The scorer, the command parser and the three π0.5 probes are now in `lab/evaluation/`. The recording sheets and their reader are in `lab/recording/`, and the two first-campaign tables the site reads are in `lab/history/`. The site's scripts take them from there. For 9 Nov, the moved scorer wrote the same 68 files as the original. The site's pipeline, run from `lab/`, rebuilt the data as the repository holds it, except for the list of model repositories that no page reads.

The records now point to the new places, and the capability map has rows for `lab/evaluation/` and `lab/recording/`. For the review by a person, the [Task and rig record](topics/task-and-rig/task-and-rig.md) settles three of its seven open facts from these checks: the sixth joint is `wrist_roll`, every camera records at 640 × 480 and 30 frames a second, and the site's numbers were re-derived on 4 Dec. Still open: landings 2 to 4, step 5, and the rest of the review.

Checks:
- `docsite.py build`, `lint --strict` with 0 warnings, and `build --check-reader`;
- `astro build`, and `scripts/check_text.py` on its output.

The commit that contains this entry is its identity.

## 2026-12-04: The workstation's code on GitHub; counts traced, gate restated, Lab-note inputs listed

The open points that needed the workstation were checked there, in `~/lerobot`, against commit `2ddc7d2`, and Sari Abdan answered the questions that came out of it. Records, pages, `models.yaml`, `curation.yaml`, `scripts/build_data.py`, `src/lib/site.ts` and the rebuilt `src/data/` changed together:

- **The workstation's code is on GitHub.** The branch `workstation-state-2026-12-04` of `Cognitive-Software-Labs/lerebot` holds LeRobot 0.6.2 with FLUX 3 and 114 files of the project's code (`7f75b99a`); `main` is unchanged. Before the push, all 557 changed files were scanned, and no key, token, password or private detail was found. "Code on GitHub" now opens the branch. Steps 1 and 2 of the [code migration](topics/code-migration/code-migration.md#step-2-inventory) are done; step 2's inventory sorts its 1,408 files.
- **"Held out" now means only the slots never recorded.** Sari Abdan decided this. The 8 demonstrations kept out of Isaac 0.5 Expert's training copy are now "set aside for the offline check", and the set's name changed with them. The decision is in the [development conventions](development/conventions.md#terms).
- **The website record's "not verified" list was checked.** Every item was checked on the workstation; the results are in [checked on the workstation](topics/website/website.md#checked-on-the-workstation). The data pipeline reproduced `src/data/`, `check_text` is clean, and wide tables no longer scroll sideways in the reader.
- **Each Lab note says where its inputs and run output are.** Each of the four folders has a section "Inputs and run output" and a list `inputs-and-run-output.sha256`, of 306, 77, 132 and 113 files. Every model and recording file the notes name is the same file as on Hugging Face, and so are the 220 demonstrations. Sari Abdan decided that the files existing only on the workstation stay there.
- **The 17 counts that disagreed were traced.** In 5 one side was wrong and is corrected. In 10 both sides were right; the accounts in `models.yaml` now say what they count. The Training page's leaves-home check now says four seeds, not three. Sari Abdan did not know why the later runs kept the validation split off, so the Training page now says only that it stayed off. For later demonstrations, they want every command paraphrased; the [demonstrations record](topics/demonstrations/demonstrations.md#how-the-commands-are-worded) holds the decision.
- **The 12-move gate is restated: no model passed it.** Sari Abdan decided that a missed drop fails here too. Plain Bagel has 7 of 12 in the right slot against the 9 needed, and Mango Pudding 5.
- **The 4 Nov operator notes are on the right rollouts.** In `curation.yaml` they were partly one rollout off. Mango Lassi keeps 6 rollouts in the asked slot, but one success moves from R3→L6 to R6→L1, which raises its score from 9% to 10%.
- **Two grasps the scorer missed are corrected.** `curation.yaml` gained `picked_up: true`, read by `scripts/build_data.py`. Mango Sorbet picked up the right vial in 10 of 11 rollouts, not 9; Pretzel Two in 7 of 17, not 6. With the 4 Nov fix, the eye checks count 56 rollouts, 42 with the vial outside the slot; they were 53 and 39.
- **The hero video is sharp: 1,920 × 1,080, the whole frame.** Sari Abdan chose to record it with the rig's `right` camera at full resolution, during three uncounted rollouts of the two-camera Isaac 0.5 Expert, which leaves that camera free. All three put the vial from R6 in L1, and they chose the first 25 s of the recording. `scripts/make_clips.py` can now cut the hero from such a recording; the old hero was 422 × 344. The [website record](topics/website/website.md#hero-video) holds the details.
- **The five-camera Isaac 0.5 Expert can run on the arm.** The Isaac rollout in `~/lerobot` sent the model two cameras; five files under `tools/isaac/` now take them from the checkpoint's `camera_order`. Offline, on the 8 set-aside demonstrations, the two-camera checkpoint gives the same predictions as on 25 Nov, and the five-camera one at 26,000 steps is as close as it, 2.83° against 2.79°. Through the rollout's own path, its predictions are the same as offline. Its arm test, the same 42 moves as the two-camera one, is planned in a [new Lab note](experiments/2026-12-04-isaac-5cam-arm-test/isaac-5cam-arm-test.md).
- **The site links five more checkpoints on Hugging Face** through `hub` in `models.yaml`: Isaac 0.5 Expert, Mango Lassi, Mango Sorbet, Mango Chutney and Sweet Corn. The models record no longer calls them unpublished.
- **A replace-all typo is fixed** in the 4 Nov Lab note: "it rollouts a" is "it takes a" again.

Still open: the five-camera arm test, steps 3 to 5 of the code migration, the review by a person, and paraphrasing the next demonstrations.

Checks:
- `docsite.py build`, `lint --strict` with 0 warnings, and `build --check-reader`;
- `scripts/build_data.py --offline`, whose changes to `src/data/` are only the ones listed above;
- `astro build`, and `scripts/check_text.py` on its output.

The commit that contains this entry is its identity.

## 2026-12-03: Nine open points closed

Nine of the 22 lines in [open work](open/OPEN.md) are closed; 13 remain. Sari Abdan chose the three names and the hero's wording. Site, scripts and records changed together:

- **The hero names the latest models.** `src/components/Hero.astro` now says "The latest models, π0.5 and then Isaac 0.5, learn from a set of 220 demonstrations recorded by five cameras; in 150 of them only the command says where the vial goes". 220 and 150 are read from `src/data/ws220.json`: its episodes, and those minus the 70 of `batches.ws100`. The home page's description and the August page's "latest work" link say the same.
- **Only 150 of the 220 are "destination only from the command".** The Data page's heading is now "The 220: in 150, only the command names the destination". Its two points name the 70 from the 100 and the 150 new, both counted from `src/data/ws220.json`.
- **Both gaps of the 220 are named.** The Data page now computes from `src/data/ws220.json` which moves no demonstration covers, from a trained source to a trained destination or the bin: L1 → L6 and L4 → L3.
- **The Testing page counts both logged FLUX rates:** 15.5 a second for Crispy Falafel and 15.3 for Sweet Corn on 7 October.
- **`left_bottom` is "Near table level"** in `CAMERA_NAMES` (`src/lib/site.ts`), in every caption and in the labels `scripts/make_clips.py` draws on the clips. The clips already published keep "Near eye level" until they are cut again.
- **The third vial colour is green everywhere, internal names included.**
  - The Data page's "dark green" became green.
  - The drawing key `lime` in `RackGlyph.astro`, `Clip.astro` and `curation.yaml` became `green`.
  - The colour variable `--vial-lime` became `--vial-green`; its colour values are unchanged.
- **`scripts/shoot.mjs`** lists only pages that exist.
- **`scripts/upload_hf.py`** says it publishes the October and November checkpoints, 5 model repositories.
- **`scripts/__pycache__/upload_hf.cpython-312.pyc`** is no longer tracked; `.gitignore` already ignores `__pycache__/`.

The matching lines were removed from:
- the known defects of the [website record](topics/website/website.md#known-defects);
- the names owed in the [development conventions](development/conventions.md#terms);
- the "where sources disagree" lists and "not verified" points of the task and rig, demonstrations, evaluation and models records, and their pages for people;
- the [capability map](CAPABILITY_MAP.md).

Still open: "held out", the hero video, the "Code on GitHub" link, wide tables in the reader and the model-account disagreements.

Checks:
- `docsite.py build`, `lint --strict` with 0 warnings, and `build --check-reader`;
- `astro build`, and `scripts/check_text.py` on its output.

The commit that contains this entry is its identity.

## 2026-11-28: Figures on the pages for people keep their labels at 11 px with the navigation docked

With the navigation docked at 1024 × 768, the reader's default above 900 px, a figure in the kit's half-width column (`bs-grid g2`) was too narrow: the coordinator measured labels at 10.7 px on four pages. The six pages for people now load `docs/site/assets/figure-columns.css`. A drawn figure beside its text gets three fifths of the row (`fig-cols`, or `fig-cols fig-right` when its column is on the right), and two figures side by side (`fig-pair`) stand next to each other only when the chapter card is wider than 1000 px, each at most 560 px wide. Below a 620 px card both stack, as the kit's grid does. No figure, label or text changed.

Checks: `docsite.py build`, `lint --strict` with 0 warnings and `build --check-reader`. In the browser, every chapter by its hash, every tab of a figure included; label size is font size times rendered width over viewBox width. Smallest label per case, over all six pages: 14.3 px at 1024 × 768 with the navigation docked, 18.1 px at 1024 × 768 with it closed, 14.2 px in Two chapters view at 1600 × 1000, 11.7 px at 375 × 812; no sideways overflow in any case. The commit that contains this entry is its source identity.

## 2026-11-28: Demonstrations gets a page for people

`docs/topics/demonstrations/index.md` explains the [demonstrations record](topics/demonstrations/demonstrations.md) in eight chapters, in the Task and rig pattern: the two sets, why the 220 were recorded the way they were, which moves they cover, how the commands are worded, the batches, the training copies, where the sets are published, and the disagreements. Its figures draw only what the record states: what the two sets are made of, one destination per sitting against one layout with three destinations, which moves each set covers (in tabs, drawn from the record's held-out rules and move counts, not from per-move counts), the wording pools and the wordings they multiply to, the wrist pitch at release by batch, and the frames of each training copy. The page prints no Hugging Face address, because the account carries a person's user name.

The menu entry "Demonstrations" opens the page and the record moves to the slug `demonstrations-record`. The 19 anchors of the old `demonstrations.html` resolve on the page, among them the two that the Task and rig page links.

Points the page author found in the record and left to it: the record names the Hugging Face account by a person's user name, which a page may not print. Figure 3 relies on the record's statement that L1 → L6 and L4 → L3 are the only moves between trained slots without a demonstration; with 32 and 48 moves that statement fixes every cell, but the record does not say so in one place.

Checks: `docsite.py build`, `lint --strict` with 0 warnings and `build --check-reader`. In the browser in One chapter view at 375 × 812, 1024 × 768 and 1600 × 1000, both tabs of Figure 3 included: no sideways overflow; no text below 11 px; no figure label cut off or overlapping another; smallest figure label, font size times scale, 11.7 px at 375, 11.9 px at 1024 and 22.9 px at 1600. The commit that contains this entry is its source identity.

## 2026-11-28: Training gets a page for people

`docs/topics/training/index.md` explains the [training record](topics/training/training.md) in eight chapters, in the Task and rig pattern: why the first models read the destination off the picture, Mango Rice's offline gate, the scaling mismatch and its fix, the cluster retrains, their probes, the runs and their losses, the data changes training depends on, and the disagreements. Its figures draw only what the record states: the destination probe of 21 October, the offline gate checkpoint by checkpoint, the gripper commands before and after the wider scale, the grasp of the three 4 Nov versions, the two cluster runs on a time line, `probe_shortcut` on both retrains, and the start and end loss of the eight runs with a curve.

The menu entry "Training" opens the page and the record moves to the slug `training-record`. The 24 anchors of the old `training.html` resolve on the page.

Points the page author found in the record and left to it: none beyond the record's own lists of disagreements and unverified points; the offline gate's insertion and gripper errors are stated only at the first and last checkpoint, so the page cannot draw their fall.

Checks: `docsite.py build`, `lint --strict` with 0 warnings and `build --check-reader`. In the browser in One chapter view at 375 × 812, 1024 × 768 and 1600 × 1000: no sideways overflow; no text below 11 px; no figure label cut off or overlapping another; smallest figure label, font size times scale, 11.7 px at 375, 11.9 px at 1024 and 22.9 px at 1600. The commit that contains this entry is its source identity.

## 2026-11-28: Models gets a page for people

`docs/topics/models/index.md` explains the [models record](topics/models/models.md) in eight chapters, in the Task and rig pattern: the family tree, the shared π0.5 recipe, the October runs, the November retrains, Isaac 0.5 Expert, FLUX 3 Action, the August and planned models, and the disagreements. Its figures draw only what the record states: what each model started from and was trained on, with its scored rollouts as read at commit 8065309; the October runs from Spicy Chicken's freeze to Mango Rice; the gripper and wrist ranges behind the 4 Nov grasp failures; Isaac 0.5 Expert by destination and offline; and FLUX's 8 by 8 picture grid against one rack. The page prints no Hugging Face address, because those addresses carry a person's user name.

The menu entry "Models" opens the page and the record moves to the slug `models-record`. The 24 anchors of the old `models.html` resolve on the page; the chapter on the shared recipe has the ASCII id `the-shared-pi05-recipe` and keeps the old anchor with "π" as a span inside it.

Points the page author found in the record and left to it: Mango Chutney's story says the wrist pitch range changed by 8%, while the q99 patch it describes goes from 31.5 to 43.2; the record does not say how the two figures relate. The table of all models gives Hugging Face addresses under a person's user name, which a page may not print.

Checks: `docsite.py build`, `lint --strict` with 0 warnings and `build --check-reader`. In the browser in One chapter view at 375 × 812, 1024 × 768 and 1600 × 1000: no sideways overflow; no text below 11 px; no figure label cut off or overlapping another; smallest figure label, font size times scale, 11.7 px at 375, 11.9 px at 1024 and 22.9 px at 1600. The commit that contains this entry is its source identity.

## 2026-11-28: Evaluation gets a page for people

`docs/topics/evaluation/index.md` explains the [evaluation record](topics/evaluation/evaluation.md) in nine chapters, in the Task and rig pattern: the score, why it is built this way, the three outcome stages, scoring from notes or from the arm, what is left out, how a rollout is run, the 12-move gate, what the numbers cannot say, and the disagreements. Its figures draw only what the record states: the score worked out on Isaac 0.5 Expert slot by slot, the mean against the median and the binomial argument for a bar on the mean, the outcome kinds and their stages, the eye checks, what is left out, the actions a second on the arm, and the 12-move gate of 8 and 9 Nov.

The menu entry "Evaluation" opens the page and the record moves to the slug `evaluation-record`. The 28 anchors of the old `evaluation.html` resolve on the page, as chapter ids or as spans inside the chapter that explains them.

Points the page author found in the record and left to it: the glossary's rollout ends "until it stops or the session ends", while how a rollout is run says it ends when a person stops it or a camera drops off the bus; π0.5's rate is stated only for sync mode.

Checks: `docsite.py build`, `lint --strict` with 0 warnings and `build --check-reader`. In the browser in One chapter view at 375 × 812, 1024 × 768 and 1600 × 1000: no sideways overflow; no text below 11 px; no figure label cut off or overlapping another; smallest figure label, font size times scale, 11.7 px at 375, 11.9 px at 1024 and 22.9 px at 1600. The commit that contains this entry is its source identity.

## 2026-11-28: Results gets a page for people

`docs/topics/results/index.md` explains the [results record](topics/results/results.md) in six chapters, in the Task and rig pattern: no run passed, 100 against 220 demonstrations, on the robot, not solved, disagreements, and where the numbers live. Its figures draw only what the record states: the most rollouts at one slot against the 10 needed and the split of the 335 takes, the three runs the home page compares, Plain Bagel against Mango Pudding on the same 31 moves, and where the vial ended when a far or held-out slot was asked for, all as readings at commit 8065309. The page copies no run table; it links the website's Results page for the live numbers.

The menu entry "Results" opens the page and the record moves to the slug `results-record`. The 9 anchors of the old `results.html` resolve on the page. The chapter that compares the 100 and the 220 demonstrations has the ASCII id `the-100-against-the-220`, and the old anchor, which contains "π", is a span inside it: the kit's reader did not route to a chapter whose own id holds a non-ASCII character, and moved that chapter to the end.

Points the page author found in the record and left to it: the reading of Isaac 0.5 Expert's far slots does not say which rack; the reading "asked R2, it went to R1 three times" gives no count of tries; the record does not say what Mango Rice was trained from, only on what.

Checks: `docsite.py build`, `lint --strict` with 0 warnings and `build --check-reader`. In the browser in One chapter view at 375 × 812, 1024 × 768 and 1600 × 1000: no sideways overflow; no text below 11 px; smallest figure label, font size times scale, 12.2 px at 375, 12.4 px at 1024 and 23.8 px at 1600. The commit that contains this entry is its source identity.

## 2026-11-28: Task and rig gets a page for people, the first with the chapter reader

The owner asked for pages for people so the documentation uses the kit's chapter reader. Until now every menu entry was a record shown whole, which never gets the reader, so the reader was on in `docs/site/site.toml` and used by no page. `docs/topics/task-and-rig/index.md` is the first such page: seven chapters (the task, the arm, the five cameras, who sees what, commands, earlier rigs, not verified), with a rack schematic, a demonstrate-train-run flow, the rig photograph, the camera stills in tabs, a camera-by-model matrix and a command diagram, all drawn from the [task and rig record](topics/task-and-rig/task-and-rig.md). It says that the record was written by AI and not yet reviewed by a person.

The menu entry "Task and rig" opens the page. The record stays a registered source page under the new slug `task-and-rig-record`, because one slug belongs to one page; the comment in `site.toml` states the pattern for the other topics. The 14 anchors of the old `task-and-rig.html` still resolve on the page. Figures 1 and 5 carry a second, narrower drawing that the page shows below 360 px of figure width, so that their labels stay at 11 px or more on a phone.

Points the page author found in the record and left to it: the record does not say where the racks and the bin sit on the table, and the overhead still shows the bin beyond one rack, not between them; the rig photograph's "Rack 1" and "Rack 2" are not mapped to left and right; "mode" is used in the definition of a session without being defined; no table lists what the figures' colours mean. Whether the page gets slide faces is the owner's question; it has none.

Checks: `docsite.py build`, `lint --strict` with 0 warnings and `build --check-reader`. In the browser at 375 × 812, 1024 × 768 and 1600 × 1000 in the reader's dark theme: no sideways overflow; smallest figure label, font size times scale, Figure 1 16, 28.5 and 41.4 px, Figure 5 13, 13.6 and 24.6 px. The commit that contains this entry is its source identity.

## 2026-11-28: the demonstrations, models and training records point at the data instead of copying it

The [demonstrations](topics/demonstrations/demonstrations.md), [models](topics/models/models.md) and [training](topics/training/training.md) records copied generated data row by row as a snapshot of commit 8065309, as the results record did before. A copy goes stale with every rebuild of the data, and the kit's documentation rules give every fact one home. Each copied table is now a map: which file and key hold the values, what the fields mean, and which page or script shows or produces them. Section headings are unchanged, so their anchors still resolve.

- Demonstrations: the two coverage matrices (`coverage.demos` in `src/data/october.json`, `demos` in `src/data/ws220.json`), the word pools and recorded wordings, the held-out table, the batch sizes and the tables of published and earlier datasets (`src/data/datasets.json`). Kept: the two sets compared, the batch names of the data, the Data page and the Lab notes, the camera differences, the known problems, the training copies, "Where the sources disagree" and "Not verified".
- Models: "Per-model facts at a glance" (`src/data/registry.json`), the settings tables of the π0.5 runs, Isaac 0.5 Expert and Crispy Falafel (`hyper` in `src/data/experiments.json`), the FLUX camera table (`camera_choice` in `models.yaml`), the August policies and the planned and considered models (`src/data/models.json`). Kept: "All models", each model's facts and story, the settings each model does not share with the others, "Where sources disagree" and "Not verified".
- Training: "The runs" and its gradient norms (`src/data/training.json`), "Training logs per run" (`logs` in `models.yaml`), "Learning-rate schedules and lengths" (`hyper`) and the offline gate table (`src/data/gate.json`). Kept: the hardware and dates of each run, which are not in the data, the loss-curve readings, the Lab notes' tables, the 21 Oct probe from `src/lib/probe.ts`, "Where sources disagree" and "Not verified".

Each record now has a dated list of the readings it argues from, at commit 8065309. All were rechecked against `src/data/` and `models.yaml` at this commit, unchanged since 8065309, by a one-off script outside the repository. Demonstrations: the 100 have 32 moves, 75 rack to rack, 25 to the bin, none inside a rack; the 220 have 48 moves, 41 to the bin, 51 inside a rack, 128 rack to rack; the only gaps between trained slots in the 220 are L1 → L6 and L4 → L3; batches 70, 51 and 99 add up to 220 and 141,735 frames; 100 wordings across 32 moves, at most 4 for one move; pools 6, 4, 5, 4, 5 and 4, multiplying to 38,400 and 9,600. Models: the seven π0.5 runs with a config differ only in starting weights, peak learning rate, warm-up, decay, steps and passes; rollouts and left-out rollouts per model. Training: eight runs with a loss curve and their start and end losses; resumes at 8,000 (Plain Bagel, Mango Pudding), 7,000 and 8,000 (Spicy Chicken) and 10,000 (Crispy Falafel); the gate leaves home 9 of 9 at every checkpoint, follows the source at 2k and from 5k, never binds roles, reads 0 of 7 destination frames, errors 4.8° → 1.4° and 7.1° → 1.7°.

Checks: `docsite.py build` and `lint --strict` with 0 warnings, in a clean worktree with only this change. The commit that contains this entry is its source identity.

## 2026-11-28: the results record points at the data instead of copying it

The [results record](topics/results/results.md) copied the generated data: four tables of 22 runs, the confusion matrices, the accounts of each model and the home page's "What is not solved" values, as a snapshot of commit 8065309. A copy goes stale with every rebuild of the data, and the kit's documentation rules give every fact one home. The record now says where each kind of result lives (`src/data/results.json` keys, `src/data/rollouts.json`, `src/data/experiments.json`, `scoreRun` and `weakSlots` in `src/lib/score.ts`, the sort in `src/pages/results.astro`) and that the website build is the reproduction of the scores. Its readings of the data are kept as a dated list at commit 8065309; the comparison, the Lab notes' findings, "Where sources disagree" and "Not verified" are kept. The scores computed by a one-off script outside the repository are no longer stated as current; the record says so.

Rechecked against `src/data/` at this commit, unchanged since 8065309: 22 runs, 287 scored rollouts, at most 9 rollouts at one rack slot, 5 runs tried at a held-out destination, 61 sessions and 335 takes.

Checks: `docsite.py build` and `lint --strict` with 0 warnings, in a clean worktree with only this change. The commit that contains this entry is its source identity.

## 2026-11-28: known defects back in their owning record, terms list in the development conventions

`docs/open/defects.md` was a second list of owed work beside open work, which the kit's documentation rules do not allow ("Do not create a generic archive, review collection or second status system"). Its defects of the website, the scripts and the documentation site are now a section of the [website record](topics/website/website.md#known-defects), with their wording unchanged. Every defect keeps its own line in [open work](open/OPEN.md), now linking that section, so they stay as easy to see as the owner asked. The file was removed at the owner's request to fix it.

The kit's records rule asks for one list of renamed terms in the development conventions. [`docs/development/conventions.md`](development/conventions.md) now holds it: the terms with several names and the record that defines each, and the three names that need a decision ("held out", the page name of the camera `left_bottom`, the third vial colour), which were defects before. Open work routes each of those three to the conventions.

Checks: `docsite.py build` and `lint --strict`. The commit that contains this entry is its source identity.

## 2026-11-28: the documentation becomes the project's, with six subject records

Wrote the records of the project itself: task and rig, demonstrations, models, training, evaluation and results, each from the website's pages, `models.yaml`, the operator's notes, the Lab notes and the generated data under `src/data/` as of commit `8065309`. No number was re-derived from logs or recordings, which are not in this repository; the results table was recomputed from `src/data/results.json` with the definition in `src/lib/score.ts` and matches the website for the two runs compared (Isaac 0.5 Expert 61%, Plain Bagel 47%). Each record lists where its sources disagree. The documentation home, the project context and `README.md` now describe the project, not the website. The documentation menu lists the records and an entry that leads back to the website; the "Lab notes" menu button is gone and the notes stay reachable from the records and the Reference list. Why: the owner pointed out on 2026-11-28 that the repository is about vial-sort and the website is only its public face.

The first run of the deploy workflow rewritten in the entry below succeeded on 2026-11-28: the documentation home, the Lab notes list, one note and one redirect answered on the live site.

The defects found while writing moved out of the website record into `docs/open/defects.md`, each with its own line in open work, because the owner found them hard to see there. Open work also states that no person has read the records and that Sari Abdan reviews them (`docs/open/human-review.md`).

Checks: `docsite.py build` and `lint --strict` with 0 warnings. The commit that contains this entry is its source identity.

## 2026-11-28: Lab notes moved into the documentation, documentation published at /vial-sort/docs/

The four dated notes left the website (`src/pages/docs/`, with `src/layouts/Doc.astro` and the notes index page) and became records under `docs/experiments/`, registered in `docs/site/site.toml` under the page names of their old addresses. Their bodies are unchanged; the YAML frontmatter became the opening of each file. The deploy workflow now builds the website and the documentation and publishes the documentation under `/vial-sort/docs/`; `public/docs/` redirects the four old addresses. The website's menu entry "Lab notes" became "Docs". Why: the owner asked for the documentation at that address and for one kind of docs instead of two (2026-11-28).

Checks run by hand on Windows: `astro build` (12 pages), `docsite.py build`, `lint --strict` with 0 warnings, `publish`, and the merged `dist/` served with `astro preview`: the 13 internal links of the documentation home answered 200, and an old note address redirected to its new page. The workflow itself has not run. What could not be verified is listed in the website record under "Not verified". The commit that contains this entry is its source identity.

## 2026-11-28: documentation kit 6.0.0 adopted

Added the documentation kit as the `.docs-kit` submodule at `v6.0.0` and wrote the project's first records: project context, reading index, capability map, the website record and the code-migration plan. The starter's placeholder guide and its two figure fragments were not kept; they remain in `.docs-kit/examples/starter/`. `AGENTS.md` is now the kit's task router and replaces the Astro template text; `README.md` describes the project. Why: the repository had no documentation of its own beyond script headers.

Checks run on the Windows development machine with `PYTHONUTF8=1`: `docsite.py build` and `docsite.py lint --strict`. The website's own `astro build` was run as well. Nothing was measured. The commit that contains this entry is its source identity.

## 2026-11-28: home page and Results rework, not yet published

Local changes after commit `8d1cea6`: the home page was shortened and its introduction fits one screen at 1024×768; rollout videos became cards with a corner full-screen icon; the Results page shows at most two videos per row and opens on the run with the highest score; the home page's "In short" band names the run with the latest test day instead of the largest π0.5 run; the site address moved to `cognitive-software-labs.github.io`. Checked by `astro build` and by looking at the pages at 1024×768, 1600×950 and 375 px wide. The commit that contains this entry is its source identity.
