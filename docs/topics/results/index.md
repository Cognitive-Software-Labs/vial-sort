+++
title = "Results"
brand_sub = "no run passed · 100 against 220 · far slots · disagreements · where the numbers live · open problems"
description = "What came out of the arm tests: no run has passed the gate yet, the newer demonstrations made the destination follow the command, and where the per-run numbers live."
components = ["toc", "nav", "filelinks", "vs-explore"]
page_css = ["build-sheet.css", "../site/assets/figure-columns.css", "../site/assets/structure.css", "../site/assets/vs-figures.css"]
toc = [["Overview", "#overview"], ["No run passed", "#readings-at-commit-8065309"], ["100 against 220", "#the-100-against-the-220"], ["On the robot", "#what-each-model-did-on-the-robot-as-written"], ["Disagreements", "#where-sources-disagree"], ["Where the numbers live", "#where-the-results-live"], ["Not solved", "#what-is-not-solved"]]
+++

# Results

<section class="card" id="overview">

<p class="opening-kind"><span class="opening-label">The study · results</span><span class="opening-scope">Explains its record; adds no rule or result</span></p>

## Results <span class="opening-sub">— what the arm tests showed</span>

<p class="bs-lead">On 7 December none of the 23 runs had passed, since a pass needs 10 rollouts at each of the 12 rack slots; on the 220 demonstrations the destination follows the command, but far and held-out slots pull toward the middle.</p>

<p class="opening-records">Explains the <a href="results-record.html">Results record</a>; adds nothing to it.</p>

<ol class="opening-plan" start="2" aria-label="Chapters of this page">
<li><a href="#readings-at-commit-8065309">No run passed</a></li>
<li><a href="#the-100-against-the-220">100 against 220</a></li>
<li><a href="#what-each-model-did-on-the-robot-as-written">On the robot</a></li>
<li><a href="#where-sources-disagree">Disagreements</a></li>
<li><a href="#where-the-results-live">Where the numbers live</a></li>
<li><a href="#what-is-not-solved">Not solved</a></li>
</ol>

</section>

<section class="card" id="readings-at-commit-8065309">
<span id="scope"></span><span id="readings-of-2026-12-07"></span>

## No run has passed yet: no run has 10 rollouts at more than one of the 12 rack slots

<p class="bs-lead">On 7 December the data held 23 runs and 333 scored rollouts, and every run was disqualified: only Plain Bagel had 10 rollouts at a rack slot, R6, and a pass needs 10 at all 12.</p>

<div class="fig-cols">
<figure id="fig-no-pass">
<svg class="inline-fig" viewBox="0 0 520 330" role="img" aria-label="Top: the most rack slots at which any run had the 10 rollouts the pass mark needs was 1, Plain Bagel's R6, against 12 needed. Bottom: of the 378 takes in the data, 333 were scored, 41 were left out and 4 belong to no run.">
<g font-family="'IBM Plex Sans',system-ui,sans-serif" font-size="24">
<text x="20" y="28" fill="#a9b4c2">rack slots with 10 rollouts, best run</text>
<rect x="20" y="46" width="40" height="40" rx="4" fill="#79c0ff"/>
<text x="70" y="74" fill="#79c0ff" font-weight="600">1: Plain Bagel, R6</text>
<path d="M500 40V96" stroke="#e6edf3" stroke-width="3" stroke-dasharray="6 5"/>
<text x="490" y="74" fill="#e6edf3" font-weight="600" text-anchor="end">12 needed</text>
<path d="M20 104H500" stroke="#2f3b4a" stroke-width="2"/>
<text x="20" y="130" fill="#7d8896" text-anchor="middle">0</text><text x="260" y="130" fill="#7d8896" text-anchor="middle">6</text><text x="500" y="130" fill="#7d8896" text-anchor="end">12</text>
<text x="20" y="186" fill="#a9b4c2">the 378 takes in the data</text>
<rect x="20" y="202" width="422.9" height="40" fill="#39d2c0"/>
<rect x="442.9" y="202" width="52.1" height="40" fill="#a9b4c2"/>
<rect x="495" y="202" width="5" height="40" fill="#7d8896"/>
<text x="20" y="274" fill="#39d2c0" font-weight="600">333 scored</text>
<text x="490" y="274" fill="#a9b4c2" font-weight="600" text-anchor="end">41 left out</text>
<path d="M497.5 244V296" stroke="#7d8896" stroke-width="2"/>
<text x="490" y="314" fill="#a9b4c2" text-anchor="end">4 in no run</text>
</g>
</svg>
<figcaption><b>Figure 1.</b> Why every verdict is "Disqualified": the most rack slots at which any run had 10 rollouts, against the 12 a pass needs (top), and what happened to the takes in the data (bottom). Readings of 7 December, drawn in the page source from the record.</figcaption>
</figure>
<div class="bs-part bs-teal"><span class="bs-label">Read the figure</span><h3>At most one slot of 12 has enough rollouts</h3><ul>
<li>Every verdict is "Disqualified". Plain Bagel reached 10 rollouts at R6 when failed first tries began to count, on 6 December; every other slot of every run has fewer. The Results page still shows each run's numbers over the slots it was tried at.</li>
<li>Six runs have a rollout asked for a held-out destination, Isaac Apple's included. The bin is never part of a score.</li>
<li>The 41 left out are 17 restarts of noted moves, 11 rollouts that ended within 3 s, 2 commands the scorer cannot read and 11 from the earlier table layout of 7 Oct. The 4 takes of Isaac's first session, 25 Nov, came before the noted sheet.</li>
</ul></div>
</div>

[Figure 1](#fig-no-pass) shows the reason no run passed. It is not a low score: it is too few rollouts per slot to score at all. These are readings of the data on one day; the live numbers of every run are on the website's [Results page](https://cognitive-software-labs.github.io/vial-sort/results/), and a rebuild of the data can change them ([readings of 2026-12-07](results-record.html#readings-of-2026-12-07); the earlier [readings at commit 8065309](results-record.html#readings-at-commit-8065309)). The score, the pass mark and the 12-move gate are defined in [Evaluation](evaluation.html).

</section>

<section class="card" id="the-100-against-the-220">
<span id="what-the-home-page-compares-π05-on-the-100-demonstrations-versus-the-220"></span>

## On the newer 220 demonstrations the destination follows the command

<p class="bs-lead">On the same 31 moves, Plain Bagel, trained from the base model on the 220 demonstrations, put 21 vials in the asked slot; Mango Pudding, continued from the 100-demonstration model, put 11.</p>

<div class="fig-pair">
<figure id="fig-three-runs">
<svg class="inline-fig" viewBox="0 0 540 330" role="img" aria-label="The three pi 0.5 runs the home page compares. Mango Rice, 12k, sync, was trained on the 100 demonstrations. Mango Pudding, 16k, sync, continued from Mango Rice on the 220. Plain Bagel, 16k, sync, was trained from the base model on the 220.">
<defs><marker id="fig-three-runs-head" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10Z" fill="#a9b4c2"/></marker></defs>
<g font-family="'IBM Plex Sans',system-ui,sans-serif" font-size="24">
<rect x="10" y="20" width="180" height="70" rx="10" fill="#121a24" stroke="#7d8896" stroke-width="2"/>
<text x="100" y="50" fill="#e6edf3" font-weight="600" text-anchor="middle">100</text><text x="100" y="76" fill="#a9b4c2" text-anchor="middle">demonstrations</text>
<rect x="10" y="190" width="180" height="70" rx="10" fill="#121a24" stroke="#7d8896" stroke-width="2"/>
<text x="100" y="220" fill="#e6edf3" font-weight="600" text-anchor="middle">220</text><text x="100" y="246" fill="#a9b4c2" text-anchor="middle">demonstrations</text>
<rect x="240" y="20" width="292" height="70" rx="10" fill="#121a24" stroke="#a9b4c2" stroke-width="2.5"/>
<text x="256" y="50" fill="#a9b4c2" font-weight="600">Mango Rice</text><text x="256" y="76" fill="#a9b4c2">12k · sync</text>
<rect x="240" y="130" width="292" height="70" rx="10" fill="#121a24" stroke="#388bfd" stroke-width="2.5"/>
<text x="256" y="160" fill="#388bfd" font-weight="600">Mango Pudding</text><text x="256" y="186" fill="#a9b4c2">16k · sync</text>
<rect x="240" y="240" width="292" height="70" rx="10" fill="#121a24" stroke="#79c0ff" stroke-width="2.5"/>
<text x="256" y="270" fill="#79c0ff" font-weight="600">Plain Bagel</text><text x="256" y="296" fill="#a9b4c2">16k · sync, from base</text>
<path d="M190 55H232" stroke="#a9b4c2" stroke-width="2.5" marker-end="url(#fig-three-runs-head)"/>
<path d="M386 90V122" stroke="#a9b4c2" stroke-width="2.5" marker-end="url(#fig-three-runs-head)"/>
<text x="396" y="114" fill="#a9b4c2">continued</text>
<path d="M190 215L232 175" stroke="#a9b4c2" stroke-width="2.5" marker-end="url(#fig-three-runs-head)"/>
<path d="M190 235L232 268" stroke="#a9b4c2" stroke-width="2.5" marker-end="url(#fig-three-runs-head)"/>
</g>
</svg>
<figcaption><b>Figure 2.</b> The three π0.5 runs the home page compares, each the row with the most rollouts of its model, and the demonstrations each learned from. Drawn in the page source from the record.</figcaption>
</figure>
<figure id="fig-paired">
<svg class="inline-fig" viewBox="0 0 520 440" role="img" aria-label="Plain Bagel and Mango Pudding on the same 31 moves, 8 to 9 November. In the asked slot: Plain Bagel 21, Mango Pudding 11. Grasp failures: Plain Bagel 1, Mango Pudding 7. Move by move, the Lab note ranks Plain Bagel better on 16 moves, the same on 10 and Mango Pudding better on 5.">
<g font-family="'IBM Plex Sans',system-ui,sans-serif" font-size="24">
<text x="10" y="26" fill="#a9b4c2">in the asked slot, of 31 moves</text>
<text x="10" y="64" fill="#79c0ff" font-weight="600">Plain Bagel</text><rect x="200" y="44" width="203" height="30" rx="3" fill="#79c0ff"/><text x="411" y="66" fill="#e6edf3" font-weight="600">21</text>
<text x="10" y="104" fill="#388bfd" font-weight="600">Mango Pudding</text><rect x="200" y="84" width="106" height="30" rx="3" fill="#388bfd"/><text x="314" y="106" fill="#e6edf3" font-weight="600">11</text>
<text x="10" y="158" fill="#a9b4c2">grasp failures, of 31 moves</text>
<text x="10" y="196" fill="#79c0ff" font-weight="600">Plain Bagel</text><rect x="200" y="176" width="10" height="30" rx="3" fill="#79c0ff"/><text x="218" y="198" fill="#e6edf3" font-weight="600">1</text>
<text x="10" y="236" fill="#388bfd" font-weight="600">Mango Pudding</text><rect x="200" y="216" width="68" height="30" rx="3" fill="#388bfd"/><text x="276" y="238" fill="#e6edf3" font-weight="600">7</text>
<text x="10" y="290" fill="#a9b4c2">which did better, move by move</text>
<rect x="10" y="304" width="258" height="34" fill="#79c0ff"/><rect x="268" y="304" width="161" height="34" fill="#7d8896"/><rect x="429" y="304" width="81" height="34" fill="#388bfd"/>
<text x="139" y="329" fill="#0d1117" font-weight="600" text-anchor="middle">16</text><text x="348" y="329" fill="#0d1117" font-weight="600" text-anchor="middle">10</text><text x="469" y="329" fill="#0d1117" font-weight="600" text-anchor="middle">5</text>
<rect x="10" y="356" width="16" height="16" fill="#79c0ff"/><text x="34" y="371" fill="#e6edf3">Plain Bagel better</text>
<rect x="10" y="386" width="16" height="16" fill="#7d8896"/><text x="34" y="401" fill="#e6edf3">the same</text>
<rect x="10" y="416" width="16" height="16" fill="#388bfd"/><text x="34" y="431" fill="#e6edf3">Mango Pudding better</text>
</g>
</svg>
<figcaption><b>Figure 3.</b> Plain Bagel against Mango Pudding on the same 31 moves, 8–9 Nov, as the Lab notes record them. Bars share one scale. Drawn in the page source from the record.</figcaption>
</figure>
</div>

[Figure 2](#fig-three-runs) shows what the home page compares: one run of the model trained on the first 100 demonstrations and two of the models trained on the 220. The first 100 were recorded one destination per sitting, so the first model took the destination from the camera images; in the newer demonstrations one layout is recorded three times, to three destinations, so only the command can tell them apart ([Demonstrations](demonstrations.html)). The numbers of these three runs are on the website's [Results page](https://cognitive-software-labs.github.io/vial-sort/results/), under the preset "π0.5: 100 → 220 demonstrations".

[Figure 3](#fig-paired) is the cleanest comparison in the repository, because both models ran the same moves ([Arm test, 9 Nov](a16000-arm-test-9nov.html)). Neither passed the 12-move gate once a missed drop counts as a failure ([Evaluation](evaluation.html)). Since 7 December the home page's "In short" band describes the run named as its headline in `curation.yaml`, Isaac 0.5 Expert · 21k · sync, and calls it "the best-scoring model so far", as Sari Abdan approved: at 61% it has the highest score of the 23 runs. The run with the latest test day, Isaac Apple · 26k · sync, scores 48% ([what the home page compares](results-record.html#what-the-home-page-compares-π05-on-the-100-demonstrations-versus-the-220), [readings of 2026-12-07](results-record.html#readings-of-2026-12-07)).

</section>

<section class="card" id="what-each-model-did-on-the-robot-as-written">

## Asked for a far or held-out slot, the vial often lands nearer the middle of the rack

<p class="bs-lead">Of the 20 vials asked for slot 4 or 5, Isaac 0.5 Expert put 15 at slot 3 and Isaac Apple 12 at slot 3 and 4 at slot 2, and Plain Bagel's held-out right-rack slots pull toward the middle.</p>

<div class="fig-cols">
<figure id="fig-pulls">
<svg class="inline-fig" viewBox="0 0 500 644" role="img" aria-label="Three rows of six slots. Isaac 0.5 Expert: of 20 rollouts asked for slot 4 or 5, 15 ended at slot 3 and none at slot 5. Isaac Apple: of the same 20 moves, 12 ended at slot 3, 4 at slot 2 and none at slot 5. Plain Bagel, right rack: asked R2 it went to R1 three times; asked R4, to R3 four times of five.">
<defs><marker id="fig-pulls-head" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10Z" fill="#39d2c0"/></marker></defs>
<g font-family="'IBM Plex Sans',system-ui,sans-serif" font-size="24">
<text x="10" y="28" fill="#e6edf3" font-weight="600">Isaac 0.5 Expert</text>
<g font-family="'IBM Plex Mono',ui-monospace,monospace" font-weight="600" text-anchor="middle">
<circle cx="50" cy="130" r="26" fill="#121a24" stroke="#7d8896" stroke-width="2.5"/><text x="50" y="138" fill="#a9b4c2">1</text>
<circle cx="130" cy="130" r="26" fill="#121a24" stroke="#7d8896" stroke-width="2.5"/><text x="130" y="138" fill="#a9b4c2">2</text>
<circle cx="210" cy="130" r="26" fill="#0d2521" stroke="#39d2c0" stroke-width="3"/><text x="210" y="138" fill="#39d2c0">3</text>
<circle cx="290" cy="130" r="26" fill="#121a24" stroke="#e6edf3" stroke-width="2.5" stroke-dasharray="6 5"/><text x="290" y="138" fill="#e6edf3">4</text>
<circle cx="370" cy="130" r="26" fill="#121a24" stroke="#e6edf3" stroke-width="2.5" stroke-dasharray="6 5"/><text x="370" y="138" fill="#e6edf3">5</text>
<circle cx="450" cy="130" r="26" fill="#121a24" stroke="#7d8896" stroke-width="2.5"/><text x="450" y="138" fill="#a9b4c2">6</text>
</g>
<path d="M330 98Q300 60 228 100" fill="none" stroke="#39d2c0" stroke-width="3" marker-end="url(#fig-pulls-head)"/>
<text x="330" y="72" fill="#39d2c0" font-weight="600">15 of 20 at 3</text>
<text x="370" y="186" fill="#a9b4c2" text-anchor="middle">0 at 5</text>
<text x="330" y="214" fill="#a9b4c2" text-anchor="middle">asked: slot 4 or 5</text>
<text x="10" y="258" fill="#e6edf3" font-weight="600">Isaac Apple, the same moves</text>
<g font-family="'IBM Plex Mono',ui-monospace,monospace" font-weight="600" text-anchor="middle">
<circle cx="50" cy="360" r="26" fill="#121a24" stroke="#7d8896" stroke-width="2.5"/><text x="50" y="368" fill="#a9b4c2">1</text>
<circle cx="130" cy="360" r="26" fill="#0d2521" stroke="#39d2c0" stroke-width="3"/><text x="130" y="368" fill="#39d2c0">2</text>
<circle cx="210" cy="360" r="26" fill="#0d2521" stroke="#39d2c0" stroke-width="3"/><text x="210" y="368" fill="#39d2c0">3</text>
<circle cx="290" cy="360" r="26" fill="#121a24" stroke="#e6edf3" stroke-width="2.5" stroke-dasharray="6 5"/><text x="290" y="368" fill="#e6edf3">4</text>
<circle cx="370" cy="360" r="26" fill="#121a24" stroke="#e6edf3" stroke-width="2.5" stroke-dasharray="6 5"/><text x="370" y="368" fill="#e6edf3">5</text>
<circle cx="450" cy="360" r="26" fill="#121a24" stroke="#7d8896" stroke-width="2.5"/><text x="450" y="368" fill="#a9b4c2">6</text>
</g>
<path d="M330 328Q300 290 228 330" fill="none" stroke="#39d2c0" stroke-width="3" marker-end="url(#fig-pulls-head)"/>
<text x="330" y="302" fill="#39d2c0" font-weight="600">12 of 20 at 3</text>
<path d="M276 384Q210 440 146 386" fill="none" stroke="#39d2c0" stroke-width="3" marker-end="url(#fig-pulls-head)"/>
<text x="210" y="452" fill="#39d2c0" font-weight="600" text-anchor="middle">4 at 2</text>
<text x="370" y="416" fill="#a9b4c2" text-anchor="middle">0 at 5</text>
<text x="370" y="452" fill="#a9b4c2" text-anchor="middle">asked: slot 4 or 5</text>
<text x="10" y="530" fill="#e6edf3" font-weight="600">Plain Bagel, right rack</text>
<g font-family="'IBM Plex Mono',ui-monospace,monospace" font-size="22" font-weight="600" text-anchor="middle">
<circle cx="50" cy="614" r="24" fill="#0d2521" stroke="#39d2c0" stroke-width="3"/><text x="50" y="621" fill="#39d2c0">R1</text>
<circle cx="130" cy="614" r="24" fill="#121a24" stroke="#e6edf3" stroke-width="2.5" stroke-dasharray="6 5"/><text x="130" y="621" fill="#e6edf3">R2</text>
<circle cx="210" cy="614" r="24" fill="#0d2521" stroke="#39d2c0" stroke-width="3"/><text x="210" y="621" fill="#39d2c0">R3</text>
<circle cx="290" cy="614" r="24" fill="#121a24" stroke="#e6edf3" stroke-width="2.5" stroke-dasharray="6 5"/><text x="290" y="621" fill="#e6edf3">R4</text>
<circle cx="370" cy="614" r="24" fill="#121a24" stroke="#7d8896" stroke-width="2.5"/><text x="370" y="621" fill="#a9b4c2">R5</text>
<circle cx="450" cy="614" r="24" fill="#121a24" stroke="#7d8896" stroke-width="2.5"/><text x="450" y="621" fill="#a9b4c2">R6</text>
</g>
<path d="M124 588Q96 566 64 588" fill="none" stroke="#39d2c0" stroke-width="3" marker-end="url(#fig-pulls-head)"/>
<path d="M284 588Q256 566 224 588" fill="none" stroke="#39d2c0" stroke-width="3" marker-end="url(#fig-pulls-head)"/>
<text x="90" y="570" fill="#39d2c0" font-weight="600" text-anchor="middle">3×</text>
<text x="250" y="570" fill="#39d2c0" font-weight="600" text-anchor="middle">4 of 5</text>
</g>
</svg>
<figcaption><b>Figure 4.</b> Where the vial ended when the arm was asked for a far or held-out slot. Dashed white rings: the slots asked for, all held out as destinations; teal: where the vial ended. From <code>confusion</code> in <code>src/data/results.json</code>, readings at commit <code>8065309</code> and, for Isaac Apple, of 7 December; Isaac Apple also put 2 at slot 4, both asked for slot 5, and twice never picked the vial up. Drawn in the page source from the record.</figcaption>
</figure>
<div class="bs-part bs-violet"><span class="bs-label">The Lab notes, as written</span><h3>Four arm tests, four findings</h3><ul>
<li><b>4 Nov</b>, Mango Lassi, Mango Sorbet, Mango Chutney: the grasp failures came from a normalisation mismatch, the gripper's range widened from 37.4° to 50.8° when the datasets merged. Pinning the quantiles fixed it; then, the note says, the arm went to the middle of the rack whatever the digit (<a href="b4000-arm-test-4nov.html">Arm test, 4 Nov</a>). The arm logs show that on the left rack only: asked for R6, it reached R6 all three times.</li>
<li><b>8 Nov</b>, Mango Pudding: the destination followed the command, but the far slots were squeezed toward the middle (<a href="b16000-arm-test-8nov.html">Arm test, 8–9 Nov</a>).</li>
<li><b>9 Nov</b>, Plain Bagel: slot 6 in 9 of 9, and slots 4 and 5 once each; what was left was mostly the drop (<a href="a16000-arm-test-9nov.html">Arm test, 9 Nov</a>).</li>
<li><b>7 Dec</b>, Isaac Apple, which sees all five cameras: in the asked slot in 17 of the 42 moves on which Isaac 0.5 Expert had 20, and in slot 4 or 5 in none, as Isaac 0.5 Expert (<a href="isaac-5cam-arm-test.html#what-it-shows">five-camera arm test</a>).</li>
</ul></div>
</div>

[Figure 4](#fig-pulls) draws three readings of the data: the vial lands short of the far and held-out slots, toward the middle of the rack. Seeing all five cameras did not change that for Isaac Apple; asked for slot 4, it went to slot 2 four times. The Lab notes describe the same pattern in the operator's words, and show it shrinking from Mango Pudding to Plain Bagel. Each model's written account of its tests is on the website's Results page, in the "What happened" tab ([what each model did on the robot](results-record.html#what-each-model-did-on-the-robot-as-written)).

<!-- include: fragments/results/run-slots.html -->

<a href="#fig-run-slots">Figure 5</a> shows, for any run, how often the vial ended in the asked slot at each of the 12 rack slots, with the held-out slots 2, 4 and 5 hatched. Pick a run and its checkpoint to see its bars, and *Compare with* to set a second run beside it. The card *Trained against held-out slots* shows Plain Bagel at 67% over the trained slots and 24% over the held-out ones, the bar a new model has to beat there ([what was decided about the held-out slots](results-record.html#what-was-decided-about-the-held-out-slots)); *Slots 4 and 5* sets the two Isaac 0.5 runs side by side.

</section>

<section class="card" id="where-sources-disagree">

## The written accounts and the scored data disagree in six places

<p class="bs-lead">Where a model's written account or a Lab note gives other counts than the scored data, both are listed. On 4 December each case was traced on the workstation: mostly both sides were right and counted different things.</p>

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
<figcaption><b>Figure 6.</b> From the arm to the Results page. A diagram drawn in the page source from the record; it shows no measured results.</figcaption>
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

[Figure 6](#fig-pipeline) is why this page shows readings at one commit and links the website for the rest: a copy of the run table would go stale with every rebuild of the data ([not verified](results-record.html#not-verified)).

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

The first four points are the home page's own list, with its numbers filled from the data at build time; the next two are from the [Arm test, 9 Nov](a16000-arm-test-9nov.html) ([what is not solved](results-record.html#what-is-not-solved)). The last is what was decided about the held-out slots: the bar that <a href="#fig-run-slots">Figure 5</a> shows, and two routes that were ruled out ([what was decided about the held-out slots](results-record.html#what-was-decided-about-the-held-out-slots)).

</section>
