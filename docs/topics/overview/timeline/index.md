+++
title = "How the project got here"
brand_sub = "the whole project · first campaign · first models · the 220 · scoring and Isaac · review and code · where the detail is"
description = "The project from June to 7 December 2026 in five phases: demonstrations, training runs, arm tests and the work on the records, each dated from the data or from the record that states it."
page_only = "gathers the dates that the data and the records hold into one timeline, each linked to its record; it states no fact of its own"
components = ["toc", "nav", "filelinks", "vs-explore"]
page_css = ["build-sheet.css", "../site/assets/structure.css", "../site/assets/vs-figures.css", "../site/assets/overview.css"]
toc = [["Overview", "#overview"], ["The whole project", "#the-whole-project"], ["First campaign", "#the-first-campaign"], ["First models", "#the-first-models"], ["The 220", "#the-220"], ["Scoring and Isaac", "#scoring-and-isaac"], ["Review and code", "#review-and-code"], ["The detail", "#where-the-detail-is"]]
+++

# How the project got here

<section class="card" id="overview">

<p class="opening-kind"><span class="opening-label">Overview · how it got here</span><span class="opening-scope">Gathers from the records; adds no fact</span></p>

## How the project got here <span class="opening-sub">— what happened when, from June to 7 December 2026</span>

<p class="bs-lead">Five phases: a first campaign on another rig, the first models on the current rig, the 220 demonstrations and the π0.5 retrains, the scoring and the Isaac models, then the review of the records, the move of the code and the five-camera Isaac test.</p>

<p class="opening-records">Gathered from the data in <code>src/data/</code> (the days of every arm test, recording and upload) and from the records of <a href="task-and-rig-record.html">the task and rig</a>, <a href="demonstrations-record.html">demonstrations</a>, <a href="models-record.html">models</a>, <a href="training-record.html">training</a>, <a href="evaluation-record.html">evaluation</a>, <a href="results-record.html">results</a> and <a href="website.html">the website</a>, the <a href="lab-notes.html">Lab notes</a> and the <a href="docs.worklog.md.html">worklog</a>. Every other date in the figures is checked, word for word, against the record that states it.</p>

<p class="ov-pages"><span>Overview, page 2 of 6</span> <a href="where-it-stands.html">Where the project stands</a> · <b>How the project got here</b> · <a href="what-was-tried.html">What was tried, and what came of it</a> · <a href="what-went-wrong.html">What went wrong, and how it was found</a> · <a href="decisions.html">Who decided what, and why</a> · <a href="glossary.html">What every name means</a></p>

<ol class="opening-plan" start="2" aria-label="Chapters of this page">
<li><a href="#the-whole-project">The whole project</a></li>
<li><a href="#the-first-campaign">First campaign</a></li>
<li><a href="#the-first-models">First models</a></li>
<li><a href="#the-220">The 220</a></li>
<li><a href="#scoring-and-isaac">Scoring and Isaac</a></li>
<li><a href="#review-and-code">Review and code</a></li>
<li><a href="#where-the-detail-is">The detail</a></li>
</ol>

</section>

<section class="card" id="the-whole-project">

## The first campaign ran through the summer on another rig; everything since late September is on the current rig

<p class="bs-lead">From the first FLUX scripts in late September to the five-camera Isaac test on 7 December, every demonstration, training run and arm test of the study is on the current rig.</p>

<!-- include: fragments/overview/timeline/whole-project.html -->

<a href="#fig-whole-project">Figure 1</a> puts the phases on one axis. Click a numbered band to read what happened in that phase and which records keep it; turn a family or a kind of mark off to see the rest alone. The chapters below draw each phase on its own, one row per model or piece of work, with every date linked to its record, and each has the same <i>Show</i> buttons. Each figure's marks are the same: a bar for a training run, a filled diamond for a scored arm test, a hollow one for a test that was not scored, a square for demonstrations, a dot for work on the records, the site or the code, and a red cross for a problem.

</section>

<section class="card" id="the-first-campaign">

## The first campaign, June to early September, ran on another rig; only <span class="nocase">π0.5</span> was carried through to an arm test

<p class="bs-lead">The Jetson Thor rig had three cameras. ACT, GR00T, π0 and π0.5 were set up on it; only π0.5 was deployed and evaluated, with 79 human-scored rollouts over 15 commands on 22–24 August.</p>

<!-- include: fragments/overview/timeline/phase-campaign.html -->

- **June to early September 2026:** the first campaign on the Jetson Thor rig, with ACT, GR00T, π0 and π0.5 ([the first campaign's files](../../lab/history/history.md)).
- **7 June to 22 August:** six earlier demonstration sets uploaded, from 40 to 150 episodes ([demonstrations record, earlier sets](demonstrations-record.html#earlier-demonstration-sets)).
- **July:** the Isaac Sim work, in simulation ([the first campaign's files](../../lab/history/history.md)).
- **22–24 August:** π0.5 evaluated, 79 human-scored rollouts over 15 commands ([task and rig record, earlier rigs](task-and-rig-record.html#earlier-rigs); [models record, the August policies](models-record.html#the-august-policies)).

The records give the campaign's span only in words, so <a href="#fig-phase-campaign">Figure 2</a> draws its edges soft.

</section>

<section class="card" id="the-first-models">

## The first models on the current rig, late September to 21 October, were FLUX 3 Action and then <span class="nocase">π0.5</span> on the 100 demonstrations

<p class="bs-lead">The 100 demonstrations were recorded on 14 October. The models trained on them learned to read the destination off the picture rather than the command.</p>

<!-- include: fragments/overview/timeline/phase-october.html -->

- **Late September and early October:** Flux five, the first FLUX 3 Action scripts on the workstation ([the first campaign's files](../../lab/history/history.md)).
- **5 to 7 October:** Sweet Corn; its first launch died at step 141, it trained on 6 October and ran on the arm on 7 October, not scored ([training record, the runs](training-record.html#the-runs); [models record](models-record.html#sweet-corn)).
- **14 October:** the 100 demonstrations recorded and published ([demonstrations record](demonstrations-record.html#the-100-demonstrations)).
- **14 to 19 October:** Crispy Falafel and Spicy Chicken trained and tested ([training record, the runs](training-record.html#the-runs)).
- **19 October:** Pretzel One and Pretzel Two, two short fine-tunes ([training record](training-record.html#the-short-fine-tunes-and-patched-checkpoints)).
- **19 to 21 October:** Mango Rice trained overnight and first tested on 21 October ([models record](models-record.html#mango-rice)).

Why these models read the destination off the picture is in the [training record](training-record.html#why-the-first-models-read-the-destination-off-the-picture).

</section>

<section class="card" id="the-220">

## From 28 October to 10 November, 150 new demonstrations made the command name the destination, and <span class="nocase">π0.5</span> was retrained on the 220

<p class="bs-lead">Two new recordings, the first retrain that broke at the grasp, its fix, and two retrains on the university cluster: Mango Pudding and Plain Bagel.</p>

<!-- include: fragments/overview/timeline/phase-the-220.html -->

- **28 October and 3 November:** 51 and then 99 demonstrations, one layout recorded three times with three destinations ([demonstrations record, the batches](demonstrations-record.html#recording-batches-of-the-220)).
- **4 November:** Mango Lassi trained and tested with its patched copies Mango Sorbet and Mango Chutney. A normalisation mismatch made it fail at the grasp ([training record](training-record.html#the-mismatch-that-broke-mango-lassi)).
- **4 November, 18:31 to 18:33:** the across-the-table camera, `left_top`, was bumped; every arm test since ran with it moved ([task and rig record](task-and-rig-record.html#camera-position-changes)).
- **6 to 7 November:** Mango Pudding and Plain Bagel trained on the university cluster ([training record](training-record.html#the-retrains-on-the-university-cluster)); tested on 8–9 and 9 November ([Lab notes](lab-notes.html)).
- **10 November:** the 220 and the two new sets published ([demonstrations record](demonstrations-record.html#where-the-data-is-published)).

</section>

<section class="card" id="scoring-and-isaac">

## From 23 to 29 November the scoring was settled, Plain Bagel ran its second round, and both Isaac models were trained

<p class="bs-lead">The week with the most decisions: how a rollout is scored, what to try next, and the first models of a third family, Isaac 0.5.</p>

<!-- include: fragments/overview/timeline/phase-november.html -->

- **23 and 24 November:** the notes become the score, n counts every rollout, three outcome stages, a missed drop fails ([evaluation record](evaluation-record.html#decisions-behind-the-scoring)).
- **24 November:** Plain Bagel's second round, blocks 32 to 82 ([evaluation record, the notes format](evaluation-record.html#the-notes-format)).
- **24 to 27 November:** Isaac 0.5 Expert trained on two cameras and tested on 42 moves ([models record](models-record.html#isaac-05-expert)).
- **25 and 27 November:** no lookup table, the aim is the held-out slots, target-first dropped ([results record](results-record.html#what-was-decided-about-the-held-out-slots)).
- **27 to 29 November:** Isaac Apple trained on all five cameras ([training record](training-record.html#decisions-about-the-five-camera-run)).
- **28 November:** the documentation kit adopted, the records written and the documentation published ([worklog](docs.worklog.md.html#2026-11-28-documentation-kit-600-adopted)).

</section>

<section class="card" id="review-and-code">

## From 3 to 7 December the records were reviewed, the code moved into lab/, and Isaac Apple was tested on the arm

<p class="bs-lead">A week of closing loops: open points, names, the hero video, the review of eight records, the code, a README, then the five-camera test on the same 42 moves as Isaac 0.5 Expert.</p>

<!-- include: fragments/overview/timeline/phase-december.html -->

- **3 December:** nine open points closed, among them the names of a camera and a vial colour ([worklog](docs.worklog.md.html#2026-12-03-nine-open-points-closed)).
- **4 December:** the hero video refilmed from the rig's own camera ([website record](website.html#hero-video)); Isaac Apple tested without the arm ([models record](models-record.html#isaac-apple)).
- **5 and 6 December:** Sari Abdan reviewed eight of the nine records ([review by a person](docs.open.human-review.md.html)); the code moved into `lab/` ([code migration plan](docs.topics.code-migration.code-migration.md.html#step-3-decisions-for-the-person)).
- **6 December:** four tries of the five-camera model without a recording, with USB dropouts ([Lab note](isaac-5cam-arm-test.html#tries-on-6-december-before-the-test)); a README for the whole repository ([worklog](docs.worklog.md.html#2026-12-06-a-readme-for-the-whole-repository-with-pictures)).
- **7 December:** Isaac Apple on the arm, 17 of 42 in the asked slot against Isaac 0.5 Expert's 20 ([Lab note](isaac-5cam-arm-test.html#what-it-shows)).

</section>

<section class="card" id="where-the-detail-is">

## Where the detail is: the records keep each date with its source, and some dates are given only in words

<p class="bs-lead">The timeline is the short form. Each record's section gives the times, the logs and the reasons.</p>

<div class="bs-checks open-points">
<div class="bs-check"><span class="bs-badge bs-off">In words only</span><h3>The first campaign</h3><p>“June to early September”, “July” and “late September and early October” are the records' own words; no file in this repository dates them more closely.</p></div>
<div class="bs-check"><span class="bs-badge bs-ok">From the data</span><h3>Arm tests and uploads</h3><p>The days of every arm test come from <code>src/data/results.json</code>, the recording and upload days from <code>src/data/ws220.json</code> and <code>src/data/datasets.json</code>.</p></div>
<div class="bs-check"><span class="bs-badge bs-ok">After 7 December</span><h3>The documentation rebuild</h3><p>On 12 December Sari Abdan chose to leave the website as it is and to rebuild this documentation (<a href="docs.project_context.md.html#project-choices">project choices</a>).</p></div>
</div>

Why each step was taken is on <a href="decisions.html">Who decided what, and why</a>; what each attempt showed on <a href="what-was-tried.html">What was tried</a>; the names of the models and sets on <a href="glossary.html">What every name means</a>.

</section>
