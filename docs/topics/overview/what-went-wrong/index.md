+++
title = "What went wrong, and how it was found"
brand_sub = "every incident · one case · how it was found · where it stands · what is left open"
description = "Every incident the records describe, from the dark runs of 14 October to the problems found in the code on 13 December: what was seen, how it was found, the cause, the fix and where it stands."
page_only = "gathers the incidents, causes and fixes that the records keep, each linked to its record and its detail figure; it states no incident of its own"
components = ["toc", "nav", "filelinks", "vs-explore"]
page_css = ["build-sheet.css", "../site/assets/structure.css", "../site/assets/vs-figures.css", "../site/assets/overview.css"]
toc = [["Overview", "#overview"], ["Every incident", "#every-incident"], ["One case", "#one-case"], ["How found", "#how-it-was-found"], ["Where it stands", "#where-each-stands"], ["Left open", "#what-is-left-open"]]
+++

# What went wrong, and how it was found

<section class="card" id="overview">

<p class="opening-kind"><span class="opening-label">Overview · what went wrong</span><span class="opening-scope">Gathers from the records; adds no incident</span></p>

## What went wrong, and how it was found <span class="opening-sub">— what was seen, the cause, the fix and where it stands</span>

<p class="bs-lead">Twelve incidents from 7 October to 13 December. The first were in the demonstrations: the first models read the destination off the picture and froze at home. Then the merged data widened the gripper's scale. Most were explained by a probe, the recordings, the logs or the code, not by the arm test itself.</p>

<p class="opening-records">Gathered from the records of <a href="demonstrations-record.html#known-problems">demonstrations</a>, <a href="training-record.html">training</a>, <a href="models-record.html">models</a>, <a href="task-and-rig-record.html#wiring-incidents-recorded-in-the-lab-notes">the task and rig</a>, <a href="evaluation-record.html">evaluation</a>, <a href="website.html#known-defects">the website</a> and <a href="architecture-record.html#known-problems">the architecture</a>. Each cause and fix is taken from its record; each incident names the figure with its detail.</p>

<p class="ov-pages"><span>Overview, page 4 of 6</span> <a href="where-it-stands.html">Where the project stands</a> · <a href="timeline.html">How the project got here</a> · <a href="what-was-tried.html">What was tried, and what came of it</a> · <b>What went wrong, and how it was found</b> · <a href="decisions.html">Who decided what, and why</a> · <a href="glossary.html">What every name means</a></p>

<ol class="opening-plan" start="2" aria-label="Chapters of this page">
<li><a href="#every-incident">Every incident</a></li>
<li><a href="#one-case">One case</a></li>
<li><a href="#how-it-was-found">How found</a></li>
<li><a href="#where-each-stands">Where it stands</a></li>
<li><a href="#what-is-left-open">Left open</a></li>
</ol>

</section>

<section class="card" id="every-incident">

## Most of October's incidents were in the demonstrations; November's were in the training, the rig and the scoring

<p class="bs-lead">The data caused the first problems, the merge and the rig the next ones; tracing the counts and reading the code found the last.</p>

<!-- include: fragments/overview/what-went-wrong/incidents.html -->

<a href="#fig-incidents">Figure 1</a> puts every incident at the day it happened or was found, in the lane of where it went wrong. Its fill says where it stands. The dark runs and the operator in view are in the demonstrations of October ([demonstrations record, known problems](demonstrations-record.html#known-problems)); the merged data's wider gripper scale showed at the grasp on 4 November ([training record](training-record.html#the-mismatch-that-broke-mango-lassi)); the camera was bumped the same day ([task and rig record](task-and-rig-record.html#camera-position-changes)).

</section>

<section class="card" id="one-case">

## Each case runs from what was seen to the fix: the gripper's scale was seen at the grasp, traced to the merge and fixed by pinning the ranges

<p class="bs-lead">Pick an incident to follow it in four steps, each in its record's words.</p>

<!-- include: fragments/overview/what-went-wrong/case.html -->

<a href="#fig-case">Figure 2</a> opens on the merge that widened the gripper's scale: Mango Lassi failed at the grasp in 14 of the 35 moves the operator noted, the Lab note of 4 November traced it to the normalisation statistics of the merged data, and the ranges were pinned for all six joints before the retrains ([training record, the fix and the test](training-record.html#the-fix-and-the-test)). The incidents carry the numbers of <a href="#fig-incidents">Figure 1</a>.

</section>

<section class="card" id="how-it-was-found">

## Offline probes found why the first models failed; the recordings and the logs found the rig's problems; tracing found the scoring's

<p class="bs-lead">The arm showed what went wrong; a probe, the recordings, the logs or the data said why.</p>

<!-- include: fragments/overview/what-went-wrong/how-found.html -->

<a href="#fig-how-found">Figure 3</a> sorts the incidents by how each was found. The two that shaped the 220 were found offline: the freeze probe of 19 October ([models record, Spicy Chicken](models-record.html#spicy-chicken)) and the destination probe of 21 October ([training record](training-record.html#the-destination-probe-of-21-october)). The bumped camera was found five days later, by comparing the first frames of the recordings ([Lab note of 9 November](a16000-arm-test-9nov.html#the-left_top-camera-moved-on-4-nov-and-its-still-off)).

</section>

<section class="card" id="where-each-stands">

## Four are fixed and two were taken out of the training data; four have no fix that held, and the camera's effect is not proven

<p class="bs-lead">The four without a fix that held are in the rig and the code: FLUX's freeze, the USB dropouts that came back on 6 December, the site script and the seven problems found in the code. Since 23 November the notes, not the arm, score a noted run.</p>

<!-- include: fragments/overview/what-went-wrong/where-it-stands.html -->

<a href="#fig-where-it-stands">Figure 4</a> sorts the incidents by where they stand, each group in words its records use. The rig's incidents are drawn by date on <a href="task-and-rig.html#fig-incidents">Task and rig, Figure 4</a>, and the problems of the code one by one on <a href="how-to.html#fig-problems">How to, Figure 10</a>; neither is drawn again here.

</section>

<section class="card" id="what-is-left-open">

## What is left open: the bumped camera's effect, the USB, and the code's problems

<p class="bs-lead">Each of these has a record that owns it, and none is fixed.</p>

<div class="bs-checks open-points">
<div class="bs-check"><span class="bs-badge bs-off">Not proven</span><h3>The bumped camera</h3><p>Every arm test since 4 November ran with the across-the-table camera moved; its effect is not proven (<a href="results-record.html#what-is-not-solved">results record</a>).</p></div>
<div class="bs-check"><span class="bs-badge bs-wait">Came back</span><h3>The USB hub</h3><p>Sari Abdan fixed it and no longer remembers how; the same symptoms came back on 6 December, and the test of 7 December ran without an error in the session logs (<a href="task-and-rig-record.html#wiring-incidents-recorded-in-the-lab-notes">task and rig record</a>).</p></div>
<div class="bs-check"><span class="bs-badge bs-wait">Not fixed</span><h3>The code and the site script</h3><p>Seven problems found in the code and the site script's wrong message, none fixed (<a href="architecture-record.html#known-problems">architecture record</a>, <a href="docs.open.open.md.html">open work</a>).</p></div>
</div>

What was tried to fix each is on [What was tried](what-was-tried.html); where the project stands on [Where the project stands](where-it-stands.html).

</section>
