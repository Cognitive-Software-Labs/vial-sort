+++
title = "Who decided what, and why"
brand_sub = "over time · scoring · data · models · next · site and code · names · where the detail is"
description = "The decisions the records keep, from 3 November to 12 December 2026: each with its date, the words it was made in, its known weakness and the record section that keeps it."
page_only = "gathers the decisions that the records keep, each linked to its record section; it states no decision of its own"
components = ["toc", "nav", "filelinks", "vs-explore"]
page_css = ["build-sheet.css", "../site/assets/structure.css", "../site/assets/vs-figures.css", "../site/assets/overview.css"]
toc = [["Overview", "#overview"], ["Over time", "#over-time"], ["Scoring", "#scoring-and-evaluation"], ["Data", "#data-and-recording"], ["Models", "#models-and-training"], ["Next", "#what-to-try-next"], ["Site and code", "#website-documentation-and-code"], ["Names", "#names"], ["The detail", "#where-the-detail-is"]]
+++

# Who decided what, and why

<section class="card" id="overview">

<p class="opening-kind"><span class="opening-label">Overview · who decided what</span><span class="opening-scope">Gathers from the records; adds no decision</span></p>

## Who decided what, and why <span class="opening-sub">— what was decided, when, in whose words, and at what cost</span>

<p class="bs-lead">41 decisions from 3 November to 13 December 2026, grouped by subject. Each card gives the date, the decision, the words it was made in, its known weakness and the record section that keeps it.</p>

<p class="opening-records">Gathered from the records of <a href="evaluation-record.html">evaluation</a>, <a href="demonstrations-record.html">demonstrations</a>, <a href="models-record.html">models</a>, <a href="training-record.html">training</a>, <a href="results-record.html">results</a> and <a href="website.html">the website</a>, the <a href="lab-notes.html">Lab notes</a>, the <a href="docs.development.conventions.md.html">development conventions</a>, the <a href="docs.project_context.md.html">project context</a>, the <a href="docs.topics.code-migration.code-migration.md.html">code migration plan</a> and the <a href="docs.worklog.md.html">worklog</a>. Where a record keeps no words or no weakness, the card says “not recorded”.</p>

<p class="ov-pages"><span>Overview, page 5 of 6</span> <a href="where-it-stands.html">Where the project stands</a> · <a href="timeline.html">How the project got here</a> · <a href="what-was-tried.html">What was tried, and what came of it</a> · <a href="what-went-wrong.html">What went wrong, and how it was found</a> · <b>Who decided what, and why</b> · <a href="glossary.html">What every name means</a></p>

<ol class="opening-plan" start="2" aria-label="Chapters of this page">
<li><a href="#over-time">Over time</a></li>
<li><a href="#scoring-and-evaluation">Scoring</a></li>
<li><a href="#data-and-recording">Data</a></li>
<li><a href="#models-and-training">Models</a></li>
<li><a href="#what-to-try-next">Next</a></li>
<li><a href="#website-documentation-and-code">Site and code</a></li>
<li><a href="#names">Names</a></li>
<li><a href="#where-the-detail-is">The detail</a></li>
</ol>

</section>

<section class="card" id="over-time">

## Most decisions came in two bursts: while the scoring was built in late November, and in the first week of December

<p class="bs-lead">24 November alone holds 8: the scoring, the pipeline to the site and Plain Bagel's second round. The first week of December holds the names, the hero video, the code move and the five-camera test.</p>

<!-- include: fragments/overview/decisions/decisions-over-time.html -->

<a href="#fig-decisions-over-time">Figure 1</a> places every card of this page on one axis. Click a circle to list the decisions of that day. The one decision before the scoring, on 3 November, chose how Plain Bagel was trained. Each chapter below opens with its own subject on the same axis, a dot per decision, where the words and the known weakness can be hidden or shown.

</section>

<section class="card" id="scoring-and-evaluation">

## The notes are the score, n counts every rollout, and a missed drop fails

<p class="bs-lead">How a rollout is scored was settled on 23 and 24 November, while the scoring was built, and applied to the gate and to retried moves in December.</p>

<!-- include: fragments/overview/decisions/decided-scoring.html -->

<a href="#fig-decided-scoring">Figure 2</a> puts this chapter's 9 decisions on one axis: 7 on 23 and 24 November, while the scoring was built, then the gate restated on 4 December and the failed first tries counted on 6 December. Click a dot to read it; <i>Their words</i> and <i>Weakness</i> show or hide the decisions whose record keeps them.

<div class="dc-list">
<article class="dc-card">
<p class="dc-when"><time datetime="2026-11-23">23 Nov 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>The operator's notes are the score of a noted run</h3>
<p>Not the scorer that reads the arm.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “My notes (Recommended)”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> The score rests on what one operator typed at the robot; only the eye checks compare notes and video.</p>
<p class="dc-src"><a href="evaluation-record.html#decisions-behind-the-scoring">Evaluation record, decisions behind the scoring</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-11-24">24 Nov 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>n is the total</h3>
<p>A run's count includes every scored rollout, moves the model never trained on included. A share over part of the rollouts says which part in a note.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “just n is always the total”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> A run tried more often on held-out slots looks worse than one tried mostly on trained moves, so runs with different mixes of moves are not directly comparable.</p>
<p class="dc-src"><a href="evaluation-record.html#decisions-behind-the-scoring">Evaluation record, decisions behind the scoring</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-11-24">24 Nov 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>Three outcome stages, each shown with a labelled clip</h3>
<p>Never picked it up; picked up, not in the asked slot; in the asked slot.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “Yes, 3 outcomes”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> “Picked up, not in the asked slot” holds both a drop at the asked slot and a vial put in another slot; only the notes tell them apart.</p>
<p class="dc-src"><a href="evaluation-record.html#decisions-behind-the-scoring">Evaluation record, decisions behind the scoring</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-11-24">24 Nov 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>A missed drop is a failure</h3>
<p>A vial dropped in front of or behind the asked slot fails, like one put in another slot. The code calls it “the operator's rule, 24 Nov”.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “… i dont care about these drop in front of it in general, those are missed drops, failures!!!!!!”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> <span class="dc-none">not recorded</span></p>
<p class="dc-src"><a href="evaluation-record.html#the-outcome-kinds-and-how-they-map-to-the-stages">Evaluation record, the outcome kinds</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-11-24">24 Nov 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>Notes #72 and #75 of Plain Bagel count as wrong slot</h3>
<p>Both are scored as a vial put in another slot.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “Count as wrong slot (Recommended)”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> None was recorded when it was decided.</p>
<p class="dc-src"><a href="evaluation-record.html#decisions-behind-the-scoring">Evaluation record, decisions behind the scoring</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-11-24">24 Nov 2026</time><span>agreed with the supervisor</span></p>
<div class="dc-body">
<h3>The score: the mean of the 12 rack-slot shares; a pass needs 70% and 10 rollouts at every slot</h3>
<p>Defined once in src/lib/score.ts, “as agreed with the supervisor on 24 Nov 2026”. The agreement is in Sari Abdan's chat that evening, where they relayed the supervisor's messages.</p>
<p class="dc-words"><span class="dc-k">In their words</span> <span class="dc-none">not recorded</span></p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> <span class="dc-none">not recorded</span></p>
<p class="dc-src"><a href="evaluation-record.html#the-score-of-a-run">Evaluation record, the score of a run</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-11-24">24 Nov 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>Every recorded session goes to Hugging Face, public, and the website links it</h3>
<p>Each session is stored as a LeRobot dataset with the cameras the model saw, one episode per rollout.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “i wam=nted em to be at hugging face!!!!!”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> The dataset cards of the Isaac sessions name no model.</p>
<p class="dc-src"><a href="evaluation-record.html#how-a-rollout-is-run">Evaluation record, how a rollout is run</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-12-04">4 Dec 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>The 12-move gate follows the rule of 24 Nov too</h3>
<p>A missed drop fails the gate as well. Restated, no model passed it: Plain Bagel placed 7 of 12 against the 9 needed.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “restate them cuz fall means failed!”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> <span class="dc-none">not recorded</span></p>
<p class="dc-src"><a href="evaluation-record.html#the-12-move-gate">Evaluation record, the 12-move gate</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-12-06">6 Dec 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>A failed first try counts, as a failure</h3>
<p>Both tries of a retried move count. A recovery within one rollout stays one rollout.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “both tries should count, once as success and once as failure”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> <span class="dc-none">not recorded</span></p>
<p class="dc-src"><a href="evaluation-record.html#resets-restarts-and-retries">Evaluation record, resets, restarts and retries</a></p>
</div>
</article>
</div>

</section>

<section class="card" id="data-and-recording">

## The next demonstrations get a different wording each; most session files stay on the workstation

<p class="bs-lead">Four decisions about what is recorded and where it is kept.</p>

<!-- include: fragments/overview/decisions/decided-data.html -->

<a href="#fig-decided-data">Figure 3</a> puts this chapter's 4 decisions on one axis, all in December. Click a dot to read it, or hide the ones whose record keeps no words or no known weakness.

<div class="dc-list">
<article class="dc-card">
<p class="dc-when"><time datetime="2026-12-04">4 Dec 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>The next demonstrations are paraphrased: a different wording for each</h3>
<p>Instead of one sentence per move, as the 100 were written. One consequence: a validation split would have to be made per move.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “for later i want the episodes to be paraphrased!!!”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> <span class="dc-none">not recorded</span></p>
<p class="dc-src"><a href="demonstrations-record.html#how-the-commands-are-worded">Demonstrations record, how the commands are worded</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-12-04">4 Dec 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>The Lab notes' files that exist only on the workstation stay there</h3>
<p>Session logs, scoring, operator notes, job logs and code. Each note's list says where they are and how to check they are the same files.</p>
<p class="dc-words"><span class="dc-k">In their words</span> <span class="dc-none">not recorded</span></p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> <span class="dc-none">not recorded</span></p>
<p class="dc-src"><a href="lab-notes.html#what-these-records-lack">Lab notes, what these records lack</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-12-09">9 Dec 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>The session logs of the five-camera test are kept in its Lab note</h3>
<p>A copy of the 27 files of the three sessions.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “how long for a and b if we wanna put the logs?”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> The copies do not match the hashes of the originals; compare them line by line instead.</p>
<p class="dc-src"><a href="isaac-5cam-arm-test.html#the-session-logs-in-this-folder">Lab note of 4 Dec, the session logs</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-12-13">13 Dec 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>Three rollout recordings of 7 October, as the record had it</h3>
<p>The record names three; the data files list four each, five names in all.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “i really dunno, u can choose less in this case i guess”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> No source says three; nothing depends on the count.</p>
<p class="dc-src"><a href="task-and-rig-record.html#not-verified">Task and rig record, not verified</a></p>
</div>
</article>
</div>

</section>

<section class="card" id="models-and-training">

## Plain Bagel came from the public base; Isaac Apple got five cameras instead of an offline check

<p class="bs-lead">What to train, on what, and what to keep of it.</p>

<!-- include: fragments/overview/decisions/decided-models.html -->

<a href="#fig-decided-models">Figure 4</a> puts this chapter's 5 decisions on one axis, from the first decision of the page, on 3 November, to the five-camera test agreed on 4 December. Click a dot to read it.

<div class="dc-list">
<article class="dc-card">
<p class="dc-when"><time datetime="2026-11-03">3 Nov 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>Train π0.5 from the public base on the trimmed demonstrations</h3>
<p>The run that became Plain Bagel: “A”, trained from lerobot/pi05_base on the 220, as the 4 Nov Lab note proposed.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “btw for teh training didnt we say that we will do it on pi05 on the real base w trimmed episodes, or?”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> <span class="dc-none">not recorded</span></p>
<p class="dc-src"><a href="models-record.html#plain-bagel">Models record, Plain Bagel</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-11-24">24 Nov 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>Plain Bagel's second round: chosen moves, none inside one rack, both days one model</h3>
<p>50 to 60 chosen moves rather than random ones, and no moves inside one rack for now.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “intelligent choosing” · “Skip same-rack for now” · “treat the plain bagel runs as combined”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> Chosen moves are not a random sample of the task, moves inside one rack were not tried, and the two days were not checked for differences in conditions.</p>
<p class="dc-src"><a href="models-record.html#plain-bagel">Models record, Plain Bagel</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-11-27">27 Nov 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>Train Isaac 0.5 on all five cameras for about 30 hours</h3>
<p>Instead of the planned offline check over all 12 slots, which was dropped.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “forget bout this”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> No offline screen for the held-out slots exists.</p>
<p class="dc-src"><a href="training-record.html#decisions-about-the-five-camera-run">Training record, the five-camera run</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-11-27">27 Nov 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>Keep only two checkpoints of that run, 13,000 and 26,000 steps</h3>
<p>To save storage.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “cuz of the storage”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> With two checkpoints the run cannot show how its behaviour changed along the way.</p>
<p class="dc-src"><a href="training-record.html#decisions-about-the-five-camera-run">Training record, the five-camera run</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-12-04">4 Dec 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>Test the five-camera fine-tune at 26,000 steps on the same 42 moves</h3>
<p>The moves of the two-camera test, in the same order and blocks, scored from the operator's notes.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “yes 5 cam 26000, go ahead”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> <span class="dc-none">not recorded</span></p>
<p class="dc-src"><a href="isaac-5cam-arm-test.html#the-plan">Lab note of 4 Dec, the plan</a></p>
</div>
</article>
</div>

</section>

<section class="card" id="what-to-try-next">

## A lookup table does not count: the aim is the held-out slots, without hardcoding the target

<p class="bs-lead">What to try next was decided from 25 to 27 November, after Plain Bagel's second round, and again after the five-camera test.</p>

<!-- include: fragments/overview/decisions/decided-next.html -->

<a href="#fig-decided-next">Figure 5</a> puts this chapter's 4 decisions on one axis: three on 25 and 27 November, and the reading of the five-camera test on 7 December. Click a dot to read it.

<div class="dc-list">
<article class="dc-card">
<p class="dc-when"><time datetime="2026-11-25">25 Nov 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>A slot lookup table does not count</h3>
<p>Mapping each slot number to a fixed release pose would place the vial, but it is not the generalisation the project asks for.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “i dont think that this is generalization”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> It rules out the quickest route to a higher score.</p>
<p class="dc-src"><a href="results-record.html#what-was-decided-about-the-held-out-slots">Results record, the held-out slots</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-11-25">25 Nov 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>The aim is the held-out slots</h3>
<p>A new model is worth a full test when it beats Plain Bagel there: 24% in the asked slot over the held-out slots.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “better than the 24 percent”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> One model's share over a few dozen rollouts is the bar.</p>
<p class="dc-src"><a href="results-record.html#what-was-decided-about-the-held-out-slots">Results record, the held-out slots</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-11-27">27 Nov 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>Target-first is dropped</h3>
<p>Turning the slot number into a target position before the model acts was proposed and set aside.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “isnt that hardcoding?”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> It was the approach the working report ranked first for the held-out slots, and it was not tried.</p>
<p class="dc-src"><a href="results-record.html#what-was-decided-about-the-held-out-slots">Results record, the held-out slots</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-12-07">7 Dec 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>Further Isaac work starts from the two-camera model</h3>
<p>Sari Abdan approved this reading of the five-camera test, with the plan to put the test on the site.</p>
<p class="dc-words"><span class="dc-k">In their words</span> <span class="dc-none">not recorded</span></p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> 42 moves, of which three differ.</p>
<p class="dc-src"><a href="isaac-5cam-arm-test.html#what-it-shows">Lab note of 4 Dec, what it shows</a></p>
</div>
</article>
</div>

</section>

<section class="card" id="website-documentation-and-code">

## The code moved here, Sari Abdan reviewed the records, and the documentation became the owner's memory

<p class="bs-lead">The website, the records and the code, from the pipeline of 24 November to the rebuild of 12 and 13 December.</p>

<!-- include: fragments/overview/decisions/decided-site.html -->

<a href="#fig-decided-site">Figure 6</a> puts this chapter's 15 decisions on one axis, in two lanes: 3 by the project owner on 28 November, the rest by Sari Abdan. Click a dot to read it; hide the ones without words to see what was said.

<div class="dc-list">
<article class="dc-card">
<p class="dc-when"><time datetime="2026-11-24">24 Nov 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>A pipeline from the operator's notes to the site</h3>
<p>The notes become yaml, the yaml and the logs become the site's data, and the pages render it.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “how about we do a pipeline”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> It runs only on the workstation, where the recordings are, and stops on notes for a model the site does not have yet.</p>
<p class="dc-src"><a href="website.html#where-the-numbers-come-from">Website record, where the numbers come from</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-11-28">28 Nov 2026</time><span>the project owner</span></p>
<div class="dc-body">
<h3>The hero video of the website is replaced</h3>
<p>It was too low in resolution.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “the res of the hero video si terrible and need to be replaced”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> <span class="dc-none">not recorded</span></p>
<p class="dc-src"><a href="website.html#hero-video">Website record, hero video</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-11-28">28 Nov 2026</time><span>the project owner</span></p>
<div class="dc-body">
<h3>The project's code moves into this repository and is documented here</h3>
<p>The plan breaks it into steps: 1 and 2 done on 4 December, 3 on 5 December, 4 and 5 under way.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “all the code from the repo needs to be moved and dcoumented here (big task break it down a bit)”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> <span class="dc-none">not recorded</span></p>
<p class="dc-src"><a href="docs.topics.code-migration.code-migration.md.html#scope">Code migration plan, scope</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-11-28">28 Nov 2026</time><span>the project owner</span></p>
<div class="dc-body">
<h3>Sari Abdan reviews the records</h3>
<p>The records were written by AI agents and checked only by the build and lint; Sari Abdan reviewed eight of the nine on 5 and 6 December.</p>
<p class="dc-words"><span class="dc-k">In their words</span> <span class="dc-none">not recorded</span></p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> <span class="dc-none">not recorded</span></p>
<p class="dc-src"><a href="docs.open.human-review.md.html">Review by a person</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-12-04">4 Dec 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>The new hero comes from the rig's own camera at full resolution</h3>
<p>Filmed during three uncounted rollouts of Isaac 0.5 Expert, which leaves that camera free.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “do it as the rig's own camera at full resolution, see the best and use it”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> <span class="dc-none">not recorded</span></p>
<p class="dc-src"><a href="website.html#hero-video">Website record, hero video</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-12-05">5 Dec 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>The code goes into lab/, reorganised by what it does, and runs from there</h3>
<p>The website stays at the root of the repository.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “i want teh files to be in a dir in which it would make sense and the whole thing wont be like a spaghetti”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> <span class="dc-none">not recorded</span></p>
<p class="dc-src"><a href="docs.topics.code-migration.code-migration.md.html#step-3-decisions-for-the-person">Code migration plan, step 3</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-12-06">6 Dec 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>A README for the whole repository, with an index and photos</h3>
<p>It opens with a rollout and shows the task, the rig, a demonstration and how a model is made.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “a readme file for the whole repo with an index and photos so that we make it looking good”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> <span class="dc-none">not recorded</span></p>
<p class="dc-src"><a href="docs.worklog.md.html#2026-12-06-a-readme-for-the-whole-repository-with-pictures">Worklog, 6 December</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-12-07">7 Dec 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>The website's home page keeps leading with Isaac 0.5 Expert</h3>
<p>“The best-scoring model so far”, approved when the newer Isaac Apple scored lower, 48% against 61%. The site's build stops when a run of 20 rollouts or more scores higher.</p>
<p class="dc-words"><span class="dc-k">In their words</span> <span class="dc-none">not recorded</span></p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> <span class="dc-none">not recorded</span></p>
<p class="dc-src"><a href="website.html#page-conventions">Website record, page conventions</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-12-12">12 Dec 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>The documentation is first of all Sari Abdan's own memory of the project</h3>
<p>It follows a sibling project's site built with the same kit, with about 1.6 figures a chapter.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “this /docs is gonna be for me to get back to it later to remember so that i wont forget and that i would understand it fast”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> The site is public, so what helps the owner remember stays within the privacy rules.</p>
<p class="dc-src"><a href="docs.project_context.md.html#project-choices">Project context, project choices</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-12-12">12 Dec 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>The documentation kit stays at 6.0.0 for now</h3>
<p>A move to 6.6.0 was proposed and set aside: the rebuild plan Sari Abdan approved says “No kit upgrade”, in the assistant's words; Sari Abdan confirmed the older version on 13 December.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “the kit version (old) is right cuz it was for me”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> 6.1.0 and later add the full-screen zoom view on every drawing and the rules for result figures, which this site then lacks.</p>
<p class="dc-src"><a href="docs.project_context.md.html#project-choices">Project context, project choices</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-12-12">12 Dec 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>The website stays as it is; the documentation site is rebuilt instead</h3>
<p>The website is left unchanged.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “more than perfect”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> <span class="dc-none">not recorded</span></p>
<p class="dc-src"><a href="website.html#page-conventions">Website record, page conventions</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-12-13">13 Dec 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>One colour per meaning in the documentation's figures</h3>
<p>Blue π0.5, with Mango Pudding a darker blue, violet Isaac 0.5, orange FLUX 3 Action, as on the website. Trained and held-out slots differ by fill, never by hue. Proposed by the assistant on 12 December with the rebuild of the documentation.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “approve the colours”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> Blue and violet are close for a reader with a colour deficiency, so every π0.5 and Isaac mark is named in text as well.</p>
<p class="dc-src"><a href="docs.development.conventions.md.html#colours-in-the-documentations-figures">Development conventions, colours</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-12-13">13 Dec 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>The Related work group is gold in the menu</h3>
<p>The sidebar colour of the new Related work group, #e6cf5c in the site's settings.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “gold is ok”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> <span class="dc-none">not recorded</span></p>
<p class="dc-src"><a href="docs.development.conventions.md.html#colours-in-the-documentations-figures">Development conventions, colours</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-12-13">13 Dec 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>Agents check the pages by numbers; Sari Abdan reviews them by eye</h3>
<p>Agents check console errors, widths, overlaps and every control by numbers, without screenshots; saving time never means fewer changeable figures.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “what if i saw the section u changed and told u what is happening so that we wont use the vlm. and u would use me!”</p>
<p class="dc-words"><span class="dc-k">In their words</span> “even for teh first point it can be only for the laptop”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> What agents check by numbers is only what a script can measure.</p>
<p class="dc-src"><a href="docs.project_context.md.html#the-documentation-site">Project context, the documentation site</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-12-13">13 Dec 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>Task and rig keeps the command for any move and drops the single example</h3>
<p>Two figures opened on the same move, R3 → L6; the one that shows any move stays.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “keep the more important”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> <span class="dc-none">not recorded</span></p>
<p class="dc-src"><a href="task-and-rig-record.html#readings-of-2026-12-13-for-the-documentations-figures">Task and rig record, readings of 2026-12-13</a></p>
</div>
</article>
</div>

</section>

<section class="card" id="names">

## Four names were settled: a camera, a vial colour, “held out” and Isaac Apple

<p class="bs-lead">The names the records and pages use; the development conventions keep the full list of terms.</p>

<!-- include: fragments/overview/decisions/decided-names.html -->

<a href="#fig-decided-names">Figure 7</a> puts this chapter's 4 decisions on one axis, from 3 to 7 December. Click a dot to read it.

<div class="dc-list">
<article class="dc-card">
<p class="dc-when"><time datetime="2026-12-03">3 Dec 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>The camera left_bottom is “Near table level”</h3>
<p>It was “Near eye level” until then.</p>
<p class="dc-words"><span class="dc-k">In their words</span> <span class="dc-none">not recorded</span></p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> <span class="dc-none">not recorded</span></p>
<p class="dc-src"><a href="docs.development.conventions.md.html#terms">Development conventions, terms</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-12-03">3 Dec 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>The third vial colour is green</h3>
<p>Before, the pages said “dark green”, “lime” or “green”; the internal names were renamed too.</p>
<p class="dc-words"><span class="dc-k">In their words</span> <span class="dc-none">not recorded</span></p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> <span class="dc-none">not recorded</span></p>
<p class="dc-src"><a href="task-and-rig-record.html#the-vials">Task and rig record, the vials</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-12-04">4 Dec 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>“Held out” means only the slots</h3>
<p>Slots 2 and 5 are never a source, 2, 4 and 5 never a destination. The 8 demonstrations kept out of Isaac 0.5 Expert's training are “set aside for the offline check”.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “held our is the slots only (recommentded)”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> The new name is long, and worklog entries written before the decision keep the old wording.</p>
<p class="dc-src"><a href="docs.development.conventions.md.html#held-out-decided-2026-12-04">Development conventions, “held out”</a></p>
</div>
</article>
<article class="dc-card">
<p class="dc-when"><time datetime="2026-12-07">7 Dec 2026</time><span>Sari Abdan</span></p>
<div class="dc-body">
<h3>The five-camera fine-tune is named Isaac Apple</h3>
<p>The two-camera model keeps the name Isaac 0.5 Expert.</p>
<p class="dc-words"><span class="dc-k">In their words</span> “how about isaac apple :)”</p>
<p class="dc-weak"><span class="dc-k">Known weakness</span> The two names do not show that the two models share a recipe.</p>
<p class="dc-src"><a href="models-record.html#isaac-apple">Models record, Isaac Apple</a></p>
</div>
</article>
</div>

</section>


<section class="card" id="where-the-detail-is">

## Where the detail is: each card's record keeps the context, and some decisions are not on this page

<p class="bs-lead">A card is the short form. The record section it links gives the context, the evidence and what changed because of the decision.</p>

<!-- include: fragments/overview/decisions/decided-gaps.html -->

<a href="#fig-decided-gaps">Figure 8</a> shows where the records keep no words and no known weakness, subject by subject; pick a subject to list those decisions.

<div class="bs-checks open-points">
<div class="bs-check"><span class="bs-badge bs-off">Not recorded</span><h3>Words and weaknesses</h3><p>For 7 of the 41 decisions the records keep no words of the person who made them, and for 20 no known weakness. The cards say so rather than fill the gap.</p></div>
<div class="bs-check"><span class="bs-badge bs-off">Not on this page</span><h3>What stays private</h3><p>Decisions about what is kept private, and process instructions to the agents, are left out. Each record still keeps them.</p></div>
<div class="bs-check"><span class="bs-badge bs-ok">Where to look</span><h3>Decisions by subject</h3><p>The scoring decisions are together in <a href="evaluation-record.html#decisions-behind-the-scoring">the evaluation record</a>, what to try next in <a href="results-record.html#what-was-decided-about-the-held-out-slots">the results record</a>, and the choices about the documentation in <a href="docs.project_context.md.html#project-choices">the project context</a>.</p></div>
</div>

When each decision was made beside the training runs and arm tests is on <a href="timeline.html">How the project got here</a>; what each decision led to on <a href="what-was-tried.html">What was tried</a>; the names the cards use on <a href="glossary.html">What every name means</a>.

</section>
