+++
title = "What every name means"
brand_sub = "the task · places · cameras · testing and scoring · data sets · models · how models work · where things run · colours · where the detail is"
description = "Every name the documentation uses, each with a short meaning and a link to the record that defines it: the task, the slots, the cameras, the scoring terms, the data sets, the models and the colours of the figures."
page_only = "gathers the terms and names that the records define, each linked to its defining record; it defines no term of its own"
components = ["toc", "nav", "filelinks", "vs-explore"]
page_css = ["build-sheet.css", "../site/assets/structure.css", "../site/assets/vs-figures.css", "../site/assets/overview.css"]
toc = [["Overview", "#overview"], ["The task", "#the-task"], ["Places", "#places"], ["Cameras", "#cameras"], ["Testing and scoring", "#testing-and-scoring"], ["Data sets", "#data-sets"], ["Models", "#models"], ["How models work", "#how-the-models-work"], ["Where things run", "#where-things-run"], ["Colours", "#colours"], ["The detail", "#where-the-detail-is"]]
+++

# What every name means

<section class="card" id="overview">

<p class="opening-kind"><span class="opening-label">Overview · every name</span><span class="opening-scope">Gathers from the records; defines no term</span></p>

## What every name means <span class="opening-sub">— every name the pages use, and where it is defined</span>

<p class="bs-lead">The words of the task, the slots of the table, the five cameras, the scoring terms, the data sets, the models with all their other names, and the colours of the figures. Each row links the record that defines it.</p>

<p class="opening-records">Gathered from the <a href="docs.development.conventions.md.html#terms">terms of the development conventions</a>, the <a href="evaluation-record.html#terms">terms of the evaluation record</a>, and the records of <a href="task-and-rig-record.html">the task and rig</a>, <a href="demonstrations-record.html">demonstrations</a> and <a href="models-record.html">models</a>. Where a term has older names, the row gives them so that an old note can still be read.</p>

<p class="ov-pages"><span>Overview, page 6 of 6</span> <a href="where-it-stands.html">Where the project stands</a> · <a href="timeline.html">How the project got here</a> · <a href="what-was-tried.html">What was tried, and what came of it</a> · <a href="what-went-wrong.html">What went wrong, and how it was found</a> · <a href="decisions.html">Who decided what, and why</a> · <b>What every name means</b></p>

<ol class="opening-plan" start="2" aria-label="Chapters of this page">
<li><a href="#the-task">The task</a></li>
<li><a href="#places">Places</a></li>
<li><a href="#cameras">Cameras</a></li>
<li><a href="#testing-and-scoring">Testing and scoring</a></li>
<li><a href="#data-sets">Data sets</a></li>
<li><a href="#models">Models</a></li>
<li><a href="#how-the-models-work">How models work</a></li>
<li><a href="#where-things-run">Where things run</a></li>
<li><a href="#colours">Colours</a></li>
<li><a href="#where-the-detail-is">The detail</a></li>
</ol>

</section>

<section class="card" id="the-task">

## A command names a source slot and a destination; one attempt of the arm at it is a rollout

<p class="bs-lead">A person types one sentence, the command, and the follower arm takes one vial from the named slot and puts it in the named destination. Nobody steers it while it runs.</p>

<!-- include: fragments/overview/glossary/command-parts.html -->

<a href="#fig-command-parts">Figure 1</a> takes one command apart: the code the operator types, `/go R3 L6`, becomes one sentence, and each part of that sentence names the source or the destination by number and rack. The first 100 demonstrations wrote each part several ways; the 220 and every training copy write it one way.

<!-- include: fragments/overview/glossary/run-session-take.html -->

<a href="#fig-run-session-take">Figure 2</a> shows how the words of a test nest: a run is one model at one checkpoint in one mode, a session one launch of the rollout program, a take one recorded episode, and a rollout the take that counts.

<div class="scroll" role="region" aria-label="Terms of the task" tabindex="0" data-reader-horizontal>
<table class="gl-table">
<thead><tr><th scope="col">Term</th><th scope="col">Meaning</th><th scope="col">Defined in</th></tr></thead>
<tbody>
<tr><th scope="row">Command</th><td>The sentence typed to the robot. It names a source and a destination by position, never by colour. Older name: “prompt”.</td><td><a href="task-and-rig-record.html#the-task">Task and rig, the task</a></td></tr>
<tr><th scope="row">Wording</th><td>One way of phrasing a command.</td><td><a href="task-and-rig-record.html#the-task">Task and rig, the task</a></td></tr>
<tr><th scope="row">Move</th><td>One source slot and one destination, written R3 → L6 (in the data <code>R3-&gt;L6</code>). A destination can also be the bin.</td><td><a href="task-and-rig-record.html#the-task">Task and rig, the task</a></td></tr>
<tr><th scope="row">Source, destination</th><td>The source is the slot the vial starts in; the destination is the slot, or the bin, it must end in.</td><td><a href="task-and-rig-record.html#the-task">Task and rig, the task</a></td></tr>
<tr><th scope="row">Demonstration</th><td>One move recorded by a person driving the leader arm while the follower arm copied it, with all cameras and joint positions logged. One episode of a dataset.</td><td><a href="demonstrations-record.html#what-a-demonstration-is">Demonstrations, what a demonstration is</a></td></tr>
<tr><th scope="row">Rollout</th><td>One autonomous attempt by the robot at one command, from the moment it is started until it stops or the session ends.</td><td><a href="evaluation-record.html#terms">Evaluation, terms</a></td></tr>
<tr><th scope="row">Session</th><td>One launch of the rollout program. It holds several rollouts with the same checkpoint, mode and lighting.</td><td><a href="evaluation-record.html#terms">Evaluation, terms</a></td></tr>
<tr><th scope="row">Take</th><td>One recorded episode of a session. A noted move can have several takes; the last is the rollout, the earlier ones are restarts.</td><td><a href="evaluation-record.html#terms">Evaluation, terms</a></td></tr>
<tr><th scope="row">Checkpoint</th><td>The model's weights saved at one training step; “12k” is the checkpoint after 12,000 steps.</td><td><a href="evaluation-record.html#terms">Evaluation, terms</a></td></tr>
<tr><th scope="row">Run</th><td>One model at one checkpoint in one mode, such as Isaac 0.5 Expert · 21k · sync. A row of the website's Results page.</td><td><a href="evaluation-record.html#terms">Evaluation, terms</a></td></tr>
<tr><th scope="row">Sync mode</th><td>The robot pauses while the model computes its next chunk of actions, then runs the chunk.</td><td><a href="evaluation-record.html#terms">Evaluation, terms</a></td></tr>
<tr><th scope="row">RTC</th><td>Real-time chunking: the model computes the next chunk while the arm is still running the last one. π0.5 supports it; FLUX 3 Action does not.</td><td><a href="evaluation-record.html#terms">Evaluation, terms</a></td></tr>
</tbody>
</table>
</div>

</section>

<section class="card" id="places">

## Two racks of six slots and a bin; slots 2, 4 and 5 are held out as destinations

<p class="bs-lead">Every page draws the table the same way: left rack, bin, right rack, slots 1 to 6 from left to right in each. A slot's code is its rack's letter and its number.</p>

<!-- include: fragments/overview/glossary/slot-map.html -->

<div class="scroll" role="region" aria-label="Places on the table" tabindex="0" data-reader-horizontal>
<table class="gl-table">
<thead><tr><th scope="col">Name</th><th scope="col">Meaning</th><th scope="col">Defined in</th></tr></thead>
<tbody>
<tr><th scope="row">Left rack, L1 … L6</th><td>The rack to the left of the follower arm, read from the arm's point of view. The top rack in the overhead camera.</td><td><a href="task-and-rig-record.html#racks-slots-and-the-bin">Task and rig, racks and slots</a></td></tr>
<tr><th scope="row">Right rack, R1 … R6</th><td>The other rack: the bottom one in the overhead camera.</td><td><a href="task-and-rig-record.html#racks-slots-and-the-bin">Task and rig, racks and slots</a></td></tr>
<tr><th scope="row">Slot number, 1 … 6</th><td>One of the six holes of a rack. Slot 1 is the one nearest the follower arm.</td><td><a href="task-and-rig-record.html#racks-slots-and-the-bin">Task and rig, racks and slots</a></td></tr>
<tr><th scope="row">Bin</th><td>Sits between the two racks. Only ever a destination.</td><td><a href="task-and-rig-record.html#racks-slots-and-the-bin">Task and rig, racks and slots</a></td></tr>
<tr><th scope="row">Trained slots</th><td>Slots 1, 3 and 6 of each rack: the destinations the demonstrations used.</td><td><a href="evaluation-record.html#definition">Evaluation, the score's definition</a></td></tr>
<tr><th scope="row">Held out</th><td>Never recorded on purpose: slots 2 and 5 are never a source, and slots 2, 4 and 5 never a destination. Since 4 December the term means only the slots.</td><td><a href="docs.development.conventions.md.html#held-out-decided-2026-12-04">Development conventions, “held out”</a></td></tr>
</tbody>
</table>
</div>

<a href="#fig-slot-map">Figure 3</a> draws the table with each slot's role as a destination. In August, on the earlier rig, the left rack was the one on the left of the side camera ([task and rig record, earlier rigs](task-and-rig-record.html#earlier-rigs)).

</section>

<section class="card" id="cameras">

## Five cameras, each with a page name and a recording key

<p class="bs-lead">The pages use the names; the recordings, the code and some records use the keys, which name the streams in the recorded datasets.</p>

<!-- include: fragments/overview/glossary/camera-names.html -->

<a href="#fig-camera-names">Figure 4</a> sets each name against its key and counts the models that read the camera: the overhead and the gripper cameras feed every model but Sweet Corn, which saw the earlier layout's cameras, and no model reads the depth stream.

<div class="scroll" role="region" aria-label="The five cameras" tabindex="0" data-reader-horizontal>
<table class="gl-table">
<thead><tr><th scope="col">Page name</th><th scope="col">Key</th><th scope="col">Where it sits and what it sees</th></tr></thead>
<tbody>
<tr><th scope="row">Overhead</th><td><code>top_down</code></td><td>The only high-angle view: both racks, the bin and the arm, with no people in it.</td></tr>
<tr><th scope="row">Across the table</th><td><code>left_top</code></td><td>High, across the table. The operator is in view in every frame, on purpose. Bumped on 4 November.</td></tr>
<tr><th scope="row">Near table level</th><td><code>left_bottom</code></td><td>The colour stream of a RealSense camera; the vials look largest here. Called “Near eye level” until 3 December.</td></tr>
<tr><th scope="row">From the side</th><td><code>right</code></td><td>A wide view of the workspace from the other side. A person is in view some of the time.</td></tr>
<tr><th scope="row">On the gripper</th><td><code>wrist</code></td><td>Close up, on the gripper. The vial fills the frame during a grasp.</td></tr>
<tr><th scope="row">(no page name)</th><td><code>rs_depth</code></td><td>The RealSense depth stream, recorded only on 3 November; no model is trained on it.</td></tr>
</tbody>
</table>
</div>

The names are in the [development conventions](docs.development.conventions.md.html#terms) and the [task and rig record](task-and-rig-record.html#the-five-cameras), which also says which models see which cameras.

</section>

<section class="card" id="testing-and-scoring">

## A run's score is the mean of its 12 rack-slot shares; each rollout ends in one of three stages

<p class="bs-lead">The words of a test: how a rollout ends, how it is scored, and how a run's numbers are summed up.</p>

<!-- include: fragments/overview/glossary/scoring-terms.html -->

<a href="#fig-scoring-terms">Figure 5</a> groups the table's words by what they describe, from the three ways a rollout can end to the pass a run needs.

<div class="scroll" role="region" aria-label="Terms of testing and scoring" tabindex="0" data-reader-horizontal>
<table class="gl-table">
<thead><tr><th scope="col">Term</th><th scope="col">Meaning</th><th scope="col">Defined in</th></tr></thead>
<tbody>
<tr><th scope="row">Never picked it up</th><td>The arm never picked up the vial in the asked source slot. Data key <code>no_grasp</code>.</td><td><a href="evaluation-record.html#the-three-outcome-stages">Evaluation, the three stages</a></td></tr>
<tr><th scope="row">Picked up, not in the asked slot</th><td>The arm picked up the right vial, but it did not end in the asked slot. Data key <code>carried</code>.</td><td><a href="evaluation-record.html#the-three-outcome-stages">Evaluation, the three stages</a></td></tr>
<tr><th scope="row">In the asked slot</th><td>The vial ended in the asked slot. Data key <code>released</code>; outcome <code>placed</code> in the operator's notes.</td><td><a href="evaluation-record.html#the-three-outcome-stages">Evaluation, the three stages</a></td></tr>
<tr><th scope="row">Picked up the right vial</th><td>Every stage but “never picked it up”. Data key <code>grasped_right</code>.</td><td><a href="docs.development.conventions.md.html#terms">Development conventions, terms</a></td></tr>
<tr><th scope="row">Missed drop</th><td>A vial dropped in front of or behind the asked slot: a failure, like one put in another slot.</td><td><a href="evaluation-record.html#the-outcome-kinds-and-how-they-map-to-the-stages">Evaluation, the outcome kinds</a></td></tr>
<tr><th scope="row">Score</th><td>The mean, over the 12 rack slots, of the share of rollouts asked to end there that ended in the asked slot; the bin is left out. Called “total accuracy” in the evaluation record.</td><td><a href="evaluation-record.html#the-score-of-a-run">Evaluation, the score of a run</a></td></tr>
<tr><th scope="row">Trained-slot and held-out accuracy</th><td>The same mean over slots 1, 3, 6 and over slots 2, 4, 5 of both racks.</td><td><a href="evaluation-record.html#terms">Evaluation, terms</a></td></tr>
<tr><th scope="row">Pass</th><td>A score of 70% or more, with at least 10 rollouts at every one of the 12 rack slots.</td><td><a href="evaluation-record.html#the-score-of-a-run">Evaluation, the score of a run</a></td></tr>
<tr><th scope="row">Weak slot</th><td>A rack slot where half or fewer of the rollouts asked to end there ended in the asked slot.</td><td><a href="evaluation-record.html#terms">Evaluation, terms</a></td></tr>
<tr><th scope="row">n</th><td>A run's count: every scored rollout, moves the model never trained on included.</td><td><a href="evaluation-record.html#decisions-behind-the-scoring">Evaluation, decisions behind the scoring</a></td></tr>
<tr><th scope="row">Scorer</th><td>A script that reads the arm's joint angles during a rollout, finds each grasp and release, and works out which slot the arm was at. It cannot see the vial.</td><td><a href="evaluation-record.html#terms">Evaluation, terms</a></td></tr>
<tr><th scope="row">Eye check</th><td>A person watching the cameras to see where the vial actually ended; done for only some of the rollouts scored from the arm.</td><td><a href="evaluation-record.html#eye-checks">Evaluation, eye checks</a></td></tr>
<tr><th scope="row">12-move gate</th><td>A pass test for the π0.5 retrains on the 220, from the Lab note of 4 November: the layout stays fixed within a block and only the destination in the command changes. Not part of the score.</td><td><a href="evaluation-record.html#the-12-move-gate">Evaluation, the 12-move gate</a></td></tr>
<tr><th scope="row">Offline gate, offline probes</th><td>Tests of a saved checkpoint without the robot: it is shown recorded frames and commands and asked what motion it would predict.</td><td><a href="evaluation-record.html#the-offline-gate">Evaluation, the offline gate</a></td></tr>
</tbody>
</table>
</div>

</section>

<section class="card" id="data-sets">

## The current rig has two training sets: the 100 of 14 October and the 220, which keeps 70 of them

<p class="bs-lead">Each set has a published name and older names in the Lab notes and on the workstation.</p>

<!-- include: fragments/overview/glossary/set-names.html -->

<a href="#fig-set-names">Figure 6</a> puts each set's names side by side, so that “ws220”, `vial-sort-ws220_canon` and `vial-sort-slots-220` read as one set.

<div class="scroll" role="region" aria-label="The data sets" tabindex="0" data-reader-horizontal>
<table class="gl-table">
<thead><tr><th scope="col">Name</th><th scope="col">What it is</th><th scope="col">Other names</th></tr></thead>
<tbody>
<tr><th scope="row">The 100</th><td><code>vial-sort-slots-100</code>: recorded on 14 October 2026 in twenty runs of five, one destination per run.</td><td><code>vial-sort-ws100</code>, “ws100”</td></tr>
<tr><th scope="row">The 220</th><td><code>vial-sort-slots-220</code>: 70 of the 100, then 51 on 28 October and 99 on 3 November, one layout recorded three times to three destinations.</td><td><code>vial-sort-ws220</code>, <code>vial-sort-ws220_canon</code>, “ws220”</td></tr>
<tr><th scope="row">The 51, the 99</th><td>The two new recordings, also published on their own: <code>vial-sort-contrast-51</code> and <code>vial-sort-contrast-99-depth</code>, the second with the depth stream.</td><td>batches <code>contrast</code> and <code>contrast+depth</code>; “contrastive” in the Lab notes</td></tr>
<tr><th scope="row">Set aside for the offline check</th><td>The 8 demonstrations left out of the Isaac models' training copy of the 220.</td><td>“held out”, until 4 December</td></tr>
<tr><th scope="row">Earlier sets</th><td>Six sets of the first campaign, uploaded from 7 June to 22 August 2026.</td><td>listed in the <a href="demonstrations-record.html#earlier-demonstration-sets">demonstrations record</a></td></tr>
</tbody>
</table>
</div>

Where each set is published and how many demonstrations each move has are in the [demonstrations record](demonstrations-record.html#the-two-training-sets).

</section>

<section class="card" id="models">

## Every model has a name on the website, often other names in the notes, and a run id

<p class="bs-lead">The website gives each model a name; the Lab notes and the files use letters and step counts. “A” is Plain Bagel and “B” is Mango Pudding.</p>

<!-- include: fragments/overview/glossary/model-names.html -->

<a href="#fig-model-names">Figure 7</a> is the quickest way back from a name in an old note to a model: pick one to see its website name, the names the Lab notes and files give it, its run id, its Hugging Face repository and its family together.

<div class="scroll" role="region" aria-label="The models" tabindex="0" data-reader-horizontal>
<table class="gl-table">
<thead><tr><th scope="col">Name on the website</th><th scope="col">Names in the notes and files</th><th scope="col">Run id</th><th scope="col">Family</th><th scope="col">Hugging Face repository</th></tr></thead>
<tbody>
<tr><th scope="row"><a href="models-record.html#isaac-apple">Isaac Apple</a></th><td>“I5 26000”, “the five-camera fine-tune”</td><td><code>isaac-5cam-26k</code></td><td>Isaac 0.5</td><td><code>vial-sort-isaac05-ws212-5cam-expert-26000</code></td></tr>
<tr><th scope="row"><a href="models-record.html#isaac-05-expert">Isaac 0.5 Expert</a></th><td>none</td><td><code>isaac-i21k</code></td><td>Isaac 0.5</td><td><code>vial-sort-isaac05-ws212-expert-21000</code></td></tr>
<tr><th scope="row"><a href="models-record.html#plain-bagel">Plain Bagel</a></th><td>“A”, “A at 16000”</td><td><code>pi05-a16k</code></td><td>π0.5</td><td><code>vial-sort-pi05-ws220-a-16000</code></td></tr>
<tr><th scope="row"><a href="models-record.html#mango-pudding">Mango Pudding</a></th><td>“B”, “B at 16000”</td><td><code>pi05-b16k</code></td><td>π0.5</td><td><code>vial-sort-pi05-ws220-b-16000</code></td></tr>
<tr><th scope="row"><a href="models-record.html#mango-lassi">Mango Lassi</a></th><td>“B at 4000”, checkpoint <code>004000</code></td><td><code>pi05-b4k</code></td><td>π0.5</td><td><code>vial-sort-pi05-ws220-b-v1-4000</code></td></tr>
<tr><th scope="row"><a href="models-record.html#mango-sorbet">Mango Sorbet</a></th><td>“004000_q37”</td><td><code>pi05-b4k-q37</code></td><td>π0.5</td><td>in Mango Lassi's, <code>variants/004000_q37</code></td></tr>
<tr><th scope="row"><a href="models-record.html#mango-chutney">Mango Chutney</a></th><td>“004000_q37g”</td><td><code>pi05-b4k-q37g</code></td><td>π0.5</td><td>in Mango Lassi's, <code>variants/004000_q37g</code></td></tr>
<tr><th scope="row"><a href="models-record.html#spicy-chicken">Spicy Chicken</a></th><td>none</td><td><code>pi05-allcams</code></td><td>π0.5</td><td><code>vial-sort-pi05-ws100-allcams-12000</code></td></tr>
<tr><th scope="row"><a href="models-record.html#mango-rice">Mango Rice</a></th><td>“base12k”</td><td><code>pi05-canon</code></td><td>π0.5</td><td><code>vial-sort-pi05-ws100-canon-12000</code></td></tr>
<tr><th scope="row"><a href="models-record.html#pretzel-one">Pretzel One</a></th><td>none</td><td><code>pi05-noop</code></td><td>π0.5</td><td>checkpoint deleted on 22 October</td></tr>
<tr><th scope="row"><a href="models-record.html#pretzel-two">Pretzel Two</a></th><td>none</td><td><code>pi05-trim2</code></td><td>π0.5</td><td>checkpoint deleted on 22 October</td></tr>
<tr><th scope="row"><a href="models-record.html#crispy-falafel">Crispy Falafel</a></th><td>none</td><td><code>flux-ws100</code></td><td>FLUX 3 Action</td><td><code>vial-sort-flux3-ws100-30000</code>, the adapter only</td></tr>
<tr><th scope="row"><a href="models-record.html#sweet-corn">Sweet Corn</a></th><td>none</td><td><code>flux-flux25</code></td><td>FLUX 3 Action</td><td><code>vial-sort-flux3-flux25-left-10000</code></td></tr>
<tr><th scope="row">Flux five</th><td>none</td><td>none</td><td>FLUX 3 Action</td><td>deleted on 22 October</td></tr>
</tbody>
</table>
</div>

The repositories are under Sari Abdan's account on Hugging Face. The models of the first campaign, and those planned or considered, are in the [models record](models-record.html#all-models), with what each started from, what it saw and how long it trained.

</section>

<section class="card" id="how-the-models-work">

## A model reads the cameras, the joints and the command, and writes a chunk of joint targets

<p class="bs-lead">The words the Methods, Related work and Architecture pages use for what goes into a model, what comes out and how it was trained. <a href="learning-basics.html">Learning from demos, the basics</a> explains them in order.</p>

<!-- include: fragments/overview/glossary/model-terms.html -->

<a href="#fig-model-terms">Figure 8</a> groups the table's words: what a model reads and writes, its parts, and how it was trained.

<div class="scroll" role="region" aria-label="Terms of how the models work" tabindex="0" data-reader-horizontal>
<table class="gl-table">
<thead><tr><th scope="col">Term</th><th scope="col">Meaning</th><th scope="col">Defined in</th></tr></thead>
<tbody>
<tr><th scope="row">Leader arm, follower arm</th><td>The person moves the leader arm and the follower arm copies it. In a rollout the model drives the follower.</td><td><a href="demonstrations-record.html#what-a-demonstration-is">Demonstrations, what a demonstration is</a></td></tr>
<tr><th scope="row"><code>action</code>, <code>observation.state</code></th><td>The two sets of six joint values in every recorded frame: <code>action</code> is the leader's position, the one the person set; <code>observation.state</code> is the follower's measured position. A model reads the second and learns to output the first.</td><td><a href="demonstrations-record.html#what-a-demonstration-is">Demonstrations, what a demonstration is</a></td></tr>
<tr><th scope="row">Gripper value</th><td>In LeRobot as installed on 2026-12-13, the gripper is read on a 0 to 100 scale of its calibrated range, 0 closed, and the five arm joints in degrees. Many records and figures still give gripper values in degrees; whether the October and November recordings used the same scale is not checked.</td><td><a href="demonstrations-record.html#readings-of-2026-12-13-from-the-data-folders">Demonstrations, readings from the data folders</a></td></tr>
<tr><th scope="row">Action chunk</th><td>A run of future joint targets predicted in one go; the arm runs the first part, then the model looks again. π0.5 predicts 50 and runs 15, Isaac 0.5 60 and 30, FLUX 3 Action 42 and 32.</td><td><a href="related-work-record.html#act-and-action-chunking-zhao-and-others-2023">Related work, ACT and action chunking</a></td></tr>
<tr><th scope="row">Action expert</th><td>The part of π0.5 or Isaac 0.5 that writes the actions, beside the part that reads images and text: “a separate action expert that produces continuous actions via flow matching”.</td><td><a href="related-work-record.html#pi0-physical-intelligence-2024">Related work, π0</a></td></tr>
<tr><th scope="row">Flow matching</th><td>The way the action experts of π0.5 and Isaac 0.5 are trained to produce continuous actions.</td><td><a href="related-work-record.html#flow-matching-lipman-and-others-2022">Related work, flow matching</a></td></tr>
<tr><th scope="row">PaliGemma</th><td>The vision-language model π0.5 is built on: a SigLIP vision encoder and the Gemma-2B language model.</td><td><a href="related-work-record.html#paligemma-google-2024">Related work, PaliGemma</a></td></tr>
<tr><th scope="row">FAST</th><td>An action tokenizer that turns actions into discrete tokens. π0.5's pre-training and Isaac 0.5 use it; the runs here train only the continuous heads.</td><td><a href="related-work-record.html#fast-physical-intelligence-2025">Related work, FAST</a></td></tr>
<tr><th scope="row">Full fine-tune</th><td>Every weight of the model is trained, with no frozen part and no adapters: all about 3.6 billion of π0.5.</td><td><a href="models-record.html#readings-of-2026-12-13-from-the-checkpoints">Models, readings from the checkpoints</a></td></tr>
<tr><th scope="row">LoRA</th><td>Low-rank adaptation: the large base model stays frozen and small added matrices are trained instead. The FLUX runs train about 137 million parameters this way.</td><td><a href="related-work-record.html#lora-hu-and-others-2021">Related work, LoRA</a></td></tr>
<tr><th scope="row">EMA weights</th><td>A slowly moving average of the weights over training, saved next to the raw weights. A rollout is run with one or the other.</td><td><a href="models-record.html#crispy-falafel">Models, Crispy Falafel</a></td></tr>
<tr><th scope="row">Quantiles, q01 and q99</th><td>The 1st and 99th percentile of each joint in the training data, used to scale the joints for the model. Merging the datasets changed the q99 of the gripper and the wrist; setting both back on Mango Lassi's weights fixed the grasp (Mango Sorbet).</td><td><a href="training-record.html#normalisation-and-the-quantile-pinning">Training, normalisation and the quantile pinning</a></td></tr>
<tr><th scope="row">Operator-free start</th><td>Training frames from the start of a demonstration, where the operator is in view of the wrist camera, replaced by views of the arm with nobody near it.</td><td><a href="demonstrations-record.html#known-problems">Demonstrations, known problems</a></td></tr>
</tbody>
</table>
</div>

</section>

<section class="card" id="where-things-run">

## The arm, the cameras, every rollout and most trainings are on the workstation; two π0.5 retrains ran on the university cluster

<p class="bs-lead">The words the Architecture pages use for the machines and the programs. <a href="the-code.html">The code</a> has the whole map.</p>

<!-- include: fragments/overview/glossary/place-terms.html -->

<a href="#fig-place-terms">Figure 9</a> groups the table's words into the machines, the programs and where things are kept.

<div class="scroll" role="region" aria-label="Terms of where things run" tabindex="0" data-reader-horizontal>
<table class="gl-table">
<thead><tr><th scope="col">Term</th><th scope="col">Meaning</th><th scope="col">Defined in</th></tr></thead>
<tbody>
<tr><th scope="row">The workstation</th><td>The machine with the arm pair, the five cameras and an RTX PRO 6000 GPU. Every rollout runs here, and so do the trainings started from the menu and the site's data scripts.</td><td><a href="architecture-record.html#the-machines">Architecture, the machines</a></td></tr>
<tr><th scope="row">The cluster</th><td>The university's cluster: the π0.5 retrains Plain Bagel and Mango Pudding, in chained 12-hour jobs on A100 cards, and the offline probes. A job for Isaac 0.5 exists there too, but both Isaac models trained on the workstation.</td><td><a href="architecture-record.html#the-machines">Architecture, the machines</a></td></tr>
<tr><th scope="row">The Jetson Thor</th><td>The first campaign's rig, June to early September 2026. Nothing runs on it today; its files are an archive in <code>lab/history/</code>.</td><td><a href="architecture-record.html#the-machines">Architecture, the machines</a></td></tr>
<tr><th scope="row">The data folder</th><td><code>~/lerobot</code> on the workstation: the recorded datasets, the training outputs and the rollout reports. It is not in this repository.</td><td><a href="architecture-record.html#where-each-kind-of-file-lives">Architecture, where each kind of file lives</a></td></tr>
<tr><th scope="row">Launcher</th><td>The script that starts a rollout session for one family: <code>pi05.sh</code>, <code>isaac.sh</code> or <code>flux.sh</code> in <code>lab/rollout/</code>, chosen from <code>rollout_menu.py</code>.</td><td><a href="architecture-record.html#the-path-stage-by-stage">Architecture, the path stage by stage</a></td></tr>
<tr><th scope="row">Isaac server</th><td><code>isaac_server.py</code>: Isaac 0.5 runs in a second process on the workstation, with its own LeRobot, and answers the session's requests for chunks over a local socket.</td><td><a href="architecture-record.html#the-isaac-server-a-second-process-not-a-second-machine">Architecture, the Isaac server</a></td></tr>
<tr><th scope="row">Quest teleoperation</th><td>Driving the follower arm with a Meta Quest controller through the headset's browser, instead of the leader arm.</td><td><a href="architecture-record.html#from-the-arms-to-a-trained-model">Architecture, from the arms to a trained model</a></td></tr>
<tr><th scope="row">The two sites</th><td>The public website, built with Astro from <code>src/</code>, and this documentation site, built by the documentation kit from <code>docs/</code>. A push to <code>main</code> publishes both.</td><td><a href="architecture-record.html#two-sites">Architecture, two sites</a></td></tr>
</tbody>
</table>
</div>

</section>

<section class="card" id="colours">

## One colour per model family on every page; a slot's role is shown by its fill

<p class="bs-lead">Blue is π0.5, violet Isaac 0.5 and orange FLUX 3 Action, as on the website. Trained slots are solid, held-out slots hatched.</p>

<!-- include: fragments/overview/glossary/colour-key.html -->

<a href="#fig-colour-key">Figure 10</a> is the key to every figure of this documentation. The colours are set in the [development conventions](docs.development.conventions.md.html#colours-in-the-documentations-figures).

</section>

<section class="card" id="where-the-detail-is">

## Where the detail is: each term's record gives its source and its older names

<p class="bs-lead">The glossary is the short form. The records give each term's source in the code or the data.</p>

<!-- include: fragments/overview/glossary/old-names.html -->

<a href="#fig-old-names">Figure 11</a> lists the terms that replaced older names, so that an old note or worklog entry can still be read.

<div class="bs-checks open-points">
<div class="bs-check"><span class="bs-badge bs-ok">The terms</span><h3>Development conventions</h3><p>The term a record uses and the older names it replaces, with the decisions that settled them (<a href="docs.development.conventions.md.html#terms">terms</a>).</p></div>
<div class="bs-check"><span class="bs-badge bs-ok">The models</span><h3>Models record</h3><p>Every model: what it started from, what it saw, its settings and its story (<a href="models-record.html#all-models">all models</a>).</p></div>
<div class="bs-check"><span class="bs-badge bs-ok">The website</span><h3>Its own glossary</h3><p>The website prints the project's terms from <code>src/lib/glossary.ts</code>, the source the evaluation record's terms come from (<a href="evaluation-record.html#where-these-facts-come-from">where these facts come from</a>).</p></div>
</div>

When each model was trained and tested is on <a href="timeline.html">How the project got here</a>; why the names changed is on <a href="decisions.html#names">Who decided what, and why</a>.

</section>
