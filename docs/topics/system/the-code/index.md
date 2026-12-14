+++
title = "The code"
brand_sub = "the folders · the data path · two sites · left open"
description = "Where the project's code lives and how its parts hand data on: every folder with its purpose, which folder calls which, the data path from the arms to the website, and the two sites."
page_only = "explains the architecture record (docs/topics/architecture/architecture.md), the data path and the code map; it adds nothing to the record"
components = ["toc", "nav", "filelinks", "vs-explore"]
page_css = ["build-sheet.css", "../site/assets/structure.css", "../site/assets/vs-figures.css"]
toc = [["Overview", "#overview"], ["The folders", "#the-folders"], ["The data path", "#the-data-path"], ["Two sites", "#two-sites"], ["Left open", "#what-is-left-open"]]
+++

# The code

<section class="card" id="overview">

<p class="opening-kind"><span class="opening-label">Architecture · explanation</span><span class="opening-scope">Explains its record; adds no rule or result</span></p>

## The code <span class="opening-sub">— where everything is, and how data moves through it</span>

<p class="bs-lead"><code>lab/</code> holds the code that records, trains, runs and scores; <code>scripts/</code> turns the results into the website's data; <code>src/</code> and <code>public/</code> are the website; <code>docs/</code> holds the records. The datasets, recordings and checkpoints are not here: they stay in the workstation's data folder and on Hugging Face.</p>

<p class="opening-records">Explains the <a href="architecture-record.html">architecture record</a>, sections <a href="architecture-record.html#the-code-map">the code map</a> and <a href="architecture-record.html#the-data-path">the data path</a>; adds nothing to it. The file counts are the record's <a href="architecture-record.html#readings-of-2026-12-13-from-the-code">readings of 2026-12-13</a>, at commit <code>190d318</code>.</p>

<ol class="opening-plan" start="2" aria-label="Chapters of this page">
<li><a href="#the-folders">The folders</a></li>
<li><a href="#the-data-path">The data path</a></li>
<li><a href="#two-sites">Two sites</a></li>
<li><a href="#what-is-left-open">Left open</a></li>
</ol>

</section>

<section class="card" id="the-folders">

## `lab/` is the code; more than half of its files are the archive of the first campaign

<p class="bs-lead">Of the 266 files in <code>lab/</code>, 142 are <code>lab/history/</code>, kept to be read. The working code is in nine folders beside it: rollout, training, recording, evaluation, the rig, publishing, the Quest, the 3D viewer and the config.</p>

<!-- include: fragments/system/the-code/folders.html -->

<a href="#fig-folders">Figure 1</a> draws every folder by its tracked files at commit `190d318`. Hide `lab/history/` and the working code stands out. `public/` is large because it holds the website's videos and posters. Click a folder for what it is for and where to start reading ([the code map](architecture-record.html#the-code-map)). The lab guide, which the record links, lists each file of `lab/`.

<div class="scroll" role="region" aria-label="Where to start reading for each task" tabindex="0" data-reader-horizontal>

| To find | Start in |
|---|---|
| Running a model on the arm | `lab/rollout/` |
| Training | `lab/training/` |
| Recording and fixing datasets | `lab/recording/` |
| Scoring from the arm | `lab/evaluation/` |
| The site's data | `scripts/update_site.py`, `scripts/build_data.py` |
| This documentation's figures | `scripts/docs_figures/` |

</div>

<!-- include: fragments/system/the-code/calls.html -->

<a href="#fig-calls">Figure 2</a> shows which folder calls which. The rollout launchers are the hub: they use `lab/rig/` for the devices and the home pose, `lab/config/` for the cameras, `lab/publishing/` for the upload and `lab/evaluation/` for reading commands. `scripts/` reaches into `lab/` too: it reads the commands, the recording sheets and two tables of the archive ([who calls whom](architecture-record.html#who-calls-whom-across-folders)).

</section>

<section class="card" id="the-data-path">

## Data goes from the arms to a model and back to the arm, then from the operator's notes to the website

<p class="bs-lead">Demonstrations are recorded, fixed and trained on; the model runs on the arm; the operator's notes become the website's data. Hugging Face keeps the datasets, the recordings and the checkpoint backups.</p>

<!-- include: fragments/system/the-code/pipeline.html -->

<a href="#fig-pipeline">Figure 3</a> is the data path end to end. The top row makes a model: teleoperate, record, fix and build, train, run on the arm. The second row, right to left, turns an arm test into the website: the notes, `notes_to_yaml.py`, `build_data.py`, the website's build, GitHub Pages. Every training set so far was recorded with the leader arm; the Quest is an alternative input. `scripts/update_site.py` runs the second row with checks between the steps ([the data path](architecture-record.html#the-data-path)).

<!-- include: fragments/system/the-code/stores.html -->

<a href="#fig-stores">Figure 4</a> shows where each kind of file lives. Only the code, the records, the notes and the website's generated data and media are in this repository. The recordings, checkpoints and logs stay in `~/lerobot` on the workstation, and `LAB_DATA` names that folder. The cluster has its own clone at `~/vial-sort` and its own `~/lerobot` ([where each kind of file lives](architecture-record.html#where-each-kind-of-file-lives)).

</section>

<section class="card" id="two-sites">

## "The site" means two things: the website and this documentation, built side by side and published together

<p class="bs-lead">Astro builds the website from <code>src/</code> and <code>public/</code>; the documentation kit builds this site from <code>docs/</code>. Both read <code>src/data/*.json</code>, and one push to <code>main</code> publishes both.</p>

<!-- include: fragments/system/the-code/two-sites.html -->

<a href="#fig-two-sites">Figure 5</a> lights one site at a time. The website draws its charts in the browser from `src/data/*.json`. This documentation draws its figures ahead of time with `scripts/docs_figures`, from the same files and from the records ([two sites](architecture-record.html#two-sites)).

<div class="scroll" role="region" aria-label="The website and the documentation site compared" tabindex="0" data-reader-horizontal>

| | The website | The documentation site |
|---|---|---|
| Source | `src/`, `public/` | `docs/` |
| Built by | `npm run build` | `.docs-kit/docsite.py build` |
| Address | `/vial-sort/` | `/vial-sort/docs/` |

</div>

<!-- include: fragments/system/the-code/deploy.html -->

<a href="#fig-deploy">Figure 6</a> is what a push to `main` does. The workflow builds the website with Node 24, builds and strictly lints the documentation with Python 3.12, and copies it into `dist/docs/`. A lint error stops the website's publication too. There is no staging site, so a push is a publication and needs the person's go ([website record, publishing](website.html#publishing)).

</section>

<section class="card" id="what-is-left-open">

## What is left open

<p class="bs-lead">The code needs things this repository does not hold, and the site's scripts still read the old data folder.</p>

<!-- include: fragments/system/the-code/outside.html -->

<a href="#fig-outside">Figure 7</a> shows what the code needs from outside this repository. LeRobot comes from the private fork `lerebot`, so setting up `lab/` needs a login with access to it. Isaac 0.5 runs in Perceptron's LeRobot in `~/isaac/lerobot`.

<div class="bs-checks open-points">
<div class="bs-check"><span class="bs-badge bs-wait">Open</span><h3>Repoint the site's scripts</h3><p>They still read the data, and some code, from <code>~/lerobot</code>: step 5 of the <a href="docs.topics.code-migration.code-migration.md.html#step-5-repoint-and-retire">code migration</a>.</p></div>
<div class="bs-check"><span class="bs-badge bs-off">Not verified</span><h3>Data to the cluster</h3><p>No script in <code>lab/</code> copies datasets or checkpoints between the workstation and the cluster.</p></div>
<div class="bs-check"><span class="bs-badge bs-off">Frozen</span><h3>The counts</h3><p>The file counts are those of commit <code>190d318</code>; the working tree has more under <code>docs/</code> and <code>scripts/docs_figures/</code>.</p></div>
</div>

The record's [not verified](architecture-record.html#not-verified) lists the rest. [How to](how-to.html) gives the commands for each part.

</section>
