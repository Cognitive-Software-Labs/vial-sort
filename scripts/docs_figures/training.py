"""Figures and claims of the Training page (docs/topics/training/index.md)."""
from __future__ import annotations

import math

import core
from core import DIM, INK, LINE, PHONE, SUB, WIDE, Drawn, Legend, Option, Panel, Row, Takeaway, Size
from core import claim, esc, family_color, figure, run_color, grouped, kstep, line, num, premise, rect, t, text_width

FAMILY_LOSS = {"pi05": "training loss", "isaac": "flow loss of the action expert", "flux": "loss of video and action"}
STAGES = (("released", "in the asked slot"), ("carried", "picked up, not in the asked slot"),
          ("no_grasp", "never picked it up"))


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
    wide = size is WIDE
    color = run_color(run["model"], run["name"])
    s, pad = size.label, size.pad
    sid = f"{fid}-{run['id']}-{size.variant}"
    body, y = [], pad
    leg, y = legend(color).draw(size, y)
    body.append(leg)
    # Heading: the run's name, then its family, loss and length.
    detail = f"{core.FAMILY_NAME[run['model']]} · {FAMILY_LOSS[run['model']]} · {grouped(run['steps'])} steps"
    y += size.head * 2.1
    body.append(t(pad, y, run["name"], size.head, INK, weight=650))
    if wide:
        body.append(t(pad + text_width(run["name"], size.head, weight=650) + 18, y, detail, s, SUB))
    else:
        for part in core.wrap(detail.split(" · "), size.w - 2 * pad, s):
            y += s * 1.5
            body.append(t(pad, y, part, s, SUB))
    # The loss chart.
    low, high, ticks = domain
    top = y + s * 3.2
    x0, x1 = (100, 640) if wide else (64, size.w - pad - 8)
    y0, y1 = top, top + (310 if wide else 230)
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
    chart_bottom = y1 + s * 3.4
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
        ay += s * 1.75
        body.append(t(ax0, ay, mode_label(r), s, INK, weight=600))
        # Counts beside the legend's own squares, then n.
        cx = ax1 - text_width(f"n = {r['takes']}", s, mono=True)
        body.append(t(ax1, ay, f"n = {r['takes']}", s, SUB, "end", mono=True))
        for kind, _label in reversed(STAGES):
            n = str(r["stages"][kind])
            cx -= text_width(n, s, mono=True) + s * 1.4
            body.append(square(kind, cx, ay - s * 0.82, s * 0.9, color))
            body.append(t(cx + s * 1.1, ay, n, s, INK, mono=True))
        ay += s * 0.6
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
        ay += math.ceil(r["takes"] / per_line) * (q + gap) + s * 0.2
    if run["robot"]:
        body.append(core.highlight("arm", ax0 - 8, arm_top, ax1 - ax0 + 16, ay - arm_top + 8))
    height = max(chart_bottom, ay + s * 1.2) + (pad if wide else pad * 0.6)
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


@figure(7, "training", "model-explorer", ["training.json"])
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
                                          for size in (WIDE, PHONE))) for r in runs]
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
            f"{by_id[bagel]['name']} and {by_id[pudding]['name']} both end at {num(end(bagel))}; on the arm "
            f"{arm(bagel)[0]} of {arm(bagel)[1]} and {arm(pudding)[0]} of {arm(pudding)[1]} ended in the asked slot.",
            {"run": bagel, "compare": pudding}, ["end", "arm"]))
    if premise(all(arm(k) for k in (apple, expert)) and end(apple) < end(expert) and arm(apple)[0] < arm(expert)[0],
               "Isaac Apple ends at a lower loss than Isaac 0.5 Expert and put fewer vials in the asked slot"):
        takeaways.append(Takeaway(
            "Lower loss, fewer vials",
            f"{by_id[apple]['name']} ends lower than {by_id[expert]['name']}, {num(end(apple))} against "
            f"{num(end(expert))}, and put {arm(apple)[0]} of {arm(apple)[1]} in the asked slot against "
            f"{arm(expert)[0]} of {arm(expert)[1]}.",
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
    caption = ("Every run with a loss curve: pick a model to see its loss every 100 steps and, beside it, each rollout "
               "scored on the arm at the checkpoints tested, one square per rollout. The loss axis is logarithmic: "
               "each gridline is a factor, not an amount. Runs of one family share both axes; the families measure "
               "their loss in different ways, so compare losses only within a family. The data keeps three decimals of "
               "the π0.5 and Isaac losses, so their low losses move in steps. <i>Compare with</i> shows a second run "
               "beside the first; a point shows its step and loss under the pointer. The loss at step "
               f"{grouped(first_steps.pop())} and at the last step of each run: {esc(ends)}.")
    return Drawn(body, caption, "Loss during training and the rollouts on the arm, run by run")


@claim("docs/topics/training/index.md", "Plain Bagel and Mango Pudding both end at a loss of {}", ["training.json"])
def both_end_at(data):
    runs = {r["name"]: r for r in data.json("training.json")["runs"]}
    a, b = (num(runs[n]["points"][-1]["loss"]) for n in ("Plain Bagel", "Mango Pudding"))
    return (a if a == b else f"{a} and {b}",)
