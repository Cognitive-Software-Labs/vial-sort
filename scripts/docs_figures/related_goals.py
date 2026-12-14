"""Figures of the Related work page "Reaching goals the demonstrations never showed"
(docs/topics/related/related-goals/index.md).

Every word and number comes from the related-work record (`related.quote`, `related.table`);
Plain Bagel's shares and rollout counts come from the results record. The page's original
figures from CC BY 4.0 papers are images the page shows itself, numbers 10 and 11.
"""
from __future__ import annotations

import re

import core
import related as rw
from core import DIM, INK, LINE, SUB, WIDE, Drawn, Option, Panel, Row, Size, Takeaway, figure, line, rect, t
from mt_parts import ACCENT, PHONE, arrow, arrow_marker, picked_ring
from related import REC, RESULTS, Chart, Kind, Pick, Scale, quote, table

PAGE = "related/related-goals"
BLUE, VIOLET = core.family_color("pi05"), core.family_color("isaac")
GREY = core.P.sub
pct = lambda v: f"{v:g}"


def head(key: str) -> str:
    return rw.BY_KEY[key].head


# ── Charts ─────────────────────────────────────────────────────────────────────────────────
def shortcut_chart(data) -> Chart:
    rows = table(data, head("shortcut"))
    cols = rows[0][1:]
    assert cols == ["Shortcut degree (lower is better)", "OOD success rate"]
    return Chart("shortcut-fix", "shortcut", "Table 1", [(r[0], r[0]) for r in rows[1:]], [Kind("v", "value")],
                 lambda pv, cat, k: (float(rw.lookup(rows, cat, pv[0])), rw.lookup(rows, cat, pv[0]), None),
                 lambda pv: Scale(1, [0, 0.25, 0.5, 0.75, 1], pv[0] + ", π0 fine-tuned on a real arm", lambda v: f"{v:g}"),
                 picks=[Pick("measure", "Measure", [(c, c) for c in cols], cols[1])], strong=("+ third object",), label_w=230,
                 canvas=600,
                 notes=["For this project: " + quote(data, "The project's fix is the paper's kind of bridge data: one layout "
                                                           "recorded three times with three destinations, so only the "
                                                           "command tells them apart") + "."],
                 what="Shortcut degree and success out of distribution for π0, with and without bridge data")


def libero_chart(data) -> Chart:
    rows = table(data, head("liberoplus"))
    conds = rows[0][1:]
    models = [r[0] for r in rows[1:]]
    return Chart("libero-plus", "liberoplus", "Table 1", [(c, c) for c in conds], [Kind("v", "Success rate")],
                 lambda pv, cat, k: (float(rw.lookup(rows, pv[0], cat)), rw.lookup(rows, pv[0], cat), None),
                 lambda pv: Scale(100, [0, 25, 50, 75, 100], "Success rate (%) under each perturbation, in simulation", pct),
                 picks=[Pick("model", "Model", [(m, m) for m in models], "π0")], ghost=True,
                 strong=("Original", "Language", "Camera", "Robot"), label_w=170, canvas=600,
                 notes=["For this project: " + quote(data, rw.BY_KEY["liberoplus"].relates) + "."],
                 what="Success of four models under seven perturbations, LIBERO-Plus's Table 1")


def arnold_chart(data) -> Chart:
    rows = table(data, head("arnold"))
    a, b = rows[0][1], rows[0][2]
    assert (a, b) == ("PerAct", "PerAct with first-phase ground truth")
    return Chart("arnold-splits", "arnold", "Table 4", [(r[0], r[0]) for r in rows[1:]],
                 [Kind("a", a, "solid", ACCENT, toggle=True), Kind("b", b, "outline", ACCENT, toggle=True)],
                 lambda pv, cat, k: (float(rw.lookup(rows, cat, a if k == "a" else b)),
                                     rw.lookup(rows, cat, a if k == "a" else b), None),
                 lambda pv: Scale(60, [0, 20, 40, 60], "PerAct's average success rate (%) over eight tasks, in simulation", pct),
                 strong=("Novel State",), label_w=200, side=400, notes_side=True,
                 notes=[quote(data, "Each task features 4 goal states specified by human language, one of which is reserved "
                                    "for novel state evaluation") + " (Table 2). " + quote(data, "Which of the four goal values "
                                                                                                 "is left out per task was not read") + "."],
                 strip=rw.project_strip(data, "This project: Plain Bagel at its trained and held-out slots"),
                 what="PerAct's success on ARNOLD's splits, with and without first-phase ground truth")


def langgap_charts(data) -> list[tuple[str, str, Chart]]:
    rows = table(data, head("langgap"))
    assert rows[0] == ["Category", "Tasks", "Episodes", "Success", "Rate"]
    cats = [(r[0], r[0]) for r in rows[1:]]
    note = "For this project: " + quote(data, rw.BY_KEY["langgap"].relates) + "."
    strip = rw.project_strip(data, "This project: Plain Bagel, a π0.5 model, at its trained and held-out slots")
    rate = Chart("langgap", "langgap", "Table III", cats, [Kind("rate", "Rate")],
                 lambda pv, cat, k: (float(rw.lookup(rows, cat, "Rate").rstrip("%")), rw.lookup(rows, cat, "Rate"), None),
                 lambda pv: Scale(100, [0, 25, 50, 75, 100], "π0.5's success rate (%), 20 episodes per task", pct),
                 strong=("Change Target",), label_w=250, notes=[note], strip=strip, side=400,
                 what="π0.5's success on LangGap's categories of changed instruction")
    counts = Chart("langgap", "langgap", "Table III", cats,
                   [Kind("ep", "Episodes", "outline", ACCENT, toggle=True), Kind("ok", "Success", "solid", ACCENT, toggle=True)],
                   lambda pv, cat, k: (float(rw.lookup(rows, cat, "Episodes" if k == "ep" else "Success")),
                                       rw.lookup(rows, cat, "Episodes" if k == "ep" else "Success"), None),
                   lambda pv: Scale(2000, [0, 500, 1000, 1500, 2000], "Episodes and successful episodes", pct),
                   strong=("Change Target",), label_w=250, notes=[note], strip=strip, side=400,
                   what="Episodes and successes per LangGap category")
    return [("rate", "Rate", rate), ("counts", "Episodes", counts)]


def brittle_charts(data) -> list[tuple[str, str, Chart]]:
    t2 = table(data, head("brittle"), 0)
    t3 = table(data, head("brittle"), 1)
    assert t2[0] == ["Model", "Regime", "Success", "Grasp-any", "Reach"] and t3[0] == ["Split", "Success", "Grasp-any", "Reach"]
    kinds = lambda: [Kind("Success", "Success", "solid", ACCENT, toggle=True),
                     Kind("Grasp-any", "Grasp-any", "tint", ACCENT, toggle=True),
                     Kind("Reach", "Reach", "outline", ACCENT, toggle=True)]
    rows2 = {f"{r[0]} · {r[1]}": r for r in t2[1:]}
    says_isaac = quote(data, "Isaac 0.5 Expert picked up the right vial in 41 of 42 rollouts, while none of the 20 asked for "
                             "slot 4 or 5 ended in the asked slot")
    warn = quote(data, "none of their numbers can be set beside the project's score")
    strip = rw.Strip("isaac", "Isaac 0.5 Expert, a different measure", "This project: Isaac 0.5 Expert, from the record",
                     [("Picked up the right vial", 41 / 42, "41 of 42", "solid", VIOLET),
                      ("Asked for slot 4 or 5, in the asked slot", 0.0, "none of the 20", "hatch", VIOLET)],
                     [says_isaac + ". The related-work record: " + warn + "."])
    note = quote(data, "Its pairings concern which object to pick, not where to put it") + "."
    ladder = Chart("brittle-grounding", "brittle", "Table 2", [(k, k) for k in rows2], kinds(),
                   lambda pv, cat, k: (float(rows2[cat][t2[0].index(k)]), rows2[cat][t2[0].index(k)], None),
                   lambda pv: Scale(100, [0, 25, 50, 75, 100], "Rate (%) along the spatial task ladder, in simulation", pct),
                   label_w=300, notes=[note], strip=strip, side=400, cgap=0.5, bar=0.85,
                   what="SmolVLA and π0.5 along the spatial task ladder")
    pair = Chart("brittle-grounding", "brittle", "Table 3", [(r[0], r[0]) for r in t3[1:]], kinds(),
                 lambda pv, cat, k: (float(rw.lookup(t3, cat, k)), rw.lookup(t3, cat, k), None),
                 lambda pv: Scale(100, [0, 25, 50, 75, 100], "SmolVLA, small jitter: pairings seen in training and left out (%)", pct),
                 strong=("Pairings (OOD)",), label_w=300, notes=[note], strip=strip, side=400, cgap=0.5, bar=0.85,
                 what="SmolVLA's pairings seen in training against left out")
    return [("pairings", "Pairings (Table 3)", pair), ("ladder", "Ladder (Table 2)", ladder)]


def gembench_chart(data) -> Chart:
    rows = table(data, head("gembench"))
    levels = rows[0][1:]
    names = {"L1": "L1 novel placements", "L2": "L2 novel rigid objects", "L3": "L3 novel articulated objects",
             "L4": "L4 long-horizon tasks"}
    quote(data, "L1 novel placements, L2 novel rigid objects, L3 novel articulated objects, L4 long-horizon tasks")
    methods = [r[0] for r in rows[1:]]

    def val(pv, cat, k):
        cell = rw.lookup(rows, pv[0], cat)
        v, e = rw.number(cell)
        return v, cell, e
    return Chart("gembench-levels", "gembench", "Table III", [(lv, names[lv]) for lv in levels], [Kind("v", "Success rate")],
                 val, lambda pv: Scale(100, [0, 25, 50, 75, 100], "Success rate (%) on GemBench's four levels, in simulation", pct),
                 picks=[Pick("method", "Method", [(m, m) for m in methods], "3D-LOTUS")], ghost=True, label_w=300, canvas=1100,
                 notes=["For this project: " + quote(data, rw.BY_KEY["gembench"].relates) + "."],
                 what="Success of six methods on GemBench's four levels")


def bfp_chart(data) -> Chart:
    rows = table(data, head("bfp"))
    assert rows[0] == ["Split", "Method", "Metric", "PnPMug", "InsertPipette", "Avg."]
    cell = {(r[0], r[1], r[2]): r for r in rows[1:]}
    methods = ["Flow", "BT", "BFP"]

    def val(pv, cat, k):
        metric, task = pv
        split = "In-distribution" if k == "id" else "Out-of-distribution"
        c = cell[(split, cat, metric)][rows[0].index(task)]
        v, e = rw.number(c)
        return v, c, e
    names = {"Flow": "Flow", "BT": "BT", "BFP": "BFP"}
    weak = [quote(data, "its goal arrives as a coordinate, not a word; its untrained holes lie outside the trained block, "
                        "while slots 2, 4 and 5 lie between trained slots") + "; " +
            quote(data, "it uses a Kinova arm and end-effector actions") + "."]
    return Chart("bfp-holes", "bfp", "Table 2", [(m, names[m]) for m in methods],
                 [Kind("id", "In-distribution", "solid", ACCENT, toggle=True),
                  Kind("ood", "Out-of-distribution", "hatch", ACCENT, toggle=True)], val,
                 lambda pv: Scale(100, [0, 25, 50, 75, 100], ("Success rate SR (%)" if pv[0] == "SR" else
                                                              "Normalised dense reward ×100") + ", real hardware, mean ± s.e.", pct),
                 picks=[Pick("metric", "Metric", [("SR", "Success rate"), ("Reward", "Reward")], "SR"),
                        Pick("task", "Task", [("InsertPipette", "InsertPipette (the rack)"), ("PnPMug", "PnPMug"),
                                              ("Avg.", "Average")], "InsertPipette")],
                 strong=("Flow",), label_w=120, notes=weak, side=400,
                 strip=rw.project_strip(data, "This project: Plain Bagel at its trained and held-out slots"),
                 what="Flow, BT and BFP in and out of the demonstrated goals, BFP's Table 2")


def rttraj_chart(data) -> Chart:
    rows = table(data, head("rttraj"))
    tasks = [r[0] for r in rows[1:]]
    methods = rows[0][1:]
    return Chart("rt-trajectory", "rttraj", "Table 4", [(x, x) for x in tasks], [Kind("v", "Success rate")],
                 lambda pv, cat, k: (float(rw.lookup(rows, cat, pv[0]).rstrip("%")), rw.lookup(rows, cat, pv[0]), None),
                 lambda pv: Scale(100, [0, 25, 50, 75, 100], "Success rate on unseen tasks, human-drawn sketches", lambda v: f"{v:g}%"),
                 picks=[Pick("method", "Method", [(m, m) for m in methods], "RT-Traj (2.5D)")], ghost=True,
                 strong=("Overall",), label_w=230, canvas=800,
                 notes=["For this project: " + quote(data, "Here the command is the only goal input, and a person drawing the "
                                                           "path would hand the policy the slot") + "."],
                 what="Success of sketch-conditioned and language-conditioned policies on unseen tasks")


CHARTS = {"shortcut": shortcut_chart, "liberoplus": libero_chart, "arnold": arnold_chart,
          "langgap": lambda d: langgap_charts(d)[0][2], "brittle": lambda d: brittle_charts(d)[0][2],
          "gembench": gembench_chart, "bfp": bfp_chart, "rttraj": rttraj_chart}

CHAPTERS = [("Shortcuts", ["shortcut", "causal", "liberoplus"]),
            ("Goals never shown", ["arnold", "langgap"]),
            ("Grasp, not goal", ["brittle", "gembench"]),
            ("Between trained positions", ["lookup", "bfp"]),
            ("Fixes", ["rttraj"]),
            ("How others evaluate", ["kress"])]


@figure(1, PAGE, "goals-works", [REC, RESULTS])
def works(data: core.Data) -> Drawn:
    charts = {k: f(data) for k, f in CHARTS.items()}
    for ch in charts.values():
        ch.strip = None
    body = rw.picker(data, "fig-goals-works", "related-goals", CHAPTERS, charts, "bfp")
    caption = ("The eleven works of this page, grouped as the chapters below group them; a teal mark beside a name means "
               "the record copies numbers from it. Pick a work, or click or press Enter on its name, to see its card in the "
               "related-work record's words. The charts of the eight with numbers, redrawn from the numbers the paper "
               "reports, stand in the chapters below. Words such as held-out name each paper's own split.")
    return Drawn(body, caption, "The works of this page")


# ── 2. Where the comparison is weak ────────────────────────────────────────────────────────
@figure(2, PAGE, "comparison", [REC])
def comparison(data: core.Data) -> Drawn:
    q = lambda s: quote(data, s)
    fid = "fig-comparison"
    F = [
        ("robots", "Robots and settings", [
            ("This project", q("one low-cost SO-101 arm with five colour cameras"), True),
            ("Bilinear Flow Policy", q("BFP used a Kinova Gen3"), False),
            ("Shortcut learning", q("the shortcut study's real test an AgileX PIPER"), False),
            ("MolmoAct2, LeRobot", q("MolmoAct2's and LeRobot's tables an SO-100"), False),
            ("ARNOLD, GemBench, LangGap, LIBERO-Plus, brittle grounding, DemoGen", q("are in simulation"), False)]),
        ("policies", "Policies", [
            ("This project", "π0.5, Isaac 0.5 and FLUX 3 Action", True),
            ("A family used here", q("Only LangGap (π0.5), LIBERO-Plus (π0 and π0-fast), the brittle-grounding study (SmolVLA "
                                     "and π0.5), the shortcut study (π0) and Augmentron (π0.5) test a family used here"), False),
            ("Never tested", q("none tests Isaac 0.5 or FLUX 3 Action"), False),
            ("The others", q("PerAct, 3D policies, a Diffusion Policy trained on 30 demonstrations, 3D Diffusion Policy, RT-1 "
                             "and RT-2, or a flow policy on a frozen pretrained image encoder"), False)]),
        ("goal", "How the goal is given", [
            ("This project", q("the destination is a slot number in a typed sentence"), True),
            ("Bilinear Flow Policy", "a coordinate", False), ("RT-Trajectory", "a drawn path", False),
            ("ARNOLD", "a goal value in words", False),
            ("LangGap, LIBERO-Plus, brittle grounding", "a named target or object", False),
            ("Lookup tables, DemoGen", "no goal beyond the picture", False)]),
        ("where", "Where the untried goals lie", [
            ("This project", q("Slots 2, 4 and 5 lie between trained slots 1, 3 and 6"), True),
            ("Bilinear Flow Policy", q("BFP's untrained holes lie outside the trained block"), False),
            ("Lookup tables", q("only the lookup-table study's \"InD-Interpolate\" test places the goal between trained "
                                "positions"), False),
            ("ARNOLD", q("Which ARNOLD goal value is left out was not read"), False)]),
        ("size", "Task size", [
            ("This project", q("The project's sets are 100 and 220 demonstrations of 32 and 48 moves of one task"), True),
            ("Lookup tables", q("30 demonstrations of one task (the lookup-table study)"), False),
            ("Bilinear Flow Policy", q("133 for one rack task (BFP)"), False),
            ("Augmentron", q("1,793 over three tasks (Augmentron)"), False),
            ("Isaac 0.5", q("pretraining on up to a million hours of video (Isaac 0.5)"), False)]),
        ("counts", "Metrics and counts", [
            ("This project", q("a mean over the 12 rack slots of the share of rollouts in the asked slot"), True),
            ("Bilinear Flow Policy", q("110 trials per method at BFP's untrained holes"), False),
            ("LangGap", q("260 change-target episodes in LangGap"), False),
            ("Augmentron", q("50 rollouts per task cell in Augmentron"), False),
            ("MolmoAct2", q("15 trials per task in MolmoAct2's Table 7"), False),
            ("So", q("none of their numbers can be set beside the project's score"), False)]),
    ]
    for _k, _l, items in F:
        for _w, phrase, _p in items:
            q(phrase)
    q("BFP gives a coordinate, RT-Trajectory a drawn path, ARNOLD a goal value in words, LangGap, LIBERO-Plus and the "
      "brittle-grounding study a named target or object; the lookup-table study and DemoGen give no goal beyond the picture")
    q("The project fine-tuned three model families: π0.5, Isaac 0.5 and FLUX 3 Action")
    default = "where"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        end = pad
        for key, label, items in F:
            out = []
            y = pad + s * 1.0
            out.append(t(pad, y, label, s * 1.05, INK, weight=650))
            y += s * 1.2
            lw = 330 if wide else 0
            vw = size.w - 2 * pad - lw - (16 if wide else 0)
            for who, phrase, mine in items:
                lines = rw.lines_of(phrase, vw - 24, s)
                wl = rw.lines_of(who, (lw - 24) if wide else vw, s)
                h = (max(len(lines), len(wl)) if wide else len(lines) + len(wl)) * s * 1.3 + s * 0.9
                color = INK if mine else LINE
                out.append(rect(pad, y, size.w - 2 * pad, h, core.BG, color, 2 if mine else 1.2, rx=8))
                yy = y + s * 1.35
                for ln in wl:
                    out.append(t(pad + 14, yy, ln, s, INK if mine else SUB, weight=650 if mine else 400))
                    yy += s * 1.3
                yy = y + s * 1.35 if wide else yy
                for ln in lines:
                    out.append(t(pad + lw + 14, yy, ln, s, INK))
                    yy += s * 1.3
                y += h + s * 0.45
            body.append(core.layer("factor", key, "".join(out), key == default))
            end = max(end, y)
        desc = ("The ways in which the papers' settings differ from this project's, one at a time: "
                + "; ".join(f"{label}: " + ", ".join(f"{w}: {p}" for w, p, _m in items) for _k, label, items in F) + ".")
        return core.svg(sid, size, end + pad * 0.6, "Where the comparison with the papers is weak", desc, body)

    rows = [Row("factor", "Compare", [Option(k, l) for k, l, _i in F])]
    cap = lambda x: x[0].upper() + x[1:] + "."
    takeaways = [Takeaway("Only one study sets the goal between trained positions",
                          cap(q("only the lookup-table study's \"InD-Interpolate\" test places the goal between trained positions")),
                          {"factor": "where"}, []),
                 Takeaway("No number compares", cap(q("none of their numbers can be set beside the project's score")),
                          {"factor": "counts"}, [])]
    body = core.explorer_body(fid, rows, [Panel("all", "Where the comparison is weak", draw(WIDE), draw(PHONE))],
                              {"factor": default}, "all", takeaways=takeaways)
    caption = ("Where the comparison between the papers and this project is weak, in the related-work record's words: pick "
               "a factor to see this project (bold, with a white outline) beside the papers. The papers differ in robot, policy, how the "
               "goal is given, where the untried goals lie, task size and how success is counted.")
    return Drawn(body, caption, "Where the comparison with the papers is weak")


# ── Charts in their chapters ───────────────────────────────────────────────────────────────
@figure(3, PAGE, "shortcut-fix", [REC])
def shortcut_fig(data):
    ch = shortcut_chart(data)
    caption = ("The shortcut study's Table 1, redrawn from the numbers the paper reports, as the related-work record copies "
               "them: π0 fine-tuned on a real AgileX PIPER arm. Pick the measure. Adding a third object seen from both "
               "viewpoints, the \"bridge\" between the two sub-datasets, took the shortcut degree from 0.6 to 0 and success "
               "out of distribution from 0.2 to 0.75.")
    return rw.chart_figure(ch, caption)


@figure(4, PAGE, "libero-plus", [REC])
def libero_fig(data):
    ch = libero_chart(data)
    caption = ("LIBERO-Plus's Table 1, redrawn from the numbers the paper reports, as the related-work record copies them: "
               "success rates in simulation under each kind of perturbation, for four of its ten models. Pick a model; the "
               "grey ticks mark the other three. Camera and robot start-state changes cost far more than language, light "
               "or background.")
    return rw.chart_figure(ch, caption)


@figure(5, PAGE, "arnold-splits", [REC, RESULTS])
def arnold_fig(data):
    ch = arnold_chart(data)
    ch.takeaways = [Takeaway("Beside this project", "Plain Bagel's 67% and 24%: a different measure, set apart.",
                             {"beside": "project"}, [])]
    caption = ("ARNOLD's Table 4, redrawn from the numbers the paper reports (read from its PDF), as the related-work record "
               "copies them: PerAct's average success over eight simulated tasks on each split, and in outline the value "
               "the paper prints in grey, with first-phase ground truth. On Novel State, a goal value named in words but "
               "never demonstrated, success falls to 4.49%. Beside it turns on Plain Bagel's shares, a different measure.")
    return rw.chart_figure(ch, caption)


@figure(6, PAGE, "langgap", [REC, RESULTS])
def langgap_fig(data):
    charts = langgap_charts(data)
    caption = ("LangGap's Table III, redrawn from the numbers the paper reports, as the related-work record copies them: "
               "π0.5 on LIBERO scenes, 20 episodes per task. In the 13 change-target tasks only the target location in the "
               "instruction changes, and none of 260 episodes succeeds. Pick the rate or the counts; Beside it turns on "
               "Plain Bagel's shares, a different measure.")
    return rw.multi_chart("fig-langgap", "Show as", charts, "rate", caption, "π0.5's success when the instruction changes")


@figure(7, PAGE, "brittle-grounding", [REC])
def brittle_fig(data):
    charts = brittle_charts(data)
    caption = ("The brittle-grounding study's Tables 3 and 2, redrawn from the numbers the paper reports, as the related-work "
               "record copies them, in simulation (ManiSkill): success, grasping any object and reaching the asked one. "
               "With pairings left out of training, SmolVLA still grasps in 31% but "
               "reaches the asked object in 2%. Beside it turns on what the record says of Isaac 0.5 Expert, a different "
               "measure.")
    return rw.multi_chart("fig-brittle-grounding", "Table", charts, "pairings", caption,
                          "Grasping and reaching the asked object, in and out of training")


@figure(8, PAGE, "gembench-levels", [REC])
def gembench_fig(data):
    ch = gembench_chart(data)
    caption = ("GemBench's Table III, redrawn from the numbers the paper reports, as the related-work record copies them: "
               "success with its spread on four levels of generalisation in simulation. Pick a method; the grey ticks mark "
               "the other five. Every method does best on level 1, seen objects in new places, and worst on level 4.")
    return rw.chart_figure(ch, caption)


@figure(9, PAGE, "bfp-holes", [REC, RESULTS])
def bfp_fig(data):
    ch = bfp_chart(data)
    rows = table(data, head("bfp"))
    assert [r[4] for r in rows[1:] if r[1] == "Flow" and r[2] == "SR"] == ["83 ±7", "18 ±4"]
    ch.takeaways = [Takeaway("The plain flow policy at untried holes", "Flow: 83 ±7 in distribution, 18 ±4 out of it, on "
                             "InsertPipette.", {"metric": "SR", "task": "InsertPipette"}, []),
                    Takeaway("Beside this project", "Plain Bagel's 67% and 24%: a different measure, set apart.",
                             {"beside": "project"}, [])]
    caption = ("The Bilinear Flow Policy's Table 2, redrawn from the numbers the paper reports, as the related-work record "
               "copies them: real hardware, mean ± standard error. InsertPipette is the test-tube rack: 133 demonstrations "
               "over 10 holes, the other 22 holes tried 5 times each. Solid bars are goals in the demonstrations, hatched "
               "ones goals outside them. Pick the metric and the task; Beside it turns on Plain Bagel's shares, a "
               "different measure.")
    return rw.chart_figure(ch, caption)


@figure(12, PAGE, "rt-trajectory", [REC])
def rttraj_fig(data):
    ch = rttraj_chart(data)
    caption = ("RT-Trajectory's Table 4, redrawn from the numbers the paper reports, as the related-work record copies "
               "them: success on seven unseen tasks with human-drawn sketches. Pick a method; the grey ticks mark the other "
               "four. A policy given a drawn path reaches 67% overall in 2.5D, against 11% to 26% for the "
               "language-conditioned ones.")
    return rw.chart_figure(ch, caption)


# ── 13. The fixes and the project's rules ──────────────────────────────────────────────────
@figure(13, PAGE, "fixes", [REC, RESULTS])
def fixes(data: core.Data) -> Drawn:
    q = lambda s: quote(data, s)
    fid = "fig-fixes"
    says = rw.says
    says(data, RESULTS, "A slot lookup table does not count")
    says(data, RESULTS, "i dont think that this is generalization")
    says(data, RESULTS, "Target-first is dropped")
    bfp = table(data, head("bfp"))
    ood = {r[1]: r[4] for r in bfp[1:] if r[0] == "Out-of-distribution" and r[2] == "SR"}
    demo = table(data, head("demogen"))
    davg = {r[0]: r[-1] for r in demo[1:]}
    fixes_ = [
        ("position", "Give the policy the goal as a position", ["Bilinear Flow Policy", "RT-Trajectory"],
         [("Bilinear Flow Policy", f"InsertPipette success out of distribution: BFP {ood['BFP']} against Flow {ood['Flow']} (Table 2)"),
          ("RT-Trajectory", q("The overall success rates of our methods, RT-Trajectory (2D) and RT-Trajectory (2.5D), are 50% "
                              "and 67% respectively"))],
         "target", "Target-first is dropped (27 November)",
         [("The decision", q("Turning the slot number into a target position before the model acts, close to what this paper "
                             "gives its policy, was set aside by the owner on 2026-11-27")),
           ("In their words", q("\"isnt that hardcoding?\""))]),
        ("demos", "Add demonstrations at the untried goals", ["LangGap", "MimicGen", "DemoGen"],
         [("LangGap", q("raises success \"from 0% to 90% with single-task training, and 0% to 28% with multi-task training\"")),
          ("DemoGen", f"average success, Source {davg['Source']} against DemoGen {davg['DemoGen']} (Table III)")],
         "heldout", "The held-out definition rules it out",
         [("The rule", q("the held-out definition rules out demonstrations there")),
          ("The reading", q("a slot with demonstrations is no longer held out in the records' sense"))]),
        ("table", "A table of fixed release poses per slot number", ["Diffusion policies as lookup tables"],
         [("Lookup tables", q("the paper's point is that a policy can behave like a lookup table without being built as one"))],
         "lookup", "A slot lookup table does not count (25 November)",
         [("The decision", q("On 2026-11-25 the owner ruled out a table of fixed release poses per slot number as not "
                             "generalisation")),
           ("In their words", "\"i dont think that this is generalization\"")]),
    ]
    default = "position"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        mid = f"{sid}-arrow"
        body = []
        y = pad + s
        if wide:
            body.append(t(pad, y, "What the papers do", s * 0.92, DIM, weight=600))
            body.append(t(700, y, "What the project's rules say", s * 0.92, DIM, weight=600))
        y += s * 0.9
        boxes = {}
        for key, title, who, _ev, rkey, rtitle, _rule in fixes_:
            sub = ", ".join(who)
            if wide:
                h = max(rw.node_height(title, sub, 560, s), rw.node_height(rtitle, "", 476, s))
                boxes[key] = (pad, y, 560, h)
                boxes[rkey] = (700, y, size.w - pad - 700, h)
                y += h + s * 1.1
            else:
                cw = size.w - 2 * pad
                h1 = rw.node_height(title, sub, cw, s)
                boxes[key] = (pad, y, cw, h1)
                y += h1 + s * 2.0
                h2 = rw.node_height(rtitle, "", cw, s)
                boxes[rkey] = (pad, y, cw, h2)
                y += h2 + s * 1.3
        for key, title, who, _ev, rkey, rtitle, _rule in fixes_:
            x, yy, w, h = boxes[key]
            rx, ry, rw_, rh = boxes[rkey]
            marks = rw.node_box(x, yy, w, h, title, ", ".join(who), s, ACCENT, INK)
            body.append(core.clickable(marks, {"fix": key}, f"Show the fix: {title}"))
            body.append(core.layer("fix", key, picked_ring(x, yy, w, h, 10), key == default))
            body.append(rw.node_box(rx, ry, rw_, rh, rtitle, "", s, INK, INK, dash=True))
            if wide:
                body.append(arrow(x + w + 4, yy + h / 2, rx - 6, ry + rh / 2, mid))
            else:
                body.append(arrow(x + 40, yy + h + 4, rx + 40, ry - 6, mid))
        top = y + s * 0.2
        body.append(line(pad, top, size.w - pad, top, LINE, 1))
        end = top
        for key, title, who, ev, rkey, rtitle, rule in fixes_:
            m, yy = rw.fact_card(pad, top + s * 0.6, size.w - 2 * pad, title, INK, ev + rule, size, label_w=230)
            body.append(core.layer("fix", key, m, key == default))
            end = max(end, yy)
        desc = ("Three kinds of fix from the papers, each with an arrow to the project's rule that excludes it: giving the goal "
                "as a position (Bilinear Flow Policy, RT-Trajectory) meets target-first, dropped on 27 November; adding "
                "demonstrations at the untried goals (LangGap, MimicGen, DemoGen) meets the held-out definition; recalling "
                "a trained release by slot number meets the decision of 25 November that a slot lookup table does not "
                "count. A card gives the papers' numbers and the decision in the owner's words.")
        return core.svg(sid, size, end + pad * 0.6, "The papers' fixes and the project's rules", desc, body, arrow_marker(mid))

    rows = [Row("fix", "Fix", [Option(k, tt) for k, tt, *_r in fixes_])]
    body = core.explorer_body(fid, rows, [Panel("all", "The papers' fixes and the project's rules", draw(WIDE), draw(PHONE))],
                              {"fix": default}, "all")
    caption = ("The fixes the papers propose for goals outside the demonstrations, each with the rule of this project that "
               "excludes it (dashed outline). Pick a fix, or click or press Enter on its box, to see the papers' numbers and the "
               "decision in the owner's words, from the related-work and results records.")
    return Drawn(body, caption, "The papers' fixes and the project's rules")


# ── 14. How many trials stand behind a number ──────────────────────────────────────────────
@figure(14, PAGE, "trial-counts", [REC, RESULTS])
def trial_counts(data: core.Data) -> Drawn:
    text = " ".join(data.text(RESULTS).split())
    held = "L2 1/3, L4 1/3, L5 3/5, R2 0/3, R4 1/5, R5 0/3"
    trained = "L1 7/9, L3 6/7, L6 5/7, R1 5/8, R3 3/8, R6 7/10"
    assert held in text and trained in text, "the results record no longer gives Plain Bagel's rollouts per slot"
    papers = [("BFP, per method at the untrained holes", 110, quote(data, "110 trials per method at BFP's untrained holes")),
              ("LangGap, change-target episodes", 260, quote(data, "260 change-target episodes in LangGap")),
              ("Augmentron, per task cell", 50, quote(data, "50 rollouts per task cell in Augmentron")),
              ("MolmoAct2, per task", 15, quote(data, "15 trials per task in MolmoAct2's Table 7")),
              ("LeRobot, test episodes", 10, quote(data, "10 test episodes of 60 s"))]
    cats, vals, color, style = [], {}, {}, {}
    for label, n, _phrase in papers:
        cats.append((label, label))
        vals[label] = (n, str(n))
    for group, kind in ((trained, "trained"), (held, "held-out")):
        for item in group.split(", "):
            slot, frac = item.split(" ")
            k, n = frac.split("/")
            label = f"Plain Bagel, {kind} slot {slot}"
            cats.append((label, label))
            vals[label] = (int(n), f"{n} rollouts, {k} in the slot")
            color[label] = BLUE
            style[label] = "solid" if kind == "trained" else "hatch"
    ch = Chart("trial-counts", "kress", "", cats, [Kind("n", "trials")],
               lambda pv, cat, k: (min(vals[cat][0], 20 if pv[0] == "zoom" else 300), vals[cat][1], None),
               lambda pv: Scale(20 if pv[0] == "zoom" else 300, [0, 5, 10, 15, 20] if pv[0] == "zoom" else [0, 100, 200, 300],
                                "Trials, episodes or rollouts behind one number", lambda v: f"{v:g}"),
               picks=[Pick("scale", "Scale", [("all", "Up to 300"), ("zoom", "Up to 20")], "all")],
               cat_color=color, cat_style=style, label_w=420, cgap=0.25,
               notes=["For this project: " + quote(data, rw.BY_KEY["kress"].relates) + ". A bar at the end of the scale "
                      "up to 20 is longer than the scale."],
               what="How many trials stand behind one number, in the papers and for Plain Bagel per rack slot")
    caption = ("How many trials stand behind one number: the counts the related-work record gives for the papers (teal) and "
               "Plain Bagel's rollouts at each rack slot, from the results record (blue; solid trained slots, hatched "
               "held-out slots). Pick the scale to read the small counts. A run's score here is a mean over slots of a few "
               "rollouts each, a point estimate without an interval.")
    return rw.chart_figure(ch, caption)
