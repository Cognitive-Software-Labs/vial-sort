"""Figures and claims of the Evaluation page (docs/topics/evaluation/index.md).

How a model is tested on the arm and scored, drawn from the data the website reads and from the
evaluation record. Every count a figure draws is read from src/data/ and asserted; the breakdowns
the record did not give before are its "Readings of 2026-12-13 for the documentation's figures",
which the figures assert with says(). Numbers that exist only in the record, such as the rates on
the arm, are asserted against its wording.
"""
from __future__ import annotations

import collections
import math
import statistics

import core
import results
from core import BG, DIM, INK, LINE, SUB, WIDE, Drawn, Legend, Option, Panel, Row, Size, Takeaway
from core import claim, esc, family_color, figure, hatch, js_round, layer, line, premise, rect, run_color, t, text_width
from mt_parts import PHONE, arrow, arrow_marker, picked_ring
from results import HELD_OUT, MIN_PER_SLOT, PASS_MARK, RACK_SLOTS, TRAINED, default_of, lines, models_of, says, score, stage_mark

PAGE = "docs/topics/evaluation/index.md"
RECORD = "docs/topics/evaluation/evaluation.md"
VARIANTS = (WIDE, PHONE)
ACCENT, ALERT = core.P.accent, core.P.alert
STAGE_WORDS = {"released": "In the asked slot", "carried": "Picked up, not in the asked slot", "no_grasp": "Never picked it up"}


def num1(x: float) -> str:
    """One decimal, none when it is whole: num1 of src/lib/score.ts."""
    return f"{js_round(x * 10) / 10:g}"


def pc1(x: float | None) -> str:
    return "–" if x is None else f"{num1(100 * x)}%"


def rows_of(data: core.Data) -> list[dict]:
    rows = results.ordered_runs(data.json("results.json")["rows"])
    for r in rows:
        results.check_row(r, data.json("results.json")["demo_sets"])
    return rows


def row_by(data: core.Data) -> dict:
    return {r["key"]: r for r in data.json("results.json")["rows"]}


def color_of(r: dict) -> str:
    return run_color(r["family"], r["name"])


def run_picker(data: core.Data, default: str) -> tuple[list[Row], dict]:
    """The rows that pick a run: its model, then its checkpoint (as the Results page's run picker)."""
    groups = models_of(data.json("results.json")["rows"])
    models = [Option(m, runs[0]["name"], color=color_of(runs[0])) for m, runs in groups]
    ckpts = [Option(r["key"], r["short"], when=f"model={m}", default=r is default_of(runs)) for m, runs in groups for r in runs]
    d = row_by(data)[default]
    return [Row("model", "Run", models), Row("ckpt", "Checkpoint", ckpts)], {"model": d["model"], "ckpt": default}


def pick(r: dict) -> dict:
    return {"model": r["model"], "ckpt": r["key"]}


def worked(by: dict, slots: list[str]) -> tuple[list[tuple], float, float | None]:
    """workedPart of src/lib/score.ts: the slots tried, with their share in percent, the sum and the mean."""
    parts = [(s, by[s]["released"], by[s]["rollouts"], 100 * by[s]["released"] / by[s]["rollouts"])
             for s in slots if by.get(s, {}).get("rollouts")]
    total = sum(p[3] for p in parts)
    return parts, total, (total / len(parts) if parts else None)


def pooled(by: dict) -> tuple[int, int]:
    return (sum(by.get(s, {}).get("released", 0) for s in RACK_SLOTS), sum(by.get(s, {}).get("rollouts", 0) for s in RACK_SLOTS))


def shares(by: dict) -> list[tuple[str, float]]:
    return [(s, by[s]["released"] / by[s]["rollouts"]) for s in RACK_SLOTS if by.get(s, {}).get("rollouts")]


def median_share(by: dict) -> float | None:
    v = [x for _s, x in shares(by)]
    return statistics.median(v) if v else None


def score_row(r: dict) -> str:
    """The run's row of the record's table "The score of every run, worked out"."""
    by = r["by_destination"]
    sc = score(by)
    k, n = pooled(by)
    zeros = sum(1 for _s, x in shares(by) if x == 0)
    return (f"| {r['label']} | {len(shares(by))} | {pc1(sc['trained'])} | {pc1(sc['held'])} | {pc1(sc['total'])} | "
            f"{k} of {n}, {pc1(k / n) if n else '–'} | {pc1(median_share(by))} | {zeros} | {sc['short']} |")


def check_scores(data: core.Data) -> None:
    for r in rows_of(data):
        says(data, RECORD, score_row(r))


def hatch_defs(pid: str, colors) -> str:
    return "".join(hatch(f"{pid}-{c.lstrip('#')}", c) for c in sorted(set(colors)))


def hpat(pid: str, color: str) -> str:
    return f"url(#{pid}-{color.lstrip('#')})"


def run_in(body: list, x: float, y: float, label: str, text: str, width: float, s: float, color: str = INK, **kw) -> float:
    """A grey label run in before its text, both wrapped to `width`; returns the baseline of the last line."""
    k = 1.04 if kw.get("weight", 400) >= 600 else 1
    words, out, cur = text.split(" "), [], ""
    room = width - (core.text_width(label + " ", s) if label else 0)
    for wd in words:
        nxt = f"{cur} {wd}" if cur else wd
        if cur and core.text_width(nxt, s * k) > room:
            out.append(cur)
            cur, room = wd, width
        else:
            cur = nxt
    out.append(cur)
    if label:
        body.append(t(x, y, label, s, SUB))
    for i, ln in enumerate(out):
        lx = x + (core.text_width(label + " ", s) if label and i == 0 else 0)
        body.append(t(lx, y + i * s * 1.4, ln, s, color, **kw))
    return y + (len(out) - 1) * s * 1.4


# ── 1. The score, worked out on one run ────────────────────────────────────────────────────
def cell(kind: str, x, y, w, h, color: str, pid: str, held: bool) -> str:
    """One rollout's cell; opaque, so that it covers the dashed cell drawn under it for the 10 a pass needs."""
    if kind == "in":
        if held:
            return rect(x, y, w, h, core.PANEL, rx=2) + rect(x, y, w, h, hpat(pid, color), color, 1.5, rx=2,
                                                             extra=' stroke-dasharray="4 2"')
        return rect(x, y, w, h, color, rx=2)
    if kind == "out":
        return rect(x + 0.75, y + 0.75, w - 1.5, h - 1.5, core.PANEL, color, 1.5, rx=2)
    return rect(x + 0.75, y + 0.75, w - 1.5, h - 1.5, "none", DIM, 1.2, rx=2, extra=' stroke-dasharray="3 3"')


def formula_lines(r: dict) -> list[tuple[str, str]]:
    """The score worked out in words and numbers, as the website's Results page writes it."""
    by = r["by_destination"]
    sc = score(by)
    out = []
    sums = []
    for name, slots in (("Trained slots 1, 3, 6", TRAINED), ("Held-out slots 2, 4, 5", HELD_OUT)):
        parts, total, mean = worked(by, slots)
        if parts:
            c = len(parts)
            out.append((name, f"({' + '.join(num1(p[3]) for p in parts)}) ÷ {c} = {num1(total)} ÷ {c} = {num1(mean)}%"))
            sums.append((total, c))
        else:
            out.append((name, "no slot tried"))
    if sums:
        n = sum(c for _t, c in sums)
        tot = sum(tt for tt, _c in sums)
        expr = " + ".join(num1(tt) for tt, _c in sums)
        expr = f"({expr})" if len(sums) > 1 else expr
        assert abs(tot / n - 100 * sc["total"]) < 1e-9
        out.append(("Score", f"{expr} ÷ {n} = {num1(tot / n)}%, shown as {results.pct(sc['total'])}"))
    untried = [s for s in RACK_SLOTS if not by.get(s, {}).get("rollouts")]
    if untried:
        out.append(("Not tried", f"{', '.join(untried)}: left out of the mean"))
    out.append(("Verdict", f"{sc['text']}"))
    return out


@figure(1, "evaluation", "score", ["results.json", RECORD])
def score_figure(data: core.Data) -> Drawn:
    check_scores(data)
    rows = rows_of(data)
    by_key = {r["key"]: r for r in rows}
    fid = "fig-score"
    top = max(max(v["rollouts"] for v in r["by_destination"].values()) for r in rows)
    depth = max(MIN_PER_SLOT, top)
    # The wide drawing is as deep as the rack slots need; the bin, which has the most, is not drawn.
    depth_wide = max(MIN_PER_SLOT, max(r["by_destination"].get(sl, {}).get("rollouts", 0) for r in rows for sl in RACK_SLOTS))
    apple, bagel, rice = by_key["isaac-apple-26000-sync"], by_key["plain-bagel-16000-sync"], by_key["mango-rice-10000-sync"]

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad, w = size.label, size.pad, size.w
        sid = f"{fid}-{size.variant}"
        pid = f"{sid}-h"
        body = []

        def sw(kind, held=False):
            return lambda x, b, z: cell(kind, x + z * 0.1, b - z * 0.85, z * 1.2, z * 0.9, SUB, pid, held)

        leg, y = Legend([(sw("in"), "in the asked slot, trained slot", "in the slot, trained"),
                         (sw("in", True), "in the asked slot, held-out slot", "in the slot, held out"),
                         (sw("out"), "not in the asked slot", "not in it"),
                         (sw("miss"), f"missing for the {MIN_PER_SLOT} a pass needs", f"missing for {MIN_PER_SLOT}")]).draw(size, pad)
        body.append(leg)
        y += s * 0.6
        head_y = y
        # Where each slot's column stands.
        racks = [RACK_SLOTS[:6], RACK_SLOTS[6:]]
        geo = {}
        ch, gap = (12, 2.5) if wide else (11, 2.5)
        rows_deep = depth_wide if wide else depth
        grid_h = rows_deep * (ch + gap) - gap
        title_h = s * 1.1 if wide else s * 4.6
        if wide:
            # The columns on the left, the score worked out beside them, so that the figure fits a laptop's screen.
            colw, rgap = 60, 24
            gtop = head_y + title_h + s * 1.9
            for i, slots in enumerate(racks):
                x0 = pad + i * (6 * colw + rgap)
                body.append(t(x0 + 3 * colw, gtop - s * 0.7, "left rack" if i == 0 else "right rack", s, SUB, "middle"))
                for j, sl in enumerate(slots):
                    geo[sl] = (x0 + colw * (j + 0.5), colw, gtop)
            fx = pad + 12 * colw + rgap + 40
            below = gtop + grid_h
            label_rows = [below]
            end = below + s * 4.2
        else:
            gtop = head_y + title_h + s * 1.6
            label_rows = []
            for i, slots in enumerate(racks):
                body.append(t(pad, gtop - s * 0.7, "left rack" if i == 0 else "right rack", s, SUB))
                cw = (w - 2 * pad) / 6
                for j, sl in enumerate(slots):
                    geo[sl] = (pad + cw * (j + 0.5), cw, gtop)
                label_rows.append(gtop + grid_h)
                gtop = gtop + grid_h + s * 4.2 + s * 1.6
            end = label_rows[-1] + s * 5.4
        cwid = min(56, min(g[1] for g in geo.values()) * 0.62)
        for sl, (cx, _cw, gt) in geo.items():  # the slot names and the 10 dashed cells, shared by every run
            held = sl in HELD_OUT
            body.append(t(cx, gt + grid_h + s * 1.3, sl, s, INK if not held else SUB, "middle", 600 if not held else 400, mono=True))
            body.append("".join(cell("miss", cx - cwid / 2, gt + grid_h - (i + 1) * (ch + gap) + gap, cwid, ch, DIM, pid, False)
                                for i in range(MIN_PER_SLOT)))
        formulas_y = end + s * 0.8
        hl = []
        heights = []
        for r in rows:
            by, col = r["by_destination"], color_of(r)
            g = []
            g.append(t(pad, head_y + size.head, r["label"], size.head, col, weight=650))
            sc = score(by)
            detail = (f"{core.FAMILY_NAME[r['family']]} · {r['rollouts']} rollouts, "
                      f"{sum(v['rollouts'] for k, v in by.items() if k != 'bin')} asked for a rack slot · scored from "
                      f"{'the notes' if r['scored_by'] == 'notes' else 'the arm'}")
            if wide:  # the detail on the title's line, after the run's name
                g.append(t(pad + text_width(r["label"], size.head, weight=650) + 20, head_y + size.head, detail, s, SUB))
                yy = gtop - s * 0.7
            else:
                lines(g, pad, head_y + size.head + s * 1.5, detail, w - 2 * pad, s, SUB)
            for sl, (cx, _cw, gt) in geo.items():
                got = by.get(sl, {"rollouts": 0, "released": 0})
                n, k = got["rollouts"], got["released"]
                held = sl in HELD_OUT
                base = gt + grid_h
                marks = []
                for i in range(n):
                    kind = "in" if i < k else "out"
                    cy = base - (i + 1) * (ch + gap) + gap
                    marks.append(cell(kind, cx - cwid / 2, cy, cwid, ch, col, pid, held))
                tip = f"{sl}: {k} of {n} in the asked slot" if n else f"{sl}: not tried"
                g.append(f"<g><title>{esc(tip)}</title>{''.join(marks)}</g>")
                g.append(t(cx, base + s * 2.55, f"{k}/{n}" if n else "–", s, SUB, "middle", mono=True))
                if n or not wide:
                    g.append(t(cx, base + s * 3.8, pc1(k / n) if n else "not tried", s, INK if n else DIM, "middle",
                               600 if n else 400, mono=bool(n)))
                if r is apple and n and k == 0:
                    g.append(core.highlight("zero", cx - _cw / 2 + 3, gt - 6, _cw - 6, grid_h + s * 4.4))
                if r is bagel and sl == "R6":
                    g.append(core.highlight("r6", cx - _cw / 2 + 3, gt - 6, _cw - 6, grid_h + s * 4.4))
                if r is rice and n:
                    g.append(core.highlight("tried", cx - _cw / 2 + 3, gt - 6, _cw - 6, grid_h + s * 4.4))
            yy = yy if wide else formulas_y
            for label, text in formula_lines(r):
                bold = label in ("Score", "Verdict")
                if wide:
                    yy = run_in(g, fx, yy, label, text, w - pad - fx, s, INK, weight=650 if bold else 400) + s * 1.75
                else:
                    g.append(t(pad, yy, label, s, SUB))
                    yy = lines(g, pad, yy + s * 1.35, text, w - 2 * pad, s, INK, weight=650 if bold else 400) + s * 1.6
            heights.append(max(yy - s * 0.9, end) if wide else yy)
            body.append(layer("ckpt", r["key"], "".join(g), r is apple))
        defs = hatch_defs(pid, [color_of(r) for r in rows])
        desc = (f"The score worked out run by run. Each rack slot is a column of cells: one filled cell per rollout that "
                f"ended in the asked slot, one outlined cell per rollout that did not, and a dashed cell for each rollout still "
                f"missing for the {MIN_PER_SLOT} a pass needs at every slot. Under the columns, each slot's share; "
                f"{'beside them' if wide else 'below'}, the mean over the trained slots, over the held-out slots, the score "
                f"and the verdict. Shown first: "
                f"{apple['label']}: " + "; ".join(f"{a} {b}" for a, b in formula_lines(apple)) + ".")
        return core.svg(sid, size, max(heights) + pad * 0.2, "The score of a run, worked out slot by slot", desc, body, defs)

    controls, state = run_picker(data, apple["key"])
    takeaways = []
    sa = score(apple["by_destination"])
    zeros = [s_ for s_, x in shares(apple["by_destination"]) if x == 0]
    if premise(len(zeros) == 5 and sa["short"] == 12, "Isaac Apple has five slots at 0% and is short at all 12"):
        takeaways.append(Takeaway("Isaac Apple: five slots at 0%",
                                  f"{', '.join(zeros)} at 0% pull the score to {pc1(sa['total'])}.", pick(apple), ["zero"]))
    r6 = bagel["by_destination"]["R6"]
    sb = score(bagel["by_destination"])
    if premise(r6["rollouts"] == MIN_PER_SLOT and sb["short"] == 11, "only Plain Bagel's R6 has 10 rollouts"):
        takeaways.append(Takeaway("Plain Bagel: one full slot",
                                  f"Only R6 has the {MIN_PER_SLOT} rollouts a pass needs: disqualified.", pick(bagel), ["r6"]))
    sr = score(rice["by_destination"])
    if premise(rice["rollouts"] == 2 and len(shares(rice["by_destination"])) == 2,
               "Mango Rice at 10k has 2 rollouts at 2 slots"):
        takeaways.append(Takeaway("Mango Rice at 10k: two rollouts",
                                  f"Its {pc1(sr['total'])} rests on {rice['rollouts']} rollouts; 10 untried slots left out.",
                                  pick(rice), ["tried"]))
    panel = Panel("all", "the score of the picked run, worked out", draw(WIDE), draw(PHONE))
    body = core.explorer_body(fid, controls, [panel], state, "all", None, takeaways)
    caption = ("The score of a run, worked out as <code>scoreRun</code> in <code>src/lib/score.ts</code> computes it. Pick a "
               "run: each rack slot is a column, one cell per rollout asked to end there, filled when the vial ended in the "
               "asked slot (hatched at the held-out slots 2, 4 and 5), outlined when it did not, dashed for each one still "
               f"missing for the {MIN_PER_SLOT} a pass needs. The score is the mean of the shares, written out. The colour "
               "names the model family; the bin is left out.")
    return Drawn(body, caption, "The score of a run, worked out slot by slot")


# ── 2. Why the mean of the slots: mean, median and pooled, run by run ──────────────────────
EXAMPLE = [0.8] * 7 + [0.0] * 5   # the Testing page's example: seven slots at 80%, five at 0%


@figure(2, "evaluation", "aggregates", ["results.json", RECORD])
def aggregates(data: core.Data) -> Drawn:
    check_scores(data)
    rows = [r for r in rows_of(data) if len(shares(r["by_destination"])) >= 8]
    assert [r["key"] for r in rows] == ["isaac-expert-21000-sync", "isaac-apple-26000-sync", "plain-bagel-16000-sync",
                                        "mango-lassi-4000-sync", "mango-pudding-16000-sync"], "the runs tried at 8 slots or more changed"
    says(data, RECORD, "seven slots at 80% and five at 0% have a median of 80% but a mean of 47%")
    assert js_round(100 * statistics.mean(EXAMPLE)) == 47 and statistics.median(EXAMPLE) == 0.8
    fid = "fig-aggregates"
    items = [("run", r) for r in rows] + [("example", None)]

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad, w = size.label, size.pad, size.w
        sid = f"{fid}-{size.variant}"
        pid = f"{sid}-h"
        body = []

        def lsw(dash, color):
            extra = f' stroke-dasharray="{dash}"' if dash else ""
            return lambda x, b, z: line(x + 2, b - z * 0.35, x + z * 1.3, b - z * 0.35, color, 2.5, extra)

        def dot_sw(held):
            return lambda x, b, z: (f'<circle cx="{x + z * 0.65:.1f}" cy="{b - z * 0.35:.1f}" r="{z * 0.36:.1f}" '
                                    + (f'fill="{hpat(pid, SUB)}" stroke="{SUB}" stroke-width="1.5"/>' if held else f'fill="{SUB}"/>'))

        leg, y = Legend([(dot_sw(False), "a trained slot's share", "trained slot"), (dot_sw(True), "a held-out slot's share", "held-out slot"),
                         (lsw("", INK), "mean: the score"), (lsw("7 4", INK), "median"), (lsw("2 4", SUB), "pooled")]).draw(size, pad)
        body.append(leg)
        y += s * (0.9 if wide else 1.4)
        if wide:  # the names on the left, the readouts on the right, both measured from the drawing's width
            name_w = max(text_width(r["label"], s, weight=650) for r in rows)
            read_w = max(text_width(f"mean {pc1(score(r['by_destination'])['total'])}", s, weight=650) + 16
                         + text_width(f"median {pc1(median_share(r['by_destination']))}", s) for r in rows)
            read_w = max(read_w, max(text_width(f"pooled {pooled(r['by_destination'])[0]} of {pooled(r['by_destination'])[1]}, "
                                                f"{pc1(pooled(r['by_destination'])[0] / pooled(r['by_destination'])[1])}", s)
                                     for r in rows))
            x0, x1 = pad + name_w + 30, w - pad - read_w - 30
        else:
            x0, x1 = pad + 6, w - pad - 6
        xv = lambda v: x0 + v * (x1 - x0)
        r_dot = 6.5 if wide else 6
        step = r_dot * 2 + 2
        hl = []
        for kind, r in items:
            if kind == "run":
                vals = shares(r["by_destination"])
                col = color_of(r)
                sc = score(r["by_destination"])
                k, n = pooled(r["by_destination"])
                mean, med, pool = sc["total"], median_share(r["by_destination"]), k / n
                name, sub = r["label"], f"{len(vals)} slots tried, {n} rollouts"
                texts = [("mean", f"mean {pc1(mean)}"), ("median", f"median {pc1(med)}"), ("pooled", f"pooled {k} of {n}, {pc1(pool)}")]
            else:
                vals = [("", v) for v in EXAMPLE]
                col = SUB
                mean, med, pool = statistics.mean(EXAMPLE), statistics.median(EXAMPLE), None
                name, sub = "The Testing page's example", "twelve slot shares, not a run"
                texts = [("mean", f"mean {results.pct(mean)}"), ("median", f"median {results.pct(med)}")]
            stacks = collections.Counter(round(v, 6) for _s, v in vals)
            # On the wide drawing equal shares stand two by two, side by side, so that a strip stays low.
            hmax = (math.ceil(max(stacks.values()) / 2) if wide else max(stacks.values())) * step
            top = y
            if wide:
                body.append(t(pad, y + s, name, s, col if kind == "run" else INK, weight=650))
                body.append(t(pad, y + s * 2.35, sub, s, SUB))
                strip_top = y + 4
            else:
                body.append(t(pad, y + s, name, s, col if kind == "run" else INK, weight=650))
                body.append(t(pad, y + s * 2.3, sub, s, SUB))
                strip_top = y + s * 3.0
            base = strip_top + max(hmax, s * (2.0 if wide else 2.2)) + 6
            body.append(line(x0, base, x1, base, LINE, 1.5))
            for v in (0, 0.5, 1):
                body.append(line(xv(v), base, xv(v), base + 5, DIM, 1.2))
            seen = collections.Counter()
            dots = []
            for slot, v in sorted(vals, key=lambda p: (p[1], p[0])):
                key = round(v, 6)
                i = seen[key]
                seen[key] += 1
                if wide:
                    cy = base - r_dot - 3 - (i // 2) * step
                    dx = 0 if stacks[key] % 2 and i == stacks[key] - 1 else (r_dot + 1) * (-1 if i % 2 == 0 else 1)
                else:
                    cy, dx = base - r_dot - 3 - i * step, 0
                held = slot in HELD_OUT
                if held:
                    mark = (f'<circle cx="{xv(v) + dx:.1f}" cy="{cy:.1f}" r="{r_dot}" fill="{hpat(pid, col)}" stroke="{col}" '
                            f'stroke-width="1.5"/>')
                else:
                    mark = f'<circle cx="{xv(v) + dx:.1f}" cy="{cy:.1f}" r="{r_dot}" fill="{col}"/>'
                dots.append(f"<g><title>{esc((slot + ': ') if slot else '')}{pc1(v)}</title>{mark}</g>")
            body.extend(dots)
            mt = strip_top - 2
            body.append(line(xv(mean), mt, xv(mean), base + 8, INK, 2.5))
            body.append(layer("show", "median", line(xv(med), mt, xv(med), base + 8, INK, 2.5, ' stroke-dasharray="7 4"'), True))
            if pool is not None:
                body.append(layer("show", "pooled", line(xv(pool), mt, xv(pool), base + 8, SUB, 2.5, ' stroke-dasharray="2 4"'), False))
            if wide:  # mean and median on one line, pooled under them
                tx, ty = x1 + 30, top + s
                for key, text in texts:
                    mark = t(tx, ty, text, s, INK if key == "mean" else SUB, weight=650 if key == "mean" else 400, mono=False)
                    body.append(mark if key == "mean" else layer("show", key, mark, key == "median"))
                    if key == "mean":
                        tx += text_width(text, s, weight=650) + 16
                    elif key == "median" and len(texts) > 2:
                        tx, ty = x1 + 30, ty + s * 1.35
                bottom = max(base + s * 0.6, ty + s * 0.3)
            else:
                ty = base + s * 1.6
                tx = pad
                for key, text in texts:
                    if tx > pad and tx + text_width(text, s) > w - pad:
                        tx, ty = pad, ty + s * 1.35
                    mark = t(tx, ty, text, s, INK if key == "mean" else SUB, weight=650 if key == "mean" else 400)
                    body.append(mark if key == "mean" else layer("show", key, mark, key == "median"))
                    tx += text_width(text, s) + 16
                bottom = ty + s * 0.6
            mk = {"isaac-expert-21000-sync": "expert", "plain-bagel-16000-sync": "bagel"}.get(r["key"] if r else "", "example" if kind == "example" else None)
            if mk:
                hl.append(core.highlight(mk, pad - 8, top - 6, w - 2 * pad + 16, bottom - top + 12))
            y = bottom + s * (0.75 if wide else 1.3)
        if wide:  # the scale's labels under the last strip's ticks
            y = base + s * 1.45 + s * 0.4
        for v, lab in ((0, "0%"), (0.5, "50%"), (1, "100%")):
            body.append(t(xv(v), y - s * 0.4, lab, s, DIM, "start" if v == 0 else "end" if v == 1 else "middle", mono=True))
        body.extend(hl)
        desc = ("Each run tried at 8 rack slots or more, and the Testing page's example, as its slot shares on a scale from 0% "
                "to 100%, one dot per slot tried, with the mean of the shares (the score), their median and the pooled share of "
                "all its rack rollouts. " + "; ".join(
                    f"{r['label']}: mean {pc1(score(r['by_destination'])['total'])}, median {pc1(median_share(r['by_destination']))}, "
                    f"pooled {pc1(pooled(r['by_destination'])[0] / pooled(r['by_destination'])[1])}" for r in rows)
                + "; the example: mean 47%, median 80%.")
        return core.svg(sid, size, y + s * 0.6, "Mean, median and pooled share, run by run", desc, body,
                        hatch_defs(pid, [color_of(r) for r in rows] + [SUB]))

    controls = [Row("show", "Also show", [Option("median", "Median", default=True), Option("pooled", "Pooled")], multi=True)]
    by = {r["key"]: r for r in rows}
    ex, bg = by["isaac-expert-21000-sync"], by["plain-bagel-16000-sync"]
    se, sb = score(ex["by_destination"]), score(bg["by_destination"])
    kb, nb = pooled(bg["by_destination"])
    takeaways = []
    zeros = sum(1 for _s, x in shares(ex["by_destination"]) if x == 0)
    if premise(median_share(ex["by_destination"]) > se["total"], "Isaac 0.5 Expert's median is above its mean"):
        takeaways.append(Takeaway("The median hides failing slots",
                                  f"Isaac 0.5 Expert: median {pc1(median_share(ex['by_destination']))}, score "
                                  f"{pc1(se['total'])}, {zeros} slots at 0%.", {"show": "median"}, ["expert"]))
    if premise(kb / nb > sb["total"], "Plain Bagel's pooled share is above its score"):
        takeaways.append(Takeaway("Pooling favours the slots tried most",
                                  f"Plain Bagel: {pc1(kb / nb)} pooled, {pc1(sb['total'])} with every slot equal.",
                                  {"show": "pooled"}, ["bagel"]))
    takeaways.append(Takeaway("The Testing page's example", "Seven slots at 80%, five at 0%: median 80%, mean 47%.",
                              {"show": "median"}, ["example"]))
    panel = Panel("all", "mean, median and pooled share of five runs", draw(WIDE), draw(PHONE))
    body = core.explorer_body(fid, controls, [panel], {"show": "median"}, "all", None, takeaways)
    caption = ("The five runs tried at 8 rack slots or more, one dot per slot tried (hatched at a held-out slot; equal shares "
               "stack up), and the Testing page's example of twelve shares. The solid line is the mean, the score; <i>Also "
               "show</i> adds the median and the pooled share, every rack rollout counted together. The colour names the "
               "run, the darker blue Mango Pudding. From <code>by_destination</code> in <code>src/data/results.json</code>.")
    return Drawn(body, caption, "Mean, median and pooled share, run by run")


# ── 3. Luck at ten rollouts a slot ─────────────────────────────────────────────────────────
def weak_one(p: float) -> float:
    """P(a slot scores 6 of 10 or less) for a true rate p."""
    return sum(math.comb(10, k) * p ** k * (1 - p) ** (10 - k) for k in range(7))


def weak_any(p: float) -> float:
    return 1 - (1 - weak_one(p)) ** 12


RATES = (70, 75, 80, 85, 90, 95)


@figure(3, "evaluation", "luck", [RECORD])
def luck(data: core.Data) -> Drawn:
    says(data, RECORD, "P(X ≤ 6 | n = 10, p = 0.8) = 0.121, and 1 − (1 − 0.121)^12 = 0.79")
    says(data, RECORD, "; ".join(f"p = {p / 100:.2f}: {weak_one(p / 100):.3f} and {weak_any(p / 100):.2f}" for p in RATES))
    fid = "fig-luck"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad, w = size.label, size.pad, size.w
        sid = f"{fid}-{size.variant}"
        body = []
        leg, y = Legend([(lambda x, b, z: line(x, b - z * 0.35, x + z * 1.3, b - z * 0.35, ACCENT, 3),
                          "at least one of the 12 slots below 7 of 10", "one of 12 slots below 7/10"),
                         (lambda x, b, z: line(x, b - z * 0.35, x + z * 1.3, b - z * 0.35, SUB, 2.5, ' stroke-dasharray="6 4"'),
                          "one given slot below 7 of 10", "one slot below 7/10")]).draw(size, pad)
        body.append(leg)
        rw = 300                           # the wide drawing's readout, right of the plot
        x0, x1 = (96, w - pad - rw - 40) if wide else (60, w - pad - 6)
        y0 = y + s * 1.6
        y1 = y0 + (330 if wide else 240)
        lo, hi = 0.6, 1.0
        xv = lambda p: x0 + (p - lo) / (hi - lo) * (x1 - x0)
        yv = lambda q: y1 - q * (y1 - y0)
        for q in (0, 0.5, 1):
            body.append(line(x0, yv(q), x1, yv(q), LINE, 1))
            body.append(t(x0 - 8, yv(q) + s * 0.35, f"{q:g}", s, DIM, "end", mono=True))
        for p in (0.6, 0.7, 0.8, 0.9, 1.0):
            body.append(line(xv(p), y1, xv(p), y1 + 5, DIM, 1.2))
            body.append(t(xv(p), y1 + s * 1.35, f"{js_round(p * 100)}%", s, DIM, "middle", mono=True))
        body.append(t((x0 + x1) / 2, y1 + s * 2.75, "the model's true rate at every slot", s, SUB, "middle"))
        body.append(t(x0 - (70 if wide else 52), y0 - s * 0.7, "chance", s, SUB))
        ps = [lo + i * 0.005 for i in range(int((hi - lo) / 0.005) + 1)]
        for f, col, extra, sw in ((weak_one, SUB, ' stroke-dasharray="6 4"', 2.5), (weak_any, ACCENT, "", 3)):
            d = "M" + "L".join(f"{xv(p):.1f} {yv(f(p)):.1f}" for p in ps)
            body.append(f'<path d="{d}" stroke="{col}" stroke-width="{sw}" fill="none"{extra}/>')
        rx = w - pad - rw if wide else pad
        ry = y0 + s if wide else y1 + s * 4.6
        for p in RATES:
            q1, q12 = weak_one(p / 100), weak_any(p / 100)
            px = xv(p / 100)
            g = [line(px, y0, px, y1, INK, 1.5, ' stroke-dasharray="4 4"'),
                 f'<circle cx="{px:.1f}" cy="{yv(q12):.1f}" r="7" fill="{ACCENT}" stroke="{core.PANEL}" stroke-width="2"/>',
                 f'<circle cx="{px:.1f}" cy="{yv(q1):.1f}" r="6" fill="{SUB}" stroke="{core.PANEL}" stroke-width="2"/>']
            yy = ry
            yy = lines(g, rx, yy, f"true rate {p}% at every slot", (w - pad - rx), s, INK, weight=650)
            yy = lines(g, rx, yy + s * 1.6, f"one slot below 7 of 10: {q1:.3f}", (w - pad - rx), s, SUB) + s * 1.4
            yy = lines(g, rx, yy, f"at least one of 12: {q12:.2f}", (w - pad - rx), s, ACCENT, weight=650)
            body.append(layer("rate", str(p), "".join(g), p == 80))
        bottom = max(y1 + s * 3.4, ry + s * 5) if wide else ry + s * 4.4
        desc = ("Binomial arithmetic for a model whose true rate is the same at every slot, with 10 rollouts at each: the chance "
                "that one slot scores 6 of 10 or less, and that at least one of the 12 does. " + "; ".join(
                    f"at {p}%: {weak_one(p / 100):.3f} and {weak_any(p / 100):.2f}" for p in RATES) + ".")
        return core.svg(sid, size, bottom + pad * 0.4, "How often a good model shows a weak slot by luck", desc, body)

    controls = [Row("rate", "True rate", [Option(str(p), f"{p}%") for p in RATES])]
    takeaways = [Takeaway("At 80%: four times in five",
                          f"An 80% model shows a slot below 7 of 10 with a chance of {weak_any(0.8):.2f}.",
                          {"rate": "80"}, []),
                 Takeaway("At 90%: still one time in seven",
                          f"At 90% it is {weak_any(0.9):.2f}, so the bar is on the mean.",
                          {"rate": "90"}, [])]
    panel = Panel("all", "the chance of a weak slot by luck", draw(core.wide(900)), draw(PHONE))
    body = core.explorer_body(fid, controls, [panel], {"rate": "80"}, "all", None, takeaways)
    caption = ("Why the 70% bar is on the mean, not on every slot: for a model whose true rate is the same at every slot, "
               "the chance that one slot scores 6 of 10 or less (grey, dashed) and that at least one of the 12 slots does "
               "(teal). Pick a true rate to read both off. Binomial arithmetic, not a measurement; at 80% it is the record's "
               "0.121 and 0.79, and the other rates are in the record's readings of 13 December.")
    return Drawn(body, caption, "How often a good model shows a weak slot by luck")


# ── 4. From a note to a stage ──────────────────────────────────────────────────────────────
OUTCOMES = (("placed", "success", "released"), ("drop_missed", "missed drop", "carried"), ("off_slot", "put in <slot>", "carried"),
            ("never_let_go", "never let go", "carried"), ("no_grasp", "didn't grasp", "no_grasp"),
            ("wrong_vial", "wrong vial", "no_grasp"))
STAGE_ORDER = ("released", "carried", "no_grasp")


def noted_rows(data: core.Data) -> list[dict]:
    xr = {r["key"]: r for r in data.json("experiments.json")["rows"]}
    out = [xr[r["key"]] for r in rows_of(data) if r["scored_by"] == "notes"]
    assert [r["name"] for r in out] == ["Isaac 0.5 Expert", "Isaac Apple", "Plain Bagel", "Mango Pudding"]
    return out


def outcome_table_row(r: dict) -> str:
    c = collections.Counter(m["outcome"] for m in r["noted_moves"])
    return f"| {r['label']} | {len(r['noted_moves'])} | " + " | ".join(str(c[o]) for o, _w, _s in OUTCOMES) + " |"


@figure(4, "evaluation", "stages", ["results.json", "experiments.json", RECORD])
def stages(data: core.Data) -> Drawn:
    nrows = noted_rows(data)
    rb = row_by(data)
    counts = {}
    for r in nrows:
        says(data, RECORD, outcome_table_row(r))
        c = collections.Counter(m["outcome"] for m in r["noted_moves"])
        st = collections.Counter()
        for o, _w, sg in OUTCOMES:
            st[sg] += c[o]
        assert dict(st) == {k: v for k, v in rb[r["key"]]["stages"].items()}, f"{r['key']}: stages"
        assert all(m["stage"] == dict((o, sg) for o, _w, sg in OUTCOMES)[m["outcome"]] for m in r["noted_moves"])
        counts[r["key"]] = (c, st)
    allc, alls = collections.Counter(), collections.Counter()
    for c, st in counts.values():
        allc.update(c)
        alls.update(st)
    counts["all"] = (allc, alls)
    picks = [(r["key"], r["name"], color_of(r)) for r in nrows] + [("all", "All four", SUB)]
    fid = "fig-stages"

    def examples(key: str, outcome: str) -> list[str]:
        out, seen = [], set()
        for r in nrows:
            if key not in ("all", r["key"]):
                continue
            for m in r["noted_moves"]:
                if m["outcome"] != outcome or m["note"] in seen:
                    continue
                seen.add(m["note"])
                who = f"{r['name']} " if key == "all" else ""
                out.append(f"{who}#{m['n']} {m['move'].replace('->', ' → ')}: “{m['note']}”")
        return sorted(out, key=len)[:3]

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad, w = size.label, size.pad, size.w
        sid = f"{fid}-{size.variant}"
        mid = f"{sid}-arrow"
        body = []
        y = pad
        body.append(t(pad, y + s, "What the note says", s, SUB))
        # Wide: outcomes, stages, and the notes of the picked outcome beside them, not under them.
        ow = 290 if wide else 228
        sx = pad + ow + 120 if wide else 286
        body.append(t(sx, y + s, "The stage it counts as", s, SUB) if wide else t(sx, y + s, "Stage", s, SUB))
        y += s * 1.9
        sw_ = 280 if wide else w - pad - sx
        nx = sx + sw_ + 36           # the notes' column on the wide drawing
        bh, gap = (60, 10) if wide else (88, 10)   # a phone box holds a two-line stage label, its mark and count
        oy = {}
        for i, (o, words, _sg) in enumerate(OUTCOMES):
            oy[o] = y + i * (bh + gap)
        stage_y = {}
        for sg in STAGE_ORDER:
            ys = [oy[o] for o, _w, g in OUTCOMES if g == sg]
            stage_y[sg] = (min(ys), max(ys) + bh)
        # The rule: every outcome joins its stage, drawn thin and shared; the runs' counts thicken it.
        maxc = max(c[o] for c, _st in counts.values() for o, _w, _s in OUTCOMES)
        for o, _words, sg in OUTCOMES:
            a, b = stage_y[sg]
            body.append(line(pad + ow, oy[o] + bh / 2, sx, (a + b) / 2, DIM, 1.2, ' stroke-dasharray="4 4"'))
        for key, name, col in picks:
            c, st = counts[key]
            g = []
            for o, _words, sg in OUTCOMES:
                if not c[o]:
                    continue
                a, b = stage_y[sg]
                x1_, y1_, x2_, y2_ = pad + ow, oy[o] + bh / 2, sx, (a + b) / 2
                cx = (x1_ + x2_) / 2
                g.append(f'<path d="M{x1_:.1f} {y1_:.1f}C{cx:.1f} {y1_:.1f} {cx:.1f} {y2_:.1f} {x2_:.1f} {y2_:.1f}" '
                         f'stroke="{col}" stroke-width="{2 + 28 * c[o] / maxc:.1f}" stroke-opacity="0.45" fill="none"/>')
                g.append(t(pad + ow - 12, oy[o] + bh * 0.62, str(c[o]), size.head, INK, "end", 650, mono=True))
            for o, _words, _sg in OUTCOMES:
                if not c[o]:
                    g.append(t(pad + ow - 12, oy[o] + bh * 0.62, "0", size.head, DIM, "end", mono=True))
            for sg in STAGE_ORDER:
                a, b = stage_y[sg]
                g.append(t(sx + sw_ - 12, a + s * 1.4 if wide else b - s * 0.5, str(st[sg]), size.head, INK, "end", 650, mono=True))
                g.append(stage_mark(sg, sx + 12, b - s * 1.6 if wide else b - s * 1.2, s * 1.1, col))
            body.append(layer("run", key, "".join(g), key == "isaac-apple-26000-sync"))
        for o, words, _sg in OUTCOMES:
            box = mt_box(pad, oy[o], ow, bh)
            label = [t(pad + 14, oy[o] + s * 1.35, o, s, INK, weight=600, mono=True),
                     t(pad + 14, oy[o] + s * 2.65, f"“{words}”", s, SUB)]
            body.append(core.clickable(box + "".join(label), {"outcome": o}, f"Show notes read as {o}"))
            body.append(layer("outcome", o, picked_ring(pad, oy[o], ow, bh), o == "drop_missed"))
        for sg in STAGE_ORDER:
            a, b = stage_y[sg]
            body.append(mt_box(sx, a, sw_, b - a))
            lw = sw_ - 24 - (60 if wide else 0)
            lines(body, sx + 12, a + s * 1.4, STAGE_WORDS[sg], lw, s, INK, weight=600)
        y = oy[OUTCOMES[-1][0]] + bh + s * 2.0
        top_ex = pad + s if wide else y
        ex_x, ex_w = (nx, w - pad - nx) if wide else (pad, w - 2 * pad)
        ends = [y - s * 1.6] if wide else []
        for key, name, col in picks:
            outer = []
            for o, _words, _sg in OUTCOMES:
                g = []
                yy = top_ex
                head = f"Notes read as {o}" + ("" if key == "all" else f", {name}")
                yy = lines(g, ex_x, yy, head, ex_w, s, INK, weight=650) if wide else g.append(t(pad, yy, head, s, INK, weight=650)) or yy
                yy += s * 1.5
                ex = examples(key, o)
                if not ex:
                    yy = lines(g, ex_x, yy, "No note of this run was read as this outcome.", ex_w, s, DIM) if wide else \
                        g.append(t(pad, yy, "No note of this run was read as this outcome.", s, DIM)) or yy
                    yy += s * 1.4
                for e in ex:
                    yy = lines(g, ex_x, yy, e, ex_w, s, SUB) + s * 1.55
                ends.append(yy)
                outer.append(layer("outcome", o, "".join(g), o == "drop_missed"))
            body.append(layer("run", key, "".join(outer), key == "isaac-apple-26000-sync"))
        desc = ("The six outcomes a note is read as, each joined to the stage it counts as: placed to in the asked slot; "
                "drop_missed, off_slot and never_let_go to picked up, not in the asked slot; no_grasp and wrong_vial to never "
                "picked it up. Counts per run: " + "; ".join(
                    f"{name}: " + ", ".join(f"{o} {counts[key][0][o]}" for o, _w, _s in OUTCOMES) for key, name, _c in picks) + ".")
        return core.svg(sid, size, max(ends) + pad * 0.4, "From a note to its stage, with the counts of each run", desc, body,
                        defs=arrow_marker(mid))

    controls = [Row("run", "Run", [Option(k, n, color=None if c == SUB else c) for k, n, c in picks]),
                Row("outcome", "Outcome", [Option(o, o) for o, _w, _s in OUTCOMES])]
    ca, _sa = counts["isaac-apple-26000-sync"]
    cb, _sb = counts["plain-bagel-16000-sync"]
    takeaways = []
    if premise(ca["off_slot"] == 19 and ca["placed"] == 17, "Isaac Apple has more vials put in another slot than placed"):
        takeaways.append(Takeaway("Isaac Apple: put in another slot",
                                  f"{ca['off_slot']} of {sum(ca.values())} notes say another slot; {ca['placed']} say success.",
                                  {"run": "isaac-apple-26000-sync", "outcome": "off_slot"}, []))
    if premise(cb["wrong_vial"] == 4, "Plain Bagel has 4 wrong-vial notes"):
        takeaways.append(Takeaway("A wrong vial is never picked up",
                                  f"Plain Bagel took another vial {cb['wrong_vial']} times: never picked up.",
                                  {"run": "plain-bagel-16000-sync", "outcome": "wrong_vial"}, []))
    takeaways.append(Takeaway("A missed drop is a failure",
                              f"{counts['all'][0]['drop_missed']} missed drops count as picked up, not in the slot.",
                              {"run": "all", "outcome": "drop_missed"}, []))
    panel = Panel("all", "the outcomes of the notes and their stages", draw(WIDE), draw(PHONE))
    body = core.explorer_body(fid, controls, [panel], {"run": "isaac-apple-26000-sync", "outcome": "drop_missed"}, "all",
                              None, takeaways)
    caption = ("How an operator's note becomes a stage, in the four runs scored from the notes: the six outcomes "
               "<code>scripts/notes_to_yaml.py</code> reads a note as, joined to the stage each counts as "
               "(<code>NOTE_STAGE</code> in <code>scripts/build_data.py</code>). Band widths and numbers are the picked "
               "run's notes; a dashed line is a rule no note of the run used. Pick an outcome, or click its box, to read "
               "its notes as written. The colour names the run; <i>All four</i> is grey. From <code>noted_moves</code> in "
               "<code>src/data/experiments.json</code>.")
    return Drawn(body, caption, "From a note to its stage")


def mt_box(x, y, w, h, color=LINE):
    return rect(x, y, w, h, BG, color, 1.5, rx=10)


# ── 5. The funnel of a run ─────────────────────────────────────────────────────────────────
@figure(5, "evaluation", "funnel", ["results.json"])
def funnel(data: core.Data) -> Drawn:
    rows = rows_of(data)
    for r in rows:
        st = r["stages"]
        assert r["grasped_right"] == st["released"] + st["carried"] and r["released"] == st["released"]
        assert r["rollouts"] == sum(st.values())
    by_key = {r["key"]: r for r in rows}
    eye = eye_counts(data)
    fid = "fig-funnel"
    steps = (("Rollouts", "rollouts", ("released", "carried", "no_grasp")),
             ("Picked up the right vial", "grasped_right", ("released", "carried")),
             ("In the asked slot", "released", ("released",)))

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad, w = size.label, size.pad, size.w
        sid = f"{fid}-{size.variant}"
        body = []
        leg, y = results.stage_legend(SUB).draw(size, pad)
        body.append(leg)
        y += s * 1.2
        head_y = y
        y += size.head * 1.2 + s * 3.2
        bx0, bx1 = (330, 990) if wide else (pad, w - pad)
        bh = s * 1.6
        ys = []
        for label, _key, _parts in steps:
            if wide:
                body.append(t(pad, y + bh * 0.72, label, s, INK, weight=600))
                ys.append(y)
                y += bh + s * 2.4
            else:
                body.append(t(pad, y + s, label, s, INK, weight=600))
                ys.append(y + s * 1.5)
                y += s * 1.5 + bh + s * 2.6
        bottom = y
        ends = []
        for r in rows:
            col = color_of(r)
            st = r["stages"]
            n = r["rollouts"]
            g = [t(pad, head_y + size.head, r["label"], size.head, col, weight=650)]
            how = ("scored from the operator's notes" if r["scored_by"] == "notes" else
                   f"scored from the arm; a person watched {eye['watched'].get(r['key'], 0)} of its rollouts")
            lines(g, pad, head_y + size.head + s * 1.5, how, w - 2 * pad, s, SUB)
            for (label, key, parts), yy in zip(steps, ys):
                x = bx0
                for kind in parts:
                    k = st[kind]
                    if k:
                        ww = (bx1 - bx0) * k / n
                        g.append(f"<g><title>{esc(label)}: {k} {esc(results.STAGE_LABEL[kind])}</title>"
                                 f"{stage_bar(kind, x, yy, ww, bh, col)}</g>")
                        x += ww
                v = r[key]
                text = f"{v}" if key == "rollouts" else f"{v} of {n}, {results.pct(v / n)}"
                if wide:
                    g.append(t(bx1 + 14, yy + bh * 0.72, text, s, INK, weight=650, mono=True))
                else:
                    g.append(t(w - pad, yy - s * 0.55, text, s, INK, "end", 650, mono=True))
            drops = [(ys[0], ys[1], st["no_grasp"], "never picked it up"), (ys[1], ys[2], st["carried"], "picked up, not in the asked slot")]
            for a, b, k, words in drops:
                yy = (a + bh + b) / 2 + s * 0.35 - (0 if wide else s * 0.55)
                g.append(t(bx0 if wide else pad, yy, f"− {k} {words}", s, SUB if k else DIM, italic=not k))
            body.append(layer("ckpt", r["key"], "".join(g), r["key"] == "isaac-apple-26000-sync"))
        desc = ("Each run's rollouts, then those that picked up the right vial, then those that ended in the asked slot, as bars "
                "to the run's own scale. " + "; ".join(f"{r['label']}: {r['rollouts']}, {r['grasped_right']}, {r['released']}"
                                                        for r in rows) + ".")
        return core.svg(sid, size, bottom + pad * 0.2, "A run's funnel: rollouts, picked up the right vial, in the asked slot",
                        desc, body)

    controls, state = run_picker(data, "isaac-apple-26000-sync")
    sc12 = by_key["spicy-chicken-12000-sync"]
    apple = by_key["isaac-apple-26000-sync"]
    bagel = by_key["plain-bagel-16000-sync"]
    takeaways = []
    if premise(sc12["stages"]["no_grasp"] == 9 and sc12["rollouts"] == 10, "Spicy Chicken at 12k never picked up 9 of 10"):
        takeaways.append(Takeaway("October: lost at the pickup",
                                  f"Spicy Chicken at 12k never picked it up in {sc12['stages']['no_grasp']} of "
                                  f"{sc12['rollouts']}.", pick(sc12), []))
    if premise(apple["grasped_right"] == 40 and apple["released"] == 17, "Isaac Apple picked up 40 and placed 17"):
        takeaways.append(Takeaway("Isaac Apple: lost after the pickup",
                                  f"Right vial picked up in {apple['grasped_right']} of {apple['rollouts']}; "
                                  f"{apple['released']} in the asked slot.", pick(apple), []))
    if premise(max(rows, key=lambda r: r["rollouts"]) is bagel, "Plain Bagel has the most rollouts"):
        takeaways.append(Takeaway("Plain Bagel: the most rollouts",
                                  f"{bagel['rollouts']} rollouts, {bagel['grasped_right']} picked up, {bagel['released']} in the "
                                  "slot, bin included.", pick(bagel), []))
    panel = Panel("all", "the funnel of the picked run", draw(WIDE), draw(PHONE))
    body = core.explorer_body(fid, controls, [panel], state, "all", None, takeaways)
    caption = ("A run's funnel, as the website draws it: its rollouts, those that picked up the right vial, and those that "
               "ended in the asked slot, each bar to the run's own scale and split into the three stages: solid in the asked "
               "slot, pale picked up but not in it, outlined never picked up. Pick a run; for a run scored from the arm, "
               "“in the asked slot” is where the arm let go. Unlike the score, the funnel counts every rollout, the bin "
               "included. From <code>rollouts</code>, <code>grasped_right</code> and <code>released</code> of each row of "
               "<code>src/data/results.json</code>.")
    return Drawn(body, caption, "A run's funnel")


def stage_bar(kind: str, x, y, w, h, color) -> str:
    if kind == "released":
        return rect(x, y, w, h, color)
    if kind == "carried":
        return rect(x + 0.75, y + 0.75, max(w - 1.5, 0.5), h - 1.5, color, color, 1.5, extra=' fill-opacity="0.32"')
    return rect(x + 0.75, y + 0.75, max(w - 1.5, 0.5), h - 1.5, "none", color, 1.5)


# ── 6. The eye checks against the scorer ───────────────────────────────────────────────────
def scorer_reading(take: dict) -> str:
    """ws_stage of scripts/build_data.py: the scorer's stage, before any eye check."""
    if take["src_ok"] and take["dst_ok"]:
        return "released"
    if take["src_ok"] and take["lifted"]:
        return "carried"
    return "no_grasp"


SEEN = (("in_slot", "a person saw it in the slot", "seen in"), ("not_in_slot", "not in the slot", "not in"),
        ("unclear", "could not tell", "unclear"), ("none", "not watched", "not watched"))


def eye_counts(data: core.Data) -> dict:
    res, ro = data.json("results.json"), data.json("rollouts.json")
    rows = {r["key"]: r for r in res["rows"]}
    sess = {sn: r["key"] for r in res["rows"] for sn in r["sessions"]}
    cells = collections.defaultdict(list)   # (run, read, seen) -> families
    watched = collections.Counter()
    fixed = 0
    for s in ro["sessions"]:
        run = sess.get(s["name"])
        if not run or rows[run]["scored_by"] != "arm":
            continue
        for tk in s["takes"]:
            if not tk["stage"] or tk["restart"] or not tk["move"]:
                continue
            v = (tk["checked"] or {}).get("vial", "none")
            cells[(run, scorer_reading(tk), v)].append(rows[run]["family"])
            watched[run] += v != "none"
            fixed += bool((tk["checked"] or {}).get("picked_up"))
    total = collections.Counter()
    for (run, a, b), fams in cells.items():
        total[(a, b)] += len(fams)
    assert sum(total.values()) == sum(r["rollouts"] for r in res["rows"] if r["scored_by"] == "arm")
    e = res["eye"]
    assert (total[("released", "in_slot")], sum(v for (a, b), v in total.items() if b == "not_in_slot"),
            sum(v for (a, b), v in total.items() if b == "unclear")) == (e["in_slot"], e["not_in_slot"], e["unclear"])
    return {"cells": cells, "total": total, "watched": watched, "fixed": fixed}


def eye_table_row(r: dict, ec: dict) -> str:
    c = lambda a, b: len(ec["cells"].get((r["key"], a, b), []))
    return (f"| {r['label']} | {r['rollouts']} | {ec['watched'][r['key']]} | {c('released', 'in_slot')} / "
            f"{c('released', 'not_in_slot')} / {c('released', 'unclear')} | {c('carried', 'not_in_slot')} | "
            f"{c('no_grasp', 'not_in_slot')} |")


@figure(6, "evaluation", "eye", ["results.json", "rollouts.json", RECORD])
def eye(data: core.Data) -> Drawn:
    ec = eye_counts(data)
    tot = ec["total"]
    rows = [r for r in rows_of(data) if r["scored_by"] == "arm"]
    checked = sorted([r for r in rows if ec["watched"][r["key"]]], key=lambda r: -ec["watched"][r["key"]])
    for r in checked:
        says(data, RECORD, eye_table_row(r, ec))
    for read, label in (("released", "In the asked slot: the arm let go there"), ("carried", "Picked up, not in the asked slot"),
                        ("no_grasp", "Never picked it up")):
        cells = " | ".join(str(tot[(read, b)]) for b, _l, _p in SEEN)
        says(data, RECORD, f"| {label} | {cells} | {sum(tot[(read, b)] for b, _l, _p in SEEN)} |")
    assert ec["fixed"] == 2
    fid = "fig-eye"
    picks = [("all", f"All {len(rows)} runs", None)] + [(r["key"], r["label"].replace(" · sync", "").replace(" · RTC", " RTC"),
                                                           color_of(r)) for r in checked]
    READS = (("released", "In the asked slot", "the arm let go at the asked slot"),
             ("carried", "Picked up, not in it", "the arm lifted the right vial, let go elsewhere"),
             ("no_grasp", "Never picked it up", "no grasp of the right vial read"))

    def count(key, a, b):
        if key == "all":
            return sum(len(f) for (run, x, y), f in ec["cells"].items() if x == a and y == b)
        return len(ec["cells"].get((key, a, b), []))

    def fams(key, a, b):
        if key == "all":
            return [fam for (run, x, y), f in sorted(ec["cells"].items()) if x == a and y == b for fam in f]
        return ec["cells"].get((key, a, b), [])

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad, w = size.label, size.pad, size.w
        sid = f"{fid}-{size.variant}"
        body = []
        fams_used = sorted({r["family"] for r in rows}, key=lambda f: ("pi05", "isaac", "flux").index(f))
        leg, y = Legend([(lambda x, b, z, c=family_color(f): rect(x + z * 0.2, b - z * 0.85, z * 0.9, z * 0.9, c, rx=2),
                          f"one rollout of a {core.FAMILY_NAME[f]} run", core.FAMILY_NAME[f]) for f in fams_used]).draw(size, pad)
        body.append(leg)
        y += s * (0.9 if wide else 1.4)
        lab_w = 300 if wide else 0
        cx0 = pad + lab_w
        cw = (w - pad - cx0) / 4
        q, gq = (13, 3) if wide else (8.5, 2.5)
        per = max(1, int((cw - 14 + gq) // (q + gq)))
        # Column heads.
        hy = y
        hmax = 0
        for i, (b, label, short) in enumerate(SEEN):
            parts = core.wrap_text(label if wide else short, cw - 10, s)
            for j, p in enumerate(parts):
                body.append(t(cx0 + i * cw + 6, hy + s + j * s * 1.25, p, s, SUB))
            hmax = max(hmax, len(parts))
        if wide:
            body.append(t(pad, hy + s, "The scorer read", s, SUB))
        y = hy + hmax * s * 1.25 + s * 0.8
        geo = {}
        for a, name, how in READS:
            need = max(count(k, a, b) for k, _n, _c in picks for b, _l, _p in SEEN)
            rows_q = max(1, -(-need // per))
            if not wide:
                body.append(t(pad, y + s, f"The scorer read: {name}", s, INK, weight=600))
                y += s * 1.5
                top = y
            else:
                top = y
                lines(body, pad, y + s * 1.2, name, lab_w - 16, s, INK, weight=600)
                lines(body, pad, y + s * 2.6, how, lab_w - 16, s, SUB)
            h = s * 1.7 + rows_q * (q + gq) + 10
            if wide:
                h = max(h, s * 4.6)
            for i, (b, _l, _p) in enumerate(SEEN):
                geo[(a, b)] = (cx0 + i * cw, top, cw, h)
                body.append(rect(cx0 + i * cw + 2, top, cw - 4, h, "none", LINE, 1, rx=6))
            y = top + h + (s * 0.6 if wide else s * 1.0)
        bad = geo[("released", "not_in_slot")]
        body.append(rect(bad[0] + 2, bad[1], bad[2] - 4, bad[3], "none", ALERT, 2.2, rx=6, extra=' stroke-dasharray="6 4"'))
        hl = [core.highlight("confirmed", geo[("released", "in_slot")][0], geo[("released", "in_slot")][1] - 4,
                             cw * 3, geo[("released", "in_slot")][3] + 8),
              core.highlight("already", geo[("carried", "not_in_slot")][0] - 2, geo[("carried", "not_in_slot")][1] - 4,
                             cw + 4, geo[("no_grasp", "not_in_slot")][1] + geo[("no_grasp", "not_in_slot")][3] - geo[("carried", "not_in_slot")][1] + 8)]
        for key, _name, _c in picks:
            g = []
            for (a, b), (x, top, cwid, h) in geo.items():
                n = count(key, a, b)
                g.append(t(x + 10, top + s * 1.2, str(n), s, INK if n else DIM, weight=650 if n else 400, mono=True))
                for i, fam in enumerate(fams(key, a, b)):
                    qx = x + 10 + (i % per) * (q + gq)
                    qy = top + s * 1.7 + (i // per) * (q + gq)
                    g.append(rect(qx, qy, q, q, family_color(fam), rx=1.5))
            body.append(layer("runs", key, "".join(g), key == "all"))
        y += s * 0.4
        note = (f"Red dashed: read as in the asked slot by the scorer, seen outside it by a person; these count as picked up, "
                f"not in the asked slot. {ec['fixed']} of the rollouts read as never picked up were corrected to picked up "
                "after a person saw the grasp.")
        if wide:  # the caption says it
            y -= s * 0.4
        else:
            y = lines(body, pad, y + s, note, w - 2 * pad, s, ALERT) + s * 0.6
        body.extend(hl)
        desc = (f"The {sum(tot.values())} rollouts of the {len(rows)} runs scored from the arm, by what the scorer read and what a "
                "person saw. " + "; ".join(f"read {name.lower()}: " + ", ".join(f"{tot[(a, b)]} {lab}" for b, lab, _p in SEEN)
                                           for a, name, _h in READS) + ".")
        return core.svg(sid, size, y + pad * 0.4, "What the scorer read against what a person saw", desc, body)

    controls = [Row("runs", "Runs", [Option(k, n, color=c) for k, n, c in picks])]
    rd = sum(tot[("released", b)] for b in ("in_slot", "not_in_slot", "unclear"))
    already = tot[("carried", "not_in_slot")] + tot[("no_grasp", "not_in_slot")]
    lassi = next(r for r in rows if r["key"] == "mango-lassi-4000-sync")
    takeaways = []
    if premise(tot[("released", "in_slot")] == 11 and rd == 23, "a person confirmed 11 of the 23 watched in-slot readings"):
        takeaways.append(Takeaway("The scorer's “in the slot”, checked",
                                  f"Of {rd} read as in the slot, a person saw {tot[('released', 'in_slot')]} in it, "
                                  f"{tot[('released', 'not_in_slot')]} outside.",
                                  {"runs": "all"}, ["confirmed"]))
    if premise(already == 33, "33 of the 42 outside the slot were already scored as not in it"):
        takeaways.append(Takeaway("Most of the 42 were failures already",
                                  f"The scorer had {already} of the {sum(tot[(a, 'not_in_slot')] for a, _n, _h in READS)} seen "
                                  "outside as not in it too.", {"runs": "all"}, ["already"]))
    if premise(ec["watched"][lassi["key"]] == 31, "Mango Lassi has 31 eye checks"):
        takeaways.append(Takeaway("Mango Lassi: most of the checks",
                                  f"{ec['watched'][lassi['key']]} of the {sum(ec['watched'].values())} eye checks are of its "
                                  "rollouts of 4 November.", {"runs": lassi["key"]}, []))
    panel = Panel("all", "the scorer's reading against the eye checks", draw(WIDE), draw(PHONE))
    body = core.explorer_body(fid, controls, [panel], {"runs": "all"}, "all", None, takeaways)
    caption = ("The rollouts of the runs scored from the arm, one square each: a row is what the scorer read from the arm "
               "(<code>ws_stage</code> of <code>scripts/build_data.py</code>, before any eye check), a column what a person saw "
               "when they watched (<code>checked</code> in <code>src/data/rollouts.json</code>). Pick a run; only ten runs "
               "have eye checks. The colour names the model family. The red dashed cell is where a person overruled the "
               f"scorer: those count as picked up, not in the asked slot. {ec['fixed']} rollouts read as never picked up were "
               "corrected to picked up after a person saw the grasp.")
    return Drawn(body, caption, "What the scorer read against what a person saw")


# ── 7. What is scored and what is left out ─────────────────────────────────────────────────
def take_index(data: core.Data) -> dict:
    out = {}
    for s in data.json("rollouts.json")["sessions"]:
        for i, tk in enumerate(s["takes"]):
            out[tk["id"]] = (s, i)
    return out


def takes_path(data: core.Data) -> dict:
    res, ro, ex = data.json("results.json"), data.json("rollouts.json"), data.json("experiments.json")
    takes = sum(len(s["takes"]) for s in ro["sessions"])
    left = res["left_out"]
    no_run = takes - res["total"] - sum(left.values())
    sessions = len({sn for r in ex["rows"] for sn in r["sessions"]})
    return {"takes": takes, "sessions_all": len(ro["sessions"]), "left": left, "no_run": no_run, "scored": res["total"],
            "sessions": sessions, "runs": len(res["rows"])}


CASES = (("restart", "A restart", "plain-bagel-16000-sync", "6", None),
         ("named", "A restart the note names", "isaac-apple-26000-sync", "12", None),
         ("retry", "A retry", "plain-bagel-16000-sync", "30", None),
         ("recovery", "A recovery in one take", "plain-bagel-16000-sync", "8", None))


@figure(7, "evaluation", "takes", ["results.json", "rollouts.json", "experiments.json", RECORD])
def takes(data: core.Data) -> Drawn:
    tp = takes_path(data)
    says(data, RECORD, f"`src/data/rollouts.json` holds {tp['takes']} takes in {tp['sessions_all']} sessions")
    says(data, RECORD, f"the other {tp['scored']} are scored, in the {tp['sessions']} sessions of the {tp['runs']} rows")
    says(data, RECORD, f"the {tp['no_run']} takes of Isaac's first session belong to no run")
    xr = {r["key"]: r for r in data.json("experiments.json")["rows"]}
    rb = row_by(data)
    idx = take_index(data)
    notes = [m for r in xr.values() for m in (r["noted_moves"] or [])]
    restarts = {k: rb[k]["restarts"] for k in ("isaac-apple-26000-sync", "isaac-expert-21000-sync", "plain-bagel-16000-sync",
                                                "mango-pudding-16000-sync")}
    assert sum(restarts.values()) == tp["left"]["restart"]
    named = [m for m in notes if "(restart" in m["note"]]
    first = [m for m in notes if m["try"] == 1]
    recov = [(k, m) for k, r in xr.items() for m in (r["noted_moves"] or []) if m["retried"] and m["try"] is None]
    assert len(named) == 1 and len(first) == 4 and [(k, m["n"]) for k, m in recov] == [
        ("mango-pudding-16000-sync", "19"), ("plain-bagel-16000-sync", "8")]
    says(data, RECORD, "Two notes are a recovery within one rollout, marked `retried` with no try of their own: Plain Bagel's #8")

    def case_takes(run: str, n: str) -> tuple[list[tuple[dict, str]], list[dict]]:
        """The takes of a noted move: its restarts before it, then each try. (take, role)"""
        entries = [m for m in xr[run]["noted_moves"] if m["n"] == n and m["take"].startswith(
            ("016000_20261109", "026000_20261207"))]
        out = []
        s0, i0 = idx[entries[0]["take"]]
        j = i0 - 1
        before = []
        while j >= 0 and s0["takes"][j]["restart"]:
            before.append((s0["takes"][j], "restart"))
            j -= 1
        out.extend(reversed(before))
        for m in entries:
            s_, i_ = idx[m["take"]]
            out.append((s_["takes"][i_], "scored"))
        return out, entries

    cases = {}
    for key, label, run, n, _x in CASES:
        tks, entries = case_takes(run, n)
        cases[key] = (label, rb[run], tks, entries)
    assert [r for _t, r in cases["restart"][2]] == ["restart", "scored"] and cases["restart"][2][0][0]["move"] == "L3->R3"
    assert [r for _t, r in cases["named"][2]] == ["restart", "scored"] and cases["named"][2][0][0]["move"] == "R3->L6"
    assert [r for _t, r in cases["retry"][2]] == ["scored", "scored"]
    assert [r for _t, r in cases["recovery"][2]] == ["scored"]
    RULES = {
        "restart": ("A new take of the same move that the notes do not mention is a restart: the scene was set up wrong, so "
                    "it was started again. It is left out, and counted as a restart."),
        "named": ("A take of another move, typed by mistake, that the next note names as a restart, “<result> (restart: "
                  "<why>)”, is left out as a restart too, since 7 December."),
        "retry": ("A retry the note writes as “<first try>, then <final result>”, with a take of its own, counts both tries, "
                  "the first as a failure, since 6 December."),
        "recovery": ("A recovery within one take has no take of its own: it stays one rollout, scored by its final result."),
    }
    COUNTS = {
        "restart": (f"{tp['left']['restart']} restarts are left out in all: " + ", ".join(
            f"{v} for {rb[k]['name']}" for k, v in restarts.items()) + f"; {tp['left']['restart'] - len(named)} of them "
            "the notes do not mention."),
        "named": f"{len(named)} in the data: Isaac Apple's #12 of 7 December.",
        "retry": (f"{len(first)} failed first tries count: Plain Bagel's #26b and #30, Mango Pudding's #12 and #24."),
        "recovery": f"{len(recov)} in the data: Plain Bagel's #8 and Mango Pudding's #19.",
    }
    fid = "fig-takes"
    LEFT = (("restart", "restarts of a move noted once"), ("short", "ended within 3 s"),
            ("earlier_scene", "the earlier table layout, 7 Oct"), ("unreadable", "a command the scorer cannot read"))

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad, w = size.label, size.pad, size.w
        sid = f"{fid}-{size.variant}"
        mid = f"{sid}-arr"
        body = []
        y = pad
        y = lines(body, pad, y + s, f"The {tp['takes']} takes in the data, {tp['sessions_all']} sessions", w - 2 * pad, s, INK,
                  weight=650)
        y += s * 0.9
        segs = [("scored", tp["scored"], ACCENT, "solid", f"scored, in {tp['runs']} runs")] + [
            (k, tp["left"][k], SUB, "pale", lab) for k, lab in LEFT] + [("none", tp["no_run"], DIM, "outline",
                                                                          "Isaac's first session, in no run")]
        full = w - 2 * pad
        x = pad
        bh = s * 1.8
        for k, n, col, style, lab in segs:
            ww = full * n / tp["takes"]
            if style == "solid":
                mark = rect(x, y, ww, bh, col, rx=2)
            elif style == "pale":
                mark = rect(x, y, ww, bh, col, rx=1, extra=' fill-opacity="0.55"')
            else:
                mark = rect(x + 0.75, y + 0.75, ww - 1.5, bh - 1.5, "none", col, 1.5, rx=1, extra=' stroke-dasharray="3 2"')
            body.append(f"<g><title>{n} {esc(lab)}</title>{mark}</g>")
            x += ww
        body.append(t(pad + 10, y + bh * 0.7, f"{tp['scored']} scored", s, BG, weight=650))
        y += bh + s * 1.4
        # The reasons, as a list with their counts.
        cols = 2 if wide else 1
        cwid = (w - 2 * pad) / cols
        items = segs[1:]
        for i, (k, n, col, style, lab) in enumerate(items):
            cx = pad + (i % cols) * cwid
            cy = y + (i // cols) * s * 1.5
            sw = (rect(cx, cy - s * 0.8, s, s * 0.9, col, rx=1, extra=' fill-opacity="0.55"') if style == "pale" else
                  rect(cx, cy - s * 0.8, s, s * 0.9, "none", col, 1.5, rx=1, extra=' stroke-dasharray="3 2"'))
            body.append(sw + t(cx + s * 1.5, cy, f"{n} {lab}", s, SUB))
        y += -(-len(items) // cols) * s * 1.5 + s * 1.2
        body.append(line(pad, y, w - pad, y, LINE, 1))
        y += s * 1.6
        if not wide:  # the wide drawing stands right under the Case buttons, so it needs no chips of its own
            body.append(t(pad, y, "How a noted move is counted: pick a case", s, SUB))
        y += s * 1.0
        # Clickable chips, one per case.
        cx, chip_h = pad, s * 2.0
        for key, label, *_r in (() if wide else CASES):
            cwd = text_width(label, s) + 28
            if cx + cwd > w - pad:
                cx, y = pad, y + chip_h + 8
            chip = rect(cx, y, cwd, chip_h, BG, LINE, 1.5, rx=8) + t(cx + 14, y + chip_h * 0.68, label, s, INK)
            body.append(core.clickable(chip, {"case": key}, f"Show the case: {label}"))
            body.append(layer("case", key, picked_ring(cx, y, cwd, chip_h, 8), key == "restart"))
            cx += cwd + 10
        y = y - s * 2.4 if wide else y + chip_h + s * 1.6
        top = y
        ends = []
        for key, label, run, n, _x in CASES:
            lab, r, tks, entries = cases[key]
            col = color_of(r)
            g = []
            yy = top
            day = "9 Nov" if tks[-1][0]["id"].startswith("016000_20261109") else "7 Dec"
            g.append(t(pad, yy + s, f"{r['name']}, {day}: #{n} {entries[0]['move'].replace('->', ' → ')}", s, col, weight=650))
            yy = lines(g, pad, yy + s * 2.4, f"The note: “{entries[-1]['note']}”", w - 2 * pad, s, SUB, italic=True) + s * 1.6
            bw = 250 if wide else w - 2 * pad
            bhh = s * 3.6
            gapx = 46
            for i, (tk, role) in enumerate(tks):
                bx = pad + i * (bw + gapx) if wide else pad
                by = yy if wide else yy + i * (bhh + 30)
                if role == "restart":
                    g.append(rect(bx, by, bw, bhh, "none", DIM, 1.5, rx=8, extra=' stroke-dasharray="5 4"'))
                    status, scol = "left out: a restart", DIM
                else:
                    g.append(rect(bx, by, bw, bhh, BG, col, 1.8, rx=8))
                    stg = tk["stage"]
                    g.append(stage_mark(stg, bx + bw - s * 1.6, by + s * 0.5, s * 1.0, col))
                    status, scol = f"scored: {results.STAGE_LABEL[stg]}", INK
                g.append(t(bx + 12, by + s * 1.4, f"take {tk['take']} · {tk['move'].replace('->', ' → ')} · {tk['secs']:g} s",
                           s, INK, mono=False))
                lines(g, bx + 12, by + s * 2.75, status, bw - 24, s, scol)
                if i:
                    if wide:
                        g.append(arrow(bx - gapx + 6, by + bhh / 2, bx - 6, by + bhh / 2, mid))
                    else:
                        g.append(arrow(pad + 30, by - 26, pad + 30, by - 4, mid))
            last_y = yy + (bhh if wide else len(tks) * (bhh + 30) - 30)
            yy = last_y + s * 1.8
            yy = lines(g, pad, yy, RULES[key], w - 2 * pad, s, INK) + s * 1.6
            yy = lines(g, pad, yy, COUNTS[key], w - 2 * pad, s, SUB) + s * 0.8
            ends.append(yy)
            body.append(layer("case", key, "".join(g), key == "restart"))
        desc = (f"The {tp['takes']} takes: {tp['scored']} scored; left out " + ", ".join(f"{tp['left'][k]} {lab}" for k, lab in LEFT)
                + f"; {tp['no_run']} in no run. Then four cases of how a noted move is counted. " +
                " ".join(f"{cases[k][0]}: {RULES[k]} {COUNTS[k]}" for k, *_r in CASES))
        return core.svg(sid, size, max(ends) + pad * 0.4, "Every take, and how a noted move's takes are counted", desc, body,
                        defs=arrow_marker(mid))

    controls = [Row("case", "Case", [Option(k, lab) for k, lab, *_r in CASES])]
    takeaways = [Takeaway("Restarts are left out", f"{tp['left']['restart']} restarts are left out; the notes do not mention "
                          f"{tp['left']['restart'] - len(named)} of them.", {"case": "restart"}, []),
                 Takeaway("A failed first try counts", COUNTS["retry"], {"case": "retry"}, [])]
    panel = Panel("all", "every take, and the counting of noted moves", draw(WIDE), draw(PHONE))
    body = core.explorer_body(fid, controls, [panel], {"case": "restart"}, "all", None, takeaways)
    caption = ("Top: every take in <code>src/data/rollouts.json</code>, to scale, the scored ones in teal, the ones left "
               "out in grey with the reason. Below: four real cases of how the takes of a noted move are counted, each take "
               "with its number, its move and its length; pick a case. The colour names the run. From <code>left_out</code> "
               "in <code>src/data/results.json</code>, the takes of <code>src/data/rollouts.json</code> and "
               "<code>noted_moves</code> in <code>src/data/experiments.json</code>.")
    return Drawn(body, caption, "Every take, and how a noted move's takes are counted")


# ── 8. One session, step by step ───────────────────────────────────────────────────────────
@figure(8, "evaluation", "session", ["results.json", "rollouts.json", RECORD])
def session(data: core.Data) -> Drawn:
    tp = takes_path(data)
    res = data.json("results.json")
    modes = collections.Counter(r["mode"] for r in res["rows"])
    scored = collections.Counter(r["scored_by"] for r in res["rows"])
    for phrase in ("so a crash in the previous session cannot shift \"home\"",
                   "From 21 October a short code (\"R3 L1\") expands to the exact training wording; before that it was typed by hand",
                   "aims for a control rate of 30 per second",
                   "A person stops it, or it ends when a camera drops off the bus",
                   "In sync mode the arm waits for each replan; with RTC it does not",
                   "one episode per rollout, and uploaded to Hugging Face",
                   "Every recorded session goes to Hugging Face, public, and the website links it",
                   "the dataset cards of the Isaac sessions name no model",
                   "Sari Abdan puts the vials back by hand before each rollout",
                   f"Of the 23 runs in `src/data/results.json`, {modes['sync']} are sync and {modes['rtc']} are RTC"):
        says(data, RECORD, phrase)
    STEPS = [
        ("home", "Home pose", "start", "The arm is moved to the pose every demonstration started from, so a crash in the last "
         "session cannot shift home. The vials are put back by hand before each rollout."),
        ("command", "Command", "/go R1 L6", "The operator types a short code; from 21 October it expands to the exact wording "
         "the model trained on, before that it was typed by hand."),
        ("run", "Run", "30 a second", "The model reads the camera images and the joint angles and sends joint targets to the "
         "arm, aiming for 30 actions a second. Nobody drives the arm."),
        ("replan", "Replan", "sync or RTC", f"Every few dozen actions the model plans again. In sync mode the arm waits for each "
         f"replan; with RTC it does not. {modes['sync']} runs are sync, {modes['rtc']} RTC."),
        ("stop", "Stop", "/stop", "A person stops the rollout, or it ends when a camera drops off the bus. /note records an "
         "observation, so the session can be read back."),
        ("stored", "Stored", "LeRobot", f"Each session is one LeRobot dataset, one episode per rollout, with the cameras the model "
         f"saw. The data holds {tp['takes']} takes in {tp['sessions_all']} sessions."),
        ("hf", "Hugging Face", "public", "Every recorded session is uploaded to Hugging Face, public, and the website links it. "
         "The dataset cards of the Isaac sessions name no model yet."),
        ("scored", "Scored", "notes or arm", f"Each run is scored one way only: {scored['notes']} runs from the operator's notes, "
         f"{scored['arm']} from the arm."),
    ]
    fid = "fig-session"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad, w = size.label, size.pad, size.w
        sid = f"{fid}-{size.variant}"
        mid = f"{sid}-arr"
        body = []
        y = pad
        body.append(t(pad, y + s, "One session on the arm, step by step: pick a step", s, SUB))
        y += s * 1.9
        n = len(STEPS)
        if wide:
            gx = 22
            bw = (w - 2 * pad - gx * (n - 1)) / n
            most = max(len(core.wrap_text(name, bw - 16, s)) for _k, name, _s, _t in STEPS)
            bh = s * 4.4 + (most - 1) * s * 1.2
            for i, (key, name, sub, _text) in enumerate(STEPS):
                bx = pad + i * (bw + gx)
                box = rect(bx, y, bw, bh, BG, ACCENT if key == "hf" else LINE, 1.8 if key == "hf" else 1.5, rx=10)
                lab = [t(bx + 10, y + s * 1.3, str(i + 1), s, DIM, mono=True)]
                for j, p in enumerate(core.wrap_text(name, bw - 16, s)):
                    lab.append(t(bx + 10, y + s * 2.55 + j * s * 1.2, p, s, INK, weight=650))
                lab.append(t(bx + 10, y + bh - s * 0.5, sub, s, SUB, mono=sub.startswith("/")))
                body.append(core.clickable(box + "".join(lab), {"step": key}, f"Show step {i + 1}: {name}"))
                body.append(layer("step", key, picked_ring(bx, y, bw, bh), key == "hf"))
                if i:
                    body.append(arrow(bx - gx + 3, y + bh / 2, bx - 3, y + bh / 2, mid))
            y += bh + s * 1.8
        else:
            bh = s * 2.2
            for i, (key, name, sub, _text) in enumerate(STEPS):
                by = y + i * (bh + 16)
                box = rect(pad, by, w - 2 * pad, bh, BG, ACCENT if key == "hf" else LINE, 1.8 if key == "hf" else 1.5, rx=10)
                lab = [t(pad + 10, by + bh * 0.68, f"{i + 1}  {name}", s, INK, weight=650),
                       t(w - pad - 10, by + bh * 0.68, sub, s, SUB, "end", mono=sub.startswith("/"))]
                body.append(core.clickable(box + "".join(lab), {"step": key}, f"Show step {i + 1}: {name}"))
                body.append(layer("step", key, picked_ring(pad, by, w - 2 * pad, bh), key == "hf"))
                if i:
                    body.append(line(pad + 24, by - 14, pad + 24, by - 2, DIM, 1.5))
            y += n * (bh + 16) + s * 0.8
        top = y
        ends = []
        for i, (key, name, _sub, text) in enumerate(STEPS):
            g = [t(pad, top + s, f"{i + 1}. {name}", s, ACCENT if key == "hf" else INK, weight=650)]
            yy = lines(g, pad, top + s * 2.5, text, w - 2 * pad, s, SUB) + s * 0.8
            ends.append(yy)
            body.append(layer("step", key, "".join(g), key == "hf"))
        desc = "One session on the arm, step by step: " + " ".join(f"{i + 1}. {name}: {text}" for i, (_k, name, _s, text)
                                                                    in enumerate(STEPS))
        return core.svg(sid, size, max(ends) + pad * 0.4, "One session on the arm, from the home pose to Hugging Face", desc,
                        body, defs=arrow_marker(mid))

    controls = [Row("step", "Step", [Option(k, name) for k, name, _s, _t in STEPS])]
    panel = Panel("all", "the steps of one session", draw(WIDE), draw(PHONE))
    body = core.explorer_body(fid, controls, [panel], {"step": "hf"}, "all", None, [])
    caption = ("The steps of one session on the arm, from the home pose to the recording on Hugging Face and the scoring. "
               "Pick a step, with the buttons or by clicking its box, to read what happens there, in the record's words; "
               "the counts are read from <code>src/data/</code>.")
    return Drawn(body, caption, "One session on the arm, step by step")


# ── 9. The rate on the arm, and the runs by mode ───────────────────────────────────────────
RATE_ROWS = [  # (name, family, low, high, how it replans, record phrase asserted, not scored)
    ("π0.5, sync", "pi05", 24, 26, "replans every 15 actions; the arm waits",
     "about 24 to 26 actions a second, limited by the wait at each replan", False),
    ("Isaac 0.5 Expert, sync, two cameras", "isaac", 21, 21, "plans 60 actions in about half a second, runs 30",
     "plans 60 actions in about half a second and runs 30 of them | about 21 actions a second", False),
    ("Isaac Apple, sync, five cameras", "isaac", 18.5, 18.5, "plans 60 actions in about 0.62 s, runs 30",
     "plans 60 actions in about 0.62 s and runs 30 of them | about 18.5 actions a second on a free GPU", False),
    ("Crispy Falafel, FLUX 3 Action", "flux", 15.5, 15.5, "replans every 32 actions, freezing about 1.3 s",
     "32, with a freeze of about 1.3 s | 15.5 a second against the 30 target", False),
    ("Sweet Corn, FLUX 3 Action, 7 Oct", "flux", 15.3, 15.3, "replans every 32 actions; not scored",
     "| 32, freezing 1.3 s | 15.3 a second", True),
]


@figure(9, "evaluation", "modes", ["results.json", RECORD])
def modes(data: core.Data) -> Drawn:
    for *_r, phrase, _ns in RATE_ROWS:
        says(data, RECORD, phrase)
    says(data, RECORD, "aims for a control rate of 30 per second")
    rows = rows_of(data)
    by_mode = collections.Counter(r["mode"] for r in rows)
    assert dict(by_mode) == {"sync": 17, "rtc": 6}
    fid = "fig-modes"

    def draw_rate(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad, w = size.label, size.pad, size.w
        sid = f"{fid}-rate-{size.variant}"
        body = []
        y = pad
        last = lines(body, pad, y + s, "Actions a second on the arm, against the target of 30", w - 2 * pad, s, SUB)
        y = last - s + (s * 2.4 if wide else s * 3.4)
        x0, x1 = (440, 1080) if wide else (pad, w - pad - 60)
        xv = lambda v: x0 + v / 30 * (x1 - x0)
        top = y
        bh = s * 1.3
        for name, fam, lo, hi, how, _p, ns in RATE_ROWS:
            col = family_color(fam)
            if wide:
                body.append(t(pad, y + s * 0.95, name, s, INK, weight=600))
                body.append(t(pad, y + s * 2.25, how, s, SUB))
                by = y + s * 0.05
            else:
                body.append(t(pad, y + s * 0.95, name, s, INK, weight=600))
                lines(body, pad, y + s * 2.25, how, w - 2 * pad, s, SUB)
                by = y + s * 2.25 + len(core.wrap_text(how, w - 2 * pad, s)) * s * 1.4 - s * 0.6
            if ns:
                body.append(rect(x0, by, xv(lo) - x0, bh, "none", col, 1.8, rx=3, extra=' stroke-dasharray="5 3"'))
            else:
                body.append(rect(x0, by, xv(lo) - x0, bh, col, rx=3))
            if hi > lo:
                body.append(rect(xv(lo), by, xv(hi) - xv(lo), bh, col, rx=0, extra=' fill-opacity="0.4"'))
            label = f"about {lo:g} to {hi:g}" if hi > lo else f"{lo:g}"
            below = not wide and xv(hi) + 8 + text_width(label, s, mono=True) > w - pad
            if below:   # a phone has no room right of the bar: the value goes under it
                body.append(t(x0, by + bh + s * 1.15, label, s, INK, weight=650, mono=True))
            else:
                body.append(t(xv(hi) + 8, by + bh * 0.8, label, s, INK, weight=650, mono=True))
            y = (by + bh + s * (2.6 if below else 1.4)) if not wide else y + s * 3.5
        body.append(line(xv(30), top - s * 0.6, xv(30), y - s * 0.4, INK, 2, ' stroke-dasharray="6 5"'))
        body.append(t(xv(30), top - s * 0.9, "target 30", s, INK, "end", 650))
        desc = "Actions a second on the arm: " + "; ".join(
            f"{name}: {'about ' + format(lo, 'g') + ' to ' + format(hi, 'g') if hi > lo else format(lo, 'g')}, {how}"
            for name, _f, lo, hi, how, _p, _n in RATE_ROWS) + "; the target is 30."
        return core.svg(sid, size, y + pad * 0.4, "Actions a second on the arm, model by model", desc, body)

    def draw_mode(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad, w = size.label, size.pad, size.w
        sid = f"{fid}-mode-{size.variant}"
        body = [core.schematic(size)]
        y = pad + s * 2.2
        # Two lanes: in sync mode the arm stops while the model plans; with RTC it keeps moving.
        x0, x1 = (pad + 110, w - pad) if wide else (pad + 64, w - pad)
        lane_h = s * 1.5
        unit = (x1 - x0) / (9 if wide else 7)
        for lane, label in (("sync", "sync"), ("rtc", "RTC")):
            body.append(t(pad, y + lane_h * 0.75, label, s, INK, weight=650))
            x = x0
            i = 0
            while x < x1 - 1:
                if lane == "sync" and i % 2 == 1:
                    ww = min(unit * 0.6, x1 - x)
                    body.append(rect(x, y, ww, lane_h, "none", SUB, 1.5, rx=3, extra=' stroke-dasharray="4 3"'))
                    if i == 1:
                        body.append(t(x + ww / 2, y + lane_h + s * 1.2, "arm waits", s, SUB, "middle"))
                else:
                    ww = min(unit * 1.4, x1 - x)
                    body.append(rect(x + 1, y, ww - 2, lane_h, ACCENT, rx=3, extra=' fill-opacity="0.75"'))
                    if i == 0:
                        body.append(t(x + 10, y + lane_h * 0.72, "actions", s, BG, weight=650))
                x += ww
                i += 1
            if lane == "rtc":
                px = x0 + unit * 0.7
                while px < x1 - unit * 0.6:
                    body.append(rect(px, y + lane_h + 6, unit * 0.6, s * 0.7, SUB, rx=2, extra=' fill-opacity="0.5"'))
                    px += unit * 1.4
                body.append(t(x0, y + lane_h + s * 2.0, "plans the next chunk while the arm moves", s, SUB))
            y += lane_h + s * 3.2
        body.append(line(pad, y - s * 0.6, w - pad, y - s * 0.6, LINE, 1))
        y += s * 1.0
        groups = models_of(rows)
        cols = (("sync", "sync"), ("rtc", "RTC"))
        cw = (w - 2 * pad - 30) / 2 if wide else w - 2 * pad
        ends = []
        for ci, (mode, label) in enumerate(cols):
            cx = pad + ci * (cw + 30) if wide else pad
            yy = y if wide or ci == 0 else ends[-1] + s * 1.4
            body.append(t(cx, yy + s, f"{label}: {by_mode[mode]} runs", s, INK, weight=650))
            yy += s * 2.4
            for m, runs in groups:
                rs = [r for r in runs if r["mode"] == mode]
                if not rs:
                    continue
                col = color_of(rs[0])
                body.append(t(cx, yy, runs[0]["name"], s, col, weight=600))
                chips = ", ".join(r["short"].split(" · ")[0] + (" EMA" if r["ema"] else "") for r in rs)
                last = lines(body, cx + (200 if wide else 170), yy, chips, cw - (200 if wide else 170), s, SUB)
                yy = last + s * 1.4
            ends.append(yy)
        desc = ("A schematic of the two modes: in sync mode the arm runs a chunk of actions, then waits while the model plans "
                "the next; with RTC the model plans the next chunk while the arm still runs the last. Then the 23 runs by mode: "
                + "; ".join(f"{label}: " + ", ".join(r["label"] for r in rows if r["mode"] == mode) for mode, label in cols) + ".")
        return core.svg(sid, size, max(ends) + pad * 0.4, "Sync and RTC, and the runs in each mode", desc, body)

    panels = [Panel("rate", "the rates on the arm", draw_rate(WIDE), draw_rate(PHONE)),
              Panel("mode", "sync and RTC, and the runs in each", draw_mode(WIDE), draw_mode(PHONE))]
    controls = [Row("view", "Show", [Option("rate", "Rate on the arm"), Option("mode", "Sync and RTC")])]
    takeaways = [Takeaway("In sync mode, no model reached 30 a second",
                          "The arm waits at each replan; the fastest, π0.5, ran about 24 to 26 actions a second.",
                          {"view": "rate"}, []),
                 Takeaway(f"{by_mode['rtc']} runs in RTC mode",
                          f"Only π0.5 runs of October; the other {by_mode['sync']}, November and December included, are "
                          "sync.", {"view": "mode"}, [])]
    assert all(r["family"] == "pi05" and min(r["days"]) < "20261101" for r in rows if r["mode"] == "rtc")
    body = core.explorer_body(fid, controls, panels, {"view": "rate"}, "{view}", None, takeaways)
    caption = ("<i>Rate on the arm</i>: actions a second as the record's table of execution modes gives them, against the "
               "target of 30; the π0.5 bar shows its stated range, and Sweet Corn, outlined, was not scored. <i>Sync and "
               "RTC</i>: a schematic of the two modes, and the 23 runs of <code>src/data/results.json</code> by mode, each "
               "model with its checkpoints. The colour names the model family.")
    return Drawn(body, caption, "The rate on the arm, and the runs by mode")


# ── 10. The 12-move gate ───────────────────────────────────────────────────────────────────
GATE = [("A", "vial at R3", ["R3->L1", "R3->L3", "R3->L6", "R3->bin"]),
        ("B", "vial at L3", ["L3->R1", "L3->R3", "L3->R6", "L3->bin"]),
        ("C", "as needed", ["R6->R1", "R1->R6", "L1->L6", "L6->L1"])]
GATE_RUNS = (("mango-pudding-16000-sync", "8–9 Nov"), ("plain-bagel-16000-sync", "9 Nov"))


def gate_moves(data: core.Data) -> dict:
    xr = {r["key"]: r for r in data.json("experiments.json")["rows"]}
    out = {}
    order = [m for _b, _l, ms in GATE for m in ms]
    for key, _day in GATE_RUNS:
        first = xr[key]["noted_moves"]
        notes = [m for m in first if m["n"] in {str(i) for i in range(1, 14)}]
        assert [m["move"] for m in notes if m["try"] != 2] == order[:7] + ["L3->R6"] + order[7:], f"{key}: the gate's notes"
        per = {}
        for mv in order:
            ms = [m for m in notes if m["move"] == mv]
            assert len({m["outcome"] for m in ms}) == 1, f"{key} {mv}: two outcomes"
            per[mv] = ms[-1]
        out[key] = per
    return out


def gate_counts(per: dict) -> tuple[int, int, int]:
    placed = sum(m["outcome"] == "placed" for m in per.values())
    drops = sum(m["outcome"] == "drop_missed" for m in per.values())
    vial = sum(m["outcome"] not in ("no_grasp", "wrong_vial") for m in per.values())
    return placed, placed + drops, vial


@figure(10, "evaluation", "gate", ["experiments.json", RECORD])
def gate(data: core.Data) -> Drawn:
    gm = gate_moves(data)
    rb = row_by(data)
    counts = {k: gate_counts(v) for k, v in gm.items()}
    assert counts == {"mango-pudding-16000-sync": (5, 7, 10), "plain-bagel-16000-sync": (7, 9, 11)}
    says(data, RECORD, "| 8–9 Nov, Mango Pudding (B at 16000) | 5 of 12 | 7 of 12 | 10 of 12 |")
    says(data, RECORD, "| 9 Nov, Plain Bagel (A at 16000) | 7 of 12 | 9 of 12 | 11 of 12 |")
    says(data, RECORD, "destination right in at least 9 of 12, source right in at least 11 of 12")
    fid = "fig-gate"
    RULES = (("fail", "a failure"), ("lab", "the right slot, as the Lab notes counted"))

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad, w = size.label, size.pad, size.w
        sid = f"{fid}-{size.variant}"
        body = []
        leg, y = results.stage_legend(SUB).draw(size, pad)
        body.append(leg)
        y += s * 1.4
        pw = (w - 2 * pad - 40) / 2 if wide else w - 2 * pad
        ends = []
        for pi, (key, day) in enumerate(GATE_RUNS):
            r = rb[key]
            col = color_of(r)
            px = pad + pi * (pw + 40) if wide else pad
            yy = y if wide or pi == 0 else ends[-1] + s * 1.6
            body.append(t(px, yy + size.head * 0.9, f"{r['name']} · {day}", size.head, col, weight=650))
            yy += size.head * 0.9 + s * 1.4
            cols = 4 if wide else 2   # two moves a row on a phone, so the outcome words fit
            cwid = (pw - (60 if wide else 0)) / cols
            for blk, layout, moves in GATE:
                if wide:
                    body.append(t(px, yy + s * 1.5, blk, size.head, INK, weight=650))
                    body.append(t(px, yy + s * 2.8, layout.split(" ")[-1] if layout.startswith("vial") else "", s, DIM, mono=True))
                    cx0 = px + 60
                else:
                    body.append(t(px, yy + s, f"Block {blk}: {layout}", s, SUB))
                    yy += s * 1.4
                    cx0 = px
                ch = s * 3.6
                for i, mv in enumerate(moves):
                    m = gm[key][mv]
                    cx = cx0 + (i % cols) * cwid
                    cy = yy + (i // cols) * (ch + s * 0.6)
                    o = m["outcome"]
                    body.append(rect(cx + 3, cy, cwid - 6, ch, BG, LINE, 1.2, rx=6))
                    body.append(t(cx + 12, cy + s * 1.3, mv.replace("->", "→"), s, INK, weight=600))
                    body.append(f"<g><title>{esc(mv.replace('->', ' → '))}: {esc(m['note'])}</title>"
                                f"{stage_mark(m['stage'], cx + 12, cy + s * 1.9, s * 1.1, col)}</g>")
                    word = {"placed": "in the slot", "drop_missed": "missed drop", "off_slot": f"put in {m['ended']}",
                            "never_let_go": "never let go", "no_grasp": "not picked up", "wrong_vial": "wrong vial"}[o]
                    body.append(t(cx + 12 + s * 1.6, cy + s * 2.8, word, s, SUB))
                    if o == "drop_missed":
                        body.append(layer("rule", "lab", rect(cx + 1, cy - 2, cwid - 2, ch + 4, "none", INK, 2.2, rx=7,
                                                              extra=' stroke-dasharray="6 4"'), False))
                yy += -(-len(moves) // cols) * (ch + s * 0.6)
            placed, with_drops, vial = counts[key]
            for rule, _lab in RULES:
                right = placed if rule == "fail" else with_drops
                passed = right >= 9 and vial >= 11
                g = [t(px, yy + s * 1.2, f"In the right slot: {right} of 12, pass at 9 or more", s, INK, weight=650),
                     t(px, yy + s * 2.6, f"Right vial picked up: {vial} of 12, pass at 11 or more", s, SUB),
                     t(px, yy + s * 4.0, "Passed" if passed else "Not passed", s, ACCENT if passed else ALERT, weight=650)]
                body.append(layer("rule", rule, "".join(g), rule == "fail"))
            yy += s * 4.6
            ends.append(yy)
        desc = ("The 12 moves of the gate in blocks A, B and C, for Mango Pudding (8–9 Nov) and Plain Bagel (9 Nov), each move "
                "by its final result. " + "; ".join(
                    f"{rb[k]['name']}: " + ", ".join(f"{mv.replace('->', ' to ')} {gm[k][mv]['outcome']}" for _b, _l, ms in GATE
                                                     for mv in ms) for k, _d in GATE_RUNS) +
                ". With a missed drop as a failure: Mango Pudding 5 of 12 in the right slot, Plain Bagel 7; counted as the Lab "
                "notes did, 7 and 9. Right vial picked up: 10 and 11.")
        return core.svg(sid, size, max(ends) + pad * 0.4, "The 12-move gate, move by move", desc, body)

    controls = [Row("rule", "A missed drop is", [Option(k, lab) for k, lab in RULES])]
    takeaways = [Takeaway("Plain Bagel passed only with missed drops",
                          f"With its 2 missed drops as the right slot, as the Lab notes counted, it had "
                          f"{counts['plain-bagel-16000-sync'][1]} of 12; restated, {counts['plain-bagel-16000-sync'][0]}.",
                          {"rule": "lab"}, []),
                 Takeaway("Restated: neither passes",
                          f"Missed drops as failures: Plain Bagel {counts['plain-bagel-16000-sync'][0]} of 12, Mango Pudding "
                          f"{counts['mango-pudding-16000-sync'][0]}; a pass needs 9.",
                          {"rule": "fail"}, [])]
    assert counts["plain-bagel-16000-sync"][1] - counts["plain-bagel-16000-sync"][0] == 2
    panel = Panel("all", "the 12-move gate", draw(WIDE), draw(PHONE))
    body = core.explorer_body(fid, controls, [panel], {"rule": "fail"}, "all", None, takeaways)
    caption = ("The 12 commands of the gate in its three blocks: in A and B the vial stays at one place and only the "
               "destination in the command changes. Each move is drawn by its final result in the operator's notes, solid "
               "in the asked slot, pale picked up but not in it, outlined never picked up; L3 → R6, run twice, counts once. "
               "<i>A missed drop is</i> switches between the rule since 4 December, a failure, and the Lab notes' count, "
               "which took a missed drop at the right slot as reaching it (ringed). From <code>noted_moves</code> in "
               "<code>src/data/experiments.json</code>.")
    return Drawn(body, caption, "The 12-move gate, move by move")


# ── 11. What the numbers cannot say: the runs differ in everything ─────────────────────────
SET_SHORT = {"vial-sort-slots-100": "100", "vial-sort-slots-220": "220",
             "vial-sort-slots-220 minus 8 set aside for the offline check": "212"}


@figure(11, "evaluation", "limits", ["results.json", "rollouts.json", RECORD])
def limits(data: core.Data) -> Drawn:
    rows = rows_of(data)
    ec = eye_counts(data)
    sets = collections.Counter(SET_SHORT[r["train_set"]] for r in rows)
    small = sum(1 for r in rows if r["rollouts"] <= 5)
    biggest = max(rows, key=lambda r: r["rollouts"])
    says(data, RECORD, f"{sets['100']} runs trained on `vial-sort-slots-100`, {sets['220']} on `vial-sort-slots-220` and "
         f"{sets['212']} on Isaac's 212")
    says(data, RECORD, f"{small} runs have 5 rollouts or fewer, and the most is Plain Bagel's {biggest['rollouts']}")
    assert biggest["name"] == "Plain Bagel"
    need = MIN_PER_SLOT * len(RACK_SLOTS)
    fid = "fig-limits"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad, w = size.label, size.pad, size.w
        sid = f"{fid}-{size.variant}"
        body = []
        y = pad
        if wide:
            cols = [("Run", pad), ("Trained on", 380), ("Mode", 500), ("Scored from", 580), ("Rollouts, against the 120 a pass needs at least", 720)]
            for label, x in cols:
                body.append(t(x, y + s, label, s, SUB))
            y += s * 1.75
        else:
            y = lines(body, pad, y + s, "Each run: what it trained on, its mode, how it was scored and its rollouts against the "
                      f"{need} a pass needs at least", w - 2 * pad, s, SUB) + s * 1.2
        bx0, bx1 = (720, w - pad - 60) if wide else (pad, w - pad - 46)
        xv = lambda v: bx0 + min(v, need) / need * (bx1 - bx0)
        top = y
        rh = s * 1.4 if wide else s * 3.4
        bar_h = s * 0.85 if wide else s * 1.0
        for r in rows:
            col = color_of(r)
            notes = r["scored_by"] == "notes"
            facts = [SET_SHORT[r["train_set"]], "RTC" if r["mode"] == "rtc" else "sync", "notes" if notes else "arm"]
            if wide:
                body.append(t(pad, y + s * 1.05, r["label"].replace(" · sync", "").replace(" · RTC", ""), s, col, weight=600))
                for (label, x), f in zip(cols[1:4], facts):
                    body.append(t(x, y + s * 1.05, f, s, INK, mono=f in ("100", "220", "212")))
                by = y + s * 0.3
            else:
                body.append(t(pad, y + s * 1.05, r["label"].replace(" · sync", "").replace(" · RTC", ""), s, col, weight=600))
                body.append(t(w - pad, y + s * 1.05, " · ".join(facts), s, SUB, "end"))
                by = y + s * 1.7
            bw = max(xv(r["rollouts"]) - bx0, 2)
            bar = rect(bx0, by, bw, bar_h, col, rx=2) if notes else rect(bx0 + 0.75, by + 0.75, bw - 1.5, bar_h - 1.5, "none", col, 1.5, rx=2)
            body.append(f"<g><title>{esc(r['label'])}: {r['rollouts']} rollouts, scored from the {'notes' if notes else 'arm'}"
                        f"{'' if notes else ', ' + str(ec['watched'][r['key']]) + ' watched'}</title>{bar}</g>")
            body.append(t(bx0 + bw + 8, by + bar_h * 0.85, str(r["rollouts"]), s, INK, weight=650, mono=True))
            y += rh
        body.append(line(xv(need), top - s * 0.3, xv(need), y, INK, 2, ' stroke-dasharray="6 5"'))
        body.append(t(xv(need), y + s * 1.2, f"{need}", s, INK, "middle", 650, mono=True))
        y += s * 2.0
        if wide:  # the caption says what the bars' fill means
            y -= s * 0.9
        else:
            y = lines(body, pad, y + s * 0.4, "Solid bar: scored from the operator's notes; outlined: scored from the arm. The "
                      "colour names the model family, the darker blue Mango Pudding.", w - 2 * pad, s, SUB)
        desc = ("The 23 runs, each with its training set, mode, how it was scored and its rollouts against the 120 a pass needs "
                "at least: " + "; ".join(f"{r['label']}: {SET_SHORT[r['train_set']]} demonstrations, scored from the "
                                         f"{r['scored_by']}, {r['rollouts']} rollouts" for r in rows) + ".")
        return core.svg(sid, size, y + pad * 0.8, "What the 23 runs differ in, and how small they are", desc, body)

    panel = Panel("all", "the runs and what they differ in", draw(WIDE), draw(PHONE))
    caption = (f"Every run, with the demonstrations it trained on (the first 100, the 220, or Isaac's 212 of them), its mode, "
               f"how it was scored, and its rollouts against the {need} a pass needs at the least, {MIN_PER_SLOT} at each of the "
               "12 rack slots: a solid bar is scored from the operator's notes, an outlined one from the arm. The runs differ "
               "in all of these at once, so they are not a controlled comparison. The colour names the model family, the "
               "darker blue Mango Pudding. From <code>src/data/results.json</code>.")
    return Drawn(core.static_body(panel), caption, "What the runs differ in, and how small they are")


# ── Claims: the page's sentences that take their numbers from the data ─────────────────────
@claim(PAGE, "Its six trained slots average {} and its six held-out slots {}, so the score is {}", ["results.json"])
def _apple(data):
    sc = score(row_by(data)["isaac-apple-26000-sync"]["by_destination"])
    return pc1(sc["trained"]), pc1(sc["held"]), pc1(sc["total"])


WORDS = {2: "two", 3: "three", 4: "four", 5: "five", 6: "six"}


@claim(PAGE, '<span class="bs-label">Isaac Apple, trained slots</span><b>{}</b></div><div><span class="bs-label">Isaac Apple, '
       'held-out slots</span><b>{}</b></div><div><span class="bs-label">Isaac Apple, score</span><b>{} ≈ {}</b>', ["results.json"])
def _apple_card(data):
    sc = score(row_by(data)["isaac-apple-26000-sync"]["by_destination"])
    return pc1(sc["trained"]), pc1(sc["held"]), pc1(sc["total"]), results.pct(sc["total"])


@claim(PAGE, "Pooled over every rollout it would be {} of {}, {}, and {} of its slots are at 0%", ["results.json"])
def _apple_pooled(data):
    by = row_by(data)["isaac-apple-26000-sync"]["by_destination"]
    k, n = pooled(by)
    z = sum(1 for _s, x in shares(by) if x == 0)
    return k, n, results.pct(k / n), WORDS.get(z, z)


@claim(PAGE, "on the same {} moves, scores {}: {} on the trained slots and {} on the held-out ones. Pooled it has {} of {}, "
       "{}, and the median of its shares is {}", ["results.json"])
def _expert(data):
    r = row_by(data)["isaac-expert-21000-sync"]
    sc = score(r["by_destination"])
    k, n = pooled(r["by_destination"])
    return r["rollouts"], pc1(sc["total"]), pc1(sc["trained"]), pc1(sc["held"]), k, n, results.pct(k / n), pc1(median_share(r["by_destination"]))


@claim(PAGE, "Pooled over its {} rollouts at rack slots, Plain Bagel has {}; its score is {}", ["results.json"])
def _bagel_pooled(data):
    by = row_by(data)["plain-bagel-16000-sync"]["by_destination"]
    k, n = pooled(by)
    return n, pc1(k / n), pc1(score(by)["total"])


@claim(PAGE, "{} runs are scored from the operator's notes; the other {} from the arm", ["results.json"])
def _how_scored(data):
    c = collections.Counter(r["scored_by"] for r in data.json("results.json")["rows"])
    return {4: "Four"}.get(c["notes"], c["notes"]), c["arm"]


@claim(PAGE, "Of the {} watched rollouts the scorer read as in the asked slot, a person saw the vial in it in {}, outside it in {} "
       "and could not tell in {}", ["results.json", "rollouts.json"])
def _eye(data):
    tot = eye_counts(data)["total"]
    return (sum(tot[("released", b)] for b in ("in_slot", "not_in_slot", "unclear")), tot[("released", "in_slot")],
            tot[("released", "not_in_slot")], tot[("released", "unclear")])


@claim(PAGE, "the other {} of the {} a person saw outside the slot were scored as not in it by the scorer too",
       ["results.json", "rollouts.json"])
def _eye_already(data):
    tot = eye_counts(data)["total"]
    return tot[("carried", "not_in_slot")] + tot[("no_grasp", "not_in_slot")], sum(v for (a, b), v in tot.items() if b == "not_in_slot")


@claim(PAGE, "{} rollouts in {} runs are scored", ["results.json"])
def _scored(data):
    res = data.json("results.json")
    return res["total"], len(res["rows"])


@claim(PAGE, "Of the {} scored rollouts, {} are on moves no demonstration contains", ["results.json"])
def _untrained(data):
    res = data.json("results.json")
    return res["total"], res["untrained"]


@claim(PAGE, "Restarts in the data: {} for Isaac Apple, {} for Isaac 0.5 Expert, {} for Plain Bagel, {} for Mango Pudding",
       ["results.json"])
def _restarts(data):
    rb = row_by(data)
    return tuple(rb[k]["restarts"] for k in ("isaac-apple-26000-sync", "isaac-expert-21000-sync", "plain-bagel-16000-sync",
                                             "mango-pudding-16000-sync"))


@claim(PAGE, "Of the {} takes in the data, {} are left out and {} belong to no run", ["results.json", "rollouts.json"])
def _takes(data):
    tp = takes_path(data)
    return tp["takes"], sum(tp["left"].values()), tp["no_run"]


@claim(PAGE, "Of the {} runs, {} are sync and {} are RTC", ["results.json"])
def _modes(data):
    rows = data.json("results.json")["rows"]
    c = collections.Counter(r["mode"] for r in rows)
    return len(rows), c["sync"], c["rtc"]


@claim(PAGE, "The biggest run has {} rollouts and {} runs have five or fewer", ["results.json"])
def _small(data):
    rows = data.json("results.json")["rows"]
    return max(r["rollouts"] for r in rows), sum(1 for r in rows if r["rollouts"] <= 5)


@claim(PAGE, "{} sessions, uneven in the moves tried", ["experiments.json"])
def _sessions(data):
    return (len({sn for r in data.json("experiments.json")["rows"] for sn in r["sessions"]}),)
