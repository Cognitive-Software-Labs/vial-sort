"""Figures and claims of the Training page (docs/topics/training/index.md)."""
from __future__ import annotations

import math

import core
from core import DIM, INK, LINE, PHONE, SUB, WIDE, Drawn, Legend, Option, Panel, Row, Takeaway, Size
from core import claim, esc, family_color, figure, run_color, grouped, kstep, line, num, premise, rect, t, text_width

FAMILY_LOSS = {"pi05": "training loss", "isaac": "flow loss of the action expert", "flux": "loss of video and action"}
STAGES = (("released", "in the asked slot"), ("carried", "picked up, not in the asked slot"),
          ("no_grasp", "never picked it up"))


def mt_phone() -> Size:
    """The phone size of this page's figures (mt_parts.PHONE): 18-unit labels, 11.2 px on a 390 px phone."""
    import mt_parts
    return mt_parts.PHONE


def check_run(run: dict) -> None:
    steps = [p["step"] for p in run["points"]]
    assert steps == sorted(set(steps)), f"{run['id']}: steps not increasing"
    assert steps[-1] == run["steps"], f"{run['id']}: last point at {steps[-1]}, run of {run['steps']} steps"
    assert all(p["loss"] > 0 for p in run["points"]), f"{run['id']}: a loss of 0 cannot go on a log axis"
    for r in run["robot"]:
        assert sum(r["stages"].values()) == r["takes"], f"{run['id']} {r['step']}: stages do not add up to takes"
        assert 0 < r["step"] <= run["steps"], f"{run['id']}: arm test at {r['step']} outside the run"


def nice_log_domain(values: list[float]) -> tuple[float, float, list[float]]:
    """The 1-2-5 values that bound the losses, and the ticks between them."""
    lo, hi = min(values), max(values)
    nice = sorted(m * 10 ** e for e in range(math.floor(math.log10(lo)) - 1, math.ceil(math.log10(hi)) + 1)
                  for m in (1, 2, 5))
    low = max(v for v in nice if v <= lo * (1 + 1e-9))
    high = min(v for v in nice if v >= hi * (1 - 1e-9))
    return low, high, [v for v in nice if low * (1 - 1e-9) <= v <= high * (1 + 1e-9)]


def step_ticks(steps: int, most: int) -> list[int]:
    for every in (1000, 2000, 4000, 5000, 10000, 20000):
        if steps / every <= most:
            return list(range(0, steps + 1, every))
    raise ValueError(steps)


def mode_label(r: dict) -> str:
    return f"{kstep(r['step'])} · {'RTC' if r['mode'] == 'rtc' else 'sync'}" + (" · EMA weights" if r["ema"] else "")


def square(kind: str, x: float, y: float, q: float, color: str) -> str:
    if kind == "released":
        return rect(x, y, q, q, color, rx=2)
    if kind == "carried":
        return rect(x + 0.75, y + 0.75, q - 1.5, q - 1.5, color, color, 1.5, rx=2, extra=' fill-opacity="0.32"')
    return rect(x + 0.75, y + 0.75, q - 1.5, q - 1.5, "none", color, 1.5, rx=2)


def legend(color: str) -> Legend:
    def loss_swatch(x, base, s):
        y = base - s * 0.35
        return line(x, y, x + s * 1.5, y, color, 1.6) + f'<circle cx="{x + s * 0.75:.1f}" cy="{y:.1f}" r="{s * 0.16:.1f}" fill="{color}"/>'

    def tested_swatch(x, base, s):
        return line(x + s * 0.75, base - s * 0.95, x + s * 0.75, base + s * 0.15, SUB, 1.5, ' stroke-dasharray="4 3"')

    def stage_swatch(kind):
        return lambda x, base, s: square(kind, x + s * 0.2, base - s * 0.82, s * 0.9, color)

    return Legend([(loss_swatch, "loss every 100 steps"), (tested_swatch, "checkpoint scored on the arm")] +
                  [(stage_swatch(k), label) for k, label in STAGES])


def draw_run(fid: str, run: dict, size: Size, domain: tuple, xmax: int) -> str:
    """One run: its loss on a log axis and, beside it (below on a phone), its rollouts on the arm."""
    wide = size.variant == "wide"
    color = run_color(run["model"], run["name"])
    s, pad = size.label, size.pad
    sid = f"{fid}-{run['id']}-{size.variant}"
    body, y = [], pad
    items = legend(color).items
    if wide:   # one line: the caption says what the dashed lines are
        items = [items[0]] + [(sw, "picked up, not in it" if lab.startswith("picked up") else lab) for sw, lab in items[2:]]
    leg, y = Legend(items).draw(size, y)
    body.append(leg)
    # Heading: the run's name, then its family, loss and length.
    detail = f"{core.FAMILY_NAME[run['model']]} · {FAMILY_LOSS[run['model']]} · {grouped(run['steps'])} steps"
    y += size.head * (1.75 if wide else 2.1)
    body.append(t(pad, y, run["name"], size.head, INK, weight=650))
    if wide:
        body.append(t(pad + text_width(run["name"], size.head, weight=650) + 18, y, detail, s, SUB))
    else:
        for part in core.wrap(detail.split(" · "), size.w - 2 * pad, s):
            y += s * 1.5
            body.append(t(pad, y, part, s, SUB))
    # The loss chart.
    low, high, ticks = domain
    top = y + s * (2.6 if wide else 3.2)
    x0, x1 = (100, 640) if wide else (64, size.w - pad - 8)
    y0, y1 = top, top + (245 if wide else 230)
    pad_log = (math.log10(high) - math.log10(low)) * 0.04
    lo_log, hi_log = math.log10(low) - pad_log, math.log10(high) + pad_log
    sx = lambda step: x0 + step / xmax * (x1 - x0)
    sy = lambda v: y1 - (math.log10(v) - lo_log) / (hi_log - lo_log) * (y1 - y0)
    body.append(t(pad, y0 - s * 0.9, "Loss, log scale", s, SUB))
    for v in ticks:
        body.append(line(x0, sy(v), x1, sy(v), LINE, 1))
        body.append(t(x0 - 8, sy(v) + s * 0.35, num(v), s, DIM, "end", mono=True))
    for step in step_ticks(xmax, 6 if wide else 4):
        body.append(line(sx(step), y1, sx(step), y1 + 6, DIM, 1))
        body.append(t(sx(step), y1 + s * 1.45, kstep(step) if step else "0", s, DIM, "middle", mono=True))
    if wide:   # on the row of the step numbers, left of the axis
        body.append(t(pad, y1 + s * 1.45, "step", s, SUB))
    else:
        body.append(t(x1, y1 + s * 2.9, "training step", s, SUB, "end"))
    tested = sorted({r["step"] for r in run["robot"]})
    for step in tested:
        body.append(line(sx(step), y0, sx(step), y1, SUB, 1.5, ' stroke-dasharray="4 3" stroke-opacity="0.8"'))
    pts = [(sx(p["step"]), sy(p["loss"]), p) for p in run["points"]]
    plot = ['<g class="vs-plot" data-vs-guide>',
            rect(x0, y0, x1 - x0, y1 - y0, "transparent", extra=' pointer-events="all"'),
            f'<path d="M{"L".join(f"{x:.1f} {yy:.1f}" for x, yy, _ in pts)}" fill="none" stroke="{color}" '
            f'stroke-width="1.6" stroke-opacity="0.55"><title>{esc(run["name"])}: loss every 100 steps</title></path>',
            '<g class="vs-pts">']
    r_pt = 2.4 if wide else 2.1
    for x, yy, p in pts:
        plot.append(f'<circle cx="{x:.1f}" cy="{yy:.1f}" r="{r_pt}" fill="{color}">'
                    f'<title>step {grouped(p["step"])}: loss {num(p["loss"])}</title></circle>')
    plot.append("</g>")
    plot.append(core.guide((x0, y0, x1, y1), size, color))
    plot.append("</g>")
    body.extend(plot)
    # The end of the curve: a ring on the last point, its value in the empty top corner above it.
    ex, ey, last = pts[-1]
    end_label = f"ends at {num(last['loss'])}"
    ly = y0 + s * 1.3
    body.append(f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{s * 0.42:.1f}" fill="none" stroke="{INK}" stroke-width="1.6"/>')
    ew = text_width(end_label, s, weight=600)
    if ex - 10 - ew > x0 + 4:  # left of the end, or right of it when the run ends early on the axis
        body.append(t(ex - 10, ly, end_label, s, INK, "end", 600))
        body.append(core.highlight("end", ex - 20 - ew, ly - s * 1.4, ew + 20 + s * 1.2, ey - ly + s * 2.2))
    else:
        body.append(t(ex + 10, ly, end_label, s, INK, weight=600))
        body.append(core.highlight("end", ex - s * 0.9, ly - s * 1.4, ew + 20 + s * 1.2, ey - ly + s * 2.2))
    chart_bottom = y1 + s * (2.0 if wide else 3.4)
    # The arm: one square per scored rollout, at each checkpoint tested.
    q, gap = (18, 4) if wide else (14, 3)
    ax0, ax1 = (700, size.w - pad) if wide else (pad, size.w - pad)
    ay = (y0 - s * 0.9) if wide else chart_bottom + s * 1.4
    body.append(t(ax0, ay, "On the arm, one square per scored rollout", s, SUB))
    ay += s * 0.6
    arm_top = ay
    per_line = int((ax1 - ax0 + gap) // (q + gap))
    if not run["robot"]:
        ay += s * 0.4
        for part in core.wrap_text("No rollout of this run was scored on the arm.", ax1 - ax0, s):
            ay += s * 1.4
            body.append(t(ax0, ay, part, s, INK))
    for r in run["robot"]:
        ay += s * (1.3 if wide else 1.75)
        body.append(t(ax0, ay, mode_label(r), s, INK, weight=600))
        # Counts beside the legend's own squares, then n.
        cx = ax1 - text_width(f"n = {r['takes']}", s, mono=True)
        body.append(t(ax1, ay, f"n = {r['takes']}", s, SUB, "end", mono=True))
        for kind, _label in reversed(STAGES):
            n = str(r["stages"][kind])
            cx -= text_width(n, s, mono=True) + s * 1.4
            body.append(square(kind, cx, ay - s * 0.82, s * 0.9, color))
            body.append(t(cx + s * 1.1, ay, n, s, INK, mono=True))
        ay += s * (0.35 if wide else 0.6)
        i = 0
        for kind, label in STAGES:
            k = r["stages"][kind]
            if not k:
                continue
            marks = []
            for _ in range(k):
                marks.append(square(kind, ax0 + (i % per_line) * (q + gap), ay + (i // per_line) * (q + gap), q, color))
                i += 1
            body.append(f'<g><title>{esc(mode_label(r))}: {k} of {r["takes"]} {label}</title>{"".join(marks)}</g>')
        assert i == r["takes"]
        ay += math.ceil(r["takes"] / per_line) * (q + gap) + s * (0 if wide else 0.2)
    if run["robot"]:
        body.append(core.highlight("arm", ax0 - 8, arm_top, ax1 - ax0 + 16, ay - arm_top + 8))
    height = max(chart_bottom, ay + s * (0.6 if wide else 1.2)) + (pad * 0.8 if wide else pad * 0.6)
    first, low_pt = run["points"][0], min(run["points"], key=lambda p: p["loss"])
    arm = "; ".join(f"at {mode_label(r)}: {r['stages']['released']} of {r['takes']} rollouts in the asked slot, "
                    f"{r['stages']['carried']} picked up but not in it, {r['stages']['no_grasp']} never picked up"
                    for r in run["robot"]) or "no rollout of this run was scored on the arm"
    title = f"{run['name']}: loss during training, and the rollouts scored on the arm"
    desc = (f"{run['name']}, a {core.FAMILY_NAME[run['model']]} run of {grouped(run['steps'])} steps. Its "
            f"{FAMILY_LOSS[run['model']]} every 100 steps on a logarithmic axis, from {num(first['loss'])} at step "
            f"{grouped(first['step'])} to {num(last['loss'])} at step {grouped(last['step'])}, lowest {num(low_pt['loss'])}. "
            f"On the arm: {arm}.")
    return core.svg(sid, size, height, title, desc, body)


@figure(11, "training", "model-explorer", ["training.json"])
def model_explorer(data: core.Data) -> Drawn:
    runs = data.json("training.json")["runs"]
    for run in runs:
        check_run(run)
    by_id = {r["id"]: r for r in runs}
    assert all(round(p["loss"], 3) == p["loss"] for r in runs if r["model"] in ("pi05", "isaac") for p in r["points"]), \
        "the caption says the π0.5 and Isaac losses keep three decimals"
    families = {r["model"] for r in runs}
    domains = {f: nice_log_domain([p["loss"] for r in runs if r["model"] == f for p in r["points"]]) for f in families}
    xmax = {f: max(r["steps"] for r in runs if r["model"] == f) for f in families}
    fid = "fig-model-explorer"
    panels = [Panel(r["id"], r["name"], *(draw_run(fid, r, size, domains[r["model"]], xmax[r["model"]])
                                          for size in (WIDE, mt_phone()))) for r in runs]
    options = [Option(r["id"], r["name"], color=run_color(r["model"], r["name"])) for r in runs]
    rows = [Row("run", "Model", options), Row("compare", "Compare with", [Option("none", "None")] + options)]

    def end(run_id):
        return by_id[run_id]["points"][-1]["loss"]

    def arm(run_id):  # the takeaways name runs tested at one checkpoint
        robot = by_id[run_id]["robot"] if run_id in by_id else []
        return (robot[0]["stages"]["released"], robot[0]["takes"]) if len(robot) == 1 else None

    bagel, pudding, apple, expert = "pi05-a16k", "pi05-b16k", "isaac-5cam-26k", "isaac-i21k"
    takeaways = []
    if premise(all(arm(k) for k in (bagel, pudding)) and end(bagel) == end(pudding),
               "Plain Bagel and Mango Pudding, each tested at one checkpoint, end at one loss"):
        takeaways.append(Takeaway(
            "Same loss, different arm",
            f"Both {num(end(bagel))}; {arm(bagel)[0]} of {arm(bagel)[1]} against {arm(pudding)[0]} of {arm(pudding)[1]}.",
            {"run": bagel, "compare": pudding}, ["end", "arm"]))
    if premise(all(arm(k) for k in (apple, expert)) and end(apple) < end(expert) and arm(apple)[0] < arm(expert)[0],
               "Isaac Apple ends at a lower loss than Isaac 0.5 Expert and put fewer vials in the asked slot"):
        takeaways.append(Takeaway(
            "Lower loss, fewer vials",
            f"{num(end(apple))} against {num(end(expert))}; {arm(apple)[0]} of {arm(apple)[1]} against {arm(expert)[0]}.",
            {"run": apple, "compare": expert}, ["end", "arm"]))
    # It opens on Plain Bagel, the run the chapter's claim starts from.
    body = core.explorer_body(fid, rows, panels, {"run": bagel, "compare": "none"}, "{run}", "{compare}",
                              takeaways)
    # Every run's first and last loss in the caption, so that they are on the page whichever panel shows,
    # without JavaScript and in print too.
    first_steps = {r["points"][0]["step"] for r in runs}
    assert len(first_steps) == 1, "the caption names one first step for every run"
    order = list(dict.fromkeys(r["model"] for r in runs))
    ends = "; ".join(
        f"{core.FAMILY_NAME[f]}: " + ", ".join(f"{r['name']} {num(r['points'][0]['loss'])} → {num(r['points'][-1]['loss'])}"
                                              for r in runs if r["model"] == f)
        for f in order)
    caption = ("Each run's loss every 100 steps, on a log axis, with a dashed line at each checkpoint scored on the arm, "
               "and beside it those rollouts, one square each. Runs of one family share both axes; compare losses only "
               "within a family. The π0.5 and Isaac losses keep three decimals, so their low losses move in steps. The "
               f"loss at step {grouped(first_steps.pop())} and at the last step: {esc(ends)}.")
    return Drawn(body, caption, "Loss during training and the rollouts on the arm, run by run")


@claim("docs/topics/training/index.md", "Plain Bagel and Mango Pudding both end at a loss of {}", ["training.json"])
def both_end_at(data):
    runs = {r["name"]: r for r in data.json("training.json")["runs"]}
    a, b = (num(runs[n]["points"][-1]["loss"]) for n in ("Plain Bagel", "Mango Pudding"))
    return (a if a == b else f"{a} and {b}",)


# ════════════════════════════════════════════════════════════════════════════════════════
# The other figures of the Training page, in page order. The probes, the scaling fix and the
# cluster are written up only in the records and Lab notes, so their numbers are drawn from
# the training record and asserted in it word for word (`overview.says`).
import re  # noqa: E402

import overview  # noqa: E402
import mt_parts as mp  # noqa: E402

PAGE = "docs/topics/training/index.md"
TRAINING = overview.TRAINING
says = overview.says
PHONE_MT = mp.PHONE
BLUE, B_DARK = core.family_color("pi05"), core.run_color("pi05", "Mango Pudding")


def hbar(x0, y, w, h, color, title, extra=""):
    return f'<g><title>{esc(title)}</title>{rect(x0, y, max(w, 2), h, color, rx=2, extra=extra)}</g>'


# ── 1. The destination probe of 21 October ────────────────────────────────────────────────
def probe_rows(data: core.Data) -> list[tuple[str, int, int]]:
    src = data.text("src/lib/probe.ts")
    rows = re.findall(r"\{ test: '([^']*)', at12k: (\d+), at2k: (\d+)", src)
    assert len(rows) == 6, "src/lib/probe.ts no longer has six rows"
    return [(test, int(a), int(b)) for test, a, b in rows]


@figure(1, "training", "probe", ["src/lib/probe.ts", TRAINING])
def probe(data: core.Data) -> Drawn:
    rows = probe_rows(data)
    for test, a, b in rows:
        says(data, TRAINING, f"| {test.replace(chr(8217), chr(39))} | {a}% | {b}% |")
    fid = "fig-probe"
    finding = {2: "words", 4: "cameras"}   # the two rows that carry the finding

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        leg, y = Legend([(lambda x, bl, s_: rect(x, bl - s_ * 0.8, s_ * 1.4, s_ * 0.8, BLUE, rx=2), "at 12,000 steps"),
                         (lambda x, bl, s_: rect(x, bl - s_ * 0.8, s_ * 1.4, s_ * 0.8, BLUE, rx=2, extra=' fill-opacity="0.45"'),
                          "at 2,000 steps")]).draw(size, pad)
        body.append(leg)
        x0 = pad + (470 if wide else 0)
        x1 = size.w - pad - 70
        for i, (test, a, b) in enumerate(rows):
            top = y + s * 0.4
            label_lines = core.wrap_text(test, (x0 - pad - 20) if wide else (size.w - 2 * pad), s)
            weight = 650 if i in finding else 400
            ly = top + s * 1.2
            for j, ln in enumerate(label_lines):
                body.append(t(pad, ly + j * s * 1.3, ln, s, INK if i in finding else SUB, weight=weight))
            by = top + s * 0.25 if wide else ly + len(label_lines) * s * 1.3 - s * 0.6
            for key, v, op in (("12k", a, ""), ("2k", b, ' fill-opacity="0.45"')):
                w = (x1 - x0) * v / 100
                marks = (hbar(x0, by, w, s * 0.95, BLUE, f"{test}: {v}% at {key}", op)
                         + t(x0 + w + 8, by + s * 0.82, f"{v}%", s, INK, mono=True))
                body.append(core.layer("ckpt", key, marks, True))
                by += s * 1.2
            bottom = max(by, ly + (len(label_lines) - 1) * s * 1.3 + s * 0.4) if wide else by
            if i in finding:
                body.append(core.highlight(finding[i], pad - 8, top - s * 0.2, size.w - 2 * pad + 16, bottom - top + s * 0.5))
            y = bottom + s * 0.5
        for v in (0, 50, 100):
            xx = x0 + (x1 - x0) * v / 100
            body.append(t(xx, y + s * 1.2, f"{v}%", s, DIM, "middle", mono=True))
        y += s * 1.4
        desc = "; ".join(f"{test}: {a}% at 12,000 steps, {b}% at 2,000" for test, a, b in rows) + "."
        return core.svg(sid, size, y + pad * 0.6, "The destination probe of 21 October on Mango Rice", desc, body)

    rows_ = [Row("ckpt", "Checkpoint", [Option("12k", "12,000 steps", default=True), Option("2k", "2,000 steps", default=True)],
                 multi=True)]
    (_t3, w12, w2), (_t5, c12, c2) = rows[2], rows[4]
    takeaways = []
    if premise(w12 < 50 and c12 > 50, "the command names another destination under half the time, the cameras over half"):
        takeaways.append(Takeaway("The words do little", f"It followed them {w12}% of the time.", {"ckpt": "12k 2k"}, ["words"]))
        takeaways.append(Takeaway("The cameras decide", f"It followed them {c12}% of the time.", {"ckpt": "12k 2k"},
                                  ["cameras"]))
    takeaways.append(Takeaway("Not overtraining", "Both checkpoints answer alike.", {"ckpt": "12k 2k"}, ["words", "cameras"]))
    assert all(abs(a - b) <= 12 for _t, a, b in rows), "the takeaway says the two checkpoints give much the same answer"
    body = core.explorer_body(fid, rows_, [Panel("all", "The destination probe", draw(WIDE), draw(PHONE_MT))], {"ckpt": "12k 2k"},
                              "all", takeaways=takeaways)
    caption = ("The destination probe of 21 October: how often Mango Rice does what each row says, on training frames, "
               "at 12,000 and at 2,000 steps (<code>src/lib/probe.ts</code>). Turn either checkpoint off with the buttons "
               "above. The two rows in bold are the finding: a changed destination in the command is mostly ignored, and "
               "swapped camera images are mostly followed. Both bars are Mango Rice, a π0.5 model, in blue; the paler one "
               "is the earlier checkpoint.")
    return Drawn(body, caption, "The destination probe of 21 October")


# ── 2. Why the picture gave the destination away ──────────────────────────────────────────
@figure(2, "training", "sittings", [TRAINING])
def sittings(data: core.Data) -> Drawn:
    says(data, TRAINING, "were recorded one destination per sitting, with the bin and the light changing between sittings")
    says(data, TRAINING, "in the newer demonstrations one layout is recorded three times, to three different destinations, so "
                         "only the command can tell them apart")
    title = "One destination per sitting, against one layout recorded to three destinations"

    def scene(x, y, w, h, light, bin_left, sid):
        out = [rect(x, y, w, h, core.BG, LINE, 1.5, rx=8),
               rect(x, y, w, h, INK, rx=8, extra=f' fill-opacity="{light}"')]
        rw = w * 0.26
        for k, rx_ in enumerate((x + w * 0.1, x + w * 0.64)):
            out.append(rect(rx_, y + h * 0.42, rw, h * 0.2, "none", SUB, 1.5, rx=3))
            for j in range(6):
                out.append(f'<circle cx="{rx_ + rw * (j + 0.5) / 6:.1f}" cy="{y + h * 0.52:.1f}" r="{h * 0.045:.1f}" fill="{SUB}"/>')
        out.append(rect(x + w * bin_left, y + h * 0.72, w * 0.14, h * 0.18, "none", DIM, 1.5, rx=3))
        return "".join(out)

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"fig-sittings-{size.variant}"
        mid = f"{sid}-arrow"
        body = [core.schematic(size)]
        col_w = (size.w - 2 * pad - 60) / 2 if wide else size.w - 2 * pad
        sw, sh = (190, 110) if wide else (140, 84)
        alen = 70 if wide else 46
        # Left: the first 100, one destination per sitting.
        x, y = pad, pad + s * 2.2
        marks, y = mp.note(x, y, "The first 100: one destination per sitting", col_w - 120 if not wide else col_w - 140, size, INK)
        body.append(marks)
        y += s * 0.2
        for i, (light, bin_left, dest) in enumerate(((0.10, 0.43, "one destination"), (0.03, 0.74, "another one"), (0.16, 0.12, "a third"))):
            body.append(scene(x, y, sw, sh, light, bin_left, sid))
            body.append(t(x + 10, y + s * 1.1, f"sitting {i + 1}", s, SUB))
            ax = x + sw + 12
            body.append(mp.arrow(ax, y + sh / 2, ax + alen, y + sh / 2, mid))
            body.append(t(ax + alen + 12, y + sh / 2 + s * 0.35, dest, s, BLUE, weight=600))
            y += sh + s * 0.9
        left_bottom = y
        marks, y = mp.note(x, y + s * 0.4, "Each sitting had one destination, every time; the light and the bin give away the "
                           "sitting, and the sitting the destination.",
                        col_w, size, SUB)
        body.append(marks)
        left_bottom = y
        # Right: the 220, one layout to three destinations.
        if wide:
            x, y = pad + col_w + 60, pad + s * 2.2
            body.append(line(x - 30, pad + s * 1.2, x - 30, left_bottom, LINE, 1))
        else:
            y = left_bottom + s * 1.4
            body.append(line(pad, y - s * 0.8, size.w - pad, y - s * 0.8, LINE, 1))
            x = pad
            y += s * 0.6
        marks, y = mp.note(x, y, "The newer demonstrations: one layout recorded three times", col_w - (0 if wide else 0), size, INK)
        body.append(marks)
        y += s * 0.2
        cy = y + sh * 1.2
        body.append(scene(x, cy - sh / 2, sw, sh, 0.08, 0.43, sid))
        for j, (words, dest) in enumerate((("command 1", "destination 1"), ("command 2", "destination 2"),
                                           ("command 3", "destination 3"))):
            ty = cy + (j - 1) * sh * 0.8
            ax = x + sw + 12
            body.append(mp.arrow(ax, cy, ax + alen, ty, mid))
            if wide:
                body.append(t(ax + alen + 10, ty + s * 0.35, f"{words} → {dest}", s, BLUE, weight=600))
                mp.fit(f"{words} → {dest}", size.w - pad - (ax + alen + 10), s, 600)
            else:   # two lines on a phone
                body.append(t(ax + alen + 10, ty - s * 0.3, words, s, SUB))
                body.append(t(ax + alen + 10, ty + s * 0.95, f"→ {dest}", s, BLUE, weight=600))
                mp.fit(f"→ {dest}", size.w - pad - (ax + alen + 10), s, 600)
        y = cy + sh * 1.3
        marks, y = mp.note(x, y, "Same picture, three destinations: only the command can tell them apart.", col_w, size, SUB)
        body.append(marks)
        bottom = max(y, left_bottom) if wide else y
        desc = ("A schematic. Left: the first 100 demonstrations were recorded one destination per sitting, with the light and "
                "the bin changing between sittings, so the picture names the sitting and the sitting the destination. Right: "
                "in the newer demonstrations one layout is recorded three times, to three destinations, so only the command "
                "tells them apart.")
        return core.svg(sid, size, bottom + pad * 0.5, title, desc, body, mp.arrow_marker(mid))

    caption = ("Why the first models read the destination off the picture, as a schematic: the sittings, their light and "
               "bin are drawn to show the mechanism, not the real ones, and no slot is named. Left, the first 100 demonstrations, "
               "one destination per sitting; right, the newer demonstrations, where one layout is recorded to three "
               "destinations. Blue marks where the vial goes.")
    return Drawn(core.static_body(Panel("all", title, draw(WIDE), draw(PHONE_MT))), caption, title)


# ── 3. The offline gate of Mango Rice, checkpoint by checkpoint ───────────────────────────
CHECKS = [("go", "Leaves home"), ("source", "Reach follows the source"), ("roles", "Binds the two numbers"),
          ("dest", "Reads the destination")]


def gate_cell(c: dict, check: str) -> tuple[str, bool]:
    if check == "go":
        return f"{c['go_ok']}/{c['go_of']}", c["go_ok"] == c["go_of"]
    if check == "dest":
        return f"{c['dest_frames']}/{c['dest_of']}", c["dest"]
    return ("pass" if c[check] else "fail"), c[check]


@figure(3, "training", "gate", ["gate.json"])
def gate(data: core.Data) -> Drawn:
    g = data.json("gate.json")
    cps = g["checkpoints"]
    assert [c["step"] for c in cps] == list(range(1000, 13000, 1000))
    rec = g["recorded_pan"]
    fid = "fig-gate"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        # The matrix: one column per checkpoint, one row per check.
        lab_w = 300 if wide else 0
        x0 = pad + lab_w
        cw = (size.w - pad - x0) / len(cps)
        y = pad + s
        if not wide:
            marks, y = mp.note(pad, y, "Each column a checkpoint, 1k to 12k; click one", size.w - 2 * pad, size, SUB)
            body.append(marks)
        for i, c in enumerate(cps):
            body.append(t(x0 + cw * (i + 0.5), y, kstep(c["step"]), s * (1 if wide else 0.9), INK, "middle", mono=True))
        y += s * 0.6
        ch = s * 1.7
        top = y
        cell_tops = []
        for check, label in CHECKS:
            if wide:
                body.append(t(pad, y + ch * 0.68, label, s, SUB))
            else:
                body.append(t(pad, y + s * 0.95, label, s, SUB))
                y += s * 1.3
            cell_tops.append(y)
            for i, c in enumerate(cps):
                text, ok = gate_cell(c, check)
                cx = x0 + cw * i + 3
                col = BLUE if ok else mp.ALERT
                fill = rect(cx, y + 2, cw - 6, ch - 4, col if ok else "none", col, 1.5, rx=4,
                            extra=' fill-opacity="0.22"' if ok else "")
                lbl = text if wide or check in ("go", "dest") else ("✓" if ok else "✗")
                fs = s if wide else s * 0.9
                body.append(f'<g><title>{kstep(c["step"])}, {esc(label.lower())}: {esc(text)}</title>{fill}'
                            f'{t(cx + (cw - 6) / 2, y + ch * 0.68, lbl if wide else lbl.split("/")[0], fs, col, "middle", 600, mono=not wide)}</g>')
            y += ch + 4
        bottom = y
        cell_tops.append(None)
        for i, c in enumerate(cps):
            hit = rect(x0 + cw * i, top - s * 1.6, cw, bottom - top + s * 1.6, "transparent")
            body.append(core.clickable(hit, {"ckpt": str(c["step"])}, f"Show checkpoint {kstep(c['step'])}"))
            if wide:
                ring = rect(x0 + cw * i + 1, top - s * 1.5, cw - 2, bottom - top + s * 1.5, "none", INK, 2.5, rx=6)
            else:   # on a phone the labels run across the columns: ring the header and each cell instead
                ring = rect(x0 + cw * i + 1, top - s * 1.55, cw - 2, s * 1.4, "none", INK, 2.5, rx=4)
                ring += "".join(rect(x0 + cw * i + 1, ct, cw - 2, ch, "none", INK, 2.5, rx=5) for ct in cell_tops[:-1])
            body.append(core.layer("ckpt", str(c["step"]), ring, c["step"] == 12000))
        y = bottom + s * 1.4
        # The picked checkpoint: predicted shoulder angle for source slots 1, 3 and 6, beside the demonstrations'.
        dx0 = pad + (300 if wide else 80)
        dx1 = size.w - pad - 60
        if not wide:
            leg, y = Legend([(lambda x, b, s_: rect(x, b - s_ * 0.8, s_ * 1.4, s_ * 0.8, BLUE, rx=2), "predicted"),
                             (lambda x, b, s_: rect(x, b - s_ * 0.8, s_ * 1.4, s_ * 0.8, DIM, rx=2), "demonstrations")]).draw(size, y)
            body.append(leg)
            y += s * 0.6
        for c in cps:
            out = []
            hy = y
            for ln in core.wrap_text(f"At {kstep(c['step'])}: predicted shoulder angle, in degrees", size.w - 2 * pad, s):
                out.append(t(pad, hy + s * 0.9, ln, s, INK, weight=650))
                hy += s * 1.3
            yy = hy + s * 0.6
            for slot in ("1", "3", "6"):
                for label, v, col, op in ((f"slot {slot}, predicted", c["pan"][slot], BLUE, ""),
                                          (f"slot {slot}, demonstrations", rec[slot], DIM, "")):
                    yy += s * 0.25
                    if wide:
                        out.append(t(pad, yy + s * 0.85, label, s, SUB))
                    elif col == BLUE:
                        out.append(t(pad, yy + s * 1.4, f"slot {slot}", s, SUB))
                    w = (dx1 - dx0) * v / 40
                    out.append(rect(dx0, yy, max(w, 2), s * 0.95, col, rx=2))
                    out.append(t(dx0 + w + 8, yy + s * 0.85, f"{v}°", s, INK, mono=True))
                    yy += s * 1.2
                yy += s * 0.35
            errs = f"Insertion error {num(c['insertion_err'])}°, gripper error {num(c['gripper_err'])}°."
            for ln in core.wrap_text(errs, size.w - 2 * pad, s):
                yy += s * 1.35
                out.append(t(pad, yy, ln, s, INK))
            yy += s * 0.6
            body.append(core.layer("ckpt", str(c["step"]), "".join(out), c["step"] == 12000))
            bottom = max(bottom, yy)
        y = bottom + s * 1.0
        marks, y = mp.note(pad, y, "The angles are rounded to whole degrees; the source check used the unrounded ones, so a "
                        "spread of 15 can pass or fail.", size.w - 2 * pad, size, DIM)
        body.append(marks)
        desc = ("The offline gate of Mango Rice at each checkpoint from 1k to 12k: leaves home on 9 of 9 frames at every "
                "checkpoint; reach follows the source at " + ", ".join(kstep(c["step"]) for c in cps if c["source"]) +
                "; never binds the two numbers; reads the destination on 0 of 7 frames at every checkpoint. Below, the picked "
                "checkpoint's predicted shoulder angle for source slots 1, 3 and 6 beside the demonstrations' "
                f"{rec['1']}, {rec['3']} and {rec['6']} degrees.")
        return core.svg(sid, size, y + pad * 0.4, "The offline gate of Mango Rice, checkpoint by checkpoint", desc, body)

    rows = [Row("ckpt", "Checkpoint", [Option(str(c["step"]), kstep(c["step"])) for c in cps])]
    src = [c["step"] for c in cps if c["source"]]
    takeaways = []
    if premise(src == [2000] + list(range(5000, 13000, 1000)), "the source check passes at 2k and from 5k on"):
        takeaways.append(Takeaway("Source from 5k on", "It passes at 2k, fails at 3k and 4k, then passes.", {"ckpt": "5000"},
                                  []))
    if premise(all(c["dest_frames"] == 0 for c in cps), "no destination frame passed at any checkpoint"):
        takeaways.append(Takeaway("Never the destination", f"0 of {cps[0]['dest_of']} frames at every checkpoint.",
                                  {"ckpt": "12000"}, []))
    body = core.explorer_body(fid, rows, [Panel("all", "The offline gate of Mango Rice", draw(WIDE), draw(PHONE_MT))],
                              {"ckpt": "12000"}, "all", takeaways=takeaways)
    caption = ("The offline gate of Mango Rice, one column per saved checkpoint (<code>checkpoints</code> in "
               "<code>src/data/gate.json</code>): leaves home, counted on 9 frames; reach follows the source slot; binds "
               "the two numbers of the command to their roles; reads the destination, counted on 7 frames. Filled blue "
               "cells pass, red outlines fail. Pick a checkpoint, or click its column, to see its predicted shoulder angle "
               "for source slots 1, 3 and 6 beside the demonstrations' and its two errors. On a phone a pass is ✓ and a "
               "fail ✗.")
    return Drawn(body, caption, "The offline gate of Mango Rice, checkpoint by checkpoint")


# ── 4. The errors fall; the checks do not follow ──────────────────────────────────────────
@figure(4, "training", "gate-errors", ["gate.json"])
def gate_errors(data: core.Data) -> Drawn:
    cps = data.json("gate.json")["checkpoints"]
    first, last = cps[0], cps[-1]
    assert (first["insertion_err"], last["insertion_err"], first["gripper_err"], last["gripper_err"]) == (4.8, 1.4, 7.1, 1.7)
    title = "The insertion and gripper errors of Mango Rice by checkpoint, beside the source and destination checks"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"fig-gate-errors-{size.variant}"
        body = []
        leg, y = Legend([(lambda x, b, s_: line(x, b - s_ * 0.35, x + s_ * 1.5, b - s_ * 0.35, BLUE, 2.5), "insertion error"),
                         (lambda x, b, s_: line(x, b - s_ * 0.35, x + s_ * 1.5, b - s_ * 0.35, BLUE, 2.5, ' stroke-dasharray="5 4"'),
                          "gripper error")]).draw(size, pad)
        body.append(leg)
        x0, x1 = pad + (60 if wide else 44), size.w - pad - 10
        y0, y1 = y + s * 1.4, y + s * 1.4 + (260 if wide else 200)
        sx = lambda step: x0 + (step - 1000) / 11000 * (x1 - x0)
        sy = lambda v: y1 - v / 8 * (y1 - y0)
        # wide: the axis title stands right of the axis, clear of its top number
        body.append(t(x0 + 6 if wide else pad, y0 - s * 0.6, "Degrees", s, SUB))
        for v in (0, 2, 4, 6, 8):
            body.append(line(x0, sy(v), x1, sy(v), LINE, 1))
            body.append(t(x0 - 8, sy(v) + s * 0.35, str(v), s, DIM, "end", mono=True))
        for key, dash in (("insertion_err", ""), ("gripper_err", ' stroke-dasharray="7 5"')):
            pts = " ".join(f"{sx(c['step']):.1f},{sy(c[key]):.1f}" for c in cps)
            body.append(f'<polyline points="{pts}" fill="none" stroke="{BLUE}" stroke-width="2.5"{dash}/>')
            for c in cps:
                body.append(f'<circle cx="{sx(c["step"]):.1f}" cy="{sy(c[key]):.1f}" r="4" fill="{BLUE}">'
                            f'<title>{kstep(c["step"])}: {key.split("_")[0]} error {num(c[key])}°</title></circle>')
        for key, label in (("insertion_err", "insertion"), ("gripper_err", "gripper")):
            body.append(t(sx(1000) + 10, sy(first[key]) - s * 0.5, f"{num(first[key])}°", s, INK, mono=True))
        body.append(t(x1, sy(last["gripper_err"]) - s * 0.8, f"{num(last['insertion_err'])}° and {num(last['gripper_err'])}° at 12k",
                      s, INK, "end", mono=True))
        y = y1 + s * 0.4
        for c in cps:
            body.append(t(sx(c["step"]), y + s * 1.0, kstep(c["step"]), s * (1 if wide else 0.9), DIM, "middle", mono=True))
        y += s * 1.6
        # Two strips: the checks at each checkpoint.
        for check, label in (("source", "Reach follows the source"), ("dest", "Reads the destination")):
            y += s * 1.3
            body.append(t(pad, y, label, s, SUB))
            y += s * 0.4
            for c in cps:
                ok = c[check]
                col = BLUE if ok else mp.ALERT
                cw = (x1 - x0) / 11 * 0.7
                body.append(f'<g><title>{kstep(c["step"])}: {"passes" if ok else "fails"}</title>'
                            f'{rect(sx(c["step"]) - cw / 2, y, cw, s * 0.9, col if ok else "none", col, 1.5, rx=3)}</g>')
            y += s * 1.3
        marks, y = mp.note(pad, y + s * 0.6, "Filled: the check passes; red outline: it fails.", size.w - 2 * pad, size, DIM)
        body.append(marks)
        desc = ("Insertion error falls from " + f"{num(first['insertion_err'])}° at 1k to {num(last['insertion_err'])}° at 12k "
                f"and gripper error from {num(first['gripper_err'])}° to {num(last['gripper_err'])}°; the source check passes "
                "at 2k and from 5k on, and the destination check fails at every checkpoint.")
        return core.svg(sid, size, y + pad * 0.4, title, desc, body)

    caption = ("The two errors of the offline gate, in degrees between the predicted and the recorded motion while placing, "
               "on 15 demonstrations: they fall steadily from 1k to 12k steps. Below them the source and destination checks "
               "at the same checkpoints: the checks do not move with the error.")
    return Drawn(core.static_body(Panel("all", title, draw(core.wide(820)), draw(PHONE_MT))), caption, title)


# ── 5. What the wider scale did to a gripper command ──────────────────────────────────────
@figure(5, "training", "commands", [TRAINING])
def commands(data: core.Data) -> Drawn:
    says(data, TRAINING, "a command Mango Rice meant as 5.0° became 6.8°, 8.0° became 10.9° (\"a grip becomes a loose hold\"), "
                         "12.0° became 16.3°")
    pairs = [(5.0, 6.8), (8.0, 10.9), (12.0, 16.3)]
    title = "Gripper commands Mango Rice meant, and what they became with the merged data's scale"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"fig-commands-{size.variant}"
        body = []
        body.append(t(pad, pad + s, "A gripper command, in degrees", s, SUB))
        y0, y1 = pad + s * 2.6, pad + s * 2.6 + 260
        xa, xb = (pad + 130, size.w - pad - 130) if wide else (pad + 90, size.w - pad - 90)
        sy = lambda v: y1 - v / 18 * (y1 - y0)
        for v in (0, 5, 10, 15):
            body.append(line(pad + 40, sy(v), size.w - pad, sy(v), LINE, 1))
            body.append(t(pad + 30, sy(v) + s * 0.35, str(v), s, DIM, "end", mono=True))
        for a, b in pairs:
            body.append(line(xa, sy(a), xb, sy(b), mp.ALERT, 2.5))
            body.append(f'<circle cx="{xa}" cy="{sy(a):.1f}" r="6" fill="{BLUE}"/><circle cx="{xb}" cy="{sy(b):.1f}" r="6" fill="{mp.ALERT}"/>')
            body.append(t(xa - 12, sy(a) + s * 0.35, f"{a:.1f}", s, BLUE, "end", 600, mono=True))
            body.append(t(xb + 12, sy(b) + s * 0.35, f"{b:.1f}", s, mp.ALERT, weight=600, mono=True))
        body.append(t(xa, y1 + s * 1.5, "meant", s, BLUE, "middle", 600))
        body.append(t(xb, y1 + s * 1.5, "became", s, mp.ALERT, "middle", 600))
        y = y1 + s * 3.0
        marks, y = mp.note(pad, y, "“A grip becomes a loose hold”: on the arm, “failed pickup (but not missed)”.",
                        size.w - 2 * pad, size, SUB)
        body.append(marks)
        desc = "; ".join(f"{a:.1f}° became {b:.1f}°" for a, b in pairs) + "."
        return core.svg(sid, size, y + pad * 0.4, title, desc, body)

    caption = ("Three gripper commands Mango Rice meant and what they became once the merged data's wider gripper range "
               "scaled them, as the 4 Nov Lab note gives them. Blue is what the π0.5 model meant; red, the problem, what "
               "reached the arm.")
    # 600 units: it stands beside Figure 6 in a pair (.vs-pair in the page)
    return Drawn(core.static_body(Panel("all", title, draw(core.wide(600)), draw(PHONE_MT))), caption, title)


# ── 6. Three versions of one checkpoint ───────────────────────────────────────────────────
VERSIONS = [("lassi", "Mango Lassi", "as trained", 50.8, 31.5, 60, 21, 35, "varied tasks"),
            ("chutney", "Mango Chutney", "only the gripper set back", 37.4, 31.5, 0, 0, 4, "Mango Sorbet's hard cases"),
            ("sorbet", "Mango Sorbet", "both grasp joints set back", 37.4, 43.2, 90, 9, 10, "varied tasks")]
RIGHT = {"gripper": 37.4, "wrist_flex": 43.2}


@figure(6, "training", "grasp", [TRAINING])
def grasp(data: core.Data) -> Drawn:
    for _k, name, _w, gq, wq, p, k, n, cases in VERSIONS:
        gok = "right" if gq == RIGHT["gripper"] else "wrong"
        wok = "right" if wq == RIGHT["wrist_flex"] else "wrong"
        says(data, TRAINING, f"| {gq} ({gok}) | {wq} ({wok}) | {p}% ({k} of {n}, {cases}) |")
    fid = "fig-grasp"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        x0 = pad + (text_width("wrist_flex q99", s, mono=True) + 14 if wide else 0)
        x1 = size.w - pad - 100
        y = pad
        last = y
        for key, name, what, gq, wq, p, k, n, cases in VERSIONS:
            out = [t(pad, y + size.head, f"{name}: {what}", size.head, BLUE, weight=650)]
            yy = y + size.head + s * 0.8
            for joint, v in (("gripper", gq), ("wrist_flex", wq)):
                ok = v == RIGHT[joint]
                if wide:
                    yy += s * 0.5
                    out.append(t(pad, yy + s * 0.95, f"{joint} q99", s, SUB, mono=True))
                else:
                    yy += s * 1.4
                    out.append(t(pad, yy, f"{joint} q99", s, SUB, mono=True))
                    yy += s * 0.4
                w = (x1 - x0) * v / 55
                col = BLUE if ok else mp.ALERT
                out.append(rect(x0, yy, w, s * 1.15, col, rx=2))
                ref = x0 + (x1 - x0) * RIGHT[joint] / 55
                out.append(line(ref, yy - 5, ref, yy + s * 1.15 + 5, INK, 2, ' stroke-dasharray="3 3"'))
                out.append(t(x0 + w + 8, yy + s * 0.95, f"{v}° {'right' if ok else 'wrong'}", s, col, weight=600))
                yy += s * 1.5
            yy += s * 0.9
            out.append(t(pad, yy + s * 0.2 if wide else yy, "Grasp" if wide else "Grasp, on its own rollouts", s, INK,
                         weight=600))
            if not wide:
                yy += s * 0.5
            gy = yy - s * 0.8 if wide else yy
            out.append(rect(x0, gy, x1 - x0, s * 1.15, "none", LINE, 1.5, rx=2))
            if k:
                out.append(rect(x0, gy, (x1 - x0) * k / n, s * 1.15, BLUE, rx=2))
            out.append(t(x1 + 8, gy + s * 0.95, f"{k} of {n}", s, INK, mono=True))
            yy = gy + s * 1.6
            for ln in core.wrap_text(f"{p}%, on {cases}." if not wide else f"{p}% of its own rollouts, on {cases}.",
                                     size.w - pad - (x0 if wide else pad), s):
                yy += s * 1.2
                out.append(t(x0 if wide else pad, yy, ln, s, SUB))
            body.append(core.layer("version", key, "".join(out), key == "lassi"))
            last = max(last, yy) if wide else yy   # wide: below the tallest version
        marks, yb = mp.note(pad, last + s * (1.5 if wide else 1.6), "Dashed line: Mango Rice's own value, which the patch writes back.",
                         size.w - 2 * pad, size, DIM)
        body.append(marks)
        desc = "; ".join(f"{name}, {what}: gripper q99 {gq}, wrist_flex q99 {wq}, grasp {k} of {n} ({p}%)"
                         for _k, name, what, gq, wq, p, k, n, _c in VERSIONS) + "."
        return core.svg(sid, size, yb + pad * 0.4, "The grasp of three versions of one checkpoint", desc, body)

    rows = [Row("version", "Version", [Option(k, f"{name}") for k, name, *_ in VERSIONS])]
    takeaways = [Takeaway("Both joints must go back", "The gripper alone made it worse, 0 of 4.", {"version": "chutney"}, []),
                 Takeaway("The fix", "Both joints set back: 9 of 10.", {"version": "sorbet"}, [])]
    # 600 units: it stands beside Figure 5 in a pair (.vs-pair in the page)
    body = core.explorer_body(fid, rows, [Panel("all", "Three versions of one checkpoint", draw(core.wide(600)), draw(PHONE_MT))],
                              {"version": "lassi"}, "all", takeaways=takeaways)
    caption = ("Mango Lassi's weights with three sets of joint ranges, 4 November: as trained, the gripper alone set back "
               "(Mango Chutney), both grasp joints set back (Mango Sorbet). The top of each joint's range, red where it is "
               "wrong, and how often it grasped, as the 4 Nov Lab note counts it.")
    return Drawn(body, caption, "The grasp of three versions of one checkpoint")


# ── 7. The two retrains on the cluster ────────────────────────────────────────────────────
@figure(7, "training", "cluster", [TRAINING])
def cluster(data: core.Data) -> Drawn:
    says(data, TRAINING, "| B (Mango Pudding) | the 12k checkpoint of the earlier 100-demonstration run (Mango Rice) | 1e-5 | "
                         "Fri 6 Nov, 13:41 | Sat 7 Nov, 11:18 |")
    says(data, TRAINING, "| A (Plain Bagel) | the public `pi05_base` | 2.5e-5 | Sat 7 Nov, 01:34 | Sat 7 Nov, 23:10 |")
    says(data, TRAINING, "by their logs, B's second job (7 November, 00:30 to 11:18) and A's first (01:34 to 12:21) ran at the "
                         "same time for almost ten hours")
    h = lambda day, hh, mm: (day - 6) * 24 + hh + mm / 60     # hours from Fri 6 Nov 00:00
    runs = [("Mango Pudding", B_DARK, h(6, 13, 41), h(7, 11, 18), [("second job from 00:30", h(7, 0, 30))]),
            ("Plain Bagel", BLUE, h(7, 1, 34), h(7, 23, 10), [("first job to 12:21", h(7, 12, 21))])]
    title = "When the two retrains ran on the cluster, 6 and 7 November"
    stamp = lambda v: f"{['Fri', 'Sat', 'Sun'][int(v // 24)]} {int(v % 24):02d}:{round(v % 1 * 60):02d}"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"fig-cluster-{size.variant}"
        body = []
        x0, x1 = pad, size.w - pad
        t0, t1 = h(6, 12, 0), h(8, 0, 0)
        sx = lambda v: x0 + (v - t0) / (t1 - t0) * (x1 - x0)
        y = pad + s
        ticks = [(h(6, 12, 0), "Fri 12:00"), (h(7, 0, 0), "Sat 00:00"), (h(7, 12, 0), "Sat 12:00"), (h(8, 0, 0), "Sun 00:00")]
        y_top = y + s * 0.8
        for i, (v, label) in enumerate(ticks):
            if not wide and i in (0, len(ticks) - 1):   # the edges are named in the caption on a phone
                continue
            anchor = "start" if i == 0 else "end" if i == len(ticks) - 1 else "middle"
            body.append(t(sx(v), y, label, s, DIM, anchor, mono=True))
        bar_h = s * 1.6
        y = y_top + s * 0.8
        # The overlap of the two jobs the logs time, shaded behind both bars.
        ov0, ov1 = h(7, 1, 34), h(7, 11, 18)
        shade_top = y
        y_rows = []
        for name, col, a, b, marks in runs:
            y += s * 1.6
            body.append(t(sx(a), y, name, s, col, weight=650))
            y += s * 0.6
            y_rows.append(y)
            body.append(f'<g><title>{esc(name)}: {stamp(a)} to {stamp(b)}</title>{rect(sx(a), y, sx(b) - sx(a), bar_h, col, rx=4)}</g>')
            for label, v in marks:
                body.append(line(sx(v), y - 5, sx(v), y + bar_h + 5, INK, 3))
                body.append(t(sx(v), y + bar_h + s * 1.3, label, s, SUB, "middle"))
            y += bar_h + s * 1.8
        body.insert(0, rect(sx(ov0), shade_top, sx(ov1) - sx(ov0), y - shade_top, INK, rx=4, extra=' fill-opacity="0.06"'))
        for v, _l in ticks:
            body.insert(0, line(sx(v), y_top, sx(v), y, LINE, 1, ' stroke-dasharray="3 5"'))
        marks, y = mp.note(pad, y + s * 0.6, "Shaded: the two jobs that ran at the same time, almost ten hours, each on its own "
                        "A100 of 80 GB.", size.w - 2 * pad, size, SUB)
        body.append(marks)
        desc = ("Mango Pudding ran from Friday 6 November 13:41 to Saturday 11:18, its second job from 00:30; Plain Bagel from "
                "Saturday 01:34 to 23:10, its first job to 12:21. The two jobs overlapped for almost ten hours.")
        return core.svg(sid, size, y + pad * 0.4, title, desc, body)

    caption = ("The two retrains on the university cluster, each in two chained 12-hour jobs, as the 7 Nov Lab note and "
               "their logs time them, on an axis from Friday 12:00 to Sunday 00:00. A white tick marks the one handover each log dates; the other handover is not "
               "timed in the sources. Plain Bagel is in the π0.5 blue, Mango Pudding in its darker shade.")
    return Drawn(core.static_body(Panel("all", title, draw(core.wide(840)), draw(PHONE_MT))), caption, title)


def record_table(data: core.Data, path: str, header: str) -> list[list[str]]:
    """The rows of the Markdown table that starts with `header` in a record, as cells."""
    lines = data.text(path).splitlines()
    i = lines.index(header)
    rows = []
    for ln in lines[i + 2:]:
        if not ln.startswith("|"):
            break
        rows.append([c.strip() for c in ln.strip().strip("|").split("|")])
    return rows


def plain(cell: str) -> str:
    """A record's table cell as page text: code marks and links dropped."""
    cell = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", cell)
    return cell.replace("`", "")


# ── 8. Time and memory of each run ────────────────────────────────────────────────────────
@figure(8, "training", "run-facts", ["training.json", TRAINING])
def run_facts(data: core.Data) -> Drawn:
    runs = data.json("training.json")["runs"]
    hw = {r[1].strip("`"): r for r in record_table(data, TRAINING, "| Model | Run id | Hardware | Dates |")}
    assert set(hw) == {r["id"] for r in runs}, "the record's hardware table names other runs than training.json"
    fid = "fig-run-facts"
    measures = [("hours", "Training hours", "h"), ("step_s", "Seconds a step", "s"), ("mem_gb", "Peak GPU memory", "GB")]

    def hardware(run):
        cell = re.sub(r" \(.*", "", hw[run["id"]][2]).split(":")[0]
        cap = 80 if "A100 80 GB" in cell else 96 if "RTX PRO 6000" in cell else None
        return cell, cap

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        x0 = pad + (230 if wide else 0)
        # wide: one line a run, the hardware in a column of its own at the right
        hx = size.w - pad - 346
        x1 = hx - 130 if wide else size.w - pad - 95
        y = pad
        for run in runs:
            col = core.family_color(run["model"])
            cell, cap = hardware(run)
            y += s * 0.4
            if wide:
                body.append(t(pad, y + s * 0.95, run["name"], s, col, weight=600))
                yb = y
            else:
                body.append(t(pad, y + s * 0.95, run["name"], s, col, weight=600))
                yb = y + s * 1.35
            for key, label, unit in measures:
                top = max(r[key] for r in runs) if key != "mem_gb" else 96
                v = run[key]
                w = (x1 - x0) * v / top
                lx = x0 + w + 8
                parts = [hbar(x0, yb, w, s * 1.05, col, f"{run['name']}: {num(v)} {unit}")]
                if key == "mem_gb" and cap:
                    cx = x0 + (x1 - x0) * cap / top
                    parts.append(line(cx, yb - 4, cx, yb + s * 1.05 + 4, INK, 2, ' stroke-dasharray="3 3"'))
                    if cx - lx < text_width(f"{num(v)} {unit}", s, mono=True) + 8:
                        lx = cx + 8
                parts.append(t(lx, yb + s * 0.88, f"{num(v)} {unit}", s, INK, mono=True))
                body.append(core.layer("show", key, "".join(parts), key == "hours"))
            if wide:
                hl = core.wrap_text(cell, size.w - pad - hx, s)
                for j, ln in enumerate(hl):
                    body.append(t(hx, yb + s * 0.88 + j * s * 1.25, ln, s, SUB))
                y = yb + s * 1.05 + (len(hl) - 1) * s * 1.25 + s * 0.35
                continue
            y = yb + s * 1.3
            for ln in core.wrap_text(cell, size.w - 2 * pad - (x0 - pad if wide else 0), s):
                body.append(t(x0 if wide else pad, y + s * 0.95, ln, s, SUB))
                y += s * 1.25
            y += s * 0.5
        marks, y = mp.note(pad, y + s * (1.3 if wide else 1.2), "Peak GPU memory: the dashed line is the card's own memory, 80 GB on an A100 "
                           "and 96 GB on the RTX PRO 6000.", size.w - 2 * pad, size, DIM)
        body.append(marks)
        desc = "; ".join(f"{r['name']}: {num(r['hours'])} h, {num(r['step_s'])} s a step, {num(r['mem_gb'])} GB at the peak, on "
                         f"{hardware(r)[0]}" for r in runs) + "."
        return core.svg(sid, size, y + pad * 0.4, "Time and memory of each run with a training log", desc, body)

    rows = [Row("show", "Show", [Option(k, label) for k, label, _u in measures])]
    by = {r["name"]: r for r in runs}
    apple, bagel = by["Isaac Apple"], by["Plain Bagel"]
    takeaways = []
    if premise(apple["mem_gb"] > 85 and max(r["hours"] for r in runs) == apple["hours"],
               "Isaac Apple is the longest run and fills most of its GPU"):
        takeaways.append(Takeaway("The longest and fullest", f"Isaac Apple: {num(apple['hours'])} h, {num(apple['mem_gb'])} GB "
                                  "of 96.",
                                  {"show": "mem_gb"}, []))
    if premise(bagel["step_s"] == by["Mango Pudding"]["step_s"], "the two cluster runs took the same time a step"):
        takeaways.append(Takeaway("The cluster's pace", f"Each {num(bagel['step_s'])} s a step, side by side.", {"show": "step_s"}, []))
    body = core.explorer_body(fid, rows, [Panel("all", "Time and memory of each run", draw(WIDE), draw(PHONE_MT))],
                              {"show": "hours"}, "all", takeaways=takeaways)
    caption = ("The nine runs with a training log: wall time over all the run's logs, the median time a step and the largest "
               "logged GPU memory (<code>hours</code>, <code>step_s</code> and <code>mem_gb</code> in "
               "<code>src/data/training.json</code>), with the hardware each ran on as the record gives it. Pick what to "
               "show. The colour names the family: blue π0.5, violet Isaac 0.5, orange FLUX 3 Action.")
    return Drawn(body, caption, "Time and memory of each run with a training log")


# ── 9. probe_shortcut on the two cluster retrains ─────────────────────────────────────────
@figure(9, "training", "shortcut", [TRAINING])
def shortcut(data: core.Data) -> Drawn:
    rows = record_table(data, TRAINING, "| Condition | B (Mango Pudding) | A (Plain Bagel) |")
    assert [r[0] for r in rows] == ["prompt → other destination", "no prompt", "4 scene cameras swapped",
                                    "all 5 cameras swapped", "source: other vial named (start frame)"]
    rng = lambda c: tuple(int(x) for x in re.fullmatch(r"(\d+)–(\d+)%", c).groups())
    conds = [(r[0], rng(r[2]), rng(r[1])) for r in rows]     # (condition, Plain Bagel, Mango Pudding)
    fid = "fig-shortcut"
    label = {"prompt → other destination": "Prompt names another destination", "no prompt": "No prompt",
             "4 scene cameras swapped": "4 scene cameras swapped", "all 5 cameras swapped": "All 5 cameras swapped",
             "source: other vial named (start frame)": "Source: another vial named, at the start frame"}

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        leg, y = Legend([(lambda x, b, s_: rect(x, b - s_ * 0.8, s_ * 1.4, s_ * 0.8, BLUE, rx=2), "Plain Bagel"),
                         (lambda x, b, s_: rect(x, b - s_ * 0.8, s_ * 1.4, s_ * 0.8, B_DARK, rx=2), "Mango Pudding")]).draw(size, pad)
        body.append(leg)
        x0 = pad + (380 if wide else 0)
        x1 = size.w - pad - (95 if wide else 90)
        sx = lambda v: x0 + (x1 - x0) * v / 100
        y += s * 0.6
        top0 = y
        for cond, a, b in conds:
            y += s * 0.6
            if wide:
                body.append(t(pad, y + s * 1.5, label[cond], s, INK))
                yb = y
            else:
                body.append(t(pad, y + s * 0.9, label[cond], s, INK))
                yb = y + s * 1.4
            body.append(line(x0, yb + s * 1.3, x1, yb + s * 1.3, LINE, 1))
            for key, (lo, hi), col, dy in (("bagel", a, BLUE, 0), ("pudding", b, B_DARK, s * 1.4)):
                name = "Plain Bagel" if key == "bagel" else "Mango Pudding"
                marks = (hbar(sx(lo), yb + dy, max(sx(hi) - sx(lo), 6), s * 1.0, col, f"{name}, {cond}: {lo}–{hi}%")
                         + t(sx(hi) + 10, yb + dy + s * 0.85, f"{lo}–{hi}%", s, col, weight=600, mono=True))
                body.append(core.layer("model", key, marks, True))
            if cond == "4 scene cameras swapped":
                body.append(core.highlight("scene", pad - 8, y - s * 0.3, size.w - 2 * pad + 16, yb + s * 2.6 - y + s * 0.6))
            if cond == "prompt → other destination":
                body.append(core.highlight("prompt", pad - 8, y - s * 0.3, size.w - 2 * pad + 16, yb + s * 2.6 - y + s * 0.6))
            y = yb + s * 2.6
        for v in (0, 50, 100):
            body.append(line(sx(v), top0, sx(v), y, LINE, 1, ' stroke-dasharray="3 5"'))
            body.append(t(sx(v), y + s * 1.2, f"{v}%", s, DIM, "middle", mono=True))
        y += s * 2.4
        marks, y = mp.note(pad, y + s * 0.6, "Each bar runs from the lowest to the highest share over checkpoints 8,000 and "
                           "10,000 to 16,000.", size.w - 2 * pad, size, DIM)
        body.append(marks)
        desc = "; ".join(f"{label[c]}: Plain Bagel {a[0]}–{a[1]}%, Mango Pudding {b[0]}–{b[1]}%" for c, a, b in conds) + "."
        return core.svg(sid, size, y + pad * 0.4, "probe_shortcut on the two cluster retrains", desc, body)

    rows_ = [Row("model", "Model", [Option("bagel", "Plain Bagel", color=BLUE, default=True),
                                    Option("pudding", "Mango Pudding", color=B_DARK, default=True)], multi=True)]
    (_c, pa, pb), (_c3, sa, sb) = conds[0], conds[2]
    takeaways = []
    if premise(pa == pb and pa[1] < 50, "neither retrain follows a changed destination prompt mid-carry"):
        takeaways.append(Takeaway("Neither follows the prompt", f"Both follow it {pa[0]}–{pa[1]}% of the time.",
                                  {"model": "bagel pudding"}, ["prompt"]))
    if premise(sa[1] < sb[0], "Plain Bagel follows swapped scene cameras less than Mango Pudding"):
        takeaways.append(Takeaway("Plain Bagel leans less on the scene", f"Swapped scene cameras: {sa[0]}–{sa[1]}% against "
                                  f"{sb[0]}–{sb[1]}%.",
                                  {"model": "bagel pudding"}, ["scene"]))
    body = core.explorer_body(fid, rows_, [Panel("all", "probe_shortcut", draw(WIDE), draw(PHONE_MT))],
                              {"model": "bagel pudding"}, "all", takeaways=takeaways)
    caption = ("<code>probe_shortcut</code> on the two cluster retrains, from the 9 Nov Lab note: the share of frames, one "
               "second after the grasp, where the model follows the swapped episode, as a range over the checkpoints. Turn "
               "either model off with the buttons above. Plain Bagel is in the π0.5 blue, Mango Pudding in its darker "
               "shade.")
    return Drawn(body, caption, "probe_shortcut on the two cluster retrains")


# ── 10. probe_digits: destination frames, checkpoint by checkpoint ────────────────────────
@figure(10, "training", "dest-frames", [TRAINING])
def dest_frames(data: core.Data) -> Drawn:
    says(data, TRAINING, "| DEST (ordered, spread ≥ 10, on ≥ 4 of 7 frames) | fail, 0 of 7 at every checkpoint | fail, 1–2 of 7 "
                         "(2 at 8,000, 13,000, 14,000, 15,000; 1 at 10,000, 12,000, 16,000) |")
    steps = [8000] + list(range(10000, 17000, 1000))
    bagel = {8000: 2, 13000: 2, 14000: 2, 15000: 2, 10000: 1, 12000: 1, 16000: 1}
    pudding = {s_: 0 for s_ in steps}
    title = "Destination frames passed by probe_digits, checkpoint by checkpoint"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"fig-dest-frames-{size.variant}"
        body = []
        leg, y = Legend([(lambda x, b, s_: f'<circle cx="{x + s_ * 0.6:.1f}" cy="{b - s_ * 0.35:.1f}" r="{s_ * 0.4:.1f}" fill="{BLUE}"/>', "Plain Bagel"),
                         (lambda x, b, s_: rect(x + s_ * 0.2, b - s_ * 0.75, s_ * 0.8, s_ * 0.8, B_DARK), "Mango Pudding"),
                         (lambda x, b, s_: t(x + s_ * 0.6, b, "?", s_, SUB, "middle", 700), "not in the sources")]).draw(size, pad)
        body.append(leg)
        x0, x1 = pad + (90 if wide else 50), size.w - pad - 10
        y0, y1 = y + s * 1.6, y + s * 1.6 + (230 if wide else 190)
        sx = lambda st: x0 + (steps.index(st) + 0.5) / len(steps) * (x1 - x0)
        sy = lambda v: y1 - v / 7 * (y1 - y0)
        # wide: the axis title stands right of the axis, clear of its top number
        body.append(t(x0 + 6 if wide else pad, y0 - s * (0.5 if wide else 0.6), "Frames passed, of 7", s, SUB))
        for v in range(0, 8):
            body.append(line(x0, sy(v), x1, sy(v), LINE, 1))
            if v % 2 == 0 or v == 7:
                body.append(t(x0 - 8, sy(v) + s * 0.35, str(v), s, DIM, "end", mono=True))
        body.append(line(x0, sy(4), x1, sy(4), INK, 2, ' stroke-dasharray="6 5"'))
        body.append(t(x1, sy(4) - s * 0.5, "the check passes at 4", s, INK, "end"))
        r = s * 0.42
        for st in steps:
            x = sx(st)
            body.append(t(x, y1 + s * 1.4, kstep(st), s * (1 if wide else 0.9), DIM, "middle", mono=True))
            body.append(f'<g><title>Mango Pudding, {kstep(st)}: 0 of 7</title>{rect(x + r * 0.3, sy(0) - r * 1.0, r * 1.9, r * 1.9, B_DARK)}</g>')
            if st in bagel:
                body.append(f'<circle cx="{x - r * 1.2:.1f}" cy="{sy(bagel[st]):.1f}" r="{r:.1f}" fill="{BLUE}">'
                            f'<title>Plain Bagel, {kstep(st)}: {bagel[st]} of 7</title></circle>')
            else:
                body.append(t(x - r * 1.2, sy(1) + s * 0.35, "?", s, SUB, "middle", 700))
        y = y1 + s * 2.6
        marks, y = mp.note(pad, y, "Plain Bagel's count at 11,000 is not given in the 9 Nov Lab note; Mango Pudding's is 0, "
                           "as at every checkpoint.", size.w - 2 * pad, size, DIM)
        body.append(marks)
        desc = ("Plain Bagel: " + ", ".join(f"{kstep(st)} {bagel[st]} of 7" for st in steps if st in bagel) +
                "; 11k not given. Mango Pudding: 0 of 7 at every checkpoint. The check passes at 4 of 7.")
        return core.svg(sid, size, y + pad * 0.4, title, desc, body)

    caption = ("The DEST check of <code>probe_digits</code> on the two cluster retrains, from the 9 Nov Lab note: on how many "
               "of 7 frames the predicted reach, one second after the grasp, is ordered by the asked destination by at least "
               "10°. It passes at 4; neither model reaches it at any checkpoint, and Plain Bagel's larger spread on the same "
               "frames gives it one or two. Plain Bagel blue circles, Mango Pudding darker squares.")
    return Drawn(core.static_body(Panel("all", title, draw(core.wide(760)), draw(PHONE_MT))), caption, title)


# ── 12. Loss curves of one family, overlaid ───────────────────────────────────────────────
DASHES = ["", "", ' stroke-dasharray="9 5"', ' stroke-dasharray="2 5"', ' stroke-dasharray="12 4 2 4"']


def run_style(run: dict, i: int) -> tuple[str, str]:
    """The colour and dash of a run in the overlay: the family colour, Mango Pudding its darker shade."""
    color = core.run_color(run["model"], run["name"])
    dash = "" if run["name"] in ("Plain Bagel", "Mango Pudding") else DASHES[min(i, len(DASHES) - 1)] if run["model"] == "pi05" \
        else ("" if i == 0 else ' stroke-dasharray="9 5"')
    return color, dash


@figure(12, "training", "loss-overlay", ["training.json"])
def loss_overlay(data: core.Data) -> Drawn:
    runs = data.json("training.json")["runs"]
    for run in runs:
        check_run(run)
    fams = list(dict.fromkeys(r["model"] for r in runs))
    order = {"pi05": ["Plain Bagel", "Mango Pudding", "Mango Lassi", "Spicy Chicken", "Mango Rice"]}
    fam_runs = {f: [r for r in runs if r["model"] == f] for f in fams}
    fam_runs["pi05"].sort(key=lambda r: order["pi05"].index(r["name"]))
    fid = "fig-loss-overlay"

    def draw(size: Size, fam: str) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{fam}-{size.variant}"
        rs = fam_runs[fam]
        styles = {r["id"]: run_style(r, i) for i, r in enumerate(rs)}
        body = []
        items = [((lambda c, d: lambda x, b, s_: line(x, b - s_ * 0.35, x + s_ * 1.8, b - s_ * 0.35, c, 2.5, d))(*styles[r["id"]]),
                  r["name"]) for r in rs]
        leg, y = Legend(items).draw(size, pad)
        body.append(leg)
        low, high, ticks = nice_log_domain([p["loss"] for r in rs for p in r["points"]])
        xmax = max(r["steps"] for r in rs)
        x0, x1 = pad + (70 if wide else 54), size.w - pad - 10
        y0, y1 = y + s * 2.2, y + s * 2.2 + (330 if wide else 260)
        lo, hi = math.log10(low), math.log10(high)
        sx = lambda st: x0 + st / xmax * (x1 - x0)
        sy = lambda v: y1 - (math.log10(v) - lo) / (hi - lo) * (y1 - y0)
        body.append(t(pad, y0 - s * 0.9, f"{FAMILY_LOSS[fam][0].upper()}{FAMILY_LOSS[fam][1:]}, log scale", s, SUB))
        for v in ticks:
            body.append(line(x0, sy(v), x1, sy(v), LINE, 1))
            body.append(t(x0 - 8, sy(v) + s * 0.35, num(v), s, DIM, "end", mono=True))
        for st in step_ticks(xmax, 6 if wide else 4):
            body.append(t(sx(st), y1 + s * 1.45, kstep(st) if st else "0", s, DIM, "middle", mono=True))
        body.append(t(x1, y1 + s * 2.9, "training step", s, SUB, "end"))
        for r in rs:
            color, dash = styles[r["id"]]
            d = "M" + "L".join(f"{sx(p['step']):.1f} {sy(p['loss']):.1f}" for p in r["points"])
            last = r["points"][-1]
            marks = (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2.2"{dash}>'
                     f'<title>{esc(r["name"])}: {num(r["points"][0]["loss"])} at step 100, {num(last["loss"])} at step '
                     f'{grouped(last["step"])}</title></path>'
                     f'<circle cx="{sx(last["step"]):.1f}" cy="{sy(last["loss"]):.1f}" r="4" fill="{color}"/>')
            body.append(core.layer(f"{fam}runs", r["id"], marks, True))
        y = y1 + s * 3.6
        desc = "; ".join(f"{r['name']}: {num(r['points'][0]['loss'])} at step 100 to {num(r['points'][-1]['loss'])} at step "
                         f"{grouped(r['points'][-1]['step'])}" for r in rs) + "."
        return core.svg(sid, size, y + pad * 0.3, f"The {core.FAMILY_NAME[fam]} loss curves, overlaid", desc, body)

    panels = [Panel(f, f"The {core.FAMILY_NAME[f]} runs", draw(WIDE, f), draw(PHONE_MT, f)) for f in fams]
    rows = [Row("family", "Family", [Option(f, core.FAMILY_NAME[f], color=core.family_color(f)) for f in fams])]
    for f in fams:
        rows.append(Row(f"{f}runs", "Runs", [Option(r["id"], r["name"], color=run_style(r, i)[0], default=True)
                                             for i, r in enumerate(fam_runs[f])], when=f"family={f}", multi=True))
    by = {r["name"]: r for r in runs}
    end = lambda n: by[n]["points"][-1]["loss"]
    start = lambda n: by[n]["points"][0]["loss"]
    takeaways = []
    if premise(end("Plain Bagel") == end("Mango Pudding") and start("Plain Bagel") != start("Mango Pudding"),
               "Plain Bagel and Mango Pudding start apart and end at one loss"):
        takeaways.append(Takeaway("Two starts, one end", f"From {num(start('Plain Bagel'))} and {num(start('Mango Pudding'))}; "
                                  f"both end at {num(end('Plain Bagel'))}.",
                                  {"family": "pi05", "pi05runs": f"{by['Plain Bagel']['id']} {by['Mango Pudding']['id']}"}, []))
    if premise(start("Mango Lassi") > 5 * end("Mango Rice"), "Mango Lassi starts far above where Mango Rice ended"):
        takeaways.append(Takeaway("New data, higher loss", f"Mango Rice ended at {num(end('Mango Rice'))}; Mango Lassi began "
                                  f"at {num(start('Mango Lassi'))}.",
                                  {"family": "pi05", "pi05runs": f"{by['Mango Rice']['id']} {by['Mango Lassi']['id']}"}, []))
    body = core.explorer_body(fid, rows, panels, {"family": "pi05", **{f"{f}runs": " ".join(r["id"] for r in fam_runs[f])
                                                                        for f in fams}}, "{family}", takeaways=takeaways)
    caption = ("The loss curves of one family on one pair of axes, the mean of every 100 steps on a logarithmic axis. Pick a "
               "family, then turn its runs on and off. Each family measures its loss in its own way, so the families have "
               "separate charts. Runs are told apart by the line: Plain Bagel solid blue, Mango Pudding solid in the darker "
               "blue, the other π0.5 runs dashed or dotted; in the Isaac and FLUX charts the first run is solid and the "
               "second dashed. A dot ends each curve.")
    return Drawn(body, caption, "Loss curves of one family, overlaid")


# ── 13. The data preparation that training depends on ────────────────────────────────────
@figure(13, "training", "data-steps", ["october.json", "registry.json", TRAINING])
def data_steps(data: core.Data) -> Drawn:
    table = {r[0]: r for r in record_table(data, TRAINING, "| Change | First used in | What it is | Why |")}
    assert list(table) == ["Idle start and end cut", "Operator-free start", "One sentence per move", "Two cameras only"]
    cov = data.json("october.json")["coverage"]
    first_trim = next(m["frames"] for m in data.json("registry.json")["models"] if m["name"] == "Pretzel One")
    assert (cov["frames"], first_trim, cov["trim_frames"]) == (58650, 42089, 46361)
    w = cov["wordings"]
    says(data, TRAINING, "Pretzel One (first trim, 42,089 frames); corrected for Pretzel Two and Mango Rice (46,361 of 58,650 frames)")
    steps = [("recorded", "The 100 demonstrations, as recorded",
              f"{grouped(cov['frames'])} frames, {w['distinct']} wordings", None),
             ("idle", "Idle start and end cut", f"{grouped(first_trim)} frames, then {grouped(cov['trim_frames'])}",
              "Idle start and end cut"),
             ("operator", "Operator-free start", "the operator taken out of the first frames", "Operator-free start"),
             ("sentence", "One sentence per move", f"{w['distinct']} wordings become {w['moves']} sentences", "One sentence per move"),
             ("cameras", "For FLUX: two cameras only", "one scene view and the wrist view", "Two cameras only")]
    fid = "fig-data-steps"
    color = ACC = mp.ACCENT

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        mid = f"{sid}-arrow"
        body = []
        x0, x1 = pad, (520 if wide else size.w - pad)
        y = pad
        for i, (key, title, sub, row) in enumerate(steps):
            if key == "cameras":
                y += s * 1.0
                body.append(t(x0, y + s * 0.3, "A separate copy, for FLUX:", s, SUB))
                y += s * 1.0
            lines = core.wrap_text(sub, x1 - x0 - 32, s)
            h = s * 3.0 + len(lines) * s * 1.3
            marks = [mp.box(x0, y, x1 - x0, h, LINE, core.BG, 2), t(x0 + 16, y + s * 1.6, title, s * 1.02, color, weight=650)]
            for j, ln in enumerate(lines):
                marks.append(t(x0 + 16, y + s * 3.0 + j * s * 1.3, ln, s, INK))
            body.append(core.clickable("".join(marks), {"step": key}, f"Show the step {title}"))
            body.append(core.layer("step", key, mp.picked_ring(x0, y, x1 - x0, h), key == "idle"))
            y += h
            if key in ("recorded", "idle", "operator"):
                body.append(mp.arrow(x0 + 34, y + 4, x0 + 34, y + s * 2.0 - 4, mid))
                y += s * 2.0
        chain_bottom = y
        if wide:
            cx, cy, cw = 560, pad, size.w - pad - 560
            body.append(line(540, pad, 540, chain_bottom, LINE, 1))
        else:
            body.append(line(pad, chain_bottom + s * 0.8, size.w - pad, chain_bottom + s * 0.8, LINE, 1))
            cx, cy, cw = pad, chain_bottom + s * 2.0, size.w - 2 * pad
        bottom = chain_bottom
        for key, title, sub, row in steps:
            out = [t(cx, cy + size.head * 0.9, title, size.head * 1.05, color, weight=650)]
            yy = cy + size.head * 0.9 + s * 1.9
            if row:
                r = table[row]
                items = [("First used in", plain(r[1])), ("What it is", plain(r[2])), ("Why", plain(r[3]))]
            else:
                items = [("What it is", f"vial-sort-slots-100: {cov['episodes']} demonstrations, {grouped(cov['frames'])} "
                                        f"frames, each with its own wording"),
                         ("Trained on it", "Spicy Chicken, all of it, idle frames and the operator included")]
            from models import card_facts
            marks, yy = card_facts(cx, yy, cw, items, size, 150)
            out.extend(marks)
            body.append(core.layer("step", key, "".join(out), key == "idle"))
            bottom = max(bottom, yy)
        desc = " Then ".join(f"{title}: {sub}" for _k, title, sub, _r in steps) + "."
        return core.svg(sid, size, bottom + pad * 0.5, "The data preparation that training depends on", desc, body,
                        mp.arrow_marker(mid))

    rows = [Row("step", "Step", [Option(k, title.replace("For FLUX: ", "")) for k, title, _s, _r in steps])]
    body = core.explorer_body(fid, rows, [Panel("all", "The data preparation", draw(WIDE), draw(PHONE_MT))],
                              {"step": "idle"}, "all")
    caption = ("The changes made to the first 100 demonstrations before training, in the order they were made. Pick a step, "
               "or click or press Enter on its box, to read what it is, which run first used it and why, as the training "
               "record's table gives them. The frame counts are the data's: the recorded set and the corrected trim from "
               "<code>src/data/october.json</code>, the first trim from Pretzel One's entry in the model registry.")
    return Drawn(body, caption, "The data preparation that training depends on")


# ── 14. A single logged reading against the mean of 100 steps ─────────────────────────────
@figure(14, "training", "single-reading", ["training.json", TRAINING])
def single_reading(data: core.Data) -> Drawn:
    says(data, TRAINING, "0.249 and 0.087 are single logged readings, the first of run 1 (step 20) and the last of run 2 (step 30,000)")
    says(data, TRAINING, "| Sweet Corn's loss | `models.yaml`: 0.345 to 0.089 |")
    runs = {r["name"]: r for r in data.json("training.json")["runs"]}
    single = {"Crispy Falafel": ((20, 0.249), (30000, 0.087)), "Sweet Corn": ((20, 0.345), (10000, 0.089))}
    fid = "fig-single-reading"
    color = core.family_color("flux")

    def draw(size: Size, name: str) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{name.split()[0].lower()}-{size.variant}"
        run = runs[name]
        pts = run["points"]
        body = []
        leg, y = Legend([(lambda x, b, s_: line(x, b - s_ * 0.35, x + s_ * 1.8, b - s_ * 0.35, color, 2.2), "mean of each 100 steps"),
                         (lambda x, b, s_: f'<path d="M{x + s_ * 0.8:.1f} {b - s_ * 0.9:.1f}l{s_ * 0.55:.1f} {s_ * 0.55:.1f}'
                                           f'l{-s_ * 0.55:.1f} {s_ * 0.55:.1f}l{-s_ * 0.55:.1f} {-s_ * 0.55:.1f}z" fill="none" '
                                           f'stroke="{INK}" stroke-width="2"/>', "one logged reading, models.yaml")]).draw(size, pad)
        body.append(leg)
        vals = [p["loss"] for p in pts] + [v for _s, v in single[name]]
        low, high, ticks = nice_log_domain(vals)
        x0, x1 = pad + (70 if wide else 54), size.w - pad - (150 if wide else 20)
        y0, y1 = y + s * 2.2, y + s * 2.2 + (280 if wide else 220)
        lo, hi = math.log10(low), math.log10(high)
        sx = lambda st: x0 + st / run["steps"] * (x1 - x0)
        sy = lambda v: y1 - (math.log10(v) - lo) / (hi - lo) * (y1 - y0)
        body.append(t(pad, y0 - s * 0.9, "Loss of video and action, log scale", s, SUB))
        for v in ticks:
            body.append(line(x0, sy(v), x1, sy(v), LINE, 1))
            body.append(t(x0 - 8, sy(v) + s * 0.35, num(v), s, DIM, "end", mono=True))
        for st in step_ticks(run["steps"], 6 if wide else 4):
            body.append(t(sx(st), y1 + s * 1.45, kstep(st) if st else "0", s, DIM, "middle", mono=True))
        d = "M" + "L".join(f"{sx(p['step']):.1f} {sy(p['loss']):.1f}" for p in pts)
        body.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2.2" stroke-opacity="0.8"/>')
        first, last = pts[0], pts[-1]
        for p in (first, last):
            body.append(f'<circle cx="{sx(p["step"]):.1f}" cy="{sy(p["loss"]):.1f}" r="5" fill="{color}"/>')
        q = s * 0.55
        for st, v in single[name]:
            cx, cy = sx(st), sy(v)
            body.append(f'<path d="M{cx:.1f} {cy - q:.1f}l{q:.1f} {q:.1f}l{-q:.1f} {q:.1f}l{-q:.1f} {-q:.1f}z" fill="none" '
                        f'stroke="{INK}" stroke-width="2"><title>one reading at step {grouped(st)}: {v}</title></path>')
        # Labels: the first values to the right of the start, the last to the right of the end.
        fs, fv = single[name][0]
        body.append(t(sx(0) + 14, sy(fv) - s * 0.2, f"{fv} at step {fs}", s, INK, mono=True))
        body.append(t(sx(0) + 14, sy(first["loss"]) + s * 1.3, f"{num(first['loss'])}, mean to step 100", s, color, mono=True))
        ls_, lv = single[name][1]
        if wide:
            body.append(t(x1 + 12, sy(lv) - s * 0.5, f"{lv}", s, INK, mono=True))
            body.append(t(x1 + 12, sy(last["loss"]) + s * 1.0, f"{num(last['loss'])}, mean", s, color, mono=True))
        y = y1 + s * 2.6
        if not wide:
            marks, y = mp.note(pad, y, f"At the end: one reading {lv}, the mean {num(last['loss'])}.", size.w - 2 * pad, size, INK)
            body.append(marks)
        desc = (f"{name}'s loss as the mean of each 100 steps, from {num(first['loss'])} at step 100 to {num(last['loss'])} at "
                f"step {grouped(last['step'])}, and the two single readings models.yaml gives: {fv} at step {fs} and {lv} at "
                f"step {grouped(ls_)}.")
        return core.svg(sid, size, y + pad * 0.3, f"{name}: one reading against the mean of 100 steps", desc, body)

    panels = [Panel(n.split()[0].lower(), n, draw(core.wide(840), n), draw(PHONE_MT, n)) for n in single]
    rows = [Row("run", "Run", [Option(n.split()[0].lower(), n, color=color) for n in single])]
    body = core.explorer_body(fid, rows, panels, {"run": "crispy"}, "{run}")
    caption = ("Why two sources gave Crispy Falafel's and Sweet Corn's loss differently and both were right: "
               "<code>models.yaml</code> quotes single logged readings, the first at step 20 and the last at the end, while "
               "<code>src/data/training.json</code> keeps the mean of every 100 steps. A single early reading is higher "
               "than the mean of the first 100 steps, because the loss falls fastest there. Pick a run.")
    return Drawn(body, caption, "One logged reading against the mean of 100 steps")


# ── The page's sentences that state a number of the data ──────────────────────────────────
@claim(PAGE, "The cluster runs took {} s a step, the slowest of the π0.5 runs", ["training.json"])
def _cluster_pace(data):
    runs = {r["name"]: r for r in data.json("training.json")["runs"]}
    a, b = runs["Plain Bagel"]["step_s"], runs["Mango Pudding"]["step_s"]
    assert a == b == max(r["step_s"] for r in runs.values() if r["model"] == "pi05")
    return (num(a),)


@claim(PAGE, "the insertion error fell from {}° to {}° and the gripper error from {}° to {}° over the same checkpoints",
       ["gate.json"])
def _gate_errors(data):
    cps = data.json("gate.json")["checkpoints"]
    return num(cps[0]["insertion_err"]), num(cps[-1]["insertion_err"]), num(cps[0]["gripper_err"]), num(cps[-1]["gripper_err"])


@claim(PAGE, "it left home every time, but read the destination on {} of {} frames at every checkpoint", ["gate.json"])
def _gate_lead(data):
    cps = data.json("gate.json")["checkpoints"]
    assert all(c["go_ok"] == c["go_of"] for c in cps) and len({c["dest_frames"] for c in cps}) == 1
    return cps[0]["dest_frames"], cps[0]["dest_of"]


_NUMBER_WORDS = {8: "Eight", 9: "Nine", 10: "Ten", 11: "Eleven", 12: "Twelve"}


@claim(PAGE, "{} runs have a loss curve, and a low loss does not say how the arm behaves", ["training.json"])
def _loss_runs(data):
    return (_NUMBER_WORDS[len(data.json("training.json")["runs"])],)


@claim(PAGE, "Mango Rice's offline gate passed the source check from {} on and never read the destination", ["gate.json"])
def _source_from(data):
    cps = data.json("gate.json")["checkpoints"]
    last_fail = max(i for i, c in enumerate(cps) if not c["source"])
    assert all(c["source"] for c in cps[last_fail + 1:]) and not any(c["dest"] for c in cps)
    return (kstep(cps[last_fail + 1]["step"]),)
