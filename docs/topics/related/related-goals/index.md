+++
title = "Reaching goals the demonstrations never showed"
brand_sub = "the works · shortcuts · goals never shown · grasp, not goal · between trained positions · fixes · how others evaluate · what it means"
description = "What others found when a policy is asked for a goal its demonstrations never held, or takes the goal from the picture instead of the command, set beside this project's held-out slots."
page_only = "explains the second and fourth groups of the related-work record (docs/topics/related-work/related-work.md), goals the demonstrations never showed and how others evaluate; it adds nothing to the record"
components = ["toc", "nav", "filelinks", "vs-explore"]
page_css = ["build-sheet.css", "../site/assets/structure.css", "../site/assets/vs-figures.css", "../site/assets/overview.css", "../site/assets/related-work.css"]
toc = [["Overview", "#overview"], ["The works", "#works"], ["Shortcuts", "#shortcuts"], ["Never shown", "#never-shown"], ["Grasp, not goal", "#grasp-not-goal"], ["Between trained", "#between-trained-positions"], ["Fixes", "#fixes"], ["Evaluation", "#how-others-evaluate"], ["What it means", "#what-this-means"]]
+++

# Reaching goals the demonstrations never showed

<section class="card" id="overview">

<p class="opening-kind"><span class="opening-label">Related work · explanation</span><span class="opening-scope">Explains its record; adds no rule or result</span></p>

## Reaching goals the demonstrations never showed <span class="opening-sub">— what others found where this project struggles</span>

<p class="bs-lead">Others see what this project sees: policies follow the picture when it is enough to act, do worst at goals left out of training, and still grasp when they miss the goal. The fixes that work give the goal as a position or add demonstrations there, and the project's rules exclude both.</p>

<p class="opening-records">Explains the <a href="related-work-record.html">related-work record</a>; adds nothing to it. It covers two of its groups, <a href="related-work-record.html#reaching-goals-the-demonstrations-never-showed">reaching goals the demonstrations never showed</a> and <a href="related-work-record.html#how-others-evaluate">how others evaluate</a>, with its list of <a href="related-work-record.html#where-the-comparison-is-weak">where the comparison is weak</a>. "Held-out slots" means this project's slots 2, 4 and 5; for the papers' own splits this page says "left out of training".</p>

<ol class="opening-plan" start="2" aria-label="Chapters of this page">
<li><a href="#works">The works</a></li>
<li><a href="#shortcuts">Shortcuts</a></li>
<li><a href="#never-shown">Never shown</a></li>
<li><a href="#grasp-not-goal">Grasp, not goal</a></li>
<li><a href="#between-trained-positions">Between trained</a></li>
<li><a href="#fixes">Fixes</a></li>
<li><a href="#how-others-evaluate">Evaluation</a></li>
<li><a href="#what-this-means">What it means</a></li>
</ol>

</section>

<section class="card" id="works">

## Eleven works bear on what this project found, each from another robot, policy or simulation

<p class="bs-lead">The project's findings are that its models reach the trained destinations far more often than slots 2, 4 and 5, that the first π0.5 models read the destination off the picture, and that Spicy Chicken took the operator in view as its cue; each work below bears on one of them, from another robot, policy or simulation.</p>

<!-- include: fragments/related/related-goals/goals-works.html -->

<a href="#fig-goals-works">Figure 1</a> lists the works in the order of the chapters below. Eight carry numbers; their charts stand in the chapters below.

<!-- include: fragments/related/related-goals/comparison.html -->

<a href="#fig-comparison">Figure 2</a> is the record's list of where the comparison is weak, one factor at a time. Press *Only one study sets the goal between trained positions*: slots 2, 4 and 5 lie between trained slots, and of all these works only the lookup-table study tests a goal there. *No number compares* is the reason the charts below keep this project's numbers apart: robots, policies, goals and counts all differ ([where the comparison is weak](related-work-record.html#where-the-comparison-is-weak)).

</section>

<section class="card" id="shortcuts">

## When the picture is enough to act, the command goes unread

<p class="bs-lead">A policy that can tell the goal from the camera view learns that and ignores the instruction; the cure in the papers, as here, is data in which only the instruction tells the cases apart.</p>

<div class="vs-pair">

<!-- include: fragments/related/related-goals/shortcut-fix.html -->

<!-- include: fragments/related/related-goals/libero-plus.html -->

</div>

<a href="#fig-shortcut-fix">Figure 3</a> is the shortcut study's real-arm result: π0 fine-tuned on two sub-datasets, each with its own viewpoint and instruction, learned to follow the viewpoint. A third object recorded from both viewpoints, their "bridge", removed the shortcut, and augmenting the viewpoints helped less. This project's first models failed the same way: each sitting of the first 100 demonstrations had one destination, so the picture said the destination, and the fix was the paper's kind of bridge data, one layout recorded three times with three destinations ([shortcut learning](related-work-record.html#shortcut-learning-in-generalist-robot-policies-xing-and-others-2025)).

<a href="#fig-libero-plus">Figure 4</a> measures the same failure in simulation: π0's success falls from 94.2 to 61.0 when its instruction is perturbed, but to 15.8 when the camera moves and to 6.6 when the robot starts elsewhere. With the instruction emptied, OpenVLA-OFT's success hardly changed; with the target object swapped for another in the scene, it fell nearly to zero ([LIBERO-Plus](related-work-record.html#libero-plus-fei-and-others-2025)). The camera and rig changes the records list were never measured this way.

<div class="dc-list">
<article class="dc-card" id="work-shortcut-learning">
<p class="dc-when"><time datetime="2025">2025</time><span>Xing and others</span></p>
<div class="dc-body">
<h3>Shortcut learning in generalist robot policies: the role of dataset diversity and fragmentation</h3>
<p class="dc-src">Youguang Xing, Xu Luo, Junlin Xie, Lianli Gao, Hengtao Shen, Jingkuan Song · CoRL 2025 · arXiv non-exclusive licence</p>
<p><span class="dc-k">What it is</span> A study that names shortcut learning, the reliance on task-irrelevant features, as a cause of poor generalisation, traces it to little diversity within sub-datasets and large differences between them, and shows that data collection and augmentation can reduce it.</p>
<p><span class="dc-k">Claim</span> π0 given instruction D from viewpoint A "incorrectly executes Instruction C" (Figure 1); a bridge object seen from both viewpoints removes the shortcut (Section 3.4; Table 1, <a href="#fig-shortcut-fix">Figure 3</a>). Their advice: create bridge data "by varying one factor while keeping others constant".</p>
<p><span class="dc-k">For this project</span> The same mechanism as the first destination failure, and the same kind of fix. The paper's numbers are for π0 on another arm and task.</p>
<p class="dc-links"><a href="https://arxiv.org/abs/2508.06426">Paper, arXiv:2508.06426</a> · <a href="related-work-record.html#shortcut-learning-in-generalist-robot-policies-xing-and-others-2025">record entry</a></p>
</div>
</article>
<article class="dc-card" id="work-causal-confusion">
<p class="dc-when"><time datetime="2019">2019</time><span>de Haan and others</span></p>
<div class="dc-body">
<h3>Causal confusion in imitation learning</h3>
<p class="dc-src">Pim de Haan, Dinesh Jayaraman, Sergey Levine · NeurIPS 2019 · arXiv non-exclusive licence</p>
<p><span class="dc-k">What it is</span> Shows that behavioural cloning, blind to cause and effect, can suffer causal misidentification, where more information yields worse performance, and resolves it with targeted interventions.</p>
<p><span class="dc-k">Claim</span> A driving policy that sees the dashboard "wrongly learns to apply the brake only when the brake light is on"; with the dashboard masked out it drives well (Section 1, Figure 1).</p>
<p><span class="dc-k">For this project</span> Spicy Chicken's freeze: the operator in the wrist camera's view at the start of every demonstration predicted the motion without causing it. The project replaced those start frames with views of the arm with nobody near it, closer to the paper's masked dashboard than to its interventions.</p>
<p class="dc-links"><a href="https://arxiv.org/abs/1905.11979">Paper, arXiv:1905.11979</a> · <a href="related-work-record.html#causal-confusion-in-imitation-learning-de-haan-and-others-2019">record entry</a></p>
</div>
</article>
<article class="dc-card" id="work-libero-plus">
<p class="dc-when"><time datetime="2025">2025</time><span>Fei and others</span></p>
<div class="dc-body">
<h3>LIBERO-Plus: in-depth robustness analysis of vision-language-action models</h3>
<p class="dc-src">Senyu Fei, Siyin Wang, Junhao Shi and 10 others · arXiv non-exclusive licence</p>
<p><span class="dc-k">What it is</span> Perturbs LIBERO tasks along seven factors, camera, robot start, language, light, background, noise and layout, and finds that models "tend to ignore language instructions completely".</p>
<p><span class="dc-k">Claim</span> With the target object replaced by another in the scene, "the model's success rate dropped nearly to zero" (Section 4.2, Finding 7); models "rely more on fixed vision–action mappings than on fully exploiting language signals" (Finding 8). Table 1, <a href="#fig-libero-plus">Figure 4</a>.</p>
<p><span class="dc-k">For this project</span> The first destination failure, measured in simulation: when the picture is enough to act, the instruction is not read.</p>
<p class="dc-links"><a href="https://arxiv.org/abs/2510.13626">Paper, arXiv:2510.13626</a> · <a href="related-work-record.html#libero-plus-fei-and-others-2025">record entry</a></p>
</div>
</article>
</div>

</section>

<section class="card" id="never-shown">

## A goal named in words but never demonstrated is where success falls furthest

<p class="bs-lead">ARNOLD's models drop to 4.49% at the goal value left out of training, and π0.5 in LangGap never once goes to a new target named in its instruction: the benchmarks nearest to the held-out-slot test show the same wall.</p>

<!-- include: fragments/related/related-goals/arnold-splits.html -->

<a href="#fig-arnold-splits">Figure 5</a> shows PerAct's success falling from 42.47% on ARNOLD's test split to 4.49% on Novel State, a goal value named in words and never demonstrated, lower than on new objects or new scenes. Even with the first phase given, it reaches only 5.25%. Press *Plain Bagel, a different measure* to set this project's 67% at trained slots and 24% at held-out slots apart beside it.

<!-- include: fragments/related/related-goals/langgap.html -->

<a href="#fig-langgap">Figure 6</a> is π0.5, the family of Plain Bagel: 93.8% on LIBERO's own tasks, 0.0% on the 13 tasks where only the target location in the instruction changes. Pick *Episodes* to see the 260 change-target episodes with none successful. Its fix, training on demonstrations of the new targets, raised success from 0% to 90% with single-task training and from 0% to 28% with multi-task training; here that would mean demonstrations at slots 2, 4 and 5, which the held-out slots exclude by definition.

<div class="dc-list">
<article class="dc-card" id="work-arnold">
<p class="dc-when"><time datetime="2023">2023</time><span>Gong and others</span></p>
<div class="dc-body">
<h3>ARNOLD: language-grounded task learning with continuous states</h3>
<p class="dc-src">Ran Gong, Jiangyong Huang, Yizhou Zhao and 9 others · ICCV 2023 · arXiv non-exclusive licence</p>
<p><span class="dc-k">What it is</span> A simulated benchmark of 8 language-conditioned tasks with continuous goal states, such as how far to open a drawer, with splits for new objects, scenes and goal states; each task has 4 goal states and one is kept for the novel-state test.</p>
<p><span class="dc-k">Claim</span> "Performance drops for most models when transferring to Novel generalization splits, especially on the Novel State split" (Section 4.2; Table 4, <a href="#fig-arnold-splits">Figure 5</a>).</p>
<p><span class="dc-k">For this project</span> The nearest benchmark to the held-out-slot test; its models fail most there, as the models here do at the held-out slots. Which goal value is left out per task was not read.</p>
<p class="dc-links"><a href="https://arxiv.org/abs/2304.04321">Paper, arXiv:2304.04321</a> · <a href="related-work-record.html#arnold-gong-and-others-2023">record entry</a></p>
</div>
</article>
<article class="dc-card" id="work-langgap">
<p class="dc-when"><time datetime="2026">2026</time><span>Hou and Zhao</span></p>
<div class="dc-body">
<h3>LangGap: diagnosing and closing the language gap in vision-language-action models</h3>
<p class="dc-src">Yuchen Hou, Lin Zhao · arXiv non-exclusive licence</p>
<p><span class="dc-k">What it is</span> Varies π0.5's instruction on a fixed layout in four kinds of change, object, target, spatial description and action, and builds a 99-task benchmark on LIBERO scenes where one layout carries many tasks.</p>
<p><span class="dc-k">Claim</span> When only the target location changes, "the model never redirects to an alternative target location" (Section III-B; Table III, <a href="#fig-langgap">Figure 6</a>). Targeted data raises success "from 0% to 90% with single-task training, and 0% to 28% with multi-task training".</p>
<p><span class="dc-k">For this project</span> The same family as Plain Bagel, failing at a new target named in the instruction in a scene it knows. Its design, many instructions on one layout, is the principle of the 150 demonstrations recorded three times per layout.</p>
<p class="dc-links"><a href="https://arxiv.org/abs/2603.00592">Paper, arXiv:2603.00592</a> · <a href="related-work-record.html#langgap-hou-and-zhao-2026">record entry</a></p>
</div>
</article>
</div>

</section>

<section class="card" id="grasp-not-goal">

## The arm still grasps; it is the goal that fails

<p class="bs-lead">Out of training, policies keep picking objects up but stop reaching the one asked for, the split this project's three outcome stages separate: Isaac 0.5 Expert picked up the right vial in 41 of 42 rollouts and put none of 20 in slot 4 or 5.</p>

<!-- include: fragments/related/related-goals/brittle-grounding.html -->

<a href="#fig-brittle-grounding">Figure 7</a> shows SmolVLA on pairings of object and place seen in training against pairings left out: success from 44% to 0, reaching the asked object from 100% to 2, while it still grasped some object in 31%. Pick *Ladder* to see success fall as placements vary more, for SmolVLA and π0.5. Its decomposed measures play the part of this project's outcome stages, though its pairings are about which object to pick, not where to put it.

<!-- include: fragments/related/related-goals/gembench-levels.html -->

<a href="#fig-gembench-levels">Figure 8</a> shows the same ordering in another benchmark: every method does best on level 1, seen objects in new places, and five of the six score at most 0.3% on long-horizon tasks. Neither level 1 nor level 3 names a goal by a number.

<div class="dc-list">
<article class="dc-card" id="work-brittle-grounding">
<p class="dc-when"><time datetime="2026">2026</time><span>Emukpere and others</span></p>
<div class="dc-body">
<h3>Robust skills, brittle grounding: restricted generalisation in multi-object picking</h3>
<p class="dc-src">David Emukpere, Romain Deffayet, Jean-Michel Renders · arXiv non-exclusive licence</p>
<p><span class="dc-k">What it is</span> A simulated picking study (ManiSkill) that raises placement variability step by step and leaves some object–location pairings out of training; for SmolVLA and π0.5 the manipulation stays more reliable than following the instruction.</p>
<p><span class="dc-k">Claim</span> Reach "is perfect on in-distribution pairings but collapses on held-out ones"; the policies "struggle with compositional generalization once positional shortcuts are removed" (Section 4.2; Tables 2 and 3, <a href="#fig-brittle-grounding">Figure 7</a>).</p>
<p><span class="dc-k">For this project</span> The same split as in the records: Isaac 0.5 Expert picked up the right vial in 41 of 42 rollouts, while none of the 20 asked for slot 4 or 5 ended in the asked slot.</p>
<p class="dc-links"><a href="https://arxiv.org/abs/2602.24143">Paper, arXiv:2602.24143</a> · <a href="related-work-record.html#robust-skills-brittle-grounding-emukpere-and-others-2026">record entry</a></p>
</div>
</article>
<article class="dc-card" id="work-gembench">
<p class="dc-when"><time datetime="2024">2024</time><span>Garcia and others</span></p>
<div class="dc-body">
<h3>GemBench: generalisable vision-language manipulation, a benchmark and an LLM-guided 3D policy</h3>
<p class="dc-src">Ricardo Garcia, Shizhe Chen, Cordelia Schmid · ICRA 2025 · arXiv non-exclusive licence</p>
<p><span class="dc-k">What it is</span> A simulated benchmark with seven action primitives and four levels of generalisation, and the 3D policies 3D-LOTUS and 3D-LOTUS++.</p>
<p><span class="dc-k">Claim</span> Level 1 places the 16 training tasks' objects anew in the workspace; level 3 includes new compositions, such as opening the middle drawer after training on the bottom one (Section III-B; Table III, <a href="#fig-gembench-levels">Figure 8</a>).</p>
<p><span class="dc-k">For this project</span> Level 1 moves seen objects to new places and level 3 asks for new combinations of known parts; neither names a goal by a number. The per-task result for the middle drawer was not read.</p>
<p class="dc-links"><a href="https://arxiv.org/abs/2410.01345">Paper, arXiv:2410.01345</a> · <a href="related-work-record.html#gembench-garcia-and-others-2024">record entry</a></p>
</div>
</article>
</div>

</section>

<section class="card" id="between-trained-positions">

## Between trained positions, a policy may fall back on the nearest one it learned

<p class="bs-lead">The closest published task to the vial racks, a rack of identical holes, shows a flow-matching policy falling from 83% to 18% at holes it was never shown, and a lookup-table reading fits the Isaac models putting vials asked for slots 4 and 5 at slot 3.</p>

<!-- include: fragments/related/related-goals/bfp-holes.html -->

<a href="#fig-bfp-holes">Figure 9</a> is the Bilinear Flow Policy's real-hardware result. On InsertPipette the plain flow policy succeeds 83 ±7% at the demonstrated holes and 18 ±4% at the others; BFP, which models an unseen goal as a trained "anchor" plus a residual, reaches 50 ±5%. Its goal is a hole's coordinate, its untrained holes lie outside the trained block, and it uses a Kinova arm with end-effector actions; slots 2, 4 and 5 lie between trained slots and are named by a word.

<figure class="rw-orig" id="fig-bfp-tray">
<img src="../topics/related/related-goals/media/bfp-figure-9.webp" width="1200" height="827" loading="lazy" alt="The 4 by 8 test-tube tray of the InsertPipette task, each hole marked by whether insertion there succeeded or failed, for the methods compared.">
<figcaption><b>Figure 10.</b> InsertPipette's successes and failures at each hole of the 4 × 8 test-tube tray; the paper's caption says generalisation to the unseen holes is substantially improved with BFP. <span class="rw-credit">Figure 9 from Wonsuhk Jung, Sundhar Vinodh Sangeetha, Chen Xu, Abhishek Gupta, Masha Itkina, Shreyas Kousik, Haruki Nishimura, “Bilinear Flow Policy: Distributional Extrapolation for Goal-Conditioned Visuomotor Imitation” (2026), <a href="https://arxiv.org/abs/2610.05765">arXiv:2610.05765</a>, licensed <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>; drawn from the paper's SVG, resized.</span></figcaption>
</figure>

<a href="#fig-bfp-tray">Figure 10</a> is the paper's own map of the rack, hole by hole: the picture to hold beside this project's slot charts.

<figure class="rw-orig" id="fig-lookup-cups">
<img src="../topics/related/related-goals/media/lookup-figure-3.webp" width="1000" height="568" loading="lazy" alt="Panels of the cup-placement test scenes: in-distribution tests, an interpolation test with the cup between training positions, the cup moved step by step to new positions, and scenes with distractors.">
<figcaption><b>Figure 11.</b> The lookup-table study's test scenes: the cup at trained positions, between them (the interpolation test), moved step by step to new positions, and with distractors. <span class="rw-credit">Figure 3 from Chengyang He, Xu Liu, Gadiel Sznaier Camps, Guillaume Sartoretti, Mac Schwager, “Demystifying Diffusion Policies: Action Memorization and Simple Lookup Table Alternatives” (2025), <a href="https://arxiv.org/abs/2505.05787">arXiv:2505.05787</a>, licensed <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>; resized.</span></figcaption>
</figure>

<a href="#fig-lookup-cups">Figure 11</a> shows the one published test with the goal between trained positions. There the Diffusion Policy re-ran the trajectory of one of the nearest training positions. Asked for slot 4 or 5, between the trained slots 3 and 6, both Isaac models mostly put the vial at slot 3 and never at slot 5, as a policy that recalls the nearest trained release would; whether they do recall was not tested, and the study's policy is a Diffusion Policy trained on 30 demonstrations, not a large pretrained model.

<div class="dc-list">
<article class="dc-card" id="work-lookup-tables">
<p class="dc-when"><time datetime="2025">2025</time><span>He and others</span></p>
<div class="dc-body">
<h3>Diffusion policies as action lookup tables</h3>
<p class="dc-src">Chengyang He, Xu Liu, Gadiel Sznaier Camps, Guillaume Sartoretti, Mac Schwager · CC BY 4.0</p>
<p><span class="dc-k">What it is</span> Argues that with sparse data "diffusion policies essentially memorize an action lookup table", finding the closest training image and recalling its actions, and proposes an explicit Action Lookup Table policy.</p>
<p><span class="dc-k">Claim</span> With the cup between training positions, the policy's trajectory "closely matches one of the four corresponding nearest-neighbor training trajectories" (Section 3.4; <a href="#fig-lookup-cups">Figure 11</a>). Its results table records pass or fail with ticks, so no numbers were copied.</p>
<p><span class="dc-k">For this project</span> One reading of the held-out slots, not tested. The owner ruled out a table of release poses per slot number as not generalisation; the paper's point is that a policy can behave like a lookup table without being built as one.</p>
<p class="dc-links"><a href="https://arxiv.org/abs/2505.05787">Paper, arXiv:2505.05787</a> · <a href="related-work-record.html#diffusion-policies-as-action-lookup-tables-he-and-others-2025">record entry</a></p>
</div>
</article>
<article class="dc-card" id="work-bilinear-flow-policy">
<p class="dc-when"><time datetime="2026">2026</time><span>Jung and others</span></p>
<div class="dc-body">
<h3>Bilinear Flow Policy: distributional extrapolation for goal-conditioned imitation</h3>
<p class="dc-src">Wonsuhk Jung, Sundhar Vinodh Sangeetha, Chen Xu, Abhishek Gupta, Masha Itkina, Shreyas Kousik, Haruki Nishimura · CC BY 4.0</p>
<p><span class="dc-k">What it is</span> Goal-conditioned imitation with flow matching "often fails when goals lie outside the demonstration support"; BFP retrieves a training example as an anchor and models the unseen goal as the anchor plus a residual.</p>
<p><span class="dc-k">Claim</span> On InsertPipette, a 4 × 8 rack with 36 mm pitch, 133 demonstrations over 10 holes in a 2 × 5 region, the other 22 holes tried 5 times each (Appendix A; Table 2, <a href="#fig-bfp-holes">Figure 9</a>; Figure 9, <a href="#fig-bfp-tray">Figure 10</a>).</p>
<p><span class="dc-k">For this project</span> The published task closest to the vial racks. Turning the slot number into a target position before the model acts, close to what this paper gives its policy, was set aside by the owner on 27 November: "isnt that hardcoding?".</p>
<p class="dc-links"><a href="https://arxiv.org/abs/2610.05765">Paper, arXiv:2610.05765</a> · <a href="related-work-record.html#bilinear-flow-policy-jung-and-others-2026">record entry</a></p>
</div>
</article>
</div>

</section>

<section class="card" id="fixes">

## The fixes that work give the goal as a position or add demonstrations there, and the project's rules exclude both

<p class="bs-lead">A policy given a drawn path reaches unseen tasks that language-conditioned policies miss, and demonstrations at new targets lift LangGap from 0% to 90%; here the first was set aside as hardcoding and the second would end the held-out test.</p>

<!-- include: fragments/related/related-goals/rt-trajectory.html -->

<a href="#fig-rt-trajectory">Figure 12</a> shows RT-Trajectory's sketch-conditioned policy at 50% (2D) and 67% (2.5D) on seven unseen tasks, against 17%, 11% and 26% for RT-1, RT-2 and RT-1-goal. Its Restock Drawer task is to "Place objects into the desired position in the drawer"; here a person drawing the path would hand the policy the slot.

<!-- include: fragments/related/related-goals/fixes.html -->

<a href="#fig-fixes">Figure 13</a> pairs each kind of fix with the project's rule that excludes it. Giving the goal as a position (BFP, RT-Trajectory) is target-first, dropped on 27 November; adding demonstrations at the untried goals (LangGap, MimicGen, DemoGen) contradicts the held-out definition; and a table of release poses per slot was ruled out on 25 November ([what was decided about the held-out slots](results-record.html#what-was-decided-about-the-held-out-slots)).

<div class="dc-list">
<article class="dc-card" id="work-rt-trajectory">
<p class="dc-when"><time datetime="2023">2023</time><span>Gu and others</span></p>
<div class="dc-body">
<h3>RT-Trajectory: task generalisation through hindsight trajectory sketches</h3>
<p class="dc-src">Jiayuan Gu, Sean Kirmani, Paul Wohlhart and 14 others · arXiv non-exclusive licence</p>
<p><span class="dc-k">What it is</span> Conditions a policy on a rough sketch of the gripper's path drawn over the camera image, instead of on language, so that it can do new tasks whose motions it was not taught by name.</p>
<p><span class="dc-k">Claim</span> "The overall success rates of our methods, RT-Trajectory (2D) and RT-Trajectory (2.5D), are 50% and 67% respectively", far above RT-1, RT-2 and RT-1-Goal (Section 4.2; Table 4, <a href="#fig-rt-trajectory">Figure 12</a>).</p>
<p><span class="dc-k">For this project</span> A goal given as a drawn path reaches places that language-conditioned policies miss. Here the command is the only goal input, and the owner set aside giving the policy a target position before it acts.</p>
<p class="dc-links"><a href="https://arxiv.org/abs/2311.01977">Paper, arXiv:2311.01977</a> · <a href="related-work-record.html#rt-trajectory-gu-and-others-2023">record entry</a></p>
</div>
</article>
</div>

</section>

<section class="card" id="how-others-evaluate">

## How others evaluate: success defined in advance, and an interval rather than a single number

<p class="bs-lead">A best-practice study asks for written success criteria, an evaluator who did not design the behaviour, and intervals instead of point estimates; the project writes its outcome stages down and scores from the operator's notes, but its scores rest on a few rollouts per slot and carry no interval.</p>

<!-- include: fragments/related/related-goals/trial-counts.html -->

<a href="#fig-trial-counts">Figure 14</a> sets the counts behind the papers' numbers beside Plain Bagel's rollouts at each rack slot: the papers run 10 to 260 trials per cell, Plain Bagel 3 to 10 per slot. Pick *Up to 20* to read the small counts: at the held-out slots it is 3 or 5 rollouts each. A run's score is the mean over slots of these shares, the point estimate the study warns about. MolmoAct2's partial credit for reaching, picking up and placing, with 15 trials per task, is the closest published counterpart of the three outcome stages ([how others evaluate](related-work-record.html#how-others-evaluate)).

<div class="dc-list">
<article class="dc-card" id="work-evaluation-best-practices">
<p class="dc-when"><time datetime="2024">2024</time><span>Kress-Gazit and others</span></p>
<div class="dc-body">
<h3>Robot learning as an empirical science: best practices for policy evaluation</h3>
<p class="dc-src">Hadas Kress-Gazit, Kunimatsu Hashimoto, Naveen Kuppuswamy, Paarth Shah, Phoebe Horgan, Gordon Richardson, Siyuan Feng, Benjamin Burchfiel · CC BY 4.0</p>
<p><span class="dc-k">What it is</span> Argues that papers often report a success rate with little information on the number of runs, the starting conditions and the success criteria, and proposes reporting conditions, several metrics beside success, statistical analysis and a description of the failure modes.</p>
<p><span class="dc-k">Claim</span> Success needs "a clear, detailed, and unambiguous definition" (Section 2.1), written ahead of time, by the behaviour's designer but not evaluated by them (Section 2.3); "Providing a point estimate for success and performance metrics can be misleading", so results get intervals, bounds or a Bayesian analysis (Section 4.2).</p>
<p><span class="dc-k">For this project</span> The project writes its outcome stages down and keeps the operator's notes as the score; its run scores are point estimates over a few rollouts per slot, without intervals, which is the gap Section 4.2 names.</p>
<p class="dc-links"><a href="https://arxiv.org/abs/2409.09491">Paper, arXiv:2409.09491</a> · <a href="related-work-record.html#robot-learning-as-an-empirical-science-kress-gazit-and-others-2024">record entry</a></p>
</div>
</article>
</div>

</section>

<section class="card" id="what-this-means">

## What this means for this project

<p class="bs-lead">The held-out-slot failure is a known one: policies elsewhere fall at goals they were not shown and lean on the picture when it suffices. The papers explain it; the fixes they offer are the ones the project has ruled out, and none of their numbers can be set beside the project's score.</p>

<div class="bs-checks open-points">
<div class="bs-check"><span class="bs-badge bs-ok">Explains</span><b>The first destination failure, and its fix</b><p>Reading the destination off the picture is the shortcut of <a href="#fig-shortcut-fix">Figure 3</a>, and recording one layout with three destinations is the paper's bridge data. LIBERO-Plus and LangGap show the same blindness to the instruction in π0 and π0.5.</p></div>
<div class="bs-check"><span class="bs-badge bs-wait">Consistent, not tested</span><b>Why slots 4 and 5 go to slot 3</b><p>A policy that recalls the nearest trained release (<a href="#fig-lookup-cups">Figure 11</a>) would do what the Isaac models did. Whether they recall was not tested; only one published test sets the goal between trained positions.</p></div>
<div class="bs-check"><span class="bs-badge bs-off">Ruled out here</span><b>The published fixes</b><p>Goals given as positions and demonstrations at the untried goals both work in the papers (<a href="#fig-fixes">Figure 13</a>); the first was set aside as hardcoding and the second ends the held-out test. Neither is open here under the records' rules.</p></div>
</div>

Where the comparison is weak stays the frame for every chart above (<a href="#fig-comparison">Figure 2</a>): other robots, policies, goal forms and counts. The data methods that would add demonstrations are on [More data from few demonstrations](related-data.html); the models' own lineage is on [Policies that read commands](related-policies.html).

</section>
