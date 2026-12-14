+++
title = "Learning from demonstrations, the basics"
brand_sub = "demonstrations · reads and writes · chunks · fine-tuning · loss and the arm · held-out slots · what it means"
description = "The short primer to read first when coming back to the project: what a demonstration holds, what a policy reads and writes, action chunks, fine-tuning a pre-trained model, why the training loss is not the arm test, and what the held-out slots test. It explains ideas the records use and adds no result."
page_only = "explains ideas that the records use (task and rig, demonstrations, models, training, evaluation, results and related work) and adds no rule, number or result of its own"
components = ["toc", "nav", "filelinks", "vs-explore"]
page_css = ["build-sheet.css", "../site/assets/structure.css", "../site/assets/vs-figures.css"]
toc = [["Overview", "#overview"], ["Demonstrations", "#what-a-demonstration-is"], ["Reads and writes", "#what-a-policy-reads-and-writes"], ["Chunks", "#actions-in-chunks"], ["Fine-tuning", "#fine-tuning"], ["Loss and the arm", "#loss-is-not-the-arm-test"], ["Held-out slots", "#trained-and-held-out-goals"], ["What it means", "#what-this-means"]]
+++

# Learning from demonstrations, the basics

<section class="card" id="overview">

<p class="opening-kind"><span class="opening-label">Methods · explanation</span><span class="opening-scope">Explains ideas the records use; adds no result</span></p>

## Learning from demonstrations, the basics <span class="opening-sub">— read this first when coming back to the project</span>

<p class="bs-lead">Every model here learned the vial task by copying recorded demonstrations: a large public model is fine-tuned to turn what the cameras, the joint angles and the command show at one moment into the joint targets that came next, and is then tested on the arm, where reaching the slots no demonstration ended at is the hard part.</p>

<p class="opening-records">Explains ideas that the records use and adds nothing to them. The general terms, such as behaviour cloning, policy, action chunk and fine-tuning, are explained here in plain words; every fact about this project or a paper links the record section that states it: <a href="task-and-rig-record.html">task and rig</a>, <a href="demonstrations-record.html">demonstrations</a>, <a href="models-record.html">models</a>, <a href="training-record.html">training</a>, <a href="evaluation-record.html">evaluation</a>, <a href="results-record.html">results</a> and <a href="related-work-record.html">related work</a>. The other pages go deeper; each chapter ends with where.</p>

<ol class="opening-plan" start="2" aria-label="Chapters of this page">
<li><a href="#what-a-demonstration-is">Demonstrations</a></li>
<li><a href="#what-a-policy-reads-and-writes">Reads and writes</a></li>
<li><a href="#actions-in-chunks">Chunks</a></li>
<li><a href="#fine-tuning">Fine-tuning</a></li>
<li><a href="#loss-is-not-the-arm-test">Loss and the arm</a></li>
<li><a href="#trained-and-held-out-goals">Held-out slots</a></li>
<li><a href="#what-this-means">What it means</a></li>
</ol>

</section>

<section class="card" id="what-a-demonstration-is">

## A demonstration is one move, recorded as five camera streams, six joint angles and one sentence

<p class="bs-lead">Learning from demonstrations, also called behaviour cloning or imitation learning, trains a model to do what a person did in the same situation; here the person drives the leader arm, the follower arm copies it, and the cameras, the joints and the command are recorded together.</p>

<!-- include: fragments/methods/learning-basics/one-demonstration.html -->

<a href="#fig-one-demonstration">Figure 1</a> lays one demonstration out as parallel streams over time; turn the parts on and off. The five cameras record 640 × 480 pictures at 30 frames a second ([the five cameras](task-and-rig-record.html#the-five-cameras)), the six joints are read in every frame ([the arm](task-and-rig-record.html#the-arm)), and one sentence, the command, names the source and the destination for the whole recording ([what a command looks like](task-and-rig-record.html#what-a-command-looks-like)). *One training example* is the method in one picture: the model is given one moment and learns to give back the joint targets that came next.

- **One demonstration, one episode.** Each demonstration is one episode of a LeRobot dataset ([what a demonstration is](demonstrations-record.html#what-a-demonstration-is)). It usually lasts 15 to 20 seconds; as recorded, the 220 have a median of 21.8 seconds, because each keeps some idle time at its start and end, and the trimmed copy the models trained on 16.9 seconds ([readings from the data folders](demonstrations-record.html#readings-of-2026-12-13-from-the-data-folders)).
- **Both arms are recorded.** Each frame holds the leader arm's six joint values, which the person sets, as `action`, and the follower arm's measured values as `observation.state`. The models read the follower's and learn to output the leader's. The two are close but not the same: the follower's five arm joints trail the leader's by about a degree, and by 4 to 8 degrees in the fastest moments ([what a demonstration is](demonstrations-record.html#what-a-demonstration-is), [readings from the data folders](demonstrations-record.html#readings-of-2026-12-13-from-the-data-folders)).
- **Two sets.** The 100 were recorded on 14 October; the 220 keep 70 of them and add 150 in which one layout is recorded three times to three destinations, so that only the command tells them apart ([the two training sets](demonstrations-record.html#the-two-training-sets), [why the 220 were recorded the way they were](demonstrations-record.html#why-the-220-were-recorded-the-way-they-were)).
- **What the models trained on** is a cleaned copy, not the published set: idle start and end cut, the operator removed from the start frames, one sentence per move ([training copies of the sets](demonstrations-record.html#training-copies-of-the-sets)).

Deeper: [Demonstrations](demonstrations.html) for the sets, their batches and coverage; [Task and rig](task-and-rig.html) for the arm, the table and the cameras.

</section>

<section class="card" id="what-a-policy-reads-and-writes">

## A policy reads the cameras, the joint angles and the command, and writes joint targets

<p class="bs-lead">A policy is the model that drives the arm. One that reads pictures and a sentence and writes robot actions is called a vision-language-action model; all three families here, π0.5, Isaac 0.5 and FLUX 3 Action, are of that kind.</p>

<!-- include: fragments/methods/learning-basics/reads-writes.html -->

<a href="#fig-reads-writes">Figure 2</a> shows what goes in and what comes out. Pick a model, then click a box to read what the records say of it. Each family reads camera images, the joint positions and the typed command, and outputs a chunk of future joint targets ([robot policies that read commands](related-work-record.html#robot-policies-that-read-commands)); nothing else tells it which vial to take or where to put it ([demonstrate, train, run](task-and-rig-record.html#demonstrate-train-run)).

- **The inputs differ by model.** The π0.5 models and Isaac Apple see all five cameras, Isaac 0.5 Expert and Crispy Falafel two ([which models see which cameras](task-and-rig-record.html#which-models-see-which-cameras)).
- **Inside.** π0.5 joins the PaliGemma vision-language model to an action expert trained by flow matching ([π0](related-work-record.html#pi0-physical-intelligence-2024), [PaliGemma](related-work-record.html#paligemma-google-2024)); its checkpoint here, `lerobot/pi05_base`, holds about 3.6 billion parameters ([readings from the checkpoints](models-record.html#readings-of-2026-12-13-from-the-checkpoints)); Isaac 0.5 is a 36-billion-parameter model with a 0.58-billion-parameter action expert ([Isaac 0.5](related-work-record.html#isaac-05-perceptron-2026)); FLUX 3 Action is a 7-billion-parameter world-action model that also predicts video ([FLUX 3 Action](related-work-record.html#flux-3-action-black-forest-labs-2026)).
- **The command is only words.** The model has to learn from the demonstrations which words matter. If something in the picture gives the answer away, it can learn that instead; [Loss and the arm](#loss-is-not-the-arm-test) shows where that happened.

Deeper: [Models](models.html) for every model and its settings; [Policies that read commands](related-policies.html) for the published models behind them.

</section>

<section class="card" id="actions-in-chunks">

## The models write a chunk of future joint targets and run only its start before they look again

<p class="bs-lead">An action chunk is a short run of future actions predicted in one go. The arm runs the first part of it, then the model looks at the cameras again and predicts the next chunk.</p>

<!-- include: fragments/methods/learning-basics/loop.html -->

<a href="#fig-loop">Figure 3</a> draws the loop and gives each family's numbers: π0.5 predicts 50 and runs 15, Isaac 0.5 predicts 60 and runs 30, and FLUX 3 Action predicts 42 and runs 32 ([execution modes and replanning](evaluation-record.html#execution-modes-and-replanning), [readings from the checkpoints](models-record.html#readings-of-2026-12-13-from-the-checkpoints)). Between two looks the arm does not react to what it sees.

- **Why chunks.** ACT's argument: when the policy predicts the next k steps, this "reduces the effective horizon of the task by k-fold, mitigating compounding errors" ([ACT and action chunking](related-work-record.html#act-and-action-chunking-zhao-and-others-2023)).
- **Sync mode and RTC.** In sync mode the arm waits at each replan. Real-time chunking (RTC) "generates the next action chunk while executing the current one" ([real-time chunking](related-work-record.html#real-time-chunking-black-and-others-2025)). Here only π0.5 has RTC; Mango Rice in RTC never lifted the vial and was then run in sync mode, and the project's RTC rate was never logged.

Deeper: [Figure 8 of Policies that read commands](related-policies.html#fig-chunks) lines up the chunks of each family in time; [Evaluation](evaluation.html#fig-modes) has the rate each family reached on the arm.

</section>

<section class="card" id="fine-tuning">

## Every model here is a large pre-trained model, fine-tuned on a few hundred demonstrations

<p class="bs-lead">Fine-tuning continues the training of a model that already learned from far more data, now on the project's own demonstrations. The families differ in how much of the model may change: all of π0.5, only the action expert of Isaac 0.5, and small LoRA adapters added to FLUX 3 Action.</p>

<!-- include: fragments/methods/learning-basics/two-stages.html -->

<a href="#fig-two-stages">Figure 4</a> sets what each family learned from its makers beside what it learned here. Three ways to fine-tune appear on the site:

- **Full fine-tune.** Every weight trains, about 3.6 billion in π0.5 ([readings from the checkpoints](models-record.html#readings-of-2026-12-13-from-the-checkpoints)); all the π0.5 models with a saved config were trained this way ([readings at commit 8065309](models-record.html#readings-at-commit-8065309)).
- **Action expert only.** The Isaac runs train 0.58 billion of the 36 billion parameters, because training all of them needs far more memory than the project's GPUs have ([Isaac 0.5 Expert](models-record.html#isaac-05-expert)).
- **LoRA.** It "freezes the pre-trained model weights and injects trainable rank decomposition matrices"; the FLUX runs train about 137 million parameters while the 7-billion-parameter base stays frozen ([LoRA](related-work-record.html#lora-hu-and-others-2021)).

A model can also start from another model of the project: Mango Pudding and Mango Lassi go on from Mango Rice at 12,000 steps ([all models](models-record.html#all-models)). What fine-tuning keeps of the base is not tested here. π0.5's paper keeps web data during post-training, and the runs here train on the demonstrations only; knowledge insulation says that the action expert's gradients can degrade the backbone ([π0.5](related-work-record.html#pi05-physical-intelligence-2025), [knowledge insulation](related-work-record.html#knowledge-insulation-physical-intelligence-2025)).

Deeper: [Figure 2 of Models](models.html#fig-what-trains) draws the share of each model that trains, and [Figure 3 of Policies that read commands](related-policies.html#fig-recipes) where the gradients go; [Training](training.html) has the runs.

</section>

<section class="card" id="loss-is-not-the-arm-test">

## Training loss going down does not mean the arm succeeds; a model is judged by its rollouts on the arm

<p class="bs-lead">The loss measures how closely the model's predictions match the recorded actions of its own training demonstrations. Whether the vial ends in the asked slot is only known from rollouts on the arm, scored from the operator's notes or from the arm's joint angles.</p>

<!-- include: fragments/methods/learning-basics/loss-and-arm.html -->

<a href="#fig-loss-and-arm">Figure 5</a> shows two cases. Plain Bagel and Mango Pudding both ended near 0.009 although they started from different weights ([loss curves](training-record.html#loss-curves)); on the same 31 moves Plain Bagel put 21 of its 33 rollouts in the asked slot and Mango Pudding 11 ([readings of 2026-12-13](results-record.html#readings-of-2026-12-13-for-the-documentations-figures)). Pick *Loss falls, destination unread*: Mango Rice's loss fell from 0.105 to 0.007, while the offline gate found its reach following the destination on 0 of 7 frames at every checkpoint. It had learned to read the destination off the picture, because the 100 were recorded one destination per sitting ([the offline gate of Mango Rice](training-record.html#the-offline-gate-of-mango-rice), [why the first models read the destination off the picture](training-record.html#why-the-first-models-read-the-destination-off-the-picture)).

There is no validation loss for the π0.5 and FLUX runs, so the training curve cannot show when a model starts to memorise; the robot is the only test ([loss curves](training-record.html#loss-curves)). How a run on the arm is scored:

- **A rollout** is one autonomous attempt by the robot at one command; a run is one model at one checkpoint in one mode ([terms](evaluation-record.html#terms)).
- **Two ways to score.** The four runs with notes are scored from the operator's notes; the others by the scorer, which reads the arm's joint angles and cannot see the vial ([how a rollout is scored](evaluation-record.html#how-a-rollout-is-scored)).
- **Three outcome stages**: never picked it up; picked up, not in the asked slot; in the asked slot ([the three outcome stages](evaluation-record.html#the-three-outcome-stages)).
- **The score** is the share in the asked slot at each of the 12 rack slots, averaged, without the bin. A pass needs 70% and at least 10 rollouts at every rack slot ([definition](evaluation-record.html#definition)), and no run has passed ([readings of 2026-12-07](results-record.html#readings-of-2026-12-07)).
- **n is the total**: a run's count includes every scored rollout, moves the model never trained on included ([decisions behind the scoring](evaluation-record.html#decisions-behind-the-scoring)).

Deeper: [Evaluation](evaluation.html#fig-score) works the score out slot by slot; [Training](training.html#fig-model-explorer) sets each model's loss beside its rollouts.

</section>

<section class="card" id="trained-and-held-out-goals">

## The demonstrations end only at slots 1, 3 and 6; reaching slots 2, 4 and 5 is what generalisation means here

<p class="bs-lead">Slots 2, 4 and 5 of either rack are never a destination in the demonstrations. A model that puts a vial there when the command asks for it has read the number in the command and reached a place it was never shown; the models do that far less often than they reach the trained slots.</p>

<!-- include: fragments/methods/learning-basics/held-out-slots.html -->

<a href="#fig-held-out-slots">Figure 6</a> shows three runs by the slot the command asked for, with arrows to where the vial went instead. Pick a run. Asked for slot 4 or 5, the two Isaac runs never put the vial there, and most often it went to slot 3; asked for slot 2, both reached it 9 times in 10 ([readings of 2026-12-13](models-record.html#readings-of-2026-12-13-for-the-documentations-figures)). Plain Bagel, asked for R2 or R4, most often went to R1 or R3 instead ([readings at commit 8065309](results-record.html#readings-at-commit-8065309)).

- **What is held out.** Slots 2 and 5 are never a source, and slots 2, 4 and 5 never a destination, in both sets; they test whether a model can reach slots no demonstration used ([held out](demonstrations-record.html#held-out)).
- **The main finding.** The models do much worse on the held-out slots than on the others ([what is not solved](results-record.html#what-is-not-solved)): Plain Bagel 67% on the trained slots and 24% on the held-out ones ([what was decided about the held-out slots](results-record.html#what-was-decided-about-the-held-out-slots)), Isaac 0.5 Expert 92% and 30% ([readings of 2026-12-07](results-record.html#readings-of-2026-12-07)).
- **A held-out slot is not the same as an untrained move.** A move such as L1 → L6 goes between trained slots and still has no demonstration in the 220 ([known problems](demonstrations-record.html#known-problems)); a move counts as trained when the run's training set contains it ([what is scored and what is left out](evaluation-record.html#what-is-scored-and-what-is-left-out)).
- **What does not count.** A slot lookup table, a fixed release pose for each slot number, would place the vial but is not the generalisation the project asks for; the owner decided so on 25 November ([what was decided about the held-out slots](results-record.html#what-was-decided-about-the-held-out-slots)).

Deeper: [Results](results.html#fig-pulls) has where every vial ended for each run; [Goals never shown](related-goals.html) has what published work found about goals outside the demonstrations.

</section>

<section class="card" id="what-this-means">

## What this means

<p class="bs-lead">Every model here copies demonstrations and is judged on the arm. It reaches what the demonstrations show far more often than what they do not, and it can learn a shortcut that the pictures give away; the slots no demonstration ended at remain the open problem.</p>

<div class="bs-checks open-points">
<div class="bs-check"><span class="bs-badge bs-ok">Explains</span><b>How every model here learns</b><p>A public pre-trained model is fine-tuned on the project's demonstrations to turn cameras, joint angles and the command into a chunk of joint targets (<a href="#fig-one-demonstration">Figure 1</a>, <a href="#fig-reads-writes">Figure 2</a>, <a href="#fig-two-stages">Figure 4</a>).</p></div>
<div class="bs-check"><span class="bs-badge bs-off">Read with care</span><b>The training loss and the offline checks</b><p>They screen a checkpoint; only rollouts on the arm, scored from the notes or the arm, say whether the vial ends in the asked slot (<a href="#fig-loss-and-arm">Figure 5</a>).</p></div>
<div class="bs-check"><span class="bs-badge bs-wait">Open</span><b>The held-out slots</b><p>The models do much worse at the slots no demonstration ended at, and asked for one, the vial often ends nearer the middle of the rack (<a href="#fig-held-out-slots">Figure 6</a>).</p></div>
</div>

Where to go next, in reading order:

- **The task and the table:** [Task and rig](task-and-rig.html), and [What every name means](glossary.html) for every name.
- **The data:** [Demonstrations](demonstrations.html).
- **The models and how they trained:** [Models](models.html), then [Training](training.html).
- **How a run is scored, and what came out:** [Evaluation](evaluation.html), then [Results](results.html).
- **Where the models come from, and what others found:** [Policies that read commands](related-policies.html), [Goals never shown](related-goals.html).

</section>
