+++
title = "Models"
brand_sub = "the family tree · the shared recipe · October · November · Isaac · FLUX · earlier and planned · disagreements · left open"
description = "Every model of the project: what it started from, what it was trained on, what it saw, its settings and what it showed on the arm."
components = ["toc", "nav", "filelinks", "vs-explore"]
page_css = ["build-sheet.css", "../site/assets/figure-columns.css", "../site/assets/structure.css", "../site/assets/vs-figures.css"]
toc = [["Overview", "#overview"], ["The family tree", "#all-models"], ["Shared recipe", "#the-shared-pi05-recipe"], ["October", "#spicy-chicken"], ["November", "#mango-lassi"], ["Isaac", "#isaac-05-expert"], ["FLUX", "#crispy-falafel"], ["Earlier and planned", "#the-august-policies"], ["Disagreements", "#where-sources-disagree"], ["Left open", "#what-is-left-open"]]
+++

# Models

<section class="card" id="overview">

<p class="opening-kind"><span class="opening-label">The study · explanation</span><span class="opening-scope">Explains its record; adds no rule or result</span></p>

## Models <span class="opening-sub">— every model and what it showed</span>

<p class="bs-lead">Every model, what it started from, what it saw and its settings; the newest, Isaac Apple, with five cameras put the vial in the asked slot in 17 of 42 moves, against 20 for Isaac 0.5 Expert.</p>

<p class="opening-records">Explains the <a href="models-record.html">Models record</a>; adds nothing to it.</p>

<ol class="opening-plan" start="2" aria-label="Chapters of this page">
<li><a href="#all-models">The family tree</a></li>
<li><a href="#the-shared-pi05-recipe">Shared recipe</a></li>
<li><a href="#spicy-chicken">October</a></li>
<li><a href="#mango-lassi">November</a></li>
<li><a href="#isaac-05-expert">Isaac</a></li>
<li><a href="#crispy-falafel">FLUX</a></li>
<li><a href="#the-august-policies">Earlier and planned</a></li>
<li><a href="#where-sources-disagree">Disagreements</a></li>
<li><a href="#what-is-left-open">Left open</a></li>
</ol>

</section>

<section class="card" id="all-models">
<span id="scope"></span><span id="where-the-facts-come-from"></span><span id="per-model-facts-at-a-glance"></span><span id="readings-at-commit-8065309"></span><span id="readings-of-2026-12-07"></span>

## Every model descends from one of three starting checkpoints, and most <span class="nocase">π0.5</span> models are fine-tunes of one another

<p class="bs-lead">The π0.5, Isaac 0.5 and FLUX 3 Action models were all fine-tuned on the project's demonstrations; Plain Bagel, with 84, has the most scored rollouts.</p>

<!-- include: fragments/models/family.html -->

<div class="bs-grid g2">
<div class="bs-part bs-teal"><span class="bs-label">Read the figure</span><ul>
<li><b>π0.5</b> (blue): two runs from the base on the 100 demonstrations, Spicy Chicken and Mango Rice, and their fine-tunes; Plain Bagel from the base on the 220.</li>
<li><b>Isaac 0.5</b> (violet), by Perceptron: only its action expert trained, from a checkpoint already fine-tuned on SO-100 and SO-101 arms. Isaac 0.5 Expert and Isaac Apple share the start and the data; Isaac Apple sees all five cameras.</li>
<li><b>FLUX 3 Action</b> (orange), by Black Forest Labs: LoRA fine-tunes that see two cameras.</li>
<li>The Lab notes call Plain Bagel "A", Mango Pudding "B" and Mango Rice "base12k".</li>
</ul></div>
<div class="bs-part bs-muted"><span class="bs-label">Where a model is named</span><ul>
<li><code>models.yaml</code> is the only place a model gets a name. <code>scripts/build_data.py</code> joins it to its sessions, training log and saved config.</li>
<li>The website's <a href="https://cognitive-software-labs.github.io/vial-sort/models/">Models page</a> shows every model's settings, notes and checkpoints.</li>
</ul></div>
</div>

<a href="#fig-family">Figure 1</a> shows why the models must be read as a family: Mango Lassi, Mango Pudding, Mango Sorbet and Mango Chutney all carry Mango Rice's weights, and Pretzel One and Pretzel Two carry Spicy Chicken's. Pick a model, or click it in the tree, to see its card: what it started from, what it saw, how long it trained and each of its runs on the arm. The counts are read from the data each time the figure is drawn; the record keeps them as dated readings ([all models](models-record.html#all-models), [readings of 2026-12-07](models-record.html#readings-of-2026-12-07)). Their scores are in [Results](results.html).

<!-- include: fragments/models/what-trains.html -->

<a href="#fig-what-trains">Figure 2</a> shows that the three families are fine-tuned in different ways. π0.5 trains every weight. Isaac 0.5 trains only its action expert, 0.58 billion of its 36 billion parameters, because training them all needs far more memory than the project's GPUs have; FLUX 3 Action trains small adapters and its action layers on a 7-billion-parameter model ([Isaac 0.5 Expert](models-record.html#isaac-05-expert), [readings for the figures](models-record.html#readings-of-2026-12-13-for-the-documentations-figures)).

</section>

<section class="card" id="the-shared-pi05-recipe">
<span id="settings-shared-by-the-π05-runs"></span>

## The <span class="nocase">π0.5</span> runs share one recipe and differ only in starting weights, learning rate and length

<p class="bs-lead">The seven π0.5 models with a saved training config differ only in starting weights, learning rate, warm-up, decay, steps and passes; everything else, from the batch of 16 to the seed, is the same.</p>

<!-- include: fragments/models/settings.html -->

<a href="#fig-settings">Figure 3</a> puts the settings saved with any two checkpoints side by side and shades the rows where they differ. Press *Same data, two starts*: Plain Bagel and Mango Pudding differ only in where they started and in their peak learning rate. *Two cameras against five* shows that the two Isaac models differ in their cameras and their length, and *Across families* how little a π0.5 and an Isaac run share. The table gives the π0.5 runs' differences at a glance.

<div class="scroll" role="region" aria-label="The settings in which the pi 0.5 runs differ" tabindex="0" data-reader-horizontal>
<table>
<thead><tr><th>Model</th><th>Started from</th><th>Peak learning rate</th><th>Warm-up, decay</th><th>Steps</th><th>Passes</th></tr></thead>
<tbody>
<tr><th>Spicy Chicken</th><td>π0.5 base</td><td>2.5e-05</td><td>400, 12,000</td><td>12,000</td><td>3.27</td></tr>
<tr><th>Mango Rice</th><td>π0.5 base</td><td>2.5e-05</td><td>400, 12,000</td><td>12,000</td><td>4.14</td></tr>
<tr><th>Mango Lassi</th><td>Mango Rice at 12,000</td><td>1e-05</td><td>133, 4,000</td><td>4,000</td><td>0.57</td></tr>
<tr><th>Mango Pudding</th><td>Mango Rice at 12,000</td><td>1e-05</td><td>533, 16,000</td><td>16,000</td><td>2.27</td></tr>
<tr><th>Plain Bagel</th><td>π0.5 base</td><td>2.5e-05</td><td>533, 16,000</td><td>16,000</td><td>2.27</td></tr>
</tbody>
</table>
</div>

<div class="bs-grid g2">
<div class="bs-part bs-teal"><span class="bs-label">The same in all seven</span><ul>
<li>A full fine-tune, batch size 16, no validation split, the five cameras, final learning rate 2.5e-06, seed 1,000.</li>
<li>The config's warm-up of 1,000 steps and decay of 30,000 are scaled to fit each run.</li>
<li>Mango Sorbet and Mango Chutney are Mango Lassi's weights with no further training.</li>
</ul></div>
<div class="bs-part bs-violet"><span class="bs-label">What the model takes and gives</span><ul>
<li>In: five 640×480 colour cameras, the 6 joint positions and the command.</li>
<li>Out: 6 joint targets in chunks of 50, run with <code>n_action_steps=15</code>.</li>
<li>From the Hugging Face cards written by <code>scripts/upload_hf.py</code>.</li>
</ul></div>
</div>

The table gives the settings in which the runs differ, as each model's section of the record states them; Mango Sorbet and Mango Chutney share Mango Lassi's row. Every other setting is on the website's Models page under each model ([settings shared by the π0.5 runs](models-record.html#settings-shared-by-the-π05-runs)). How the runs were trained is in [Training](training.html).

<!-- include: fragments/models/length.html -->

<a href="#fig-length">Figure 4</a> shows the length in three ways: steps, passes over the data and the frames of the training copy. A run's steps say little alone: Sweet Corn and Mango Rice went over their data most often, 4.25 and 4.14 times, and Mango Lassi least. Press *Under one pass*: Mango Lassi, the first run on the 220, did not go over them even once, which the 4 Nov Lab note gives as one reason its destination was not yet bound ([Mango Lassi](models-record.html#mango-lassi), [per-model facts](models-record.html#per-model-facts-at-a-glance)).

</section>

<section class="card" id="spicy-chicken">
<span id="pretzel-one"></span><span id="pretzel-two"></span><span id="mango-rice"></span>

## In October each <span class="nocase">π0.5</span> run fixed the last one's failure, until Mango Rice left home at every checkpoint and its reach followed the source slot

<p class="bs-lead">Spicy Chicken froze at home, two short probes found why, and Mango Rice, trained from the base on a cleaned copy of the 100 demonstrations, moved but read the destination off the picture.</p>

<!-- include: fragments/models/october.html -->

<div class="bs-part bs-orange"><span class="bs-label">What the cleaned copy changed</span><ul>
<li>The idle start and end of each demonstration are cut: 58,650 frames became 46,361.</li>
<li>About 8% of the samples at the home pose have the images that showed the operator swapped for views of the arm with nobody near it.</li>
<li>The 100 wordings are replaced by 32 canonical sentences, one per move.</li>
<li>Why the destination still fails: the 100 demonstrations were recorded one destination per sitting, so the destination is read off the picture.</li>
</ul></div>

<a href="#fig-october">Figure 5</a> is the October story; pick a run to read what it showed in the record's words. Spicy Chicken's freeze was found on 19 October with offline tests: half of all frames at the home pose are the idle start of a demonstration and half the idle end, from the same pose, so the policy told them apart by the operator in the wrist camera's view at the start. In sync mode on 21 October, Mango Rice took the right vial every time the command was worded exactly as in training ([Spicy Chicken](models-record.html#spicy-chicken), [Mango Rice](models-record.html#mango-rice)). The demonstrations that fixed the destination are in [Demonstrations](demonstrations.html).

<!-- include: fragments/models/october-rollouts.html -->

<a href="#fig-october-rollouts">Figure 6</a> shows how little of this reached the arm: 6 of the 57 October rollouts ended in the asked slot. Most of Spicy Chicken's and Pretzel Two's squares are outlines, rollouts in which the vial was never picked up, and Mango Rice never lifted the vial in RTC ([Spicy Chicken](models-record.html#spicy-chicken), [Pretzel Two](models-record.html#pretzel-two), [readings for the figures](models-record.html#readings-of-2026-12-13-for-the-documentations-figures)).

</section>

<section class="card" id="mango-lassi">
<span id="mango-sorbet"></span><span id="mango-chutney"></span><span id="mango-pudding"></span><span id="plain-bagel"></span>

## In November the retrains on the 220 first lost the grasp to a scaling mismatch, then followed the command

<p class="bs-lead">Merging the datasets widened the gripper's scaling range, so Mango Lassi's closing commands came out too open; with the ranges pinned, Mango Pudding and Plain Bagel took the destination from the command.</p>

<!-- include: fragments/models/ranges.html -->

<div class="bs-part bs-teal"><span class="bs-label">Five models, in order</span><ul>
<li><b>Mango Lassi</b>, 4 Nov: failed at the grasp in 14 of the 35 moves the operator noted; every closing command came out about 36% too open.</li>
<li><b>Mango Sorbet</b>, both ranges set back with no training: failed at the grasp once in 10, but put the vial in the asked slot once. On the left rack it went to slot 4 or 5 whatever slot was asked; asked for R6, it reached R6 all three times.</li>
<li><b>Mango Chutney</b>, the gripper alone set back: failed at the grasp in all four moves. Both joints must be set back; all six are pinned before retraining.</li>
<li><b>Mango Pudding</b>, from Mango Rice, 16,000 steps: 11 of 33 in the asked slot; the far slots pulled toward the middle.</li>
<li><b>Plain Bagel</b>, from the base, 16,000 steps: 51 of 84 in the asked slot, 21 of the 31 moves Mango Pudding also ran.</li>
</ul></div>

<a href="#fig-ranges">Figure 7</a> is the mechanism of the 4 Nov failures: a model trained on from Mango Rice keeps Mango Rice's scale, so the wider merged range turns every inherited gripper command too open. Plain Bagel, trained from the base, learns the gripper range of this data from scratch, so the mismatch cannot happen ([Mango Lassi](models-record.html#mango-lassi), [Plain Bagel](models-record.html#plain-bagel)). The Lab notes have the sessions: [Arm test, 4 Nov](b4000-arm-test-4nov.html), [Arm test, 8–9 Nov](b16000-arm-test-8nov.html), [Arm test, 9 Nov](a16000-arm-test-9nov.html).

<!-- include: fragments/models/november.html -->

<a href="#fig-november">Figure 8</a> shows the two halves of the chapter's claim in the rollouts. Press *Lost the grasp*: Mango Lassi's bar is mostly outlines, rollouts that never picked the vial up. Press *Followed the command*: with the shares drawn at full width, Plain Bagel's solid part, in the asked slot, is the largest of the five. Mango Sorbet picked the vial up almost every time and still put it in the asked slot only once, because its destination went to the middle of the rack ([Mango Sorbet](models-record.html#mango-sorbet)).

</section>

<section class="card" id="isaac-05-expert">
<span id="isaac-apple"></span>

## Isaac 0.5 Expert put the vial in the asked slot almost every time at slots 1, 2, 3 and 6 and never at slots 4 and 5; Isaac Apple, with five cameras, did no better

<p class="bs-lead">On the same 42 moves, scored from the operator's notes, Isaac 0.5 Expert put the vial in the asked slot 20 times and Isaac Apple, the same recipe on all five cameras, 17 times; neither did once in the 20 moves to slots 4 and 5.</p>

<!-- include: fragments/models/isaac.html -->

<div class="bs-grid g2">
<div class="bs-part bs-violet"><span class="bs-label">Isaac 0.5 Expert, two cameras</span><ul>
<li>Started from Perceptron's Isaac 0.5, already fine-tuned on SO-100 and SO-101 arms. Only the action expert trains, 579 million of the 36 billion parameters: training them all needs far more memory than the project's GPUs have.</li>
<li>Trained on the 220 demonstrations minus 8, kept out so that the offline check tests it on demonstrations it has never seen; 24–25 Nov, in 13 hours on the workstation's RTX PRO 6000 (96 GB).</li>
<li>It sees two cameras, overhead and wrist: the checkpoint has exactly two camera slots.</li>
<li>It plans 60 actions in about half a second and runs 30, about 21 actions a second on the arm. The right vial was picked up in 41 of 42.</li>
</ul></div>
<div class="bs-part bs-violet"><span class="bs-label">Isaac Apple, five cameras</span><ul>
<li>The same start and the same data, with a starting package given five camera slots instead of two, so it sees all five cameras.</li>
<li>27 to 29 Nov, 26,000 steps in 30 hours on the same GPU; again only the action expert trained.</li>
<li>It plans 60 actions in about 0.62 s and runs 30, about 18.5 actions a second on the arm. The right vial was picked up in 40 of 42.</li>
<li>Tested on 7 Dec on Isaac 0.5 Expert's 42 moves, in the same order and blocks.</li>
</ul></div>
</div>

<a href="#fig-isaac">Figure 9</a> shows the gap between the slots the demonstrations used and slots 4 and 5: slot 2 is also held out as a destination and still worked 9 times in 10 for both models. Seeing all five cameras did not open slots 4 and 5, and the three moves on which the two models differ all went Isaac 0.5 Expert's way, all to a trained slot; press *Where the two differ* to see them slot by slot. The bin and source slots 2 and 5 were not tried ([Isaac Apple](models-record.html#isaac-apple), [Isaac 0.5 Expert](models-record.html#isaac-05-expert), [readings for the figures](models-record.html#readings-of-2026-12-13-for-the-documentations-figures)). The test of 7 December, move by move, is in its [Lab note](isaac-5cam-arm-test.html#the-test-7-december).

<!-- include: fragments/models/isaac-offline.html -->

<a href="#fig-isaac-offline">Figure 10</a> is the check without the arm: offline the two are equally close to the demonstrations, so that check could not tell them apart; only the arm could.

</section>

<section class="card" id="crispy-falafel">
<span id="which-camera-flux-looked-through"></span><span id="sweet-corn"></span>

## FLUX 3 Action read the source slot but not the destination, at about half the target rate

<p class="bs-lead">Crispy Falafel, a LoRA fine-tune that sees the overhead and wrist cameras, put the vial in the asked slot in 1 of 4 rollouts at 30,000 steps, and ran at 15.5 actions a second against 30.</p>

<!-- include: fragments/models/flux.html -->

<div class="bs-part bs-orange"><span class="bs-label">Three FLUX runs, three scene cameras</span><ul>
<li><b>Flux five</b>: 5 demonstrations, a low side camera; deleted on 22 October.</li>
<li><b>Sweet Corn</b>: one task, the first 25 demonstrations, <code>left</code> re-aimed high; 15.3 a second on 7 October, on the earlier table layout, so none of its rollouts is scored.</li>
<li><b>Crispy Falafel</b>: the 100 demonstrations, the overhead camera, chosen because it is the only high-angle view, has no people in it and stays readable in the dark runs.</li>
<li>The runs also differ in data, length and normalisation: a sequence, not a controlled comparison.</li>
</ul></div>

<a href="#fig-flux">Figure 11</a> draws the record's explanation. FLUX has no real-time chunking, so it always runs in sync mode and freezes for about 1.3 s every 32 actions ([Crispy Falafel](models-record.html#crispy-falafel), [which camera FLUX looked through](models-record.html#which-camera-flux-looked-through)).

<!-- include: fragments/models/flux-checkpoints.html -->

<a href="#fig-flux-checkpoints">Figure 12</a> follows Crispy Falafel through its checkpoints: before 30,000 steps none of its rollouts picked the vial up, and the averaged (EMA) weights did no better than the raw ones. Over the 7 rollouts at 30,000 steps the gripper closed on a vial 4 times, each time the asked one, as its account in the record counts them ([Crispy Falafel](models-record.html#crispy-falafel)).

</section>

<section class="card" id="the-august-policies">
<span id="planned-and-considered"></span>

## Before October, four policies ran on the August rig; two more models were planned or considered and never trained

<p class="bs-lead">Only π0.5 was deployed and evaluated in August; MolmoAct2 is planned and LingBot-VA was considered and set aside.</p>

<div class="bs-grid g2">
<div class="bs-part bs-muted"><span class="bs-label">August 2026, Jetson Thor rig, three cameras</span><ul>
<li><b>π0.5 with a frozen backbone</b>: <code>vial-sort-v5</code>, 150 demonstrations, 30k steps, 12k deployed.</li>
<li><b>π0</b>: <code>vial-sort-v1</code>, 100 demonstrations, 30k steps.</li>
<li><b>GR00T N1.5</b>: <code>vial-sort-v4</code>, 20k steps.</li>
<li><b>ACT</b>: set up and not carried through.</li>
<li>These rest on the August report and project notes, which are not in this repository.</li>
</ul></div>
<div class="bs-part bs-violet"><span class="bs-label">Planned and considered</span><ul>
<li><b>MolmoAct2</b>, by the Allen Institute for AI: planned on the 100 demonstrations; not trained.</li>
<li><b>LingBot-VA</b>, a world-action model: its published time per inference is far too slow for closed-loop control.</li>
<li>The website's Models page lists both under "Planned and considered".</li>
</ul></div>
</div>

<!-- include: fragments/models/earlier.html -->

<a href="#fig-earlier">Figure 13</a> shows how little is recorded of the policies before October: π0.5 with a frozen backbone is the only one with a result on the robot, and ACT has only its outcome. The August policies are written into the data from the report and the project notes, since no log on the workstation measures them ([the August policies](models-record.html#the-august-policies), [planned and considered](models-record.html#planned-and-considered)). The August rig is described in [Task and rig](task-and-rig.html#earlier-rigs).

</section>

<section class="card" id="where-sources-disagree">
<span id="not-verified"></span>

## Eleven facts were stated differently in two sources; the logs on the workstation settled them

<p class="bs-lead">On 4 December each disagreement between <code>models.yaml</code>, the Lab notes and the generated data was checked against the training logs, configs and session logs on the workstation. Mostly both sides were right and counted different things; the accounts now say what they count.</p>

<div class="bs-grid g2">
<div class="bs-part bs-orange"><span class="bs-label">Settled on 4 December, for example</span><ul>
<li><b>Mango Rice in sync mode</b>: two of six in the asked slot in <code>models.yaml</code>, 2 of 8 in the data. Both right: the account counted the 6 rollouts worded as a training sentence, at 12,000 and 10,000 steps together.</li>
<li><b>Spicy Chicken at 7,000 steps</b>: both valid rollouts right in <code>models.yaml</code>, 2 of 9 in the asked slot in the data. Both right: the other 7 named slot 5, which it never trained on, or the empty L3.</li>
<li><b>Crispy Falafel's right vial</b>: 4 of 4 grasps in <code>models.yaml</code>, 2 of 4 rollouts in the data. Both right: the 4 grasps came from 7 rollouts with raw and EMA weights; the data's row is the raw weights only.</li>
<li><b>Mango Rice's reach</b>: "from 2,000 steps on" in <code>models.yaml</code>, from 5,000 in the data. The data was right: 2,000 passed narrowly, then 3,000 and 4,000 failed.</li>
<li><b>No validation split</b>: not possible on the first 100 demonstrations, which each had their own wording; the later runs kept the setting.</li>
</ul></div>
<div class="bs-part bs-muted"><span class="bs-label">Not verified</span><ul>
<li>Whether Isaac 0.5 Expert's published part is the same as on the workstation. The nine other published checkpoints were checked and are.</li>
<li>Losses, speeds and memory in <code>models.yaml</code>, the Lab notes or <code>src/data/</code>, against the training logs. Each run's start, data and steps were checked on 6 December and agree.</li>
<li>Sari Abdan reviewed the record on 6 December. What they could not confirm was checked against the training logs.</li>
</ul></div>
</div>

Every disagreement is in the record with both sources ([where sources disagree](models-record.html#where-sources-disagree), [not verified](models-record.html#not-verified)).

</section>

<section class="card" id="what-is-left-open">

## MolmoAct2 is planned and not trained; where Flux five started and what stopped Spicy Chicken are not known

<p class="bs-lead">The record names one model still to come and two facts of older runs that no surviving file states.</p>

<div class="bs-checks open-points">
<div class="bs-check"><span class="bs-badge bs-wait">Planned</span><h3>MolmoAct2</h3><p>By the Allen Institute for AI, planned on the 100 demonstrations and not trained; its memory figure is the authors', not measured here.</p></div>
<div class="bs-check"><span class="bs-badge bs-off">Not stated</span><h3>Flux five's starting weights</h3><p>No training log or config of it survives. A base prepared on 5 October for a dataset of 5 demonstrations is still on the workstation and is probably its, but nothing says so.</p></div>
<div class="bs-check"><span class="bs-badge bs-off">Not stated</span><h3>What stopped Spicy Chicken</h3><p>It ran in three stretches, to 7,000, 8,000 and 12,000 steps; the time budget that stopped it is not stated, and Sari Abdan does not know it.</p></div>
</div>

The record keeps each point with its source ([planned and considered](models-record.html#planned-and-considered), [not verified](models-record.html#not-verified)). The checks not made on the published checkpoints and on the logged numbers are listed in [Disagreements](#where-sources-disagree).

</section>
