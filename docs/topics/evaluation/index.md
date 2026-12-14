+++
title = "Evaluation"
brand_sub = "the score · why · stages · notes or arm · left out · the rollout · the 12-move gate · caveats · left open"
description = "How a model is tested on the arm and scored: the score of a run, the three outcome stages, scoring from the operator's notes or from the arm, the 12-move gate and what the numbers cannot say."
components = ["toc", "nav", "filelinks", "code", "vs-explore"]
page_css = ["build-sheet.css", "../site/assets/figure-columns.css", "../site/assets/structure.css", "../site/assets/vs-figures.css"]
toc = [["Overview", "#overview"], ["The score", "#the-score-of-a-run"], ["Why this score", "#why-it-is-built-this-way"], ["Three stages", "#the-three-outcome-stages"], ["Notes or arm", "#how-a-rollout-is-scored"], ["Left out", "#what-is-scored-and-what-is-left-out"], ["A rollout", "#how-a-rollout-is-run"], ["12-move gate", "#the-12-move-gate"], ["Cannot say", "#what-the-numbers-cannot-say"], ["Disagreements", "#where-sources-disagree"], ["Left open", "#what-is-left-open"]]
+++

# Evaluation

<section class="card" id="overview">

<p class="opening-kind"><span class="opening-label">Methods · explanation</span><span class="opening-scope">Explains its record; adds no rule or result</span></p>

## Evaluation <span class="opening-sub">— how a model is tested on the arm and scored</span>

<p class="bs-lead">How a rollout is run, noted and scored: a run's score is the mean of its 12 rack-slot shares, and it passes at 70% only with 10 rollouts at every slot, which no run has yet.</p>

<p class="opening-records">Explains the <a href="evaluation-record.html">Evaluation record</a>; adds nothing to it.</p>

<ol class="opening-plan" start="2" aria-label="Chapters of this page">
<li><a href="#the-score-of-a-run">The score</a></li>
<li><a href="#why-it-is-built-this-way">Why this score</a></li>
<li><a href="#the-three-outcome-stages">Three stages</a></li>
<li><a href="#how-a-rollout-is-scored">Notes or arm</a></li>
<li><a href="#what-is-scored-and-what-is-left-out">Left out</a></li>
<li><a href="#how-a-rollout-is-run">A rollout</a></li>
<li><a href="#the-12-move-gate">12-move gate</a></li>
<li><a href="#what-the-numbers-cannot-say">Cannot say</a></li>
<li><a href="#where-sources-disagree">Disagreements</a></li>
<li><a href="#what-is-left-open">Left open</a></li>
</ol>

</section>

<section class="card" id="the-score-of-a-run">
<span id="scope"></span><span id="definition"></span><span id="worked-out-on-one-run"></span>

## A run's score is the mean of its 12 rack-slot shares; it passes only at 70% with 10 rollouts at every slot

<p class="bs-lead">For each rack slot, the score takes the share of rollouts asked to end there that ended in the asked slot, and averages those shares; the bin is left out.</p>

<!-- include: fragments/evaluation/score.html -->

<div class="bs-grid g2">
<div class="bs-specs"><div><span class="bs-label">Isaac Apple, trained slots</span><b>66.7%</b></div><div><span class="bs-label">Isaac Apple, held-out slots</span><b>30%</b></div><div><span class="bs-label">Isaac Apple, score</span><b>48.3% ≈ 48%</b></div></div>
<div class="bs-part bs-teal"><span class="bs-label">The definition</span><ul>
<li><b>Share of a slot</b>: rollouts that ended in the asked slot, over the rollouts asked to end there.</li>
<li><b>Score</b>: the plain mean of the shares of the rack slots that had at least one rollout. The trained-slot and held-out shares are the same mean over slots 1, 3, 6 and over 2, 4, 5 of both racks.</li>
<li><b>Pass</b>: at least 10 rollouts at every one of the 12 rack slots, and a score of at least 70%. Otherwise "Below 70%", or "Disqualified: under 10 rollouts at k of 12 slots".</li>
<li><b>Weak slot</b>: a slot at 50% or less.</li>
</ul></div>
</div>

<a href="#fig-score">Figure 1</a> works the score out for any run, as the website's Testing page does for one. Each column is a rack slot, with a dashed cell for each of the 10 rollouts a pass needs there; filled cells are vials that ended in the asked slot. It opens on Isaac Apple, the newest run scored from the operator's notes. Its six trained slots average 66.7% and its six held-out slots 30%, so the score is 48.3%; with 2 to 5 rollouts per slot it is disqualified. Pooled over every rollout it would be 17 of 42, 40%, and five of its slots are at 0%. Isaac 0.5 Expert · 21k · sync, the newest before it, on the same 42 moves, scores 60.8%: 91.7% on the trained slots and 30% on the held-out ones. Pooled it has 20 of 42, 48%, and the median of its shares is 90%: four slots at 0% pull the mean down where a median would hide them. Pick Mango Rice at 10k to see a score that rests on two rollouts. The score is defined once, in `src/lib/score.ts`, "as agreed with the supervisor on 24 Nov 2026" ([the score of a run](evaluation-record.html#the-score-of-a-run), [every run worked out](evaluation-record.html#readings-of-2026-12-13-for-the-documentations-figures)). What the runs scored is in [Results](results.html).

</section>

<section class="card" id="why-it-is-built-this-way">
<span id="the-fixed-slot-split-and-the-training-sets"></span>

## Every slot counts the same, and the 70% bar is on the mean, not on each slot

<p class="bs-lead">A per-slot mean stops the slots tried most from deciding the score, and a bar on the mean keeps luck at ten rollouts from failing a good model.</p>

<!-- include: fragments/evaluation/aggregates.html -->

<a href="#fig-aggregates">Figure 2</a> puts the score beside the two numbers it was chosen over, on the five runs tried at 8 rack slots or more. The median hides failing slots: seven slots at 80% and five at 0% have a median of 80% but a mean of 47%, and Isaac 0.5 Expert's median sits far above its score. Pooling lets the slots tried most decide: Pooled over its 71 rollouts at rack slots, Plain Bagel has 54.9%; its score is 46%, every slot counted the same however often it was tried.

<!-- include: fragments/evaluation/luck.html -->

<a href="#fig-luck">Figure 3</a> is the reason the 70% bar stands on the mean and not on each slot. A slot that really works 80% of the time scores 6 of 10 or less about one time in eight, so a model that good everywhere would show at least one slot below 7 of 10 about four times in five; even at 90% it happens about one time in seven. The mean of 120 rollouts evens that out.

<div class="bs-part bs-violet"><span class="bs-label">The reasons, as the Testing page gives them</span><ul>
<li><b>Every place counts the same</b>, however many rollouts went there. In machine-learning words each share is that slot's recall and the score is the balanced accuracy.</li>
<li><b>The bin is left out</b>: it is an easy target and would lift the score.</li>
<li><b>No true negatives</b>: every rollout asks for some slot, so a miss is a vial that ended anywhere else.</li>
<li><b>Not plain accuracy</b>: pooling would let the slots tried most decide.</li>
<li><b>The mean, not the median</b>: the median hides slots that fail.</li>
<li><b>The bar on the mean</b>: ten rollouts leave room for luck; the mean of 120 evens it out.</li>
</ul></div>

The split into trained and held-out slots is fixed for every run, and it matches all three training sets as recorded ([why it is built this way](evaluation-record.html#why-it-is-built-this-way), [the fixed slot split](evaluation-record.html#the-fixed-slot-split-and-the-training-sets)).

</section>

<section class="card" id="the-three-outcome-stages">
<span id="the-outcome-kinds-and-how-they-map-to-the-stages"></span><span id="where-every-vial-ended-the-confusion-matrix"></span><span id="terms"></span>

## Every rollout ends in one of three stages: never picked it up, picked up but not in the asked slot, or in the asked slot

<p class="bs-lead">A rollout counts at the furthest stage it reached, and a vial dropped beside the asked slot is a failure like one put in another slot.</p>

<!-- include: fragments/evaluation/stages.html -->

<a href="#fig-stages">Figure 4</a> shows how a note becomes a stage, with the notes of each run behind it. A missed drop beside the asked slot counts as a failure, "the operator's rule, 24 Nov"; a wrong vial counts as never picked up even when it was then put in the asked slot. Isaac Apple's failures are mostly a vial put in another slot, not a vial never picked up.

<!-- include: fragments/evaluation/funnel.html -->

<a href="#fig-funnel">Figure 5</a> is a run's funnel: rollouts, then "Picked up the right vial", then "In the asked slot". In October most rollouts were lost at the pickup; the runs of late November and December pick the vial up almost every time and lose it at the drop. For runs scored from notes, a table of where every vial ended gives each slot's share as its diagonal ([the three outcome stages](evaluation-record.html#the-three-outcome-stages), [the confusion matrix](evaluation-record.html#where-every-vial-ended-the-confusion-matrix)). The page's terms follow the project's [list of terms](docs.development.conventions.md.html#terms).

<div class="bs-part bs-teal"><span class="bs-label">The stages, worst to best</span><ul>
<li><b>Never picked it up</b>: the gripper closed on another vial, on an empty hole or not at all, or closed on the right vial and never lifted it.</li>
<li><b>Picked up, not in the asked slot</b>: the right vial was picked up but let go at another slot, dropped in front of or behind the asked slot, or never let go.</li>
<li><b>In the asked slot</b>: the vial ended there. From notes, that is what the operator saw; from the arm, the arm let go at the asked slot within half a slot, unless a person saw otherwise.</li>
</ul></div>

</section>

<section class="card" id="how-a-rollout-is-scored">
<span id="from-the-arm-the-scorer"></span><span id="eye-checks"></span><span id="from-the-operators-notes"></span><span id="the-notes-format"></span><span id="from-a-note-to-an-outcome-scriptsnotes_to_yamlpy"></span>

## Four runs are scored from the operator's notes; the other 19 from the arm, which cannot see the vial

<p class="bs-lead">A run is scored one way only: from what the operator saw and wrote at the robot, or from the arm's joint angles by a scorer that a person's eye check sometimes overrules.</p>

<div class="bs-grid g2">
<div class="bs-part bs-teal"><span class="bs-label">From the operator's notes</span><h3>Isaac Apple, Isaac 0.5 Expert, Plain Bagel, Mango Pudding</h3><ul>
<li>The operator types one line per move, <code>&lt;n&gt;: &lt;source&gt; &lt;destination&gt;: &lt;what happened&gt;</code>.</li>
<li><code>scripts/notes_to_yaml.py</code> reads only the part after the last "then" and applies fixed rules in order; a note no rule reads stops the script, "so nothing is guessed".</li>
<li>The note is the score: these rollouts are not counted as eye checks.</li>
</ul></div>
<div class="bs-part bs-orange"><span class="bs-label">From the arm</span><h3>The scorer, all other runs</h3><ul>
<li>It reads the joint angles, finds each grasp and release, and matches the arm's pose to the same moment of the demonstrations to find the slot.</li>
<li>It is accurate to about half a slot and cannot see the vial.</li>
<li>A rollout it scores as in the asked slot that a person saw outside it becomes "Picked up, not in the asked slot".</li>
</ul></div>
</div>

<!-- include: fragments/evaluation/eye.html -->

<a href="#fig-eye">Figure 6</a> is why a score from the arm is weaker evidence than one from notes. Of the 23 watched rollouts the scorer read as in the asked slot, a person saw the vial in it in 11, outside it in 9 and could not tell in 3. Of the 56 rollouts a person watched, the vial was outside the slot in 42, but the other 33 of the 42 a person saw outside the slot were scored as not in it by the scorer too: the checks matter where the scorer says "in the slot". Most of the checks are of Mango Lassi on 4 November. The scorer is in this repository since 5 December, as `lab/evaluation/assess_rollouts.py`, and scores the old recordings exactly as before ([how a rollout is scored](evaluation-record.html#how-a-rollout-is-scored), [the eye checks, run by run](evaluation-record.html#readings-of-2026-12-13-for-the-documentations-figures), [not verified](evaluation-record.html#not-verified)).

<!-- fold: code How the operator writes a note -->

The writing guide printed in each notes file, a few of its lines:

```text
1: L1 R2: success
3: L1 R4: put in R3
13: L3 R4: missed drop in front of R3
8: R1 L3: didn't grasp
5: L1 R2: didn't grasp, then success
6: R1 L2: success (restart: vial knocked over)
```

A slot is a side and a number: L or R, 1–6 with 1 nearest the arm, or `bin`. The full guide, the eight reading rules and the four notes files are in the record ([the notes format](evaluation-record.html#the-notes-format), [from a note to an outcome](evaluation-record.html#from-a-note-to-an-outcome-scriptsnotes_to_yamlpy)).

<!-- /fold -->

</section>

<section class="card" id="what-is-scored-and-what-is-left-out">
<span id="resets-restarts-and-retries"></span>

## 333 rollouts in 23 runs are scored; restarts are the largest group left out

<p class="bs-lead">Every rollout over 3 s with a readable command is scored, moves no demonstration contains included; a noted try counts once. A first try the note says failed counts too; a take restarted after a wrong setup is left out.</p>

<!-- include: fragments/evaluation/takes.html -->

<div class="bs-part bs-orange"><span class="bs-label">Restarts and retries</span><ul>
<li>A <b>restart</b> is a new take of the same move that the notes do not mention, or, since 7 December, a take of another move that the next note names as a restart: Sari Abdan started it again because the scene was set up wrong. It is left out and counted as such. One note uses the notes guide's <code>&lt;result&gt; (restart: &lt;why&gt;)</code>: #12 of Isaac Apple's test, run after a move typed by mistake.</li>
<li>A <b>retry</b> the note mentions, <code>&lt;first try&gt;, then &lt;final result&gt;</code>, counts both tries when the first has a take of its own, the first as a failure (Sari Abdan, 6 December). A recovery within one rollout counts once.</li>
<li>Of the 333 scored rollouts, 125 are on moves no demonstration contains, held-out slots included.</li>
<li>Isaac's first session, 25 Nov, came before the noted sheet; it gets a run of its own that no model claims.</li>
</ul></div>

<a href="#fig-takes">Figure 7</a> follows every take in the data. Of the 378 takes in the data, 41 are left out and 4 belong to no run; restarts are the largest group left out. Pick a case to see real takes of one noted move and which of them count. Restarts in the data: 1 for Isaac Apple, 3 for Isaac 0.5 Expert, 9 for Plain Bagel, 4 for Mango Pudding ([what is scored and what is left out](evaluation-record.html#what-is-scored-and-what-is-left-out), [resets, restarts and retries](evaluation-record.html#resets-restarts-and-retries)).

</section>

<section class="card" id="how-a-rollout-is-run">
<span id="execution-modes-and-replanning"></span><span id="session-settings-recorded-in-the-lab-notes"></span>

## A rollout starts from the home pose and runs until a person stops it; in sync mode no model reached the 30 actions a second it aims for

<p class="bs-lead">The follower arm starts every rollout from the pose every demonstration started from, the model drives it from the cameras and joint angles, and each session is stored as a LeRobot dataset.</p>

<!-- include: fragments/evaluation/session.html -->

<div class="bs-part bs-teal"><span class="bs-label">One rollout</span><ol>
<li><b>Home pose</b>: so a crash in the last session cannot shift "home".</li>
<li><b>The command</b>: from 21 October a short code ("R3 L1") expands to the exact training wording; before that it was typed by hand. Sari Abdan types it as <code>/go R1 L6</code>.</li>
<li><b>The run</b>: a person starts it; it ends when a person stops it or a camera drops off the bus.</li>
<li><b>Replanning</b>: every few dozen actions. In sync mode the arm waits for each replan; with RTC it does not.</li>
<li><b>Stored</b>: one LeRobot dataset per session, uploaded to Hugging Face.</li>
</ol></div>

<a href="#fig-session">Figure 8</a> is one session on the arm, from the home pose to the recording on Hugging Face. The operator types the command as <code>/go R1 L6</code>, a note as <code>/note &lt;what happened&gt;</code> and <code>/stop</code> at the end; every recorded session is uploaded to Hugging Face, public, by Sari Abdan's decision of 24 November. From 4 Nov 18:33 every arm test ran with the across-the-table camera shifted ([Task and rig](task-and-rig.html#camera-position-changes); [how a rollout is run](evaluation-record.html#how-a-rollout-is-run)).

<!-- include: fragments/evaluation/modes.html -->

<a href="#fig-modes">Figure 9</a> shows why sync mode is slow: the arm waits at each replan. π0.5 replans every 15 actions in the sessions of 8–9 Nov, FLUX 3 Action every 32 with a freeze of about 1.3 s, and Isaac 0.5 plans 60 actions and runs 30: Isaac 0.5 Expert plans them in about half a second, Isaac Apple, with five cameras, in about 0.62 s. Of the 23 runs, 17 are sync and 6 are RTC; pick <i>Sync and RTC</i> to see which ([execution modes and replanning](evaluation-record.html#execution-modes-and-replanning)).

</section>

<section class="card" id="the-12-move-gate">
<span id="the-offline-gate"></span>

## No model passed the 12-move gate once a missed drop counts as a failure

<p class="bs-lead">The 12-move gate keeps the vial layout fixed and changes only the destination in the command, so a model that reads the destination off the cameras cannot pass.</p>

<!-- include: fragments/evaluation/gate.html -->

<div class="bs-grid g2">
<div class="scroll" role="region" aria-label="The three blocks of the 12-move gate" tabindex="0" data-reader-horizontal>
<table>
<thead><tr><th>Block</th><th>Layout</th><th>Commands</th></tr></thead>
<tbody>
<tr><th>A</th><td>vial at R3</td><td><code>/t R3 L1</code>, <code>/t R3 L3</code>, <code>/t R3 L6</code>, <code>/t R3 bin</code></td></tr>
<tr><th>B</th><td>vial at L3</td><td><code>/t L3 R1</code>, <code>/t L3 R3</code>, <code>/t L3 R6</code>, <code>/t L3 bin</code></td></tr>
<tr><th>C</th><td>as needed</td><td><code>/t R6 R1</code>, <code>/t R1 R6</code>, <code>/t L1 L6</code>, <code>/t L6 L1</code></td></tr>
</tbody>
</table>
</div>
<div class="bs-part bs-muted"><span class="bs-label">Not part of the score</span><ul>
<li>The gate is a protocol of the November sessions, written in the Lab note of 4 Nov. The website does not show it.</li>
<li>Counting missed drops, as the Lab notes did, Plain Bagel had 9 of 12 and met the gate with no margin; on strict first tries 8 of 12. L1 → L6 is in none of the 220 demonstrations; without it Mango Pudding still fails.</li>
<li>The offline gate, a checkpoint shown recorded frames without the robot, is a different test; <a href="training.html">Training</a> owns it.</li>
</ul></div>
</div>

<a href="#fig-gate">Figure 10</a> draws both sessions move by move against the two pass marks, at least 9 of 12 right slot and at least 11 of 12 right vial. Restated on 4 December, with a missed drop as a failure, neither passes: Plain Bagel put 7 of 12 in the right slot and Mango Pudding 5. Switch to the Lab notes' count to see Plain Bagel's two missed drops lift it to 9. Mango Lassi on 4 Nov was "not met", over all 35 rollouts. Isaac 0.5 Expert's notes carry a stopping rule of the same kind; 6 of its 16 held-out moves in blocks 1–4 ended in the asked slot, and the test went on. Isaac Apple's test of 7 December, counted the same way, had 6 of 16 as well and also went on ([the 12-move gate](evaluation-record.html#the-12-move-gate)).

</section>

<section class="card" id="what-the-numbers-cannot-say">

## The numbers are small, uncontrolled and partly from a scorer that cannot see the vial

<p class="bs-lead">These are test runs made during development, not a planned evaluation; read each run's numbers with its rollout count and how it was scored.</p>

<!-- include: fragments/evaluation/limits.html -->

<div class="bs-board">
<div class="bs-row"><span class="bs-state bs-wait">Limit</span><b>Small</b><span>The biggest run has 84 rollouts and 11 runs have five or fewer. Only one rack slot of one run has 10 rollouts, so every run is disqualified.</span></div>
<div class="bs-row"><span class="bs-state bs-wait">Limit</span><b>Not controlled</b><span>The runs differ in training data, length and mode.</span></div>
<div class="bs-row"><span class="bs-state bs-wait">Limit</span><b>Not planned</b><span>52 sessions, uneven in the moves tried, with no fixed number of rollouts per move.</span></div>
<div class="bs-row"><span class="bs-state bs-wait">Limit</span><b>Not comparable with August</b><span>The August pages show a person-scored evaluation of a different, earlier system, 79 rollouts.</span></div>
<div class="bs-row"><span class="bs-state bs-wait">Limit</span><b>The scorer cannot see the vial</b><span>For the 19 runs scored from the arm, of the 56 rollouts a person watched, 42 had the vial outside the slot.</span></div>
<div class="bs-row"><span class="bs-state bs-wait">Limit</span><b>One person's reading</b><span>The notes are the operator's reading at the robot, turned into outcomes by fixed rules; a misreading is fixed by hand in the yaml.</span></div>
</div>

<a href="#fig-limits">Figure 11</a> lays the 23 runs side by side: they differ in training set, mode and how they were scored all at once, and none comes near the 120 rollouts a pass needs at the least. The list is the Testing page's "What the numbers cannot say" and the home page's "What is not solved"; the record counted 49 sessions at commit 8065309, before Isaac Apple's three ([what the numbers cannot say](evaluation-record.html#what-the-numbers-cannot-say)).

</section>

<section class="card" id="where-sources-disagree">
<span id="not-verified"></span><span id="where-these-facts-come-from"></span>

## The disagreements are settled; the scorer and the rollout program are in this repository now

<p class="bs-lead">The scorer moved into this repository on 5 December, <code>lab/evaluation/assess_rollouts.py</code>, and scores exactly as before; the rollout program followed on 6 December, in <code>lab/rollout/</code>. This page describes both as the website and the code comments do, and lists where sources disagree.</p>

<div class="bs-grid g2">
<div class="bs-part bs-orange"><span class="bs-label">Where sources disagree</span><ul>
<li><b>Reaching the slot</b>: the Lab notes' 12-move gate counted a missed drop at the right slot as the right slot; the score, since "the operator's rule, 24 Nov", does not. Settled on 4 December: the gate follows the rule too, so Plain Bagel does not pass it.</li>
<li><b>Two missed grasps</b>, corrected on 4 December: in one Mango Sorbet and one Pretzel Two rollout the scorer read no grasp of the right vial, though the operator's notes and the last frame show one. <code>curation.yaml</code> can now say so (<code>picked_up</code>), and both count as picked up, not in the asked slot.</li>
<li><b>Rollout counts of 4 Nov</b>, traced on 4 December: the Lab note numbers the operator's moves (35, 10 and 4), and the data counts every recorded rollout of 3 s or more (37, 11 and 7), with restarts and rollouts recorded after the note.</li>
<li><b>The 4 Nov notes</b> sat partly on the wrong rollouts in <code>curation.yaml</code>. Corrected on 4 December by move and end frame; Mango Lassi still has 6 in the asked slot.</li>
</ul></div>
<div class="bs-part bs-muted"><span class="bs-label">Not verified</span><ul>
<li>The scorer's code, now in <code>lab/evaluation/</code>, was not re-read line by line; the rollout program is still in the <code>~/lerobot</code> checkout; the eye checks were not read.</li>
<li>Checked on 6 December: rerun, <code>scripts/notes_to_yaml.py</code> wrote the same three yaml files as in <code>notes/</code>, so none carries a hand fix.</li>
<li>π0.5's rate in RTC mode was never logged; its October replan interval is the script's default, assumed 15. Every session with a session record ran 60 s per take (FLUX 90 s), the October commands 90 s.</li>
<li>Sari Abdan reviewed the record on 6 December. Since then a failed first try with a recording of its own counts as a failure.</li>
</ul></div>
</div>

The full lists, with their sources, are in the record ([where sources disagree](evaluation-record.html#where-sources-disagree), [not verified](evaluation-record.html#not-verified)).

</section>

<section class="card" id="what-is-left-open">

## Three facts of past sessions were never recorded: whether the vials stayed put in the gate, who checked by eye, and how long some takes could run

<p class="bs-lead">The record names three facts that no file of the past sessions holds.</p>

<div class="bs-checks open-points">
<div class="bs-check"><span class="bs-badge bs-off">Not recorded</span><h3>The vials in the 12-move gate</h3><p>Whether the other vials stayed in place within each block is not recorded, and Sari Abdan does not remember.</p></div>
<div class="bs-check"><span class="bs-badge bs-off">Not recorded</span><h3>Who checked by eye</h3><p><code>curation.yaml</code> lists which rollouts were checked by eye, but not by whom. Sari Abdan says most are theirs, and a few may be an AI agent's.</p></div>
<div class="bs-check"><span class="bs-badge bs-off">Not known</span><h3>The time per take</h3><p>Known for the sessions with a session record, 60 s and 90 s for the FLUX session, and for the October commands, 90 s; for the other sessions it is not known.</p></div>
</div>

The record keeps each point with its source ([the 12-move gate](evaluation-record.html#the-12-move-gate), [not verified](evaluation-record.html#not-verified)). What the scores themselves cannot say is in [Cannot say](#what-the-numbers-cannot-say).

</section>
