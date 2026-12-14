"""Figures of the Related work page "Robot policies that read commands"
(docs/topics/related/related-policies/index.md).

Every word and number comes from the related-work record (`related.quote`, `related.table`).
The page's original figures from CC BY 4.0 papers are images the page shows itself; they
take the numbers 4, 5, 7, 10 and 12 of the page's sequence.
"""
from __future__ import annotations

import core
import related as rw
from core import DIM, INK, LINE, SUB, WIDE, Drawn, Option, Panel, Row, Size, Takeaway, figure, line, rect, t
from mt_parts import ACCENT, PHONE, arrow, arrow_marker, picked_ring
from related import REC, Chart, Kind, Pick, Scale, quote, table

PAGE = "related/related-policies"
BLUE, VIOLET, ORANGE = core.family_color("pi05"), core.family_color("isaac"), core.family_color("flux")
GREY = core.P.sub


# ── Charts redrawn from the papers' tables ─────────────────────────────────────────────────
def rtc_charts(data: core.Data) -> tuple[Chart, Chart]:
    head = BY("rtc").head
    t1 = table(data, head, 0)
    t3 = table(data, head, 1)
    assert t1[0] == ["Method", "Latency"] and t3[0] == ["Component", "Time (no RTC)", "Time (with RTC)"]
    methods = [r[0] for r in t1[1:]]
    parts = [r[0] for r in t3[1:]]
    ms = lambda v: f"{v:g} ms"
    by_part = Chart(
        "rtc-latency", "rtc", "Table 3", [(p, p) for p in parts],
        [Kind("without", "Time (no RTC)", "outline", GREY, toggle=True), Kind("with", "Time (with RTC)", "solid", ACCENT, toggle=True)],
        lambda pv, cat, k: (rw.number(rw.lookup(t3, cat, "Time (no RTC)" if k == "without" else "Time (with RTC)"))[0],
                            rw.lookup(t3, cat, "Time (no RTC)" if k == "without" else "Time (with RTC)"), None),
        lambda pv: Scale(100, [0, 25, 50, 75, 100], "Inference time of π0.5 (ms), Table 3", ms),
        strong=("Denoising step (x5)", "Total"), label_w=290, canvas=1000,
        what="Where the inference time of π0.5 goes, without and with real-time chunking")
    by_method = Chart(
        "rtc-latency", "rtc", "Table 1", [(m, m) for m in methods],
        [Kind("latency", "Latency")],
        lambda pv, cat, k: (rw.number(rw.lookup(t1, cat, "Latency"))[0], rw.lookup(t1, cat, "Latency"), None),
        lambda pv: Scale(250, [0, 50, 100, 150, 200, 250], "Latency of inference-time methods applied to π0.5 (ms), Table 1", ms),
        strong=("RTC (ours)", "Vanilla π0.5"), label_w=380, canvas=1000,
        what="The latency of inference-time methods applied to π0.5")
    return by_part, by_method


def lerobot_charts(data: core.Data) -> list[tuple[str, str, Chart]]:
    head = BY("lerobot").head
    ta = table(data, head, 0)
    tb = table(data, head, 1)
    assert ta[0] == ["Inference", "Pick-Place", "Stacking", "Sorting", "Avg"]
    kinds = lambda: [Kind("Sync", "Sync", "solid", ACCENT, toggle=True), Kind("Async", "Async", "outline", ACCENT, toggle=True)]
    succ = Chart("lerobot-async", "lerobot", "Table 5 (a)", [(c, c) for c in ta[0][1:]], kinds(),
                 lambda pv, cat, k: (rw.number(rw.lookup(ta, k, cat))[0], rw.lookup(ta, k, cat), None),
                 lambda pv: Scale(100, [0, 25, 50, 75, 100], "Success rate (%), 10 test episodes of 60 s", lambda v: f"{v:g}"),
                 label_w=200, canvas=800, what="SmolVLA's success on an SO-100 with regular and asynchronous inference")

    def tv(k, cat):
        if cat == "Time avg":
            return (float(rw.lookup(tb, k, "Time avg")), f"{rw.lookup(tb, k, 'Time avg')}, std {rw.lookup(tb, k, 'Time std')}",
                    float(rw.lookup(tb, k, "Time std")))
        return float(rw.lookup(tb, k, cat)), rw.lookup(tb, k, cat), None

    def cv(k, cat):
        if cat == "Cubes avg":
            return (float(rw.lookup(tb, k, "Cubes avg")), f"{rw.lookup(tb, k, 'Cubes avg')}, std {rw.lookup(tb, k, 'Cubes std')}",
                    float(rw.lookup(tb, k, "Cubes std")))
        return float(rw.lookup(tb, k, cat)), rw.lookup(tb, k, cat), None
    time = Chart("lerobot-async", "lerobot", "Table 5 (b)", [("Time total", "Time total"), ("Time avg", "Time avg")], kinds(),
                 lambda pv, cat, k: tv(k, cat), lambda pv: Scale(150, [0, 50, 100, 150], "Task completion time (s)", lambda v: f"{v:g}"),
                 label_w=200, canvas=800, what="SmolVLA's task completion time with regular and asynchronous inference")
    cubes = Chart("lerobot-async", "lerobot", "Table 5 (c)", [("Cubes total", "Cubes total"), ("Cubes avg", "Cubes avg")], kinds(),
                  lambda pv, cat, k: cv(k, cat), lambda pv: Scale(20, [0, 5, 10, 15, 20], "Cubes handled in 60 s", lambda v: f"{v:g}"),
                  label_w=200, canvas=800, what="Cubes SmolVLA handled in 60 s with regular and asynchronous inference")
    return [("success", "Success (a)", succ), ("time", "Time (b)", time), ("cubes", "Cubes (c)", cubes)]


def molmo_chart(data: core.Data) -> Chart:
    rows = table(data, BY("molmoact2").head, 0)
    assert rows[0][0] == "Model" and rows[0][-1] == "Average"
    models = [r[0] for r in rows[1:]]
    return Chart(
        "molmoact2-so100", "molmoact2", "Table 7", [(c, c) for c in rows[0][1:]], [Kind("rate", "Success rate")],
        lambda pv, cat, k: (float(rw.lookup(rows, pv[0], cat)), rw.lookup(rows, pv[0], cat), None),
        lambda pv: Scale(100, [0, 25, 50, 75, 100], "Success rate (%) on an SO-100, partial credit, mean over 15 trials", lambda v: f"{v:g}"),
        picks=[Pick("model", "Model", [(m, m) for m in models], models[-1])], ghost=True, strong=("Average",), label_w=230,
        canvas=1000,
        notes=[quote(data, "partial credit \"0.25 for reaching, 0.5 for pickup, 1.0 for successful placement\"").capitalize() + ".",
               "For this project: " + quote(data, "its partial credit for reaching, picking up and placing is close to this "
                                                  "project's three outcome stages") + "."],
        what="Success of three models on five SO-100 tasks, MolmoAct2's Table 7")


def BY(key: str) -> rw.Work:
    return rw.BY_KEY[key]


# ── 1. Lineage ─────────────────────────────────────────────────────────────────────────────
def lineage_nodes(data: core.Data) -> dict[str, dict]:
    q = lambda s: quote(data, s)
    w = rw.BY_KEY
    n = {
        "paligemma": dict(title="PaliGemma", sub="Google, 2024", band=0, col=0, row=0,
                          facts=[("What it is", q(w["paligemma"].what)), ("Used here", q(w["paligemma"].used))]),
        "pi0": dict(title="π0", sub="Physical Intelligence, 2024", band=0, col=0, row=1,
                    facts=[("What it is", q(w["pi0"].what)), ("Used here", q(w["pi0"].used))]),
        "pi05": dict(title="π0.5", sub="Physical Intelligence, 2025", band=0, col=0, row=2,
                     facts=[("What it is", q(w["pi05"].what)), ("Used here", q(w["pi05"].used))]),
        "pi05_base": dict(title="lerobot/pi05_base", sub="", mono=True, band=0, col=1, row=2,
                          facts=[("Its card says", q("π0.5 from Physical Intelligence, a vision-language-action model; "
                                                     "base_model google/paligemma-3b-pt-224; licence gemma; \"Training "
                                                     "objective: flow matching\"")),
                                 ("Not identified", q("The card does not say how its weights relate to the checkpoints "
                                                      "Physical Intelligence released in their own code"))]),
        "pi05_models": dict(title="Spicy Chicken, Mango Rice, Plain Bagel",
                            sub=q("through Spicy Chicken and Mango Rice the other π0.5 models"), band=0, col=2, row=2,
                            color=BLUE, facts=[("Started from", q("lerobot/pi05_base is the start of Spicy Chicken, Mango "
                                                                  "Rice and Plain Bagel")),
                                               ("How", q("trained as a full fine-tune with --policy.type=pi05"))]),
        "isaac": dict(title="Isaac 0.5", sub="Perceptron, 2026", band=1, col=0, row=0,
                      facts=[("What it is", q(w["isaac"].what)), ("The paper's default", q(w["isaac"].claim))]),
        "isaac_base": dict(title="PerceptronAI/Isaac-0.5", sub=q("one 36-billion-parameter sparse model"), mono=True,
                           band=1, col=1, row=0,
                           facts=[("Its card says", q("\"one 36-billion-parameter sparse model\" that reads images, video, "
                                                      "language instructions, robot state and previous actions")),
                                  ("Licence", q("apache-2.0"))]),
        "molmoact2": dict(title="MolmoAct2-SO100/101 Dataset", sub="Allen Institute for AI, 2026", band=1, col=0, row=1,
                          facts=[("What it is", q(w["molmoact2"].claim)), ("Used here", q(w["molmoact2"].used))]),
        "isaac_so": dict(title="PerceptronAI/Isaac-0.5-SO100_101", sub=q("a 60 × 6 action chunk"), mono=True, band=1, col=1,
                         row=1, facts=[("Its card says", q("Isaac 0.5 fine-tuned on the MolmoAct2 SO-100 and SO-101 "
                                                          "demonstrations")),
                                       ("Its output", q("\"The policy returns a 60 × 6 action chunk for each observation\""))]),
        "isaac_models": dict(title="Isaac 0.5 Expert, Isaac Apple", sub=q("train only the action expert"), band=1, col=2,
                             row=1, color=VIOLET,
                             facts=[("How", q(w["isaac"].used)),
                                    ("On the arm", q("On the arm they run in sync mode, 30 of each 60 actions"))]),
        "flux": dict(title="FLUX 3 Action", sub="Black Forest Labs, 2026", band=2, col=0, row=0,
                     facts=[("What it is", q(w["flux"].what)), ("Not read", q("the page as read does not name the "
                                                                              "training objective of the action heads"))]),
        "flux_base": dict(title="black-forest-labs/flux-3-action-base", sub=q("gated"), mono=True, band=2, col=1, row=0,
                          facts=[("What was read", q("Gated; licence \"flux-kommunity-license\"; created 2026-09-22")),
                                 ("Not identified", q("Its card"))]),
        "flux_so": dict(title="black-forest-labs/flux-3-action-so101", sub=q("its files include lora.json"), mono=True,
                        band=2, col=1, row=1,
                        facts=[("What was read", q("The metadata: base_model black-forest-labs/flux-3-action-base, "
                                                   "dataset lerobot/community_dataset_v3, library lerobot")),
                               ("Not identified", q("whether it is the SO-101 fine-tune the page describes"))]),
        "flux_models": dict(title="Crispy Falafel, Sweet Corn", sub=q("the FLUX runs are LoRA fine-tunes"), band=2, col=2,
                            row=1, color=ORANGE,
                            facts=[("How", q(w["flux"].used)), ("What trains", q(w["lora"].used))]),
    }
    return n


EDGES = [("paligemma", "pi0"), ("pi0", "pi05"), ("pi05", "pi05_base"), ("pi05_base", "pi05_models"),
         ("isaac", "isaac_base"), ("isaac_base", "isaac_so"), ("molmoact2", "isaac_so"), ("isaac_so", "isaac_models"),
         ("flux", "flux_base"), ("flux_base", "flux_so"), ("flux_so", "flux_models")]
PHONE_ORDER = [["paligemma", "pi0", "pi05", "pi05_base", "pi05_models"],
               ["isaac", "isaac_base", "molmoact2", "isaac_so", "isaac_models"],
               ["flux", "flux_base", "flux_so", "flux_models"]]


@figure(1, PAGE, "lineage", [REC])
def lineage(data: core.Data) -> Drawn:
    nodes = lineage_nodes(data)
    quote(data, "names three public starting checkpoints")
    fid = "fig-lineage"
    default = "pi05_models"
    families = ["From π0.5", "From Isaac 0.5", "From FLUX 3 Action"]

    def draw_wide(size: Size) -> str:
        """One column per family, read from the top: the published models and data, the public starting
        checkpoints (in mono), this project's models at the bottom; the picked part's card beside them."""
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        mid = f"{sid}-arrow"
        body, pos = [], {}
        cw, gap = 236, 26
        card_x = pad + 3 * cw + 2 * gap + 40
        y = pad + s
        for bi, name in enumerate(families):
            body.append(t(pad + bi * (cw + gap), y, name, s * 0.92, DIM, weight=600))
        y += s * 0.9
        # Five rows: the models of every family stand in the last one.
        grid = [["paligemma", "pi0", "pi05", "pi05_base", "pi05_models"],
                ["isaac", "isaac_base", "molmoact2", "isaac_so", "isaac_models"],
                ["flux", "flux_base", None, "flux_so", "flux_models"]]
        for r in range(5):
            here = [(bi, col[r]) for bi, col in enumerate(grid) if col[r]]
            rh = max(rw.node_height(nodes[k]["title"], "", cw, s, nodes[k].get("mono", False)) for _b, k in here)
            for bi, k in here:
                pos[k] = (pad + bi * (cw + gap), y, cw, rh)
            y += rh + s * 1.7
        bottom = y - s * 1.7
        for a, b in EDGES:
            ax, ay, aw, ah = pos[a]
            bx, by, bw, bh = pos[b]
            if (a, b) == ("isaac_base", "isaac_so"):
                continue   # the dataset stands between them: drawn as "+" below
            body.append(arrow(ax + 40, ay + ah + 4, bx + 40, by - 6, mid))
            if (a, b) == ("molmoact2", "isaac_so"):
                body.append(t(ax + 60, ay + ah + s * 1.15, "fine-tuned on", s * 0.9, SUB))
        ax, ay, aw, ah = pos["isaac_base"]
        body.append(t(ax + 40, ay + ah + s * 1.25, "+", s * 1.3, SUB, "middle", 600))
        for k, v in nodes.items():
            x, y0, w, h = pos[k]
            color = v.get("color")
            marks = rw.node_box(x, y0, w, h, v["title"], "", s, color or LINE, color or INK, v.get("mono", False))
            body.append(core.clickable(marks, {"part": k}, f"Show what the record says of {v['title']}"))
            body.append(core.layer("part", k, picked_ring(x, y0, w, h, 10), k == default))
        # The card of the picked part, beside the diagram.
        body.append(line(card_x - 20, pad, card_x - 20, bottom, LINE, 1))
        end = bottom
        for k, v in nodes.items():
            marks, yb = rw.side_card(card_x, pad, size.w - pad - card_x, v["title"], v.get("color") or INK, v["facts"],
                                     size, sub=v["sub"])
            body.append(core.layer("part", k, marks, k == default))
            end = max(end, yb - s * 0.6)
        desc = ("Three lines of descent, one column each, read from the top. PaliGemma, then π0, then π0.5, whose public "
                "checkpoint lerobot/pi05_base is the start of Spicy Chicken, Mango Rice and Plain Bagel. Isaac 0.5, whose "
                "checkpoint PerceptronAI/Isaac-0.5 was fine-tuned on the MolmoAct2-SO100/101 Dataset into "
                "PerceptronAI/Isaac-0.5-SO100_101, the start of Isaac 0.5 Expert and Isaac Apple. FLUX 3 Action, whose base "
                "black-forest-labs/flux-3-action-base leads to black-forest-labs/flux-3-action-so101, the start of Crispy "
                "Falafel and Sweet Corn. A card beside the diagram gives what the record says of the picked part.")
        return core.svg(sid, size, end + pad, "Where each of this project's models comes from", desc, body,
                        arrow_marker(mid))

    def draw_phone(size: Size) -> str:
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        mid = f"{sid}-arrow"
        body, pos = [], {}
        y = pad
        cw = size.w - 2 * pad
        for bi, chain in enumerate(PHONE_ORDER):
            for k in chain:
                v = nodes[k]
                h = rw.node_height(v["title"], v["sub"], cw, s, v.get("mono", False))
                pos[k] = (pad, y, cw, h)
                y += h + s * 1.7
            y += s * 0.8
        bottom = y - s * 2.5
        for a, b in EDGES:
            ax, ay, aw, ah = pos[a]
            bx, by, bw, bh = pos[b]
            if (a, b) == ("isaac_base", "isaac_so"):
                continue   # on a phone the dataset stands between them: drawn as "+" below
            body.append(arrow(ax + 40, ay + ah + 4, bx + 40, by - 6, mid))
            if (a, b) == ("molmoact2", "isaac_so"):
                body.append(t(ax + 60, ay + ah + s * 1.15, "fine-tuned on", s * 0.9, SUB))
        ax, ay, aw, ah = pos["isaac_base"]
        body.append(t(ax + 40, ay + ah + s * 1.25, "+", s * 1.3, SUB, "middle", 600))
        for k, v in nodes.items():
            x, y0, w, h = pos[k]
            color = v.get("color")
            marks = rw.node_box(x, y0, w, h, v["title"], v["sub"], s, color or LINE, color or INK, v.get("mono", False))
            body.append(core.clickable(marks, {"part": k}, f"Show what the record says of {v['title']}"))
            body.append(core.layer("part", k, picked_ring(x, y0, w, h, 10), k == default))
        # The card of the picked part, under the diagram.
        y = bottom + s * 1.2
        body.append(line(pad, y, size.w - pad, y, LINE, 1))
        cy = y + s * 0.8
        end = cy
        for k, v in nodes.items():
            marks, yb = rw.fact_card(pad, cy, size.w - 2 * pad, v["title"], v.get("color") or INK, v["facts"], size)
            body.append(core.layer("part", k, marks, k == default))
            end = max(end, yb)
        desc = ("Three lines of descent. PaliGemma, then π0, then π0.5, whose public checkpoint lerobot/pi05_base is the "
                "start of Spicy Chicken, Mango Rice and Plain Bagel. Isaac 0.5, whose checkpoint PerceptronAI/Isaac-0.5 was "
                "fine-tuned on the MolmoAct2-SO100/101 Dataset into PerceptronAI/Isaac-0.5-SO100_101, the start of Isaac "
                "0.5 Expert and Isaac Apple. FLUX 3 Action, whose base black-forest-labs/flux-3-action-base leads to "
                "black-forest-labs/flux-3-action-so101, the start of Crispy Falafel and Sweet Corn. A card under the "
                "diagram gives what the record says of the picked part.")
        return core.svg(sid, size, end + pad * 0.6, "Where each of this project's models comes from", desc, body,
                        arrow_marker(mid))

    def draw(size: Size) -> str:
        return draw_wide(size) if size.variant == "wide" else draw_phone(size)

    short = {"pi05_base": "pi05_base", "pi05_models": "π0.5 models here", "isaac_base": "Isaac-0.5",
             "molmoact2": "MolmoAct2 data", "isaac_so": "Isaac-0.5-SO100_101", "isaac_models": "Isaac models here",
             "flux_base": "flux-3-action-base", "flux_so": "flux-3-action-so101", "flux_models": "FLUX models here"}
    rows = [Row("part", "Part", [Option(k, short.get(k, v["title"]), color=v.get("color")) for k, v in nodes.items()])]
    body = core.explorer_body(fid, rows, [Panel("all", "The lineage of this project's models", draw(WIDE), draw(PHONE))],
                              {"part": default}, "all")
    caption = ("Where each of this project's models comes from, each family's line read from the top: the published "
               "models and data first, then the public starting checkpoints the models record names, in mono, and this "
               "project's fine-tunes last, in their family's colour (blue π0.5, violet Isaac 0.5, orange FLUX 3 Action); other works are grey. "
               "Pick a part, or click or press Enter on its box, to see what the related-work record says of it and how "
               "it is used here.")
    return Drawn(body, caption, "The lineage of this project's models")


# ── 2. The works of this page ──────────────────────────────────────────────────────────────
CHAPTERS = [("Lineage and backbones", ["pi0", "pi05", "paligemma", "fast", "flow", "ki", "groot"]),
            ("Larger models, a part trains", ["isaac", "molmoact2", "flux", "lora"]),
            ("Chunks and timing", ["act", "rtc"]),
            ("Library and arm", ["lerobot", "so101"])]


@figure(2, PAGE, "policies-works", [REC])
def works(data: core.Data) -> Drawn:
    by_part, _m = rtc_charts(data)
    charts = {"rtc": by_part, "lerobot": lerobot_charts(data)[0][2], "molmoact2": molmo_chart(data)}
    body = rw.picker(data, "fig-policies-works", "related-policies", CHAPTERS, charts, "pi05")
    caption = ("The fifteen works of this page, grouped as the chapters below group them; a teal mark beside a name means "
               "the record copies numbers from it. Pick a work, or click or press Enter on its name, to see its card: "
               "who made it and when, what it is, its claim, how this project uses it and what it means here, all in the "
               "related-work record's words. The charts of the three with numbers, redrawn from the numbers the paper "
               "reports, stand in the chapters below.")
    return Drawn(body, caption, "The works of this page")


# ── 3. Which part learns ───────────────────────────────────────────────────────────────────
@figure(3, PAGE, "recipes", [REC])
def recipes(data: core.Data) -> Drawn:
    q = lambda s: quote(data, s)
    fid = "fig-recipes"
    # (key, label, colour, backbone, expert, tokens, flow into backbone, notes)
    R = [
        ("pi0", "The π0 recipe", ACCENT, "trains", "trains", "unused", "passes",
         [("Knowledge insulation reads it", q("\"the π0 recipe by itself … leads to degradation in terms of both language "
                                              "following and training speed, as the gradients from the action expert "
                                              "degrade the pre-trained VLM backbone\" (Section 2)"))]),
        ("ki", "Knowledge insulation", ACCENT, "trains", "trains", "trains", "stopped",
         [("The method", q("discrete action tokens \"provide a substitute learning signal\" for the backbone, \"without "
                           "the disruption that would stem from gradients from the action expert\""))]),
        ("isaac_paper", "Isaac 0.5's own default", ACCENT, "trains", "trains", "unused", "passes",
         [("The paper", q(rw.BY_KEY["isaac"].claim)),
          ("Restrictions it tried", q("In the task-adaptation settings we tested, these restrictions added recipe "
                                      "complexity without producing a better final policy"))]),
        ("pi05_here", "π0.5 here", BLUE, "trains", "trains", "unused", "passes",
         [("The runs", q("trained as a full fine-tune with --policy.type=pi05, --policy.train_expert_only=false and "
                         "--policy.freeze_vision_encoder=false")),
          ("No tokens", q("the runs here train the continuous head without the FAST tokens of pre-training")),
          ("Not tested", q(rw.BY_KEY["ki"].relates))]),
        ("isaac_here", "Isaac here", VIOLET, "frozen", "trains", "unused", "none",
         [("The runs", q(rw.BY_KEY["isaac"].used)),
          ("Not tested", q("whether the frozen backbone matters for the held-out slots was not tested here"))]),
    ]
    default = "pi05_here"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        mid = f"{sid}-arrow"
        body = [core.schematic(size)]
        y = pad + s * 2.2
        if wide:
            bx = [(pad, 250), (pad + 330, 330), (pad + 750, 300)]
            yb = y
            boxes_h = s * 4.2
        else:
            cw = size.w - 2 * pad
            bx = [(pad, cw), (pad, cw), (pad, cw)]
            boxes_h = s * 3.6
        names = [("Images, joint positions,", "the command"),
                 ("Vision-language backbone", "the backbone"),
                 ("Action expert", "flow matching")]
        token_lab = ("FAST action tokens", "discrete tokens")

        def state_box(x, yy, w, h, title, sub, state, color):
            if state == "trains":
                fill, border, dash = color, color, False
                return (rect(x, yy, w, h, color, color, 2, rx=10, extra=' fill-opacity="0.22"') +
                        t(x + 14, yy + s * 1.4, title, s, INK, weight=650) + t(x + 14, yy + s * 2.7, sub + " · trains", s * 0.9, INK))
            if state == "frozen":
                return (rect(x, yy, w, h, core.BG, DIM, 1.5, rx=10, extra=' stroke-dasharray="6 4"') +
                        t(x + 14, yy + s * 1.4, title, s, SUB, weight=650) + t(x + 14, yy + s * 2.7, sub + " · frozen", s * 0.9, SUB))
            if state == "unused":
                return (rect(x, yy, w, h, "none", LINE, 1.2, rx=10, extra=' stroke-dasharray="2 5"') +
                        t(x + 14, yy + s * 1.4, title, s, DIM) + t(x + 14, yy + s * 2.7, "not trained here", s * 0.9, DIM))
            return (rect(x, yy, w, h, core.BG, LINE, 1.5, rx=10) + t(x + 14, yy + s * 1.4, title, s, INK, weight=650) +
                    t(x + 14, yy + s * 2.7, sub, s * 0.9, SUB))

        layers_top = y
        end = y
        for key, label, color, bb, ex, tok, flow, notes in R:
            out = []
            yy = layers_top
            if wide:
                pos = []
                for i, ((x, w), (title, sub)) in enumerate(zip(bx, names)):
                    st = ("input" if i == 0 else bb if i == 1 else ex)
                    out.append(state_box(x, yy, w, boxes_h, title, sub, st, color))
                    pos.append((x, w))
                out.append(arrow(bx[0][0] + bx[0][1] + 4, yy + boxes_h / 2, bx[1][0] - 6, yy + boxes_h / 2, mid))
                out.append(arrow(bx[1][0] + bx[1][1] + 4, yy + boxes_h / 2, bx[2][0] - 6, yy + boxes_h / 2, mid))
                ty = yy + boxes_h + s * 2.4
                out.append(state_box(bx[1][0], ty, bx[1][1], boxes_h * 0.85, token_lab[0], token_lab[1], tok, color))
                out.append(line(bx[1][0] + 60, yy + boxes_h, bx[1][0] + 60, ty, LINE, 1.5, ' stroke-dasharray="3 3"'))
                # The flow-matching loss reaching back into the backbone, or not.
                gy = yy + boxes_h + s * 1.2
                if flow == "passes":
                    out.append(arrow(bx[2][0] + 40, yy + boxes_h + 2, bx[1][0] + bx[1][1] - 30, gy, mid, color, 2))
                    out.append(t(bx[2][0] + 10, gy + s * 0.9, "its gradients reach the backbone", s * 0.9, INK))
                elif flow == "stopped":
                    out.append(line(bx[2][0] + 40, yy + boxes_h + 2, bx[1][0] + bx[1][1] + 30, gy, DIM, 2, ' stroke-dasharray="4 4"'))
                    out.append(line(bx[1][0] + bx[1][1] + 22, gy - 9, bx[1][0] + bx[1][1] + 22, gy + 9, INK, 3))
                    out.append(t(bx[2][0] + 10, gy + s * 0.9, "its gradients stop before the backbone", s * 0.9, INK))
                yy = ty + boxes_h * 0.85 + s * 1.2
            else:
                for i, (title, sub) in enumerate(names):
                    st = ("input" if i == 0 else bb if i == 1 else ex)
                    out.append(state_box(pad, yy, cw, boxes_h, title, sub, st, color))
                    if i < 2:
                        out.append(arrow(pad + 40, yy + boxes_h + 4, pad + 40, yy + boxes_h + s * 1.6 - 6, mid))
                    yy += boxes_h + s * 1.6
                out.append(state_box(pad, yy, cw, boxes_h, token_lab[0], token_lab[1], tok, color))
                yy += boxes_h + s * 1.3
                text = {"passes": "The action expert's gradients reach the backbone.",
                        "stopped": "The action expert's gradients stop before the backbone.",
                        "none": "The backbone is frozen; only the action expert learns."}[flow]
                m, yy = rw.para(pad, yy, text, cw, s * 0.9, INK)
                out.append(m)
                yy -= s * 0.4
            if wide and flow == "none":
                out.append(t(bx[2][0], yy - s * 0.6, "the backbone is frozen; only the action expert learns", s * 0.9, INK))
            yy += s * 0.6
            out.append(line(pad, yy, size.w - pad, yy, LINE, 1))
            m, yy = rw.fact_card(pad, yy + s * 0.6, size.w - 2 * pad, label, color if color != ACCENT else INK, notes, size,
                                 label_w=270)
            out.append(m)
            body.append(core.layer("recipe", key, "".join(out), key == default))
            end = max(end, yy)
        desc = ("A schematic of a policy: inputs, a vision-language backbone, an action expert trained with flow matching, "
                "and a head of FAST action tokens. For each recipe the parts that train are filled, frozen parts dashed: "
                "the π0 recipe and Isaac 0.5's default train backbone and expert together, so the expert's gradients reach "
                "the backbone; knowledge insulation trains the backbone on FAST tokens and stops the expert's gradients; "
                "π0.5 here trains everything without the tokens; Isaac here trains only the action expert.")
        return core.svg(sid, size, end + pad * 0.6, "Which part of the policy learns, recipe by recipe", desc, body,
                        arrow_marker(mid))

    rows = [Row("recipe", "Recipe", [Option(k, l, color=(c if c != ACCENT else None)) for k, l, c, *_r in R])]
    takeaways = [Takeaway("Knowledge insulation against π0.5 here", q(rw.BY_KEY["ki"].relates)[0].upper()
                          + rw.BY_KEY["ki"].relates[1:] + ".", {"recipe": "ki"}, [])]
    body = core.explorer_body(fid, rows, [Panel("all", "Which part of the policy learns", draw(WIDE), draw(PHONE))],
                              {"recipe": default}, "all", takeaways=takeaways)
    caption = ("Which part of the policy learns, and whether the action expert's gradients reach the vision-language "
               "backbone, in two published recipes, Isaac 0.5's own default and this project's π0.5 and Isaac runs. "
               "A schematic: filled parts train, dashed parts stay frozen. Pick a recipe to see it with the record's "
               "words beside it. Nothing here was tested on this project's runs.")
    return Drawn(body, caption, "Which part of the policy learns, recipe by recipe")


# ── 6. MolmoAct2 on the SO-100 ─────────────────────────────────────────────────────────────
@figure(6, PAGE, "molmoact2-so100", [REC])
def molmoact2(data: core.Data) -> Drawn:
    ch = molmo_chart(data)
    ch.takeaways = [Takeaway("π0 wins Block in box", "π0-SO100/101 scores 90.0 on Block in box against 33.3 for MolmoAct2.",
                             {"model": "π0-SO100/101"}, [])]
    rows = table(data, BY("molmoact2").head, 0)
    assert rw.lookup(rows, "π0-SO100/101", "Block in box") == "90.0" and rw.lookup(rows, "MolmoAct2-SO100/101", "Block in box") == "33.3"
    caption = ("MolmoAct2's Table 7, redrawn from the numbers the paper reports, as the related-work record copies them: "
               "success rates on an SO-100 with a wrist camera and an external camera at a random position, with partial "
               "credit, a mean over 15 trials per cell. Pick a model; the grey ticks mark the other two models. These are "
               "SO-100 results of other models, not of this project's.")
    return rw.chart_figure(ch, caption)


# ── 8. Chunks ──────────────────────────────────────────────────────────────────────────────
@figure(8, PAGE, "chunks", [REC])
def chunks(data: core.Data) -> Drawn:
    q = lambda s: quote(data, s)
    q("all three families run action chunks of joint targets: π0.5 runs 15 of 50, Isaac 30 of 60, FLUX replans every 32")
    fid = "fig-chunks"
    F = [("pi05", "π0.5, sync mode", BLUE, 50, 15, "sync",
          [("Chunks", q("π0.5 runs 15 of 50")), ("Sync mode", q("sync mode, where the arm waits at each replan")),
           ("Where 50 comes from", q("chunks of 50 (--policy.chunk_size=50 in lab/training/pi05/train.sh)"))]),
         ("pi05_rtc", "π0.5 with RTC", BLUE, 50, 15, "rtc",
          [("Real-time chunking", q("\"generates the next action chunk while executing the current one, 'freezing' "
                                    "actions guaranteed to execute and 'inpainting' the rest\"")),
           ("Here", q("Mango Rice in RTC never lifted the vial and was then run in sync mode")),
           ("Not logged", q("the project's RTC rate was never logged"))]),
         ("isaac", "Isaac 0.5", VIOLET, 60, 30, "sync",
          [("Chunks", q("On the arm they run in sync mode, 30 of each 60 actions")), ("No RTC", q("\"Isaac has no RTC\""))]),
         ("flux", "FLUX 3 Action", ORANGE, None, 32, "sync",
          [("Chunks", q("FLUX replans every 32")), ("No RTC", q("it has no real-time chunking"))])]
    default = "pi05"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = [core.schematic(size)]
        x0, x1 = pad, size.w - pad
        unit = (x1 - x0) / (64 if wide else 64)
        y_top = pad + s * 2.4
        end = y_top
        for key, label, color, n, run, mode, notes in F:
            out = []
            y = y_top
            out.append(t(x0, y, label, s, color, weight=650))
            y += s * 1.0
            h = s * 1.3
            shown = n if n else run + 12
            # The first chunk: executed cells solid, the rest outlined.
            for i in range(shown):
                cx = x0 + i * unit
                if n is None and i >= run:
                    out.append(rect(cx + 0.5, y, unit - 1, h, "none", DIM, 1, extra=' stroke-dasharray="2 3"'))
                elif i < run:
                    out.append(rect(cx + 0.5, y, unit - 1, h, color, rx=1))
                else:
                    out.append(rect(cx + 1, y + 0.5, unit - 2, h - 1, "none", color, 1.2, rx=1))
            lab1 = f"a chunk of {n}: the arm runs the first {run}" if n else f"replans every {run}; the chunk length is not in this record"
            out.append(t(x0, y + h + s * 1.25, lab1, s * 0.9, SUB))
            y2 = y + h + s * 2.6
            if mode == "rtc":
                begin0 = run - 6
                n2 = len(rw.lines_of(q("generates the next action chunk while executing the current one"),
                                     x1 - x0 - begin0 * unit, s * 0.9))
                if n2 > 1:
                    y2 += (len(rw.lines_of(q("generates the next action chunk while executing the current one"),
                                           x1 - x0, s * 0.9)) - 1) * s * 1.2 + s * 0.3
            # The next chunk, after a wait in sync mode or planned while moving with RTC.
            start = run
            if mode == "sync":
                wait = 4
                out.append(rect(x0 + start * unit, y2, wait * unit, h, "none", INK, 1.2, rx=3, extra=' stroke-dasharray="3 3"'))
                out.append(t(x0 + (start + wait) * unit + 8, y2 - s * 0.35, "the arm waits", s * 0.9, INK))
                begin = start + wait
            else:
                begin = start - 6
                label2 = q("generates the next action chunk while executing the current one")
                lines2 = rw.lines_of(label2, x1 - x0 - begin * unit, s * 0.9)
                if len(lines2) > 1:   # on a phone the label stands above the chunk, from the left edge
                    lines2 = rw.lines_of(label2, x1 - x0, s * 0.9)
                    for j, ln in enumerate(lines2):
                        out.append(t(x0, y2 - s * 0.35 - (len(lines2) - 1 - j) * s * 1.2, ln, s * 0.9, INK))
                else:
                    out.append(t(x0 + begin * unit, y2 - s * 0.35, label2, s * 0.9, INK))
            m = n if n else run + 12
            for i in range(min(m, 64 - begin)):
                cx = x0 + (begin + i) * unit
                if n is None and i >= run:
                    out.append(rect(cx + 0.5, y2, unit - 1, h, "none", DIM, 1, extra=' stroke-dasharray="2 3"'))
                elif i < run:
                    out.append(rect(cx + 0.5, y2, unit - 1, h, color, rx=1, extra=' fill-opacity="0.75"'))
                else:
                    out.append(rect(cx + 1, y2 + 0.5, unit - 2, h - 1, "none", color, 1.2, rx=1))
            out.append(t(x0, y2 + h + s * 1.25, "the next chunk", s * 0.9, SUB))
            y = y2 + h + s * 2.2
            out.append(line(x0, y, x1, y, LINE, 1))
            mk, y = rw.fact_card(x0, y + s * 0.4, x1 - x0, label, color, notes, size, label_w=240)
            out.append(mk)
            body.append(core.layer("family", key, "".join(out), key == default))
            end = max(end, y)
        desc = ("A schematic of action chunks: each cell one predicted joint target, filled where the arm runs it. π0.5 runs "
                "15 of a chunk of 50, then waits for the next chunk in sync mode, or has it planned while moving with RTC; "
                "Isaac 0.5 runs 30 of 60 in sync mode; FLUX 3 Action replans every 32, its chunk length not in the record.")
        return core.svg(sid, size, end + pad * 0.6, "How each family runs its chunks of actions", desc, body)

    rows = [Row("family", "Family", [Option(k, l, color=c) for k, l, c, *_r in F])]
    body = core.explorer_body(fid, rows, [Panel("all", "How each family runs its chunks", draw(WIDE), draw(PHONE))],
                              {"family": default}, "all")
    caption = ("How each family runs its chunks of joint targets on the arm, a schematic drawn from the numbers the records "
               "give: each cell one predicted action, filled where the arm runs it. Pick a family; π0.5 with RTC shows the "
               "next chunk planned while the arm still moves, as real-time chunking does. The wait and the overlap are not "
               "to scale.")
    return Drawn(body, caption, "How each family runs its chunks of actions")


# ── 9. Real-time chunking's latency ────────────────────────────────────────────────────────
@figure(9, PAGE, "rtc-latency", [REC])
def rtc_latency(data: core.Data) -> Drawn:
    by_part, by_method = rtc_charts(data)
    quote(data, "Table 1, latency of inference-time methods applied to π0.5, on-GPU inference only, RTX 4090, bfloat16, "
                "5 denoising steps, mean of 10 calls")
    note = ("For this project: " + quote(data, rw.BY_KEY["rtc"].relates) + ".")
    by_part.notes = [note]
    by_method.notes = [note]
    caption = ("Real-time chunking's cost in time, redrawn from the numbers the paper reports in its Tables 3 and 1, as the "
               "related-work record copies them: π0.5 on an RTX 4090, on-GPU inference only, 5 denoising steps, mean of "
               "10 calls. Table 3 splits the time by part; turn the bars without and with RTC on and off. Table 1 sets RTC "
               "beside other inference-time methods. The extra time is all in the denoising steps.")
    return rw.multi_chart("fig-rtc-latency", "Table", [("parts", "By part (Table 3)", by_part),
                                                    ("methods", "By method (Table 1)", by_method)], "parts", caption,
                       "Real-time chunking's cost in inference time")


# ── 11. LeRobot's sync and async inference ─────────────────────────────────────────────────
@figure(11, PAGE, "lerobot-async", [REC])
def lerobot_async(data: core.Data) -> Drawn:
    charts = lerobot_charts(data)
    note = quote(data, "its Table 5 is SmolVLA on an SO-100, not a model used here")
    for _k, _l, ch in charts:
        ch.notes = ["For this project: " + quote(data, rw.BY_KEY["lerobot"].relates) + "; " + note + "."]
    caption = ("LeRobot's Table 5, redrawn from the numbers the paper reports, as the related-work record copies them: "
               "SmolVLA in LeRobot on an SO-100 arm, regular (Sync) against asynchronous (Async) inference, 10 test "
               "episodes of 60 s. Pick the table's part, and turn Sync and Async on and off. Async finished faster and "
               "handled more cubes, at a lower average success.")
    return rw.multi_chart("fig-lerobot-async", "Measure", charts, "success", caption,
                       "Regular against asynchronous inference in LeRobot")
