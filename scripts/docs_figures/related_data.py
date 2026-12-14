"""Figures of the Related work page "More training data from few demonstrations"
(docs/topics/related/related-data/index.md).

Every word and number comes from the related-work record (`related.quote`, `related.table`).
The page's original figure from a CC BY 4.0 paper is an image the page shows itself, number 4.
"""
from __future__ import annotations

import core
import related as rw
from core import DIM, INK, LINE, SUB, WIDE, Drawn, Option, Panel, Row, Size, Takeaway, figure, line, rect, t
from mt_parts import ACCENT, PHONE, picked_ring
from related import REC, Chart, Kind, Pick, Scale, quote, table

PAGE = "related/related-data"
GREY = core.P.sub
pct = lambda v: f"{v:g}"


def head(key: str) -> str:
    return rw.BY_KEY[key].head


def roboengine_chart(data) -> Chart:
    rows = table(data, head("roboengine"))
    cols = rows[0][1:]
    assert cols[-1] == "Average"
    methods = [r[0] for r in rows[1:]]

    def val(pv, cat, k):
        metric, col = pv
        score, rate = [x.strip() for x in rw.lookup(rows, cat, col).split("/")]
        return (float(score), score, None) if metric == "score" else (float(rate.rstrip("%")), rate, None)
    return Chart("roboengine-scenes", "roboengine", "Table II", [(m, m) for m in methods], [Kind("v", "value")], val,
                 lambda pv: Scale(1, [0, 0.25, 0.5, 0.75, 1], "Behaviour score, six new scenes", lambda v: f"{v:g}")
                 if pv[0] == "score" else Scale(100, [0, 25, 50, 75, 100], "Success rate (%), six new scenes", pct),
                 picks=[Pick("metric", "Measure", [("sr", "Success rate"), ("score", "Behaviour score")], "sr"),
                        Pick("column", "Task", [(c, c) for c in cols], "Average")],
                 strong=("No aug", "RoboEngine"), label_w=170,
                 notes=[quote(data, "\"our project focuses on solving visual generalization, not spatial generalization\" "
                                    "(Section IV-C)")[0].upper() + quote(data, "\"our project focuses on solving visual "
                                                                                "generalization, not spatial generalization\" "
                                                                                "(Section IV-C)")[1:] + "."],
                 what="Six augmentation methods on real robots in six new scenes, RoboEngine's Table II")


def augmentron_chart(data) -> Chart:
    rows = table(data, head("augmentron"))
    h = rows[0]
    assert h[:3] == ["Steps", "Recipe", "Effective volume"]
    cats = [(f"{r[0]}|{r[1]}", f"{r[0]} · {r[1]} · {r[2]}") for r in rows[1:]]
    by = {f"{r[0]}|{r[1]}": r for r in rows[1:]}
    conds = [("ID", "In distribution"), ("Distractors", "Distractors"), ("Workspace", "New workspace surface")]
    tasks = [("Pooled", "Pooled"), ("Cup", "Cup"), ("Towel", "Towel"), ("Vase", "Vase")]

    def val(pv, cat, k):
        c = by[cat][h.index(f"{pv[0]} {pv[1]}")]
        return float(c), c, None
    return Chart("augmentron-recipes", "augmentron", "Table 1", cats, [Kind("v", "Success rate")], val,
                 lambda pv: Scale(100, [0, 25, 50, 75, 100], "Success rate (%), π0.5 in LeRobot, 50 rollouts a task cell, "
                                                             "150 pooled", pct),
                 picks=[Pick("cond", "Condition", conds, "Distractors"), Pick("task", "Task", tasks, "Pooled")],
                 strong=("30k|Real", "30k|Aug. 50/50"), label_w=330,
                 notes=[quote(data, "Its one placement task, the cup on a saucer, did worse in-distribution with "
                                    "augmentation, 86 against 72, one task with 50 rollouts per cell") + "."],
                 what="Augmentron's recipes against real data and two baselines, its Table 1")


def dial_chart(data) -> Chart:
    rows = table(data, head("dial"))
    cols = rows[0][1:]
    return Chart("dial-rewording", "dial", "Table III", [(r[0], r[0]) for r in rows[1:]], [Kind("v", "Success")],
                 lambda pv, cat, k: (float(rw.lookup(rows, cat, pv[0]).rstrip("%")), rw.lookup(rows, cat, pv[0]), None),
                 lambda pv: Scale(100, [0, 25, 50, 75, 100], "Success on 60 novel instructions, 80 evaluations per policy (%)",
                                  pct),
                 picks=[Pick("tasks", "Instructions", [(c, c) for c in cols], "Spatial tasks")],
                 strong=("None", "DIAL (ours)"), label_w=300, canvas=800,
                 notes=["For this project: " + quote(data, rw.BY_KEY["dial"].relates)],
                 what="Success of a policy trained with each kind of instruction augmentation, DIAL's Table III")


def demogen_chart(data) -> Chart:
    rows = table(data, head("demogen"))
    tasks = rows[0][1:]
    return Chart("demogen-tasks", "demogen", "Table III", [(x, x) for x in tasks],
                 [Kind("Source", "Source", "outline", ACCENT, toggle=True), Kind("DemoGen", "DemoGen", "solid", ACCENT, toggle=True)],
                 lambda pv, cat, k: (float(rw.lookup(rows, k, cat)), rw.lookup(rows, k, cat), None),
                 lambda pv: Scale(100, [0, 25, 50, 75, 100], "Real-world success rate (%) at the evaluated configurations", pct),
                 strong=("Averaged",), label_w=200, canvas=800, cgap=0.55, bar=0.85,
                 notes=[quote(data, "the study uses point clouds and 3D Diffusion Policy, not camera images and a pretrained "
                                    "vision-language-action model")[0].upper()
                        + quote(data, "the study uses point clouds and 3D Diffusion Policy, not camera images and a pretrained "
                                      "vision-language-action model")[1:] + "."],
                 what="Policies trained on the source demonstrations and on DemoGen's, per real task")


CHARTS = {"roboengine": roboengine_chart, "augmentron": augmentron_chart, "dial": dial_chart, "demogen": demogen_chart}
CHAPTERS = [("New looks", ["rosie", "roboengine", "augmentron"]), ("New words", ["dial"]),
            ("New motions", ["mimicgen", "demogen"])]


@figure(1, PAGE, "data-works", [REC])
def works(data: core.Data) -> Drawn:
    charts = {k: f(data) for k, f in CHARTS.items()}
    body = rw.picker(data, "fig-data-works", "related-data", CHAPTERS, charts, "augmentron")
    caption = ("The six works of this page, grouped as the chapters below group them; a teal mark beside a name means the "
               "record copies numbers from it. Pick a work, or click or press Enter on its name, to see its card in the "
               "related-work record's words. The charts of the four with numbers, redrawn from the numbers the paper "
               "reports, stand in the chapters below.")
    return Drawn(body, caption, "The works of this page")


# ── 2. What each method changes, and what that does to the held-out slots ─────────────────
@figure(2, PAGE, "what-changes", [REC])
def what_changes(data: core.Data) -> Drawn:
    q = lambda s: quote(data, s)
    fid = "fig-what-changes"
    stays = q("the three appearance methods keep every recorded action, so after them the data still hold no "
              "demonstration that ends at slot 2, 4 or 5")
    moves = q("The two methods that make new motions would put demonstrations there, and a slot with demonstrations is "
              "no longer held out in the records' sense")
    # (key, name, which part changes, phrases)
    M = [("rosie", "ROSIE", "images", [("What it changes", q(rw.BY_KEY["rosie"].what)), ("Its own words", q(rw.BY_KEY["rosie"].claim))]),
         ("roboengine", "RoboEngine", "images", [("What it changes", q(rw.BY_KEY["roboengine"].what)),
                                                 ("Its own words", q(rw.BY_KEY["roboengine"].claim))]),
         ("augmentron", "Augmentron", "images", [("What it changes", q(rw.BY_KEY["augmentron"].what)),
                                                 ("What it keeps", q("while preserving its robot state, actions, language "
                                                                     "labels, and timing"))]),
         ("dial", "DIAL", "command", [("What it changes", q(rw.BY_KEY["dial"].what)),
                                      ("Its finding", q(rw.BY_KEY["dial"].claim))]),
         ("mimicgen", "MimicGen", "motion", [("What it changes", q("generates \"over 50K demonstrations across 18 tasks with "
                                                                   "diverse scene configurations, object instances, and robot "
                                                                   "arms from just ∼200 human demonstrations\"")),
                                             ("What it needs", q(rw.BY_KEY["mimicgen"].claim))]),
         ("demogen", "DemoGen", "motion", [("What it changes", q(rw.BY_KEY["demogen"].what)),
                                           ("Its finding", q(rw.BY_KEY["demogen"].claim))]),
         ("here", "This project's data", "here",
          [("Images", q("every π0.5 and Isaac run trains with colour jitter, sharpness and a small shift and rotation of "
                        "each image; FLUX has prompt dropout instead")),
           ("Start frames", q("the operator-free start, which replaces the first frames of each demonstration with views of "
                              "the arm with nobody near it")),
           ("Commands", q("the decision that the next demonstrations get a different wording of the command each"))])]
    q("The records hold no finding of this project about generative augmentation, video-model augmentation or synthetic "
      "demonstrations")
    default = "augmentron"
    parts = [("images", "Camera images"), ("command", "The command"), ("motion", "The actions")]

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        defs = rw.Defs(sid)
        body = [core.schematic(size)]
        w = size.w - 2 * pad
        y0 = pad + s * 2.2
        end = y0
        for key, name, changes, facts in M:
            out = [t(pad, y0, name, s * 1.05, INK, weight=650)]
            y = y0 + s * 1.0
            # One demonstration: its three parts, the changed ones filled.
            if wide:
                bw = (w - 2 * 16) / 3
                xs = [pad + i * (bw + 16) for i in range(3)]
                bh = s * 3.0
                for (pk, plabel), x in zip(parts, xs):
                    on = changes == pk or (changes == "motion" and pk == "images")
                    here = changes == "here" and pk in ("images", "command")
                    if on:
                        out.append(rect(x, y, bw, bh, ACCENT, ACCENT, 2, rx=8, extra=' fill-opacity="0.25"'))
                    elif here:
                        out.append(rect(x, y, bw, bh, core.BG, INK, 1.6, rx=8, extra=' stroke-dasharray="6 4"'))
                    else:
                        out.append(rect(x, y, bw, bh, core.BG, LINE, 1.2, rx=8))
                    state = "changed" if on else ("varied in the records" if here else "kept as recorded")
                    out.append(t(x + 14, y + s * 1.3, plabel, s, INK, weight=650))
                    out.append(t(x + 14, y + s * 2.5, state, s * 0.92, INK if (on or here) else SUB))
                y += bh + s * 1.0
            else:
                bh = s * 2.6
                for pk, plabel in parts:
                    on = changes == pk or (changes == "motion" and pk == "images")
                    here = changes == "here" and pk in ("images", "command")
                    if on:
                        out.append(rect(pad, y, w, bh, ACCENT, ACCENT, 2, rx=8, extra=' fill-opacity="0.25"'))
                    elif here:
                        out.append(rect(pad, y, w, bh, core.BG, INK, 1.6, rx=8, extra=' stroke-dasharray="6 4"'))
                    else:
                        out.append(rect(pad, y, w, bh, core.BG, LINE, 1.2, rx=8))
                    state = "changed" if on else ("varied in the records" if here else "kept as recorded")
                    out.append(t(pad + 14, y + s * 1.6, f"{plabel}: {state}", s, INK if (on or here) else SUB))
                    y += bh + s * 0.4
                y += s * 0.6
            # The rack: slots 1 to 6, trained solid, held-out hatched; new motions would reach the held-out ones.
            # On the wide drawing the rack and the verdict take the left half and the card stands beside them.
            col_w = 480 if wide else w
            top = y
            out.append(t(pad, y + s * 0.9, "One rack's slots after it", s * 0.92, SUB))
            y += s * 1.5
            sw = min(70, (col_w - 5 * 12) / 6)
            for i in range(6):
                x = pad + i * (sw + 12)
                n = i + 1
                trained = n in (1, 3, 6)
                if trained:
                    out.append(rect(x, y, sw, s * 2.2, SUB, rx=6))
                elif changes == "motion":
                    out.append(rect(x, y, sw, s * 2.2, ACCENT, ACCENT, 2, rx=6, extra=' fill-opacity="0.35"'))
                else:
                    out.append(rect(x, y, sw, s * 2.2, defs.hatch(SUB), SUB, 1.5, rx=6, extra=' stroke-dasharray="4 3"'))
                out.append(t(x + sw / 2, y + s * 3.3, str(n), s, INK, "middle", mono=True))
            if wide:
                legend = ("1, 3, 6 trained; 2, 4, 5 would get demonstrations" if changes == "motion"
                          else "1, 3, 6 trained; 2, 4, 5 still held out")
                m, y = rw.para(pad, y + s * 4.6, legend, col_w, s, INK)   # below the slot numbers, at s * 3.3
                out.append(m)
                y -= s * 0.5
            else:
                y += s * 5.0   # below the slot numbers, which sit at s * 3.3
                legend = ("2, 4, 5 would get demonstrations" if changes == "motion" else "2, 4, 5 still held out")
                out.append(t(pad, y - s * 0.4, legend, s, INK))
                y += s * 0.8
            verdict = moves if changes == "motion" else stays
            m, y = rw.para(pad, y + s * 0.3, verdict[0].upper() + verdict[1:] + ".", col_w, s, INK)
            out.append(m)
            if wide:
                cx = pad + col_w + 40
                m, yc = rw.fact_card(cx, top - s * 0.6, pad + w - cx, name, INK, facts, size, label_w=160)
                out.append(line(cx - 20, top, cx - 20, max(y, yc) - s * 0.6, LINE, 1) + m)
                y = max(y, yc)
            else:
                out.append(line(pad, y, pad + w, y, LINE, 1))
                m, y = rw.fact_card(pad, y + s * 0.4, w, name, INK, facts, size, label_w=200)
                out.append(m)
            body.append(core.layer("method", key, "".join(out), key == default))
            end = max(end, y)
        desc = ("A schematic of one demonstration, its camera images, command and actions, and one rack's six slots, for each "
                "method: ROSIE, RoboEngine and Augmentron change the images and keep the actions, DIAL changes the command, "
                "MimicGen and DemoGen make new motions; only the last two would put demonstrations at slots 2, 4 and 5, "
                "which would then no longer be held out. This project's own data vary the images and the wording.")
        return core.svg(sid, size, end + pad * 0.6, "What each method changes in a demonstration", desc, body, defs.svg())

    rows = [Row("method", "Method", [Option(k, n) for k, n, *_r in M])]
    cap = lambda x: x[0].upper() + x[1:] + "."
    takeaways = [Takeaway("New looks keep the held-out slots", cap(stays), {"method": "augmentron"}, []),
                 Takeaway("New motions end them", cap(moves), {"method": "demogen"}, [])]
    body = core.explorer_body(fid, rows, [Panel("all", "What each method changes", draw(WIDE), draw(PHONE))],
                              {"method": default}, "all", takeaways=takeaways)
    caption = ("What each method changes in a demonstration and what that does to the held-out slots, a schematic in the "
               "related-work record's words: the filled parts change, the rest is kept as recorded. Pick a method, or "
               "This project's data for what the records hold now. The verdict under each is the record's reading of the "
               "authors' own statements, not a measurement.")
    return Drawn(body, caption, "What each method changes in a demonstration")


@figure(3, PAGE, "roboengine-scenes", [REC])
def roboengine_fig(data):
    ch = roboengine_chart(data)
    caption = ("RoboEngine's Table II, redrawn from the numbers the paper reports, as the related-work record copies them: "
               "real robots trained on data from one scene and tested in six new scenes. Pick the measure and the task. "
               "Every augmentation beats none; RoboEngine's average success is 60.9% against 15.6%.")
    return rw.chart_figure(ch, caption)


@figure(5, PAGE, "augmentron-recipes", [REC])
def augmentron_fig(data):
    ch = augmentron_chart(data)
    rows = table(data, head("augmentron"))
    assert rows[1][rows[0].index("Distractors Pooled")] == "18.0" and rows[2][rows[0].index("Distractors Pooled")] == "45.3"
    ch.takeaways = [Takeaway("Same volume, more robust", "With distractors, pooled success 18.0 with real data, 45.3 with half "
                             "of it augmented, at 30k steps.", {"cond": "Distractors", "task": "Pooled"}, []),
                    Takeaway("The cup did worse", "In distribution the cup task fell from 86 to 72 with augmentation.",
                             {"cond": "ID", "task": "Cup"}, [])]
    caption = ("Augmentron's Table 1, redrawn from the numbers the paper reports, as the related-work record copies them: "
               "π0.5 fine-tuned in LeRobot on 1,793 demonstrations, 50 rollouts per task cell and 150 per pooled cell. "
               "Pick the condition and the task. Only the first two rows, real data against half augmented at 30k steps, "
               "match in data volume and schedule. The paper's own bar chart of these pooled cells is its Figure 4; it is "
               "not shown, because the HTML version draws it in place, with no image file to reuse.")
    return rw.chart_figure(ch, caption)


@figure(6, PAGE, "dial-rewording", [REC])
def dial_fig(data):
    ch = dial_chart(data)
    caption = ("DIAL's Table III, redrawn from the numbers the paper reports, as the related-work record copies them: "
               "success on 60 novel instructions, 80 evaluations per policy, on a mobile manipulator. Pick the kind of "
               "instruction. On spatial and rephrased instructions, rewordings made without looking at the scene did "
               "worse than none; DIAL's grounded relabelling did better.")
    return rw.chart_figure(ch, caption)


@figure(7, PAGE, "demogen-tasks", [REC])
def demogen_fig(data):
    ch = demogen_chart(data)
    caption = ("DemoGen's Table III, redrawn from the numbers the paper reports, as the related-work record copies them: "
               "real-world success at the evaluated configurations, 530 rollouts over 8 tasks, 5 per configuration. "
               "Source is the policy trained on the source demonstrations; turn either off. "
               "Generated demonstrations at new positions took the average from 11.0% to 74.6%.")
    return rw.chart_figure(ch, caption)
