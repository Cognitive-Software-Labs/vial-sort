+++
title = "Vial sort: project documentation"
slug = "index"
brand_sub = "the goal · the approach · success · the test bed · the studies · the limits · reading paths"
reader = false
raw = true
page_only = "landing page of the documentation; it states no rule of its own"
components = ["nav", "filelinks"]
page_css = ["build-sheet.css", "home.css", "../site/assets/vs-figures.css", "../site/assets/start-here.css"]
toc = []
+++

<div class="home sh">
<header class="sh-hero">
<p class="sh-label">Vial sort · the idea</p>
<h1>An arm learns to sort vials from recorded demonstrations, but reaches the slots no demonstration ended in far less often</h1>
<p class="sh-lead">An SO-101 arm moves small vials between two racks and a bin on a typed command. Public robot models are fine-tuned on demonstrations a person recorded, then tested on the arm. The best run so far scores 61%, and no run has passed.</p>
<div class="home-cta">
<a href="#approach">How a model is tested ↓</a>
<a class="alt" href="#studies">Skip to the results ↓</a>
</div>
<dl class="sh-stats" aria-label="Where the study stands, read from the data of 7 December 2026">
<div><dt>Runs tested on the arm</dt><dd>23</dd></div>
<div><dt>Scored rollouts</dt><dd>333</dd></div>
<div><dt>Runs that passed</dt><dd>0</dd></div>
<div><dt>Best score</dt><dd>61%</dd></div>
</dl>
<p class="sh-source">Read from the data of 7 December 2026 (<a href="results-record.html#readings-of-2026-12-07">results record, readings of 2026-12-07</a>). For coming back after a break: <a href="where-it-stands.html">Where the project stands</a>, <a href="timeline.html">How the project got here</a> and <a href="glossary.html">What every name means</a>.</p>
</header>

<section class="sh-section" id="goal">
<p class="sh-kicker"><span>01</span>The goal</p>
<h2>Put the vial in the slot the command names, including slots no demonstration ended in</h2>
<p class="sh-lede">A person types one sentence, and the follower arm takes the vial from the named slot and puts it in the named destination. The demonstrations never use slots 2, 4 and 5 as a destination: they test whether a model can reach slots no demonstration used.</p>

<!-- include: fragments/home/slot-map.html -->

<p>A slot lookup table, one fixed release pose per slot number, would place the vial, but Sari Abdan decided on 25 November that it does not count: it is not the generalisation the project asks for (<a href="results-record.html#what-was-decided-about-the-held-out-slots">results record</a>).</p>
<div class="sh-foot">
<a class="sh-more" href="task-and-rig.html">The task and the rig →</a>
<aside class="sh-limit"><b>Limit</b> Slot 4 is held out only as a destination: the demonstrations take vials from it. Slots 2 and 5 are never a source (<a href="task-and-rig-record.html#racks-slots-and-the-bin">task and rig record</a>).</aside>
</div>
</section>

<section class="sh-section" id="approach">
<p class="sh-kicker"><span>02</span>The approach</p>
<h2>Record demonstrations, fine-tune a public model on them, run it on the arm, and score every rollout</h2>
<p class="sh-lede">Three families of public robot models were fine-tuned: π0.5, Isaac 0.5 and FLUX 3 Action. Since November the models learn from one set: 220 demonstrations of 48 moves (<a href="demonstrations-record.html#the-two-training-sets">demonstrations record</a>).</p>

<!-- include: fragments/home/life-of-a-model.html -->

<p>A rollout is one attempt of the arm at one command. It is scored from the operator's notes, or, for the earlier runs, from where the arm let go (<a href="evaluation.html">Evaluation</a>).</p>
<div class="sh-foot">
<a class="sh-more" href="models.html">The models and how they were trained →</a>
<aside class="sh-limit"><b>Limit</b> Not a controlled comparison: the runs differ in training data, length and mode (<a href="evaluation-record.html#what-the-numbers-cannot-say">evaluation record</a>).</aside>
</div>
</section>

<section class="sh-section" id="success">
<p class="sh-kicker"><span>03</span>What counts as success</p>
<h2>A run passes at a score of 70% with 10 rollouts at every one of the 12 rack slots; none has</h2>
<p class="sh-lede">A run's score is the mean, over the 12 rack slots, of the share of rollouts that ended in the asked slot, as agreed with the supervisor on 24 November. The highest is Isaac 0.5 Expert's 61%.</p>

<!-- include: fragments/home/pass-rule.html -->

<p>Every run is disqualified on the count: only one rack slot of one run, Plain Bagel's R6, has 10 rollouts. The figure shows each run's means over the trained and the held-out slots beside its score (<a href="results-record.html#readings-of-2026-12-07">results record</a>).</p>
<div class="sh-foot">
<a class="sh-more" href="evaluation.html">How a run is scored →</a>
<aside class="sh-limit"><b>Limit</b> Not a planned evaluation: these were test runs made during development, uneven in the moves tried, with no fixed number of rollouts per move (<a href="evaluation-record.html#what-the-numbers-cannot-say">evaluation record</a>).</aside>
</div>
</section>

<section class="sh-section" id="test-bed">
<p class="sh-kicker"><span>04</span>The test bed</p>
<h2>In 150 of the 220 demonstrations only the command names the destination</h2>
<p class="sh-lede">In the first 100, each run of five had one destination, so the first models read the destination off the picture. The 150 new ones record one layout three times, to three destinations.</p>

<!-- include: fragments/home/test-bed.html -->

<p>The first 70 of the 100 stayed in the 220; runs 15 to 20 were dropped as too dark. The π0.5 models and Isaac Apple see all five cameras, Isaac 0.5 Expert and Crispy Falafel two (<a href="demonstrations-record.html#why-the-220-were-recorded-the-way-they-were">demonstrations record</a>, <a href="models-record.html#all-models">models record</a>).</p>
<div class="sh-foot">
<a class="sh-more" href="demonstrations.html">The demonstrations →</a>
<aside class="sh-limit"><b>Limit</b> The across-the-table camera was bumped on 4 November; every arm test since ran with it moved, and its effect is not proven (<a href="task-and-rig-record.html#camera-position-changes">task and rig record</a>).</aside>
</div>
</section>

<section class="sh-section" id="studies">
<p class="sh-kicker"><span>05</span>The studies so far</p>
<h2>From 2 of 9 in October to 51 of 84 for Plain Bagel and 20 of 42 for Isaac 0.5 Expert</h2>
<p class="sh-lede">The data holds 333 scored rollouts in 23 runs, 125 of them on moves no demonstration contains (<a href="evaluation-record.html#what-is-scored-and-what-is-left-out">evaluation record</a>). Each model's tests, in date order:</p>

<!-- include: fragments/home/arm-tests.html -->

<p>Isaac Apple, which sees all five cameras, put the vial in the asked slot in 17 of the 42 moves on which Isaac 0.5 Expert had 20. Neither put it in slot 4 or 5 once in 20 moves (<a href="isaac-5cam-arm-test.html#what-it-shows">Lab note of 4 December</a>). The phases and every date are on <a href="timeline.html">How the project got here</a>; every attempt and what came of it on <a href="what-was-tried.html">What was tried</a>.</p>
<div class="sh-foot">
<a class="sh-more" href="results.html">What the results show →</a>
<aside class="sh-limit"><b>Limit</b> Runs tried on different mixes of moves are not directly comparable: one tried more often on held-out slots looks worse (<a href="evaluation-record.html#decisions-behind-the-scoring">evaluation record</a>).</aside>
</div>
</section>

<section class="sh-section" id="limits">
<p class="sh-kicker"><span>06</span>The evidence has limits</p>
<h2>The numbers rest on one operator's notes and on a scorer that cannot see the vial</h2>
<p class="sh-lede">Mango Pudding, Plain Bagel and the two Isaac models are scored from the notes typed at the robot. The 19 other runs are scored from the arm, which knows only where the gripper let go.</p>

<!-- include: fragments/home/evidence.html -->

<p>Of the 56 arm-scored rollouts a person watched, 42 had the vial outside the slot. The biggest run has 84 rollouts and many have one to five, so one more good or bad rollout moves a run a long way (<a href="evaluation-record.html#what-the-numbers-cannot-say">evaluation record</a>).</p>
<div class="sh-foot">
<a class="sh-more" href="evaluation.html#what-the-numbers-cannot-say">What the numbers cannot say →</a>
<aside class="sh-limit"><b>Limit</b> The notes are one person's reading at the robot; only the eye checks compare notes and video (<a href="evaluation-record.html#decisions-behind-the-scoring">evaluation record</a>).</aside>
</div>
</section>

<section class="sh-section" id="paths">
<p class="sh-kicker"><span>07</span>Reading paths</p>
<h2>Six ways through the documentation, by what you came back for</h2>
<div class="sh-paths">
<div class="sh-path"><h3>Remember where things stand</h3><p><a href="where-it-stands.html">Where the project stands</a> first, then <a href="timeline.html">How the project got here</a>, <a href="what-was-tried.html">What was tried</a>, <a href="what-went-wrong.html">What went wrong</a> and <a href="decisions.html">Who decided what, and why</a>; the numbers on <a href="results.html">Results</a>. Look up any name in <a href="glossary.html">What every name means</a>.</p></div>
<div class="sh-path"><h3>Understand the method</h3><p><a href="task-and-rig.html">Task and rig</a>, <a href="demonstrations.html">Demonstrations</a>, <a href="models.html">Models</a>, <a href="training.html">Training</a>, then <a href="evaluation.html">Evaluation</a>.</p></div>
<div class="sh-path"><h3>Relearn the basics</h3><p><a href="learning-basics.html">Learning from demos, the basics</a> first: what a demonstration holds, what a model reads and writes, and why the loss is not the arm test.</p></div>
<div class="sh-path"><h3>Run something again</h3><p><a href="how-to.html">How to</a> run a rollout, write the notes, update the site or train; <a href="command-to-motion.html">From a typed command to arm motion</a> and <a href="the-code.html">The code</a> for what runs where.</p></div>
<div class="sh-path"><h3>See how others did it</h3><p><a href="related-policies.html">Policies that read commands</a>, <a href="related-goals.html">Goals never shown</a> and <a href="related-data.html">More data from few demos</a>: the papers behind the models, and what they found.</p></div>
<div class="sh-path"><h3>Check a number</h3><p>Each page names the record it explains; the record gives the source file of every number. Dated work is in the <a href="lab-notes.html">Lab notes</a>.</p></div>
</div>
</section>

<section class="home-now" aria-label="Documentation topics">
<!-- site-map -->
</section>
</div>
