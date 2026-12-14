+++
title = "Demonstrations"
brand_sub = "the two sets · why the 220 · which moves · the wording · the batches · training copies · published · disagreements · left open"
description = "The demonstrations the models learned from: the 100 and the 220, why the 220 were recorded the way they were, which moves they cover, how the commands are worded and the copies the models trained on."
components = ["toc", "nav", "filelinks", "vs-explore"]
page_css = ["build-sheet.css", "../site/assets/figure-columns.css", "../site/assets/structure.css", "../site/assets/vs-figures.css"]
toc = [["Overview", "#overview"], ["The two sets", "#the-two-training-sets"], ["Why the 220", "#why-the-220-were-recorded-the-way-they-were"], ["Which moves", "#coverage-move-by-move"], ["Wording", "#how-the-commands-are-worded"], ["The batches", "#camera-differences-between-batches"], ["Training copies", "#training-copies-of-the-sets"], ["Published", "#where-the-data-is-published"], ["Disagreements", "#where-the-sources-disagree"], ["Left open", "#what-is-left-open"]]
+++

# Demonstrations

<section class="card" id="overview">

<p class="opening-kind"><span class="opening-label">Test bed · explanation</span><span class="opening-scope">Explains its record; adds no rule or result</span></p>

## Demonstrations <span class="opening-sub">— what the models learned from</span>

<p class="bs-lead">The models learned from two sets: the 100 of 14 October, and the 220, which add 150 recorded to three destinations per layout; the next demonstrations are to get a different wording each.</p>

<p class="opening-records">Explains the <a href="demonstrations-record.html">Demonstrations record</a>; adds nothing to it.</p>

<ol class="opening-plan" start="2" aria-label="Chapters of this page">
<li><a href="#the-two-training-sets">The two sets</a></li>
<li><a href="#why-the-220-were-recorded-the-way-they-were">Why the 220</a></li>
<li><a href="#coverage-move-by-move">Which moves</a></li>
<li><a href="#how-the-commands-are-worded">Wording</a></li>
<li><a href="#camera-differences-between-batches">The batches</a></li>
<li><a href="#training-copies-of-the-sets">Training copies</a></li>
<li><a href="#where-the-data-is-published">Published</a></li>
<li><a href="#where-the-sources-disagree">Disagreements</a></li>
<li><a href="#what-is-left-open">Left open</a></li>
</ol>

</section>

<section class="card" id="the-two-training-sets">
<span id="scope"></span><span id="where-these-facts-come-from"></span><span id="what-a-demonstration-is"></span><span id="readings-at-commit-8065309"></span>

## The models learned from two sets: the 100, recorded in one afternoon, and the 220, which add 150 demonstrations

<p class="bs-lead">A demonstration is one move recorded while a person drives the leader arm; the 220 keep 70 of the 100 and add 51 recorded on 28 October and 99 on 3 November.</p>

<!-- include: fragments/demonstrations/sets.html -->

<div class="bs-specs"><div><span class="bs-label">The 100</span><b>58,650 frames</b></div><div><span class="bs-label">Length</span><b>33 min</b></div><div><span class="bs-label">Moves</span><b>32</b></div></div>
<div class="bs-specs"><div><span class="bs-label">The 220</span><b>141,735 frames</b></div><div><span class="bs-label">Length</span><b>79 min</b></div><div><span class="bs-label">Moves</span><b>48</b></div></div>
<div class="bs-part bs-teal"><span class="bs-label">The sets</span><ul>
<li>Both record the five colour cameras at 30 frames a second, as LeRobot datasets.</li>
<li>The 100 are published as <code>vial-sort-slots-100</code>, the 220 as <code>vial-sort-slots-220</code>.</li>
<li>On the 100: Spicy Chicken, Mango Rice, Pretzel One, Pretzel Two, Crispy Falafel. On the 220: Plain Bagel, Mango Pudding, Mango Lassi and its patched copies, and Isaac 0.5 Expert on 212 of them.</li>
</ul></div>

<!-- include: fragments/demonstrations/sittings.html -->

<a href="#fig-sets">Figure 1</a> shows that the 220 are not all of one kind: 70 of them come from the 100 and were recorded one destination per run. Switch it to frames to see the same split in recorded time. <a href="#fig-sittings">Figure 2</a> puts the three sittings on the calendar: the 100 in one afternoon, the 150 new ones on two days a week apart, all of them before the across-the-table camera was bumped on 4 November. The sizes are readings of the data at one commit ([the two training sets](demonstrations-record.html#the-two-training-sets), [readings at commit 8065309](demonstrations-record.html#readings-at-commit-8065309)). The website's [Data page](https://cognitive-software-labs.github.io/vial-sort/datasets/) shows both sets in full.

</section>

<section class="card" id="why-the-220-were-recorded-the-way-they-were">
<span id="the-100-demonstrations"></span>

## In the 100 each sitting had one destination, so the new 150 record one layout three times, to three destinations

<p class="bs-lead">When every scene of a sitting goes to the same place, the picture names the destination and a model need not read the command; three commands on one layout leave it nothing else.</p>

<div class="fig-cols">
<figure id="fig-contrast">
<svg class="inline-fig" viewBox="0 0 520 504" role="img" aria-label="Top: in the 100, every scene of one sitting goes to the same destination, so the picture gives the destination away. Bottom: in the 150 new demonstrations, one layout is recorded three times with three commands and three destinations, so only the command can tell them apart.">
<g font-family="'IBM Plex Sans',system-ui,sans-serif">
<text x="10" y="26" font-size="22" fill="#a9b4c2" font-weight="600">the 100: one sitting, one destination</text>
<rect x="10" y="44" width="150" height="22" rx="4" fill="#121a24" stroke="#7d8896" stroke-width="1.5"/>
<text x="20" y="62" font-size="22" fill="#a9b4c2">scene 1</text>
<path d="M164 55L300 120" stroke="#7d8896" stroke-width="2"/>
<rect x="10" y="74" width="150" height="22" rx="4" fill="#121a24" stroke="#7d8896" stroke-width="1.5"/>
<text x="20" y="92" font-size="22" fill="#a9b4c2">scene 2</text>
<path d="M164 85L300 120" stroke="#7d8896" stroke-width="2"/>
<rect x="10" y="104" width="150" height="22" rx="4" fill="#121a24" stroke="#7d8896" stroke-width="1.5"/>
<text x="20" y="122" font-size="22" fill="#a9b4c2">scene 3</text>
<path d="M164 115L300 120" stroke="#7d8896" stroke-width="2"/>
<rect x="10" y="134" width="150" height="22" rx="4" fill="#121a24" stroke="#7d8896" stroke-width="1.5"/>
<text x="20" y="152" font-size="22" fill="#a9b4c2">scene 4</text>
<path d="M164 145L300 120" stroke="#7d8896" stroke-width="2"/>
<rect x="10" y="164" width="150" height="22" rx="4" fill="#121a24" stroke="#7d8896" stroke-width="1.5"/>
<text x="20" y="182" font-size="22" fill="#a9b4c2">scene 5</text>
<path d="M164 175L300 120" stroke="#7d8896" stroke-width="2"/>
<rect x="304" y="96" width="206" height="48" rx="8" fill="#121a24" stroke="#ff7b72" stroke-width="2.5"/>
<text x="407" y="128" font-size="22" fill="#ff7b72" text-anchor="middle" font-weight="600">one destination</text>
<text x="10" y="236" font-size="22" fill="#ff7b72">so the picture gives the destination away</text>
<text x="10" y="290" font-size="22" fill="#a9b4c2" font-weight="600">the new 150: one layout, three commands</text>
<rect x="10" y="340" width="150" height="60" rx="6" fill="#121a24" stroke="#39d2c0" stroke-width="2.5"/>
<text x="85" y="377" font-size="22" fill="#39d2c0" text-anchor="middle" font-weight="600">one layout</text>
<path d="M164 370L300 328" stroke="#39d2c0" stroke-width="2"/>
<rect x="304" y="310" width="206" height="40" rx="8" fill="#121a24" stroke="#39d2c0" stroke-width="2"/>
<text x="407" y="337" font-size="22" fill="#e6edf3" text-anchor="middle">destination 1</text>
<path d="M164 370L300 380" stroke="#39d2c0" stroke-width="2"/>
<rect x="304" y="362" width="206" height="40" rx="8" fill="#121a24" stroke="#39d2c0" stroke-width="2"/>
<text x="407" y="389" font-size="22" fill="#e6edf3" text-anchor="middle">destination 2</text>
<path d="M164 370L300 432" stroke="#39d2c0" stroke-width="2"/>
<rect x="304" y="414" width="206" height="40" rx="8" fill="#121a24" stroke="#39d2c0" stroke-width="2"/>
<text x="407" y="441" font-size="22" fill="#e6edf3" text-anchor="middle">destination 3</text>
<text x="10" y="492" font-size="22" fill="#39d2c0">so only the command can tell them apart</text>
</g>
</svg>
<figcaption><b>Figure 3.</b> Why the 220 were recorded the way they were, as the Data page and the home page explain it. A schematic drawn in the page source from the record; it shows no recorded scene.</figcaption>
</figure>
<div class="bs-part bs-orange"><span class="bs-label">How the 100 were recorded, 14 October</span><ul>
<li><b>Twenty runs of five</b>, each in one sitting, one destination per run.</li>
<li><b>Always from the other rack</b>: 75 from one rack to the other, 25 to the bin, none inside a rack.</li>
<li><b>Colour never identifies the vial</b>: in 95 of the 100 scenes a second vial of the target's colour stands on the source rack.</li>
<li><b>The bin moves</b> every ten demonstrations; <b>the light fades</b> through the afternoon.</li>
<li><b>The operator is in view</b>: at the leader arm, in the wrist camera's view at the start and across the table throughout.</li>
<li>The wrist camera dropped off the bus three times; those three were recorded again.</li>
</ul></div>
</div>

[Figure 3](#fig-contrast) is the reason for the second set. The Lab notes call the new demonstrations "contrastive", and the 12-move gate tests a model the same way, a fixed layout with only the destination changed ([why the 220 were recorded the way they were](demonstrations-record.html#why-the-220-were-recorded-the-way-they-were), [Evaluation](evaluation.html#the-12-move-gate)). What the first models learned from the 100 is in [Training](training.html).

<!-- include: fragments/demonstrations/operator.html -->

<a href="#fig-operator">Figure 4</a> shows where the operator, standing at the leader arm, shows up: across the table and at the side of the picture in every frame, between the gripper jaws at the start, and never overhead. The training copies replace the start frames that show the operator ([the 100 demonstrations](demonstrations-record.html#the-100-demonstrations), [known problems](demonstrations-record.html#known-problems)).

</section>

<section class="card" id="coverage-move-by-move">
<span id="held-out"></span>

## Both sets leave out the same slots on purpose; the 220 add moves inside one rack, with two gaps

<p class="bs-lead">Slots 2 and 5 are never a source and slots 2, 4 and 5 never a destination in either set; the 220 cover every other move between trained slots except L1 → L6 and L4 → L3.</p>

<!-- include: fragments/demonstrations/coverage.html -->

<div class="bs-part bs-teal"><span class="bs-label">Read the figure</span><ul>
<li><b>Held out</b>: slots 2 and 5 never a source, slots 2, 4 and 5 never a destination, so slot 4 is only ever a source. They test whether a model can reach slots no demonstration used.</li>
<li><b>The 100</b>: 32 moves, none inside a rack; each source slot has 11 to 13 demonstrations.</li>
<li><b>The 220</b>: 48 moves, 51 demonstrations inside one rack and 41 to the bin.</li>
<li><b>Two gaps</b>: no demonstration goes from L1 to L6 or from L4 to L3, not on purpose; the recording sheet of the 150 has neither. The 12-move gate used L1 → L6 anyway.</li>
</ul></div>

<!-- include: fragments/demonstrations/per-slot.html -->

<a href="#fig-coverage">Figure 5</a> shows both sets move by move; choose a set above the matrix. The same-rack moves come only from the 150 new demonstrations. <a href="#fig-per-slot">Figure 6</a> adds up the same counts by slot, with Isaac 0.5 Expert's 212 beside the two sets; the 8 set aside come from six source slots. How many demonstrations each move has is in the data and on the Data page ([coverage move by move](demonstrations-record.html#coverage-move-by-move), [held out](demonstrations-record.html#held-out)).

</section>

<section class="card" id="how-the-commands-are-worded">

## Each part of a command comes from its own pool, so one rack-to-rack move has 38,400 possible wordings; the training copies keep one

<p class="bs-lead">A command names the source by slot and rack and the destination by slot and rack or the bin, never by colour, and the k-th demonstration of a move gets the k-th combination, so repeats are phrased differently.</p>

<div class="vs-pair">

<!-- include: fragments/demonstrations/wordings.html -->

<!-- include: fragments/demonstrations/per-move.html -->

</div>

<div class="bs-part bs-violet"><span class="bs-label">How the wording was made</span><ul>
<li><b>Afterwards</b>: a run was recorded with its destination only; one script then read the recording sheet and rewrote every command. No video was touched.</li>
<li><b>Not at random</b>: the k-th demonstration of a move gets the k-th combination.</li>
<li>The example move <code>R3->L6</code> has three recorded wordings; slot 6 has "the last slot" in place of "spot 6".</li>
<li><b>The training copies</b> replace them with one sentence per move, and so does the published 220: 48 distinct commands for 48 moves.</li>
</ul></div>

<a href="#fig-wordings">Figure 7</a> shows how far the recorded wordings are from the possible ones: 100 against tens of thousands per move. <a href="#fig-per-move">Figure 8</a> shows what each move got: in the 100, two to four demonstrations and as many wordings; in the 220, up to nine demonstrations and one sentence. The models then trained on one sentence per move anyway ([how the commands are worded](demonstrations-record.html#how-the-commands-are-worded)). What a command looks like at the robot is in [Task and rig](task-and-rig.html#what-a-command-looks-like).

</section>

<section class="card" id="camera-differences-between-batches">
<span id="recording-batches-of-the-220"></span><span id="known-problems"></span>

## The three batches differ in light, in where one camera stood and in how the vial was released

<p class="bs-lead">The old 70 were recorded in fading light, with the across-the-table camera in another place and with a flatter wrist at release than the 150 new ones.</p>

<!-- include: fragments/demonstrations/batch-diffs.html -->

<div class="bs-part bs-orange"><span class="bs-label">What differs between batches</span><ul>
<li><b>Light</b>: the side cameras are almost black late in the 100; runs 15 to 20 were dropped from the 220.</li>
<li><b>The across-the-table camera</b> (<code>left_top</code>) sits slightly differently in the first 70 than in the later 150; 28 October is within a pixel of 3 November. It was bumped again on 4 Nov, after every recording.</li>
<li><b>Depth</b>: only the 3 November sitting has the RealSense depth stream; it is not in the 220 and no model trains on it.</li>
<li><b>Racks</b>: the pan per slot is the same in all three batches within 2–3°, so the racks have not moved sideways.</li>
</ul></div>

<!-- include: fragments/demonstrations/release.html -->

<a href="#fig-batch-diffs">Figure 9</a> lines up what the record lists: the old 70 differ from the 150 new ones in three ways, and only the 3 November sitting has the depth stream. <a href="#fig-release">Figure 10</a> shows the one difference in how the person demonstrated. The batches carry three sets of names: <code>ws100</code>, <code>contrast</code> and <code>contrast+depth</code> in the data; the first 70, first sitting and second sitting on the Data page; the old 70, batch 1 and batch 2 in the Lab notes ([camera differences between batches](demonstrations-record.html#camera-differences-between-batches), [known problems](demonstrations-record.html#known-problems)). The camera bump is drawn in [Task and rig](task-and-rig.html#camera-position-changes).

</section>

<section class="card" id="training-copies-of-the-sets">

## The models trained on cleaned copies with the idle start and end cut, not on the published sets

<p class="bs-lead">The cleaned copy of the 220 has 113,010 of its 141,735 frames: the idle start and end of each demonstration are cut, the operator is removed from the start frames and each move has one sentence.</p>

<!-- include: fragments/demonstrations/copies.html -->

<div class="bs-part bs-teal"><span class="bs-label">What each copy changed</span><ul>
<li><b>First trim</b>: cut at the first loosening of the gripper; corrected to the real let-go for Pretzel Two and Mango Rice.</li>
<li><b>Operator-free start</b>: the start frames that showed the operator replaced by views of the arm with nobody near it; for Isaac 0.5 Expert on the wrist camera only.</li>
<li><b>One sentence per move</b>, in place of the varied wordings.</li>
<li><b>Minus 8</b>: Isaac 0.5 Expert's copy leaves out episodes 7, 34, 61, 88, 115, 142, 169 and 196, one every 27, set aside for the offline check so the model is scored on demonstrations it never saw.</li>
</ul></div>

<!-- include: fragments/demonstrations/set-aside.html -->

<a href="#fig-copies">Figure 11</a> shows how much each copy cut. <a href="#fig-set-aside">Figure 12</a> shows where the 8 set aside sit in the 220: three in the old 70, two in the 28 October batch and three in the 3 November one ([readings for the figures](demonstrations-record.html#readings-of-2026-12-13-for-the-documentations-figures)). The trimmed and canonical-wording copies are not among the published datasets ([training copies of the sets](demonstrations-record.html#training-copies-of-the-sets)). Why each change was made is in [Training](training.html#data-preparation-that-training-depends-on).

</section>

<section class="card" id="where-the-data-is-published">
<span id="earlier-demonstration-sets"></span>

## Four demonstration sets of the current rig are public on Hugging Face, beside the earlier sets of the August rig

<p class="bs-lead">The 100, the 220 and the two new batches alone are published in LeRobot format at 30 frames a second, and each episode can be watched in the LeRobot visualizer.</p>

<!-- include: fragments/demonstrations/published.html -->

<div class="scroll" role="region" aria-label="The published demonstration sets of the current rig" tabindex="0" data-reader-horizontal>
<table>
<thead><tr><th>Set</th><th>Episodes</th><th>Frames</th><th>Uploaded</th><th>Holds</th></tr></thead>
<tbody>
<tr><th><code>vial-sort-slots-100</code></th><td>100</td><td>58,650</td><td>2026-10-14</td><td>the 100</td></tr>
<tr><th><code>vial-sort-slots-220</code></th><td>220</td><td>141,735</td><td>2026-11-10</td><td>all three batches</td></tr>
<tr><th><code>vial-sort-contrast-51</code></th><td>51</td><td>36,420</td><td>2026-11-10</td><td>the batch of 28 Oct</td></tr>
<tr><th><code>vial-sort-contrast-99-depth</code></th><td>99</td><td>60,993</td><td>2026-11-10</td><td>the batch of 3 Nov, with <code>rs_depth</code></td></tr>
</tbody>
</table>
</div>

<div class="bs-grid g2">
<div class="bs-part bs-muted"><span class="bs-label">Earlier sets, August rig</span><ul>
<li>Six sets, <code>vial-sort-v1-static</code> to <code>vial-sort-v5</code>, uploaded 2026-06-07 to 2026-08-22, 40 to 150 episodes, with the cameras <code>cam_top</code>, <code>cam_wrist</code> and <code>cam_side</code>.</li>
<li>The August page calls them "versions 1 to 5"; no version 3 is listed.</li>
<li><code>vial-flux25</code>, 25 demonstrations of one task, is named only as Sweet Corn's training data.</li>
</ul></div>
<div class="bs-part bs-teal"><span class="bs-label">To find them</span><ul>
<li>The website's <a href="https://cognitive-software-labs.github.io/vial-sort/datasets/">Data page</a> lists every published set and the rollout recordings beside them.</li>
<li>The record maps each field to <code>datasets</code> in <code>src/data/datasets.json</code>.</li>
</ul></div>
</div>

<a href="#fig-published">Figure 13</a> puts every published demonstration set on the calendar, the earlier rig's six beside the current rig's four. The table gives the published sets as read at commit `8065309` ([where the data is published](demonstrations-record.html#where-the-data-is-published), [earlier demonstration sets](demonstrations-record.html#earlier-demonstration-sets)). The August rig is described in [Task and rig](task-and-rig.html#earlier-rigs).

</section>

<section class="card" id="where-the-sources-disagree">
<span id="not-verified"></span>

## The sources disagree on which runs were dark, and no number was checked by hand against the recordings

<p class="bs-lead">The recordings are on the workstation; the recording sheets are in this repository since 5 December, in <code>lab/recording/sheets/</code>. Where the website's pages and the data disagree, the record lists both sides.</p>

<div class="bs-grid g2">
<div class="bs-part bs-orange"><span class="bs-label">Where the sources disagree</span><ul>
<li><b>Which dark runs</b>: runs 15 to 20 dropped as too dark, 30 demonstrations; the side cameras almost black in demonstrations 75 to 99, 25 demonstrations.</li>
</ul></div>
<div class="bs-part bs-muted"><span class="bs-label">Not verified</span><ul>
<li>No number was re-derived from the recordings by hand. On 4 December the data scripts ran on the workstation and wrote the same data the site uses.</li>
<li>Sari Abdan reviewed the record on 5 December, statement by statement.</li>
</ul></div>
</div>

<!-- include: fragments/demonstrations/dark.html -->

<a href="#fig-dark">Figure 14</a> draws the disagreement: counted by run, 30 demonstrations were too dark; counted by demonstration, 25. Every disagreement and open point is in the record with its sources ([where the sources disagree](demonstrations-record.html#where-the-sources-disagree), [not verified](demonstrations-record.html#not-verified)). "Held out" now means only the slots never recorded; the 8 demonstrations left out of Isaac 0.5 Expert's copy are "set aside for the offline check" ([list of terms](docs.development.conventions.md.html#terms)).

</section>

<section class="card" id="what-is-left-open">

## The next demonstrations get a different wording each, and two moves of the 220 still have no demonstration

<p class="bs-lead">One decision waits for the next recording, one gap stays in the 220, and some numbers were never checked against their sources.</p>

<div class="bs-checks open-points">
<div class="bs-check"><span class="bs-badge bs-wait">Decided</span><h3>Paraphrased commands</h3><p>Sari Abdan decided on 4 December that later demonstrations keep a different wording of the command for each demonstration, as the 100 were written, instead of one sentence per move. LeRobot sets validation demonstrations aside per sentence, so a validation split would then have to be made per move.</p></div>
<div class="bs-check"><span class="bs-badge bs-wait">Gap</span><h3>No L1 → L6, no L4 → L3</h3><p>Neither move is among the 220's commands or in the recording sheet of the 150; they were not left out on purpose. The 12-move gate used L1 → L6 anyway.</p></div>
<div class="bs-check"><span class="bs-badge bs-off">Not checked</span><h3>Numbers from the Lab notes</h3><p>The camera offsets, release poses, gripper spans and same-rack share in the Lab notes were not checked against their sources, and the demonstrations per batch for each move are not in this repository.</p></div>
<div class="bs-check"><span class="bs-badge bs-off">Not checked</span><h3>The gripper's units</h3><p>LeRobot as installed today reads the gripper on a 0 to 100 scale of its calibrated range, 0 closed. Whether the October and November recordings used the same is not checked; if they did, gripper values written in degrees here and in the Lab notes are on that scale (<a href="demonstrations-record.html#readings-of-2026-12-13-from-the-data-folders">readings from the data folders</a>).</p></div>
</div>

The decision is a line of [open work](docs.open.open.md.html); the record keeps each point with its source ([how the commands are worded](demonstrations-record.html#how-the-commands-are-worded), [known problems](demonstrations-record.html#known-problems), [not verified](demonstrations-record.html#not-verified)).

</section>
