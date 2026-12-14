"""Shared parts of the Related work pages' figures (docs/topics/related/<page>/index.md).

Registers no figure. The three pages explain one record, the related-work record
(`docs/topics/related-work/related-work.md`), and every word and number a figure prints is
taken from it. A phrase is asserted with `quote`, which reads the record as text (a
Markdown link counts as its words, bold and code marks are dropped) and stops the run when
the record no longer says it. A redrawn chart reads the cells of the paper's table as the
record copies them (`table`), and asserts every row it draws as the record writes it.

What is here:
- `WORKS`: the 32 works, each with the record's phrases a card shows;
- `Chart` and `chart_figure`: a bar chart redrawn from one work's table, with single-choice
  rows (a metric, a model, a split), on/off kinds of bar and, where the chapter sets it
  beside this project, a separate strip with the record's warning that the two do not compare;
- `picker`: a figure listing a page's works; picking one shows its card, with its chart on a phone; the wide
  drawing names the figure that holds the chart instead, so that it fits on a laptop's screen.

Colours follow docs/development/conventions.md: the papers' numbers are teal (one kind),
told apart by fill only (solid, hatched, outlined, tinted); this project's models keep their
family's colour; grey is context.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Callable

import core
import overview
from core import DIM, INK, LINE, SUB, WIDE, Drawn, Legend, Option, Panel, Row, Size, Takeaway, esc, line, rect, t, text_width
from mt_parts import ACCENT, PHONE, picked_ring

REC = "docs/topics/related-work/related-work.md"
RESULTS = "docs/topics/results/results.md"
says = overview.says
RECORD_PAGE = "related-work-record.html"   # the record as the site lists it
GREY = core.P.sub
BLUE = core.family_color("pi05")
VIOLET = core.family_color("isaac")


# ── The record as text ─────────────────────────────────────────────────────────────────────
def clean(s: str) -> str:
    """Markdown as a reader reads it: a link counts as its words, bold and code marks go."""
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
    return " ".join(s.replace("**", "").replace("`", "").split())


_TEXT: dict[int, str] = {}


def record(data: core.Data) -> str:
    key = id(data)
    if key not in _TEXT:
        _TEXT[key] = clean(data.text(REC))
    return _TEXT[key]


def quote(data: core.Data, phrase: str) -> str:
    """The phrase, after asserting that the record says it, word for word."""
    assert clean(phrase) in record(data), f"{REC} no longer says “{phrase}”; fix the figure or the page"
    return phrase


def section(data: core.Data, heading: str) -> str:
    """The raw text of a `###` section of the record, up to the next heading."""
    text = data.text(REC)
    # A heading may end in an explicit id, `{#pi0-…}`: the π ids are spelled in ASCII there.
    start = min(i for i in (text.find(f"\n### {heading}\n"), text.find(f"\n### {heading} {{#")) if i >= 0)
    end = min([i for i in (text.find("\n### ", start + 5), text.find("\n## ", start + 5)) if i > 0])
    return text[start:end]


def table(data: core.Data, heading: str, number: int = 0) -> list[list[str]]:
    """The `number`-th Markdown table of a work's section, header first, cells stripped.

    Every row line is asserted against the record as written (`says`), so a drawn value
    cannot leave the record."""
    tables, cur = [], []
    for raw in section(data, heading).split("\n"):
        ln = raw.strip()
        if ln.startswith("|"):
            if not re.fullmatch(r"\|(\s*:?-+:?\s*\|)+", ln):
                says(data, REC, ln)
                cur.append([c.strip() for c in ln.strip("|").split("|")])
        elif cur:
            tables.append(cur)
            cur = []
    if cur:
        tables.append(cur)
    return tables[number]


def lookup(rows: list[list[str]], row: str, col: str) -> str:
    """A cell by its row name (first cell) and its column name."""
    head = rows[0]
    for r in rows[1:]:
        if r[0] == row:
            return r[head.index(col)]
    raise KeyError(f"no row {row!r}")


def number(cell: str) -> tuple[float, float | None]:
    """The value of a cell such as "86 ±5", "93.8%", "97ms" or "0.36 / 40.6%" (the first value)."""
    m = re.match(r"\s*(-?[\d.]+)\s*(?:%|ms)?\s*(?:±\s*([\d.]+))?", cell)
    assert m, f"no number in {cell!r}"
    return float(m[1]), (float(m[2]) if m[2] else None)


def glance(data: core.Data) -> dict[str, dict[str, str]]:
    """The record's table of the works at a glance, by the work's name in it."""
    out = {}
    for m in re.finditer(r"^\| \[([^\]]+)\]\(#([^)]+)\) \| (\w+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|$",
                         data.text(REC), re.M):
        out[m[1]] = {"anchor": m[2], "group": m[3], "used": m[4].strip(), "licence": m[5].strip(),
                     "numbers": m[6].strip(), "figure": m[7].strip()}
    assert len(out) == 32, f"the record's table lists {len(out)} works, not 32"
    return out


# ── The works ──────────────────────────────────────────────────────────────────────────────
@dataclass
class Work:
    key: str
    name: str            # the work's name in the record's table at a glance
    head: str            # its section heading in the record
    page: str            # related-policies, related-goals or related-data
    who: str             # the author list as the citation gives it
    year: str
    what: str            # phrases of the record, word for word
    claim: str | None
    used: str | None
    relates: str | None
    link: str            # the paper, or the page or repository read

    def anchor(self, data) -> str:
        return glance(data)[self.name]["anchor"]


def arxiv(i: str) -> str:
    return f"https://arxiv.org/abs/{i}"


WORKS = [
    # ── Robot policies that read commands ──
    Work("pi0", "π0", "π0 (Physical Intelligence, 2024)", "related-policies",
         "Kevin Black, Noah Brown, Danny Driess and 21 others", "2024",
         "a generalist robot policy built on a pretrained vision-language model (PaliGemma), with \"a separate action "
         "expert that produces continuous actions via flow matching\" (Figure 1)",
         "the model predicts an action chunk of future actions, \"we use H=50 for our tasks\"",
         "π0 was one of the August policies",
         "π0.5 is \"a new model based on π0\" (π0.5's abstract), so its backbone with a flow-matching action expert and "
         "chunks of 50 carries over to every π0.5 model here", arxiv("2410.24164")),
    Work("pi05", "π0.5", "π0.5 (Physical Intelligence, 2025)", "related-policies",
         "Physical Intelligence, Kevin Black, Noah Brown and 33 others", "2025",
         "a model based on π0 that is co-trained on data from several robots, high-level subtask prediction and web data",
         "\"Including web data (WD) is important for out-of-distribution (OOD) performance in particular\" when following "
         "language about unseen object categories (Section V-C, Figure 11)",
         "lerobot/pi05_base is the start of Spicy Chicken, Mango Rice and Plain Bagel",
         "nothing like the paper's web-data co-training is kept during fine-tuning", arxiv("2504.16054")),
    Work("paligemma", "PaliGemma", "PaliGemma (Google, 2024)", "related-policies",
         "Lucas Beyer, Andreas Steiner, André Susano Pinto and 32 others", "2024",
         "\"an open Vision-Language Model (VLM) that is based on the SigLIP-So400m vision encoder and the Gemma-2B "
         "language model\"", None,
         "lerobot/pi05_base names google/paligemma-3b-pt-224 as its base model",
         "the vision-language part of every π0.5 model here; the command is read through its tokenizer and language model",
         arxiv("2407.07726")),
    Work("fast", "FAST", "FAST (Physical Intelligence, 2025)", "related-policies",
         "Karl Pertsch, Kyle Stachowicz, Brian Ichter, Danny Driess, Suraj Nair, Quan Vuong, Oier Mees, Chelsea Finn, "
         "Sergey Levine", "2025",
         "a compression-based action tokenizer built on the discrete cosine transform",
         "\"We use quantiles to be robust to outlier actions\" (Section V-B, The FAST Tokenization Algorithm)",
         "the runs here train the continuous heads. Its quantile normalisation is the one the π0.5 runs use.", None,
         arxiv("2501.09747")),
    Work("ki", "Knowledge insulation", "Knowledge insulation (Physical Intelligence, 2025)", "related-policies",
         "Danny Driess, Jost Tobias Springenberg, Brian Ichter and 8 others", "2025",
         "studies VLAs with a continuous diffusion or flow-matching action expert, \"showing that naively including such "
         "experts significantly harms both training speed and knowledge transfer\"",
         "\"the π0 recipe by itself … leads to degradation in terms of both language following and training speed, as the "
         "gradients from the action expert degrade the pre-trained VLM backbone\" (Section 2)",
         "no; the LeRobot π0.5 trains the action expert and backbone together",
         "a reason, not tested here, why a full fine-tune of π0.5 on a few hundred demonstrations might lose language "
         "following", arxiv("2505.23705")),
    Work("flow", "Flow matching", "Flow matching (Lipman and others, 2022)", "related-policies",
         "Yaron Lipman, Ricky T. Q. Chen, Heli Ben-Hamu, Maximilian Nickel, Matt Le", "2022",
         "\"a simulation-free approach for training CNFs based on regressing vector fields of fixed conditional "
         "probability paths\"", None,
         "the training objective of the π0.5 action expert (\"Training objective: flow matching\", the lerobot/pi05_base "
         "card) and of Isaac's Flow expert",
         "the generative action heads whose behaviour at untrained goals the Bilinear Flow Policy and the lookup-table "
         "study examine", arxiv("2210.02747")),
    Work("isaac", "Isaac 0.5", "Isaac 0.5 (Perceptron, 2026)", "related-policies", "Perceptron Team", "2026",
         "a 36-billion-parameter open-weight model with one sparse backbone for video perception, embodied reasoning and "
         "robot control", "end-to-end fine-tuning stays their default (Section 7.1)",
         "both Isaac models start from that checkpoint and train only the action expert, because training all 36 billion "
         "parameters needs more memory than the project's GPUs have",
         "For both Isaac models, none of the 20 rollouts asked for slot 4 or 5 ended in the asked slot",
         arxiv("2612.07098")),
    Work("flux", "FLUX 3 Action", "FLUX 3 Action (Black Forest Labs, 2026)", "related-policies", "Black Forest Labs",
         "2026", "\"an open-weight 7B world-action-model derived from our multimodal FLUX 3 backbone\", pretrained mostly "
         "on video",
         "\"We observed EMA to be critical both for performance and for reliably comparing ablation sweeps\"",
         "Crispy Falafel and Sweet Corn, trained with lab/training/flux/train.sh",
         "the page as read does not name the training objective of the action heads",
         "https://bfl.ai/models/flux-3-action"),
    Work("lora", "LoRA", "LoRA (Hu and others, 2021)", "related-policies",
         "Edward J. Hu, Yelong Shen, Phillip Wallis, Zeyuan Allen-Zhu, Yuanzhi Li, Shean Wang, Lu Wang, Weizhu Chen",
         "2021", "\"freezes the pre-trained model weights and injects trainable rank decomposition matrices into each "
         "layer of the Transformer architecture, greatly reducing the number of trainable parameters for downstream "
         "tasks\"", None,
         "about 137 million parameters train while the 7-billion-parameter base stays frozen",
         "the paper tests language models, not robot policies; it is the source of the adapter method, not evidence about "
         "it here", arxiv("2106.09685")),
    Work("act", "ACT", "ACT and action chunking (Zhao and others, 2023)", "related-policies",
         "Tony Z. Zhao, Vikash Kumar, Sergey Levine, Chelsea Finn", "2023",
         "Action Chunking with Transformers (ACT), \"a generative model over action sequences\"",
         "\"the policy predicts the target joint positions for the next k timesteps, rather than just one step at a time. "
         "This reduces the effective horizon of the task by k-fold, mitigating compounding errors\", with temporal "
         "ensembling for smoothness (Section I)",
         "all three families run action chunks of joint targets: π0.5 runs 15 of 50, Isaac 30 of 60, FLUX replans every 32",
         None, arxiv("2304.13705")),
    Work("groot", "GR00T N1", "GR00T N1 (NVIDIA, 2025)", "related-policies",
         "NVIDIA: Johan Bjorck and 40 others, listed alphabetically", "2025",
         "a Vision-Language-Action (VLA) model with a dual-system architecture",
         "\"GR00T N1 uses flow-matching (Lipman et al.) to learn action generation\"",
         "the August GR00T N1.5, set up on the earlier rig and not carried through",
         "no GR00T model was tested on the vial task", arxiv("2503.14734")),
    Work("rtc", "Real-time chunking", "Real-time chunking (Black and others, 2025)", "related-policies",
         "Kevin Black, Manuel Y. Galliker, Sergey Levine", "2025",
         "an inference-time method, \"applicable to any diffusion- or flow-based VLA out of the box with no re-training\"",
         "action chunking alone \"does not fully address the latency problem, leading to pauses or out-of-distribution "
         "jerky movements at chunk boundaries\" (abstract)",
         "the π0.5 models were run either in sync mode, where the arm waits at each replan, or with RTC",
         "the paper's latencies are for π0.5 on an RTX 4090; the project's RTC rate was never logged",
         arxiv("2506.07339")),
    Work("lerobot", "LeRobot", "LeRobot (Hugging Face, 2026)", "related-policies",
         "Remi Cadene, Simon Aliberts, Francesco Capuano and 14 others", "2026",
         "an open-source library that integrates across the entire robot learning stack", None,
         "the lab's code runs on LeRobot 0.6.2, a fork pinned to a commit",
         "the paper's sync and async are the same split as the project's sync mode and RTC", arxiv("2602.22818")),
    Work("so101", "SO-101 arm", "The SO-101 arm (The Robot Studio and Hugging Face)", "related-policies",
         "The Robot Studio", "repository",
         "the parts are 3D printed", "\"The leader arm is always 7.4V for the SO101\"",
         "the arm of this project, a leader and a follower",
         "Which motor version the follower has is not in the records.",
         "https://github.com/TheRobotStudio/SO-ARM100"),
    Work("molmoact2", "MolmoAct2", "MolmoAct2 (Allen Institute for AI, 2026)", "related-policies",
         "Haoquan Fang, Jiafei Duan, Donovan Clay and 26 others", "2026",
         "an open action reasoning model on a vision-language backbone specialised for embodied reasoning",
         "the MolmoAct2-SO100/101 Dataset is curated \"from 1,222 public LeRobot datasets contributed by 377 users\"",
         "Isaac's SO-100/101 checkpoint was fine-tuned on this dataset",
         "its partial credit for reaching, picking up and placing is close to this project's three outcome stages",
         arxiv("2605.02881")),
    # ── Reaching goals the demonstrations never showed ──
    Work("shortcut", "Shortcut learning", "Shortcut learning in generalist robot policies (Xing and others, 2025)",
         "related-goals", "Youguang Xing, Xu Luo, Junlin Xie, Lianli Gao, Hengtao Shen, Jingkuan Song", "2025",
         "names shortcut learning, \"the reliance on task-irrelevant features\", as a cause of poor generalisation",
         "given instruction D from viewpoint A \"incorrectly executes Instruction C. This indicates that the policy has "
         "learned to associate the viewpoint with the action, ignoring the provided instruction\" (Figure 1, right)", None,
         "The project's fix is the paper's kind of bridge data: one layout recorded three times with three destinations, "
         "so only the command tells them apart", arxiv("2508.06426")),
    Work("causal", "Causal confusion", "Causal confusion in imitation learning (de Haan and others, 2019)",
         "related-goals", "Pim de Haan, Dinesh Jayaraman, Sergey Levine", "2019",
         "shows that behavioural cloning, unaware of the causal structure, can suffer \"causal misidentification\"",
         "a driving policy that sees the dashboard \"wrongly learns to apply the brake only when the brake light is on\"",
         None, "Spicy Chicken's freeze is a case of a cue in the pictures that predicted the demonstrator's action in the "
         "data without causing it", arxiv("1905.11979")),
    Work("lookup", "Diffusion policies as lookup tables", "Diffusion policies as action lookup tables (He and others, 2025)",
         "related-goals", "Chengyang He, Xu Liu, Gadiel Sznaier Camps, Guillaume Sartoretti, Mac Schwager", "2025",
         "argues that \"diffusion policies essentially memorize an action lookup table\" when data are sparse",
         "\"the Diffusion Policy outputs a trajectory that closely matches one of the four corresponding nearest-neighbor "
         "training trajectories\" (Section 3.4)", None,
         "asked for slot 4 or 5, which lie between the trained slots 3 and 6, both Isaac models mostly put the vial at "
         "slot 3 and never at slot 5", arxiv("2505.05787")),
    Work("bfp", "Bilinear Flow Policy", "Bilinear Flow Policy (Jung and others, 2026)", "related-goals",
         "Wonsuhk Jung, Sundhar Vinodh Sangeetha, Chen Xu, Abhishek Gupta, Masha Itkina, Shreyas Kousik, Haruki Nishimura",
         "2026", "goal-conditioned imitation with flow matching \"often fails when goals lie outside the demonstration "
         "support\"",
         "Training has 133 demonstrations over 10 holes in a 2 × 5 region; the other 22 holes are tried 5 times each, "
         "110 trials per method (Appendix A)", None,
         "the published task closest to the vial racks: a rack of identical holes, most never demonstrated, and a "
         "flow-matching policy that fails at them", arxiv("2610.05765")),
    Work("arnold", "ARNOLD", "ARNOLD (Gong and others, 2023)", "related-goals",
         "Ran Gong, Jiangyong Huang, Yizhou Zhao and 9 others", "2023",
         "a simulated benchmark of 8 language-conditioned tasks with continuous goal states, such as how far to open a "
         "drawer", "\"Performance drops for most models when transferring to Novel generalization splits, especially on "
         "the Novel State split\" (Section 4.2)", None,
         "the nearest benchmark to the held-out-slot test: a goal value named in words and never demonstrated",
         arxiv("2304.04321")),
    Work("gembench", "GemBench", "GemBench (Garcia and others, 2024)", "related-goals",
         "Ricardo Garcia, Shizhe Chen, Cordelia Schmid", "2024",
         "a simulated benchmark of language-conditioned manipulation with seven action primitives and four levels of "
         "generalisation", "Level 3 includes \"Novel action-part compositions\", for example opening the middle drawer "
         "after training on the bottom one (Section III-B)", None,
         "its level 1 moves seen objects to new places in the workspace and its level 3 asks for new combinations of known "
         "parts; neither names a goal by a number", arxiv("2410.01345")),
    Work("langgap", "LangGap", "LangGap (Hou and Zhao, 2026)", "related-goals", "Yuchen Hou, Lin Zhao", "2026",
         "varies the instruction while keeping the tabletop layout fixed, in four kinds of change (object, target, spatial "
         "description, action), to find what π0.5 understands of its instruction",
         "\"the model never redirects to an alternative target location\" (Section III-B)", None,
         "the same family as Plain Bagel, failing at a new target named in the instruction within a scene it knows",
         arxiv("2603.00592")),
    Work("liberoplus", "LIBERO-Plus", "LIBERO-Plus (Fei and others, 2025)", "related-goals",
         "Senyu Fei, Siyin Wang, Junhao Shi and 10 others", "2025",
         "perturbs LIBERO tasks along seven factors (camera, robot initial state, language, light, background, noise, "
         "layout)", "When the target object in the instruction is replaced by another object in the same scene, \"the "
         "model's success rate dropped nearly to zero\" (Section 4.2, Finding 7)", None,
         "the same failure as the project's first destination failure, measured in simulation: when the picture is "
         "enough to act, the instruction is not read", arxiv("2510.13626")),
    Work("brittle", "Brittle grounding", "Robust skills, brittle grounding (Emukpere and others, 2026)", "related-goals",
         "David Emukpere, Romain Deffayet, Jean-Michel Renders", "2026",
         "a simulated multi-object picking study (ManiSkill) that raises object placement variability step by step",
         "reach \"is perfect on in-distribution pairings but collapses on held-out ones, showing that the policy no "
         "longer reliably approaches the instructed target\"", None,
         "Isaac 0.5 Expert picked up the right vial in 41 of 42 rollouts, while none of the 20 asked for slot 4 or 5 "
         "ended in the asked slot", arxiv("2602.24143")),
    Work("rttraj", "RT-Trajectory", "RT-Trajectory (Gu and others, 2023)", "related-goals",
         "Jiayuan Gu, Sean Kirmani, Paul Wohlhart and 14 others", "2023",
         "conditions a policy on a rough sketch of the gripper's trajectory drawn over the camera image, instead of on "
         "language", "The overall success rates of our methods, RT-Trajectory (2D) and RT-Trajectory (2.5D), are 50% "
         "and 67% respectively", None,
         "a goal given as a drawn path reaches places that language-conditioned policies miss", arxiv("2311.01977")),
    Work("kress", "Evaluation best practices", "Robot learning as an empirical science (Kress-Gazit and others, 2024)",
         "related-goals", "Hadas Kress-Gazit, Kunimatsu Hashimoto, Naveen Kuppuswamy, Paarth Shah, Phoebe Horgan, "
         "Gordon Richardson, Siyuan Feng, Benjamin Burchfiel", "2024",
         "argues that papers often report a success rate \"with little to no information regarding the number of runs, "
         "the initial conditions, and the success criteria\"",
         "\"Providing a point estimate for success and performance metrics can be misleading\", so results get interval "
         "estimates, bounds or a Bayesian analysis (Section 4.2)", None,
         "its run scores are point estimates over a few rollouts per slot, without intervals, which is the gap Section "
         "4.2 names", arxiv("2409.09491")),
    # ── More training data from few demonstrations ──
    Work("rosie", "ROSIE", "ROSIE (Yu and others, 2023)", "related-data", "Tianhe Yu, Ted Xiao, Austin Stone and 10 others",
         "2023", "uses text-to-image diffusion models to inpaint unseen objects, backgrounds and distractors into existing "
         "robot data", "\"we only augment the appearance of the objects and scenes, and do not generate new motions\" "
         "(Section 7)", None, "its target is appearance", arxiv("2302.11550")),
    Work("roboengine", "RoboEngine", "RoboEngine (Yuan and others, 2025)", "related-data",
         "Chengbo Yuan, Suraj Joshi, Shaoting Zhu, Hang Su, Hang Zhao, Yang Gao", "2025",
         "a toolkit that segments the robot and generates new backgrounds",
         "\"our project focuses on solving visual generalization, not spatial generalization\" (Section IV-C)", None,
         "a method for new tables and backgrounds; by its authors' own statement not a method for new positions such as "
         "the held-out slots", arxiv("2503.18738")),
    Work("augmentron", "Augmentron", "Augmentron (Tandon and others, 2026)", "related-data",
         "Tanay Tandon, Aseem Doriwala, Jade Choghari, Catherine Weaver, Pragna Mannam", "2026",
         "builds reusable scene representations and renders them through the recorded camera poses",
         "all policies are fine-tuned from π0.5 with the LeRobot library, on 1,793 demonstrations with fixed and wrist "
         "cameras (Section 4.1)", None,
         "Its gains are against distractors and new surfaces, not new goal positions.", arxiv("2611.09145")),
    Work("dial", "DIAL", "DIAL (Xiao and others, 2022)", "related-data",
         "Ted Xiao, Harris Chan, Pierre Sermanet, Ayzaan Wahid, Anthony Brohan, Karol Hausman, Sergey Levine, "
         "Jonathan Tompson", "2022",
         "a fine-tuned CLIP labels existing demonstrations with new instructions, \"alternative phrasings\" and spatial "
         "descriptions", "these baseline instruction augmentation methods without visual grounding resulted in worse "
         "performance compared to the no instruction augmentation", None,
         "In DIAL, rewordings made without looking at the scene, synonyms and language-model proposals, did worse than no "
         "rewording on rephrased and spatial instructions.", arxiv("2211.11736")),
    Work("mimicgen", "MimicGen", "MimicGen (Mandlekar and others, 2023)", "related-data",
         "Ajay Mandlekar, Soroush Nasiriany, Bowen Wen, Iretiayo Akinola, Yashraj Narang, Linxi Fan, Yuke Zhu, Dieter Fox",
         "2023", "adapting object-centric pieces of human demonstrations to new scenes",
         "this assumes a \"delta end effector pose action space\" (Section 3, Assumption 1) and object pose estimates at "
         "the start of each subtask (Section 7)", None,
         "a way to cover new positions with demonstrations. The models here output joint targets", arxiv("2310.17596")),
    Work("demogen", "DemoGen", "DemoGen (Xue and others, 2025)", "related-data",
         "Zhengrong Xue, Shuying Deng, Zhenyang Chen, Yixuan Wang, Zhecheng Yuan, Huazhe Xu", "2025",
         "from one human demonstration per task, generates demonstrations at new object configurations by adapting the "
         "action trajectory and editing 3D point clouds",
         "the spatial effective range of visuomotor policies is closely tied to the distribution of object configurations "
         "seen in the demonstrations", None, "Its fix makes demonstrations at the new positions", arxiv("2502.16932")),
]
BY_KEY = {w.key: w for w in WORKS}


def check_works(data: core.Data, page: str) -> list[Work]:
    """A page's works, each phrase asserted against the record."""
    g = glance(data)
    assert {w.name for w in WORKS} == set(g), "WORKS and the record's table at a glance name different works"
    out = []
    for w in WORKS:
        if w.page != page:
            continue
        section(data, w.head)
        says(data, REC, w.who)
        for phrase in (w.what, w.claim, w.used, w.relates):
            if phrase:
                quote(data, phrase)
        out.append(w)
    return out


# ── Drawing helpers ────────────────────────────────────────────────────────────────────────
class Defs:
    """The hatch patterns an SVG uses, each with an id unique on the page."""

    def __init__(self, sid: str):
        self.sid, self.made = sid, {}

    def hatch(self, color: str) -> str:
        if color not in self.made:
            self.made[color] = f"{self.sid}-h{len(self.made)}"
        return f"url(#{self.made[color]})"

    def svg(self) -> str:
        return "".join(core.hatch(pid, c) for c, pid in self.made.items())


def mark(style: str, x: float, y: float, w: float, h: float, color: str, defs: Defs) -> str:
    """A bar: solid, hatched (left out of training), outlined or tinted."""
    w = max(w, 0)
    if style == "solid":
        return rect(x, y, max(w, 2), h, color, rx=2)
    if style == "hatch":
        return rect(x, y, max(w, 2), h, defs.hatch(color), color, 1.5, rx=2, extra=' stroke-dasharray="4 3"')
    if style == "tint":
        return rect(x + 0.75, y + 0.75, max(w - 1.5, 2), h - 1.5, color, color, 1.5, rx=2, extra=' fill-opacity="0.32"')
    return rect(x + 0.75, y + 0.75, max(w - 1.5, 2), h - 1.5, "none", color, 1.8, rx=2)


def swatch(style: str, color: str, defs: Defs):
    return lambda x, base, s: mark(style, x + s * 0.1, base - s * 0.8, s * 1.2, s * 0.85, color, defs)


def lines_of(text: str, width: float, size: float) -> list[str]:
    from models import wrap_any
    return wrap_any(text, width, size) if text else []


def para(x: float, y: float, text: str, width: float, s: float, color=INK, weight=400, gap=1.32) -> tuple[str, float]:
    """A wrapped paragraph starting at baseline y; returns the marks and the baseline after it."""
    out = []
    for ln in lines_of(text, width, s):
        out.append(t(x, y, ln, s, color, weight=weight))
        y += s * gap
    return "".join(out), y


# ── Charts redrawn from a paper's table ────────────────────────────────────────────────────
@dataclass
class Kind:
    """One bar in every category, such as "in training" and "left out of training"."""
    key: str
    label: str
    style: str = "solid"
    color: str = ACCENT
    toggle: bool = False      # an on/off button in the Show row
    on: bool = True


@dataclass
class Pick:
    """A single-choice row: a metric, a model, a split."""
    key: str
    label: str
    options: list[tuple[str, str]]
    default: str


@dataclass
class Scale:
    top: float
    ticks: list[float]
    title: str
    fmt: Callable[[float], str] = lambda v: f"{v:g}"


@dataclass
class Strip:
    """This project's numbers, drawn apart from the paper's, under the record's warning."""
    key: str
    button: str
    title: str
    items: list[tuple[str, float, str, str, str]]   # label, share 0–1, value text, style, colour
    notes: list[str]


@dataclass
class Chart:
    name: str
    work: str
    source: str                      # the table's name, such as "Table 2"
    cats: list[tuple[str, str]]      # (key, label), top to bottom
    kinds: list[Kind]
    value: Callable[[tuple, str, str], tuple[float | None, str, float | None]]
    scale: Callable[[tuple], Scale]
    picks: list[Pick] = field(default_factory=list)
    ghost: bool = False              # grey ticks at the other options of the last pick
    strong: tuple[str, ...] = ()
    notes: list[str] = field(default_factory=list)
    strip: Strip | None = None
    label_w: float = 270
    takeaways: list[Takeaway] = field(default_factory=list)
    what: str = ""                   # the drawing's title for a screen reader
    cat_color: dict = field(default_factory=dict)   # a category drawn in another colour, such as this project's
    cat_style: dict = field(default_factory=dict)   # or with another fill, such as hatched for held-out slots
    # The wide drawing only: its canvas (core.wide), a column on the right for the strip
    # (0: under the bars) and whether the notes stand in it above the strip, the gap between categories
    # and the height of a bar, in labels.
    canvas: int = 1200
    side: float = 0
    notes_side: bool = False
    cgap: float = 0.85
    bar: float = 1.0

    def wide_size(self) -> Size:
        return WIDE if self.canvas == WIDE.w else core.wide(self.canvas)

    def combos(self) -> list[tuple]:
        out = [()]
        for p in self.picks:
            out = [c + (v,) for c in out for v, _l in p.options]
        return out

    def default(self) -> tuple:
        return tuple(p.default for p in self.picks)


def draw_view(ch: Chart, size: Size, x: float, y: float, w: float, pv: tuple, defs: Defs, live: bool) -> tuple[str, float]:
    """One state of a chart: its axis, grid and bars; returns the marks and the y below them."""
    s = size.label
    wide = size.variant == "wide"
    sc = ch.scale(pv)
    texts = [ch.value(c, cat, k.key)[1] for c in ch.combos() for cat, _l in ch.cats for k in ch.kinds
             if ch.value(c, cat, k.key)[0] is not None]
    vw = max(text_width(tx, s, mono=True) for tx in texts) + 14
    lw = (ch.label_w if wide else 0)
    bx0, bx1 = x + lw, x + w - vw
    tx0 = bx0 if wide else x
    title, y_after = para(tx0, y + s, sc.title, x + w - tx0, s, SUB)
    out = [title]
    y = y_after + s * 0.08
    top_y = y + s * 0.5
    ticks = list(sc.ticks)
    widest = max(text_width(sc.fmt(v), s * 0.9, mono=True) for v in ticks)
    if len(ticks) > 2 and (bx1 - bx0) / (len(ticks) - 1) < widest + 10:
        ticks = [ticks[0], ticks[-1]]   # too narrow (a phone with long values): label only the ends
    for i, v in enumerate(ticks):
        tx = bx0 + (bx1 - bx0) * v / sc.top
        anchor = "start" if v == 0 else ("end" if i == len(ticks) - 1 else "middle")
        out.append(t(tx, y, sc.fmt(v), s * 0.9, DIM, anchor, mono=True))
    y += s * 0.9
    bh, bgap, cgap = s * (ch.bar if wide else 1.0), s * 0.3, s * (ch.cgap if wide else 0.85)
    grid_top = y
    body = []
    shown = [k for k in ch.kinds]
    for cat, label in ch.cats:
        strong = cat in ch.strong
        lab_lines = lines_of(label, (lw - 18) if wide else w, s)
        bars_h = len(shown) * (bh + bgap) - bgap
        if wide:
            block = max(bars_h, len(lab_lines) * s * 1.22)
            ly = y + (block - len(lab_lines) * s * 1.22) / 2 + s * 0.9
            for ln in lab_lines:
                body.append(t(x, ly, ln, s, INK if strong else SUB, weight=650 if strong else 400))
                ly += s * 1.22
            by = y + (block - bars_h) / 2
        else:
            ly = y + s * 0.9
            for ln in lab_lines:
                body.append(t(x, ly, ln, s, INK if strong else SUB, weight=650 if strong else 400))
                ly += s * 1.22
            by = ly - s * 0.6
            block = by - y + bars_h
        for k in shown:
            v, text, err = ch.value(pv, cat, k.key)
            marks = []
            if v is None:
                marks.append(t(bx0 + 4, by + bh * 0.78, "not reported", s * 0.9, DIM, italic=True))
            else:
                bw = (bx1 - bx0) * min(v, sc.top) / sc.top
                tip = f"{label}, {k.label}: {text}"
                color = ch.cat_color.get(cat, k.color)
                marks.append(core.titled(mark(ch.cat_style.get(cat, k.style), bx0, by, bw, bh, color, defs), tip))
                end = bx0 + bw
                if err:
                    e0 = bx0 + (bx1 - bx0) * max(v - err, 0) / sc.top
                    e1 = bx0 + (bx1 - bx0) * min(v + err, sc.top) / sc.top
                    cy = by + bh / 2
                    marks.append(line(e0, cy, e1, cy, INK, 1.6) + line(e0, cy - 5, e0, cy + 5, INK, 1.6)
                                 + line(e1, cy - 5, e1, cy + 5, INK, 1.6))
                    end = max(end, e1)
                marks.append(t(end + 8, by + bh * 0.8, text, s * 0.9, INK, mono=True))
                if ch.ghost and live and ch.picks:
                    last = ch.picks[-1]
                    for ov, ol in last.options:
                        if ov == pv[-1]:
                            continue
                        gv, gt, _ = ch.value(pv[:-1] + (ov,), cat, k.key)
                        if gv is None:
                            continue
                        gx = bx0 + (bx1 - bx0) * min(gv, sc.top) / sc.top
                        marks.append(core.titled(rect(gx - 1.5, by - 3, 3, bh + 6, GREY, rx=1,
                                                      extra=' fill-opacity="0.85"'), f"{label}, {ol}: {gt}"))
            group = "".join(marks)
            if live and k.toggle:
                group = core.layer("show", k.key, group, k.on)
            body.append(group)
            by += bh + bgap
        y += block + cgap
    grid = [line(bx0 + (bx1 - bx0) * v / sc.top, grid_top, bx0 + (bx1 - bx0) * v / sc.top, y - cgap * 0.5, LINE, 1)
            for v in sc.ticks]
    return "".join(out + grid + body), y - cgap + s * 0.4


def draw_strip(st: Strip, size: Size, x: float, y: float, w: float, defs: Defs, stack: bool = False) -> tuple[str, float]:
    """The strip; `stack` sets each label above its bar on a wide drawing too, for a narrow column."""
    s = size.label
    wide = size.variant == "wide" and not stack
    out = [line(x, y, x + w, y, LINE, 1)]
    y += s * 1.6
    m, y = para(x, y, st.title, w, s, INK, 650)
    out.append(m)
    lw = 330 if wide else 0
    vw = max(text_width(i[2], s, mono=True) for i in st.items) + 14
    bx0, bx1 = x + lw, x + w - vw
    y += s * 0.2
    for label, share, text, style, color in st.items:
        if wide:
            out.append(t(x, y + s * 0.8, label, s, SUB))
            by = y
        else:
            out.append(t(x, y + s * 0.8, label, s, SUB))
            by = y + s * 1.2
        bw = (bx1 - bx0) * share
        out.append(core.titled(mark(style, bx0, by, bw, s, color, defs), f"{label}: {text}"))
        out.append(t(bx0 + bw + 8, by + s * 0.8, text, s * 0.9, INK, mono=True))
        y = by + s * 1.6
    for n in st.notes:
        m, y = para(x, y + s * 0.3, n, w, s * 0.92, SUB)
        out.append(m)
    return "".join(out), y


def chart_svg(ch: Chart, size: Size, fid: str, live: bool = True) -> str:
    """A whole chart: legend, every state as a layer, the strip, the notes."""
    s, pad = size.label, size.pad
    sid = f"{fid}-{size.variant}"
    defs = Defs(sid)
    w = size.w - 2 * pad
    side = ch.side if size.variant == "wide" and ch.strip and live else 0
    if side:
        return side_chart_svg(ch, size, fid, live, defs, side)
    body, y = [], pad
    if len(ch.kinds) > 1:
        leg, y = Legend([(swatch(k.style, k.color, defs), k.label) for k in ch.kinds]).draw(size, y)
        body.append(leg)
        y += s * 0.4
    y0, y_end = y, y
    for combo in ch.combos():
        marks, yb = draw_view(ch, size, pad, y0, w, combo, defs, live)
        y_end = max(y_end, yb)
        if live:
            for i in range(len(ch.picks) - 1, -1, -1):
                marks = core.layer(ch.picks[i].key, combo[i], marks, combo[i] == ch.picks[i].default)
        body.append(marks)
    y = y_end
    for n in ch.notes:
        m, y = para(pad, y + s * 1.0, n, w, s * 0.92, SUB)
        body.append(m)
        y -= s * 0.4
    if ch.strip and live:
        sm, y = draw_strip(ch.strip, size, pad, y + s * 0.9, w, defs)
        body.append(core.layer("beside", ch.strip.key, sm, False))
    height = y + pad
    desc = describe(ch, live)
    return core.svg(sid, size, height, ch.what, desc, body, defs.svg())


def side_chart_svg(ch: Chart, size: Size, fid: str, live: bool, defs: Defs, side: float) -> str:
    """A wide chart with its strip in a column on the right, so that a strip turned off leaves no empty
    band under the bars; the notes stand under the bars, or above the strip (`notes_side`)."""
    s, pad = size.label, size.pad
    sid = f"{fid}-{size.variant}"
    sx = size.w - pad - side
    cw = sx - 36 - pad
    body, y = [], pad
    if len(ch.kinds) > 1:
        leg, y = Legend([(swatch(k.style, k.color, defs), k.label) for k in ch.kinds]).draw(size, y)
        body.append(leg)
        y += s * 0.4
    y0, y_end = y, y
    for combo in ch.combos():
        marks, yb = draw_view(ch, size, pad, y0, cw, combo, defs, live)
        y_end = max(y_end, yb)
        if live:
            for i in range(len(ch.picks) - 1, -1, -1):
                marks = core.layer(ch.picks[i].key, combo[i], marks, combo[i] == ch.picks[i].default)
        body.append(marks)
    ys = y0 - s * 0.6
    for n in ch.notes:
        if ch.notes_side:
            m, ys = para(sx, ys + s * 1.4, n, side, s * 0.92, SUB)
            ys -= s * 0.4
        else:
            m, y_end = para(pad, y_end + s * 1.0, n, cw, s * 0.92, SUB)
            y_end -= s * 0.4
        body.append(m)
    sm, ys = draw_strip(ch.strip, size, sx, ys + (s * 0.6 if ch.notes_side else 0), side, defs, stack=True)
    body.append(core.layer("beside", ch.strip.key, sm, False))
    return core.svg(sid, size, max(y_end, ys) + pad, ch.what, describe(ch, live), body, defs.svg())


def describe(ch: Chart, live: bool) -> str:
    pv = ch.default()
    parts = []
    for cat, label in ch.cats:
        vals = [f"{k.label} {ch.value(pv, cat, k.key)[1]}" for k in ch.kinds if ch.value(pv, cat, k.key)[0] is not None]
        parts.append(f"{label}: {', '.join(vals)}")
    picks = "; ".join(f"{p.label}: {', '.join(l for _v, l in p.options)}" for p in ch.picks)
    return (f"{ch.what}. {'; '.join(parts)}." + (f" The rows above it change {picks}." if picks and live else ""))


def chart_rows(ch: Chart) -> list[Row]:
    rows = [Row(p.key, p.label, [Option(v, l) for v, l in p.options]) for p in ch.picks]
    toggles = [k for k in ch.kinds if k.toggle]
    if toggles:
        rows.append(Row("show", "Show", [Option(k.key, k.label, default=k.on) for k in toggles], multi=True))
    if ch.strip:
        rows.append(Row("beside", "Beside it", [Option(ch.strip.key, ch.strip.button, default=False)], multi=True))
    return rows


def chart_figure(ch: Chart, caption: str) -> Drawn:
    fid = f"fig-{ch.name}"
    panel = Panel("all", ch.what, chart_svg(ch, ch.wide_size(), fid), chart_svg(ch, PHONE, fid))
    rows = chart_rows(ch)
    state = {p.key: p.default for p in ch.picks}
    if not rows:
        return Drawn(core.static_body(panel), caption, ch.what)
    body = core.explorer_body(fid, rows, [panel], state, "all", takeaways=ch.takeaways)
    return Drawn(body, caption, ch.what)


def project_strip(data: core.Data, title: str) -> Strip:
    """Plain Bagel's shares at the trained and the held-out slots, from the results record."""
    says(data, RESULTS, "24% over the held-out slots")
    says(data, RESULTS, "67% over the trained ones")
    warn = quote(data, "none of their numbers can be set beside the project's score")
    return Strip("project", "Plain Bagel, a different measure", title,
                 [("Plain Bagel, trained slots", 0.67, "67%", "solid", BLUE),
                  ("Plain Bagel, held-out slots", 0.24, "24%", "hatch", BLUE)],
                 [f"A mean over rack slots of the share in the asked slot, from the results record. The related-work "
                  f"record: {warn}."])


# ── The picker: a page's works, each with its card and its chart ───────────────────────────
def card(data: core.Data, w: Work, ch: Chart | None, size: Size, x: float, y: float, width: float,
         fid: str, defs: Defs, chart_ref: str | None = None) -> tuple[str, float]:
    """A work's card; with `chart_ref` the chart is not drawn, and a line names the figure that holds it."""
    s = size.label
    wide = size.variant == "wide"
    g = glance(data)[w.name]
    out = [t(x, y + size.head * 0.9, w.name, size.head * 1.1, INK, weight=650)]
    y += size.head * 0.9 + s * 1.5
    head = w.head.split(" (")[-1].rstrip(")") if "(" in w.head else w.head
    m, y = para(x, y, f"{head} · {w.who}", width, s * 0.92, SUB)
    out.append(m)
    y += s * 0.5
    label_w = 170 if wide else 0
    items = [("What it is", w.what)]
    if w.claim:
        items.append(("Claim", w.claim))
    if w.used:
        items.append(("Used here", w.used))
    if w.relates:
        items.append(("For this project", w.relates))
    items.append(("Licence", g["licence"]))
    items.append(("Numbers", g["numbers"]))
    if ch and chart_ref:
        items.append(("Its chart", chart_ref))
        ch = None
    for label, value in items:
        out.append(t(x, y, label, s, SUB))
        if wide:
            m, y2 = para(x + label_w, y, value, width - label_w, s)
            out.append(m)
            y = y2 + s * 0.35
        else:
            m, y2 = para(x, y + s * 1.3, value, width, s)
            out.append(m)
            y = y2 + s * 0.3
    if ch:
        y += s * 0.4
        marks, y = draw_view(ch, size, x, y, width, ch.default(), defs, live=False)
        out.append(marks)
        if len(ch.kinds) > 1:
            leg, y = Legend([(swatch(k.style, k.color, defs), k.label) for k in ch.kinds]).draw(size, y + s * 0.4, x)
            out.append(leg)
    return "".join(out), y


def picker(data: core.Data, fid: str, page: str, chapters: list[tuple[str, list[str]]], charts: dict[str, Chart],
           default: str) -> Drawn:
    works = check_works(data, page)
    listed = [k for _c, keys in chapters for k in keys]
    assert sorted(listed) == sorted(w.key for w in works), f"{page}: the picker lists other works than the page"

    def chart_ref(ch: Chart) -> str:
        n = next(f.number for f in core.FIGURES if f.page.endswith(page) and f.name == ch.name)
        return f"Figure {n}, in the chapter below, redrawn from the paper's numbers"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        defs = Defs(sid)
        body = []
        # On the wide drawing the list is tighter and a card names its chart's figure instead of drawing it,
        # so that the figure fits on a laptop's screen.
        list_w = max(260, max(text_width(BY_KEY[k].name, s) for k in listed) + 44) if wide else size.w - 2 * pad
        head_gap, head_after, h, row_gap = (s * 1.2, s * 0.3, s * 1.4, s * 0.05) if wide else (s * 1.5, s * 0.5, s * 1.7, s * 0.15)
        y = pad
        for chap, keys in chapters:
            y += head_gap
            body.append(t(pad, y, chap, s * 0.92, DIM, weight=600))
            y += head_after
            for k in keys:
                w = BY_KEY[k]
                top = y
                base = top + (h * 0.5 + s * 0.35 if wide else s * 1.15)
                marks = rect(pad - 6, top, list_w + 6, h, "transparent") + t(pad + 8, base, w.name, s, INK)
                if charts.get(k):
                    marks += rect(pad + list_w - 16, top + h * 0.5 - s * 0.4, 10, s * 0.8, ACCENT, rx=2)
                body.append(core.clickable(marks, {"work": k}, f"Show the card of {w.name}"))
                body.append(core.layer("work", k, picked_ring(pad - 6, top, list_w + 6, h, 6), k == default))
                y = top + h + row_gap
        list_bottom = y + s * 0.5
        if wide:
            cx, cy, cw = pad + list_w + 40, pad, size.w - 2 * pad - list_w - 40
            body.append(line(pad + list_w + 18, pad, pad + list_w + 18, list_bottom, LINE, 1))
        else:
            body.append(line(pad, list_bottom, size.w - pad, list_bottom, LINE, 1))
            cx, cy, cw = pad, list_bottom + s * 0.8, size.w - 2 * pad
        bottom = list_bottom
        for w in works:
            ch = charts.get(w.key)
            marks, yb = card(data, w, ch, size, cx, cy, cw, fid, defs, chart_ref(ch) if wide and ch else None)
            body.append(core.layer("work", w.key, marks, w.key == default))
            bottom = max(bottom, yb)
        desc = (f"A list of the page's {len(works)} works, grouped by chapter; a teal mark beside a name means the record "
                f"copies numbers from it. Picking one shows its card: " + "; ".join(
                    f"{w.name} ({w.who}, {w.year})" for w in works) + ".")
        return core.svg(sid, size, bottom + pad, "The works of this page, with the picked work's card", desc, body,
                        defs.svg())

    panel = Panel("all", "The works of this page", draw(WIDE), draw(PHONE))
    rows = [Row("work", "Work", [Option(w.key, w.name) for w in works])]
    body = core.explorer_body(fid, rows, [panel], {"work": default}, "all")
    return body


# ── Boxes, arrows and fact cards for the diagrams ──────────────────────────────────────────
def node_lines(title: str, sub: str, w: float, s: float, mono: bool) -> tuple[list[str], list[str]]:
    if mono:
        tl = lines_of(title, w, s * 0.92 * 1.12)   # mono labels run wider than the sans estimate
    else:
        tl = lines_of(title, w, s * 1.04)
    return tl, lines_of(sub, w, s * 0.9)


def node_height(title: str, sub: str, w: float, s: float, mono: bool = False) -> float:
    tl, sl = node_lines(title, sub, w - 28, s, mono)
    return s * 0.9 + len(tl) * s * 1.3 + len(sl) * s * 1.18 + s * 0.6


def node_box(x: float, y: float, w: float, h: float, title: str, sub: str, s: float, border: str = LINE,
             title_color: str = INK, mono: bool = False, fill: str | None = None, dash: bool = False) -> str:
    tl, sl = node_lines(title, sub, w - 28, s, mono)
    extra = ' stroke-dasharray="6 4"' if dash else ""
    out = [rect(x, y, w, h, fill or core.BG, border, 2 if border != LINE else 1.5, rx=10, extra=extra)]
    yy = y + s * 1.35
    for ln in tl:
        out.append(t(x + 14, yy, ln, s * (0.92 if mono else 1.0), title_color, weight=650, mono=mono))
        yy += s * 1.3
    for ln in sl:
        out.append(t(x + 14, yy - s * 0.1, ln, s * 0.9, SUB))
        yy += s * 1.18
    return "".join(out)


def fact_card(x: float, y: float, w: float, title: str, color: str, items: list[tuple[str, str]], size: Size,
              label_w: float = 190) -> tuple[str, float]:
    s = size.label
    wide = size.variant == "wide"
    out = []
    for i, ln in enumerate(lines_of(title, w, size.head * 1.1)):
        out.append(t(x, y + size.head * 0.9 + i * size.head * 1.3, ln, size.head * 1.05, color, weight=650))
        last = i
    y += size.head * 0.9 + last * size.head * 1.3 + s * 1.7
    for label, value in items:
        out.append(t(x, y, label, s, SUB))
        if wide:
            m, y2 = para(x + label_w, y, value, w - label_w, s)
            y = y2 + s * 0.3
        else:
            m, y2 = para(x, y + s * 1.3, value, w, s)
            y = y2 + s * 0.25
        out.append(m)
    return "".join(out), y


def side_card(x: float, y: float, w: float, title: str, color: str, items: list[tuple[str, str]], size: Size,
              sub: str = "") -> tuple[str, float]:
    """A fact card for a narrow column beside a diagram: the title, an optional grey line under it, and
    each label above its value. Returns the marks and the y below them."""
    s = size.label
    out = []
    tl = lines_of(title, w, size.head * 1.1)
    for i, ln in enumerate(tl):
        out.append(t(x, y + size.head * 0.9 + i * size.head * 1.3, ln, size.head * 1.05, color, weight=650))
    y += size.head * 0.9 + (len(tl) - 1) * size.head * 1.3
    if sub:
        m, y2 = para(x, y + s * 1.4, sub, w, s * 0.92, SUB)
        out.append(m)
        y = y2 - s * 1.32 * 0.92
    y += s * 1.7
    for label, value in items:
        out.append(t(x, y, label, s, SUB))
        m, y2 = para(x, y + s * 1.3, value, w, s)
        out.append(m)
        y = y2 + s * 0.25
    return "".join(out), y


def multi_chart(fid: str, label: str, charts: list[tuple[str, str, Chart]], default: str, caption: str,
                title: str, takeaways=()) -> Drawn:
    """One figure, one table of a paper per panel, picked in a row; the Show and Beside-it rows
    serve the panels that have them."""
    panels, rows = [], [Row("table", label, [Option(k, l) for k, l, _c in charts])]
    for key, _lab, ch in charts:
        panels.append(Panel(key, ch.what, chart_svg(ch, ch.wide_size(), f"{fid}-{key}"),
                            chart_svg(ch, PHONE, f"{fid}-{key}")))
    with_toggles = [key for key, _l, ch in charts if any(k.toggle for k in ch.kinds)]
    if with_toggles:
        first = next(ch for key, _l, ch in charts if key == with_toggles[0])
        assert len(with_toggles) in (1, len(charts)), "a Show row for some of the panels only"
        when = None if len(with_toggles) == len(charts) else f"table={with_toggles[0]}"
        rows.append(Row("show", "Show", [Option(k.key, k.label, default=k.on) for k in first.kinds if k.toggle],
                        when=when, multi=True))
    with_strip = [(key, ch) for key, _l, ch in charts if ch.strip]
    if with_strip:
        assert len(with_strip) in (1, len(charts)), "a Beside-it row for some of the panels only"
        when = None if len(with_strip) == len(charts) else f"table={with_strip[0][0]}"
        st = with_strip[0][1].strip
        rows.append(Row("beside", "Beside it", [Option(st.key, st.button, default=False)], when=when, multi=True))
    body = core.explorer_body(fid, rows, panels, {"table": default}, "{table}", takeaways=list(takeaways))
    return Drawn(body, caption, title)
