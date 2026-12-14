+++
title = "Results"
brand_sub = "no run passed · 100 against 220 · far slots · disagreements · where the numbers live · move by move · open problems"
description = "What came out of the arm tests: no run has passed the gate yet, the newer demonstrations made the destination follow the command, every test move by move, and where the per-run numbers live."
components = ["toc", "nav", "filelinks", "vs-explore"]
page_css = ["build-sheet.css", "../site/assets/figure-columns.css", "../site/assets/structure.css", "../site/assets/vs-figures.css"]
toc = [["Overview", "#overview"], ["No run passed", "#readings-at-commit-8065309"], ["100 against 220", "#the-100-against-the-220"], ["On the robot", "#what-each-model-did-on-the-robot-as-written"], ["Disagreements", "#where-sources-disagree"], ["Where the numbers live", "#where-the-results-live"], ["Move by move", "#the-arm-tests-move-by-move"], ["Not solved", "#what-is-not-solved"]]
+++

# Results

<section class="card" id="overview">

<p class="opening-kind"><span class="opening-label">The study · results</span><span class="opening-scope">Explains its record; adds no rule or result</span></p>

## Results <span class="opening-sub">— what the arm tests showed</span>

<p class="bs-lead">On 7 December none of the 23 runs had passed, since a pass needs 10 rollouts at each of the 12 rack slots; on the 220 demonstrations the destination follows the command, but far and held-out slots pull toward the middle, and over the arm tests the failures moved from picking the vial up to putting it down.</p>

<p class="opening-records">Explains the <a href="results-record.html">Results record</a>; adds nothing to it.</p>

<ol class="opening-plan" start="2" aria-label="Chapters of this page">
<li><a href="#readings-at-commit-8065309">No run passed</a></li>
<li><a href="#the-100-against-the-220">100 against 220</a></li>
<li><a href="#what-each-model-did-on-the-robot-as-written">On the robot</a></li>
<li><a href="#where-sources-disagree">Disagreements</a></li>
<li><a href="#where-the-results-live">Where the numbers live</a></li>
<li><a href="#the-arm-tests-move-by-move">Move by move</a></li>
<li><a href="#what-is-not-solved">Not solved</a></li>
</ol>

</section>

<section class="card" id="readings-at-commit-8065309">
<span id="scope"></span><span id="readings-of-2026-12-07"></span>

## No run has passed yet: no run has 10 rollouts at more than one of the 12 rack slots

<p class="bs-lead">On 7 December the data held 23 runs and 333 scored rollouts, and every run was disqualified: only Plain Bagel had 10 rollouts at a rack slot, R6, and a pass needs 10 at all 12.</p>

<!-- include: fragments/results/no-pass.html -->

<a href="#fig-no-pass">Figure 1</a> shows the reason no run passed. It is not a low score: it is too few rollouts per slot to score at all. A pass needs at least 120 rollouts asked for a rack slot, and the most any run has is Plain Bagel's 71; the two Isaac runs have 42 each. Of the 378 takes in the data, 333 are scored, 201 from the operator's notes and 132 from the arm. The 41 left out are 17 restarts of noted moves, 11 rollouts that ended within 3 s, 11 from the earlier table layout of 7 Oct and 2 commands the scorer cannot read; the 4 takes of Isaac's first session, 25 Nov, came before the noted sheet and belong to no run.

<!-- include: fragments/results/slot-counts.html -->

<a href="#fig-slot-counts">Figure 2</a> shows every run against every rack slot. Plain Bagel reached its 10 at R6 when failed first tries began to count, on 6 December; every other slot of every run has fewer. Pick *Still missing for 10* to see how far each run is from a test that could pass at all: Plain Bagel is 49 rollouts short, each Isaac run 78. In the hatched columns, 6 runs have a rollout asked for a held-out destination, Isaac Apple's included; the bin is never part of a score. Every verdict is "Disqualified", and the website's Results page still shows each run's numbers, over the slots it was tried at.

These are readings of the data on one day; the live numbers of every run are on the website's [Results page](https://cognitive-software-labs.github.io/vial-sort/results/), and a rebuild of the data can change them ([readings of 2026-12-07](results-record.html#readings-of-2026-12-07), [readings of 2026-12-13](results-record.html#readings-of-2026-12-13-for-the-documentations-figures); the earlier [readings at commit 8065309](results-record.html#readings-at-commit-8065309)). The score, the pass mark and the 12-move gate are defined in [Evaluation](evaluation.html).

</section>

<section class="card" id="the-100-against-the-220">
<span id="what-the-home-page-compares-π05-on-the-100-demonstrations-versus-the-220"></span>

## On the newer 220 demonstrations the destination follows the command

<p class="bs-lead">On the same 31 moves, Plain Bagel, trained from the base model on the 220 demonstrations, put 21 vials in the asked slot; Mango Pudding, continued from the 100-demonstration model, put 11.</p>

<!-- include: fragments/results/three-runs.html -->

<a href="#fig-three-runs">Figure 3</a> shows what the home page compares: one run of the model trained on the first 100 demonstrations and two of the models trained on the 220. Pick a run to see what it started from and the demonstrations it learned from. The first 100 were recorded one destination per sitting, so the first model took the destination from the camera images; in the newer demonstrations one layout is recorded three times, to three destinations, so only the command can tell them apart ([Demonstrations](demonstrations.html)). The numbers of these three runs are on the website's [Results page](https://cognitive-software-labs.github.io/vial-sort/results/), under the preset "π0.5: 100 → 220 demonstrations".

<!-- include: fragments/results/paired.html -->

<a href="#fig-paired">Figure 4</a> is the cleanest comparison in the repository, because both models ran the same moves ([Arm test, 9 Nov](a16000-arm-test-9nov.html)). Each retried 2 of them, and since 6 December the failed first try counts too, so each has 33 rollouts. Pick *By destination*: asked for slot 6, most of Plain Bagel's squares are solid and most of Mango Pudding's are not. Move by move, the Lab note ranks Plain Bagel better on 16 moves, Mango Pudding on 5 and the same on 10; the three stages of the figure tell fewer outcomes apart than the note does ([readings of 2026-12-13](results-record.html#readings-of-2026-12-13-for-the-documentations-figures)). Neither passed the 12-move gate once a missed drop counts as a failure ([Evaluation](evaluation.html)). Since 7 December the home page's "In short" band describes the run named as its headline in `curation.yaml`, Isaac 0.5 Expert · 21k · sync, and calls it "the best-scoring model so far", as Sari Abdan approved: at 61% it has the highest score of the 23 runs. The run with the latest test day, Isaac Apple · 26k · sync, scores 48% ([what the home page compares](results-record.html#what-the-home-page-compares-π05-on-the-100-demonstrations-versus-the-220), [readings of 2026-12-07](results-record.html#readings-of-2026-12-07)).

</section>

<section class="card" id="what-each-model-did-on-the-robot-as-written">

## Asked for a far or held-out slot, the vial often lands nearer the middle of the rack

<p class="bs-lead">Of the 20 vials asked for slot 4 or 5, Isaac 0.5 Expert put 15 at slot 3 and Isaac Apple 12 at slot 3 and 4 at slot 2, and Plain Bagel's held-out right-rack slots pull toward the middle.</p>

<!-- include: fragments/results/pulls.html -->

<a href="#fig-pulls">Figure 5</a> draws where every vial ended in the runs scored from the operator's notes: the vial lands short of the far and held-out slots, toward the middle of the rack. Its takeaway cards light the rows of the record's readings. Seeing all five cameras did not change that for Isaac Apple; asked for slot 4, it went to slot 2 in 4 rollouts. The Lab notes describe the same pattern in the operator's words, and show it shrinking from Mango Pudding to Plain Bagel. Each model's written account of its tests is on the website's Results page, in the "What happened" tab ([what each model did on the robot](results-record.html#what-each-model-did-on-the-robot-as-written)).

<div class="bs-part bs-violet"><span class="bs-label">The Lab notes, as written</span><h3>Four arm tests, four findings</h3><ul>
<li><b>4 Nov</b>, Mango Lassi, Mango Sorbet, Mango Chutney: the grasp failures came from a normalisation mismatch, the gripper's range widened from 37.4° to 50.8° when the datasets merged. Pinning the quantiles fixed it; then, the note says, the arm went to the middle of the rack whatever the digit (<a href="b4000-arm-test-4nov.html">Arm test, 4 Nov</a>). The arm logs show that on the left rack only: asked for R6, it reached R6 all three times.</li>
<li><b>8 Nov</b>, Mango Pudding: the destination followed the command, but the far slots were squeezed toward the middle (<a href="b16000-arm-test-8nov.html">Arm test, 8–9 Nov</a>).</li>
<li><b>9 Nov</b>, Plain Bagel: slot 6 in 9 of 9, and slots 4 and 5 once each; what was left was mostly the drop (<a href="a16000-arm-test-9nov.html">Arm test, 9 Nov</a>).</li>
<li><b>7 Dec</b>, Isaac Apple, which sees all five cameras: in the asked slot in 17 of the 42 moves on which Isaac 0.5 Expert had 20, and in slot 4 or 5 in none, as Isaac 0.5 Expert (<a href="isaac-5cam-arm-test.html#what-it-shows">five-camera arm test</a>).</li>
</ul></div>

<!-- include: fragments/results/run-slots.html -->

<a href="#fig-run-slots">Figure 6</a> shows, for any run, how often the vial ended in the asked slot at each of the 12 rack slots, with the held-out slots 2, 4 and 5 hatched. Pick a run and its checkpoint to see its bars, and *Compare with* to set a second run beside it. The card *Trained against held-out slots* shows Plain Bagel at 67% over the trained slots and 24% over the held-out ones, the bar a new model has to beat there ([what was decided about the held-out slots](results-record.html#what-was-decided-about-the-held-out-slots)); *Slots 4 and 5* sets the two Isaac 0.5 runs side by side.

</section>

<section class="card" id="where-sources-disagree">

## The written accounts and the scored data disagree in six places

<p class="bs-lead">Where a model's written account or a Lab note gives other counts than the scored data, both are listed. On 4 December each case was traced on the workstation: mostly both sides were right and counted different things.</p>

<!-- include: fragments/results/disagreements.html -->

<a href="#fig-disagreements">Figure 7</a> draws each case as squares, one per rollout, grasp or move, so the two counts stand one above the other: pick a case. The table gives the same cases in words.

<div class="scroll" role="region" aria-label="Where the written accounts and the data disagree" tabindex="0" data-reader-horizontal>
<table>
<thead><tr><th>Where</th><th>The written source says</th><th>The data says</th><th>Checked on 4 December</th></tr></thead>
<tbody>
<tr><th>Rollouts of 4 Nov</th><td>The Lab note: 35 rollouts for B at 4000 (6 full successes, 14 failed at the grasp), 10 for <code>004000_q37</code> (9 picked up, 1 placed), 4 for <code>004000_q37g</code> (0 grasped).</td><td>Mango Lassi 37 rollouts (21 picked up, 6 in the asked slot), Mango Sorbet 11 (10, 1), Mango Chutney 7 (1, 1).</td><td>Both right. The note numbers the operator's moves; the data counts every recorded rollout of 3 s or more, with restarts and rollouts after the note.</td></tr>
<tr><th>Mango Rice, sync</th><td>Two of six in the asked slot, both slot 3; the right vial every time the command was worded as in training.</td><td>Two sync runs: 12k with 1 of 6 (at L3), 10k with 1 of 2 (at R3). Right vial in 4 of 6 and 2 of 2.</td><td>Both right. The account counted both runs together; the 6 rollouts worded as in training all took the right vial.</td></tr>
<tr><th>Crispy Falafel, 30k</th><td>Grasped the asked vial in 4 of 4 grasps.</td><td>2 of 4 rollouts picked up the right vial.</td><td>Both right. The 4 grasps came from 7 rollouts with raw and EMA weights; the data's row is raw only.</td></tr>
<tr><th>Isaac, slot 4</th><td>The vial went to slot 4 five times.</td><td>Slot 4 three times, plus one dropped behind R4 and one wrong vial put in R4, counted as never picked up.</td><td>Both right. The account counts where the vial ended; the matrix sorts by outcome.</td></tr>
<tr><th>Reaching the slot</th><td>The Lab notes' 12-move gate counts a missed drop at the right slot as the right slot.</td><td>A missed drop is not in the asked slot.</td><td>Settled: the gate follows the data's rule too, so Plain Bagel does not pass it.</td></tr>
<tr><th>Pretzel Two</th><td>Its account describes a "separate" table-top test.</td><td>Five of the test's six rollouts never picked up the vial; one took R1 and held it over the bin.</td><td>The test is the last six of its 17 scored rollouts. The scorer had missed the grasp in that one; corrected.</td></tr>
</tbody>
</table>
</div>

The table lists the disagreements in the record's words ([where sources disagree](results-record.html#where-sources-disagree)). Quote the data's counts as the scored ones and the accounts as what was written: they count different things.

</section>

<section class="card" id="where-the-results-live">
<span id="not-verified"></span>

## Every count comes from the operator's notes and the rollout reports; every score is computed when the website is built

<p class="bs-lead">The counts sit in <code>src/data/results.json</code>; the score, the shares and the verdict are not stored anywhere, but computed from those counts each time the website is built.</p>

<figure id="fig-pipeline">
<div class="bs-flow" role="img" aria-label="Measured at the arm: the operator's notes in notes/ and the rollout reports and recordings in the ~/lerobot checkout. Scripts build_data.py and notes_to_yaml.py write the counts into src/data/results.json and every session into src/data/rollouts.json. At build time scoreRun in src/lib/score.ts computes the score, the shares and the verdict, and the Results page shows them.">
<div class="bs-node bs-teal"><span class="bs-label">Measured at the arm</span><b>Notes and reports</b><ul><li>the operator's notes in <code>notes/</code></li><li>rollout reports and recordings in <code>~/lerobot</code>, not in this repository</li></ul></div>
<div class="bs-arrow"><span>scripts</span></div>
<div class="bs-node bs-teal"><span class="bs-label">Generated data</span><b>Counts per run</b><ul><li><code>src/data/results.json</code>: one row per run, the three stages, per slot</li><li><code>src/data/rollouts.json</code>: every session and take</li></ul></div>
<div class="bs-arrow"><span>build</span></div>
<div class="bs-node bs-teal"><span class="bs-label">Computed, not stored</span><b>Score and verdict</b><ul><li><code>scoreRun</code> in <code>src/lib/score.ts</code></li><li>shown on the website's Results page</li></ul></div>
</div>
<figcaption><b>Figure 8.</b> From the arm to the Results page. A diagram drawn in the page source from the record; it shows no measured results.</figcaption>
</figure>

<div class="bs-grid g2">
<div class="bs-part bs-teal"><span class="bs-label">To read the numbers</span><ul>
<li>The live <a href="https://cognitive-software-labs.github.io/vial-sort/results/">Results page</a> renders every run.</li>
<li>No script in this repository prints the scores outside the website's build; <code>npm run build</code>, then the Results page in <code>dist/</code>, is the reproduction.</li>
<li>The record maps each number to its file and key (<a href="results-record.html#where-the-results-live">where the results live</a>).</li>
</ul></div>
<div class="bs-part bs-muted"><span class="bs-label">Not verified</span><ul>
<li>No count was checked against the recordings or the rollout reports; they are not in this repository.</li>
<li>The readings at commit <code>8065309</code> were counted by hand and by a one-off script outside the repository, not by building the website.</li>
<li>Sari Abdan reviewed the record on 6 December; what they could not confirm was checked against the notes and the arm logs.</li>
</ul></div>
</div>

<a href="#fig-pipeline">Figure 8</a> is why this page shows readings at one commit and links the website for the rest: a copy of the run table would go stale with every rebuild of the data ([not verified](results-record.html#not-verified)).

</section>

<section class="card" id="the-arm-tests-move-by-move">

## Over the arm tests, the failures moved from picking the vial up to putting it down

<p class="bs-lead">The arm never picked the vial up in 57 of the 77 rollouts of October and 23 of the 55 of 4 November; from 9 November, Plain Bagel and the two Isaac runs never picked it up in 1 to 4 of a test's rollouts, and what failed was where the vial went.</p>

<!-- include: fragments/results/arm-tests.html -->

<a href="#fig-arm-tests">Figure 9</a> lists every scored rollout of the data, test by test, as the operator ran them. Pick a test. *Where it ended* draws each rollout on the racks, so a run of rows with the dot short of the ring is the pull toward the middle of <a href="#fig-pulls">Figure 5</a>; *In words* gives each one's outcome and the operator's note as written. *Mark* shades the rollouts on moves no demonstration contains, and frames the ones after a restart and the second tries. Mango Pudding, on 8 and 9 November, never picked the vial up in 9 of its 33 rollouts. Each test is written up in its own place:

<div class="bs-grid g2">
<div class="bs-part bs-teal"><span class="bs-label">The tests and their write-ups</span><ul>
<li><b>16–21 Oct</b>, the runs of Spicy Chicken, Pretzel One, Pretzel Two, Crispy Falafel and Mango Rice, scored from the arm: no Lab note; each model in the <a href="models-record.html#all-models">Models record</a>.</li>
<li><b>4 Nov</b>, Mango Lassi, Mango Sorbet and Mango Chutney, scored from the arm: <a href="b4000-arm-test-4nov.html">Arm test, 4 Nov</a>. The note numbers the operator's moves; the figure shows the data's rollouts (<a href="#where-sources-disagree">where sources disagree</a>).</li>
<li><b>8–9 Nov</b>, Mango Pudding: <a href="b16000-arm-test-8nov.html">Arm test, 8–9 Nov</a>.</li>
<li><b>9 Nov</b>, Plain Bagel, on the same moves: <a href="a16000-arm-test-9nov.html">Arm test, 9 Nov</a>.</li>
</ul></div>
<div class="bs-part bs-teal"><span class="bs-label">The tests and their write-ups, continued</span><ul>
<li><b>24 Nov</b>, Plain Bagel's second round of chosen moves: no Lab note; <a href="models-record.html#plain-bagel">Plain Bagel</a> in the Models record.</li>
<li><b>25–27 Nov</b>, Isaac 0.5 Expert, the two-camera run: its moves are the baseline column of the <a href="isaac-5cam-arm-test.html#the-42-moves-in-the-operators-words">five-camera arm test</a>.</li>
<li><b>7 Dec</b>, Isaac Apple, which sees all five cameras: <a href="isaac-5cam-arm-test.html">Arm test: Isaac 0.5 Expert on five cameras</a>.</li>
</ul></div>
</div>

<!-- include: fragments/results/trained-moves.html -->

<a href="#fig-trained-moves">Figure 10</a> sets the tests side by side, each split into the moves its run's demonstrations contain and the ones they do not. In October most rollouts end at the pickup; from 4 November on, more of the failures are a vial picked up and put down elsewhere, and in the tests of Plain Bagel and the Isaac runs the vial ends in the asked slot less often on untrained moves than on trained ones. On 7 December Isaac Apple put 8 of 12 vials in the asked slot on trained moves and 9 of 30 on untrained ones. The counts per test are in the record ([readings of 2026-12-13](results-record.html#readings-of-2026-12-13-for-the-documentations-figures)).

</section>

<section class="card" id="what-is-not-solved">

## Unseen destinations, the pass mark and small numbers are still open

<p class="bs-lead">The home page names four things that are not solved, and the last arm test of Plain Bagel adds the drop and a bumped camera; what a new model must beat at the unseen destinations is decided.</p>

<div class="bs-board">
<div class="bs-row"><span class="bs-state bs-wait">Open</span><b>Unseen destinations</b><span>The models do much worse on the slots no demonstration used as a destination than on the others.</span></div>
<div class="bs-row"><span class="bs-state bs-wait">Open</span><b>The pass mark</b><span>No run has reached 70% with at least 10 rollouts at every slot.</span></div>
<div class="bs-row"><span class="bs-state bs-wait">Open</span><b>Small numbers</b><span>Many runs have a handful of rollouts, so one rollout moves a run a long way.</span></div>
<div class="bs-row"><span class="bs-state bs-wait">Open</span><b>Not a planned evaluation</b><span>These are test runs made during development; how they are run and scored is in <a href="evaluation.html">Evaluation</a>.</span></div>
<div class="bs-row"><span class="bs-state bs-wait">Open</span><b>The drop</b><span>On 9 Nov, Plain Bagel missed 6 drops at the right slot, the gripper opening within 3–5° per joint of the successful releases.</span></div>
<div class="bs-row"><span class="bs-state bs-wait">Open</span><b>The bumped camera</b><span>The across-the-table camera (<code>left_top</code>) was bumped on 4 Nov; its effect is not proven (<a href="task-and-rig.html#camera-position-changes">Task and rig</a>).</span></div>
<div class="bs-row"><span class="bs-state bs-ok">Decided</span><b>The bar for unseen destinations</b><span>A new model is worth a full test when it beats Plain Bagel's 24% at the held-out slots (25 Nov). A slot lookup table does not count (25 Nov), and turning the slot number into a target position before the model acts was set aside (27 Nov).</span></div>
</div>

The first four points are the home page's own list, with its numbers filled from the data at build time; the next two are from the [Arm test, 9 Nov](a16000-arm-test-9nov.html) ([what is not solved](results-record.html#what-is-not-solved)). The last is what was decided about the held-out slots: the bar that <a href="#fig-run-slots">Figure 6</a> shows, and two routes that were ruled out ([what was decided about the held-out slots](results-record.html#what-was-decided-about-the-held-out-slots)).

</section>
