# Related work

## Scope

This record owns the published work that the project's models and tools come from, and the published work that bears on what the project found, each checked at its source. It groups 32 works under four headings:

- [robot policies that read commands](#robot-policies-that-read-commands): the model families this project fine-tuned, their starting checkpoints, and the methods, library and arm the runs used;
- [reaching goals the demonstrations never showed](#reaching-goals-the-demonstrations-never-showed): what others found when a policy is asked for a goal its demonstrations never contained, or when it takes the goal from the picture rather than from the command, and how they tried to fix it;
- [more training data from few demonstrations](#more-training-data-from-few-demonstrations): image augmentation, generative augmentation, instruction augmentation and synthetic demonstrations, and what each claims to fix;
- [how others evaluate](#how-others-evaluate): practice for success criteria, rollout counts and statistics that bears on how this project scores its rollouts.

The project's main finding, in its own records: the models reach the trained destination slots far more often than the held-out slots 2, 4 and 5, which no demonstration uses as a destination ([results, what is not solved](../results/results.md#what-is-not-solved)); asked for a held-out slot, the vial often ends nearer the middle of the rack ([results, readings of 2026-12-07](../results/results.md#readings-of-2026-12-07)); and the first π0.5 models read the destination off the camera picture rather than the command ([training, why the first models read the destination off the picture](../training/training.md#why-the-first-models-read-the-destination-off-the-picture)).

It does not own:

- what each model is, what it started from and its settings: the [models record](../models/models.md);
- the demonstrations and the held-out slots: the [demonstrations record](../demonstrations/demonstrations.md#held-out);
- the results and the owner's decisions about the held-out slots: the [results record](../results/results.md#what-was-decided-about-the-held-out-slots);
- how a rollout is run and scored: the [evaluation record](../evaluation/evaluation.md).

Nothing here is a measurement of this project. A number quoted from a paper is the authors' own, from the section, figure or table named beside it; none was reproduced.

## How each work was checked

Every work below was opened on 2026-12-13 at the address given with it. For an arXiv paper that is its HTML version at `https://arxiv.org/html/<id>`, which serves the latest version; the version read is named in the citation, and its section, figure and table numbers are those of that version. ARNOLD's results table is an image in its HTML version, so its PDF was read for that table. Each claim quoted below was found in the text by searching it for the number or the phrase.

**Numbers for a redrawn figure.** Where an entry has a table headed "Numbers", the values were copied from the paper's own table, read from the table's cells in the HTML version (ARNOLD: from the PDF), with the table's number and the paper's row and column names. Rounding, "±" and percent signs are as the paper prints them. They are there so that a page can redraw the result as the project's own figure; a page that does must say whose numbers they are.

**Licence.** For an arXiv paper, the licence is the one its arXiv abstract page links, read on 2026-12-13 at `https://arxiv.org/abs/<id>`: CC BY 4.0, or the arXiv perpetual non-exclusive licence, which grants arXiv the right to distribute and grants readers no right to reuse figures. "Figure worth showing" names one figure of the paper; no image was downloaded, and whether any may be shown is not decided here.

**Used here** marks a work this project used, with the file or record section where it is used.

Citations give every author up to ten; a longer list gives the first three and the count. The venue is given where the arXiv entry names it; otherwise only the arXiv identifier.

"How it relates" is a reading by the author of this record: which model builds on the work, which finding it is consistent with or contrasts, and what it would take here. It is not a result of this project.

## The works at a glance

| Work | Group | Used here | Licence (arXiv abstract page) | Numbers in this record | Figure worth showing |
|---|---|---|---|---|---|
| [π0](#pi0-physical-intelligence-2024) | policies | the August π0; the π0.5 architecture | non-exclusive | none | none chosen |
| [π0.5](#pi05-physical-intelligence-2025) | policies | yes | non-exclusive | none | Figure 11 |
| [PaliGemma](#paligemma-google-2024) | policies | yes, inside π0.5 | CC BY 4.0 | none | Figure 1 |
| [FAST](#fast-physical-intelligence-2025) | policies | in π0.5's pretraining only | CC BY 4.0 | none | Figure 4 |
| [Knowledge insulation](#knowledge-insulation-physical-intelligence-2025) | policies | no | non-exclusive | none | none chosen |
| [Flow matching](#flow-matching-lipman-and-others-2022) | policies | yes, the action experts | non-exclusive | none | none chosen |
| [Isaac 0.5](#isaac-05-perceptron-2026) | policies | yes | CC BY 4.0 | none | Figure 4 |
| [FLUX 3 Action](#flux-3-action-black-forest-labs-2026) | policies | yes | not an arXiv work; page terms not read | none | none chosen |
| [LoRA](#lora-hu-and-others-2021) | policies | yes, the FLUX runs | non-exclusive | none | none chosen |
| [ACT](#act-and-action-chunking-zhao-and-others-2023) | policies | yes, action chunks; the August ACT | non-exclusive | none | none chosen |
| [GR00T N1](#gr00t-n1-nvidia-2025) | policies | the August GR00T N1.5 | CC BY 4.0 | none | none chosen |
| [Real-time chunking](#real-time-chunking-black-and-others-2025) | policies | yes, the π0.5 RTC mode | CC BY 4.0 | Tables 1 and 3 | Figure 1 |
| [LeRobot](#lerobot-hugging-face-2026) | policies | yes | CC BY 4.0 | Table 5 | Figure 4 |
| [SO-101 arm](#the-so-101-arm-the-robot-studio-and-hugging-face) | policies | yes | repository: Apache-2.0 | none | none chosen |
| [MolmoAct2](#molmoact2-allen-institute-for-ai-2026) | policies | its data, through Isaac | non-exclusive | Table 7 | none chosen |
| [Shortcut learning](#shortcut-learning-in-generalist-robot-policies-xing-and-others-2025) | goals | no | non-exclusive | Table 1 | Figure 1 |
| [Causal confusion](#causal-confusion-in-imitation-learning-de-haan-and-others-2019) | goals | no | non-exclusive | none | Figure 1 |
| [Diffusion policies as lookup tables](#diffusion-policies-as-action-lookup-tables-he-and-others-2025) | goals | no | CC BY 4.0 | none | Figure 3 |
| [Bilinear Flow Policy](#bilinear-flow-policy-jung-and-others-2026) | goals | no | CC BY 4.0 | Table 2 | Figure 9 |
| [ARNOLD](#arnold-gong-and-others-2023) | goals | no | non-exclusive | Table 4 | Figure 1 |
| [GemBench](#gembench-garcia-and-others-2024) | goals | no | non-exclusive | Table III | Fig. 1 |
| [LangGap](#langgap-hou-and-zhao-2026) | goals | no | non-exclusive | Table III | Fig. 2 |
| [LIBERO-Plus](#libero-plus-fei-and-others-2025) | goals | no | non-exclusive | Table 1 | Figure 3 |
| [Brittle grounding](#robust-skills-brittle-grounding-emukpere-and-others-2026) | goals | no | non-exclusive | Tables 2 and 3 | Figure 1 |
| [RT-Trajectory](#rt-trajectory-gu-and-others-2023) | goals | no | non-exclusive | Table 4 | Figure 5 |
| [ROSIE](#rosie-yu-and-others-2023) | data | no | non-exclusive | none | none chosen |
| [RoboEngine](#roboengine-yuan-and-others-2025) | data | no | CC BY 4.0 | Table II | Fig. 4 |
| [Augmentron](#augmentron-tandon-and-others-2026) | data | no | CC BY 4.0 | Table 1 | Figure 4 |
| [DIAL](#dial-xiao-and-others-2022) | data | no | non-exclusive | Table III | Fig. 4 |
| [MimicGen](#mimicgen-mandlekar-and-others-2023) | data | no | non-exclusive | none | none chosen |
| [DemoGen](#demogen-xue-and-others-2025) | data | no | non-exclusive | Table III | Fig. 2 |
| [Evaluation best practices](#robot-learning-as-an-empirical-science-kress-gazit-and-others-2024) | evaluation | no | CC BY 4.0 | none | none chosen |

Fifteen works carry numbers for a redrawn figure. Nine are CC BY 4.0 on arXiv and have a figure named: PaliGemma, FAST, Isaac 0.5, real-time chunking, LeRobot, the lookup-table study, the Bilinear Flow Policy, RoboEngine and Augmentron; GR00T N1 and the evaluation study are CC BY 4.0 with no figure chosen. The others are under the arXiv non-exclusive licence or are not arXiv works.

## Robot policies that read commands

The project fine-tuned three model families: π0.5, Isaac 0.5 and FLUX 3 Action ([models, all models](../models/models.md#all-models)). Each reads camera images, the joint positions and the typed command, and outputs a chunk of future joint targets ([task and rig, demonstrate, train, run](../task-and-rig/task-and-rig.md#demonstrate-train-run)). All three were trained with LeRobot's training script, the Isaac models in Perceptron's own copy of LeRobot, and run on an SO-101 arm.

### The starting checkpoints

The [models record](../models/models.md#all-models) names three public starting checkpoints. What was opened for each, on 2026-12-13:

| Checkpoint | Models that start from it | Opened | What it says | Not identified |
|---|---|---|---|---|
| `lerobot/pi05_base` | Spicy Chicken, Mango Rice and Plain Bagel, and through Spicy Chicken and Mango Rice the other π0.5 models | Its model card, `https://huggingface.co/lerobot/pi05_base/raw/main/README.md` | π0.5 from Physical Intelligence, a vision-language-action model; `base_model` `google/paligemma-3b-pt-224`; licence `gemma`; "Training objective: flow matching"; "This model currently supports only the flow-matching action head for π₀.₅ training and inference", and the original work's subtask prediction, action tokenization and RL "were not released upstream and are not included here"; intended use "Base model to fine tune on your specific use case"; original paper arXiv:2504.16054 | The card does not say how its weights relate to the checkpoints Physical Intelligence released in their own code; not checked |
| `PerceptronAI/Isaac-0.5-SO100_101` | Isaac 0.5 Expert and Isaac Apple | Its model card, `https://huggingface.co/PerceptronAI/Isaac-0.5-SO100_101/raw/main/README.md` | Isaac 0.5 fine-tuned on the MolmoAct2 SO-100 and SO-101 demonstrations; it reads RGB images, a language instruction and the joint state and predicts absolute joint and gripper targets for one arm; saved at step 125,000 on 32 GPUs with a global batch of 256 sequences of 2,048 tokens; "The policy returns a 60 × 6 action chunk for each observation"; paper arXiv:2612.07098; no licence in its card's header | none |
| `PerceptronAI/Isaac-0.5`, the base of the checkpoint above | none directly | Its model card, `https://huggingface.co/PerceptronAI/Isaac-0.5/raw/main/README.md` | Licence `apache-2.0`; "one 36-billion-parameter sparse model" that reads images, video, language instructions, robot state and previous actions; "trained on more than 35 robot systems, 100,000 hours of robot experience, one million hours of general video, and three trillion multimodal tokens"; "Direct Transformers and stock LeRobot usage are not currently supported" | none |
| `black-forest-labs/flux-3-action-so101` | Crispy Falafel and Sweet Corn | Its card is gated and was not opened. Opened instead: its public metadata, `https://huggingface.co/api/models/black-forest-labs/flux-3-action-so101`, and the [FLUX 3 Action page](#flux-3-action-black-forest-labs-2026) | The metadata: `base_model` `black-forest-labs/flux-3-action-base`, dataset `lerobot/community_dataset_v3`, library `lerobot`, licence "flux-kommunity-license", tag `world-action-model`, 6,947,071,232 parameters in BF16, created 2026-09-22; its files include `lora.json` | What the card itself says about the checkpoint's training; what `lora.json` holds; whether it is the SO-101 fine-tune the page describes |
| `black-forest-labs/flux-3-action-base`, the base of the checkpoint above | none directly | Its public metadata, `https://huggingface.co/api/models/black-forest-labs/flux-3-action-base`; the card is gated | Gated; licence "flux-kommunity-license"; created 2026-09-22; files include `flux-3-action-base.safetensors` and a `text_encoder/` folder | Its card |

The August policies (π0.5 with a frozen backbone, π0, GR00T N1.5 and ACT) and Flux five have no starting checkpoint in the models record ([models, the August policies](../models/models.md#the-august-policies)), so none could be looked up.

### π0 (Physical Intelligence, 2024) {#pi0-physical-intelligence-2024}

- **Citation:** Kevin Black, Noah Brown, Danny Driess and 21 others. "π0: A Vision-Language-Action Flow Model for General Robot Control". arXiv:2410.24164 (v4 read), 2024; published in RSS 2025.
- **Opened:** `https://arxiv.org/html/2410.24164`, 2026-12-13. **Licence:** arXiv non-exclusive.
- **What it does:** a generalist robot policy built on a pretrained vision-language model (PaliGemma), with "a separate action expert that produces continuous actions via flow matching" (Figure 1), trained on a cross-embodiment mixture and then fine-tuned for hard tasks.
- **Claim relevant here:** the model predicts an action chunk of future actions, "we use H=50 for our tasks", and the second set of weights, "used for robotics-specific inputs and outputs", is the action expert (Section IV, The π0 model).
- **Used here:** π0 was one of the August policies ([models, the August policies](../models/models.md#the-august-policies)). π0.5 is "a new model based on π0" (π0.5's abstract), so its backbone with a flow-matching action expert and chunks of 50 carries over to every π0.5 model here, which predicts chunks of 50 (`--policy.chunk_size=50` in `lab/training/pi05/train.sh`) and runs 15 of them at a time on the arm ([evaluation, execution modes and replanning](../evaluation/evaluation.md#execution-modes-and-replanning)).

### π0.5 (Physical Intelligence, 2025) {#pi05-physical-intelligence-2025}

- **Citation:** Physical Intelligence, Kevin Black, Noah Brown and 33 others. "π0.5: a Vision-Language-Action Model with Open-World Generalization". arXiv:2504.16054 (v1 read), 2025.
- **Opened:** `https://arxiv.org/html/2504.16054`, 2026-12-13. **Licence:** arXiv non-exclusive. **Figure worth showing:** Figure 11, the training-recipe ablations on language following.
- **What it does:** a model based on π0 that is co-trained on data from several robots, high-level subtask prediction and web data, and that cleans kitchens and bedrooms in homes not in its training data (abstract).
- **Claims relevant here:**
  - In pre-training "Robotic data uses the FAST action tokenizer to represent actions as discrete tokens" (Fig. 3, model overview); the action expert, which produces continuous actions with 10 denoising steps, is added in post-training (Section IV-B).
  - "All action data is normalized to [-1,1] using the 1% and 99% quantile of each action dimension of the individual dataset" (Section IV-C).
  - Post-training keeps web data "to preserve the model's semantic and visual capabilities" (Section IV-D). In the recipe ablations, "Including web data (WD) is important for out-of-distribution (OOD) performance in particular" when following language about unseen object categories (Section V-C, Figure 11).
- **Used here:** `lerobot/pi05_base` is the start of Spicy Chicken, Mango Rice and Plain Bagel ([models, Plain Bagel](../models/models.md#plain-bagel)), trained as a full fine-tune with `--policy.type=pi05`, `--policy.train_expert_only=false` and `--policy.freeze_vision_encoder=false` (`lab/training/pi05/train.sh`). The same script says π0.5 maps state and action to `NormalizationMode.QUANTILES`, read from the dataset's q01 and q99: the paper's quantile normalisation. A widened gripper quantile is what broke Mango Lassi, and the fix pins the quantiles (`lab/training/pin_quantiles.py`; [training, normalisation and the quantile pinning](../training/training.md#normalisation-and-the-quantile-pinning)).
- **How it relates:** the card supports only the flow-matching action head ([starting checkpoints](#the-starting-checkpoints)), so the runs here train the continuous head without the FAST tokens of pre-training. They train on this project's demonstrations, and the models record names no other data ([models, readings at commit 8065309](../models/models.md#readings-at-commit-8065309)), so nothing like the paper's web-data co-training is kept during fine-tuning. The paper's generalisation tests vary homes, scenes and object categories (Sections V-A to V-C); a goal position named by a number and never demonstrated is not among the tests read.

### PaliGemma (Google, 2024)

- **Citation:** Lucas Beyer, Andreas Steiner, André Susano Pinto and 32 others. "PaliGemma: A versatile 3B VLM for transfer". arXiv:2407.07726 (v2 read), 2024.
- **Opened:** `https://arxiv.org/html/2407.07726`, 2026-12-13. **Licence:** CC BY 4.0. **Figure worth showing:** Figure 1, "PaliGemma's architecture: a SigLIP image encoder feeds into a Gemma decoder LM".
- **What it does:** "an open Vision-Language Model (VLM) that is based on the SigLIP-So400m vision encoder and the Gemma-2B language model", trained to be a base model that transfers well (abstract).
- **Used here:** `lerobot/pi05_base` names `google/paligemma-3b-pt-224` as its base model ([starting checkpoints](#the-starting-checkpoints)); the π0.5 full fine-tune trains its SigLIP vision tower too (`--policy.freeze_vision_encoder=false`, `lab/training/pi05/train.sh`), and the cluster job script loads PaliGemma's tokenizer with the base (`lab/training/cluster/slurm_train_a.sbatch`).
- **How it relates:** the vision-language part of every π0.5 model here; the command is read through its tokenizer and language model.

### FAST (Physical Intelligence, 2025)

- **Citation:** Karl Pertsch, Kyle Stachowicz, Brian Ichter, Danny Driess, Suraj Nair, Quan Vuong, Oier Mees, Chelsea Finn, Sergey Levine. "FAST: Efficient Action Tokenization for Vision-Language-Action Models". arXiv:2501.09747 (v1 read), 2025.
- **Opened:** `https://arxiv.org/html/2501.09747`, 2026-12-13. **Licence:** CC BY 4.0. **Figure worth showing:** Figure 4, the steps from raw actions to action tokens.
- **What it does:** a compression-based action tokenizer built on the discrete cosine transform, which lets autoregressive VLAs learn dexterous, high-frequency tasks "where standard discretization methods fail completely" (abstract).
- **Claim relevant here:** actions are first normalised "such that the 1st and 99th quantile of values in the training dataset for each action dimension maps to the range [-1,…,1]"; "We use quantiles to be robust to outlier actions" (Section V-B, The FAST Tokenization Algorithm).
- **Used here:** only indirectly. π0.5's pre-training uses FAST tokens ([π0.5](#pi05-physical-intelligence-2025)) and Isaac 0.5 emits FAST tokens ([Isaac 0.5](#isaac-05-perceptron-2026)); the runs here train the continuous heads. Its quantile normalisation is the one the π0.5 runs use.

### Knowledge insulation (Physical Intelligence, 2025)

- **Citation:** Danny Driess, Jost Tobias Springenberg, Brian Ichter and 8 others. "Knowledge Insulating Vision-Language-Action Models: Train Fast, Run Fast, Generalize Better". arXiv:2505.23705 (v1 read), 2025.
- **Opened:** `https://arxiv.org/html/2505.23705`, 2026-12-13. **Licence:** arXiv non-exclusive.
- **What it does:** studies VLAs with a continuous diffusion or flow-matching action expert, "showing that naively including such experts significantly harms both training speed and knowledge transfer", and proposes insulating the backbone during training (abstract).
- **Claims relevant here:** "the π0 recipe by itself … leads to degradation in terms of both language following and training speed, as the gradients from the action expert degrade the pre-trained VLM backbone" (Section 2). In their recipe, discrete action tokens "provide a substitute learning signal" for the backbone, "without the disruption that would stem from gradients from the action expert" (Section 1; the method in Section 5.2).
- **Used here:** no; the LeRobot π0.5 trains the action expert and backbone together ([π0.5](#pi05-physical-intelligence-2025)).
- **How it relates:** a reason, not tested here, why a full fine-tune of π0.5 on a few hundred demonstrations might lose language following; and the opposite choice to the Isaac runs here, which train only the action expert ([Isaac 0.5](#isaac-05-perceptron-2026)).

### Flow matching (Lipman and others, 2022)

- **Citation:** Yaron Lipman, Ricky T. Q. Chen, Heli Ben-Hamu, Maximilian Nickel, Matt Le. "Flow Matching for Generative Modeling". arXiv:2210.02747 (v2 read), 2022.
- **Opened:** `https://arxiv.org/html/2210.02747`, 2026-12-13. **Licence:** arXiv non-exclusive.
- **What it does:** "a simulation-free approach for training CNFs based on regressing vector fields of fixed conditional probability paths", which includes diffusion paths and optimal-transport paths (abstract).
- **Used here:** the training objective of the π0.5 action expert ("Training objective: flow matching", the `lerobot/pi05_base` card) and of Isaac's Flow expert, whose flow loss the models record gives ([models, Isaac 0.5 Expert](../models/models.md#isaac-05-expert)). The FLUX 3 Action page discusses flow models and cites a flow-matching paper of its authors that was not opened ([not opened](#not-opened)).
- **How it relates:** the generative action heads whose behaviour at untrained goals the [Bilinear Flow Policy](#bilinear-flow-policy-jung-and-others-2026) and the [lookup-table study](#diffusion-policies-as-action-lookup-tables-he-and-others-2025) examine.

### Isaac 0.5 (Perceptron, 2026)

- **Citation:** Perceptron Team. "Isaac 0.5: Percepts Scale Control". arXiv:2612.07098 (v2 read), 2026.
- **Opened:** `https://arxiv.org/html/2612.07098`, 2026-12-13. **Licence:** CC BY 4.0. **Figure worth showing:** Figure 4, one checkpoint doing the same cup stack on a YAM arm and an SO-101.
- **What it does:** a 36-billion-parameter open-weight model with one sparse backbone for video perception, embodied reasoning and robot control; it outputs language, discrete FAST action tokens, and continuous actions "through a dedicated Flow expert conditioned on backbone states", and is co-trained with a self-supervised objective on up to a million hours of video (abstract).
- **Claims relevant here:**
  - The second inference stage "runs the 0.58B DiT", the Flow expert, conditioned on the backbone's states, with 10 Euler updates (Section 6.7).
  - On adaptation: "we explored several more structured update strategies, including expert-only training, detaching the action loss from the shared backbone, and freezing subsets of the vision–language model. In the task-adaptation settings we tested, these restrictions added recipe complexity without producing a better final policy"; end-to-end fine-tuning stays their default (Section 7.1).
  - The SO-100/101 checkpoint trained 125,000 steps on the MolmoAct2 SO-100/101 demonstrations with the token embeddings frozen, and predicts "60 steps of absolute joint and gripper targets at 30 Hz" (Section 7.2).
- **Used here:** both Isaac models start from that checkpoint and train only the action expert, because training all 36 billion parameters needs more memory than the project's GPUs have (`lab/training/isaac/train_expert_ws.sh`; [models, Isaac 0.5 Expert](../models/models.md#isaac-05-expert)). On the arm they run in sync mode, 30 of each 60 actions; "Isaac has no RTC" (`lab/rollout/isaac.sh`).
- **How it relates:** the 0.58 billion and 36 billion in the models record match the paper. The paper's own default is the full fine-tune, and expert-only training did not give its authors a better final policy; whether the frozen backbone matters for the held-out slots was not tested here. For both Isaac models, none of the 20 rollouts asked for slot 4 or 5 ended in the asked slot ([models, Isaac Apple](../models/models.md#isaac-apple)).

### FLUX 3 Action (Black Forest Labs, 2026)

- **Citation:** Black Forest Labs. "FLUX 3 Action: A 7B World Action Model for Robot Control". Web report, September 2026, `https://bfl.ai/models/flux-3-action`. The page says "We are publishing this report along with the weights"; no paper was found.
- **Opened:** `https://bfl.ai/models/flux-3-action`, 2026-12-13. **Licence:** not an arXiv work; the page's terms of use were not read, so no figure is proposed.
- **What it does:** "an open-weight 7B world-action-model derived from our multimodal FLUX 3 backbone", pretrained mostly on video; text, video and robot state go in as tokens, and future tokens are decoded into predicted video frames and action tokens into robot actions (Figure 3). Given an instruction, "the model uses camera images and joint positions to predict motor commands and their visual outcomes together".
- **Claims relevant here:**
  - Section "DROID Recipe": "we add randomly initialized action heads to our midtrain checkpoint", keeping the midtraining weights frozen for the first 1,000 steps before raising their learning rate. Section "Real Robot Evals": "We also applied the same finetuning recipe on the SO-101 embodiment. We collected a small dataset using teleoperation and finetuned the model on top of it", with SO-101 rollouts for in-distribution tasks and for changed objects, containers and cameras (Figures 17 to 20, videos; no success counts for SO-101 were read).
  - Section "EMA Analysis": "We observed EMA to be critical both for performance and for reliably comparing ablation sweeps"; they track traditional EMA and Power EMA, citing Karras et al. 2024 for the latter, and both "healthily outperform the raw model" (Figure 12).
- **Used here:** Crispy Falafel and Sweet Corn, trained with `lab/training/flux/train.sh` after `prepare_base.py` rewrites the base's normalisation files with this dataset's ranges ([models, Crispy Falafel](../models/models.md#crispy-falafel)). The LeRobot version the lab pins says of its FLUX 3 Action policy: "Defaults follow the SO-101 PEFT example" and "Enable adapters through the trainer's PEFT settings" (`lerobot/policies/flux3/configuration_flux3.py`). Crispy Falafel was run with its raw and its EMA weights (`--ema` in `lab/rollout/flux.sh`); in this project FLUX read the source slot and not the destination, and it has no real-time chunking ([evaluation, execution modes and replanning](../evaluation/evaluation.md#execution-modes-and-replanning)).
- **How it relates:** the page as read does not name the training objective of the action heads. Whether the project's EMA is the page's traditional EMA was not checked.

### LoRA (Hu and others, 2021)

- **Citation:** Edward J. Hu, Yelong Shen, Phillip Wallis, Zeyuan Allen-Zhu, Yuanzhi Li, Shean Wang, Lu Wang, Weizhu Chen. "LoRA: Low-Rank Adaptation of Large Language Models". arXiv:2106.09685 (v2 read), 2021.
- **Opened:** `https://arxiv.org/html/2106.09685`, 2026-12-13. **Licence:** arXiv non-exclusive.
- **What it does:** "freezes the pre-trained model weights and injects trainable rank decomposition matrices into each layer of the Transformer architecture, greatly reducing the number of trainable parameters for downstream tasks"; on GPT-3 175B it reduces trainable parameters "by 10,000 times and the GPU memory requirement by 3 times" (abstract).
- **Used here:** the FLUX runs are LoRA fine-tunes ("LoRA recipe, batch 4 x 4" in `lab/training/train_menu.py`; output folders `flux3_lora_…`); about 137 million parameters train while the 7-billion-parameter base stays frozen ([models, readings of 2026-12-13 for the documentation's figures](../models/models.md#readings-of-2026-12-13-for-the-documentations-figures)).
- **How it relates:** the paper tests language models, not robot policies; it is the source of the adapter method, not evidence about it here.

### ACT and action chunking (Zhao and others, 2023)

- **Citation:** Tony Z. Zhao, Vikash Kumar, Sergey Levine, Chelsea Finn. "Learning Fine-Grained Bimanual Manipulation with Low-Cost Hardware". arXiv:2304.13705 (v1 read), 2023.
- **Opened:** `https://arxiv.org/html/2304.13705`, 2026-12-13. **Licence:** arXiv non-exclusive.
- **What it does:** ALOHA, a low-cost bimanual teleoperation rig in which "The user teleoperates by backdriving the leader robots, with the follower robots mirroring" (Figure 1), and Action Chunking with Transformers (ACT), "a generative model over action sequences", which learns six difficult real tasks "with only 10 minutes worth of demonstrations" (abstract).
- **Claims relevant here:** "the policy predicts the target joint positions for the next k timesteps, rather than just one step at a time. This reduces the effective horizon of the task by k-fold, mitigating compounding errors", with temporal ensembling for smoothness (Section I). Two baselines given action chunking "significantly benefit from action chunking" (Fig. 7).
- **Used here:** ACT was an August policy, with only a verdict recorded ([models, the August policies](../models/models.md#the-august-policies)). The demonstrations here are recorded the same way, a person moving the leader arm while the follower copies it ([task and rig, the arm](../task-and-rig/task-and-rig.md#the-arm)), and all three families run action chunks of joint targets: π0.5 runs 15 of 50, Isaac 30 of 60, FLUX replans every 32 ([evaluation, execution modes and replanning](../evaluation/evaluation.md#execution-modes-and-replanning)).

### GR00T N1 (NVIDIA, 2025)

- **Citation:** NVIDIA: Johan Bjorck and 40 others, listed alphabetically. "GR00T N1: An Open Foundation Model for Generalist Humanoid Robots". arXiv:2503.14734 (v2 read), 2025.
- **Opened:** `https://arxiv.org/html/2503.14734`, 2026-12-13. **Licence:** CC BY 4.0.
- **What it does:** "a Vision-Language-Action (VLA) model with a dual-system architecture. The vision-language module (System 2) interprets the environment through vision and language instructions. The subsequent diffusion transformer module (System 1) generates fluid motor actions in real time", trained on real-robot trajectories, human videos and synthetic data (abstract).
- **Claim relevant here:** "GR00T N1 uses flow-matching (Lipman et al.) to learn action generation", with a diffusion transformer that cross-attends to the vision-language model's tokens (Section 2.1).
- **Used here:** the August GR00T N1.5, set up on the earlier rig and not carried through ([models, the August policies](../models/models.md#the-august-policies)). This paper is N1; no paper on N1.5 was opened.
- **How it relates:** another [flow-matching](#flow-matching-lipman-and-others-2022) action head, as in π0.5 and Isaac's Flow expert; no GR00T model was tested on the vial task.

### Real-time chunking (Black and others, 2025)

- **Citation:** Kevin Black, Manuel Y. Galliker, Sergey Levine. "Real-Time Execution of Action Chunking Flow Policies". arXiv:2506.07339 (v2 read), 2025; published in NeurIPS 2025.
- **Opened:** `https://arxiv.org/html/2506.07339`, 2026-12-13. **Licence:** CC BY 4.0. **Figure worth showing:** Figure 1, a robot lighting a match under inference delays of more than 300 ms.
- **What it does:** an inference-time method, "applicable to any diffusion- or flow-based VLA out of the box with no re-training", that "generates the next action chunk while executing the current one, 'freezing' actions guaranteed to execute and 'inpainting' the rest" (abstract; Section 3).
- **Claims relevant here:** action chunking alone "does not fully address the latency problem, leading to pauses or out-of-distribution jerky movements at chunk boundaries" (abstract). The code for its simulated experiments is at `https://github.com/Physical-Intelligence/real-time-chunking-kinetix` (Appendix A.6).
- **Numbers** (Table 1, latency of inference-time methods applied to π0.5, on-GPU inference only, RTX 4090, bfloat16, 5 denoising steps, mean of 10 calls):

  | Method | Latency |
  |---|---|
  | RTC (ours) | 97ms |
  | BID with N=16 (no forward model) | 115ms |
  | BID with N=16 (shared backbone) | 169ms |
  | BID with N=16 (full) | 223ms |
  | Vanilla π0.5 | 76ms |

  (Table 3, model inference latency of π0.5 by component, without and with RTC):

  | Component | Time (no RTC) | Time (with RTC) |
  |---|---|---|
  | Image encoders (SigLIP) | 18ms | 18ms |
  | LLM prefill (Gemma 2B) | 44ms | 44ms |
  | Denoising step (x5) | 14ms | 35ms |
  | Total | 76ms | 97ms |

- **Used here:** the π0.5 models were run either in sync mode, where the arm waits at each replan, or with RTC ([evaluation, terms](../evaluation/evaluation.md#terms)); `lab/rollout/pi05.sh` passes `--inference.type=rtc` for `--rtc`. In the LeRobot version the lab pins, `lerobot/policies/rtc/modeling_rtc.py` says it is "Based on Physical Intelligence's Kinetix implementation" and links the same repository as the paper's Appendix A.6; it guides denoising with the unexecuted prefix of the previous chunk, with prefix-weight schedules and a clamped guidance weight. Mango Rice in RTC never lifted the vial and was then run in sync mode ([models, Mango Rice](../models/models.md#mango-rice)).
- **How it relates:** the paper's latencies are for π0.5 on an RTX 4090; the project's RTC rate was never logged ([evaluation, not verified](../evaluation/evaluation.md#not-verified)).

### LeRobot (Hugging Face, 2026)

- **Citation:** Remi Cadene, Simon Aliberts, Francesco Capuano and 14 others. "LeRobot: An Open-Source Library for End-to-End Robot Learning". arXiv:2602.22818 (v1 read), 2026.
- **Opened:** `https://arxiv.org/html/2602.22818`, 2026-12-13. **Licence:** CC BY 4.0. **Figure worth showing:** Figure 4, the cost of open teleoperated arms such as the SO-100 and SO-101 against an industrial arm.
- **What it does:** "an open-source library that integrates across the entire robot learning stack, from low-level middleware communication for motor controls to large-scale dataset collection, storage and streaming", with policy implementations and "a generalized asynchronous inference stack" (abstract); its dataset format is `LeRobotDataset` (Section 1); "The library fully integrates the SO-100 and SO-101 arms" (Section 3.1).
- **Numbers** (Table 5, SmolVLA in LeRobot on an SO-100 arm, regular (Sync) against asynchronous (Async) inference, 10 test episodes of 60 s; Appendix E). (a) Success rates (%):

  | Inference | Pick-Place | Stacking | Sorting | Avg |
  |---|---|---|---|---|
  | Sync | 75 | 90 | 70 | 78.3 |
  | Async | 80 | 90 | 50 | 73.3 |

  (b) Task completion time (s) and (c) cubes handled in 60 s:

  | Inference | Time total | Time avg | Time std | Cubes total | Cubes avg | Cubes std |
  |---|---|---|---|---|---|---|
  | Sync | 137.5 | 13.75 | 2.42 | 9 | 1.8 | 0.45 |
  | Async | 97.0 | 9.70 | 2.95 | 19 | 3.8 | 1.3 |

- **Used here:** the lab's code runs on LeRobot 0.6.2, a fork pinned to a commit (`lab/pyproject.toml`); the π0.5 and FLUX models were trained with `lerobot-train` (`lab/training/pi05/train.sh`, `lab/training/flux/train.sh`), and the Isaac models with `lab/training/isaac/finetune.py`, which wraps Perceptron's `scripts/finetune.py` and runs LeRobot's training script from Perceptron's own LeRobot checkout, as the Isaac card's fine-tuning instructions do; the demonstrations are LeRobot datasets, format `v3.0` ([demonstrations, what a demonstration is](../demonstrations/demonstrations.md#what-a-demonstration-is)); the image augmentations are LeRobot's (`--dataset.image_transforms.enable`, [training, image augmentation](../training/training.md#image-augmentation)).
- **How it relates:** the paper's sync and async are the same split as the project's sync mode and RTC ([evaluation, execution modes and replanning](../evaluation/evaluation.md#execution-modes-and-replanning)); its Table 5 is SmolVLA on an SO-100, not a model used here.

### The SO-101 arm (The Robot Studio and Hugging Face)

- **Source:** The Robot Studio. "Standard Open SO-100 & SO-101 Arms", the repository `https://github.com/TheRobotStudio/SO-ARM100`, its `README.md` and its metadata from the GitHub API.
- **Opened:** `https://raw.githubusercontent.com/TheRobotStudio/SO-ARM100/main/README.md` and `https://api.github.com/repos/TheRobotStudio/SO-ARM100`, 2026-12-13. **Licence:** the repository's, Apache-2.0 by the GitHub metadata.
- **What it says:** "The SO‑101 is the next‑generation version of the SO‑100 robot arm, originally designed by the RobotStudio in collaboration with Hugging Face. It has improved wiring, is easier to assemble (no gear removal) and uses updated motors for the leader arm"; the arms "are designed to work seamlessly with the open‑source 🤗 LeRobot library"; the parts are 3D printed; the follower's STS3215 motors come in a 7.4 V and a 12 V version, "The leader arm is always 7.4V for the SO101".
- **Used here:** the arm of this project, a leader and a follower ([task and rig, the arm](../task-and-rig/task-and-rig.md#the-arm)). Which motor version the follower has is not in the records.

### MolmoAct2 (Allen Institute for AI, 2026)

- **Citation:** Haoquan Fang, Jiafei Duan, Donovan Clay and 26 others. "MolmoAct2: Action Reasoning Models for Real-world Deployment". arXiv:2605.02881 (v2 read), 2026.
- **Opened:** `https://arxiv.org/html/2605.02881`, 2026-12-13. **Licence:** arXiv non-exclusive.
- **What it does:** an open action reasoning model on a vision-language backbone specialised for embodied reasoning, which grafts the discrete-token model "into the flow-matching continuous-action expert via per-layer key-value (KV) conditioning", and releases three robot datasets, one of them for SO-100 and SO-101 (abstract).
- **Claims relevant here:** the MolmoAct2-SO100/101 Dataset is curated "from 1,222 public LeRobot datasets contributed by 377 users", 38,059 episodes, 19.8 million frames and about 184 hours, after a four-stage quality filter (Section 3.2). Its SO-100/101 checkpoint uses "absolute joint-pose actions, and a 30-step action chunk for the 30 Hz control rate" (Section 4.3.1).
- **Numbers** (Table 7, success rates (%) on an SO-100 with a wrist camera and an external camera at a random position, mean over 15 trials per cell, partial credit "0.25 for reaching, 0.5 for pickup, 1.0 for successful placement"; Section 6.2):

  | Model | Fork on plate | Stack blocks | Tissues in basket | Pen on notebook | Block in box | Average |
  |---|---|---|---|---|---|---|
  | SmolVLA | 3.3 | 5.0 | 0.0 | 3.3 | 0.0 | 2.3 |
  | π0-SO100/101 | 30.0 | 6.7 | 20.0 | 80.0 | 90.0 | 45.3 |
  | MolmoAct2-SO100/101 | 70.0 | 20.0 | 73.3 | 86.7 | 33.3 | 56.7 |

- **Used here:** Isaac's SO-100/101 checkpoint was fine-tuned on this dataset ([starting checkpoints](#the-starting-checkpoints); Isaac 0.5, Section 7.2), so the Isaac models here start from community SO-100/101 data, not from any vial task. MolmoAct2 itself is the model planned and not trained ([models, planned and considered](../models/models.md#planned-and-considered)).
- **How it relates:** its partial credit for reaching, picking up and placing is close to this project's three outcome stages ([evaluation, the three outcome stages](../evaluation/evaluation.md#the-three-outcome-stages)), with 15 trials per task.

## Reaching goals the demonstrations never showed

The records hold three findings that this group bears on: the models do much worse at the held-out destination slots than at the trained ones ([results, what is not solved](../results/results.md#what-is-not-solved)); the first models read the destination off the picture because each sitting of the first 100 demonstrations had one destination ([training, why the first models read the destination off the picture](../training/training.md#why-the-first-models-read-the-destination-off-the-picture)); and Spicy Chicken froze at home because it had learned the operator in the wrist camera's view as its cue to move ([models, Spicy Chicken](../models/models.md#spicy-chicken)).

In these papers, words such as "held-out" name their own splits. This record keeps "held-out slots" for this project's slots 2, 4 and 5 ([development conventions](../../development/conventions.md#held-out-decided-2026-12-04)) and says "left out of training" for the others' splits.

### Shortcut learning in generalist robot policies (Xing and others, 2025)

- **Citation:** Youguang Xing, Xu Luo, Junlin Xie, Lianli Gao, Hengtao Shen, Jingkuan Song. "Shortcut Learning in Generalist Robot Policies: The Role of Dataset Diversity and Fragmentation". arXiv:2508.06426 (v1 read), 2025; CoRL 2025.
- **Opened:** `https://arxiv.org/html/2508.06426`, 2026-12-13. **Licence:** arXiv non-exclusive. **Figure worth showing:** Figure 1, the shortcut behaviour, with π0 following the viewpoint instead of the instruction on the right.
- **What it does:** names shortcut learning, "the reliance on task-irrelevant features", as a cause of poor generalisation, traces it to little diversity within sub-datasets and large differences between them, and shows that data collection and augmentation can reduce it, in simulation and on a real arm (abstract).
- **Claims relevant here:** π0 fine-tuned on two subsets, viewpoint A with instruction C and viewpoint B with instruction D, given instruction D from viewpoint A "incorrectly executes Instruction C. This indicates that the policy has learned to associate the viewpoint with the action, ignoring the provided instruction" (Figure 1, right). On an AgileX PIPER arm, demonstrations of a third object from both viewpoints, a "bridge" between the subsets, removed the shortcut (Section 3.4). The authors' advice: "deliberately creating 'bridge' data by varying one factor while keeping others constant" (Section 3.4).
- **Numbers** (Table 1, real-world fine-tuning of π0):

  | Model | Shortcut degree (lower is better) | OOD success rate |
  |---|---|---|
  | π0 baseline | 0.6 | 0.2 |
  | + third object | 0 | 0.75 |
  | + viewpoint aug | 0.15 | 0.55 |

- **How it relates:** the same mechanism as the project's first destination failure: in the first 100 demonstrations each sitting had one destination, so the picture said the sitting and the sitting said the destination, and Mango Rice followed swapped camera images far more than a changed command ([training, the destination probe of 21 October](../training/training.md#the-destination-probe-of-21-october)). The project's fix is the paper's kind of bridge data: one layout recorded three times with three destinations, so only the command tells them apart ([demonstrations, why the 220 were recorded the way they were](../demonstrations/demonstrations.md#why-the-220-were-recorded-the-way-they-were)). The paper's numbers are for π0 on another arm and task.

### Causal confusion in imitation learning (de Haan and others, 2019)

- **Citation:** Pim de Haan, Dinesh Jayaraman, Sergey Levine. "Causal Confusion in Imitation Learning". arXiv:1905.11979 (v2 read), 2019; NeurIPS 2019.
- **Opened:** `https://arxiv.org/html/1905.11979`, 2026-12-13. **Licence:** arXiv non-exclusive. **Figure worth showing:** Figure 1, the driving policy that brakes on the brake light.
- **What it does:** shows that behavioural cloning, unaware of the causal structure, can suffer "causal misidentification", where "access to more information can yield worse performance", and resolves it with targeted interventions, environment interaction or expert queries (abstract).
- **Claim relevant here:** a driving policy that sees the dashboard "wrongly learns to apply the brake only when the brake light is on", while the same policy with the dashboard masked out drives well (Section 1, Figure 1).
- **How it relates:** Spicy Chicken's freeze is a case of a cue in the pictures that predicted the demonstrator's action in the data without causing it: the operator in the wrist camera's view at the start of every demonstration ([models, Spicy Chicken](../models/models.md#spicy-chicken)). The project removed the cue from the input, replacing those start frames with views of the arm with nobody near it ([training, data preparation that training depends on](../training/training.md#data-preparation-that-training-depends-on)), closer to the paper's masked dashboard than to its interventions.

### Diffusion policies as action lookup tables (He and others, 2025)

- **Citation:** Chengyang He, Xu Liu, Gadiel Sznaier Camps, Guillaume Sartoretti, Mac Schwager. "Demystifying Diffusion Policies: Action Memorization and Simple Lookup Table Alternatives". arXiv:2505.05787 (v1 read), 2025.
- **Opened:** `https://arxiv.org/html/2505.05787`, 2026-12-13. **Licence:** CC BY 4.0. **Figure worth showing:** Figure 3, the cup positions, including the interpolation test with the cup between training positions.
- **What it does:** argues that "diffusion policies essentially memorize an action lookup table" when data are sparse, finding the closest training image and recalling its action sequence, and proposes an explicit Action Lookup Table policy (abstract).
- **Claims relevant here:** a Diffusion Policy trained on 30 demonstrations of cup positions spread over the workspace (Section 3.3) re-executes training trajectories, and "in the InD-Interpolate cases", with the cup placed between training positions, "the Diffusion Policy outputs a trajectory that closely matches one of the four corresponding nearest-neighbor training trajectories" (Section 3.4). Its results table (Table 1) records pass or fail per scenario with ticks, not rates, so no numbers are copied here.
- **How it relates:** one reading of the held-out slots: asked for slot 4 or 5, which lie between the trained slots 3 and 6, both Isaac models mostly put the vial at slot 3 and never at slot 5 ([models, Isaac 0.5 Expert](../models/models.md#isaac-05-expert); [models, Isaac Apple](../models/models.md#isaac-apple)), as a policy that recalls the nearest trained release would. The paper studies a Diffusion Policy trained on 30 demonstrations of one task; the models here are large pretrained flow-matching models, and whether they recall trained releases was not tested. On 2026-11-25 the owner ruled out a table of fixed release poses per slot number as not generalisation ([results, what was decided about the held-out slots](../results/results.md#what-was-decided-about-the-held-out-slots)); the paper's point is that a policy can behave like a lookup table without being built as one.

### Bilinear Flow Policy (Jung and others, 2026)

- **Citation:** Wonsuhk Jung, Sundhar Vinodh Sangeetha, Chen Xu, Abhishek Gupta, Masha Itkina, Shreyas Kousik, Haruki Nishimura. "Bilinear Flow Policy: Distributional Extrapolation for Goal-Conditioned Visuomotor Imitation". arXiv:2610.05765 (v2 read), 2026.
- **Opened:** `https://arxiv.org/html/2610.05765`, 2026-12-13. **Licence:** CC BY 4.0. **Figure worth showing:** Figure 9, successes and failures at each hole of the 4 × 8 test-tube tray.
- **What it does:** goal-conditioned imitation with flow matching "often fails when goals lie outside the demonstration support"; the Bilinear Flow Policy (BFP) retrieves an "anchor" training example and models the unseen goal as that anchor plus a residual (abstract).
- **Claims relevant here:** in the real InsertPipette task the robot puts a pipette into a test tube in one of the holes of a 4 × 8 rack with 36 mm pitch; the goal given to the policy is the hole's discrete coordinate. Training has 133 demonstrations over 10 holes in a 2 × 5 region; the other 22 holes are tried 5 times each, 110 trials per method (Appendix A).
- **Numbers** (Table 2, real hardware, success rate SR in % and normalised dense reward ×100, mean ± standard error; PnPMug 50 in-distribution and 100 out-of-distribution trials, InsertPipette 30 and 110):

  | Split | Method | Metric | PnPMug | InsertPipette | Avg. |
  |---|---|---|---|---|---|
  | In-distribution | Flow | SR | 86 ±5 | 83 ±7 | 85 |
  | In-distribution | Flow | Reward | 95 ±2 | 92 ±3 | 93 |
  | In-distribution | BT | SR | 100 ±0 | 100 ±0 | 100 |
  | In-distribution | BT | Reward | 97 ±1 | 99 ±1 | 98 |
  | In-distribution | BFP | SR | 98 ±2 | 97 ±3 | 97 |
  | In-distribution | BFP | Reward | 99 ±1 | 99 ±1 | 99 |
  | Out-of-distribution | Flow | SR | 18 ±4 | 18 ±4 | 18 |
  | Out-of-distribution | Flow | Reward | 35 ±3 | 61 ±2 | 48 |
  | Out-of-distribution | BT | SR | 45 ±5 | 34 ±5 | 39 |
  | Out-of-distribution | BT | Reward | 62 ±4 | 70 ±2 | 66 |
  | Out-of-distribution | BFP | SR | 51 ±5 | 50 ±5 | 50 |
  | Out-of-distribution | BFP | Reward | 66 ±4 | 79 ±2 | 73 |

- **How it relates:** the published task closest to the vial racks: a rack of identical holes, most never demonstrated, and a flow-matching policy that fails at them. The differences matter: its goal arrives as a coordinate, not a word; its untrained holes lie outside the trained block, while slots 2, 4 and 5 lie between trained slots ([task and rig, racks, slots and the bin](../task-and-rig/task-and-rig.md#racks-slots-and-the-bin)); and it uses a Kinova arm and end-effector actions. Turning the slot number into a target position before the model acts, close to what this paper gives its policy, was set aside by the owner on 2026-11-27 ("isnt that hardcoding?", [results, what was decided about the held-out slots](../results/results.md#what-was-decided-about-the-held-out-slots)).

### ARNOLD (Gong and others, 2023)

- **Citation:** Ran Gong, Jiangyong Huang, Yizhou Zhao and 9 others. "ARNOLD: A Benchmark for Language-Grounded Task Learning With Continuous States in Realistic 3D Scenes". arXiv:2304.04321 (v2 read), 2023; ICCV 2023.
- **Opened:** `https://arxiv.org/html/2304.04321` and `https://arxiv.org/pdf/2304.04321`, 2026-12-13. **Licence:** arXiv non-exclusive. **Figure worth showing:** Figure 1, the benchmark's tasks and its novel goal states, objects and scenes.
- **What it does:** a simulated benchmark of 8 language-conditioned tasks with continuous goal states, such as how far to open a drawer, with splits for new objects, new scenes and new goal states (Figure 1).
- **Claims relevant here:** "Each task features 4 goal states specified by human language, one of which is reserved for novel state evaluation" (Table 2). "Performance drops for most models when transferring to Novel generalization splits, especially on the Novel State split" (Section 4.2).
- **Numbers** (Table 4, PDF, PerAct's average success rate (%) over the eight tasks per split; the second value is the one the paper prints in grey, "performances with the first-phase ground truth", checked on the rendered page):

  | Split | PerAct | PerAct with first-phase ground truth |
  |---|---|---|
  | Test | 42.47 | 55.24 |
  | Novel Object | 22.84 | 29.86 |
  | Novel Scene | 29.73 | 40.46 |
  | Novel State | 4.49 | 5.25 |
  | Any State | 16.36 | 25.30 |

- **How it relates:** the nearest benchmark to the held-out-slot test: a goal value named in words and never demonstrated. Its models fail most there, as the models here do at the held-out slots ([results, what is not solved](../results/results.md#what-is-not-solved)). Which of the four goal values is left out per task was not read.

### GemBench (Garcia and others, 2024)

- **Citation:** Ricardo Garcia, Shizhe Chen, Cordelia Schmid. "Towards Generalizable Vision-Language Robotic Manipulation: A Benchmark and LLM-guided 3D Policy". arXiv:2410.01345 (v2 read), 2024; ICRA 2025.
- **Opened:** `https://arxiv.org/html/2410.01345`, 2026-12-13. **Licence:** arXiv non-exclusive. **Figure worth showing:** Fig. 1, the 16 training tasks and the four test levels.
- **What it does:** a simulated benchmark of language-conditioned manipulation with seven action primitives and four levels of generalisation, and a 3D policy, 3D-LOTUS, with an LLM-guided variant, 3D-LOTUS++ (abstract).
- **Claims relevant here:** Level 1, "Novel placements", has "the same 16 tasks (31 variations) as the training set, but with new object placements randomly sampled within the robot's workspace"; Level 3 includes "Novel action-part compositions", for example opening the middle drawer after training on the bottom one (Section III-B).
- **Numbers** (Table III, success rate (%) on the four levels; L1 novel placements, L2 novel rigid objects, L3 novel articulated objects, L4 long-horizon tasks):

  | Method | L1 | L2 | L3 | L4 |
  |---|---|---|---|---|
  | Hiveformer | 60.3 ±1.5 | 26.1 ±1.4 | 35.1 ±1.7 | 0.0 ±0.0 |
  | PolarNet | 77.7 ±0.9 | 37.1 ±1.4 | 38.5 ±1.7 | 0.1 ±0.2 |
  | 3D diffuser actor | 91.9 ±0.8 | 43.4 ±2.8 | 37.0 ±2.2 | 0.0 ±0.0 |
  | RVT-2 | 89.1 ±0.8 | 51.0 ±2.3 | 36.0 ±2.2 | 0.0 ±0.0 |
  | 3D-LOTUS | 94.3 ±1.4 | 49.9 ±2.2 | 38.1 ±1.1 | 0.3 ±0.3 |
  | 3D-LOTUS++ | 68.7 ±0.6 | 64.5 ±0.9 | 41.5 ±1.8 | 17.4 ±0.4 |

- **How it relates:** its level 1 moves seen objects to new places in the workspace and its level 3 asks for new combinations of known parts; neither names a goal by a number. The per-task result for the middle drawer was not read.

### LangGap (Hou and Zhao, 2026)

- **Citation:** Yuchen Hou, Lin Zhao. "LangGap: Diagnosing and Closing the Language Gap in Vision-Language-Action Models". arXiv:2603.00592 (v1 read), 2026.
- **Opened:** `https://arxiv.org/html/2603.00592`, 2026-12-13. **Licence:** arXiv non-exclusive. **Figure worth showing:** Fig. 2, π0.5's success under each kind of change.
- **What it does:** varies the instruction while keeping the tabletop layout fixed, in four kinds of change (object, target, spatial description, action), to find what π0.5 understands of its instruction; builds a 99-task benchmark on LIBERO scenes where one layout carries many tasks (abstract; Section I).
- **Claims relevant here:** in the 13 "change target" tasks only the target location in the instruction changes, and "the model never redirects to an alternative target location" (Section III-B). Adding training data for the new tasks, which the authors call targeted data augmentation, raises success "from 0% to 90% with single-task training, and 0% to 28% with multi-task training" (abstract).
- **Numbers** (Table III, diagnostic results of π0.5, 20 episodes per task; Section III-B):

  | Category | Tasks | Episodes | Success | Rate |
  |---|---|---|---|---|
  | Original (LIBERO) | 40 | 800 | 750 | 93.8% |
  | Extended (Ours) | 59 | 1180 | 253 | 21.4% |
  | Total | 99 | 1980 | 1003 | 50.7% |
  | Change Object | 38 | 760 | 223 | 29.3% |
  | Change Target | 13 | 260 | 0 | 0.0% |
  | Spatial Description | 5 | 100 | 11 | 11.0% |
  | Drawer Action | 3 | 60 | 19 | 31.7% |

- **How it relates:** the same family as Plain Bagel, failing at a new target named in the instruction within a scene it knows. Its design principle, many instructions on one layout, is the principle of the 150 demonstrations recorded three times per layout ([demonstrations, why the 220 were recorded the way they were](../demonstrations/demonstrations.md#why-the-220-were-recorded-the-way-they-were)). Its fix trains on demonstrations of the new targets; here that means demonstrations at slots 2, 4 and 5, which the held-out slots exclude by definition ([demonstrations, held out](../demonstrations/demonstrations.md#held-out)).

### LIBERO-Plus (Fei and others, 2025)

- **Citation:** Senyu Fei, Siyin Wang, Junhao Shi and 10 others. "LIBERO-Plus: In-depth Robustness Analysis of Vision-Language-Action Models". arXiv:2510.13626 (v3 read), 2025.
- **Opened:** `https://arxiv.org/html/2510.13626`, 2026-12-13. **Licence:** arXiv non-exclusive. **Figure worth showing:** Figure 3, success with the instruction removed and with the target changed.
- **What it does:** perturbs LIBERO tasks along seven factors (camera, robot initial state, language, light, background, noise, layout) and finds that models "are largely insensitive to language variations, with further experiments revealing that models tend to ignore language instructions completely" (abstract).
- **Claims relevant here:** with the instruction replaced by an empty one, OpenVLA-OFT's success on the object suite "remained largely unchanged" (Section 4.1). When the target object in the instruction is replaced by another object in the same scene, "the model's success rate dropped nearly to zero" (Section 4.2, Finding 7), and "VLA models appear to rely more on fixed vision–action mappings than on fully exploiting language signals" (Finding 8).
- **Numbers** (Table 1, success rate (%) under each perturbation, for four of its ten models; Section 2.3):

  | Model | Original | Camera | Robot | Language | Light | Background | Noise | Layout |
  |---|---|---|---|---|---|---|---|---|
  | OpenVLA | 76.5 | 1.1 | 4.1 | 26.8 | 4.4 | 25.3 | 19.3 | 31.6 |
  | OpenVLA-OFT | 97.1 | 59.7 | 37.2 | 81.5 | 85.8 | 92.4 | 76.7 | 77.1 |
  | π0 | 94.2 | 15.8 | 6.6 | 61.0 | 79.6 | 78.5 | 79.4 | 70.4 |
  | π0-fast | 85.5 | 66.4 | 24.8 | 63.3 | 73.0 | 67.7 | 75.8 | 70.3 |

- **How it relates:** the same failure as the project's first destination failure, measured in simulation: when the picture is enough to act, the instruction is not read. It also shows small camera and start-state changes costing far more than light or background, which bears on the camera and rig changes the records list ([task and rig, camera position changes](../task-and-rig/task-and-rig.md#camera-position-changes)); no such effect was measured here.

### Robust skills, brittle grounding (Emukpere and others, 2026)

- **Citation:** David Emukpere, Romain Deffayet, Jean-Michel Renders. "Robust Skills, Brittle Grounding: Diagnosing Restricted Generalization in Vision-Language Action Policies via Multi-Object Picking". arXiv:2602.24143 (v1 read), 2026.
- **Opened:** `https://arxiv.org/html/2602.24143`, 2026-12-13. **Licence:** arXiv non-exclusive. **Figure worth showing:** Figure 1, the object placements under increasing randomisation.
- **What it does:** a simulated multi-object picking study (ManiSkill) that raises object placement variability step by step and leaves some object–location pairings out of training; for SmolVLA and π0.5, "execution of the manipulation primitive remains substantially more reliable than instruction-conditioned task success in harder regimes" (abstract).
- **Claims relevant here:** with each object trained in three of five regions, reach "is perfect on in-distribution pairings but collapses on held-out ones, showing that the policy no longer reliably approaches the instructed target"; the policies "struggle with compositional generalization once positional shortcuts are removed" (Section 4.2).
- **Numbers** (Table 2, along the spatial task ladder, %; Section 4.1):

  | Model | Regime | Success | Grasp-any | Reach |
  |---|---|---|---|---|
  | SmolVLA | Small jitter | 90 | 98 | 100 |
  | SmolVLA | Medium jitter | 37 | 48 | 93 |
  | SmolVLA | Large jitter | 41 | 50 | 100 |
  | SmolVLA | Full random | 2 | 12 | 4 |
  | π0.5 | Large jitter | 10 | 11 | 60 |
  | π0.5 | Full random | 6 | 15 | 16 |

  (Table 3, SmolVLA, small jitter, pairings seen in training (ID) and left out (OOD), %; Section 4.2):

  | Split | Success | Grasp-any | Reach |
  |---|---|---|---|
  | Pairings (ID) | 44 | 57 | 100 |
  | Pairings (OOD) | 0 | 31 | 2 |

- **How it relates:** the same split as in the records: Isaac 0.5 Expert picked up the right vial in 41 of 42 rollouts, while none of the 20 asked for slot 4 or 5 ended in the asked slot ([models, Isaac 0.5 Expert](../models/models.md#isaac-05-expert)). Its decomposed metrics play the part of this project's three outcome stages, which separate picking up the right vial from ending in the asked slot ([evaluation, the three outcome stages](../evaluation/evaluation.md#the-three-outcome-stages)). Its pairings concern which object to pick, not where to put it.

### RT-Trajectory (Gu and others, 2023)

- **Citation:** Jiayuan Gu, Sean Kirmani, Paul Wohlhart and 14 others. "RT-Trajectory: Robotic Task Generalization via Hindsight Trajectory Sketches". arXiv:2311.01977 (v2 read), 2023.
- **Opened:** `https://arxiv.org/html/2311.01977`, 2026-12-13. **Licence:** arXiv non-exclusive. **Figure worth showing:** Figure 5, success rates on the unseen tasks with human-drawn sketches.
- **What it does:** conditions a policy on a rough sketch of the gripper's trajectory drawn over the camera image, instead of on language, so that it can do new tasks whose motions it has not been taught by name (abstract).
- **Claim relevant here:** "The overall success rates of our methods, RT-Trajectory (2D) and RT-Trajectory (2.5D), are 50% and 67% respectively, which outperform our baselines by a large margin: RT-1 (16.7%), RT-2 (11.1%), RT-1-Goal (26%)" (Section 4.2, Unseen Task Generalization). "Restock Drawer" is to "Place objects into the desired position in the drawer" (Table 3).
- **Numbers** (Table 4, success rates on unseen tasks with human-drawn sketches; Appendix A.3):

  | Task | RT-Traj (2D) | RT-Traj (2.5D) | RT-1 | RT-2 | RT-1-goal |
  |---|---|---|---|---|---|
  | Place Fruit | 75% | 75% | 0% | 33% | 8% |
  | Upright and Move | 33% | 50% | 17% | 0% | 0% |
  | Move within Drawer | 67% | 100% | 33% | 0% | 17% |
  | Restock Drawer | 92% | 67% | 42% | 17% | 42% |
  | Pick from Chair | 0% | 38% | 0% | 0% | 17% |
  | Fold Towel | 75% | 75% | 0% | 0% | 0% |
  | Swivel Chair | 0% | 70% | 17% | 0% | 50% |
  | Overall | 50% | 67% | 17% | 11% | 26% |

- **How it relates:** a goal given as a drawn path reaches places that language-conditioned policies miss. Here the command is the only goal input, and a person drawing the path would hand the policy the slot; the owner set aside giving the policy a target position before it acts ([results, what was decided about the held-out slots](../results/results.md#what-was-decided-about-the-held-out-slots)).

## More training data from few demonstrations

The records hold no finding of this project about generative augmentation, video-model augmentation or synthetic demonstrations; this group states none. What the records do hold:

- every π0.5 and Isaac run trains with colour jitter, sharpness and a small shift and rotation of each image; FLUX has prompt dropout instead ([training, image augmentation](../training/training.md#image-augmentation));
- the operator-free start, which replaces the first frames of each demonstration with views of the arm with nobody near it, taken from other demonstrations and rollouts ([training, data preparation that training depends on](../training/training.md#data-preparation-that-training-depends-on));
- the held-out slots, never a destination in any demonstration on purpose ([demonstrations, held out](../demonstrations/demonstrations.md#held-out));
- the decision that the next demonstrations get a different wording of the command each ([demonstrations, how the commands are worded](../demonstrations/demonstrations.md#how-the-commands-are-worded)).

A reading of the works below, derived from what their authors state and not measured here: the three appearance methods keep every recorded action, so after them the data still hold no demonstration that ends at slot 2, 4 or 5. The two methods that make new motions would put demonstrations there, and a slot with demonstrations is no longer held out in the records' sense ([task and rig, the task](../task-and-rig/task-and-rig.md#the-task)).

### ROSIE (Yu and others, 2023)

- **Citation:** Tianhe Yu, Ted Xiao, Austin Stone and 10 others. "Scaling Robot Learning with Semantically Imagined Experience". arXiv:2302.11550 (v1 read), 2023.
- **Opened:** `https://arxiv.org/html/2302.11550`, 2026-12-13. **Licence:** arXiv non-exclusive.
- **What it does:** uses text-to-image diffusion models to inpaint unseen objects, backgrounds and distractors into existing robot data; policies trained on it solve tasks with new objects and are more robust to new distractors (abstract).
- **Claim relevant here:** "we only augment the appearance of the objects and scenes, and do not generate new motions" (Section 7).
- **How it relates:** its target is appearance. Appearance did vary in the first 100 demonstrations, the light fading and the bin moving between sittings ([demonstrations, the 100 demonstrations](../demonstrations/demonstrations.md#the-100-demonstrations)); for the held-out slots, see the reading above.

### RoboEngine (Yuan and others, 2025)

- **Citation:** Chengbo Yuan, Suraj Joshi, Shaoting Zhu, Hang Su, Hang Zhao, Yang Gao. "RoboEngine: Plug-and-Play Robot Data Augmentation with Semantic Robot Segmentation and Background Generation". arXiv:2503.18738 (v2 read), 2025.
- **Opened:** `https://arxiv.org/html/2503.18738`, 2026-12-13. **Licence:** CC BY 4.0. **Figure worth showing:** Fig. 4, the augmentations of each method and the six evaluation scenes.
- **What it does:** a toolkit that segments the robot and generates new backgrounds; from demonstrations in one scene, policies generalise to six new scenes, "achieving a more than 200% performance improvement compared to the no-augmentation baseline" (abstract).
- **Claim relevant here:** "our project focuses on solving visual generalization, not spatial generalization" (Section IV-C).
- **Numbers** (Table II, behaviour score / success rate on real robots, data from one scene, evaluation in 6 new scenes; Section IV-B):

  | Method | Fold Towel (Good Grasp) | Fold Towel (Finish) | Put Mouse (Good Grasp) | Put Mouse (Finish) | Average |
  |---|---|---|---|---|---|
  | No aug | 0.36 / 40.6% | 0.29 / 15.6% | 0.15 / 6.0% | 0.07 / 0.0% | 0.20 / 15.6% |
  | Inpainting | 0.36 / 40.6% | 0.34 / 34.4% | 0.63 / 12.5% | 0.10 / 0.0% | 0.24 / 21.8% |
  | Background | 0.50 / 53.1% | 0.54 / 62.5% | 0.46 / 37.5% | 0.32 / 18.8% | 0.45 / 43.0% |
  | ImageNet | 0.50 / 53.1% | 0.52 / 62.5% | 0.56 / 43.7% | 0.39 / 18.8% | 0.48 / 44.5% |
  | Texture | 0.50 / 50.0% | 0.54 / 62.5% | 0.63 / 56.2% | 0.44 / 25.0% | 0.51 / 48.4% |
  | RoboEngine | 0.56 / 56.2% | 0.59 / 68.7% | 0.79 / 75.0% | 0.58 / 43.7% | 0.62 / 60.9% |

- **How it relates:** a method for new tables and backgrounds; by its authors' own statement not a method for new positions such as the held-out slots.

### Augmentron (Tandon and others, 2026)

- **Citation:** Tanay Tandon, Aseem Doriwala, Jade Choghari, Catherine Weaver, Pragna Mannam. "Augmentron: Scalable Multi-View Visual Augmentation for Robot Learning". arXiv:2611.09145 (v1 read), 2026; accepted to the 8th Robot Learning Workshop at NeurIPS 2026.
- **Opened:** `https://arxiv.org/html/2611.09145`, 2026-12-13. **Licence:** CC BY 4.0. **Figure worth showing:** Figure 4, pooled success of each recipe.
- **What it does:** builds reusable scene representations and renders them through the recorded camera poses, so the augmented views agree across cameras and over time, "while preserving the robot, task objects, actions, and annotations" (abstract); it transforms a demonstration's look "while preserving its robot state, actions, language labels, and timing" (Section 3).
- **Claim relevant here:** all policies are fine-tuned from π0.5 with the LeRobot library, on 1,793 demonstrations with fixed and wrist cameras (Section 4.1). Replacing half the real data with augmented data, at the same data volume and 30,000 steps, raises pooled success in all three conditions (Section 5.1).
- **Numbers** (Table 1, success rate (%), 50 rollouts per task cell and 150 per pooled cell; ID in-distribution, OOD distractors, OOD workspace surface):

  | Steps | Recipe | Effective volume | ID Cup | ID Towel | ID Vase | ID Pooled | Distractors Cup | Distractors Towel | Distractors Vase | Distractors Pooled | Workspace Cup | Workspace Towel | Workspace Vase | Workspace Pooled |
  |---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
  | 30k | Real | 1× | 86 | 68 | 46 | 66.7 | 16 | 26 | 12 | 18.0 | 78 | 54 | 20 | 50.7 |
  | 30k | Aug. 50/50 | 1× | 72 | 88 | 70 | 76.7 | 52 | 52 | 32 | 45.3 | 80 | 94 | 28 | 67.3 |
  | 30k | Aug. 33/67 | 3× | 80 | 80 | 44 | 68.0 | 76 | 64 | 12 | 50.7 | 62 | 88 | 26 | 58.7 |
  | 45k | Aug. 33/67 | 3× | 82 | 72 | 60 | 71.3 | 74 | 80 | 44 | 66.0 | 70 | 84 | 28 | 60.7 |
  | 45k | RoboEngine | 2× | 70 | 82 | 20 | 57.3 | 60 | 86 | 14 | 53.3 | 78 | 40 | 6 | 41.3 |
  | 45k | Masked Noise | 2× | 86 | 94 | 26 | 68.7 | 62 | 88 | 6 | 52.0 | 62 | 76 | 6 | 48.0 |

- **How it relates:** the same family, library and kind of cameras as the π0.5 runs here ([models, Plain Bagel](../models/models.md#plain-bagel)). Its gains are against distractors and new surfaces, not new goal positions. Its one placement task, the cup on a saucer, did worse in-distribution with augmentation, 86 against 72, one task with 50 rollouts per cell.

### DIAL (Xiao and others, 2022)

- **Citation:** Ted Xiao, Harris Chan, Pierre Sermanet, Ayzaan Wahid, Anthony Brohan, Karol Hausman, Sergey Levine, Jonathan Tompson. "Robotic Skill Acquisition via Instruction Augmentation with Vision-Language Models". arXiv:2211.11736 (v3 read), 2022; RSS 2023.
- **Opened:** `https://arxiv.org/html/2211.11736`, 2026-12-13. **Licence:** arXiv non-exclusive. **Figure worth showing:** Fig. 4, the same starting scene with different instructions followed.
- **What it does:** Data-driven Instruction Augmentation for Language-conditioned control: a fine-tuned CLIP labels existing demonstrations with new instructions, "alternative phrasings" and spatial descriptions, from which language-conditioned policies are trained (abstract).
- **Claim relevant here:** "For both the Spatial Tasks and Rephrased tasks, we observe that these baseline instruction augmentation methods without visual grounding resulted in worse performance compared to the no instruction augmentation" (Section V-B).
- **Numbers** (Table III, success on 60 novel instructions, 80 evaluations per policy; Section V-B):

  | Instruction augmentation | Spatial tasks | Rephrased tasks | Semantic tasks | Overall |
  |---|---|---|---|---|
  | None | 46.0% | 60.0% | 15.4% | 42.5% |
  | Gaussian Noise | 36.0% | 40.0% | 23.1% | 33.8% |
  | Word-level Synonyms | 28.0% | 46.7% | 7.7% | 27.5% |
  | LLM-proposed Instructions | 28.0% | 46.7% | 23.1% | 30.0% |
  | DIAL (ours) | 68.0% | 66.7% | 30.8% | 60.0% |

- **How it relates:** the owner decided that the next demonstrations get a different wording of the command each ([demonstrations, how the commands are worded](../demonstrations/demonstrations.md#how-the-commands-are-worded)); the first 100 had many wordings, and the models trained on them had not learned to read the numbers. In DIAL, rewordings made without looking at the scene, synonyms and language-model proposals, did worse than no rewording on rephrased and spatial instructions. Its instructions name objects and relations, not slot numbers, and its robot is a mobile manipulator.

### MimicGen (Mandlekar and others, 2023)

- **Citation:** Ajay Mandlekar, Soroush Nasiriany, Bowen Wen, Iretiayo Akinola, Yashraj Narang, Linxi Fan, Yuke Zhu, Dieter Fox. "MimicGen: A Data Generation System for Scalable Robot Learning using Human Demonstrations". arXiv:2310.17596 (v1 read), 2023; CoRL 2023.
- **Opened:** `https://arxiv.org/html/2310.17596`, 2026-12-13. **Licence:** arXiv non-exclusive.
- **What it does:** generates "over 50K demonstrations across 18 tasks with diverse scene configurations, object instances, and robot arms from just ∼200 human demonstrations" by adapting object-centric pieces of human demonstrations to new scenes (abstract).
- **Claims relevant here:** each piece is transformed as a sequence of end-effector target poses relative to its object (Section 4.2); this assumes a "delta end effector pose action space" (Section 3, Assumption 1) and object pose estimates at the start of each subtask (Section 7). On a real arm, 10 source demonstrations in narrow regions of the workspace yielded 200 or 100 generated ones over large regions (Section 6.4).
- **How it relates:** a way to cover new positions with demonstrations. The models here output joint targets ([starting checkpoints](#the-starting-checkpoints); [π0](#pi0-physical-intelligence-2024)), not end-effector poses, and the records describe no object pose estimates on this rig, so it would need both. Used at slots 2, 4 and 5 it ends the held-out test; see the reading above.

### DemoGen (Xue and others, 2025)

- **Citation:** Zhengrong Xue, Shuying Deng, Zhenyang Chen, Yixuan Wang, Zhecheng Yuan, Huazhe Xu. "DemoGen: Synthetic Demonstration Generation for Data-Efficient Visuomotor Policy Learning". arXiv:2502.16932 (v1 read), 2025.
- **Opened:** `https://arxiv.org/html/2502.16932`, 2026-12-13. **Licence:** arXiv non-exclusive. **Figure worth showing:** Fig. 2, the spatial effective range of a policy against where its demonstrations were.
- **What it does:** from one human demonstration per task, generates demonstrations at new object configurations by adapting the action trajectory and editing 3D point clouds (abstract).
- **Claim relevant here:** in its study of 3D Diffusion Policy on a button task, "the spatial effective range of visuomotor policies is closely tied to the distribution of object configurations seen in the demonstrations. Specifically, the effective range can be approximated by the union of the areas surrounding the demonstrated object placements", and it shrinks as the task needs more precision (Section III-A).
- **Numbers** (Table III, real-world success rate (%) at the evaluated configurations, 530 rollouts over 8 tasks, 5 repetitions per configuration; "Source" is the policy trained on the source demonstrations; Section VI):

  | | Spatula-Egg | Flower-Vase | Mug-Rack | Dex-Cube | Dex-Rollup | Dex-Drill | Dex-Coffee | Fruit-Basket | Averaged |
  |---|---|---|---|---|---|---|---|---|---|
  | Source | 10.0 | 6.3 | 6.3 | 10.0 | 8.3 | 11.1 | 11.1 | 25.0 | 11.0 |
  | DemoGen | 88.0 | 82.5 | 85.0 | 78.0 | 76.7 | 55.6 | 40.0 | 90.8 | 74.6 |

- **How it relates:** consistent with the main finding, trained destinations reached far more often than held-out ones ([results, what is not solved](../results/results.md#what-is-not-solved)), though the study uses point clouds and 3D Diffusion Policy, not camera images and a pretrained vision-language-action model. Its fix makes demonstrations at the new positions; see the reading above.

## How others evaluate

The project's arm tests are scored from the operator's notes into three outcome stages, and a run's score is a mean over the 12 rack slots ([evaluation, how a rollout is scored](../evaluation/evaluation.md#how-a-rollout-is-scored); [evaluation, the score of a run](../evaluation/evaluation.md#the-score-of-a-run)). The record itself lists what the numbers cannot say ([evaluation, what the numbers cannot say](../evaluation/evaluation.md#what-the-numbers-cannot-say)). Two entries above also bear on this: MolmoAct2's partial credit for reaching, picking up and placing, with 15 trials per task ([MolmoAct2](#molmoact2-allen-institute-for-ai-2026)), and LeRobot's comparison of sync and asynchronous inference on 10 episodes ([LeRobot](#lerobot-hugging-face-2026)).

### Robot learning as an empirical science (Kress-Gazit and others, 2024)

- **Citation:** Hadas Kress-Gazit, Kunimatsu Hashimoto, Naveen Kuppuswamy, Paarth Shah, Phoebe Horgan, Gordon Richardson, Siyuan Feng, Benjamin Burchfiel. "Robot Learning as an Empirical Science: Best Practices for Policy Evaluation". arXiv:2409.09491 (v2 read), 2024.
- **Opened:** `https://arxiv.org/html/2409.09491`, 2026-12-13. **Licence:** CC BY 4.0.
- **What it does:** argues that papers often report a success rate "with little to no information regarding the number of runs, the initial conditions, and the success criteria", and proposes "explicitly reporting the experimental conditions, evaluating several metrics designed to complement success rate, conducting statistical analysis, and adding a qualitative description of failures modes" (abstract).
- **Claims relevant here:** "there must be a clear, detailed, and unambiguous definition of success" (Section 2.1); success criteria are defined ahead of time, and "We advocate for the behavior designer to be the person writing the criteria, but not the person evaluating" (Section 2.3); "Providing a point estimate for success and performance metrics can be misleading", so results get interval estimates, bounds or a Bayesian analysis (Section 4.2).
- **How it relates:** the project writes its outcome stages down and keeps the operator's notes as the score ([evaluation, decisions behind the scoring](../evaluation/evaluation.md#decisions-behind-the-scoring)); its run scores are point estimates over a few rollouts per slot, without intervals, which is the gap Section 4.2 names.

## Where the comparison is weak

- **Robots and settings.** This project uses one low-cost SO-101 arm with five colour cameras ([task and rig](../task-and-rig/task-and-rig.md#the-arm)). Of the works on the main finding, BFP used a Kinova Gen3, the shortcut study's real test an AgileX PIPER, MolmoAct2's and LeRobot's tables an SO-100; ARNOLD's results table, GemBench, LangGap, LIBERO-Plus, the brittle-grounding study and DemoGen's study of the effective range are in simulation.
- **Policies.** Only LangGap (π0.5), LIBERO-Plus (π0 and π0-fast), the brittle-grounding study (SmolVLA and π0.5), the shortcut study (π0) and Augmentron (π0.5) test a family used here, and none tests Isaac 0.5 or FLUX 3 Action. The others test PerAct, 3D policies, a Diffusion Policy trained on 30 demonstrations, 3D Diffusion Policy, RT-1 and RT-2, or a flow policy on a frozen pretrained image encoder.
- **How the goal is given.** Here the destination is a slot number in a typed sentence. BFP gives a coordinate, RT-Trajectory a drawn path, ARNOLD a goal value in words, LangGap, LIBERO-Plus and the brittle-grounding study a named target or object; the lookup-table study and DemoGen give no goal beyond the picture.
- **Where the untried goals lie.** Slots 2, 4 and 5 lie between trained slots 1, 3 and 6. BFP's untrained holes lie outside the trained block; only the lookup-table study's "InD-Interpolate" test places the goal between trained positions. Which ARNOLD goal value is left out was not read.
- **Task size.** The project's sets are 100 and 220 demonstrations of 32 and 48 moves of one task ([demonstrations, the two training sets](../demonstrations/demonstrations.md#the-two-training-sets)). The papers range from 30 demonstrations of one task (the lookup-table study) and 133 for one rack task (BFP) to 1,793 over three tasks (Augmentron), and to pretraining on up to a million hours of video (Isaac 0.5).
- **Metrics and counts.** The project's score is a mean over the 12 rack slots of the share of rollouts in the asked slot ([evaluation, the score of a run](../evaluation/evaluation.md#the-score-of-a-run)), from a few rollouts per slot ([evaluation, what the numbers cannot say](../evaluation/evaluation.md#what-the-numbers-cannot-say)). The papers report success rates per trial, with counts that differ from paper to paper (110 trials per method at BFP's untrained holes, 260 change-target episodes in LangGap, 50 rollouts per task cell in Augmentron, 15 trials per task in MolmoAct2's Table 7), or a shortcut degree, a behaviour score, a similarity score or a reward; none of their numbers can be set beside the project's score.
- **Fixes and the project's rules.** Several fixes in these papers give the policy the goal as a position (BFP, RT-Trajectory) or add demonstrations at the untried goals (LangGap, MimicGen, DemoGen). The owner's decisions on what counts for the held-out slots rule out a lookup table and set aside turning the slot number into a target before acting ([results, what was decided about the held-out slots](../results/results.md#what-was-decided-about-the-held-out-slots)); the held-out definition rules out demonstrations there.

## Not opened

No claim in this record rests on any of these.

- The model cards of `black-forest-labs/flux-3-action-so101` and `black-forest-labs/flux-3-action-base`: gated; their public metadata and the FLUX 3 Action page were read instead.
- Two works the FLUX 3 Action page cites: Karras et al. 2024, "Analyzing and Improving the Training Dynamics of Diffusion Models" (arXiv:2312.02696; its arXiv HTML version was not available, and its PDF was not read), and Chefer et al. 2026, "Self-Supervised Flow Matching for Scalable Multi-Modal Synthesis" (not looked up).
- Candidate works not opened, for want of a tie to what this project did or found that the works above do not already cover: Diffusion Policy, OpenVLA, Octo, RT-1, RT-2, SmolVLA, a GR00T N1.5 report, CLIPort, PerAct, VIMA, BC-Z, LIBERO, THE COLOSSEUM, the rectified-flow papers, DexMimicGen, SkillMimicGen, GenAug, CACTI, GreenAug, DreamGen, Cosmos-Transfer, domain randomisation, SIMPLER and RoboArena, and LingBot-VA, the model considered and not trained ([models, planned and considered](../models/models.md#planned-and-considered)). For most of them the arXiv listing (title, authors, date, licence) and the HTML version were downloaded, but their text was not read, so they carry no claim; OpenVLA, π0-fast, RT-1, RT-2, PerAct, RVT-2 and SmolVLA appear above only as rows of other papers' tables.

## Not verified

- The numbers quoted from the papers are as their authors report them; none was reproduced, and none is a measurement of this project.
- Section, figure and table numbers are those of the arXiv version read; a published version may number them differently. Venues are as the arXiv entry gives them and were not checked elsewhere; a search result points to an ICLR 2026 listing of the LeRobot paper, which was not opened.
- Licences are as the arXiv abstract pages stated them on 2026-12-13. Whether any figure may be shown is a separate decision; the non-exclusive licence gives readers no right to reuse figures.
- Whether the RTC mode of the π0.5 runs follows the paper exactly: LeRobot's implementation says it is based on the paper's released simulation code; it was not compared line by line.
- The code read for the RTC and FLUX statements is the LeRobot version the lab pins today (`lab/pyproject.toml`, which records the workstation's packages as of 2026-12-05). The RTC runs and both FLUX runs were in October, from the workstation's checkout of that time; that code was not compared with the pinned commit.
- `lab/training/isaac/finetune.py` said the Isaac report measures expert-only training against full fine-tuning in its Table 12. In the version read (v2), Table 12 is a comparison of control recipes, and no such measurement was found. On 2026-12-13, at Sari Abdan's request, the comment was changed to say what Section 7.1 says instead; the code itself did not change.
- What the gated card of `black-forest-labs/flux-3-action-so101` says, what its `lora.json` holds, and whether that checkpoint is the SO-101 fine-tune the FLUX 3 Action page describes. The models record's 8 by 8 cells of the FLUX picture ([models, Crispy Falafel](../models/models.md#crispy-falafel)) were not found in the page as read.
- How the weights of `lerobot/pi05_base` relate to Physical Intelligence's own released checkpoints.
- The SO-101 results of FLUX 3 Action are videos (Figures 17 to 20); no success counts for them were read.
- "How it relates" in each entry is a reading, not a test: no model here was tested for lookup-like recall, for the effect of a frozen backbone, or for any fix these papers propose.
