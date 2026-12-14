+++
title = "Training"
brand_sub = "the destination shortcut · the offline gate · the scaling fix · the cluster · the probes · the runs · the data · disagreements · left open"
description = "How the models were trained and tested without the robot: why the first models read the destination off the picture, the scaling mismatch and its fix, the cluster retrains, the offline probes and the loss curves."
components = ["toc", "nav", "filelinks", "vs-explore"]
page_css = ["build-sheet.css", "../site/assets/figure-columns.css", "../site/assets/structure.css", "../site/assets/vs-figures.css"]
toc = [["Overview", "#overview"], ["The shortcut", "#why-the-first-models-read-the-destination-off-the-picture"], ["Offline gate", "#the-offline-gate-of-mango-rice"], ["The scaling fix", "#normalisation-and-the-quantile-pinning"], ["The cluster", "#the-retrains-on-the-university-cluster"], ["Cluster probes", "#the-probes-of-the-cluster-retrains"], ["The runs", "#the-runs"], ["The data", "#data-preparation-that-training-depends-on"], ["Disagreements", "#where-sources-disagree"], ["Left open", "#what-is-left-open"]]
+++

# Training

<section class="card" id="overview">

<p class="opening-kind"><span class="opening-label">The study · explanation</span><span class="opening-scope">Explains its record; adds no rule or result</span></p>

## Training <span class="opening-sub">— how the models were made and checked without the arm</span>

<p class="bs-lead">How the models were trained and checked without the robot: the 220 demonstrations were the fix for reading the destination off the picture, and pinning the gripper's scaling fixed the grasp that merging the datasets broke.</p>

<p class="opening-records">Explains the <a href="training-record.html">Training record</a>; adds nothing to it.</p>

<ol class="opening-plan" start="2" aria-label="Chapters of this page">
<li><a href="#why-the-first-models-read-the-destination-off-the-picture">The shortcut</a></li>
<li><a href="#the-offline-gate-of-mango-rice">Offline gate</a></li>
<li><a href="#normalisation-and-the-quantile-pinning">The scaling fix</a></li>
<li><a href="#the-retrains-on-the-university-cluster">The cluster</a></li>
<li><a href="#the-probes-of-the-cluster-retrains">Cluster probes</a></li>
<li><a href="#the-runs">The runs</a></li>
<li><a href="#data-preparation-that-training-depends-on">The data</a></li>
<li><a href="#where-sources-disagree">Disagreements</a></li>
<li><a href="#what-is-left-open">Left open</a></li>
</ol>

</section>

<section class="card" id="why-the-first-models-read-the-destination-off-the-picture">
<span id="scope"></span><span id="where-the-numbers-come-from"></span><span id="the-destination-probe-of-21-october"></span><span id="the-offline-probes"></span>

## The first models read the destination off the camera picture, not the command; the fix was in the data

<p class="bs-lead">Asked for another destination, Mango Rice followed the words 19% of the time; shown another demonstration's camera images, it followed the cameras 81% of the time.</p>

<!-- include: fragments/training/probe.html -->

<div class="bs-part bs-orange"><span class="bs-label">Why, in four steps</span><ol>
<li>The first 100 demonstrations were recorded one destination per sitting, with the bin and the light changing between sittings.</li>
<li>The camera picture says which sitting a frame is from.</li>
<li>The sitting says the destination, because each sitting had only one.</li>
<li>So the destination is read off the picture, and the words that name it are not needed.</li>
</ol><p>The source slot was learned, because it changed within a sitting.</p></div>

<!-- include: fragments/training/sittings.html -->

<a href="#fig-probe">Figure 1</a> is the evidence: the model goes to another source when the command names it, but ignores a changed destination and follows swapped camera images instead. Turn the 2,000-step checkpoint on and off: the answer hardly changes, so it is not overtraining. <a href="#fig-sittings">Figure 2</a> draws why. The fix was in the data: in the newer demonstrations one layout is recorded three times, to three destinations, so only the command can tell them apart ([Demonstrations](demonstrations.html)). Then Mango Pudding's destination followed the command on the arm ([why the first models read the destination off the picture](training-record.html#why-the-first-models-read-the-destination-off-the-picture), [the destination probe](training-record.html#the-destination-probe-of-21-october)).

</section>

<section class="card" id="the-offline-gate-of-mango-rice">

## Mango Rice's offline gate passed the source check from 5k on and never read the destination

<p class="bs-lead">Every 1,000 steps a checkpoint of Mango Rice was shown recorded frames without the robot; it left home every time, but read the destination on 0 of 7 frames at every checkpoint.</p>

<!-- include: fragments/training/gate.html -->

<div class="bs-part bs-teal"><span class="bs-label">The four checks</span><ul>
<li><b>Home</b>: shown nine frames with the arm at home, the first frames of seven real rollouts and of two demonstrations, does it predict a move away, on all four random seeds?</li>
<li><b>Source</b>: with vials in right-rack slots 1, 3 and 6, does the predicted shoulder angle order the slots as the demonstrations do, by at least 15°?</li>
<li><b>Roles</b>: does "from position 3 … to slot 1" reach differently from "from position 1 … to slot 3", by at least 8°?</li>
<li><b>Destination</b>: one second after a grasp, is the reach ordered by the asked destination, by at least 10°, on at least 4 of 7 frames?</li>
</ul></div>

<a href="#fig-gate">Figure 3</a> puts every checkpoint's four checks in one matrix; pick a checkpoint to see its predicted shoulder angle for the three source slots beside the demonstrations'. "0/7" is a real count: no destination frame passed at any checkpoint. The record notes that <code>models.yaml</code> says the reach follows the source "from 2,000 steps on", while the gate fails at 3k and 4k ([the offline gate of Mango Rice](training-record.html#the-offline-gate-of-mango-rice)).

<!-- include: fragments/training/gate-errors.html -->

<a href="#fig-gate-errors">Figure 4</a> shows checks that do not move with the error: the insertion error fell from 4.8° to 1.4° and the gripper error from 7.1° to 1.7° over the same checkpoints, while the destination check failed at every one ([readings](training-record.html#readings-at-commit-8065309)).

</section>

<section class="card" id="normalisation-and-the-quantile-pinning">
<span id="how-each-family-scales-its-data"></span><span id="the-mismatch-that-broke-mango-lassi"></span><span id="the-fix-and-the-test"></span>

## Merging the datasets widened the gripper's scale by 36%, and setting both grasp joints back fixed the grasp

<p class="bs-lead">A fine-tune keeps the scale of the model it starts from, so when the merged data stretched the gripper's range from 37.4° to 50.8°, every gripper command Mango Lassi inherited came out wider.</p>

<div class="vs-pair">

<!-- include: fragments/training/commands.html -->

<!-- include: fragments/training/grasp.html -->

</div>

<a href="#fig-commands">Figure 5</a> shows the mechanism: "a grip becomes a loose hold". LeRobot's merge does not recompute percentiles; 15 of the 220 episodes open the gripper past 37.4° and set the scale for all of them. The wrist range moved too, tilting the gripper about 4.3° down at a typical grasp, and in the unpatched checkpoint the two errors partly cancelled, which is why <a href="#fig-grasp">Figure 6</a> shows setting back the gripper alone as the worst of the three; press *Both joints must go back*. Both cluster retrains then pinned all six joints in the dataset before training, and on 8 Nov every grasp of Mango Pudding that picked the vial up was commanded shut: "the 4 Nov scale problem is gone" ([the mismatch](training-record.html#the-mismatch-that-broke-mango-lassi), [the fix and the test](training-record.html#the-fix-and-the-test)).

<div class="bs-part bs-muted"><span class="bs-label">How each family scales its data</span><ul>
<li><b>π0.5</b>: state and action are rescaled with the 1st and 99th percentile of the training set; images are left as they are. This is the scale that the merge widened.</li>
<li><b>The gripper's units.</b> The gripper values on this page are in degrees, as the Lab notes give them; LeRobot reads the gripper on a 0 to 100 scale of its calibrated range, so they are probably on that scale (<a href="training-record.html#how-each-family-scales-its-data">how each family scales its data</a>).</li>
<li><b>Isaac 0.5</b>: the checkpoint's own percentiles are kept, widened only where this data reaches further, so joint values mean what they meant to it before.</li>
<li><b>FLUX 3 Action</b>: the base's three normalisation files are rewritten with this data set's percentiles (<code>prepare_base.py</code>). Flux five used the shipped joint ranges, which did not fit the arm; Sweet Corn was the first FLUX run with the arm's own statistics (<a href="training-record.html#how-each-family-scales-its-data">how each family scales its data</a>).</li>
</ul></div>

</section>

<section class="card" id="the-retrains-on-the-university-cluster">

## Plain Bagel and Mango Pudding trained side by side on the university cluster, each in two chained 12-hour jobs

<p class="bs-lead">Both runs trained every weight of π0.5 on the 220 demonstrations, 16,000 steps at batch 16, one per A100 80 GB card, at 4.8 s a step.</p>

<!-- include: fragments/training/cluster.html -->

<div class="bs-part bs-teal"><span class="bs-label">How it ran</span><ul>
<li><b>Chained jobs</b>: each job saves a checkpoint, works out whether the next one fits in its time limit, and if not hands over to a job it queued beforehand.</li>
<li><b>Memory</b>: a full fine-tune peaks at about 38 GiB at batch 16; the fused AdamW avoids an extra copy of the weights.</li>
<li><b>Video</b>: decoded with PyAV, since the cluster has no FFmpeg libraries for torchcodec; "the frames are the same".</li>
<li><b>Same recipe</b>: operator-free starts, a checkpoint every 1,000 steps, quantiles pinned for all six joints; learning rate 1e-5 for Mango Pudding, 2.5e-5 for Plain Bagel.</li>
</ul></div>

<a href="#fig-cluster">Figure 7</a> shows the two runs overlapping on the cluster's two A100 cards; the speed was limited by the GPU, not by data loading, so they did not slow each other down. Both losses fell to about 0.009 ([the retrains on the university cluster](training-record.html#the-retrains-on-the-university-cluster), [Retrains on the cluster, 7 Nov](retrains-on-the-cluster-7nov.html)).

<!-- include: fragments/training/run-facts.html -->

<a href="#fig-run-facts">Figure 8</a> sets the two cluster runs beside every other run with a training log: pick the time a step, the hours or the GPU memory, with the hardware each ran on. The cluster runs took 4.81 s a step, the slowest of the π0.5 runs, and Isaac Apple, with five cameras, needed the most memory and the most hours ([the runs](training-record.html#the-runs), [readings for the figures](training-record.html#readings-of-2026-12-13-for-the-documentations-figures)).

</section>

<section class="card" id="the-probes-of-the-cluster-retrains">
<span id="the-short-fine-tunes-and-patched-checkpoints"></span>

## Offline, both retrains left home and read the source; neither passed the destination probe, yet Plain Bagel followed the digit on the arm

<p class="bs-lead">Three probes ran on checkpoints 8,000 and 10,000 to 16,000 of both runs; they were flat across checkpoints, so the last one was kept.</p>

<!-- include: fragments/training/shortcut.html -->

<div class="bs-part bs-violet"><span class="bs-label">The three probes, as the 9 Nov Lab note reads them</span><ul>
<li><code>probe_go</code>: both leave home at every checkpoint; all 9 real start frames move 72 to 88°.</li>
<li><code>probe_digits</code>: both pass the source and roles checks; the destination check fails, 0 of 7 frames for Mango Pudding and 1 to 2 of 7 for Plain Bagel, whose spread is larger on the same frames.</li>
<li><code>probe_shortcut</code> asks for a change of destination mid-carry, when the arm already moves to the recorded one, so on the newer data it does not separate the two models.</li>
<li>On the arm, with the command there from the start, Plain Bagel went where the digit said within one unchanged scene.</li>
</ul></div>

<a href="#fig-shortcut">Figure 9</a> shows Plain Bagel leaning less on the scene cameras than Mango Pudding, while neither follows a changed destination prompt mid-carry. The note's judgement is that the probe was built for the failure of the 100-demonstration models and needs a cleaner version for the newer data ([the probes of the cluster retrains](training-record.html#the-probes-of-the-cluster-retrains)). The short fine-tunes and patched checkpoints are explained on [Models](models.html#spicy-chicken).

<!-- include: fragments/training/dest-frames.html -->

<a href="#fig-dest-frames">Figure 10</a> is the destination check of <code>probe_digits</code>, checkpoint by checkpoint: neither run comes near the 4 frames of 7 it needs, Mango Pudding passes none, and Plain Bagel one or two, because its predicted reach spreads further apart on the same frames.

</section>

<section class="card" id="the-runs">
<span id="training-logs-per-run"></span><span id="interruptions-and-resumes"></span><span id="loss-curves"></span><span id="learning-rate-schedules-and-lengths"></span><span id="readings-at-commit-8065309"></span><span id="fig-loss"></span>

## Nine runs have a loss curve, and a low loss does not say how the arm behaves

<p class="bs-lead">Plain Bagel and Mango Pudding both end at a loss of 0.009 from different starting weights, and their results on the arm differ widely.</p>

<!-- include: fragments/training/model-explorer.html -->

<a href="#fig-model-explorer">Figure 11</a> puts each run's whole loss curve beside its rollouts on the arm, one square per rollout, solid when the vial ended in the asked slot. Pick a model to see its curve and its squares; then press the card *Same loss, different arm*, or pick Plain Bagel and compare it with Mango Pudding: the two curves end at the same loss, and a larger share of Plain Bagel's squares are solid. *Lower loss, fewer vials* does the same for the two Isaac 0.5 runs. The 4 Nov Lab note records an overfit ceiling for π0.5 near 3 passes, about 21,000 steps on the 220 demonstrations; the retrains were set to 16,000 steps, 2.3 passes ([readings](training-record.html#readings-at-commit-8065309), [the runs](training-record.html#the-runs), [loss curves](training-record.html#loss-curves)).

<div class="bs-part bs-muted"><span class="bs-label">What a curve cannot say</span><ul>
<li>There is no validation loss for the π0.5 and FLUX runs: every demonstration is used for training, so a curve cannot show when a model starts to memorise. The robot is the only test.</li>
<li>Isaac 0.5 Expert and Isaac Apple are the exception: 8 demonstrations were set aside for the offline check, left out of training and scored offline.</li>
<li>Isaac Apple kept only two checkpoints, 13,000 and 26,000 steps, for storage, so it cannot show how its behaviour changed along the way; the offline check over all 12 slots planned before it was dropped (<a href="training-record.html#decisions-about-the-five-camera-run">decisions about the five-camera run</a>).</li>
<li>Crispy Falafel's loss was flat from about 8,000 steps.</li>
<li>Runs with more than one log were stopped and resumed from a saved checkpoint: Plain Bagel and Mango Pudding from 8,000, Spicy Chicken from 7,000 and again from 8,000, Crispy Falafel from 10,000.</li>
</ul></div>

<div class="bs-part bs-muted"><span class="bs-label">Why runs stopped, and how they were scheduled</span><ul>
<li><b>Spicy Chicken</b> stopped at 7,000 steps to stay inside a time budget, and after 8,000 the workstation rebooted; it then ran to 12,000. Sari Abdan does not know the time budget or why the workstation rebooted (<a href="training-record.html#interruptions-and-resumes">interruptions and resumes</a>).</li>
<li><b>Crispy Falafel</b> hit three problems on 14 October before it ran: the base repositories asked for a new licence click, an attention library built for CUDA 13 fell back to a kernel that tried to allocate 882 GiB, and runs died when the interactive session ended. The fixes: cached revisions pinned, the CUDA 13 runtime on the library path, a user-level systemd service.</li>
<li><b>Sweet Corn</b>'s first launch died at step 141 for a reason never found; it trained on a GPU shared with other users' jobs.</li>
<li><b>Schedules.</b> The π0.5 config sets warm-up to 1,000 steps and decay to 30,000, and both are scaled to fit the run. The FLUX runs use a constant learning rate, so every checkpoint is a finished model (<a href="training-record.html#learning-rate-schedules-and-lengths">learning-rate schedules and lengths</a>).</li>
</ul></div>

<!-- include: fragments/training/loss-overlay.html -->

<a href="#fig-loss-overlay">Figure 12</a> lays the curves of one family over each other. Press *Two starts, one end*: Plain Bagel and Mango Pudding begin apart, from different weights, and meet at the same loss. *New data, higher loss* shows Mango Lassi beginning the 220 demonstrations far above where Mango Rice, its start, had ended on the 100.

</section>

<section class="card" id="data-preparation-that-training-depends-on">
<span id="image-augmentation"></span>

## Three changes to the data, and the same image augmentations, sit under every later run

<p class="bs-lead">Cutting the idle start and end, removing the operator from the start frames and one sentence per move came from what the October models showed.</p>

<div class="scroll" role="region" aria-label="Data changes that training depends on" tabindex="0" data-reader-horizontal>
<table>
<thead><tr><th>Change</th><th>First used in</th><th>What it is</th><th>Why</th></tr></thead>
<tbody>
<tr><th>Idle start and end cut</th><td>Pretzel One; corrected for Pretzel Two and Mango Rice</td><td>The corrected trim cuts at the widest opening after the grasp, the real let-go, not at the first loosening</td><td>The idle home pose was both the cue to go and the cue to stay</td></tr>
<tr><th>Operator-free start</th><td>Pretzel One and every later π0.5 run; Isaac 0.5 Expert on the wrist camera only; Isaac Apple on the wrist and near-table-level cameras, as the π0.5 runs</td><td>The first frames, where the operator is in the wrist camera's view, replaced by views of the arm at home with nobody near it</td><td>Spicy Chicken had learned the operator in the wrist camera's view as its cue to move</td></tr>
<tr><th>One sentence per move</th><td>Mango Rice and later</td><td>The 100 wordings replaced by 32 canonical sentences</td><td>The 100 named each slot four ways: too few repeats per wording to learn the numbers</td></tr>
<tr><th>Two cameras only</th><td>Crispy Falafel, Sweet Corn</td><td>One scene view and the wrist view</td><td>The FLUX input</td></tr>
</tbody>
</table>
</div>

<div class="bs-grid g2">
<div class="bs-part bs-teal"><span class="bs-label">Image augmentation</span><ul>
<li>π0.5 runs with a config, Isaac 0.5 Expert and Isaac Apple: colour jitter (brightness ±20%, contrast ±20%, saturation ±50%, hue ±0.05), sharpness, and a small shift and rotation (≤5% and ±5°), up to 3 per image.</li>
<li>FLUX: no augmentation recorded; prompt dropout 0.1 instead.</li>
</ul></div>
<div class="bs-part bs-violet"><span class="bs-label">How each family scales its data</span><ul>
<li><b>π0.5</b>: the 1st and 99th percentile of the training set.</li>
<li><b>Isaac 0.5</b>: the checkpoint's own percentiles, widened only where this data reaches further.</li>
<li><b>FLUX 3 Action</b>: the base's files rewritten with this data's percentiles.</li>
</ul></div>
</div>

<!-- include: fragments/training/data-steps.html -->

<a href="#fig-data-steps">Figure 13</a> puts the changes in the order they were made, from the recorded set to the copy Mango Rice trained on; pick a step to read why it was made. The table lists what training used; the trims and wordings as data belong to [Demonstrations](demonstrations.html) ([data preparation](training-record.html#data-preparation-that-training-depends-on), [image augmentation](training-record.html#image-augmentation)).

</section>

<section class="card" id="where-sources-disagree">
<span id="not-verified"></span>

## Two sources stated some losses, dates and checks differently; the logs settled them

<p class="bs-lead">On 4 December each case was checked against the training logs, configs and gate output on the workstation. Most were two right numbers that measure different things.</p>

<div class="bs-grid g2">
<div class="bs-part bs-orange"><span class="bs-label">Settled on 4 December, for example</span><ul>
<li><b>Crispy Falafel's and Sweet Corn's loss</b>: 0.249 to 0.087 and 0.345 to 0.089 in <code>models.yaml</code> are the first and the last logged readings; the data's 0.2342 to 0.088 and 0.2668 to 0.085 are means over 100 steps. Both right.</li>
<li><b>Seeds of the leaves-home check</b>: one check with four seeds. The Training page said three; it now says four.</li>
<li><b>The two retrains' run facts</b>: 21.5 h of logged steps each in the data; the Lab note's 21.6 h also counts starting the job and handing over between jobs.</li>
<li><b>No validation split</b>: on the first 100 demonstrations it was not possible, since each had its own wording; the later runs kept the setting. The page now says so.</li>
</ul></div>
<div class="bs-part bs-muted"><span class="bs-label">Not verified</span><ul>
<li>Losses, durations, memory figures and probe results other than the disagreements, against the logs. The cluster probe outputs were not kept.</li>
<li>Where Mango Lassi and the two probes trained is inferred from where their logs are: the workstation.</li>
<li><code>tools/pin_quantiles.py</code> and <code>train.sh</code> are in this repository since 6 December, in <code>lab/training/</code>; the probe scripts are in <code>lab/evaluation/probes/</code>.</li>
<li>Sari Abdan reviewed the record on 6 December. Most of what they did not know was settled from the logs, the cluster notes and the workstation's boot record.</li>
</ul></div>
</div>

<!-- include: fragments/training/single-reading.html -->

<a href="#fig-single-reading">Figure 14</a> shows the first of these settled cases: <code>models.yaml</code> quotes single logged readings, the data the mean of every 100 steps, and early in a run, where the loss falls fastest, a single reading sits above the first mean. Every disagreement is in the record with both sources ([where sources disagree](training-record.html#where-sources-disagree), [not verified](training-record.html#not-verified)).

</section>

<section class="card" id="what-is-left-open">

## Whether Mango Lassi's planned probes ran is not known, and the October probes rest on notes outside this repository

<p class="bs-lead">The record names three points about the probes that no file in this repository settles.</p>

<div class="bs-checks open-points">
<div class="bs-check"><span class="bs-badge bs-off">Not known</span><h3>Mango Lassi's probes</h3><p>Proposed in the 4 Nov Lab note for its checkpoints 2,000 and 4,000. Whether they ran is not stated: no file of theirs from 4 or 5 November was found on the workstation, and Sari Abdan does not know.</p></div>
<div class="bs-check"><span class="bs-badge bs-off">Not kept</span><h3>The cluster probe outputs</h3><p>The outputs of the probes of the two cluster retrains were not kept; their results are as the Lab note of 9 Nov wrote them.</p></div>
<div class="bs-check"><span class="bs-badge bs-off">Not here</span><h3>The October probes</h3><p>The freeze probe of 19 October and the destination probe of 21 October are described in the project notes, which are not in this repository; only their summaries are here.</p></div>
</div>

The record keeps each point with its source ([the offline probes](training-record.html#the-offline-probes), [not verified](training-record.html#not-verified)). The numbers that were not checked against the logs are listed in [Disagreements](#where-sources-disagree).

</section>
