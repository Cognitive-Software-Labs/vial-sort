+++
title = "Models"
brand_sub = "the family tree · the shared recipe · October · November · Isaac · FLUX · earlier and planned · disagreements · left open"
description = "Every model of the project: what it started from, what it was trained on, what it saw, its settings and what it showed on the arm."
components = ["toc", "nav", "filelinks"]
page_css = ["build-sheet.css", "../site/assets/figure-columns.css", "../site/assets/structure.css"]
toc = [["Overview", "#overview"], ["The family tree", "#all-models"], ["Shared recipe", "#the-shared-pi05-recipe"], ["October", "#spicy-chicken"], ["November", "#mango-lassi"], ["Isaac", "#isaac-05-expert"], ["FLUX", "#crispy-falafel"], ["Earlier and planned", "#the-august-policies"], ["Disagreements", "#where-sources-disagree"], ["Left open", "#what-is-left-open"]]
+++

# Models

<section class="card" id="overview">

<p class="opening-kind"><span class="opening-label">The study · explanation</span><span class="opening-scope">Explains its record; adds no rule or result</span></p>

## Models <span class="opening-sub">— every model and what it showed</span>

<p class="bs-lead">Every model, what it started from, what it saw and its settings; the newest, Isaac Apple, with five cameras put the vial in the asked slot in 17 of 42 moves, against 20 for Isaac 0.5 Expert.</p>

<p class="opening-records">Explains the <a href="models-record.html">Models record</a>; adds nothing to it.</p>

<ol class="opening-plan" start="2" aria-label="Chapters of this page">
<li><a href="#all-models">The family tree</a></li>
<li><a href="#the-shared-pi05-recipe">Shared recipe</a></li>
<li><a href="#spicy-chicken">October</a></li>
<li><a href="#mango-lassi">November</a></li>
<li><a href="#isaac-05-expert">Isaac</a></li>
<li><a href="#crispy-falafel">FLUX</a></li>
<li><a href="#the-august-policies">Earlier and planned</a></li>
<li><a href="#where-sources-disagree">Disagreements</a></li>
<li><a href="#what-is-left-open">Left open</a></li>
</ol>

</section>

<section class="card" id="all-models">
<span id="scope"></span><span id="where-the-facts-come-from"></span><span id="per-model-facts-at-a-glance"></span><span id="readings-at-commit-8065309"></span><span id="readings-of-2026-12-07"></span>

## Every model descends from one of three starting checkpoints, and most <span class="nocase">π0.5</span> models are fine-tunes of one another

<p class="bs-lead">The π0.5, Isaac 0.5 and FLUX 3 Action models were all fine-tuned on the project's demonstrations; Plain Bagel, with 84, has the most scored rollouts.</p>

<div class="fig-cols">
<figure id="fig-family">
<svg class="inline-fig" viewBox="0 0 520 942" role="img" aria-label="The family tree of the thirteen trained models, with the scored rollouts of each. From the pi 0.5 base weights: Spicy Chicken, on the 100 demonstrations as recorded, 12k steps, 27 rollouts; its probes Pretzel One, 361 steps, 3 rollouts, and Pretzel Two, 500 steps, 17 rollouts; Mango Rice, on a cleaned copy of the 100, 12k steps, 10 rollouts; from Mango Rice, Mango Lassi on the 220, 4k steps, 37 rollouts, with Mango Sorbet, ranges set back, 11, and Mango Chutney, gripper set back, 7; and Mango Pudding on the 220, 16k steps, 33 rollouts; Plain Bagel from the base on the 220, 16k steps, 84 rollouts. From Isaac 0.5 for SO-100 and SO-101: Isaac 0.5 Expert on the 220 minus 8 with two cameras, 21k steps, 42 rollouts, and Isaac Apple on the same data with five cameras, 26k steps, 42 rollouts. From FLUX 3 Action for SO-101: Crispy Falafel on the 100 with two cameras, 30k steps, 20 rollouts, and Sweet Corn on one task, 10k steps, none scored.">
<g font-family="'IBM Plex Sans',system-ui,sans-serif">
<text x="510" y="26" font-size="22" fill="#a9b4c2" text-anchor="end">rollouts</text>
<text x="10" y="78" font-size="22" fill="#a9b4c2" font-weight="600">π0.5 base weights</text>
<text x="36" y="112" font-size="22" fill="#39d2c0" font-weight="600">Spicy Chicken</text>
<text x="36" y="138" font-size="22" fill="#7d8896">100, as recorded · 12k</text>
<rect x="395" y="96" width="37.8" height="22" rx="2" fill="#39d2c0"/>
<text x="388" y="114" font-size="22" fill="#39d2c0" text-anchor="end" font-weight="600">27</text>
<path d="M18 88V105H32" fill="none" stroke="#2f3b4a" stroke-width="2"/>
<text x="62" y="170" font-size="22" fill="#39d2c0" font-weight="600">Pretzel One</text>
<text x="62" y="196" font-size="22" fill="#7d8896">probe · 361 steps</text>
<rect x="395" y="154" width="4.2" height="22" rx="2" fill="#39d2c0"/>
<text x="388" y="172" font-size="22" fill="#39d2c0" text-anchor="end" font-weight="600">3</text>
<path d="M44 146V163H58" fill="none" stroke="#2f3b4a" stroke-width="2"/>
<text x="62" y="228" font-size="22" fill="#39d2c0" font-weight="600">Pretzel Two</text>
<text x="62" y="254" font-size="22" fill="#7d8896">probe · 500 steps</text>
<rect x="395" y="212" width="23.8" height="22" rx="2" fill="#39d2c0"/>
<text x="388" y="230" font-size="22" fill="#39d2c0" text-anchor="end" font-weight="600">17</text>
<path d="M44 146V221H58" fill="none" stroke="#2f3b4a" stroke-width="2"/>
<text x="36" y="286" font-size="22" fill="#39d2c0" font-weight="600">Mango Rice</text>
<text x="36" y="312" font-size="22" fill="#7d8896">100, cleaned copy · 12k</text>
<rect x="395" y="270" width="14" height="22" rx="2" fill="#39d2c0"/>
<text x="388" y="288" font-size="22" fill="#39d2c0" text-anchor="end" font-weight="600">10</text>
<path d="M18 88V279H32" fill="none" stroke="#2f3b4a" stroke-width="2"/>
<text x="62" y="344" font-size="22" fill="#39d2c0" font-weight="600">Mango Lassi</text>
<text x="62" y="370" font-size="22" fill="#7d8896">220 · 4k</text>
<rect x="395" y="328" width="51.8" height="22" rx="2" fill="#39d2c0"/>
<text x="388" y="346" font-size="22" fill="#39d2c0" text-anchor="end" font-weight="600">37</text>
<path d="M44 320V337H58" fill="none" stroke="#2f3b4a" stroke-width="2"/>
<text x="88" y="402" font-size="22" fill="#39d2c0" font-weight="600">Mango Sorbet</text>
<text x="88" y="428" font-size="22" fill="#7d8896">ranges set back</text>
<rect x="395" y="386" width="15.4" height="22" rx="2" fill="#39d2c0"/>
<text x="388" y="404" font-size="22" fill="#39d2c0" text-anchor="end" font-weight="600">11</text>
<path d="M70 378V395H84" fill="none" stroke="#2f3b4a" stroke-width="2"/>
<text x="88" y="460" font-size="22" fill="#39d2c0" font-weight="600">Mango Chutney</text>
<text x="88" y="486" font-size="22" fill="#7d8896">gripper set back</text>
<rect x="395" y="444" width="9.8" height="22" rx="2" fill="#39d2c0"/>
<text x="388" y="462" font-size="22" fill="#39d2c0" text-anchor="end" font-weight="600">7</text>
<path d="M70 378V453H84" fill="none" stroke="#2f3b4a" stroke-width="2"/>
<text x="62" y="518" font-size="22" fill="#39d2c0" font-weight="600">Mango Pudding</text>
<text x="62" y="544" font-size="22" fill="#7d8896">220 · 16k</text>
<rect x="395" y="502" width="46.2" height="22" rx="2" fill="#39d2c0"/>
<text x="388" y="520" font-size="22" fill="#39d2c0" text-anchor="end" font-weight="600">33</text>
<path d="M44 320V511H58" fill="none" stroke="#2f3b4a" stroke-width="2"/>
<text x="36" y="576" font-size="22" fill="#39d2c0" font-weight="600">Plain Bagel</text>
<text x="36" y="602" font-size="22" fill="#7d8896">220 · 16k</text>
<rect x="395" y="560" width="117.6" height="22" rx="2" fill="#39d2c0"/>
<text x="388" y="578" font-size="22" fill="#39d2c0" text-anchor="end" font-weight="600">84</text>
<path d="M18 88V569H32" fill="none" stroke="#2f3b4a" stroke-width="2"/>
<text x="10" y="646" font-size="22" fill="#a9b4c2" font-weight="600">Isaac 0.5 SO-100/101</text>
<text x="36" y="680" font-size="22" fill="#79c0ff" font-weight="600">Isaac 0.5 Expert</text>
<text x="36" y="706" font-size="22" fill="#7d8896">220 minus 8, two cameras · 21k</text>
<rect x="395" y="664" width="58.8" height="22" rx="2" fill="#79c0ff"/>
<text x="388" y="682" font-size="22" fill="#79c0ff" text-anchor="end" font-weight="600">42</text>
<path d="M18 656V673H32" fill="none" stroke="#2f3b4a" stroke-width="2"/>
<text x="36" y="738" font-size="22" fill="#79c0ff" font-weight="600">Isaac Apple</text>
<text x="36" y="764" font-size="22" fill="#7d8896">220 minus 8, five cameras · 26k</text>
<rect x="395" y="722" width="58.8" height="22" rx="2" fill="#79c0ff"/>
<text x="388" y="740" font-size="22" fill="#79c0ff" text-anchor="end" font-weight="600">42</text>
<path d="M18 656V731H32" fill="none" stroke="#2f3b4a" stroke-width="2"/>
<text x="10" y="808" font-size="22" fill="#a9b4c2" font-weight="600">FLUX 3 Action SO-101</text>
<text x="36" y="842" font-size="22" fill="#bc8cff" font-weight="600">Crispy Falafel</text>
<text x="36" y="868" font-size="22" fill="#7d8896">100, two cameras · 30k</text>
<rect x="395" y="826" width="28" height="22" rx="2" fill="#bc8cff"/>
<text x="388" y="844" font-size="22" fill="#bc8cff" text-anchor="end" font-weight="600">20</text>
<path d="M18 818V835H32" fill="none" stroke="#2f3b4a" stroke-width="2"/>
<text x="36" y="900" font-size="22" fill="#bc8cff" font-weight="600">Sweet Corn</text>
<text x="36" y="926" font-size="22" fill="#7d8896">one task · 10k</text>
<text x="388" y="902" font-size="22" fill="#7d8896" text-anchor="end" font-weight="600">0</text>
<path d="M18 818V893H32" fill="none" stroke="#2f3b4a" stroke-width="2"/>
</g>
</svg>
<figcaption><b>Figure 1.</b> What each model started from, what it was trained on and for how many steps, and its scored rollouts (<code>rollouts</code> in <code>src/data/registry.json</code>, readings of 7 December). "100" and "220" are the demonstration sets. Sweet Corn's rollouts are on the earlier table layout and are not scored. Drawn in the page source from the record.</figcaption>
</figure>
<div>
<div class="bs-part bs-teal"><span class="bs-label">Read the figure</span><ul>
<li><b>π0.5</b> (teal): two runs from the base on the 100 demonstrations, Spicy Chicken and Mango Rice, and their fine-tunes; Plain Bagel from the base on the 220.</li>
<li><b>Isaac 0.5</b> (blue), by Perceptron: only its action expert trained, from a checkpoint already fine-tuned on SO-100 and SO-101 arms. Isaac 0.5 Expert and Isaac Apple share the start and the data; Isaac Apple sees all five cameras.</li>
<li><b>FLUX 3 Action</b> (violet), by Black Forest Labs: LoRA fine-tunes that see two cameras.</li>
<li>The Lab notes call Plain Bagel "A", Mango Pudding "B" and Mango Rice "base12k".</li>
</ul></div>
<div class="bs-part bs-muted"><span class="bs-label">Where a model is named</span><ul>
<li><code>models.yaml</code> is the only place a model gets a name. <code>scripts/build_data.py</code> joins it to its sessions, training log and saved config.</li>
<li>The website's <a href="https://cognitive-software-labs.github.io/vial-sort/models/">Models page</a> shows every model's settings, notes and checkpoints.</li>
</ul></div>
</div>
</div>

[Figure 1](#fig-family) shows why the models must be read as a family: Mango Lassi, Mango Pudding, Mango Sorbet and Mango Chutney all carry Mango Rice's weights, and Pretzel One and Pretzel Two carry Spicy Chicken's. The rollout counts are readings of the data on one day; a rebuild can change them ([all models](models-record.html#all-models), [readings of 2026-12-07](models-record.html#readings-of-2026-12-07)). Their scores are in [Results](results.html).

</section>

<section class="card" id="the-shared-pi05-recipe">
<span id="settings-shared-by-the-π05-runs"></span>

## The <span class="nocase">π0.5</span> runs share one recipe and differ only in starting weights, learning rate and length

<p class="bs-lead">The seven π0.5 models with a saved training config differ only in starting weights, learning rate, warm-up, decay, steps and passes; everything else, from the batch of 16 to the seed, is the same.</p>

<div class="scroll" role="region" aria-label="The settings in which the pi 0.5 runs differ" tabindex="0" data-reader-horizontal>
<table>
<thead><tr><th>Model</th><th>Started from</th><th>Peak learning rate</th><th>Warm-up, decay</th><th>Steps</th><th>Passes</th></tr></thead>
<tbody>
<tr><th>Spicy Chicken</th><td>π0.5 base</td><td>2.5e-05</td><td>400, 12,000</td><td>12,000</td><td>3.27</td></tr>
<tr><th>Mango Rice</th><td>π0.5 base</td><td>2.5e-05</td><td>400, 12,000</td><td>12,000</td><td>4.14</td></tr>
<tr><th>Mango Lassi</th><td>Mango Rice at 12,000</td><td>1e-05</td><td>133, 4,000</td><td>4,000</td><td>0.57</td></tr>
<tr><th>Mango Pudding</th><td>Mango Rice at 12,000</td><td>1e-05</td><td>533, 16,000</td><td>16,000</td><td>2.27</td></tr>
<tr><th>Plain Bagel</th><td>π0.5 base</td><td>2.5e-05</td><td>533, 16,000</td><td>16,000</td><td>2.27</td></tr>
</tbody>
</table>
</div>

<div class="bs-grid g2">
<div class="bs-part bs-teal"><span class="bs-label">The same in all seven</span><ul>
<li>A full fine-tune, batch size 16, no validation split, the five cameras, final learning rate 2.5e-06, seed 1,000.</li>
<li>The config's warm-up of 1,000 steps and decay of 30,000 are scaled to fit each run.</li>
<li>Mango Sorbet and Mango Chutney are Mango Lassi's weights with no further training.</li>
</ul></div>
<div class="bs-part bs-violet"><span class="bs-label">What the model takes and gives</span><ul>
<li>In: five 640×480 colour cameras, the 6 joint positions and the command.</li>
<li>Out: 6 joint targets in chunks of 50, run with <code>n_action_steps=15</code>.</li>
<li>From the Hugging Face cards written by <code>scripts/upload_hf.py</code>.</li>
</ul></div>
</div>

The table gives the settings in which the runs differ, as each model's section of the record states them; Mango Sorbet and Mango Chutney share Mango Lassi's row. Every other setting is on the website's Models page under each model ([settings shared by the π0.5 runs](models-record.html#settings-shared-by-the-π05-runs)). How the runs were trained is in [Training](training.html).

</section>

<section class="card" id="spicy-chicken">
<span id="pretzel-one"></span><span id="pretzel-two"></span><span id="mango-rice"></span>

## In October each <span class="nocase">π0.5</span> run fixed the last one's failure, until Mango Rice left home at every checkpoint and its reach followed the source slot

<p class="bs-lead">Spicy Chicken froze at home, two short probes found why, and Mango Rice, trained from the base on a cleaned copy of the 100 demonstrations, moved but read the destination off the picture.</p>

<div class="fig-cols">
<figure id="fig-october">
<svg class="inline-fig" viewBox="0 0 520 582" role="img" aria-label="The October pi 0.5 runs in order. Spicy Chicken, 15 to 16 October, froze at home because it had learned the operator in the wrist camera's view as its cue to move. With the start frames swapped, Pretzel One, 19 October, left home but let go too early, because the trim cut at the first loosening of the gripper. Trimmed at the real let-go, Pretzel Two, 19 October, left home, and its destinations landed at slot 3 whatever the digit. A new run from the base, Mango Rice, 21 October, leaves home at every checkpoint, and its reach follows the source slot, never the destination.">
<g font-family="'IBM Plex Sans',system-ui,sans-serif">
<rect x="10" y="8" width="500" height="104" rx="10" fill="#121a24" stroke="#ffa657" stroke-width="2.5"/>
<text x="26" y="40" font-size="22" fill="#ffa657" font-weight="600">Spicy Chicken · 15–16 Oct</text>
<text x="26" y="70" font-size="22" fill="#e6edf3">froze at home: the operator in the</text>
<text x="26" y="98" font-size="22" fill="#e6edf3">wrist camera had become its cue to move</text>
<path d="M60 116V152" stroke="#a9b4c2" stroke-width="2.5"/><path d="M52 146L60 158L68 146Z" fill="#a9b4c2"/>
<text x="80" y="144" font-size="22" fill="#a9b4c2">start frames swapped</text>
<rect x="10" y="162" width="500" height="104" rx="10" fill="#121a24" stroke="#ffa657" stroke-width="2.5"/>
<text x="26" y="194" font-size="22" fill="#ffa657" font-weight="600">Pretzel One · 19 Oct</text>
<text x="26" y="224" font-size="22" fill="#e6edf3">left home, but let go too early: the trim</text>
<text x="26" y="252" font-size="22" fill="#e6edf3">cut at the first loosening of the gripper</text>
<path d="M60 270V306" stroke="#a9b4c2" stroke-width="2.5"/><path d="M52 300L60 312L68 300Z" fill="#a9b4c2"/>
<text x="80" y="298" font-size="22" fill="#a9b4c2">trim at the real let-go</text>
<rect x="10" y="316" width="500" height="104" rx="10" fill="#121a24" stroke="#ffa657" stroke-width="2.5"/>
<text x="26" y="348" font-size="22" fill="#ffa657" font-weight="600">Pretzel Two · 19 Oct</text>
<text x="26" y="378" font-size="22" fill="#e6edf3">left home; destinations landed at</text>
<text x="26" y="406" font-size="22" fill="#e6edf3">slot 3 whatever the digit</text>
<path d="M60 424V460" stroke="#a9b4c2" stroke-width="2.5"/><path d="M52 454L60 466L68 454Z" fill="#a9b4c2"/>
<text x="80" y="452" font-size="22" fill="#a9b4c2">new run from the base</text>
<rect x="10" y="470" width="500" height="104" rx="10" fill="#121a24" stroke="#39d2c0" stroke-width="2.5"/>
<text x="26" y="502" font-size="22" fill="#39d2c0" font-weight="600">Mango Rice · 21 Oct</text>
<text x="26" y="532" font-size="22" fill="#e6edf3">leaves home at every checkpoint; reach</text>
<text x="26" y="560" font-size="22" fill="#e6edf3">follows the source, never the destination</text>
</g>
</svg>
<figcaption><b>Figure 2.</b> The October π0.5 runs in order: what each one showed and what the next one changed. Drawn in the page source from the record.</figcaption>
</figure>
<div class="bs-part bs-orange"><span class="bs-label">What the cleaned copy changed</span><ul>
<li>The idle start and end of each demonstration are cut: 58,650 frames became 46,361.</li>
<li>About 8% of the samples at the home pose have the images that showed the operator swapped for views of the arm with nobody near it.</li>
<li>The 100 wordings are replaced by 32 canonical sentences, one per move.</li>
<li>Why the destination still fails: the 100 demonstrations were recorded one destination per sitting, so the destination is read off the picture.</li>
</ul></div>
</div>

[Figure 2](#fig-october) is the October story. Spicy Chicken's freeze was found on 19 October with offline tests: half of all frames at the home pose are the idle start of a demonstration and half the idle end, from the same pose, so the policy told them apart by the operator in the wrist camera's view at the start. In sync mode on 21 October, Mango Rice took the right vial every time the command was worded exactly as in training ([Spicy Chicken](models-record.html#spicy-chicken), [Mango Rice](models-record.html#mango-rice)). The demonstrations that fixed the destination are in [Demonstrations](demonstrations.html).

</section>

<section class="card" id="mango-lassi">
<span id="mango-sorbet"></span><span id="mango-chutney"></span><span id="mango-pudding"></span><span id="plain-bagel"></span>

## In November the retrains on the 220 first lost the grasp to a scaling mismatch, then followed the command

<p class="bs-lead">Merging the datasets widened the gripper's scaling range, so Mango Lassi's closing commands came out too open; with the ranges pinned, Mango Pudding and Plain Bagel took the destination from the command.</p>

<div class="fig-cols">
<figure id="fig-ranges">
<svg class="inline-fig" viewBox="0 0 520 400" role="img" aria-label="The top of the range used to scale each joint. Gripper: 37.4 degrees before the datasets merged, the value pinned, against 50.8 degrees after the datasets merged, in Mango Lassi. Wrist flex: 31.5 degrees in Mango Lassi, set back to 43.2 degrees.">
<g font-family="'IBM Plex Sans',system-ui,sans-serif">
<text x="10" y="26" font-size="22" fill="#a9b4c2">top of the range used for scaling (q99)</text>
<text x="10" y="66" font-size="22" fill="#e6edf3" font-weight="600" font-family="'IBM Plex Mono',ui-monospace,monospace">gripper</text>
<rect x="10" y="76" width="261.8" height="30" rx="3" fill="#39d2c0"/>
<text x="279.8" y="99" font-size="22" fill="#39d2c0" font-weight="600">37.4°</text>
<text x="10" y="132" font-size="22" fill="#a9b4c2">before merging, pinned</text>
<rect x="10" y="146" width="355.6" height="30" rx="3" fill="#ff7b72"/>
<text x="373.6" y="169" font-size="22" fill="#ff7b72" font-weight="600">50.8°</text>
<text x="10" y="202" font-size="22" fill="#a9b4c2">merged, Mango Lassi</text>
<text x="10" y="244" font-size="22" fill="#e6edf3" font-weight="600" font-family="'IBM Plex Mono',ui-monospace,monospace">wrist_flex</text>
<rect x="10" y="254" width="220.5" height="30" rx="3" fill="#ff7b72"/>
<text x="238.5" y="277" font-size="22" fill="#ff7b72" font-weight="600">31.5°</text>
<text x="10" y="310" font-size="22" fill="#a9b4c2">Mango Lassi</text>
<rect x="10" y="324" width="302.4" height="30" rx="3" fill="#39d2c0"/>
<text x="320.4" y="347" font-size="22" fill="#39d2c0" font-weight="600">43.2°</text>
<text x="10" y="380" font-size="22" fill="#a9b4c2">set back</text>
</g>
</svg>
<figcaption><b>Figure 3.</b> The top of the range used to scale each joint (q99), before and after the datasets merged and after the patch, as the 4 Nov Lab note gives them. Drawn in the page source from the record.</figcaption>
</figure>
<div class="bs-part bs-teal"><span class="bs-label">Five models, in order</span><ul>
<li><b>Mango Lassi</b>, 4 Nov: failed at the grasp in 14 of the 35 moves the operator noted; every closing command came out about 36% too open.</li>
<li><b>Mango Sorbet</b>, both ranges set back with no training: failed at the grasp once in 10, but put the vial in the asked slot once. On the left rack it went to slot 4 or 5 whatever slot was asked; asked for R6, it reached R6 all three times.</li>
<li><b>Mango Chutney</b>, the gripper alone set back: failed at the grasp in all four moves. Both joints must be set back; all six are pinned before retraining.</li>
<li><b>Mango Pudding</b>, from Mango Rice, 16,000 steps: 11 of 33 in the asked slot; the far slots pulled toward the middle.</li>
<li><b>Plain Bagel</b>, from the base, 16,000 steps: 51 of 84 in the asked slot, 21 of the 31 moves Mango Pudding also ran.</li>
</ul></div>
</div>

[Figure 3](#fig-ranges) is the mechanism of the 4 Nov failures: a model trained on from Mango Rice keeps Mango Rice's scale, so the wider merged range turns every inherited gripper command too open. Plain Bagel, trained from the base, learns the gripper range of this data from scratch, so the mismatch cannot happen ([Mango Lassi](models-record.html#mango-lassi), [Plain Bagel](models-record.html#plain-bagel)). The Lab notes have the sessions: [Arm test, 4 Nov](b4000-arm-test-4nov.html), [Arm test, 8–9 Nov](b16000-arm-test-8nov.html), [Arm test, 9 Nov](a16000-arm-test-9nov.html).

</section>

<section class="card" id="isaac-05-expert">
<span id="isaac-apple"></span>

## Isaac 0.5 Expert put the vial in the asked slot almost every time at slots 1, 2, 3 and 6 and never at slots 4 and 5; Isaac Apple, with five cameras, did no better

<p class="bs-lead">On the same 42 moves, scored from the operator's notes, Isaac 0.5 Expert put the vial in the asked slot 20 times and Isaac Apple, the same recipe on all five cameras, 17 times; neither did once in the 20 moves to slots 4 and 5.</p>

<div class="fig-cols">
<figure id="fig-isaac">
<svg class="inline-fig" viewBox="0 0 520 664" role="img" aria-label="Isaac 0.5 Expert, with two cameras, and Isaac Apple, with five, on the same 42 moves. In the asked slot: slots 1, 3 and 6, 11 of 12 against 8 of 12; slot 2, 9 of 10 for both; slots 4 and 5, 0 of 20 for both. On the 8 demonstrations set aside for the offline check, the predicted next second is 2.79 degrees off per joint for Isaac 0.5 Expert and 2.83 for Isaac Apple, against 5.2 for holding still and 8.4 for the checkpoint before training.">
<g font-family="'IBM Plex Sans',system-ui,sans-serif">
<text x="10" y="26" font-size="22" fill="#a9b4c2">in the asked slot, the same 42 moves</text>
<rect x="10" y="42" width="30" height="22" rx="3" fill="#79c0ff"/>
<text x="50" y="60" font-size="22" fill="#e6edf3">Isaac 0.5 Expert, two cameras</text>
<rect x="11.25" y="75.25" width="27.5" height="19.5" rx="3" fill="#16324d" stroke="#79c0ff" stroke-width="2.5"/>
<text x="50" y="92" font-size="22" fill="#e6edf3">Isaac Apple, five cameras</text>
<text x="10" y="153" font-size="22" fill="#e6edf3">slots 1, 3, 6</text>
<rect x="170" y="114" width="300" height="28" rx="3" fill="#121a24" stroke="#2f3b4a" stroke-width="2"/>
<rect x="170" y="114" width="275" height="28" rx="3" fill="#79c0ff"/>
<text x="437" y="135" font-size="22" fill="#0d1117" text-anchor="end" font-weight="600">11/12</text>
<rect x="170" y="148" width="300" height="28" rx="3" fill="#121a24" stroke="#2f3b4a" stroke-width="2"/>
<rect x="171.25" y="149.25" width="197.5" height="25.5" rx="3" fill="#16324d" stroke="#79c0ff" stroke-width="2.5"/>
<text x="360" y="169" font-size="22" fill="#e6edf3" text-anchor="end" font-weight="600">8/12</text>
<text x="10" y="231" font-size="22" fill="#e6edf3">slot 2</text>
<rect x="170" y="192" width="300" height="28" rx="3" fill="#121a24" stroke="#2f3b4a" stroke-width="2"/>
<rect x="170" y="192" width="270" height="28" rx="3" fill="#79c0ff"/>
<text x="432" y="213" font-size="22" fill="#0d1117" text-anchor="end" font-weight="600">9/10</text>
<rect x="170" y="226" width="300" height="28" rx="3" fill="#121a24" stroke="#2f3b4a" stroke-width="2"/>
<rect x="171.25" y="227.25" width="267.5" height="25.5" rx="3" fill="#16324d" stroke="#79c0ff" stroke-width="2.5"/>
<text x="430" y="247" font-size="22" fill="#e6edf3" text-anchor="end" font-weight="600">9/10</text>
<text x="10" y="309" font-size="22" fill="#e6edf3">slots 4 and 5</text>
<rect x="170" y="270" width="300" height="28" rx="3" fill="#121a24" stroke="#2f3b4a" stroke-width="2"/>
<text x="178" y="291" font-size="22" fill="#ff7b72" font-weight="600">0/20</text>
<rect x="170" y="304" width="300" height="28" rx="3" fill="#121a24" stroke="#2f3b4a" stroke-width="2"/>
<text x="178" y="325" font-size="22" fill="#ff7b72" font-weight="600">0/20</text>
<text x="10" y="376" font-size="22" fill="#a9b4c2">offline: next second, error per joint</text>
<text x="10" y="410" font-size="22" fill="#e6edf3">Isaac 0.5 Expert</text>
<rect x="10" y="418" width="133.9" height="30" rx="3" fill="#79c0ff"/>
<text x="151.9" y="441" font-size="22" fill="#79c0ff" font-weight="600">2.79°</text>
<text x="10" y="480" font-size="22" fill="#e6edf3">Isaac Apple</text>
<rect x="11.25" y="489.25" width="133.3" height="27.5" rx="3" fill="#16324d" stroke="#79c0ff" stroke-width="2.5"/>
<text x="153.8" y="511" font-size="22" fill="#79c0ff" font-weight="600">2.83°</text>
<text x="10" y="550" font-size="22" fill="#e6edf3">holding still</text>
<rect x="10" y="558" width="249.6" height="30" rx="3" fill="#7d8896"/>
<text x="267.6" y="581" font-size="22" fill="#7d8896" font-weight="600">5.2°</text>
<text x="10" y="620" font-size="22" fill="#e6edf3">before training</text>
<rect x="10" y="628" width="403.2" height="30" rx="3" fill="#7d8896"/>
<text x="421.2" y="651" font-size="22" fill="#7d8896" font-weight="600">8.4°</text>
</g>
</svg>
<figcaption><b>Figure 4.</b> Isaac 0.5 Expert (solid) and Isaac Apple (outlined) on the robot, by destination, and on the 8 demonstrations set aside for the offline check. Asked for slot 4 or 5, Isaac 0.5 Expert's vial went to slot 3 fifteen times and slot 4 five times; Isaac Apple's went to slot 3 twelve times, slot 2 four times and slot 4 twice, and twice it never picked the vial up. Holding still and the checkpoint before training are from Isaac 0.5 Expert's check. Drawn in the page source from the record.</figcaption>
</figure>
<div>
<div class="bs-part bs-teal"><span class="bs-label">Isaac 0.5 Expert, two cameras</span><ul>
<li>Started from Perceptron's Isaac 0.5, already fine-tuned on SO-100 and SO-101 arms. Only the action expert trains, 579 million of the 36 billion parameters: training them all needs far more memory than the project's GPUs have.</li>
<li>Trained on the 220 demonstrations minus 8, kept out so that the offline check tests it on demonstrations it has never seen; 24–25 Nov, in 13 hours on the workstation's RTX PRO 6000 (96 GB).</li>
<li>It sees two cameras, overhead and wrist: the checkpoint has exactly two camera slots.</li>
<li>It plans 60 actions in about half a second and runs 30, about 21 actions a second on the arm. The right vial was picked up in 41 of 42.</li>
</ul></div>
<div class="bs-part bs-blue"><span class="bs-label">Isaac Apple, five cameras</span><ul>
<li>The same start and the same data, with a starting package given five camera slots instead of two, so it sees all five cameras.</li>
<li>27 to 29 Nov, 26,000 steps in 30 hours on the same GPU; again only the action expert trained.</li>
<li>It plans 60 actions in about 0.62 s and runs 30, about 18.5 actions a second on the arm. The right vial was picked up in 40 of 42.</li>
<li>Tested on 7 Dec on Isaac 0.5 Expert's 42 moves, in the same order and blocks.</li>
</ul></div>
</div>
</div>

[Figure 4](#fig-isaac) shows the gap between the slots the demonstrations used and slots 4 and 5: slot 2 is also held out as a destination and still worked 9 times in 10 for both models. Seeing all five cameras did not open slots 4 and 5, and the three moves on which the two models differ all went Isaac 0.5 Expert's way, all to a trained slot. Offline the two are equally close to the demonstrations, so that check could not tell them apart; only the arm could. The bin and source slots 2 and 5 were not tried ([Isaac Apple](models-record.html#isaac-apple), [Isaac 0.5 Expert](models-record.html#isaac-05-expert)). The test of 7 December, move by move, is in its [Lab note](isaac-5cam-arm-test.html#the-test-7-december).

</section>

<section class="card" id="crispy-falafel">
<span id="which-camera-flux-looked-through"></span><span id="sweet-corn"></span>

## FLUX 3 Action read the source slot but not the destination, at about half the target rate

<p class="bs-lead">Crispy Falafel, a LoRA fine-tune that sees the overhead and wrist cameras, put the vial in the asked slot in 1 of 4 rollouts at 30,000 steps, and ran at 15.5 actions a second against 30.</p>

<div class="fig-cols">
<figure id="fig-flux">
<svg class="inline-fig" viewBox="0 0 520 478" role="img" aria-label="Top: the picture FLUX sees is divided into 8 by 8 cells, and one rack of six slots covers about two of them. Bottom: Crispy Falafel ran at 15.5 actions a second on the arm, against a target of 30.">
<g font-family="'IBM Plex Sans',system-ui,sans-serif">
<path d="M10 10L10 330" stroke="#2f3b4a" stroke-width="1.5"/>
<path d="M10 10L330 10" stroke="#2f3b4a" stroke-width="1.5"/>
<path d="M50 10L50 330" stroke="#2f3b4a" stroke-width="1.5"/>
<path d="M10 50L330 50" stroke="#2f3b4a" stroke-width="1.5"/>
<path d="M90 10L90 330" stroke="#2f3b4a" stroke-width="1.5"/>
<path d="M10 90L330 90" stroke="#2f3b4a" stroke-width="1.5"/>
<path d="M130 10L130 330" stroke="#2f3b4a" stroke-width="1.5"/>
<path d="M10 130L330 130" stroke="#2f3b4a" stroke-width="1.5"/>
<path d="M170 10L170 330" stroke="#2f3b4a" stroke-width="1.5"/>
<path d="M10 170L330 170" stroke="#2f3b4a" stroke-width="1.5"/>
<path d="M210 10L210 330" stroke="#2f3b4a" stroke-width="1.5"/>
<path d="M10 210L330 210" stroke="#2f3b4a" stroke-width="1.5"/>
<path d="M250 10L250 330" stroke="#2f3b4a" stroke-width="1.5"/>
<path d="M10 250L330 250" stroke="#2f3b4a" stroke-width="1.5"/>
<path d="M290 10L290 330" stroke="#2f3b4a" stroke-width="1.5"/>
<path d="M10 290L330 290" stroke="#2f3b4a" stroke-width="1.5"/>
<path d="M330 10L330 330" stroke="#2f3b4a" stroke-width="1.5"/>
<path d="M10 330L330 330" stroke="#2f3b4a" stroke-width="1.5"/>
<rect x="130" y="170" width="80" height="40" rx="0" fill="#bc8cff33" stroke="#bc8cff" stroke-width="2.5"/>
<circle cx="138.0" cy="190" r="4.5" fill="#e6edf3"/>
<circle cx="150.8" cy="190" r="4.5" fill="#e6edf3"/>
<circle cx="163.6" cy="190" r="4.5" fill="#e6edf3"/>
<circle cx="176.4" cy="190" r="4.5" fill="#e6edf3"/>
<circle cx="189.2" cy="190" r="4.5" fill="#e6edf3"/>
<circle cx="202.0" cy="190" r="4.5" fill="#e6edf3"/>
<text x="350" y="40" font-size="22" fill="#a9b4c2">the picture,</text>
<text x="350" y="66" font-size="22" fill="#a9b4c2">8 × 8 cells</text>
<text x="350" y="190" font-size="22" fill="#bc8cff" font-weight="600">one rack of</text>
<text x="350" y="216" font-size="22" fill="#bc8cff" font-weight="600">six slots:</text>
<text x="350" y="242" font-size="22" fill="#bc8cff" font-weight="600">about 2 cells</text>
<path d="M214 190L344 212" stroke="#bc8cff" stroke-width="2"/>
<text x="10" y="384" font-size="22" fill="#a9b4c2">on the arm, actions a second</text>
<rect x="10" y="400" width="232.5" height="32" rx="3" fill="#bc8cff"/>
<text x="250.5" y="424" font-size="22" fill="#bc8cff" font-weight="600">15.5</text>
<path d="M460 392L460 440" stroke="#ffa657" stroke-width="2.5" stroke-dasharray="6 5"/>
<text x="454" y="466" font-size="22" fill="#ffa657" text-anchor="end" font-weight="600">target 30</text>
</g>
</svg>
<figcaption><b>Figure 5.</b> Why the destination fails, as <code>models.yaml</code> gives it: a rack of six slots covers about two of the 8 by 8 cells FLUX divides its picture into. A schematic drawn in the page source from the record, not a capture of the picture.</figcaption>
</figure>
<div class="bs-part bs-violet"><span class="bs-label">Three FLUX runs, three scene cameras</span><ul>
<li><b>Flux five</b>: 5 demonstrations, a low side camera; deleted on 22 October.</li>
<li><b>Sweet Corn</b>: one task, the first 25 demonstrations, <code>left</code> re-aimed high; 15.3 a second on 7 October, on the earlier table layout, so none of its rollouts is scored.</li>
<li><b>Crispy Falafel</b>: the 100 demonstrations, the overhead camera, chosen because it is the only high-angle view, has no people in it and stays readable in the dark runs.</li>
<li>The runs also differ in data, length and normalisation: a sequence, not a controlled comparison.</li>
</ul></div>
</div>

[Figure 5](#fig-flux) draws the record's explanation. FLUX has no real-time chunking, so it always runs in sync mode and freezes for about 1.3 s every 32 actions ([Crispy Falafel](models-record.html#crispy-falafel), [which camera FLUX looked through](models-record.html#which-camera-flux-looked-through)).

</section>

<section class="card" id="the-august-policies">
<span id="planned-and-considered"></span>

## Before October, four policies ran on the August rig; two more models were planned or considered and never trained

<p class="bs-lead">Only π0.5 was deployed and evaluated in August; MolmoAct2 is planned and LingBot-VA was considered and set aside.</p>

<div class="bs-grid g2">
<div class="bs-part bs-muted"><span class="bs-label">August 2026, Jetson Thor rig, three cameras</span><ul>
<li><b>π0.5 with a frozen backbone</b>: <code>vial-sort-v5</code>, 150 demonstrations, 30k steps, 12k deployed.</li>
<li><b>π0</b>: <code>vial-sort-v1</code>, 100 demonstrations, 30k steps.</li>
<li><b>GR00T N1.5</b>: <code>vial-sort-v4</code>, 20k steps.</li>
<li><b>ACT</b>: set up and not carried through.</li>
<li>These rest on the August report and project notes, which are not in this repository.</li>
</ul></div>
<div class="bs-part bs-violet"><span class="bs-label">Planned and considered</span><ul>
<li><b>MolmoAct2</b>, by the Allen Institute for AI: planned on the 100 demonstrations; not trained.</li>
<li><b>LingBot-VA</b>, a world-action model: its published time per inference is far too slow for closed-loop control.</li>
<li>The website's Models page lists both under "Planned and considered".</li>
</ul></div>
</div>

The August policies are written into the data from the report and the project notes, since no log on the workstation measures them ([the August policies](models-record.html#the-august-policies), [planned and considered](models-record.html#planned-and-considered)). The August rig is described in [Task and rig](task-and-rig.html#earlier-rigs).

</section>

<section class="card" id="where-sources-disagree">
<span id="not-verified"></span>

## Eleven facts were stated differently in two sources; the logs on the workstation settled them

<p class="bs-lead">On 4 December each disagreement between <code>models.yaml</code>, the Lab notes and the generated data was checked against the training logs, configs and session logs on the workstation. Mostly both sides were right and counted different things; the accounts now say what they count.</p>

<div class="bs-grid g2">
<div class="bs-part bs-orange"><span class="bs-label">Settled on 4 December, for example</span><ul>
<li><b>Mango Rice in sync mode</b>: two of six in the asked slot in <code>models.yaml</code>, 2 of 8 in the data. Both right: the account counted the 6 rollouts worded as a training sentence, at 12,000 and 10,000 steps together.</li>
<li><b>Spicy Chicken at 7,000 steps</b>: both valid rollouts right in <code>models.yaml</code>, 2 of 9 in the asked slot in the data. Both right: the other 7 named slot 5, which it never trained on, or the empty L3.</li>
<li><b>Crispy Falafel's right vial</b>: 4 of 4 grasps in <code>models.yaml</code>, 2 of 4 rollouts in the data. Both right: the 4 grasps came from 7 rollouts with raw and EMA weights; the data's row is the raw weights only.</li>
<li><b>Mango Rice's reach</b>: "from 2,000 steps on" in <code>models.yaml</code>, from 5,000 in the data. The data was right: 2,000 passed narrowly, then 3,000 and 4,000 failed.</li>
<li><b>No validation split</b>: not possible on the first 100 demonstrations, which each had their own wording; the later runs kept the setting.</li>
</ul></div>
<div class="bs-part bs-muted"><span class="bs-label">Not verified</span><ul>
<li>Whether Isaac 0.5 Expert's published part is the same as on the workstation. The nine other published checkpoints were checked and are.</li>
<li>Losses, speeds and memory in <code>models.yaml</code>, the Lab notes or <code>src/data/</code>, against the training logs. Each run's start, data and steps were checked on 6 December and agree.</li>
<li>Sari Abdan reviewed the record on 6 December. What they could not confirm was checked against the training logs.</li>
</ul></div>
</div>

Every disagreement is in the record with both sources ([where sources disagree](models-record.html#where-sources-disagree), [not verified](models-record.html#not-verified)).

</section>

<section class="card" id="what-is-left-open">

## MolmoAct2 is planned and not trained; where Flux five started and what stopped Spicy Chicken are not known

<p class="bs-lead">The record names one model still to come and two facts of older runs that no surviving file states.</p>

<div class="bs-checks open-points">
<div class="bs-check"><span class="bs-badge bs-wait">Planned</span><h3>MolmoAct2</h3><p>By the Allen Institute for AI, planned on the 100 demonstrations and not trained; its memory figure is the authors', not measured here.</p></div>
<div class="bs-check"><span class="bs-badge bs-off">Not stated</span><h3>Flux five's starting weights</h3><p>No training log or config of it survives. A base prepared on 5 October for a dataset of 5 demonstrations is still on the workstation and is probably its, but nothing says so.</p></div>
<div class="bs-check"><span class="bs-badge bs-off">Not stated</span><h3>What stopped Spicy Chicken</h3><p>It ran in three stretches, to 7,000, 8,000 and 12,000 steps; the time budget that stopped it is not stated, and Sari Abdan does not know it.</p></div>
</div>

The record keeps each point with its source ([planned and considered](models-record.html#planned-and-considered), [not verified](models-record.html#not-verified)). The checks not made on the published checkpoints and on the logged numbers are listed in [Disagreements](#where-sources-disagree).

</section>
