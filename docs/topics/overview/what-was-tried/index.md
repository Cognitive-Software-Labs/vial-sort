+++
title = "What was tried, and what came of it"
brand_sub = "every attempt · what each changed · head to head · set aside · what this means"
description = "Every attempt the records describe, from FLUX 3 Action in September to five cameras in December: what was tried, what came of it and what it showed, what each changed, the comparisons the records make, and the ideas set aside."
page_only = "gathers the attempts, results and verdicts that the records keep, each linked to its record and its detail figure; it states no result of its own"
components = ["toc", "nav", "filelinks", "vs-explore"]
page_css = ["build-sheet.css", "../site/assets/structure.css", "../site/assets/vs-figures.css", "../site/assets/overview.css"]
toc = [["Overview", "#overview"], ["Every attempt", "#every-attempt"], ["What changed", "#what-each-changed"], ["Head to head", "#head-to-head"], ["Set aside", "#set-aside"], ["What this means", "#what-this-means"]]
+++

# What was tried, and what came of it

<section class="card" id="overview">

<p class="opening-kind"><span class="opening-label">Overview · what was tried</span><span class="opening-scope">Gathers from the records; adds no result</span></p>

## What was tried, and what came of it <span class="opening-sub">— every attempt, its result and what it showed</span>

<p class="bs-lead">Eleven attempts from late September to 7 December. The three that worked changed the demonstrations, set the joint ranges back or started from the public base. Neither Isaac model, the best-scoring, ever put the vial in slot 4 or 5.</p>

<p class="opening-records">Gathered from the records of <a href="models-record.html">models</a>, <a href="training-record.html">training</a>, <a href="demonstrations-record.html">demonstrations</a>, <a href="evaluation-record.html">evaluation</a> and <a href="results-record.html">results</a>, and the <a href="lab-notes.html">Lab notes</a>. Each verdict sums up the record's words quoted on its card; each attempt names the figure with its detail.</p>

<p class="ov-pages"><span>Overview, page 3 of 6</span> <a href="where-it-stands.html">Where the project stands</a> · <a href="timeline.html">How the project got here</a> · <b>What was tried, and what came of it</b> · <a href="what-went-wrong.html">What went wrong, and how it was found</a> · <a href="decisions.html">Who decided what, and why</a> · <a href="glossary.html">What every name means</a></p>

<ol class="opening-plan" start="2" aria-label="Chapters of this page">
<li><a href="#every-attempt">Every attempt</a></li>
<li><a href="#what-each-changed">What changed</a></li>
<li><a href="#head-to-head">Head to head</a></li>
<li><a href="#set-aside">Set aside</a></li>
<li><a href="#what-this-means">What this means</a></li>
</ol>

</section>

<section class="card" id="every-attempt">

## Three attempts worked, four partly and four did not; what worked changed the data, its scaling or the starting weights

<p class="bs-lead">The first models froze, then read the destination off the picture, then lost the grasp; each was fixed in turn. The Isaac models have the best score and still never reach slots 4 and 5.</p>

<!-- include: fragments/overview/what-was-tried/attempts.html -->

<a href="#fig-attempts">Figure 1</a> lists every attempt with its result and the record's verdict. Group it by month to follow the order: the October attempts on the first 100 demonstrations, the November ones on the 220, then the two Isaac models. Group it by outcome to see that the three that worked are the 150 new demonstrations, the joint ranges set back and training from the public base ([training record, why the first models read the destination off the picture](training-record.html#why-the-first-models-read-the-destination-off-the-picture); [the fix and the test](training-record.html#the-fix-and-the-test); [results record](results-record.html#readings-of-2026-12-13-for-the-documentations-figures)). Each attempt's card names the figure on the Models, Training, Results or Evaluation page that has its detail.

<div class="scroll" role="region" aria-label="Every attempt, with its date, verdict and detail" tabindex="0" data-reader-horizontal>

| # | Attempt | When | Verdict | Detail |
|---|---|---|---|---|
| 1 | FLUX 3 Action, LoRA, two cameras | late September to 19 October | partly | <a href="models.html#fig-flux">Models, Figure 11</a> |
| 2 | π0.5, full fine-tune on the 100 as recorded | 15 to 19 October | did not | <a href="models.html#fig-october">Models, Figure 5</a> |
| 3 | Operator-free starts, idle frames cut | 19 October | partly | <a href="training.html#fig-data-steps">Training, Figure 13</a> |
| 4 | One sentence per move, not 100 wordings | 19 to 21 October | partly | <a href="training.html#fig-gate">Training, Figure 3</a> |
| 5 | RTC instead of sync on the arm | 19 and 21 October | did not | <a href="evaluation.html#fig-modes">Evaluation, Figure 9</a> |
| 6 | One layout, three destinations: the 220 | 28 October and 3 November | worked | <a href="training.html#fig-sittings">Training, Figure 2</a> |
| 7 | Continue Mango Rice on the 220 | 4 November | did not | <a href="training.html#fig-commands">Training, Figure 5</a> |
| 8 | Set the joint ranges back | 4 November | worked | <a href="training.html#fig-grasp">Training, Figure 6</a> |
| 9 | From the public base, not from Mango Rice | 6 to 9 November | worked | <a href="results.html#fig-paired">Results, Figure 4</a> |
| 10 | Isaac 0.5, only its action expert trained | 24 to 27 November | partly | <a href="models.html#fig-isaac">Models, Figure 9</a> |
| 11 | Five cameras instead of two | 27 November to 7 December | did not | <a href="isaac-5cam-arm-test.html#what-it-shows">Lab note of 4 December</a> |

</div>

</section>

<section class="card" id="what-each-changed">

## New demonstrations fixed the freeze and the destination; with two cameras or five, the Isaac models never reached slots 4 and 5

<p class="bs-lead">Read along one change to see what changing it did: new demonstrations fixed the freeze and the destination, the starting weights decided whether the scale broke, and more cameras did not help.</p>

<!-- include: fragments/overview/what-was-tried/what-changed.html -->

<a href="#fig-what-changed">Figure 2</a> sets each attempt against what it changed. Most attempts changed one thing, but not all: continuing Mango Rice on the 220 changed both the starting weights and the demonstrations, and the first Isaac model changed the family, what trains and the cameras at once, so its result cannot be put on any one of them. The runs differ in more than the grid marks, in training data, length and mode ([evaluation record, what the numbers cannot say](evaluation-record.html#what-the-numbers-cannot-say)).

</section>

<section class="card" id="head-to-head">

## Five comparisons on the same moves or frames: the base beat Mango Rice, five cameras did not help, both ranges had to be set back

<p class="bs-lead">Where two models ran the same moves, the records compare them directly. Each has its own measure, and their numbers are not comparable with each other.</p>

<!-- include: fragments/overview/what-was-tried/head-to-head.html -->

<a href="#fig-head-to-head">Figure 3</a> collects the direct comparisons. The cleanest is Plain Bagel against Mango Pudding on the same 31 moves, 21 against 11 of 33 rollouts in the asked slot ([results record](results-record.html#readings-of-2026-12-13-for-the-documentations-figures)). The Isaac pair ran the same 42 moves on different days, 20 against 17 ([Lab note of 4 December](isaac-5cam-arm-test.html#what-it-shows)). The probe's shares are of training frames, not rollouts ([training record, the destination probe of 21 October](training-record.html#the-destination-probe-of-21-october)). Sync against RTC rests on 10 rollouts of one model.

</section>

<section class="card" id="set-aside">

## A lookup table was ruled out, an offline check dropped, two models only planned or considered, and paraphrased demonstrations are decided but not recorded

<p class="bs-lead">Some ideas were set aside on purpose; the records keep each with its reason and, where recorded, its known weakness.</p>

<!-- include: fragments/overview/what-was-tried/set-aside.html -->

<a href="#fig-set-aside">Figure 4</a> lists the ideas that were not tried on this rig, or not yet. The lookup table would place the vial but is not the generalisation the project asks for ([results record](results-record.html#what-was-decided-about-the-held-out-slots)); the offline check over all 12 slots gave way to the five-camera run ([training record](training-record.html#decisions-about-the-five-camera-run)). Every choice about what to try next, with the owner's words, is on [Who decided what, and why](decisions.html#what-to-try-next).

</section>

<section class="card" id="what-this-means">

## What this means: the data fixed what the training could not, and the held-out slots are still not solved

<p class="bs-lead">Two of the three attempts that worked changed the data or its scaling. Both Isaac models never reached slot 4 or 5, and Plain Bagel's share in the asked slot over the held-out slots is 24%.</p>

<div class="bs-checks open-points">
<div class="bs-check"><span class="bs-badge bs-ok">Worked</span><h3>Change the data</h3><p>One layout recorded to three destinations made the destination follow the command; operator-free starts ended the freeze; the ranges set back gave the grasp back (<a href="#fig-attempts">Figure 1</a>).</p></div>
<div class="bs-check"><span class="bs-badge bs-wait">Partly</span><h3>Isaac's action expert</h3><p>The best score, 61%, and slot 2 in 9 of 10, but slots 4 and 5 in none of 20 (<a href="models-record.html#isaac-05-expert">models record</a>).</p></div>
<div class="bs-check"><span class="bs-badge bs-off">Not tried</span><h3>Paraphrased demonstrations</h3><p>Decided on 4 December; the next demonstrations are not recorded yet (<a href="docs.open.open.md.html">open work</a>).</p></div>
</div>

How each problem was found is on [What went wrong](what-went-wrong.html); when each attempt ran is on [How the project got here](timeline.html).

</section>
