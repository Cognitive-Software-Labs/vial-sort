+++
title = "More training data from few demonstrations"
brand_sub = "what each changes · new looks · new words · new motions · what it means"
description = "Image augmentation, generative augmentation, instruction augmentation and synthetic demonstrations: what each claims to fix, and what each would do to this project's held-out slots."
page_only = "explains the third group of the related-work record (docs/topics/related-work/related-work.md), more training data from few demonstrations; it adds nothing to the record"
components = ["toc", "nav", "filelinks", "vs-explore"]
page_css = ["build-sheet.css", "../site/assets/structure.css", "../site/assets/vs-figures.css", "../site/assets/overview.css", "../site/assets/related-work.css"]
toc = [["Overview", "#overview"], ["What each changes", "#what-each-changes"], ["New looks", "#new-looks"], ["New words", "#new-words"], ["New motions", "#new-motions"], ["What it means", "#what-this-means"]]
+++

# More training data from few demonstrations

<section class="card" id="overview">

<p class="opening-kind"><span class="opening-label">Related work · explanation</span><span class="opening-scope">Explains its record; adds no rule or result</span></p>

## More training data from few demonstrations <span class="opening-sub">— what each method adds, and what it does to the held-out slots</span>

<p class="bs-lead">Methods that change how demonstrations look help in new scenes and against distractors, not at new positions; rewording helps only when grounded in the scene; methods that make new motions do cover new positions, and so would end the held-out test.</p>

<p class="opening-records">Explains the <a href="related-work-record.html">related-work record</a>; adds nothing to it. It covers its third group, <a href="related-work-record.html#more-training-data-from-few-demonstrations">more training data from few demonstrations</a>. The records hold no finding of this project about generative augmentation, video-model augmentation or synthetic demonstrations, and this page states none.</p>

<ol class="opening-plan" start="2" aria-label="Chapters of this page">
<li><a href="#what-each-changes">What each changes</a></li>
<li><a href="#new-looks">New looks</a></li>
<li><a href="#new-words">New words</a></li>
<li><a href="#new-motions">New motions</a></li>
<li><a href="#what-this-means">What it means</a></li>
</ol>

</section>

<section class="card" id="what-each-changes">

## Three methods change how the data look, one changes the words, two make new motions, and only those two reach slots 2, 4 and 5

<p class="bs-lead">An appearance method keeps every recorded action, so the data still end at the trained slots; a method that makes new motions would put demonstrations at slots 2, 4 and 5, and a slot with demonstrations is no longer held out.</p>

<!-- include: fragments/related/related-data/data-works.html -->

<a href="#fig-data-works">Figure 1</a> lists the six works; four carry numbers.

<!-- include: fragments/related/related-data/what-changes.html -->

<a href="#fig-what-changes">Figure 2</a> takes one demonstration apart into its camera images, its command and its actions, and shows what each method changes. Press *New looks keep the held-out slots* and then *New motions end them*: that is the record's reading of what the authors state, not a measurement. *This project's data* shows what the records already hold: colour jitter, sharpness and a small shift and rotation of each image for every π0.5 and Isaac run, the operator-free start, and the decision that the next demonstrations each get a different wording ([more training data](related-work-record.html#more-training-data-from-few-demonstrations)).

</section>

<section class="card" id="new-looks">

## New looks help in new scenes and against distractors, not at new positions

<p class="bs-lead">RoboEngine lifts success in six unseen scenes from 15.6% to 60.9%, and Augmentron, on π0.5 in LeRobot like this project, lifts pooled success with distractors from 18.0 to 45.3; both say, or show, that this is visual, not spatial, generalisation.</p>

<!-- include: fragments/related/related-data/roboengine-scenes.html -->

<a href="#fig-roboengine-scenes">Figure 3</a> shows every augmentation beating none in new scenes, and RoboEngine's own most of all. Its authors write that it targets "visual generalization, not spatial generalization": new tables and backgrounds, not new positions such as the held-out slots.

<figure class="rw-orig" id="fig-roboengine-augmentations">
<img src="../topics/related/related-data/media/roboengine-figure-4.webp" width="1400" height="733" loading="lazy" alt="Two parts: the same robot scene augmented by several methods, and the six real evaluation scenes, each visually different from the scene the data were collected in.">
<figcaption><b>Figure 4.</b> (a) The same scene as each augmentation method renders it; (b) the six real scenes the policies were tested in, each different from the one the data came from. <span class="rw-credit">Fig. 4 from Chengbo Yuan, Suraj Joshi, Shaoting Zhu, Hang Su, Hang Zhao, Yang Gao, “RoboEngine: Plug-and-Play Robot Data Augmentation with Semantic Robot Segmentation and Background Generation” (2025), <a href="https://arxiv.org/abs/2503.18738">arXiv:2503.18738</a>, licensed <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>; resized.</span></figcaption>
</figure>

<a href="#fig-roboengine-augmentations">Figure 4</a> shows what such augmentation changes: the background and the table, never where the robot goes.

<!-- include: fragments/related/related-data/augmentron-recipes.html -->

<a href="#fig-augmentron-recipes">Figure 5</a> is the closest setting to this project's π0.5 runs: the same family, library and kind of cameras. Replacing half the real data with augmented views, at the same volume and steps, raised pooled success in all three conditions, most with distractors. Pick *In distribution* and *Cup*: its one placement task, the cup on a saucer, fell from 86 to 72 with augmentation, one task with 50 rollouts per cell.

<div class="dc-list">
<article class="dc-card" id="work-rosie">
<p class="dc-when"><time datetime="2023">2023</time><span>Yu and others</span></p>
<div class="dc-body">
<h3>ROSIE: scaling robot learning with semantically imagined experience</h3>
<p class="dc-src">Tianhe Yu, Ted Xiao, Austin Stone and 10 others · arXiv non-exclusive licence</p>
<p><span class="dc-k">What it is</span> Uses text-to-image diffusion models to paint unseen objects, backgrounds and distractors into existing robot data; policies trained on it handle new objects and are more robust to distractors.</p>
<p><span class="dc-k">Claim</span> "we only augment the appearance of the objects and scenes, and do not generate new motions" (Section 7).</p>
<p><span class="dc-k">For this project</span> Its target is appearance. Appearance did vary in the first 100 demonstrations, the light fading and the bin moving between sittings; the held-out slots it leaves as they are.</p>
<p class="dc-links"><a href="https://arxiv.org/abs/2302.11550">Paper, arXiv:2302.11550</a> · <a href="related-work-record.html#rosie-yu-and-others-2023">record entry</a></p>
</div>
</article>
<article class="dc-card" id="work-roboengine">
<p class="dc-when"><time datetime="2025">2025</time><span>Yuan and others</span></p>
<div class="dc-body">
<h3>RoboEngine: plug-and-play robot data augmentation</h3>
<p class="dc-src">Chengbo Yuan, Suraj Joshi, Shaoting Zhu, Hang Su, Hang Zhao, Yang Gao · CC BY 4.0</p>
<p><span class="dc-k">What it is</span> A toolkit that segments the robot and generates new backgrounds; from demonstrations in one scene, policies generalise to six new scenes, more than 200% better than without augmentation.</p>
<p><span class="dc-k">Claim</span> "our project focuses on solving visual generalization, not spatial generalization" (Section IV-C); Table II, <a href="#fig-roboengine-scenes">Figure 3</a>.</p>
<p><span class="dc-k">For this project</span> A method for new tables and backgrounds; by its authors' own statement not a method for new positions such as the held-out slots.</p>
<p class="dc-links"><a href="https://arxiv.org/abs/2503.18738">Paper, arXiv:2503.18738</a> · <a href="related-work-record.html#roboengine-yuan-and-others-2025">record entry</a></p>
</div>
</article>
<article class="dc-card" id="work-augmentron">
<p class="dc-when"><time datetime="2026">2026</time><span>Tandon and others</span></p>
<div class="dc-body">
<h3>Augmentron: scalable multi-view visual augmentation for robot learning</h3>
<p class="dc-src">Tanay Tandon, Aseem Doriwala, Jade Choghari, Catherine Weaver, Pragna Mannam · 8th Robot Learning Workshop at NeurIPS 2026 · CC BY 4.0</p>
<p><span class="dc-k">What it is</span> Builds reusable scene representations and renders them through the recorded camera poses, so augmented views agree across cameras and over time, while keeping the robot state, actions, language labels and timing.</p>
<p><span class="dc-k">Claim</span> All policies are π0.5 fine-tuned with LeRobot on 1,793 demonstrations; half the real data replaced by augmented data, same volume, 30,000 steps, raises pooled success in all three conditions (Section 5.1; Table 1, <a href="#fig-augmentron-recipes">Figure 5</a>).</p>
<p><span class="dc-k">For this project</span> The same family, library and kind of cameras as the π0.5 runs here. Its gains are against distractors and new surfaces, not new goal positions.</p>
<p class="dc-links"><a href="https://arxiv.org/abs/2611.09145">Paper, arXiv:2611.09145</a> · <a href="related-work-record.html#augmentron-tandon-and-others-2026">record entry</a></p>
</div>
</article>
</div>

</section>

<section class="card" id="new-words">

## Rewording the commands helps only when the new words are grounded in the scene

<p class="bs-lead">In DIAL, rewordings made without looking at the scene did worse than none on spatial and rephrased instructions, while relabelling grounded in the images lifted overall success from 42.5% to 60.0%.</p>

<!-- include: fragments/related/related-data/dial-rewording.html -->

<a href="#fig-dial-rewording">Figure 6</a> shows it: on spatial instructions, none scores 46.0%, synonyms and language-model proposals 28.0%, DIAL 68.0%. Here the owner decided that the next demonstrations each get a different wording of the command; the first 100 had many wordings, and the models trained on them had not learned to read the numbers. DIAL's instructions name objects and relations, not slot numbers, and its robot is a mobile manipulator.

<div class="dc-list">
<article class="dc-card" id="work-dial">
<p class="dc-when"><time datetime="2022">2022</time><span>Xiao and others</span></p>
<div class="dc-body">
<h3>DIAL: robotic skill acquisition through instruction augmentation with vision-language models</h3>
<p class="dc-src">Ted Xiao, Harris Chan, Pierre Sermanet, Ayzaan Wahid, Anthony Brohan, Karol Hausman, Sergey Levine, Jonathan Tompson · RSS 2023 · arXiv non-exclusive licence</p>
<p><span class="dc-k">What it is</span> Data-driven Instruction Augmentation for Language-conditioned control: a fine-tuned CLIP labels existing demonstrations with new instructions, alternative phrasings and spatial descriptions.</p>
<p><span class="dc-k">Claim</span> Instruction augmentation "without visual grounding resulted in worse performance compared to the no instruction augmentation" on spatial and rephrased tasks (Section V-B; Table III, <a href="#fig-dial-rewording">Figure 6</a>).</p>
<p><span class="dc-k">For this project</span> Rewordings made without looking at the scene did worse than no rewording; its instructions name objects and relations, not slot numbers.</p>
<p class="dc-links"><a href="https://arxiv.org/abs/2211.11736">Paper, arXiv:2211.11736</a> · <a href="related-work-record.html#dial-xiao-and-others-2022">record entry</a></p>
</div>
</article>
</div>

</section>

<section class="card" id="new-motions">

## Generating new motions covers new positions, and would end the held-out test

<p class="bs-lead">DemoGen's generated demonstrations took real-world success from 11.0% to 74.6% at new object positions, consistent with its finding that a policy works near where its demonstrations were; used at slots 2, 4 and 5, such methods would make them trained slots.</p>

<!-- include: fragments/related/related-data/demogen-tasks.html -->

<a href="#fig-demogen-tasks">Figure 7</a> shows the source policy failing across all eight real tasks and DemoGen's succeeding on most. The paper's account: a policy's effective range is roughly the union of the areas around the demonstrated placements, which is consistent with this project's trained slots being reached far more often than the held-out ones, though DemoGen uses point clouds and 3D Diffusion Policy. MimicGen needs end-effector pose actions and object pose estimates; the models here output joint targets, and the records describe no pose estimates on this rig.

<div class="dc-list">
<article class="dc-card" id="work-mimicgen">
<p class="dc-when"><time datetime="2023">2023</time><span>Mandlekar and others</span></p>
<div class="dc-body">
<h3>MimicGen: a data generation system for scalable robot learning from human demonstrations</h3>
<p class="dc-src">Ajay Mandlekar, Soroush Nasiriany, Bowen Wen, Iretiayo Akinola, Yashraj Narang, Linxi Fan, Yuke Zhu, Dieter Fox · CoRL 2023 · arXiv non-exclusive licence</p>
<p><span class="dc-k">What it is</span> Generates over 50,000 demonstrations across 18 tasks from about 200 human ones, by adapting object-centric pieces of human demonstrations to new scenes.</p>
<p><span class="dc-k">Claim</span> Each piece moves as a sequence of end-effector poses relative to its object, assuming a "delta end effector pose action space" (Section 3) and object pose estimates (Section 7); on a real arm, 10 source demonstrations in narrow regions gave 100 or 200 over large regions (Section 6.4).</p>
<p><span class="dc-k">For this project</span> A way to cover new positions with demonstrations. It would need end-effector actions and pose estimates, and used at slots 2, 4 and 5 it ends the held-out test.</p>
<p class="dc-links"><a href="https://arxiv.org/abs/2310.17596">Paper, arXiv:2310.17596</a> · <a href="related-work-record.html#mimicgen-mandlekar-and-others-2023">record entry</a></p>
</div>
</article>
<article class="dc-card" id="work-demogen">
<p class="dc-when"><time datetime="2025">2025</time><span>Xue and others</span></p>
<div class="dc-body">
<h3>DemoGen: synthetic demonstration generation for data-efficient visuomotor policy learning</h3>
<p class="dc-src">Zhengrong Xue, Shuying Deng, Zhenyang Chen, Yixuan Wang, Zhecheng Yuan, Huazhe Xu · arXiv non-exclusive licence</p>
<p><span class="dc-k">What it is</span> From one human demonstration per task, generates demonstrations at new object configurations by adapting the action trajectory and editing 3D point clouds.</p>
<p><span class="dc-k">Claim</span> "the effective range can be approximated by the union of the areas surrounding the demonstrated object placements", and it shrinks as the task needs more precision (Section III-A); Table III, <a href="#fig-demogen-tasks">Figure 7</a>.</p>
<p><span class="dc-k">For this project</span> Consistent with the main finding, trained destinations reached far more often than held-out ones; its fix makes demonstrations at the new positions.</p>
<p class="dc-links"><a href="https://arxiv.org/abs/2502.16932">Paper, arXiv:2502.16932</a> · <a href="related-work-record.html#demogen-xue-and-others-2025">record entry</a></p>
</div>
</article>
</div>

</section>

<section class="card" id="what-this-means">

## What this means for this project

<p class="bs-lead">The kinds of added data that keep the actions aim at new looks and wordings and leave slots 2, 4 and 5 without a demonstration; the kinds that add motions there would end the held-out test by definition.</p>

<div class="bs-checks open-points">
<div class="bs-check"><span class="bs-badge bs-ok">Fits the project</span><b>Appearance and grounded rewording</b><p>Augmentron's setting is the π0.5 runs' own, and its gains are against distractors and new surfaces (<a href="#fig-augmentron-recipes">Figure 5</a>). DIAL warns that rewording without the scene can hurt (<a href="#fig-dial-rewording">Figure 6</a>).</p></div>
<div class="bs-check"><span class="bs-badge bs-wait">Not the held-out slots</span><b>What appearance cannot do</b><p>The three appearance methods keep every recorded action, so the data still hold no demonstration that ends at slot 2, 4 or 5 (<a href="#fig-what-changes">Figure 2</a>).</p></div>
<div class="bs-check"><span class="bs-badge bs-off">Ends the test</span><b>New motions</b><p>MimicGen and DemoGen would put demonstrations at slots 2, 4 and 5 (<a href="#fig-demogen-tasks">Figure 7</a>), and a slot with demonstrations is no longer held out in the records' sense.</p></div>
</div>

Why the held-out slots fail in the first place, and the fixes others tried, are on [Goals never shown](related-goals.html); the models these methods would train are on [Policies that read commands](related-policies.html).

</section>
