+++
title = "How to"
brand_sub = "the four tasks · run a rollout · write the notes · update the site · train · known problems"
description = "The commands to run a rollout, write the operator's notes, update the site and train, with the machine each runs on, and the known problems of the code."
page_only = "explains the architecture record (docs/topics/architecture/architecture.md), its how-tos and known problems; it adds nothing to the record"
components = ["toc", "nav", "filelinks", "vs-explore"]
page_css = ["build-sheet.css", "../site/assets/structure.css", "../site/assets/vs-figures.css"]
toc = [["Overview", "#overview"], ["Four tasks", "#the-four-tasks"], ["A rollout", "#run-a-rollout"], ["The notes", "#write-the-notes"], ["The site", "#update-the-site"], ["Train", "#train"], ["Problems", "#known-problems"]]
+++

# How to

<section class="card" id="overview">

<p class="opening-kind"><span class="opening-label">Architecture · explanation</span><span class="opening-scope">Explains its record; adds no rule or result</span></p>

## How to <span class="opening-sub">— run a rollout, write the notes, update the site, train</span>

<p class="bs-lead">Four tasks keep the project going. A rollout starts from a menu on the workstation; the operator's notes are one line per move, typed at the robot; one script turns the notes into the website; and training starts from a menu, from a script, or as a job on the cluster.</p>

<p class="opening-records">Explains the <a href="architecture-record.html">architecture record</a>, sections <a href="architecture-record.html#how-tos">how-tos</a> and <a href="architecture-record.html#known-problems">known problems</a>; adds nothing to it. The commands are those of the code at commit <code>190d318</code>; none was run for the record.</p>

<ol class="opening-plan" start="2" aria-label="Chapters of this page">
<li><a href="#the-four-tasks">Four tasks</a></li>
<li><a href="#run-a-rollout">A rollout</a></li>
<li><a href="#write-the-notes">The notes</a></li>
<li><a href="#update-the-site">The site</a></li>
<li><a href="#train">Train</a></li>
<li><a href="#known-problems">Problems</a></li>
</ol>

</section>

<section class="card" id="the-four-tasks">

## Every task is a few commands, and nearly all of them run on the workstation

<p class="bs-lead">The arm, the recordings and the data folder are on the workstation, so almost every step runs there. Only this documentation's figures and build run on any machine with the repository.</p>

<!-- include: fragments/system/how-to/steps.html -->

<a href="#fig-steps">Figure 1</a> lists the steps of each task with its exact command. Pick a task, then click a step for its command and the machine it runs on ([how-tos](architecture-record.html#how-tos)).

<!-- include: fragments/system/how-to/who-runs.html -->

<a href="#fig-who-runs">Figure 2</a> sets every step against the place it runs. Writing the notes happens at the robot; a session's commands are typed in the session; the cluster's jobs are submitted on its login node.

</section>

<section class="card" id="run-a-rollout">

## A rollout is `bash lab/rollout/rollout.sh`, then `/go`, `/note` and `/stop`

<p class="bs-lead">The menu asks for a model and a checkpoint and starts its launcher. In the session, <code>/go R3 L1</code> runs a take, <code>/note</code> records what happened and <code>/stop</code> ends it; π0.5 and Isaac 0.5 then upload the recording.</p>

<!-- include: fragments/system/how-to/menu.html -->

<a href="#fig-menu">Figure 3</a> is what the menu asks, in order. Enter picks the newest run and its last checkpoint. For FLUX 3 Action it also asks for raw or EMA weights. When a training is on the GPU it lists it and asks "run anyway?". `DRY_RUN=1 bash lab/rollout/rollout.sh` prints the command instead of running it ([run a rollout](architecture-record.html#run-a-rollout)).

<!-- include: fragments/system/how-to/session.html -->

<a href="#fig-session">Figure 4</a> is a session from launch to upload. The arm starts every rollout from the home pose, and the operator puts the vials back by hand before each one. The arm tests of the Isaac models ran their 42 moves in eight blocks of five or six ([evaluation record, session settings](evaluation-record.html#session-settings-recorded-in-the-lab-notes)).

<div class="scroll" role="region" aria-label="The commands typed during a rollout session" tabindex="0" data-reader-horizontal>

| Typed | Does |
|---|---|
| `/go R3 L1` | set the move, then start a take |
| `/note <what happened>` | note the last take |
| `/reset` | stop the take, arm back home |
| `/stop` | end the session |

</div>

A failed upload can be run again by hand: `lab/.venv/bin/python lab/publishing/upload_session.py <recording folder>`.

</section>

<section class="card" id="write-the-notes">

## The notes are one line per move, written at the robot in the guide's words

<p class="bs-lead">Each line is the move's number, where the vial started, where it should go, and what happened. <code>scripts/notes_to_yaml.py</code> reads the part after the last "then" and stops on a line it cannot read, so nothing is guessed.</p>

<!-- include: fragments/system/how-to/note-line.html -->

<a href="#fig-note-line">Figure 5</a> is the writing guide. Pick what happened to see what to write. The first line of the file names the model, such as `A 16000: plain bagel`. The guide is owned by the [evaluation record](evaluation-record.html#the-notes-format).

<!-- include: fragments/system/how-to/notes-flow.html -->

<a href="#fig-notes-flow">Figure 6</a> follows a line to the score. `scripts/notes_to_yaml.py` turns `notes/<name>.txt` into `notes/<name>.yaml`; `scripts/build_data.py` scores the sessions from the yaml; the score of a run is defined once, in `src/lib/score.ts` ([write the operator's notes](architecture-record.html#write-the-operators-notes)).

</section>

<section class="card" id="update-the-site">

## `scripts/update_site.py` turns the notes into the site; it pushes to `main` unless given `--no-deploy`

<p class="bs-lead">It runs every step from the notes to a rebuilt site, with checks between them. A push to <code>main</code> publishes both sites, so it needs the person's go; <code>--no-deploy</code> checks and rebuilds only.</p>

<!-- include: fragments/system/how-to/update-steps.html -->

<a href="#fig-update-steps">Figure 7</a> is what the script runs. It needs the data folder with the recordings, so it runs on the workstation. It stops for the wrong reason on notes for a model the site does not have yet, a known defect. The [website record](website.html#where-the-numbers-come-from) owns this path, and records that Sari Abdan has not published with the script yet.

<div class="scroll" role="region" aria-label="Training commands by task" tabindex="0" data-reader-horizontal>

| To | Command |
|---|---|
| check and rebuild only | `lab/.venv/bin/python scripts/update_site.py --no-deploy` |
| check, rebuild and publish | `lab/.venv/bin/python scripts/update_site.py` |
| redraw this documentation's figures | `python3 scripts/docs_figures` |
| check them without writing | `python3 scripts/docs_figures --check` |

</div>

</section>

<section class="card" id="train">

## π0.5 and FLUX 3 Action train from a menu, Isaac 0.5 from its own script, and the cluster from jobs

<p class="bs-lead">On the workstation, <code>bash lab/training/train_menu.sh</code> starts a π0.5 or FLUX 3 Action training as a systemd unit; Isaac 0.5 has <code>train_expert_ws.sh</code>. On the cluster, π0.5 runs as chained 12-hour jobs. A job for Isaac 0.5 exists there too, but both Isaac models trained on the workstation; FLUX 3 Action has no job there.</p>

<!-- include: fragments/system/how-to/train-choice.html -->

<a href="#fig-train-choice">Figure 8</a> picks the command by family and place. The menu refuses to start while a recording, a rollout or another training runs. The Isaac 0.5 training is the systemd user service `isaac-expert`, which restarts after a crash or a reboot; `systemctl --user disable --now isaac-expert` stops it for good ([train](architecture-record.html#train)).

<!-- include: fragments/system/how-to/cluster-chain.html -->

<a href="#fig-cluster-chain">Figure 9</a> is how a cluster job chain runs. Submit once from `~/lerobot` on the login node. Each job queues its successor first, and after each checkpoint it checks whether the next one still fits in its time limit; if not, it stops and the successor resumes from the last checkpoint. `bash lab/training/cluster/progress_cluster.sh` follows it from the workstation. The [record's training how-to](architecture-record.html#train) links the lab guide, and the [training record](training-record.html#the-retrains-on-the-university-cluster) has the retrains that ran this way.

</section>

<section class="card" id="known-problems">

## Known problems and what is left open

<p class="bs-lead">None of these is fixed. Four were recorded before; seven were found in the code while the architecture record was written.</p>

<!-- include: fragments/system/how-to/problems.html -->

<a href="#fig-problems">Figure 10</a> lists them. The one that changes a habit: `flux.sh` has no upload step after `/stop`, though the lab guide says the launchers upload then ([known problems](architecture-record.html#known-problems)).

<div class="bs-checks open-points">
<div class="bs-check"><span class="bs-badge bs-bad">Found in the code</span><h3>FLUX 3 Action's recordings</h3><p>No upload after <code>/stop</code>; <code>upload_session.py</code> can upload one by hand.</p></div>
<div class="bs-check"><span class="bs-badge bs-wait">Recorded</span><h3>The site script's wrong reason</h3><p>It stops on notes for a model the site lacks with a message about the first line.</p></div>
<div class="bs-check"><span class="bs-badge bs-off">Not verified</span><h3>Where the operator types</h3><p>The launchers turn the viewer off over ssh, so a session can run from another machine's terminal; whether the tests did is not recorded.</p></div>
</div>

</section>
