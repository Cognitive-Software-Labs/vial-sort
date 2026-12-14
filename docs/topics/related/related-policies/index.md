+++
title = "Robot policies that read commands"
brand_sub = "lineage · π0.5 and its parts · Isaac and FLUX · chunks · library and arm · what it means"
description = "The published models, methods, library and arm behind this project's models: where each model comes from, what each paper claims and how the project uses it."
page_only = "explains the first group of the related-work record (docs/topics/related-work/related-work.md), robot policies that read commands; it adds nothing to the record"
components = ["toc", "nav", "filelinks", "vs-explore"]
page_css = ["build-sheet.css", "../site/assets/structure.css", "../site/assets/vs-figures.css", "../site/assets/overview.css", "../site/assets/related-work.css"]
toc = [["Overview", "#overview"], ["Lineage", "#lineage"], ["π0.5 and its parts", "#pi05-and-its-parts"], ["Isaac and FLUX", "#isaac-and-flux"], ["Chunks", "#chunks"], ["Library and arm", "#library-and-arm"], ["What it means", "#what-this-means"]]
+++

# Robot policies that read commands

<section class="card" id="overview">

<p class="opening-kind"><span class="opening-label">Related work · explanation</span><span class="opening-scope">Explains its record; adds no rule or result</span></p>

## Robot policies that read commands <span class="opening-sub">— where this project's models come from</span>

<p class="bs-lead">Every model here is a fine-tune of a published model: the π0.5 runs of π0.5, built on π0 and PaliGemma; the two Isaac runs of an Isaac 0.5 checkpoint trained on MolmoAct2's SO-100/101 data; the FLUX runs of FLUX 3 Action, as LoRA fine-tunes. The papers explain the parts and how they run; their numbers come from other robots and tasks.</p>

<p class="opening-records">Explains the <a href="related-work-record.html">related-work record</a>; adds nothing to it. It covers its first group, <a href="related-work-record.html#robot-policies-that-read-commands">robot policies that read commands</a>. Every work was opened at its source on 13 December 2026; a number quoted is the authors' own, and none was reproduced here.</p>

<ol class="opening-plan" start="2" aria-label="Chapters of this page">
<li><a href="#lineage">Lineage</a></li>
<li><a href="#pi05-and-its-parts">π0.5 and its parts</a></li>
<li><a href="#isaac-and-flux">Isaac and FLUX</a></li>
<li><a href="#chunks">Chunks</a></li>
<li><a href="#library-and-arm">Library and arm</a></li>
<li><a href="#what-this-means">What it means</a></li>
</ol>

</section>

<section class="card" id="lineage">
<span id="the-starting-checkpoints"></span>

## Every model here starts from a public checkpoint of a published model

<p class="bs-lead">Three lines lead to this project's models: PaliGemma, π0 and π0.5 to the π0.5 runs; Isaac 0.5 and MolmoAct2's data to the two Isaac runs; FLUX 3 Action to the two FLUX runs.</p>

<!-- include: fragments/related/related-policies/lineage.html -->

<a href="#fig-lineage">Figure 1</a> follows each line from the published model to the public checkpoint the models record names and on to this project's models. Click a box to read what the record found there. Two parts were not fully read: the card of `lerobot/pi05_base` does not say how its weights relate to Physical Intelligence's own checkpoints, and both FLUX 3 Action cards are gated, so only their public metadata was read ([the starting checkpoints](related-work-record.html#the-starting-checkpoints)).

<!-- include: fragments/related/related-policies/policies-works.html -->

<a href="#fig-policies-works">Figure 2</a> lists the fifteen works of this page. Pick one to see its card; the three with a teal mark, MolmoAct2, real-time chunking and LeRobot, carry numbers, and their charts stand in the chapters below.

</section>

<section class="card" id="pi05-and-its-parts">

## <span class="nocase">π0.5</span> is a vision-language model with a flow-matching action expert, and here every part of it trains

<p class="bs-lead">π0.5 joins PaliGemma to an action expert trained by flow matching, pre-trained with FAST tokens; the runs here fine-tune all of it on the flow-matching loss alone, the recipe that knowledge insulation says can cost language following.</p>

<!-- include: fragments/related/related-policies/recipes.html -->

<a href="#fig-recipes">Figure 3</a> sets the recipes side by side. In the π0 recipe, in Isaac 0.5's own default and in the π0.5 runs here, the action expert's gradients reach the backbone; knowledge insulation stops them and teaches the backbone with discrete action tokens instead; the Isaac runs here freeze the backbone altogether. Whether this matters for the held-out slots was not tested.

<figure class="rw-orig" id="fig-paligemma-architecture">
<img src="../topics/related/related-policies/media/paligemma-figure-1.webp" width="1200" height="599" loading="lazy" alt="PaliGemma's architecture as the paper draws it: a SigLIP image encoder whose output feeds into a Gemma decoder language model, together with the text prompt.">
<figcaption><b>Figure 4.</b> PaliGemma's architecture: a SigLIP image encoder feeds into a Gemma decoder language model. In every π0.5 model here this is the part that reads the camera images and the command. <span class="rw-credit">Figure 1 from Lucas Beyer, Andreas Steiner, André Susano Pinto and 32 others, “PaliGemma: A versatile 3B VLM for transfer” (2024), <a href="https://arxiv.org/abs/2407.07726">arXiv:2407.07726</a>, licensed <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>; drawn from the paper's SVG, resized.</span></figcaption>
</figure>

<figure class="rw-orig" id="fig-fast-tokens">
<img src="../topics/related/related-policies/media/fast-figure-4.webp" width="1300" height="474" loading="lazy" alt="The FAST tokenization pipeline as the paper draws it: a normalized chunk of actions goes through a discrete cosine transform, the coefficients are quantized, and byte-pair encoding compresses them into action tokens.">
<figcaption><b>Figure 5.</b> How FAST turns a normalised chunk of actions into tokens: a discrete cosine transform, quantisation, then byte-pair encoding. π0.5 is pre-trained on these tokens; the runs here do not use them. <span class="rw-credit">Fig. 4 from Karl Pertsch, Kyle Stachowicz, Brian Ichter, Danny Driess, Suraj Nair, Quan Vuong, Oier Mees, Chelsea Finn, Sergey Levine, “FAST: Efficient Action Tokenization for Vision-Language-Action Models” (2025), <a href="https://arxiv.org/abs/2501.09747">arXiv:2501.09747</a>, licensed <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>; drawn from the paper's SVG, resized.</span></figcaption>
</figure>

<a href="#fig-paligemma-architecture">Figure 4</a> is the vision-language half of every π0.5 model here, and <a href="#fig-fast-tokens">Figure 5</a> the tokenizer of π0.5's pre-training. Both papers normalise actions by the 1% and 99% quantiles of each dimension, the normalisation whose widened gripper range broke Mango Lassi ([π0.5](related-work-record.html#pi05-physical-intelligence-2025)).

<div class="dc-list">
<article class="dc-card" id="work-pi0">
<p class="dc-when"><time datetime="2024">2024</time><span>Physical Intelligence</span></p>
<div class="dc-body">
<h3>π0: a vision-language-action flow model</h3>
<p class="dc-src">Kevin Black, Noah Brown, Danny Driess and 21 others · RSS 2025 · arXiv non-exclusive licence</p>
<p><span class="dc-k">What it is</span> A generalist robot policy built on PaliGemma, with a separate action expert that produces continuous actions by flow matching, trained on a mixture of robots and then fine-tuned for hard tasks.</p>
<p><span class="dc-k">Claim</span> It predicts a chunk of future actions, 50 for their tasks, and the action expert is a second set of weights for the robot's inputs and outputs (Section IV).</p>
<p class="dc-words"><span class="dc-k">Used here</span> π0 was one of the August policies. π0.5 is "a new model based on π0", so the backbone with a flow-matching action expert and chunks of 50 carry over to every π0.5 model here.</p>
<p class="dc-links"><a href="https://arxiv.org/abs/2410.24164">Paper, arXiv:2410.24164</a> · <a href="related-work-record.html#pi0-physical-intelligence-2024">record entry</a></p>
</div>
</article>
<article class="dc-card" id="work-pi05">
<p class="dc-when"><time datetime="2025">2025</time><span>Physical Intelligence</span></p>
<div class="dc-body">
<h3>π0.5: a vision-language-action model with open-world generalisation</h3>
<p class="dc-src">Physical Intelligence, Kevin Black, Noah Brown and 33 others · arXiv non-exclusive licence</p>
<p><span class="dc-k">What it is</span> A model based on π0, co-trained on data from several robots, high-level subtask prediction and web data, that cleans kitchens and bedrooms in homes not in its training data.</p>
<p><span class="dc-k">Claim</span> Pre-training represents actions as FAST tokens and post-training adds the flow-matching action expert (Fig. 3, Section IV-B). Keeping web data is "important for out-of-distribution (OOD) performance in particular" when following language about unseen object categories (Section V-C, Figure 11).</p>
<p class="dc-words"><span class="dc-k">Used here</span> <code>lerobot/pi05_base</code> is the start of Spicy Chicken, Mango Rice and Plain Bagel, trained as a full fine-tune; the quantile normalisation is the paper's, a widened gripper quantile broke Mango Lassi, and the fix pins the quantiles.</p>
<p><span class="dc-k">For this project</span> The runs train the continuous head without the FAST tokens, on this project's demonstrations only, so nothing like the paper's web-data co-training is kept. Its tests vary homes, scenes and object categories; a goal position named by a number and never demonstrated is not among them.</p>
<p class="dc-links"><a href="https://arxiv.org/abs/2504.16054">Paper, arXiv:2504.16054</a> · <a href="related-work-record.html#pi05-physical-intelligence-2025">record entry</a></p>
</div>
</article>
<article class="dc-card" id="work-paligemma">
<p class="dc-when"><time datetime="2024">2024</time><span>Google</span></p>
<div class="dc-body">
<h3>PaliGemma: a versatile 3B vision-language model for transfer</h3>
<p class="dc-src">Lucas Beyer, Andreas Steiner, André Susano Pinto and 32 others · CC BY 4.0</p>
<p><span class="dc-k">What it is</span> An open vision-language model of the SigLIP-So400m vision encoder and the Gemma-2B language model, trained to be a base that transfers well (<a href="#fig-paligemma-architecture">Figure 4</a>).</p>
<p class="dc-words"><span class="dc-k">Used here</span> <code>lerobot/pi05_base</code> names <code>google/paligemma-3b-pt-224</code> as its base; the full fine-tune trains its SigLIP vision tower too, and the cluster job loads PaliGemma's tokenizer.</p>
<p><span class="dc-k">For this project</span> The vision-language part of every π0.5 model here; the command is read through its tokenizer and language model.</p>
<p class="dc-links"><a href="https://arxiv.org/abs/2407.07726">Paper, arXiv:2407.07726</a> · <a href="related-work-record.html#paligemma-google-2024">record entry</a></p>
</div>
</article>
<article class="dc-card" id="work-fast">
<p class="dc-when"><time datetime="2025">2025</time><span>Physical Intelligence</span></p>
<div class="dc-body">
<h3>FAST: efficient action tokenization</h3>
<p class="dc-src">Karl Pertsch, Kyle Stachowicz, Brian Ichter, Danny Driess, Suraj Nair, Quan Vuong, Oier Mees, Chelsea Finn, Sergey Levine · CC BY 4.0</p>
<p><span class="dc-k">What it is</span> An action tokenizer built on the discrete cosine transform that lets autoregressive models learn dexterous, high-frequency tasks "where standard discretization methods fail completely" (<a href="#fig-fast-tokens">Figure 5</a>).</p>
<p><span class="dc-k">Claim</span> Actions are first normalised so that the 1st and 99th quantiles of each dimension map to −1 and 1: "We use quantiles to be robust to outlier actions" (Section V-B).</p>
<p class="dc-words"><span class="dc-k">Used here</span> Only indirectly: π0.5's pre-training uses FAST tokens and Isaac 0.5 emits them, while the runs here train the continuous heads. Its quantile normalisation is the one the π0.5 runs use.</p>
<p class="dc-links"><a href="https://arxiv.org/abs/2501.09747">Paper, arXiv:2501.09747</a> · <a href="related-work-record.html#fast-physical-intelligence-2025">record entry</a></p>
</div>
</article>
<article class="dc-card" id="work-flow-matching">
<p class="dc-when"><time datetime="2022">2022</time><span>Lipman and others</span></p>
<div class="dc-body">
<h3>Flow matching for generative modelling</h3>
<p class="dc-src">Yaron Lipman, Ricky T. Q. Chen, Heli Ben-Hamu, Maximilian Nickel, Matt Le · arXiv non-exclusive licence</p>
<p><span class="dc-k">What it is</span> A simulation-free way to train continuous normalising flows by regressing vector fields of fixed conditional probability paths, diffusion paths and optimal-transport paths among them.</p>
<p class="dc-words"><span class="dc-k">Used here</span> The training objective of the π0.5 action expert ("Training objective: flow matching", on the <code>lerobot/pi05_base</code> card) and of Isaac's Flow expert.</p>
<p><span class="dc-k">For this project</span> The kind of action head whose behaviour at untrained goals the Bilinear Flow Policy and the lookup-table study examine, on <a href="related-goals.html#between-trained-positions">Goals never shown</a>.</p>
<p class="dc-links"><a href="https://arxiv.org/abs/2210.02747">Paper, arXiv:2210.02747</a> · <a href="related-work-record.html#flow-matching-lipman-and-others-2022">record entry</a></p>
</div>
</article>
<article class="dc-card" id="work-knowledge-insulation">
<p class="dc-when"><time datetime="2025">2025</time><span>Physical Intelligence</span></p>
<div class="dc-body">
<h3>Knowledge insulation: train fast, run fast, generalise better</h3>
<p class="dc-src">Danny Driess, Jost Tobias Springenberg, Brian Ichter and 8 others · arXiv non-exclusive licence</p>
<p><span class="dc-k">What it is</span> A study of models with a continuous diffusion or flow-matching action expert, finding that adding such an expert naively harms both training speed and knowledge transfer, and a recipe that insulates the backbone.</p>
<p><span class="dc-k">Claim</span> In the π0 recipe "the gradients from the action expert degrade the pre-trained VLM backbone" (Section 2); discrete action tokens give the backbone "a substitute learning signal" instead (Sections 1 and 5.2; <a href="#fig-recipes">Figure 3</a>).</p>
<p class="dc-words"><span class="dc-k">Used here</span> No; the LeRobot π0.5 trains the action expert and the backbone together.</p>
<p><span class="dc-k">For this project</span> A reason, not tested here, why a full fine-tune of π0.5 on a few hundred demonstrations might lose language following; and the opposite choice to the Isaac runs, which train only the action expert.</p>
<p class="dc-links"><a href="https://arxiv.org/abs/2505.23705">Paper, arXiv:2505.23705</a> · <a href="related-work-record.html#knowledge-insulation-physical-intelligence-2025">record entry</a></p>
</div>
</article>
<article class="dc-card" id="work-gr00t-n1">
<p class="dc-when"><time datetime="2025">2025</time><span>NVIDIA</span></p>
<div class="dc-body">
<h3>GR00T N1: an open foundation model for humanoid robots</h3>
<p class="dc-src">NVIDIA: Johan Bjorck and 40 others, listed alphabetically · CC BY 4.0</p>
<p><span class="dc-k">What it is</span> A vision-language-action model with two systems: a vision-language module that reads the scene and the instruction, and a diffusion transformer that generates the motor actions, trained on robot trajectories, human videos and synthetic data.</p>
<p><span class="dc-k">Claim</span> "GR00T N1 uses flow-matching (Lipman et al.) to learn action generation", its transformer cross-attending to the vision-language model's tokens (Section 2.1).</p>
<p class="dc-words"><span class="dc-k">Used here</span> The August GR00T N1.5, set up on the earlier rig and not carried through. This paper is N1; no paper on N1.5 was opened.</p>
<p><span class="dc-k">For this project</span> Another flow-matching action head, as in π0.5 and Isaac's Flow expert; no GR00T model was tested on the vial task.</p>
<p class="dc-links"><a href="https://arxiv.org/abs/2503.14734">Paper, arXiv:2503.14734</a> · <a href="related-work-record.html#gr00t-n1-nvidia-2025">record entry</a></p>
</div>
</article>
</div>

</section>

<section class="card" id="isaac-and-flux">

## Isaac 0.5 and FLUX 3 Action are far larger, and here only a small part of each trains

<p class="bs-lead">The Isaac runs train only the 0.58-billion-parameter action expert of a 36-billion-parameter model whose SO-100/101 checkpoint learned from MolmoAct2's community data; the FLUX runs train about 137 million parameters of a 7-billion-parameter model.</p>

<!-- include: fragments/related/related-policies/molmoact2-so100.html -->

<a href="#fig-molmoact2-so100">Figure 6</a> shows how far models on the same low-cost arm family get on simple tasks: averages of 2.3, 45.3 and 56.7 with partial credit. Pick a model to compare it with the grey ticks of the others. MolmoAct2's partial credit for reaching, picking up and placing is close to this project's three outcome stages, which is why it is shown; the numbers are on an SO-100 and set nothing for this project.

<figure class="rw-orig" id="fig-isaac-two-arms">
<img src="../topics/related/related-policies/media/isaac-figure-4.webp" width="664" height="310" loading="lazy" alt="Paired stills from two robot arms, a YAM arm and an SO-101, doing the same cup stack: the initial reach, an intermediate placement and the finished stack.">
<figcaption><b>Figure 7.</b> One Isaac 0.5 checkpoint doing the same cup stack on a YAM arm and on an SO-101: the reach, a placement and the finished stack. <span class="rw-credit">Figure 4 from Perceptron Team, “Isaac 0.5: Percepts Scale Control” (2026), <a href="https://arxiv.org/abs/2612.07098">arXiv:2612.07098</a>, licensed <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>; same size, re-encoded as WebP.</span></figcaption>
</figure>

<a href="#fig-isaac-two-arms">Figure 7</a> shows the SO-101 among the arms Isaac 0.5 was trained for. The paper's own default for adapting it is the full fine-tune; the runs here train only the action expert because training all 36 billion parameters needs more memory than the project's GPUs have, and whether that matters for the held-out slots was not tested.

<div class="dc-list">
<article class="dc-card" id="work-isaac">
<p class="dc-when"><time datetime="2026">2026</time><span>Perceptron</span></p>
<div class="dc-body">
<h3>Isaac 0.5: percepts scale control</h3>
<p class="dc-src">Perceptron Team · CC BY 4.0</p>
<p><span class="dc-k">What it is</span> A 36-billion-parameter open-weight model with one sparse backbone for video perception, embodied reasoning and robot control; it outputs language, FAST tokens, and continuous actions through a Flow expert, and is co-trained on up to a million hours of video.</p>
<p><span class="dc-k">Claim</span> The Flow expert is a 0.58B DiT run with 10 Euler updates (Section 6.7). Expert-only training and other restrictions "added recipe complexity without producing a better final policy" in their tests; end-to-end fine-tuning stays their default (Section 7.1). The SO-100/101 checkpoint predicts 60 steps of joint and gripper targets at 30 Hz (Section 7.2).</p>
<p class="dc-words"><span class="dc-k">Used here</span> Isaac 0.5 Expert and Isaac Apple start from <code>PerceptronAI/Isaac-0.5-SO100_101</code> and train only the action expert; on the arm they run in sync mode, 30 of each 60 actions.</p>
<p><span class="dc-k">For this project</span> The 0.58 and 36 billion of the models record match the paper. For both Isaac models, none of the 20 rollouts asked for slot 4 or 5 ended in the asked slot.</p>
<p class="dc-links"><a href="https://arxiv.org/abs/2612.07098">Paper, arXiv:2612.07098</a> · <a href="related-work-record.html#isaac-05-perceptron-2026">record entry</a></p>
</div>
</article>
<article class="dc-card" id="work-molmoact2">
<p class="dc-when"><time datetime="2026">2026</time><span>Allen Institute for AI</span></p>
<div class="dc-body">
<h3>MolmoAct2: action reasoning models for real-world deployment</h3>
<p class="dc-src">Haoquan Fang, Jiafei Duan, Donovan Clay and 26 others · arXiv non-exclusive licence</p>
<p><span class="dc-k">What it is</span> An open action reasoning model on a vision-language backbone for embodied reasoning, with a flow-matching action expert, released with three robot datasets, one for SO-100 and SO-101.</p>
<p><span class="dc-k">Claim</span> The SO-100/101 dataset is curated from 1,222 public LeRobot datasets of 377 users: 38,059 episodes, 19.8 million frames, about 184 hours (Section 3.2). On an SO-100, Table 7 (<a href="#fig-molmoact2-so100">Figure 6</a>).</p>
<p class="dc-words"><span class="dc-k">Used here</span> Its data, through Isaac: the Isaac SO-100/101 checkpoint was fine-tuned on this dataset, so the Isaac models start from community SO-100/101 data, not from any vial task. MolmoAct2 itself was planned and not trained.</p>
<p><span class="dc-k">For this project</span> Its partial credit for reaching, picking up and placing is close to this project's three outcome stages, with 15 trials per task.</p>
<p class="dc-links"><a href="https://arxiv.org/abs/2605.02881">Paper, arXiv:2605.02881</a> · <a href="related-work-record.html#molmoact2-allen-institute-for-ai-2026">record entry</a></p>
</div>
</article>
<article class="dc-card" id="work-flux-3-action">
<p class="dc-when"><time datetime="2026">2026</time><span>Black Forest Labs</span></p>
<div class="dc-body">
<h3>FLUX 3 Action: a 7B world action model for robot control</h3>
<p class="dc-src">Black Forest Labs · web report, September 2026, published with the weights · not an arXiv work; its page's terms were not read</p>
<p><span class="dc-k">What it is</span> An open-weight world action model derived from the FLUX 3 backbone and pretrained mostly on video, which predicts motor commands and their visual outcome together from camera images, joint positions and an instruction.</p>
<p><span class="dc-k">Claim</span> Action heads are added to the midtrain checkpoint, and the same fine-tuning recipe was applied to a small SO-101 dataset, shown in videos; no success counts for the SO-101 were read. "We observed EMA to be critical both for performance and for reliably comparing ablation sweeps" (EMA Analysis).</p>
<p class="dc-words"><span class="dc-k">Used here</span> Crispy Falafel and Sweet Corn, trained with <code>lab/training/flux/train.sh</code>; Crispy Falafel was run with its raw and its EMA weights. Here FLUX read the source slot and not the destination, and it has no real-time chunking.</p>
<p><span class="dc-k">For this project</span> The page as read does not name the training objective of the action heads, and whether the project's EMA is the page's was not checked.</p>
<p class="dc-links"><a href="https://bfl.ai/models/flux-3-action">The FLUX 3 Action page</a> · <a href="related-work-record.html#flux-3-action-black-forest-labs-2026">record entry</a></p>
</div>
</article>
<article class="dc-card" id="work-lora">
<p class="dc-when"><time datetime="2021">2021</time><span>Hu and others</span></p>
<div class="dc-body">
<h3>LoRA: low-rank adaptation of large language models</h3>
<p class="dc-src">Edward J. Hu, Yelong Shen, Phillip Wallis, Zeyuan Allen-Zhu, Yuanzhi Li, Shean Wang, Lu Wang, Weizhu Chen · arXiv non-exclusive licence</p>
<p><span class="dc-k">What it is</span> Freezes the pre-trained weights and adds small trainable low-rank matrices to each Transformer layer; on GPT-3 175B it cut trainable parameters 10,000 times and GPU memory 3 times.</p>
<p class="dc-words"><span class="dc-k">Used here</span> The FLUX runs are LoRA fine-tunes: about 137 million parameters train while the 7-billion-parameter base stays frozen.</p>
<p><span class="dc-k">For this project</span> The paper tests language models, not robot policies; it is the source of the adapter method, not evidence about it here.</p>
<p class="dc-links"><a href="https://arxiv.org/abs/2106.09685">Paper, arXiv:2106.09685</a> · <a href="related-work-record.html#lora-hu-and-others-2021">record entry</a></p>
</div>
</article>
</div>

</section>

<section class="card" id="chunks">

## Every family here acts in chunks; real-time chunking plans the next chunk while the arm still moves

<p class="bs-lead">π0.5 runs 15 actions of each 50, Isaac 30 of 60, and FLUX replans every 32; only π0.5 has a real-time chunking mode, which on the paper's hardware takes 97 ms per inference against 76.</p>

<!-- include: fragments/related/related-policies/chunks.html -->

<a href="#fig-chunks">Figure 8</a> draws the chunks of each family on one scale of actions. ACT's argument for chunks is that predicting k steps at once shortens the task's effective horizon k-fold and limits compounding errors. In sync mode the arm waits at each replan; pick *π0.5 with RTC* to see the next chunk generated while the current one runs.

<!-- include: fragments/related/related-policies/rtc-latency.html -->

<a href="#fig-rtc-latency">Figure 9</a> shows where the time goes. Real-time chunking leaves the image encoders and the language model's prefill as they are and makes the five denoising steps cost 35 ms instead of 14, so π0.5's inference goes from 76 to 97 ms; *By method* sets that beside the BID variants, which take 115 to 223 ms. The project never logged its own RTC rate.

<figure class="rw-orig" id="fig-rtc-match">
<img src="../topics/related/related-policies/media/rtc-figure-1.webp" width="1400" height="346" loading="lazy" alt="Four frames of a robot lighting a match with real-time chunking.">
<figcaption><b>Figure 10.</b> A robot lighting a match with real-time chunking, under inference delays of more than 300 ms. <span class="rw-credit">Figure 1 from Kevin Black, Manuel Y. Galliker, Sergey Levine, “Real-Time Execution of Action Chunking Flow Policies” (2025), <a href="https://arxiv.org/abs/2506.07339">arXiv:2506.07339</a>, licensed <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>; cropped to its top row of four frames, resized.</span></figcaption>
</figure>

<a href="#fig-rtc-match">Figure 10</a> is the paper's own demonstration: a dynamic task that works with real-time chunking despite delays of over 300 ms. Here Mango Rice in RTC never lifted the vial and was then run in sync mode.

<div class="dc-list">
<article class="dc-card" id="work-act">
<p class="dc-when"><time datetime="2023">2023</time><span>Zhao and others</span></p>
<div class="dc-body">
<h3>ACT and action chunking: fine-grained bimanual manipulation with low-cost hardware</h3>
<p class="dc-src">Tony Z. Zhao, Vikash Kumar, Sergey Levine, Chelsea Finn · arXiv non-exclusive licence</p>
<p><span class="dc-k">What it is</span> ALOHA, a low-cost rig where a person moves leader arms and follower arms copy them, and Action Chunking with Transformers, a generative model over action sequences that learns six hard real tasks from 10 minutes of demonstrations.</p>
<p><span class="dc-k">Claim</span> Predicting the next k joint targets at once "reduces the effective horizon of the task by k-fold, mitigating compounding errors" (Section I); two baselines given chunking benefit significantly (Fig. 7).</p>
<p class="dc-words"><span class="dc-k">Used here</span> ACT was an August policy, with only a verdict recorded. The demonstrations here are recorded the same way, leader and follower, and all three families run action chunks of joint targets (<a href="#fig-chunks">Figure 8</a>).</p>
<p class="dc-links"><a href="https://arxiv.org/abs/2304.13705">Paper, arXiv:2304.13705</a> · <a href="related-work-record.html#act-and-action-chunking-zhao-and-others-2023">record entry</a></p>
</div>
</article>
<article class="dc-card" id="work-real-time-chunking">
<p class="dc-when"><time datetime="2025">2025</time><span>Black and others</span></p>
<div class="dc-body">
<h3>Real-time chunking: real-time execution of action chunking flow policies</h3>
<p class="dc-src">Kevin Black, Manuel Y. Galliker, Sergey Levine · NeurIPS 2025 · CC BY 4.0</p>
<p><span class="dc-k">What it is</span> An inference-time method for any diffusion- or flow-based model, with no re-training, that generates the next chunk while the current one runs, freezing the actions sure to run and inpainting the rest.</p>
<p><span class="dc-k">Claim</span> Chunking alone leads to "pauses or out-of-distribution jerky movements at chunk boundaries" (abstract). Its cost in time is Tables 1 and 3 (<a href="#fig-rtc-latency">Figure 9</a>).</p>
<p class="dc-words"><span class="dc-k">Used here</span> The π0.5 models were run in sync mode or with RTC (<code>--inference.type=rtc</code>); LeRobot's implementation says it is based on the paper's released simulation code.</p>
<p><span class="dc-k">For this project</span> The paper's latencies are for π0.5 on an RTX 4090; the project's RTC rate was never logged.</p>
<p class="dc-links"><a href="https://arxiv.org/abs/2506.07339">Paper, arXiv:2506.07339</a> · <a href="related-work-record.html#real-time-chunking-black-and-others-2025">record entry</a></p>
</div>
</article>
</div>

</section>

<section class="card" id="library-and-arm">

## LeRobot and the SO-101 arm carry every run, and LeRobot's own test of sync against async inference is on the SO-100, the SO-101's predecessor

<p class="bs-lead">All three families were trained with LeRobot's training script and run on an SO-101; LeRobot's paper measures the same split as this project's sync mode and RTC, with a smaller model on an SO-100.</p>

<!-- include: fragments/related/related-policies/lerobot-async.html -->

<a href="#fig-lerobot-async">Figure 11</a> shows the trade the paper measured with SmolVLA: asynchronous inference finished the task in 9.70 s on average against 13.75 s and handled 3.8 cubes in 60 s on average against 1.8, while its average success fell from 78.3 to 73.3: sorting fell from 70 to 50, pick-and-place rose from 75 to 80. Ten episodes of 60 s stand behind each number.

<figure class="rw-orig" id="fig-lerobot-cost">
<img src="../topics/related/related-policies/media/lerobot-figure-4.webp" width="1400" height="532" loading="lazy" alt="Two panels; the first compares the cost of low-cost open-source arms such as SO-10X and ALOHA with proprietary industrial arms.">
<figcaption><b>Figure 12.</b> The cost of open teleoperated arms such as the SO-100 and SO-101 against an industrial arm (left panel); the right panel is about collecting demonstrations and is not discussed here. <span class="rw-credit">Figure 4 from Remi Cadene, Simon Aliberts, Francesco Capuano and 14 others, “LeRobot: An Open-Source Library for End-to-End Robot Learning” (2026), <a href="https://arxiv.org/abs/2602.22818">arXiv:2602.22818</a>, licensed <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>; resized.</span></figcaption>
</figure>

<a href="#fig-lerobot-cost">Figure 12</a> puts this project's arm in its family: the SO-100 and SO-101 are among the open teleoperated arms whose cost the left panel sets against an industrial arm.

<div class="dc-list">
<article class="dc-card" id="work-lerobot">
<p class="dc-when"><time datetime="2026">2026</time><span>Hugging Face</span></p>
<div class="dc-body">
<h3>LeRobot: an open-source library for end-to-end robot learning</h3>
<p class="dc-src">Remi Cadene, Simon Aliberts, Francesco Capuano and 14 others · CC BY 4.0</p>
<p><span class="dc-k">What it is</span> A library across the robot-learning stack, from motor communication to dataset collection, storage and streaming, with policy implementations and an asynchronous inference stack; its dataset format is <code>LeRobotDataset</code>, and it fully integrates the SO-100 and SO-101.</p>
<p><span class="dc-k">Claim</span> Table 5, SmolVLA on an SO-100 with regular and asynchronous inference (<a href="#fig-lerobot-async">Figure 11</a>).</p>
<p class="dc-words"><span class="dc-k">Used here</span> The lab's code runs on LeRobot 0.6.2, a fork pinned to a commit; the π0.5 and FLUX models were trained with <code>lerobot-train</code> and the Isaac models with LeRobot's script from Perceptron's own copy; the demonstrations are LeRobot datasets, format <code>v3.0</code>; the image augmentations are LeRobot's.</p>
<p><span class="dc-k">For this project</span> The paper's sync and async are the same split as the project's sync mode and RTC; its Table 5 is SmolVLA on an SO-100, not a model used here.</p>
<p class="dc-links"><a href="https://arxiv.org/abs/2602.22818">Paper, arXiv:2602.22818</a> · <a href="related-work-record.html#lerobot-hugging-face-2026">record entry</a></p>
</div>
</article>
<article class="dc-card" id="work-so-101">
<p class="dc-when"><time>repository</time><span>The Robot Studio and Hugging Face</span></p>
<div class="dc-body">
<h3>The SO-101 arm: standard open SO-100 and SO-101 arms</h3>
<p class="dc-src">The Robot Studio · repository licence Apache-2.0</p>
<p><span class="dc-k">What it is</span> The next version of the SO-100 arm, designed by The Robot Studio with Hugging Face: improved wiring, easier assembly, updated leader motors, 3D-printed parts, made to work with LeRobot.</p>
<p><span class="dc-k">Claim</span> The follower's STS3215 motors come in a 7.4 V and a 12 V version; "The leader arm is always 7.4V for the SO101" (README).</p>
<p class="dc-words"><span class="dc-k">Used here</span> The arm of this project, a leader and a follower. Which motor version the follower has is not in the records.</p>
<p class="dc-links"><a href="https://github.com/TheRobotStudio/SO-ARM100">Repository, TheRobotStudio/SO-ARM100</a> · <a href="related-work-record.html#the-so-101-arm-the-robot-studio-and-hugging-face">record entry</a></p>
</div>
</article>
</div>

</section>

<section class="card" id="what-this-means">

## What this means for this project

<p class="bs-lead">These works explain what the models here are made of and how they run. What they report was measured on other robots, tasks and models, and the one test of generalisation the record read closely, π0.5's, does not include a goal named by a number.</p>

<div class="bs-checks open-points">
<div class="bs-check"><span class="bs-badge bs-ok">Explains</span><b>Where each model comes from</b><p>Every model here is a fine-tune of a public checkpoint of a published model (<a href="#fig-lineage">Figure 1</a>); the papers name the parts: PaliGemma reads the images and the command, a flow-matching action expert writes chunks of joint targets.</p></div>
<div class="bs-check"><span class="bs-badge bs-wait">Untested here</span><b>Whether the training recipe costs language</b><p>Knowledge insulation says training the backbone with the action expert's gradients can cost language following; Isaac's paper says expert-only training was no better. Neither was tested on the held-out slots (<a href="#fig-recipes">Figure 3</a>).</p></div>
<div class="bs-check"><span class="bs-badge bs-off">Does not transfer</span><b>Their numbers</b><p>MolmoAct2's and LeRobot's tables are on an SO-100 with other models; the RTC latencies are on an RTX 4090. They describe those settings, not this project's arm (<a href="#fig-molmoact2-so100">Figure 6</a>, <a href="#fig-lerobot-async">Figure 11</a>).</p></div>
</div>

The two other Related work pages turn to what the papers found where this project struggles: [goals the demonstrations never showed](related-goals.html) and [more training data from few demonstrations](related-data.html).

</section>
