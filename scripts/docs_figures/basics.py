"""Figures of the Methods page "Learning from demonstrations, the basics"
(docs/topics/methods/learning-basics/index.md).

The page is a primer: it explains the ideas the records use and adds no result. Every
fact about this project or a paper that a figure draws comes from a record, and the script
asserts that the record still says it, word for word once its Markdown is read as text
(`say`): a figure cannot drift from its record. The loss curves of Figure 5 are read from
src/data/training.json and src/data/gate.json, as on the Training page; every number the
figure writes beside them is checked against the training, models and results records.
"""
from __future__ import annotations

import math

import core
import overview
import related as rw
from core import INK, LINE, SUB, WIDE, Drawn, Legend, Option, Panel, Row, Size, claim, esc, figure, line, rect, t, text_width
from mt_parts import ACCENT, PHONE, arrow, arrow_marker, picked_ring, squares, stage_mark
from training import nice_log_domain

PAGE = "methods/learning-basics"
PAGE_MD = "docs/topics/methods/learning-basics/index.md"
RIG, DEMOS, MODELS = overview.RIG, overview.DEMOS, overview.MODELS
TRAINING, EVALUATION, RESULTS = overview.TRAINING, overview.EVALUATION, overview.RESULTS
REC = rw.REC
BLUE, VIOLET, ORANGE = core.family_color("pi05"), core.family_color("isaac"), core.family_color("flux")
PUDDING = core.run_color("pi05", "Mango Pudding")

_TEXT: dict[tuple[int, str], str] = {}


def say(data: core.Data, path: str, phrase: str) -> str:
    """The phrase, after asserting that the record at `path` says it (links read as their words,
    code and bold marks dropped, spaces collapsed)."""
    key = (id(data), path)
    if key not in _TEXT:
        _TEXT[key] = rw.clean(data.text(path))
    assert rw.clean(phrase) in _TEXT[key], f"{path} no longer says “{phrase}”; fix the figure or the page"
    return phrase


def small(size: Size) -> float:
    """Secondary labels: a little smaller on the wide drawing, never under 11 px on a phone."""
    return size.label * (0.9 if size.variant == "wide" else 1.0)


def para(x, y, text, width, s, color=INK, weight=400, gap=1.32):
    return rw.para(x, y, text, width, s, color, weight, gap)


def box(x, y, w, h, title, sub, size, border=LINE, title_color=INK, fill=None, sw=1.5):
    """A box with a bold title and a wrapped grey line under it."""
    s, sm = size.label, small(size)
    out = [rect(x, y, w, h, fill or core.BG, border, sw, rx=10, extra=' fill-opacity="0.14"' if fill else "")]
    if fill:   # the tinted fill under an opaque panel colour would let the grid through; draw the edge again
        out.append(rect(x, y, w, h, "none", border, sw, rx=10))
    out.append(t(x + 14, y + s * 1.45, title, s, title_color, weight=650))
    yy = y + s * 1.45 + sm * 1.4
    for ln in rw.lines_of(sub, w - 28, sm):
        out.append(t(x + 14, yy, ln, sm, SUB))
        yy += sm * 1.3
    return "".join(out)


def box_height(sub, w, size):
    s, sm = size.label, small(size)
    return s * 1.45 + sm * 1.4 + (len(rw.lines_of(sub, w - 28, sm)) - 1) * sm * 1.3 + s * 0.9


# ── 1. One demonstration ───────────────────────────────────────────────────────────────────
CAMS = [("top_down", "Overhead"), ("left_top", "Across the table"), ("left_bottom", "Near table level"),
        ("right", "From the side"), ("wrist", "On the gripper")]
JOINTS = ["shoulder_pan", "shoulder_lift", "elbow_flex", "wrist_flex", "wrist_roll", "gripper"]
COMMAND = "Move the vial from position 3 of the right rack to slot 6 of the left rack."


@figure(1, PAGE, "one-demonstration", [DEMOS, RIG])
def one_demonstration(data: core.Data) -> Drawn:
    say(data, DEMOS, "One move recorded by a person driving the leader arm while the follower arm copied it, with all "
                     "cameras and joint positions logged")
    say(data, DEMOS, "Each demonstration is one episode of a LeRobot dataset")
    say(data, DEMOS, "`action`, the leader arm's positions, which the person sets; and `observation.state`, the follower "
                     "arm's measured positions")
    say(data, DEMOS, "The models read `observation.state` and learn to output `action`")
    say(data, DEMOS, "A demonstration usually lasts 15 to 20 seconds")
    say(data, RIG, "All five record at 30 frames a second")
    say(data, RIG, "The rig records every camera at 640 × 480 and 30 frames a second")
    say(data, RIG, "The six, in order, are " + ", ".join(JOINTS[:-1]) + " and " + JOINTS[-1])
    for key, name in CAMS:
        say(data, RIG, f"| {key} | {name} |")
    say(data, RIG, f"One recorded command for R3 → L6, from src/data/october.json (wordings.example): > {COMMAND}")
    fid = "fig-one-demonstration"
    parts = [("cameras", "Five cameras"), ("joints", "Six joint angles"), ("command", "The command"),
             ("moment", "One training example")]

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad, sm = size.label, size.pad, small(size)
        sid = f"{fid}-{size.variant}"
        mid = f"{sid}-arrow"
        body = [core.schematic(size)]
        lw = 270 if wide else 168
        x0, x1 = pad + lw, size.w - pad
        n = 22 if wide else 8
        cw = (x1 - x0) / n
        m = 7 if wide else 2          # the column of the training example's moment
        k = 8 if wide else 4          # the chunk drawn after it
        title = "One demonstration of the move R3 → L6" if wide else "One demonstration: R3 → L6"
        body.append(t(pad, pad + s, title, s, INK, weight=650))
        y_label = pad + s * 2.7
        y = y_label + s * 0.9

        def head(y, text, sub):
            out = [t(pad, y + s, text, s, INK, weight=650)]
            if wide:
                out.append(t(x0, y + s, sub, sm, SUB))
                return "".join(out), y + s * 1.6
            m2, yy = para(pad, y + s * 2.3, sub, size.w - 2 * pad, sm, SUB)
            out.append(m2)
            return "".join(out), yy - sm * 1.32 + s * 0.6

        top = y
        band_at = len(body)        # the moment's band goes under every stream, so no label is crossed by it
        # The five cameras: a strip of frames each.
        out, y = head(y, "Five cameras", "640 × 480 each, 30 frames a second" if wide else "30 frames a second")
        for key, name in CAMS:
            rh = s * (1.15 if wide else 1.45)
            out += t(pad, y + rh * (0.8 if wide else 0.72), name, sm, SUB)
            for i in range(n):
                out += rect(x0 + i * cw + 2, y, cw - 4, rh, ACCENT, ACCENT, 1, rx=3, extra=' fill-opacity="0.2"')
            y += rh + s * 0.3
        body.append(core.layer("show", "cameras", out, True))
        y += s * 0.6
        # The six joint angles: one reading per joint in every frame.
        out, y = head(y, "Six joint angles", "the follower arm's, as measured, in every frame")
        for j in JOINTS:
            rh = s * 1.05
            out += t(pad, y + rh * 0.75, j, sm, SUB)
            for i in range(n):
                out += f'<circle cx="{x0 + (i + 0.5) * cw:.1f}" cy="{y + rh * 0.45:.1f}" r="3.4" fill="{ACCENT}"/>'
            y += rh + s * 0.15
        body.append(core.layer("show", "joints", out, True))
        y += s * 0.6
        # The command: one sentence for the whole demonstration.
        out, y = head(y, "The command", "one sentence, the same for the whole demonstration")
        cx0 = x0 if wide else pad
        lines = rw.lines_of(COMMAND, x1 - cx0 - 28, sm)
        bh = s * 0.8 + len(lines) * sm * 1.35
        out += rect(cx0, y, x1 - cx0, bh, ACCENT, ACCENT, 1.2, rx=8, extra=' fill-opacity="0.12"')
        for i, ln in enumerate(lines):
            out += t(cx0 + 14, y + s * 0.4 + sm * 1.05 + i * sm * 1.35, ln, sm, INK)
        y += bh
        bottom = y
        body.append(core.layer("show", "command", out, True))
        y += s * 1.0
        # One training example: what the model is given at one moment, and what it learns to give back.
        xm = x0 + m * cw
        band = rect(xm - 2, top - 6, cw + 4, bottom - top + 12, INK, rx=6, extra=' fill-opacity="0.13" class="vs-band"')
        band += rect(xm - 2, top - 6, cw + 4, 4, INK, rx=2) + rect(xm - 2, bottom + 2, cw + 4, 4, INK, rx=2)
        body.insert(band_at, core.layer("show", "moment", band, True))
        out = ""
        label = "one moment: what the model is given"
        if wide:
            out += t(xm, y_label, label, sm, INK)
        else:
            out += t(pad, y_label, label, sm, INK)
        out += line(xm + cw / 2, y_label + sm * 0.35, xm + cw / 2, top - 8, INK, 1.2)
        # What it learns to give back: the cells after the moment, joined to it by an arrow.
        y2 = y + s * 0.4
        ch = s * 1.3
        for i in range(k):
            cx = x0 + (m + 1 + i) * cw
            out += rect(cx + 2, y2, cw - 4, ch, ACCENT, rx=3)
        out += (f'<path d="M{xm + cw / 2:.1f} {bottom + 8:.1f}V{y2 + ch / 2:.1f}H{x0 + (m + 1) * cw - 4:.1f}" '
                f'stroke="{INK}" stroke-width="1.8" fill="none" marker-end="url(#{mid})"/>')
        if wide:
            out += t(pad, y2 + ch * 0.75, "What it learns to give back", s, INK, weight=650)
            out += t(x0 + (m + 1) * cw + 2, y2 + ch + sm * 1.4, "the leader arm's angles that came next, a chunk ahead", sm, SUB)
            y = y2 + ch + sm * 1.4
        else:
            m2, y = para(pad, y2 + ch + s * 1.3, "What it learns to give back: the leader arm's angles that came next, a "
                                                 "chunk ahead", size.w - 2 * pad, sm, INK)
            out += m2
            y -= sm * 1.0
        body.append(core.layer("show", "moment", out, True))
        y += s * 1.2
        if wide:  # the time's label at the end of the arrow, on its line
            tl = "time: usually 15 to 20 s in all"
            body.append(arrow(x0, y, x1 - text_width(tl, sm) - 16, y, mid, SUB, 1.5))
            body.append(t(x1, y + sm * 0.35, tl, sm, SUB, "end"))
            end = y + s * 0.6
        else:
            body.append(arrow(x0, y, x1, y, mid, SUB, 1.5))
            body.append(t(x1, y + s * 1.35, "time: usually 15 to 20 s in all", sm, SUB, "end"))
            end = y + s * 1.8
        desc = ("A schematic of one demonstration as parallel streams over time: five camera streams, one strip of frames "
                "each; six joint angles of the follower arm, one reading per joint in every frame; and the command, one sentence for the whole "
                "demonstration. A shaded column marks one moment, what the model is given in one training example, and "
                "an arrow leads to a short run of filled cells after it, the leader arm's angles that came next, which it "
                "learns to give back. A demonstration usually lasts 15 to 20 seconds. Buttons show and hide each part.")
        return core.svg(sid, size, end + pad * 0.4, "What one demonstration holds", desc, body, arrow_marker(mid))

    rows = [Row("show", "Show", [Option(k, l, default=True) for k, l in parts], multi=True)]
    body = core.explorer_body(fid, rows, [Panel("all", "What one demonstration holds", draw(WIDE), draw(PHONE))], {}, "all")
    caption = ("What one demonstration holds, as a schematic: the five camera streams, the six joint angles in the order "
               "the recordings name them, and the one sentence of the command, here the recorded command for R3 → L6. "
               "Both arms are recorded: the model reads the follower arm's measured angles and learns to give back the "
               "leader arm's, the ones the person set; <i>One training example</i> marks one moment and what the model "
               "learns to give back for it. Turn each part on and off. The number of frames is not to scale.")
    return Drawn(body, caption, "What one demonstration holds")


# ── 2. What a policy reads and writes ──────────────────────────────────────────────────────
PARTS = [("cameras", "Camera images"), ("joints", "Joint angles"), ("command", "The command"), ("model", "The model"),
         ("output", "Joint targets")]


def families(data: core.Data) -> dict[str, dict]:
    def q(path, phrase):
        return say(data, path, phrase)

    isaac_joints = q(REC, "it reads RGB images, a language instruction and the joint state and predicts absolute "
                          "joint and gripper targets for one arm")
    isaac_cmd = q(MODELS, "idle start and end cut, operator removed from the wrist camera's start frames, one sentence per move")
    isaac_model = [("The whole model", q(REC, "one 36-billion-parameter sparse model") + ", whose second stage "
                    + q(REC, "runs the 0.58B DiT").replace("runs", "is") + ", the Flow expert"),
                   ("In the record", q(REC, "the Flow expert, conditioned on the backbone's states, with 10 Euler updates"))]
    q(REC, "The second inference stage \"runs the 0.58B DiT\", the Flow expert")
    isaac_out = [("The chunk", q(REC, "The policy returns a 60 × 6 action chunk for each observation"))]
    return {
        "pi05": dict(
            label="π0.5", color=BLUE, models="Plain Bagel and the other π0.5 models",
            box={"cameras": "five cameras", "joints": "six joint positions", "command": "one sentence per move",
                 "model": "PaliGemma reads images and text; an action expert writes actions",
                 "output": "6 joint targets in chunks of 50"},
            cards={
                "cameras": [("Which", q(RIG, "All five colour cameras: top_down, left_top, left_bottom, right, wrist")),
                            ("Size", "recorded at 640 × 480; the 9 Nov Lab note " + q(RIG, "gives the model's input as 224×224"))],
                "joints": [("What", q(MODELS, "the 6 joint positions")),
                           ("In order", q(RIG, "shoulder_pan, shoulder_lift, elbow_flex, wrist_flex, wrist_roll and gripper"))],
                "command": [("In training", q(TRAINING, "one sentence, the one typed at the robot, gives every number clean repeats")),
                            ("Read by", "PaliGemma: " + q(REC, "the command is read through its tokenizer and language model"))],
                "model": [("Vision and language", "PaliGemma, " + q(REC, "based on the SigLIP-So400m vision encoder and the "
                                                                         "Gemma-2B language model")),
                          ("Action expert", q(REC, "a separate action expert that produces continuous actions via flow matching")),
                          ("Starts from", q(MODELS, "lerobot/pi05_base")),
                          ("Size", q(MODELS, "holds 3,616,757,520 parameters, about 3.6 billion") + "; every one of them trains")],
                "output": [("The chunk", q(MODELS, "output is 6 joint targets in chunks of 50, run with n_action_steps=15"))],
            }),
        "isaac": dict(
            label="Isaac 0.5 Expert", color=VIOLET, models="Isaac 0.5 Expert",
            box={"cameras": "two cameras: overhead, on the gripper", "joints": "the joint state",
                 "command": "one sentence per move", "model": "a 36-billion-parameter model with a 0.58-billion action expert",
                 "output": "a 60 × 6 action chunk"},
            cards={
                "cameras": [("Which", q(MODELS, "top_down and wrist. The checkpoint has exactly two camera slots, so it sees "
                                                "two of the five cameras."))],
                "joints": [("What", isaac_joints)],
                "command": [("In training", isaac_cmd)],
                "model": isaac_model,
                "output": isaac_out + [("On the arm", q(EVALUATION, "plans 60 actions in about half a second and runs 30 of them"))],
            }),
        "apple": dict(
            label="Isaac Apple", color=VIOLET, models="Isaac Apple",
            box={"cameras": "all five cameras", "joints": "the joint state", "command": "one sentence per move",
                 "model": "the same model as Isaac 0.5 Expert, given five camera slots",
                 "output": "a 60 × 6 action chunk"},
            cards={
                "cameras": [("Which", q(MODELS, "wrist and top_down go into the same two slots as for Isaac 0.5 Expert, "
                                                "Isaac's top and side, and left_top, left_bottom and right into slots of "
                                                "their own"))],
                "joints": [("What", isaac_joints)],
                "command": [("In training", q(MODELS, "the operator removed from the start frames of the wrist and "
                                                      "near-table-level cameras, one sentence per move"))],
                "model": isaac_model + [("Started from", q(MODELS, "a starting package given five camera slots instead of two"))],
                "output": isaac_out + [("On the arm", q(EVALUATION, "plans 60 actions in about 0.62 s and runs 30 of them"))],
            }),
        "flux": dict(
            label="FLUX 3 Action", color=ORANGE, models="Crispy Falafel",
            box={"cameras": "two cameras on one canvas", "joints": "the joint positions",
                 "command": "the 100's own wordings", "model": "a 7-billion-parameter world-action model",
                 "output": "chunks of 42, runs 32"},
            cards={
                "cameras": [("Which", q(MODELS, "top_down and wrist, side by side on one 256 × 512 canvas")),
                            ("Why two", q(MODELS, "FLUX takes a scene view and a wrist view"))],
                "joints": [("What", q(REC, "the model uses camera images and joint positions to predict motor commands "
                                           "and their visual outcomes together"))],
                "command": [("In training", "the 100 as recorded, " + q(TRAINING, "100 wordings for 100 demonstrations")),
                            ("Prompt dropout", q(TRAINING, "prompt dropout 0.1 (share of samples shown without their prompt)"))],
                "model": [("The whole model", q(REC, "\"an open-weight 7B world-action-model derived from our multimodal FLUX 3 "
                                                   "backbone\"") + ", in Black Forest Labs' words"),
                          ("It also predicts", q(TRAINING, "FLUX learns to predict future video as well as actions"))],
                "output": [("On the arm", q(MODELS, "it replans every 32 actions with a freeze of about 1.3 s")),
                           ("The chunk", q(MODELS, "42 predicted, 32 executed") + ", as the checkpoints' config "
                            "sets it (" + q(MODELS, "`chunk_size` 42, `n_action_steps` 32").replace("`", "") + ")")],
            }),
    }


@figure(2, PAGE, "reads-writes", [RIG, MODELS, TRAINING, EVALUATION, REC])
def reads_writes(data: core.Data) -> Drawn:
    fams = families(data)
    fid = "fig-reads-writes"
    default_part = "model"

    def draw(size: Size, key: str) -> str:
        f = fams[key]
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{key}-{size.variant}"
        mid = f"{sid}-arrow"
        body = [core.schematic(size)]
        titles = dict(PARTS)
        titles["model"] = f["label"]
        pos = {}
        y0 = pad + s * 1.6
        if wide:
            ix, iw = pad, 300
            mx, mw = pad + 380, 400
            ox = pad + 860
            ow = size.w - pad - ox
            y = y0
            for k in ("cameras", "joints", "command"):
                h = box_height(f["box"][k], iw, size)
                pos[k] = (ix, y, iw, h)
                y += h + s * 0.9
            bottom = y - s * 0.9
            pos["model"] = (mx, y0, mw, bottom - y0)
            oh = box_height(f["box"]["output"], ow, size)
            pos["output"] = (ox, y0 + (bottom - y0 - oh) / 2, ow, oh)
            for k in ("cameras", "joints", "command"):
                x, yy, w, h = pos[k]
                body.append(arrow(x + w + 4, yy + h / 2, mx - 8, yy + h / 2, mid))
            x, yy, w, h = pos["output"]
            body.append(arrow(mx + mw + 4, yy + h / 2, ox - 8, yy + h / 2, mid))
        else:
            cw = size.w - 2 * pad
            y = y0
            for k in ("cameras", "joints", "command", "model", "output"):
                h = box_height(f["box"][k], cw, size)
                pos[k] = (pad, y, cw, h)
                y += h + (s * 0.6 if k in ("cameras", "joints") else s * 1.9)
                if k in ("command", "model"):
                    body.append(arrow(pad + cw / 2, y - s * 1.9 + 4, pad + cw / 2, y - 8, mid))
            bottom = y - s * 1.9
        for k, _label in PARTS:
            x, yy, w, h = pos[k]
            if k == "model":
                marks = box(x, yy, w, h, titles[k], f["box"][k], size, f["color"], f["color"], fill=f["color"], sw=2)
            else:
                marks = box(x, yy, w, h, titles[k], f["box"][k], size)
            body.append(core.clickable(marks, {"part": k}, f"Show what {titles[k]} is for {f['label']}"))
            body.append(core.layer("part", k, picked_ring(x, yy, w, h, 10), k == default_part))
        y = bottom + s * 1.4
        body.append(line(pad, y, size.w - pad, y, LINE, 1))
        end = y
        for k, label in PARTS:
            name = f["label"] if k == "model" else f"{label}, {f['label']}"
            marks, yb = rw.fact_card(pad, y + s * 0.5, size.w - 2 * pad, name, f["color"], f["cards"][k], size, label_w=220)
            body.append(core.layer("part", k, marks, k == default_part))
            end = max(end, yb)
        desc = (f"What {f['models']} reads and writes: camera images ({f['box']['cameras']}), joint angles "
                f"({f['box']['joints']}) and the command ({f['box']['command']}) go into the model "
                f"({f['box']['model']}), which writes joint targets ({f['box']['output']}). A card under the boxes "
                "gives the record's words on the picked part.")
        return core.svg(sid, size, end + pad * 0.4, f"What {f['label']} reads and writes", desc, body, arrow_marker(mid))

    rows = [Row("family", "Model", [Option(k, f["label"], color=f["color"]) for k, f in fams.items()]),
            Row("part", "Part", [Option(k, l) for k, l in PARTS])]
    panels = [Panel(k, f"What {f['label']} reads and writes", draw(WIDE, k), draw(PHONE, k)) for k, f in fams.items()]
    body = core.explorer_body(fid, rows, panels, {"family": "pi05", "part": default_part}, "{family}")
    caption = ("What a policy here reads and writes: camera images, the joint angles and the command go in; joint targets "
               "come out. Pick a model, then a part, or click or press Enter on a box, to read what the records say of "
               "it. The colour names the family: blue π0.5, violet Isaac 0.5, orange FLUX 3 Action.")
    return Drawn(body, caption, "What a policy reads and writes")


# ── 3. The loop on the arm ─────────────────────────────────────────────────────────────────
@figure(3, PAGE, "loop", [EVALUATION, MODELS, REC])
def loop(data: core.Data) -> Drawn:
    q = say
    q(data, EVALUATION, "The model replans every few dozen actions. In sync mode the arm waits for each replan; with RTC it does not.")
    q(data, EVALUATION, "aims for a control rate of 30 per second, and sends joint targets to the arm")
    q(data, REC, "all three families run action chunks of joint targets: π0.5 runs 15 of 50, Isaac 30 of 60, FLUX replans every 32")
    q(data, REC, "\"Isaac has no RTC\"")
    q(data, EVALUATION, "always sync: FLUX has no RTC")
    q(data, EVALUATION, "π0.5 supports it; FLUX 3 Action does not")
    q(data, MODELS, "it replans every 32 actions with a freeze of about 1.3 s")
    q(data, MODELS, "sets `chunk_size` 42, `n_action_steps` 32")
    fams = [("π0.5", BLUE, "a chunk of 50", "the first 15", "sync, or RTC"),
            ("Isaac 0.5", VIOLET, "a chunk of 60", "the first 30", "sync only"),
            ("FLUX 3 Action", ORANGE, "a chunk of 42", "the first 32, then freezes about 1.3 s", "sync only")]
    fid = "fig-loop"
    steps = [("1 · Look", "the camera images, the joint angles and the command, at this moment"),
             ("2 · Predict a chunk", "joint targets for the next stretch of time, in one go"),
             ("3 · Run its start", "the arm moves through the first actions without a new look")]

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad, sm = size.label, size.pad, small(size)
        sid = f"{fid}-{size.variant}"
        mid = f"{sid}-arrow"
        body = [core.schematic(size)]
        y0 = pad + s * 1.6
        if wide:
            w, gap = 300, 90
            x = (size.w - (3 * w + 2 * gap)) / 2
            h = max(box_height(sub, w, size) for _t, sub in steps) + s * 1.6
            xs = [x + i * (w + gap) for i in range(3)]
            for i, (title, sub) in enumerate(steps):
                body.append(box(xs[i], y0, w, h, title, sub, size, INK if i == 1 else LINE))
                if i < 2:
                    body.append(arrow(xs[i] + w + 6, y0 + h / 2, xs[i + 1] - 8, y0 + h / 2, mid, INK))
            # The chunk inside step 2: the cells the arm runs are filled.
            cell = (w - 28) / 12
            for j in range(12):
                cx = xs[1] + 14 + j * cell
                yy = y0 + h - s * 1.5
                body.append(rect(cx + 1, yy, cell - 2, s * 0.9, ACCENT, rx=2) if j < 4 else
                            rect(cx + 1.5, yy + 0.5, cell - 3, s * 0.9 - 1, "none", ACCENT, 1.2, rx=2))
            # The way back: from step 3 to step 1, under the boxes.
            yb = y0 + h + s * 1.6
            back = (f'<path d="M{xs[2] + w / 2:.1f} {y0 + h + 4:.1f}V{yb:.1f}H{xs[0] + w / 2:.1f}V{y0 + h + 10:.1f}" '
                    f'stroke="{INK}" stroke-width="2.2" fill="none" marker-end="url(#{mid})"/>')
            body.append(back)
            body.append(t(size.w / 2, yb + s * 1.3, "then it looks again: in sync mode the arm waits while the next chunk "
                                                   "is predicted; with RTC it does not", sm, INK, "middle"))
            y = yb + s * 2.6
        else:
            cw = size.w - 2 * pad
            x = pad + s * 1.6
            w = cw - s * 1.6
            y = y0
            tops = []
            for i, (title, sub) in enumerate(steps):
                h = box_height(sub, w, size) + (s * 1.4 if i == 1 else 0)
                body.append(box(x, y, w, h, title, sub, size, INK if i == 1 else LINE))
                tops.append((y, h))
                if i == 1:
                    cell = (w - 28) / 10
                    for j in range(10):
                        cx = x + 14 + j * cell
                        yy = y + h - s * 1.4
                        body.append(rect(cx + 1, yy, cell - 2, s * 0.85, ACCENT, rx=2) if j < 3 else
                                    rect(cx + 1.5, yy + 0.5, cell - 3, s * 0.85 - 1, "none", ACCENT, 1.2, rx=2))
                y += h
                if i < 2:
                    body.append(arrow(x + w / 2, y + 4, x + w / 2, y + s * 1.6 - 6, mid, INK))
                    y += s * 1.6
            (y3, h3), (y1, h1) = tops[2], tops[0]
            back = (f'<path d="M{x:.1f} {y3 + h3 / 2:.1f}H{pad + 4:.1f}V{y1 + h1 / 2:.1f}H{x - 8:.1f}" '
                    f'stroke="{INK}" stroke-width="2.2" fill="none" marker-end="url(#{mid})"/>')
            body.append(back)
            y += s * 1.4
            m, y = para(pad, y, "Then it looks again: in sync mode the arm waits while the next chunk is predicted; "
                                "with RTC it does not.", cw, sm, INK)
            body.append(m)
            y += s * 0.4
        # The three families' numbers.
        body.append(line(pad, y, size.w - pad, y, LINE, 1))
        y += s * 1.5
        heads = ["Family", "Predicts", "Runs before it looks again", "Mode"]
        if wide:
            cols = [pad, pad + 260, pad + 520, pad + 900]
            for c, hd in zip(cols, heads):
                body.append(t(c, y, hd, sm, SUB))
            y += s * 1.5
            for name, color, pred, runs, mode in fams:
                for c, v, col, wt in zip(cols, (name, pred, runs, mode), (color, INK, INK, INK), (650, 400, 400, 400)):
                    body.append(t(c, y, v, s, col, weight=wt))
                y += s * 1.5
        else:
            for name, color, pred, runs, mode in fams:
                body.append(t(pad, y, name, s, color, weight=650))
                y += s * 1.3
                for lab, v in (("predicts", pred), ("runs", runs), ("mode", mode)):
                    body.append(t(pad, y, lab, sm, SUB))
                    m, y = para(pad + 100, y, v, size.w - 2 * pad - 100, sm, INK)
                    body.append(m)
                y += s * 0.4
        end = y
        desc = ("A schematic of the loop a policy runs on the arm: look at the camera images, the joint angles and the "
                "command; predict a chunk of joint targets; run its first actions without a new look; then look again. In "
                "sync mode the arm waits while the next chunk is predicted, with RTC it does not. Below, the numbers of "
                "each family: π0.5 predicts 50 and runs 15, in sync mode or with RTC; Isaac 0.5 predicts 60 and runs 30, "
                "sync only; FLUX 3 Action predicts 42 and runs 32, then freezes about 1.3 s, sync only.")
        return core.svg(sid, size, end + pad * 0.2, "The loop a policy runs on the arm", desc, body, arrow_marker(mid, INK))

    caption = ("The loop every model here runs on the arm, a schematic: it looks, predicts a chunk of joint targets, runs "
               "the start of the chunk and looks again. The table gives each family's numbers as the evaluation and "
               "models records state them. How the chunks of each family line up in time, and what real-time chunking "
               "changes, is <a href=\"related-policies.html#fig-chunks\">Figure 8 of Policies that read commands</a>.")
    return Drawn(core.static_body(Panel("all", "The loop on the arm", draw(WIDE), draw(PHONE))), caption,
                 "The loop a policy runs on the arm")


# ── 4. Pre-trained, then fine-tuned ────────────────────────────────────────────────────────
@figure(4, PAGE, "two-stages", [REC, MODELS, DEMOS])
def two_stages(data: core.Data) -> Drawn:
    q = lambda path, phrase: say(data, path, phrase)
    lanes = [
        ("π0.5", BLUE, "lerobot/pi05_base",
         "π0.5, " + q(REC, "co-trained on data from several robots, high-level subtask prediction and web data")
         + "; " + q(REC, "the card supports only the flow-matching action head"),
         "the 100 (Spicy Chicken, Mango Rice) or the 220 (Plain Bagel); Mango Pudding and Mango Lassi go on from "
         "Mango Rice at 12,000 steps",
         "every weight: " + q(MODELS, "a full fine-tune")),
        ("Isaac 0.5", VIOLET, "PerceptronAI/Isaac-0.5-SO100_101",
         q(REC, "Isaac 0.5 fine-tuned on the MolmoAct2 SO-100 and SO-101 demonstrations") + ", 38,059 episodes "
         + q(REC, "from 1,222 public LeRobot datasets contributed by 377 users"),
         "212 of the 220, 8 set aside for the offline check: Isaac 0.5 Expert on two cameras, Isaac Apple on five",
         "only the action expert: " + q(MODELS, "0.58 billion of the 36 billion parameters") + "; the backbone stays frozen"),
        ("FLUX 3 Action", ORANGE, "black-forest-labs/flux-3-action-so101",
         q(REC, "\"an open-weight 7B world-action-model derived from our multimodal FLUX 3 backbone\", pretrained mostly "
                "on video").replace("\", pretrained", "\" in its makers' words, pretrained"),
         "the 100 on two cameras (Crispy Falafel); 25 demonstrations of one task (Sweet Corn)",
         "LoRA adapters: " + q(REC, "about 137 million parameters train while the 7-billion-parameter base stays frozen")),
    ]
    q(REC, "the MolmoAct2-SO100/101 Dataset is curated \"from 1,222 public LeRobot datasets contributed by 377 users\", 38,059 episodes")
    q(MODELS, "| Plain Bagel | \"A\", \"A at 16000\" | pi05-a16k | π0.5 | lerobot/pi05_base | vial-sort-slots-220 |")
    q(MODELS, "| Mango Pudding | \"B\", \"B at 16000\" | pi05-b16k | π0.5 | Mango Rice at 12,000 steps | vial-sort-slots-220 |")
    q(MODELS, "| Mango Lassi | \"B at 4000\", checkpoint 004000 | pi05-b4k | π0.5 | Mango Rice at 12,000 steps | vial-sort-slots-220 |")
    q(MODELS, "| Spicy Chicken | none in this repository | pi05-allcams | π0.5 | lerobot/pi05_base | vial-sort-slots-100, as recorded |")
    q(MODELS, "| Mango Rice | \"base12k\" | pi05-canon | π0.5 | lerobot/pi05_base | vial-sort-slots-100, cleaned copy |")
    q(DEMOS, "Isaac 0.5 Expert (on 212 of the 220)")
    q(MODELS, "The five-camera copy holds the same 212 demonstrations as the two-camera one")
    q(MODELS, "only the 0.58B action expert trains, backbone frozen")
    q(MODELS, "Trained on: vial-sort-slots-100 (58,650 frames), as a copy with only the top_down camera (as scene) and the wrist camera.")
    q(MODELS, "one task, \"Move the vial from position 3 of the rack to the bin.\", the first 25 demonstrations")
    fid = "fig-two-stages"
    heads = ["Learned before, by its makers", "Fine-tuned here on", "What trains here"]

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad, sm = size.label, size.pad, small(size)
        sid = f"{fid}-{size.variant}"
        mid = f"{sid}-arrow"
        body = [core.schematic(size)]
        y = pad + s * 2.4
        if wide:
            cols = [(pad, 440), (pad + 500, 330), (pad + 870, size.w - 2 * pad - 870)]
            for (cx, _w), hd in zip(cols, heads):
                body.append(t(cx, y, hd, sm, SUB, weight=600))
            y += s * 0.9
        for name, color, ckpt, before, here, trains in lanes:
            if wide:
                body.append(t(pad, y + s, name, s, color, weight=650))
                y += s * 1.5
                texts = [(ckpt, before), ("", here), ("", trains)]
                hs = []
                for (cx, cw), (title, text) in zip(cols, texts):
                    n = len(rw.lines_of(text, cw - 28, sm)) + (1 if title else 0)
                    hs.append(s * 0.9 + n * sm * 1.32 + s * 0.2)
                h = max(hs)
                for i, ((cx, cw), (title, text)) in enumerate(zip(cols, texts)):
                    if i == 0:
                        body.append(rect(cx, y, cw, h, core.BG, LINE, 1.5, rx=10))
                    elif i == 1:
                        body.append(rect(cx, y, cw, h, core.BG, color, 2, rx=10))
                    else:
                        body.append(rect(cx, y, cw, h, color, color, 2, rx=10, extra=' fill-opacity="0.16"'))
                    yy = y + s * 0.4 + sm * 1.05
                    if title:
                        body.append(t(cx + 14, yy, title, sm, INK, weight=600, mono=True))
                        yy += sm * 1.32
                    m, _ = para(cx + 14, yy, text, cw - 28, sm, INK if i else SUB)
                    body.append(m)
                body.append(arrow(cols[0][0] + cols[0][1] + 6, y + h / 2, cols[1][0] - 8, y + h / 2, mid, color))
                y += h + s * 1.3
            else:
                cw = size.w - 2 * pad
                body.append(t(pad, y + s * 0.2, name, s, color, weight=650))
                y += s * 0.9
                for i, (title, text) in enumerate(((ckpt, before), ("", here), ("", trains))):
                    body.append(t(pad, y + sm, heads[i], sm, SUB))
                    y += sm * 1.4
                    lines = rw.lines_of(title, cw - 28, sm) if title else []
                    n = len(rw.lines_of(text, cw - 28, sm)) + len(lines)
                    h = s * 0.9 + n * sm * 1.32 + s * 0.2
                    if i == 0:
                        body.append(rect(pad, y, cw, h, core.BG, LINE, 1.5, rx=10))
                    elif i == 1:
                        body.append(rect(pad, y, cw, h, core.BG, color, 2, rx=10))
                    else:
                        body.append(rect(pad, y, cw, h, color, color, 2, rx=10, extra=' fill-opacity="0.16"'))
                    yy = y + s * 0.4 + sm * 1.05
                    for ln in lines:
                        body.append(t(pad + 14, yy, ln, sm, INK, weight=600, mono=True))
                        yy += sm * 1.32
                    m, _ = para(pad + 14, yy, text, cw - 28, sm, INK if i else SUB)
                    body.append(m)
                    y += h + s * 0.5
                y += s * 0.8
        end = y
        desc = ("A schematic in three lanes, one per family. π0.5: lerobot/pi05_base, co-trained by its makers on data "
                "from several robots, subtask prediction and web data; fine-tuned here on the 100 or the 220 "
                "demonstrations, every weight trained. Isaac 0.5: a checkpoint already fine-tuned on MolmoAct2's SO-100 "
                "and SO-101 demonstrations; fine-tuned here on 212 of the 220, only the 0.58-billion-parameter action "
                "expert trained. FLUX 3 Action: a 7-billion-parameter world-action model pretrained mostly on video; "
                "fine-tuned here with LoRA adapters, about 137 million parameters, on the 100 or on 25 demonstrations of "
                "one task.")
        return core.svg(sid, size, end + pad * 0.2, "What each model learned before and what it learned here", desc, body,
                        arrow_marker(mid))

    caption = ("What each family learned before the project, from its makers, and what it learned here, a schematic in "
               "the records' words: the starting checkpoint and what it was trained on (grey box), the demonstrations it "
               "was fine-tuned on here (outlined) and the part that trains (filled). How large a share of each model "
               "trains is <a href=\"models.html#fig-what-trains\">Figure 2 of Models</a>; where each checkpoint comes "
               "from is <a href=\"related-policies.html#fig-lineage\">Figure 1 of Policies that read commands</a>.")
    return Drawn(core.static_body(Panel("all", "Pre-trained, then fine-tuned", draw(WIDE), draw(PHONE))), caption,
                 "What each model learned before and what it learned here")


# ── 5. Loss is not the arm test ────────────────────────────────────────────────────────────
def run_points(data: core.Data, name: str) -> list[dict]:
    runs = {r["name"]: r for r in data.json("training.json")["runs"]}
    return runs[name]["points"]


def log_plot(size: Size, x0: float, y0: float, w: float, h: float, curves: list[tuple[list[dict], str, str]],
             xmax: int, xticks: list[int], lo: float, hi: float, ticks: list[float]) -> tuple[str, callable, callable]:
    s, sm = size.label, small(size)
    ly = lambda v: y0 + h - (math.log10(v) - math.log10(lo)) / (math.log10(hi) - math.log10(lo)) * h
    lx = lambda st: x0 + st / xmax * w
    out = [t(x0 - 6, y0 - s * 0.8, "training loss, logarithmic", sm, SUB)]
    for v in ticks:
        out.append(line(x0, ly(v), x0 + w, ly(v), LINE, 1))
        out.append(t(x0 - 8, ly(v) + sm * 0.35, core.num(v), sm, SUB, "end", mono=True))
    for st in xticks:
        out.append(line(lx(st), y0 + h, lx(st), y0 + h + 5, LINE, 1.5))
        out.append(t(lx(st), y0 + h + sm * 1.5, core.kstep(st) if st else "0", sm, SUB, "middle", mono=True))
    out.append(t(x0 + w, y0 + h + sm * 2.9, "training steps", sm, SUB, "end"))
    for pts, color, name in curves:
        d = "M" + "L".join(f"{lx(p['step']):.1f} {ly(p['loss']):.1f}" for p in pts)
        out.append(f'<path d="{d}" stroke="{color}" stroke-width="2.2" fill="none" stroke-linejoin="round">'
                   f'<title>{esc(name)}: loss every 100 steps</title></path>')
    return "".join(out), lx, ly


@figure(5, PAGE, "loss-and-arm", ["training.json", "gate.json", TRAINING, MODELS, RESULTS])
def loss_and_arm(data: core.Data) -> Drawn:
    q = lambda path, phrase: say(data, path, phrase)
    pb, mp, mr = run_points(data, "Plain Bagel"), run_points(data, "Mango Pudding"), run_points(data, "Mango Rice")
    q(TRAINING, "Plain Bagel 0.099 → 0.009, Mango Pudding 0.085 → 0.009")
    q(TRAINING, "Mango Rice 0.105 → 0.007")
    assert (pb[0]["loss"], pb[-1]["loss"], mp[0]["loss"], mp[-1]["loss"]) == (0.099, 0.009, 0.085, 0.009)
    assert (mr[0]["loss"], mr[-1]["loss"]) == (0.105, 0.007)
    q(RESULTS, "each run has 33 rollouts on them: Plain Bagel 21 in the asked slot, 9 picked up but not in it, 3 never "
               "picked it up; Mango Pudding 11, 13 and 9")
    arm = [("Plain Bagel", BLUE, {"released": 21, "carried": 9, "no_grasp": 3}),
           ("Mango Pudding", PUDDING, {"released": 11, "carried": 13, "no_grasp": 9})]
    assert all(sum(st.values()) == 33 for _n, _c, st in arm)
    gate = data.json("gate.json")
    assert gate["run"] == "pi05-canon"
    cks = gate["checkpoints"]
    assert [c["step"] for c in cks] == list(range(1000, 12001, 1000))
    assert all(c["dest_frames"] == 0 and c["dest_of"] == 7 for c in cks)
    q(TRAINING, "it reads the destination on 0 of 7 frames at every checkpoint")
    rice_facts = [
        ("Loss", "from 0.105 at step 100 to 0.007 at 12,000"),
        ("Destination", q(TRAINING, "it reads the destination on 0 of 7 frames at every checkpoint")),
        ("Why", q(MODELS, "the 100 demonstrations were recorded one destination per sitting, so the destination is read "
                          "off the picture")),
        ("On the arm", "in sync mode at 12,000 and 10,000 steps: " + q(MODELS, "2 of 8 rollouts in the asked slot, both slot 3")),
    ]
    q(MODELS, "then in sync mode at 12,000 and 10,000 steps: 2 of 8 rollouts in the asked slot")
    lo, hi, ticks = nice_log_domain([p["loss"] for p in pb + mp + mr])
    fid = "fig-loss-and-arm"

    def draw(size: Size, case: str) -> str:
        wide = size.variant == "wide"
        s, pad, sm = size.label, size.pad, small(size)
        sid = f"{fid}-{case}-{size.variant}"
        body = []
        x0 = pad + (70 if wide else 64)
        pw = (600 if wide else size.w - pad) - x0
        ph = 280 if wide else 230
        y0 = pad + s * 2.2
        if case == "same":
            curves = [(pb, BLUE, "Plain Bagel"), (mp, PUDDING, "Mango Pudding")]
            plot, lx, ly = log_plot(size, x0, y0, pw, ph, curves, 16000, [0, 4000, 8000, 12000, 16000], lo, hi, ticks)
            body.append(plot)
            yl = y0 + s * 0.4
            for name, color, _ in (("Plain Bagel, from the base model", BLUE, 0), ("Mango Pudding, from Mango Rice", PUDDING, 0)):
                body.append(rect(x0 + pw - (300 if wide else 280), yl - sm * 0.55, 22, 4, color))
                body.append(t(x0 + pw - (270 if wide else 250), yl, name, sm, INK))
                yl += sm * 1.4
            ye = ly(0.009)
            body.append(f'<circle cx="{lx(16000):.1f}" cy="{ye:.1f}" r="5" fill="{INK}"/>')
            body.append(t(lx(16000) - 10, ye + s * 1.6, "both end at 0.009", sm, INK, "end", weight=600))
            # The arm: the same 31 moves.
            if wide:
                ax, ay, aw = 660, y0 - s * 0.8, size.w - pad - 660
            else:
                ax, ay, aw = pad, y0 + ph + s * 3.8, size.w - 2 * pad
            body.append(t(ax, ay, "On the arm, the same 31 moves", s, INK, weight=650))
            ay += sm * 1.5
            body.append(t(ax, ay, "33 rollouts each, failed first tries counted", sm, SUB))
            ay += s * 1.4
            q_ = 21 if wide else 15
            for name, color, st in arm:
                body.append(t(ax, ay, name, s, color, weight=650))
                ay += s * 0.6
                marks, hh = squares(ax, ay, ax + aw, st, color, q_, 4, f"{name}: ")
                body.append(marks)
                ay += hh + sm * 1.6
                body.append(t(ax, ay, f"{st['released']} in the asked slot · {st['carried']} picked up, not in it · "
                                      f"{st['no_grasp']} never picked up" if wide else
                              f"{st['released']} in the slot · {st['carried']} not in it · {st['no_grasp']} never picked up",
                              sm, INK))
                ay += s * 1.6
            leg = Legend([(lambda x, b, s_, k=k: stage_mark(k, x + s_ * 0.2, b - s_ * 0.82, s_ * 0.9, s_ * 0.9, SUB), lab)
                          for k, lab in (("released", "in the asked slot"), ("carried", "picked up, not in it"),
                                         ("no_grasp", "never picked up"))])
            m, ay = leg.draw(size, ay - s * 0.6, ax)
            body.append(m)
            end = max(ay, y0 + ph + s * 3.2)
            title = "Two runs end at the same loss and do very differently on the arm"
            desc = ("Left: the training loss of Plain Bagel (blue) and Mango Pudding (darker blue) every 100 steps on a "
                    "logarithmic axis, from 0.099 and 0.085 to 0.009 each at 16,000 steps. Right: their rollouts on the "
                    "same 31 moves, 33 each: Plain Bagel 21 in the asked slot, 9 picked up but not in it, 3 never picked "
                    "up; Mango Pudding 11, 13 and 9.")
        else:
            curves = [(mr, BLUE, "Mango Rice")]
            plot, lx, ly = log_plot(size, x0, y0, pw, ph, curves, 12000, [0, 4000, 8000, 12000], lo, hi, ticks)
            body.append(plot)
            by_step = {p["step"]: p["loss"] for p in mr}
            for c in cks:
                body.append(f'<circle cx="{lx(c["step"]):.1f}" cy="{ly(by_step[c["step"]]):.1f}" r="4.5" fill="{INK}">'
                            f'<title>checkpoint {core.kstep(c["step"])}</title></circle>')
            body.append(t(x0 + pw, y0 + s * 0.4, "Mango Rice; a dot at each saved checkpoint" if wide else
                          "a dot: a saved checkpoint", sm, INK, "end"))
            # Under the plot, on the same steps: the destination check of the offline gate.
            ys = y0 + ph + s * (3.6 if wide else 4.6)
            lab = "Reads the destination, offline gate: frames of 7"
            m, ys = para(pad, ys, lab, size.w - 2 * pad if not wide else pw + x0 - pad, sm, INK, 600)
            body.append(m)
            ys -= sm * 0.6
            cell = pw / 12.5
            for c in cks:
                cx = lx(c["step"])
                body.append(rect(cx - cell * 0.42, ys, cell * 0.84, s * 1.5, "none", SUB, 1.4, rx=4))
                body.append(t(cx, ys + s * 1.07, f"{c['dest_frames']}" if not wide else f"{c['dest_frames']}/7", sm, INK,
                              "middle", mono=True))
            ys += s * 1.5 + s * 0.6
            if wide:
                fx, fy, fw = 660, y0 - s * 0.8, size.w - pad - 660
            else:
                fx, fy, fw = pad, ys + s * 1.2, size.w - 2 * pad
            body.append(t(fx, fy, "Mango Rice, trained on the 100", s, BLUE, weight=650))
            fy += s * 1.5
            for label, value in rice_facts:
                body.append(t(fx, fy, label, sm, SUB))
                m, fy = para(fx, fy + sm * 1.35, value, fw, sm, INK)
                body.append(m)
                fy += sm * 0.4
            end = max(ys, fy)
            title = "The loss falls from 0.105 to 0.007 while the destination is never read"
            desc = ("Mango Rice's training loss every 100 steps on a logarithmic axis, from 0.105 to 0.007 at 12,000 "
                    "steps, with a dot at each of the 12 saved checkpoints; under it, on the same steps, the destination "
                    "check of the offline gate: 0 of 7 frames at every checkpoint. Beside it, the record's words: the "
                    "destination is read off the picture, and on the arm 2 of 8 rollouts ended in the asked slot.")
        return core.svg(sid, size, end + pad * 0.2, title, desc, body)

    rows = [Row("case", "Case", [Option("same", "Same loss, different arm"), Option("gate", "Loss falls, destination unread")])]
    panels = [Panel("same", "Two runs with the same loss", draw(WIDE, "same"), draw(PHONE, "same")),
              Panel("gate", "Mango Rice's loss and its destination check", draw(WIDE, "gate"), draw(PHONE, "gate"))]
    body = core.explorer_body(fid, rows, panels, {"case": "same"}, "{case}")
    caption = ("Two cases where the training loss says nothing about the arm. <i>Same loss, different arm</i>: Plain Bagel "
               "(blue) and Mango Pudding (darker blue) end at the same loss, and on the same 31 moves one ends 21 rollouts "
               "in the asked slot, the other 11; one square per rollout, solid in the asked slot, tinted picked up but "
               "not in it, outlined never picked up. <i>Loss falls, destination unread</i>: Mango Rice's loss falls "
               "from 0.105 to 0.007 while its offline gate never once finds its reach following the destination. The loss curves "
               "are the means of every 100 steps, on a logarithmic axis.")
    return Drawn(body, caption, "Training loss against the arm")


# ── 6. Trained and held-out slots ──────────────────────────────────────────────────────────
@figure(6, PAGE, "held-out-slots", [MODELS, RESULTS, EVALUATION, DEMOS])
def held_out_slots(data: core.Data) -> Drawn:
    q = lambda path, phrase: say(data, path, phrase)
    q(DEMOS, "slots 2 and 5 of either rack are never a source, and slots 2, 4 and 5 of either rack are never a destination")
    q(MODELS, "Isaac 0.5 Expert: slot 1, 4 of 4; slot 2, 9 of 10; slot 3, 3 of 4; slot 4, 0 of 10; slot 5, 0 of 10; "
              "slot 6, 4 of 4. Isaac Apple: 3 of 4, 9 of 10, 1 of 4, 0 of 10, 0 of 10, 4 of 4.")
    q(MODELS, "slot 3 fifteen times; slot 4 five times: three times in place of the asked slot 5, once dropped behind the "
              "asked R4, once the wrong vial, put in R4")
    q(MODELS, "slot 3 twelve times, slot 2 four times, slot 4 twice in place of the asked 5, and twice never picked up")
    q(MODELS, "to slots 1, 3 and 6: 11 of 12")
    q(MODELS, "to slots 1, 3 and 6: 8 of 12")
    q(RESULTS, "L2 1/3, L4 1/3, L5 3/5, R2 0/3, R4 1/5, R5 0/3; 1.47 ÷ 6")
    q(RESULTS, "L1 7/9, L3 6/7, L6 5/7, R1 5/8, R3 3/8, R6 7/10; 4.05 ÷ 6")
    q(RESULTS, "24% over the held-out slots")
    q(RESULTS, "67% over the trained ones")
    q(RESULTS, "asked R2, it went to R1 three times; asked R4, to R3 four times of five")
    q(RESULTS, "61%, with 92% on the trained slots and 30% on the held-out ones")
    q(EVALUATION, "400 ÷ 6 = 66.7%")
    q(EVALUATION, "180 ÷ 6 = 30%")
    trained = {1, 3, 6}
    # An arc: (rack side, asked slot or "45" for "4 or 5", where the vial ended, its label, height share, below the discs)
    runs = {
        "expert": dict(label="Isaac 0.5 Expert", color=VIOLET,
                       racks=[("", "slot number, both racks together",
                               {1: (4, 4), 2: (9, 10), 3: (3, 4), 4: (0, 10), 5: (0, 10), 6: (4, 4)})],
                       arcs=[("", "45", 3, "15 times", 0.75, False), ("", 5, 4, "3 times", 0, True)],
                       note="Asked for slot 4, once the vial was dropped behind it and once the wrong vial put in it.",
                       means=("92%", "30%")),
        "apple": dict(label="Isaac Apple", color=VIOLET,
                      racks=[("", "slot number, both racks together",
                              {1: (3, 4), 2: (9, 10), 3: (1, 4), 4: (0, 10), 5: (0, 10), 6: (4, 4)})],
                      arcs=[("", "45", 3, "12 times", 0.55, False), ("", "45", 2, "4 times", 1.0, False),
                            ("", 5, 4, "twice", 0, True)],
                      note="Asked for slot 4 or 5, twice the vial was never picked up.",
                      means=("66.7%", "30%")),
        "bagel": dict(label="Plain Bagel", color=BLUE,
                      racks=[("L", "left rack", {1: (7, 9), 2: (1, 3), 3: (6, 7), 4: (1, 3), 5: (3, 5), 6: (5, 7)}),
                             ("R", "right rack", {1: (5, 8), 2: (0, 3), 3: (3, 8), 4: (1, 5), 5: (0, 3), 6: (7, 10)})],
                      arcs=[("R", 2, 1, "3 times", 0, False), ("R", 4, 3, "4 times", 0, False)],
                      note="The arrows are the results record's reading of 28 November; the shares its reading of the "
                           "data of 7 December, failed first tries counted.",
                      means=("67%", "24%")),
    }
    for key in ("expert", "apple"):
        sl = runs[key]["racks"][0][2]
        assert sum(sl[i][0] for i in (1, 3, 6)) == (11 if key == "expert" else 8)
        assert sum(sl[i][1] for i in (1, 3, 6)) == 12
        assert sum(sl[i][0] for i in (4, 5)) == 0 and sum(sl[i][1] for i in (4, 5)) == 20
    fid = "fig-held-out-slots"

    def draw(size: Size, key: str) -> str:
        r = runs[key]
        wide = size.variant == "wide"
        s, pad, sm = size.label, size.pad, small(size)
        sid = f"{fid}-{key}-{size.variant}"
        mid = f"{sid}-arrow"
        pid = f"{sid}-hatch"
        color = r["color"]
        body = [t(pad, pad + s, r["label"], s, color, weight=650)]
        leg = Legend([(lambda x, b, s_: rect(x + s_ * 0.1, b - s_ * 0.85, s_ * 1.0, s_ * 1.0, color, rx=s_ * 0.5),
                       "a destination in the demonstrations", "a demonstrated destination"),
                      (lambda x, b, s_: rect(x + s_ * 0.1, b - s_ * 0.85, s_ * 1.0, s_ * 1.0, f"url(#{pid})", color, 1.4,
                                             rx=s_ * 0.5, extra=' stroke-dasharray="4 3"'),
                       "never a destination: held out", "held out")])
        m, y = leg.draw(size, pad + s * 1.5)
        body.append(m)
        y += s * 0.4
        racks = r["racks"]
        single = len(racks) == 1
        stacked = not wide and not single
        if wide and not single:
            spans = [(pad + 20, size.w / 2 - 30), (size.w / 2 + 30, size.w - pad - 20)]
        else:
            spans = [(pad + 10, size.w - pad - 10)] * len(racks)
        rr = (34 if single else 24) if wide else 21
        up = s * 8.0 if single else s * 4.6          # room above the discs for the arrows
        y_rack, y_end = y, y
        for i, (side, name, shares) in enumerate(racks):
            if stacked and i:
                y_rack = y_end + s * 0.6
            x_a, x_b = spans[i]
            dx = (x_b - x_a) / 6
            cy = y_rack + up + rr
            body.append(t(x_a, y_rack + s * 0.9, name, sm, SUB))
            centers = {}
            for n in range(1, 7):
                cx = x_a + dx * (n - 0.5)
                centers[n] = cx
                if n in trained:
                    body.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rr}" fill="{color}"/>')
                else:
                    body.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rr}" fill="url(#{pid})" stroke="{color}" '
                                f'stroke-width="1.8" stroke-dasharray="5 4"/>')
                body.append(t(cx, cy + s * 0.36, f"{side}{n}", s, core.BG if n in trained else INK, "middle", 700))
                k_, n_ = shares[n]
                lab = f"{k_} of {n_}" if wide else f"{k_}/{n_}"
                where = f"{side}{n}" if side else f"slot {n}"
                body.append(f'<g><title>{esc(where)}: {k_} of {n_} in the asked slot</title>'
                            f'{t(cx, cy + rr + s * 1.3, lab, sm, INK, "middle", mono=True)}</g>')
            y_end = cy + rr + s * 2.9
            top_edge = cy - rr - 6
            bracket = False
            for a_side, src, dst, label, share, low in r["arcs"]:
                if a_side != side:
                    continue
                ex = centers[dst]
                if low:      # under the discs and their counts, from the asked slot to where the vial went
                    ys = cy + rr + s * 1.9
                    sx = centers[src] - 6
                    depth = s * 2.0
                    d = f"M{sx:.1f} {ys:.1f}C{sx:.1f} {ys + depth:.1f} {ex + 6:.1f} {ys + depth:.1f} {ex + 6:.1f} {ys:.1f}"
                    body.append(f'<path d="{d}" stroke="{INK}" stroke-width="2" fill="none" marker-end="url(#{mid})"/>')
                    body.append(t((sx + ex) / 2, ys + depth * 0.75 + s * 1.2, label, sm, INK, "middle", 600))
                    y_end = max(y_end, ys + depth * 0.75 + s * 2.6)
                    continue
                if src == "45":
                    x4, x5 = centers[4], centers[5]
                    yb = cy - rr - s * 1.5
                    if not bracket:
                        body.append(f'<path d="M{x4:.1f} {top_edge:.1f}V{yb:.1f}H{x5:.1f}V{top_edge:.1f}" stroke="{INK}" '
                                    f'stroke-width="1.6" fill="none"/>')
                        body.append(t((x4 + x5) / 2 + 10, yb - s * 0.45, "asked 4 or 5", sm, INK))
                        bracket = True
                    sx, sy = (x4 + x5) / 2, yb
                    room = sy - (y_rack + s * 2.6)
                    hgt = room / 0.75 * share
                else:
                    sx, sy = centers[src] + 4, top_edge
                    hgt = s * 2.4
                apex = sy - hgt
                d = f"M{sx:.1f} {sy:.1f}C{sx:.1f} {apex:.1f} {ex:.1f} {apex:.1f} {ex:.1f} {top_edge:.1f}"
                body.append(f'<path d="{d}" stroke="{INK}" stroke-width="2" fill="none" marker-end="url(#{mid})"/>')
                body.append(t((sx + ex) / 2, sy - 0.75 * hgt - s * 0.4, label, sm, INK, "middle", 600))
        y = y_end + s * 0.2
        m, y = para(pad, y, r["note"], size.w - 2 * pad, sm, SUB)
        body.append(m)
        y += s * 0.3
        tr, ho = r["means"]
        body.append(t(pad, y, "Mean share in the asked slot:", sm, SUB))
        if wide:
            body.append(t(pad + 300, y, f"trained slots {tr}", s, INK, weight=650))
            body.append(t(pad + 560, y, f"held-out slots {ho}", s, INK, weight=650))
        else:
            y += s * 1.4
            body.append(t(pad, y, f"trained {tr} · held out {ho}", s, INK, weight=650))
        y += s * 0.6
        desc = (f"{r['label']}: discs for the rack slots, solid where the demonstrations end, hatched where none does "
                f"(slots 2, 4 and 5); under each, the rollouts in the asked slot of those asked for it; arrows from an asked "
                f"held-out slot to where the vial went instead, with their counts. Mean share over the trained slots "
                f"{tr}, over the held-out slots {ho}.")
        return core.svg(sid, size, y + pad * 0.6, f"{r['label']}: where the vial went when asked for each slot", desc, body,
                        arrow_marker(mid, INK) + core.hatch(pid, color))

    rows = [Row("run", "Run", [Option(k, r["label"], color=r["color"]) for k, r in runs.items()])]
    panels = [Panel(k, f"{r['label']} by the slot asked for", draw(WIDE, k), draw(PHONE, k)) for k, r in runs.items()]
    body = core.explorer_body(fid, rows, panels, {"run": "expert"}, "{run}")
    caption = ("Three runs scored from the operator's notes, by the slot the command asked for: solid discs are "
               "destinations the demonstrations show, hatched discs with a dashed edge the held-out slots 2, 4 and 5, "
               "which no demonstration ends at. Under each disc, the rollouts that ended in the asked slot of all those asked for it; the arrows show where the vial went instead, as the "
               "models and results records count it. The two Isaac runs are counted by slot number, both racks "
               "together, as their record gives them; Plain Bagel rack by rack. Pick a run.")
    return Drawn(body, caption, "Where the vial went, by the slot asked for")


# ── The page's sentences that carry a number from a record ─────────────────────────────────
@claim(PAGE_MD, "Plain Bagel and Mango Pudding both ended near {} although they started from different weights", [TRAINING])
def _same_loss(data):
    say(data, TRAINING, "Plain Bagel and Mango Pudding both ended near 0.009 although they started from different weights")
    return ("0.009",)


@claim(PAGE_MD, "Plain Bagel {} on the trained slots and {} on the held-out ones", [RESULTS])
def _bagel_split(data):
    say(data, RESULTS, "24% over the held-out slots")
    say(data, RESULTS, "67% over the trained ones")
    return ("67%", "24%")
