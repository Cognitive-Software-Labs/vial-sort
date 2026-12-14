+++
title = "Where the project stands"
brand_sub = "in numbers · fixed and not solved · how far each family got · work owed · what is not checked"
description = "Where the vial-sort project stands: its numbers, what the records call fixed, answered and not solved, how far each model family got on the arm, the work owed and what comes next, and which records a person has reviewed."
page_only = "gathers the states, numbers and open work that the records and the data hold, each linked to its record; it states no status of its own"
components = ["toc", "nav", "filelinks", "vs-explore"]
page_css = ["build-sheet.css", "../site/assets/structure.css", "../site/assets/vs-figures.css", "../site/assets/overview.css"]
toc = [["Overview", "#overview"], ["In numbers", "#in-numbers"], ["Fixed and not", "#fixed-and-not-solved"], ["How far", "#how-far-each-family-got"], ["Work owed", "#work-owed-and-what-comes-next"], ["Not checked", "#what-is-left-open"]]
+++

# Where the project stands

<section class="card" id="overview">

<p class="opening-kind"><span class="opening-label">Overview · where it stands</span><span class="opening-scope">Gathers from the records; adds no status</span></p>

## Where the project stands <span class="opening-sub">— what is fixed, what is not, and what comes next</span>

<p class="bs-lead">The models do much worse on the slots no demonstration ended in than on the others: neither Isaac model put the vial in slot 4 or 5 once. No run has passed. Six pieces of work are owed, and further Isaac work starts from the two-camera model.</p>

<p class="opening-records">Gathered from the data in <code>src/data/</code> of 7 December 2026, the <a href="results-record.html#what-is-not-solved">results record's “what is not solved”</a>, <a href="docs.open.open.md.html">open work</a>, the <a href="isaac-5cam-arm-test.html#what-it-shows">latest arm test</a>, and the records of <a href="training-record.html">training</a>, <a href="models-record.html">models</a>, <a href="evaluation-record.html">evaluation</a> and <a href="task-and-rig-record.html">the task and rig</a>. Each card says which record keeps it, in that record's own words.</p>

<p class="ov-pages"><span>Overview, page 1 of 6</span> <b>Where the project stands</b> · <a href="timeline.html">How the project got here</a> · <a href="what-was-tried.html">What was tried, and what came of it</a> · <a href="what-went-wrong.html">What went wrong, and how it was found</a> · <a href="decisions.html">Who decided what, and why</a> · <a href="glossary.html">What every name means</a></p>

<ol class="opening-plan" start="2" aria-label="Chapters of this page">
<li><a href="#in-numbers">In numbers</a></li>
<li><a href="#fixed-and-not-solved">Fixed and not</a></li>
<li><a href="#how-far-each-family-got">How far</a></li>
<li><a href="#work-owed-and-what-comes-next">Work owed</a></li>
<li><a href="#what-is-left-open">Not checked</a></li>
</ol>

</section>

<section class="card" id="in-numbers">

## 220 demonstrations, 13 models, 23 runs on the arm and 333 scored rollouts, and no run has passed

<p class="bs-lead">The best score is Isaac 0.5 Expert's 61%; a pass needs 70% with 10 rollouts at every one of the 12 rack slots, and only one slot of one run has 10.</p>

<!-- include: fragments/overview/where-it-stands/numbers.html -->

<a href="#fig-numbers">Figure 1</a> puts the numbers to remember side by side. Each tile opens a card with what it counts, the file it is read from and the record that states it. The numbers are those of the data of 7 December, after Isaac Apple's test ([results record, readings of 2026-12-07](results-record.html#readings-of-2026-12-07)); the next rebuild of the data can change them, and the figure follows it.

</section>

<section class="card" id="fixed-and-not-solved">

## Four problems were fixed in the data and the training; the slots no demonstration ended in are not solved

<p class="bs-lead">The first models read the destination off the picture, froze at home, let go too early and lost the grasp; each was fixed. The held-out slots, the pass mark and the small numbers are what the results record calls not solved.</p>

<!-- include: fragments/overview/where-it-stands/status.html -->

<a href="#fig-status">Figure 2</a> sorts the problems and questions by what the records say of them. The fixes were all made between 19 October and 7 November, three of them in the demonstrations rather than in the training. Two questions were answered since: training from the public base did better than continuing the first model, 21 against 11 of 33 rollouts on the same moves, and five cameras did not help Isaac, 17 against 20 of 42. What each problem cost and how it was found is on [What went wrong, and how it was found](what-went-wrong.html).

</section>

<section class="card" id="how-far-each-family-got">

## Both Isaac models reach slot 2 and never slot 4 or 5; among the π0.5 runs only Plain Bagel reached slots 4 and 5

<p class="bs-lead">Every family picked up the right vial and put it in a trained slot at least once. The FLUX runs were never asked for a held-out slot, and no run of any family passed.</p>

<!-- include: fragments/overview/where-it-stands/how-far.html -->

<a href="#fig-how-far">Figure 3</a> adds up each family's runs, step by step from picking up the right vial to a pass. Both Isaac models put the vial in slot 2 in 9 of 10 moves and in slots 4 and 5 in none of 20 ([models record, Isaac 0.5 Expert](models-record.html#isaac-05-expert), [Isaac Apple](models-record.html#isaac-apple)). Plain Bagel reached L4 once in 3, L5 three times in 5 and R4 once in 5 ([results record, the held-out slots](results-record.html#what-was-decided-about-the-held-out-slots)). The families were not tried on the same moves, so the figure says how far each got, not which is better.

</section>

<section class="card" id="work-owed-and-what-comes-next">

## Six pieces of work are owed; the aim is the held-out slots, and Isaac work goes on from the two-camera model

<p class="bs-lead">The open work is a review, the last step of the code's move, a script defect, the paraphrased demonstrations, the recordings' cards and a step back across the experiments.</p>

<!-- include: fragments/overview/where-it-stands/owed.html -->

<a href="#fig-owed">Figure 4</a> places each line of [open work](docs.open.open.md.html) at the day it began, beside the two choices the records keep about what to try next: a new model is worth a full test when it beats Plain Bagel's 24% on the held-out slots ([results record](results-record.html#what-was-decided-about-the-held-out-slots)), and further Isaac work starts from the two-camera model ([Lab note of 4 December](isaac-5cam-arm-test.html#next)). Why each choice was made is on [Who decided what, and why](decisions.html#what-to-try-next).

</section>

<section class="card" id="what-is-left-open">

## What is left open: three records no person has reviewed, and what each record says it did not check

<p class="bs-lead">Sari Abdan reviewed eight records on 5 and 6 December. The code migration, the architecture and the related work wait for a person.</p>

<!-- include: fragments/overview/where-it-stands/records.html -->

<a href="#fig-records">Figure 5</a> lists the records behind the pages. Every record ends with a section that says what was not verified; the figure shows one item of each.

<div class="bs-checks open-points">
<div class="bs-check"><span class="bs-badge bs-wait">Owed</span><h3>The review of three records</h3><p>The code migration, once the code has moved, and the architecture and related work written on 13 December (<a href="docs.open.human-review.md.html#what-to-review">review by a person</a>).</p></div>
<div class="bs-check"><span class="bs-badge bs-off">Not proven</span><h3>The bumped camera</h3><p>Every arm test since 4 November ran with the across-the-table camera moved; its effect is not proven (<a href="task-and-rig-record.html#camera-position-changes">task and rig record</a>).</p></div>
<div class="bs-check"><span class="bs-badge bs-off">Not compared</span><h3>The two Isaac days</h3><p>Isaac 0.5 Expert and Isaac Apple ran on different days; whether the cameras or the light changed in between was not checked (<a href="isaac-5cam-arm-test.html#caveats">Lab note of 4 December</a>).</p></div>
</div>

How the project got here is on [How the project got here](timeline.html); every attempt and its result on [What was tried](what-was-tried.html).

</section>
