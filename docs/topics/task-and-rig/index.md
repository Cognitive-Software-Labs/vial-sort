+++
title = "The task and the rig"
brand_sub = "the task · the arm · racks and slots · cameras · commands · earlier rigs · left open"
description = "What the robot is asked to do and the hardware it does it with: the arm pair, the racks and their slots, the vials, the five cameras and the earlier rigs."
components = ["toc", "nav", "filelinks", "lightbox", "panel-switcher", "vs-explore"]
page_css = ["build-sheet.css", "../site/assets/figure-columns.css", "../site/assets/structure.css", "../site/assets/vs-figures.css"]
toc = [["Overview", "#overview"], ["The task", "#the-task"], ["The arm", "#the-arm"], ["Five cameras", "#the-five-cameras"], ["Who sees what", "#which-models-see-which-cameras"], ["Commands", "#what-a-command-looks-like"], ["Earlier rigs", "#earlier-rigs"], ["Not verified", "#not-verified"], ["Left open", "#what-is-left-open"]]
+++

# The task and the rig

<section class="card" id="overview">

<p class="opening-kind"><span class="opening-label">Test bed · explanation</span><span class="opening-scope">Explains its record; adds no rule or result</span></p>

## The task and the rig <span class="opening-sub">— what the arm is asked to do, and with what</span>

<p class="bs-lead">One typed command moves one vial between two six-slot racks and a bin, on an SO-101 arm pair under five cameras; the across-the-table camera is not exactly back where it stood before 4 November.</p>

<p class="opening-records">Explains the <a href="task-and-rig-record.html">Task and rig record</a>; adds nothing to it.</p>

<ol class="opening-plan" start="2" aria-label="Chapters of this page">
<li><a href="#the-task">The task</a></li>
<li><a href="#the-arm">The arm</a></li>
<li><a href="#the-five-cameras">Five cameras</a></li>
<li><a href="#which-models-see-which-cameras">Who sees what</a></li>
<li><a href="#what-a-command-looks-like">Commands</a></li>
<li><a href="#earlier-rigs">Earlier rigs</a></li>
<li><a href="#not-verified">Not verified</a></li>
<li><a href="#what-is-left-open">Left open</a></li>
</ol>

</section>

<section class="card" id="the-task">
<span id="scope"></span>

## One typed command moves one vial between named places, and nobody steers the arm

<p class="bs-lead">A person types one command, and the follower arm takes the vial from the named slot and puts it in the named slot of either rack or in the bin.</p>

<span id="racks-slots-and-the-bin"></span>
<!-- include: fragments/task-and-rig/racks.html -->

<div class="bs-grid g2">
<div class="bs-part bs-teal"><span class="bs-label">Read the figure</span><h3>Twelve slots and a bin, named by position</h3><ul>
<li><b>Left rack</b> <code>L1</code>…<code>L6</code>: the rack to the left of the follower arm, seen from the arm. It is the top rack in the overhead camera.</li>
<li><b>Right rack</b> <code>R1</code>…<code>R6</code>: the other one, the bottom rack in the overhead camera.</li>
<li><b>Slot 1</b> is the hole nearest the follower arm.</li>
<li><b>The bin</b> sits between the racks and is never a source.</li>
</ul></div>
<div class="bs-part bs-violet"><span class="bs-label">Words used on these pages</span><h3>A move, a command, a rollout</h3><ul>
<li><b>Move</b>: one source slot and one destination, written <code>R3 → L6</code>.</li>
<li><b>Command</b>: the sentence typed to the robot. It names positions, never colours.</li>
<li><b>Rollout</b>: one attempt by the robot alone at one command; a <b>session</b> holds several.</li>
<li><b>Held out</b>: never recorded on purpose, to test whether a model reaches slots no demonstration used.</li>
</ul></div>
</div>

<a href="#fig-racks">Figure 1</a> is the table as the website draws it, slot by slot. Each slot shows its two roles at once: slot 4 is a source in both sets but never a destination, slots 2 and 5 are neither, and the bin is only a destination. Pick a place to see how many demonstrations start and end there, and how Plain Bagel did when asked for it. A move is the whole task: one vial, from one named slot to one named place, and nobody steers the arm while it runs. The held-out slots test whether a model can reach slots no demonstration used ([the task](task-and-rig-record.html#the-task), [racks, slots and the bin](task-and-rig-record.html#racks-slots-and-the-bin)). Everything on this page was read from the website's files and the Lab notes, and Sari Abdan reviewed it on 5 December ([not verified](#not-verified)).

</section>

<section class="card" id="the-arm">
<span id="demonstrate-train-run"></span>

## A person drives the leader arm to teach; the follower arm then works alone

<p class="bs-lead">Every model on the website came out of the same three steps: a person demonstrates with the SO-101 arm pair, a model learns from the recordings, and the model then drives the follower arm by itself.</p>

<figure id="fig-loop">
<div class="bs-flow" role="img" aria-label="Step 1, demonstrate: a person moves the leader arm, the follower arm copies it, and all cameras and joint positions are logged. Step 2, train: three kinds of model learn from the demonstrations, pi 0.5, FLUX 3 Action and Isaac 0.5. Step 3, run: the model reads the command, the camera images and the joint angles and drives the six joints of the follower arm; nobody steers it.">
<div class="bs-node bs-teal"><span class="bs-label">Step 1</span><b>Demonstrate</b><ul><li>a person moves the leader arm and the follower copies it</li><li>all cameras and the joint positions are logged</li></ul></div>
<div class="bs-arrow"><span>recordings</span></div>
<div class="bs-node bs-violet"><span class="bs-label">Step 2</span><b>Train</b><ul><li>three kinds of model learn from the demonstrations</li><li>π0.5, FLUX 3 Action and Isaac 0.5</li></ul></div>
<div class="bs-arrow"><span>a model</span></div>
<div class="bs-node bs-orange"><span class="bs-label">Step 3</span><b>Run</b><ul><li>the model reads the command, the camera images and the joint angles</li><li>it drives the follower's six joints; nobody steers it</li></ul></div>
</div>
<figcaption><b>Figure 2.</b> Demonstrate, train, run: the loop behind every model on the website. A diagram drawn in the page source from the record; it shows no measured results.</figcaption>
</figure>

<div class="bs-grid g2">
<div class="bs-part bs-teal"><span class="bs-label">The arm</span><h3>A 3D-printed SO-101 with six joints</h3><ul>
<li>The pair is a leader and a follower. The follower does the work in a rollout; in the photograph of the current rig it is on the left, with the leader in the foreground.</li>
<li>A vial between the gripper's jaws stops them at about 8° (5.8–10.2°); empty jaws close to 0.4–4.5°.</li>
<li>The six joints, in order: <code>shoulder_pan</code>, <code>shoulder_lift</code>, <code>elbow_flex</code>, <code>wrist_flex</code> (the wrist pitch), <code>wrist_roll</code> and <code>gripper</code>.</li>
</ul></div>
<div class="bs-part bs-muted"><span class="bs-label">The computer</span><h3>The workstation, hardware not stated</h3><ul>
<li>The current rig runs on a computer the sources call "the workstation"; its hardware is not stated in this repository.</li>
<li>The August work ran on a Jetson Thor rig instead (<a href="#earlier-rigs">earlier rigs</a>).</li>
</ul></div>
</div>

[Figure 2](#fig-loop) is the whole method in three steps. The same follower arm both copies the person during a demonstration and acts alone in a rollout, so what a model learns is how this arm moved while a person drove it ([demonstrate, train, run](task-and-rig-record.html#demonstrate-train-run), [the arm](task-and-rig-record.html#the-arm)). Which moves were demonstrated is in [Demonstrations](demonstrations.html); how rollouts are run and scored is in [Evaluation](evaluation.html).

<!-- include: fragments/task-and-rig/joints.html -->

<a href="#fig-joints">Figure 3</a> draws the follower arm as the chain of joints the recordings name, from the base to the gripper. The records say little about most joints; the gripper and the wrist are the exceptions. A vial between the jaws stops them well clear of where empty jaws close, and the old 70 demonstrations released the vial with a flatter wrist than the 150 new ones ([the arm](task-and-rig-record.html#the-arm), [readings for the figures](task-and-rig-record.html#readings-of-2026-12-13-for-the-documentations-figures)).

<!-- include: fragments/task-and-rig/incidents.html -->

<a href="#fig-incidents">Figure 4</a> puts the rig's dated incidents on one line. The USB hub failed twice, a month apart, and the motor bus dropped out once. The across-the-table camera moved twice: once between the recordings, once after all of them. Pick an event to read what it cost ([wiring incidents](#wiring-incidents-recorded-in-the-lab-notes), [camera position changes](task-and-rig-record.html#camera-position-changes)).

<!-- fold: detail Two wiring incidents in the Lab notes -->
<span id="wiring-incidents-recorded-in-the-lab-notes"></span>

- **4 November 2026.** The USB hub `9-2` carries the wrist camera, the right camera and both arms. Its devices re-enumerated about 66 times that day, and rollouts 8 and 9 of that session are not valid data because of it. The note's fix was to move both arm cables to motherboard ports or use a powered hub. Sari Abdan fixed it and no longer remembers how, but the same symptoms came back on 6 December, during tries of the five-camera model ([Arm test, 4 Nov](b4000-arm-test-4nov.html), [five-camera arm test](isaac-5cam-arm-test.html#tries-on-6-december-before-the-test)).
- **9 November 2026, 00:05:28.** The follower stopped answering once (`Failed to sync read 'Present_Position'`): the motor bus dropped out ([Arm test, 8–9 Nov](b16000-arm-test-8nov.html)).

<!-- /fold -->

</section>

<section class="card" id="the-five-cameras">

## Five colour cameras watch the table from five places, all at 30 frames a second

<p class="bs-lead">One camera looks down on the whole table, three look across it from different heights and sides, and one rides on the gripper.</p>

<div class="bs-grid g2">
<figure id="fig-rig-photo">
<img src="../../public/img/setup_current.webp" width="1362" height="1599" loading="lazy" alt="The current rig, labelled: the right, top-down, left-top and left-bottom cameras on stands and an arm above the table, the wrist camera on the follower arm, two racks with coloured vials, the bin, the follower arm on the left and the leader arm in the foreground.">
<figcaption><b>Figure 5.</b> The current rig, with the labels of the website's photograph (<code>public/img/setup_current.webp</code>).</figcaption>
</figure>
<figure id="fig-camera-stills">
<div class="panel-switcher" data-panel-switcher data-panel-default="top_down">
<div class="panel-switcher-controls" role="group" aria-label="Camera shown">
<button type="button" data-panel-choice="top_down" aria-pressed="false" aria-controls="cam-top-down">Overhead</button>
<button type="button" data-panel-choice="left_top" aria-pressed="false" aria-controls="cam-left-top">Across the table</button>
<button type="button" data-panel-choice="left_bottom" aria-pressed="false" aria-controls="cam-left-bottom">Near table level</button>
<button type="button" data-panel-choice="right" aria-pressed="false" aria-controls="cam-right">From the side</button>
<button type="button" data-panel-choice="wrist" aria-pressed="false" aria-controls="cam-wrist">On the gripper</button>
</div>
<div id="cam-top-down" data-panel="top_down"><img src="../../public/img/cams/top_down.webp" width="640" height="480" loading="lazy" alt="The overhead camera's view of the table."><p><code>top_down</code> <b>Overhead</b>: the only high-angle view; it sees both racks, the bin and the arm at once, with no people in it.</p></div>
<div id="cam-left-top" data-panel="left_top"><img src="../../public/img/cams/left_top.webp" width="640" height="480" loading="lazy" alt="The across-the-table camera's view, with the operator in the frame."><p><code>left_top</code> <b>Across the table</b>: high, across the table. The operator is in view in every frame, on purpose: someone usually stands there during a rollout too.</p></div>
<div id="cam-left-bottom" data-panel="left_bottom"><img src="../../public/img/cams/left_bottom.webp" width="640" height="480" loading="lazy" alt="The near-table-level camera's view of the racks."><p><code>left_bottom</code> <b>Near table level</b>: the colour stream of a RealSense camera. The vials look largest here, and which holes hold a vial can be read.</p></div>
<div id="cam-right" data-panel="right"><img src="../../public/img/cams/right.webp" width="640" height="480" loading="lazy" alt="The side camera's wide view of the workspace."><p><code>right</code> <b>From the side</b>: a wide view of the workspace from the other side. The operator sits in the right 16% of this camera in every frame.</p></div>
<div id="cam-wrist" data-panel="wrist"><img src="../../public/img/cams/wrist.webp" width="640" height="480" loading="lazy" alt="The wrist camera's close view from the gripper."><p><code>wrist</code> <b>On the gripper</b>: close up, mounted on the gripper; the vial fills the frame during a grasp.</p></div>
</div>
<figcaption><b>Figure 6.</b> What each camera sees: one demonstration frame per camera, as the website shows it (640 × 480 stills in <code>public/img/cams/</code>, made by <code>scripts/make_cams.py</code>). Each names the key in the recordings and the name the pages use.</figcaption>
</figure>
</div>

[Figure 5](#fig-rig-photo) shows where the cameras stand around the table, and [Figure 6](#fig-camera-stills) what each of them sees; choose a camera above the still. A sixth stream, `rs_depth`, is the RealSense depth stream: it was recorded only in the second sitting of 3 November, loses the translucent vials, and no model is trained on it ([the five cameras](task-and-rig-record.html#the-five-cameras)). `left_bottom` sits near table level.

</section>

<section class="card" id="which-models-see-which-cameras">

## Most models see all five colour cameras; two see only the overhead and wrist views

<p class="bs-lead">The π0.5 models and Isaac Apple take all five colour cameras, Isaac 0.5 Expert and Crispy Falafel take two, and no model is trained on depth.</p>

<!-- include: fragments/task-and-rig/camera-matrix.html -->

<div class="bs-grid g2">
<div class="bs-part bs-teal"><span class="bs-label">Read the figure</span><h3>Three groups of models</h3><ul>
<li><b>All five colour cameras</b>: the π0.5 models Plain Bagel, Mango Pudding, Mango Lassi, Mango Sorbet, Mango Chutney, Spicy Chicken, Mango Rice, Pretzel One and Pretzel Two, and Isaac Apple (Isaac 0.5).</li>
<li><b>Overhead and wrist only</b>: Isaac 0.5 Expert (Isaac 0.5) and Crispy Falafel (FLUX 3 Action).</li>
<li><b>An earlier layout</b>: Sweet Corn (FLUX 3 Action) saw <code>left</code>, re-aimed high, which is today's <code>left_top</code>, and <code>wrist</code>.</li>
<li>Rollout recordings store the same cameras the model saw.</li>
</ul></div>
<div class="bs-part bs-orange" id="camera-position-changes"><span class="bs-label">Camera position changes</span><h3>Since 4 November the across-the-table camera has been off the place where most training demonstrations were recorded</h3><ul>
<li><b>Between the 14 and the 28 October recordings.</b> <code>left_top</code> sits slightly differently in the first 70 of the 220 demonstrations than in the later 150; the operator said it "moved before the 2nd batch".</li>
<li><b>4 November, 18:31–18:33.</b> It was bumped about 12 px down and 6 px left at 640×480, about 6 px at the model's 224×224 input. Every arm test since ran with it away from where 150 of the 220 training demonstrations were recorded. The other three scene cameras stayed within 1 px.</li>
<li>It is not exactly back: Sari Abdan tried to put it back, and its port on the USB hub has probably changed too.</li>
</ul></div>
</div>

<!-- include: fragments/task-and-rig/left-top-shift.html -->

<a href="#fig-camera-matrix">Figure 7</a> shows which models a camera change can reach: `left_top` feeds every π0.5 model and Isaac Apple, and none of the models that see only the overhead and wrist views. <a href="#fig-left-top-shift">Figure 8</a> shows how far it moved: the recordings of 28 October sit within a pixel of 3 November, and from 4 November the picture sits about 12 px lower and 6 px further left ([which models see which cameras](task-and-rig-record.html#which-models-see-which-cameras), [camera position changes](task-and-rig-record.html#camera-position-changes)). What the change means for the recorded data is in [Demonstrations](demonstrations.html#camera-differences-between-batches); the bump itself is in the [Arm test, 9 Nov](a16000-arm-test-9nov.html).

</section>

<section class="card" id="what-a-command-looks-like">

## A command names the source and the destination by position, never by colour

<p class="bs-lead">So that a command stays unambiguous when two vials share a colour, it names slot and rack; which vial to move is left to the person typing.</p>

<div class="bs-grid g2">
<div class="bs-part bs-violet"><span class="bs-label">At the robot</span><h3>The operator starts a rollout with <code>/go</code></h3><ul>
<li>A rollout starts with <code>/go &lt;source&gt; &lt;destination&gt;</code>, for example <code>/go R6 L1</code>, and the session ends with <code>/stop</code>. The Lab notes also write <code>/t</code>, which the operator does not use.</li>
<li>The operator's observation is <code>/note &lt;what happened&gt;</code>, which the scorer, <code>lab/evaluation/assess_rollouts.py</code>, reads back.</li>
<li>The rollout launchers are in this repository since 6 December, in <code>lab/rollout/</code>.</li>
</ul></div>
<div class="bs-part bs-muted" id="the-vials"><span class="bs-label">The vials</span><h3>Translucent plastic, three colours</h3><ul>
<li>The vials are translucent plastic. The RealSense depth stream sees them, but not clearly: each is a rough column with ragged edges and gaps.</li>
<li>The October recording used red, cyan and green vials.</li>
</ul></div>
</div>

<!-- include: fragments/task-and-rig/command-builder.html -->

<a href="#fig-command-builder">Figure 9</a> follows a command from the sentence to the move, for any move. The training copies and the published 220 word every move in one sentence, built by one function from the source and the destination, so the sentence is the move spelled out. Pick a held-out slot to see an untrained move, or <code>L1 → L6</code> for one of the two moves between trained slots that no demonstration covers. Only <code>R3 → L6</code> keeps the 100's own recorded wordings in the data; the pools they were drawn from are in [Demonstrations](demonstrations.html#how-the-commands-are-worded). The record has the exact forms ([what a command looks like](task-and-rig-record.html#what-a-command-looks-like), [the vials](task-and-rig-record.html#the-vials)).

</section>

<section class="card" id="earlier-rigs">

## The rig changed twice, and in August the racks were named from a different viewpoint

<p class="bs-lead">The August work ran on a Jetson Thor rig with three cameras, in a different setup with the racks, arms and cameras in other positions; an early-October layout used two, and the current rig has used five since mid-October.</p>

<!-- include: fragments/task-and-rig/earlier-rigs.html -->

<div class="scroll" role="region" aria-label="The three rigs compared" tabindex="0" data-reader-horizontal>
<table>
<thead><tr><th></th><th>August 2026</th><th>Early October 2026</th><th>From mid-October 2026</th></tr></thead>
<tbody>
<tr><th>Computer</th><td>Jetson Thor rig</td><td>not stated</td><td>the workstation</td></tr>
<tr><th>Cameras</th><td>side, top and wrist, plus a depth stream the policy did not use</td><td><code>left</code> (today's <code>left_top</code>), re-aimed high, and <code>wrist</code></td><td>five colour cameras, plus <code>rs_depth</code> in one recording</td></tr>
<tr><th>Racks and bin</th><td>two six-slot racks at a diagonal to the arm, the bin on the left</td><td>not stated</td><td>two six-slot racks, the bin between them</td></tr>
<tr><th>Naming</th><td>from the side camera: the left rack is the one by the bin; slots 1 to 6 from left to right</td><td>not stated</td><td>from the follower arm: the left rack is to its left; slot 1 nearest the arm</td></tr>
<tr><th>Vials</th><td>red, cyan and green, three of each</td><td>not stated</td><td>red, cyan and green</td></tr>
</tbody>
</table>
</div>

<div class="bs-grid g2">
<div class="bs-part bs-orange"><span class="bs-label">Reading August results</span><h3>The same slot name can mean a different hole</h3><ul>
<li>In August "left rack" meant the rack by the bin, named from the side camera; now it means the rack to the left of the follower arm.</li>
<li>The August evaluation recordings ran at about 3.5 frames a second; 79 human-scored rollouts over 15 commands, 22–24 August 2026.</li>
</ul></div>
<div class="bs-part bs-muted"><span class="bs-label">Not stated</span><h3>What carried over is unknown</h3><ul>
<li>Whether the August rig used the same physical arm and vials as the current one; its setup and positions were different.</li>
<li>Where the early-October <code>wrist</code> camera and racks stood; its <code>left</code> camera was today's <code>left_top</code>.</li>
</ul></div>
</div>

<a href="#fig-earlier-rigs">Figure 10</a> shows what is left of each rig: six published demonstration sets of the earlier rig and four of the current one. The early-October layout has none on Hugging Face; its one set, `vial-flux25`, is known only as Sweet Corn's training data. The figure also shows how much the record leaves unstated about that middle layout. The table puts the three rigs in order, oldest first. The change that matters most for reading old results is the naming: a slot code from August and the same code today need not name the same hole ([earlier rigs](task-and-rig-record.html#earlier-rigs)).

</section>

<section class="card" id="not-verified">
<span id="where-these-facts-come-from"></span>

## Sari Abdan reviewed this on 5 December; what the review did not touch is as the files say

<p class="bs-lead">The facts here come from the website's pages, its generated data and the Lab notes; the robot and the recordings are not in this repository. The rollout program and the rig's code are, since 6 December, in <code>lab/</code>.</p>

<div class="bs-board">
<div class="bs-row"><span class="bs-state bs-ok">Checked</span><b>Review by a person</b><span>Sari Abdan reviewed the record on 5 December, statement by statement, and corrected it.</span></div>
<div class="bs-row"><span class="bs-state bs-ok">Checked</span><b>Generated numbers</b><span>On 4 December the scripts ran on the workstation and wrote the same data the site uses.</span></div>
<div class="bs-row"><span class="bs-state bs-ok">Checked</span><b>The arm</b><span>Its sixth joint is <code>wrist_roll</code>.</span></div>
<div class="bs-row"><span class="bs-state bs-ok">Checked</span><b>The cameras</b><span>Every camera records at 640 × 480 and 30 frames a second.</span></div>
<div class="bs-row"><span class="bs-state bs-ok">Checked</span><b>After 4 November</b><span><code>left_top</code> is not exactly back where it was, and its USB hub port has probably changed (Sari Abdan).</span></div>
<div class="bs-row"><span class="bs-state bs-wait">Not settled</span><b>The early-October recordings</b><span>The record names three rollout recordings of 7 October; the data files list four each, five names in all. Sari Abdan kept the lower count: “i really dunno, u can choose less in this case i guess”.</span></div>
</div>

Every point above is listed with its sources in the record's [not verified](task-and-rig-record.html#not-verified) section, and [where these facts come from](task-and-rig-record.html#where-these-facts-come-from) names the files they were read from. Facts the review did not touch are as read from those files. The [whole record](task-and-rig-record.html) is the authoritative text.

</section>

<section class="card" id="what-is-left-open">

## The across-the-table camera is not back in its place, and two things about the earlier rigs are not known

<p class="bs-lead">The record leaves three points open: one about the rig in use and two about the rigs before it.</p>

<div class="bs-checks open-points">
<div class="bs-check"><span class="bs-badge bs-wait">Open</span><h3>The across-the-table camera</h3><p>Since 4 November <code>left_top</code> has stood away from where 150 of the 220 training demonstrations were recorded. Sari Abdan tried to put it back, but it is not exactly back, and its port on the USB hub has probably changed too.</p></div>
<div class="bs-check"><span class="bs-badge bs-off">Not stated</span><h3>The August rig</h3><p>Whether it used the same physical arm and vials as the current rig is not stated; its racks, arms and cameras stood in other positions.</p></div>
<div class="bs-check"><span class="bs-badge bs-off">Not stated</span><h3>The early-October layout</h3><p>Where its <code>wrist</code> camera and its racks stood is not stated; its <code>left</code> camera was today's <code>left_top</code>.</p></div>
</div>

The record keeps each point with its source ([camera position changes](task-and-rig-record.html#camera-position-changes), [not verified](task-and-rig-record.html#not-verified)). The bump itself is described in [Who sees what](#camera-position-changes), and the earlier rigs are compared in [Earlier rigs](#earlier-rigs).

</section>
