"""Figures of the Results page's chapter on the 100 against the 220 demonstrations, and of its
chapter on where the sources disagree (docs/topics/results/index.md).

The three π0.5 runs the home page compares, what each learned from, and Plain Bagel against
Mango Pudding on the same 31 moves of 8 and 9 November. Every count is read from src/data/; the
readings that the results record did not state before are in its "Readings of 2026-12-13 for the
documentation's figures".
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import core
import results
from core import DIM, INK, LINE, PHONE, SUB, WIDE, Drawn, Legend, Option, Panel, Row, Size, Takeaway
from core import esc, figure, hatch, line, premise, rect, run_color, t, text_width
from results import RACK_SLOTS, RESULTS_RECORD, lines, says, stage_mark

ACCENT = core.P.accent
THREE = ("mango-rice", "mango-pudding", "plain-bagel")   # the home page's three π0.5 models, in its order
SETS = (("vial-sort-slots-100", "the 100"), ("vial-sort-slots-220", "the 220"))
DESTS = [sl for sl in RACK_SLOTS if sl not in results.HELD_OUT] + ["bin"]


def arrow(x1, y1, x2, y2, color, sw=2.2, extra="") -> str:
    """A line with a small head at (x2, y2)."""
    a = math.atan2(y2 - y1, x2 - x1)
    h = 9
    p1 = (x2 - h * math.cos(a - 0.45), y2 - h * math.sin(a - 0.45))
    p2 = (x2 - h * math.cos(a + 0.45), y2 - h * math.sin(a + 0.45))
    return (line(x1, y1, x2, y2, color, sw, extra) +
            f'<path d="M{x2:.1f} {y2:.1f}L{p1[0]:.1f} {p1[1]:.1f}L{p2[0]:.1f} {p2[1]:.1f}Z" fill="{color}"/>')


# ── 3. The three π0.5 runs and the demonstrations each learned from ────────────────────────
@figure(3, "results", "three-runs", ["results.json", "experiments.json"])
def three_runs(data: core.Data) -> Drawn:
    res, ex = data.json("results.json"), data.json("experiments.json")
    models = {m["id"]: m for m in ex["models"]}
    rows = {}
    for mid in THREE:
        runs = [r for r in res["rows"] if r["model"] == mid]
        rows[mid] = results.default_of(runs)  # the row with the most rollouts of its model, as the home page draws
    rice, pudding, bagel = (rows[m] for m in THREE)
    assert (rice["key"], pudding["key"], bagel["key"]) == ("mango-rice-12000-sync", "mango-pudding-16000-sync",
                                                            "plain-bagel-16000-sync")
    assert rice["train_set"] == SETS[0][0] and pudding["train_set"] == bagel["train_set"] == SETS[1][0]
    assert models["mango-rice"]["base"] == models["plain-bagel"]["base"] == "lerobot/pi05_base"
    assert models["mango-pudding"]["base"] == "Mango Rice at 12k steps"
    demos = {k: res["demo_sets"][k] for k, _ in SETS}
    for k, _ in SETS:
        per = demos[k]["per_destination"]
        assert set(per) == set(DESTS) and sum(per.values()) == demos[k]["episodes"], f"{k}: destinations do not add up"
    says(data, RESULTS_RECORD, "The 100: L1 15, L3 10, L6 10, R1 10, R3 15, R6 15, bin 25. The 220: L1 37, L3 31, L6 25, "
         "R1 27, R3 32, R6 27, bin 41.")
    fid = "fig-three-runs"
    title = "The three π0.5 runs the home page compares, what each started from, and the demonstrations it learned from"
    start = {"mango-rice": "the π0.5 base model", "plain-bagel": "the π0.5 base model",
             "mango-pudding": "Mango Rice at 12k steps"}

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad, w = size.label, size.pad, size.w
        sid = f"{fid}-{size.variant}"
        body, y = [], pad
        # The lineage: the two sets on the left, the three runs on the right; on a wide drawing the
        # bars of the demonstrations stand beside it, on a phone under it.
        top = y + s * 0.4
        if wide:
            dx0, dw, rx0, rw, rh, vgap = pad, 190, pad + 260, 290, 66, 34
        else:
            dx0, dw, rx0, rw, rh, vgap = pad, 134, pad + 170, w - 2 * pad - 170, 76, 26
        bh = rh
        set_y = {SETS[0][0]: top, SETS[1][0]: top + 2 * (rh + vgap)}
        run_y = {"mango-rice": top, "mango-pudding": top + rh + vgap, "plain-bagel": top + 2 * (rh + vgap)}
        for k, name in SETS:
            yy = set_y[k]
            body.append(rect(dx0, yy, dw, bh, core.PANEL, SUB, 1.5, rx=10))
            body.append(t(dx0 + dw / 2, yy + bh * 0.45, str(demos[k]["episodes"]), size.head, INK, "middle", 650, mono=True))
            body.append(t(dx0 + dw / 2, yy + bh * 0.45 + s * 1.3, "demonstrations", s, SUB, "middle"))
        edges = {"mango-rice": [(SETS[0][0], None)], "mango-pudding": [(SETS[1][0], None), ("mango-rice", "continued")],
                 "plain-bagel": [(SETS[1][0], None)]}
        origin = {"mango-rice": "from the base", "mango-pudding": "from Mango Rice", "plain-bagel": "from the base"}

        def run_box(mid, on):
            r = rows[mid]
            yy = run_y[mid]
            c = run_color(r["family"], r["name"])
            out = [rect(rx0, yy, rw, rh, core.PANEL, c if on else LINE, 3 if on else 1.5, rx=10)]
            out.append(t(rx0 + 14, yy + rh * 0.42, r["name"], size.head if wide else s, c if on else SUB, weight=650))
            subs = [f"{r['short']} · {origin[mid]}"] if wide else [r["short"], origin[mid]]
            top_line = yy + (rh * 0.42 if wide else s * 1.5)
            out[-1] = t(rx0 + 14, top_line, r["name"], size.head if wide else s, c if on else SUB, weight=650)
            for i, sub in enumerate(subs):
                assert text_width(sub, s) <= rw - 20, f"{size.variant}: {sub} is wider than its box"
                out.append(t(rx0 + 14, top_line + s * 1.3 * (i + 1), sub, s, SUB))
            return "".join(out)

        def run_edges(mid, on):
            out = []
            yy = run_y[mid]
            c = run_color(rows[mid]["family"], rows[mid]["name"]) if on else LINE
            for src, label in edges[mid]:
                if label:  # Mango Rice's box, above, into Mango Pudding's
                    x = rx0 + rw * 0.8
                    out.append(arrow(x, run_y[src] + rh, x, yy - 3, c, 2.6 if on else 1.6))
                    if on:
                        out.append(t(x - 10, (run_y[src] + rh + yy) / 2 + s * 0.35, label, s, c, "end", 600))
                else:
                    sy = set_y[src] + bh / 2
                    out.append(arrow(dx0 + dw, sy, rx0 - 3, yy + rh / 2, c, 2.6 if on else 1.6))
            return "".join(out)

        for mid in THREE:  # the grey lines under, then the picked run's on top
            body.append(run_edges(mid, False))
            body.append(run_box(mid, False))
        for mid in THREE:
            body.append(core.layer("run", mid, run_edges(mid, True) + run_box(mid, True), mid == "plain-bagel"))
        lineage_bottom = run_y["plain-bagel"] + rh
        # The demonstrations per destination of both sets; the picked run's set solid.
        if wide:
            bx0, y = rx0 + rw + 70, pad
        else:
            bx0, y = pad, lineage_bottom + s * 2.2
        y = lines(body, bx0, y + s, "Demonstrations ending at each destination", w - pad - bx0, s, SUB)
        x0, x1 = bx0 + 30, w - pad
        y0 = y + s * 1.6
        y1 = (lineage_bottom - s * 1.6) if wide else y0 + 140
        top_v = max(max(demos[k]["per_destination"].values()) for k, _ in SETS)
        assert top_v <= 44
        step = (x1 - x0) / len(DESTS)
        bw = step * (0.36 if wide else 0.36)
        for v in (0, 20, 40):
            yy = y1 - (y1 - y0) * v / 44
            body.append(line(x0, yy, x1, yy, LINE, 1))
            body.append(t(x0 - 6, yy + s * 0.35, str(v), s, DIM, "end", mono=True))
        for i, d in enumerate(DESTS):
            cx = x0 + step * (i + 0.5)
            body.append(t(cx, y1 + s * 1.3, d, s, INK, "middle", 600))
        for j, (k, name) in enumerate(SETS):
            for state in ("on", "off"):
                g = []
                for i, d in enumerate(DESTS):
                    v = demos[k]["per_destination"][d]
                    cx = x0 + step * (i + 0.5) + (j - 0.5) * (bw + 3)
                    h = (y1 - y0) * v / 44
                    tip = f"<title>{esc(name)} demonstrations: {v} end at {esc(d)}</title>"
                    if state == "on":
                        g.append(f"<g>{tip}{rect(cx - bw / 2, y1 - h, bw, h, ACCENT, rx=2)}</g>")
                        g.append(t(cx, y1 - h - 6, str(v), s, INK, "middle", 600, mono=True))
                    else:
                        g.append(f"<g>{tip}{rect(cx - bw / 2 + 0.75, y1 - h + 0.75, bw - 1.5, h - 1.5, 'none', SUB, 1.5, rx=2)}</g>")
                        g.append(t(cx, y1 - h - 6, str(v), s, DIM, "middle", mono=True))
                for mid in THREE:
                    mine = rows[mid]["train_set"] == k
                    if (state == "on") == mine:
                        body.append(core.layer("run", mid, "".join(g), mid == "plain-bagel"))
        y = max(lineage_bottom, y1 + s * 1.3)
        # What the picked run started from and learned from, in a sentence under the drawing.
        y += s * 2.4
        rows_of_text = 2 if wide else 4
        for mid in THREE:
            r = rows[mid]
            set_name = dict(SETS)[r["train_set"]]
            text = (f"{r['label']} started from {start[mid]} and trained on {set_name} demonstrations; "
                    f"on the arm, {r['released']} of its {r['rollouts']} rollouts ended in the asked slot.")
            g = []
            end = lines(g, pad, y, text, w - 2 * pad, s, INK)
            body.append(core.layer("run", mid, "".join(g), mid == "plain-bagel"))
            assert end <= y + s * 1.4 * (rows_of_text - 1) + 1, f"{size.variant}: the sentence of {mid} is too long"
        y += s * 1.4 * (rows_of_text - 1)
        held = ", ".join(sl for sl in RACK_SLOTS if sl in results.HELD_OUT)
        y = lines(body, pad, y + s * 1.6, f"Teal bars: the set the picked run trained on; outlined: the other set. No "
                  f"demonstration of either set ends at the held-out slots {held}.", w - 2 * pad, s, DIM)
        desc = (" ".join(f"{rows[m]['label']}: from {start[m]}, trained on {dict(SETS)[rows[m]['train_set']]} "
                         f"demonstrations; {rows[m]['released']} of {rows[m]['rollouts']} rollouts in the asked slot."
                         for m in THREE) + " Demonstrations per destination: " +
                "; ".join(f"{name}: " + ", ".join(f"{d} {demos[k]['per_destination'][d]}" for d in DESTS)
                          for k, name in SETS) + ".")
        return core.svg(sid, size, y + pad, title, desc, body)

    panel = Panel("all", title, draw(WIDE), draw(PHONE))
    controls = [Row("run", "Run", [Option(m, rows[m]["name"], color=run_color(rows[m]["family"], rows[m]["name"]))
                                   for m in THREE])]
    body = core.explorer_body(fid, controls, [panel], {"run": "plain-bagel"}, "all")
    caption = ("The three π0.5 runs the home page compares, each the row with the most rollouts of its model. Pick a run: "
               "its box and the lines into it light up, and the sentence under the drawing says what it started from, "
               "what it trained on and how it did on the arm. Mango Rice learned from the first 100 demonstrations; Mango "
               "Pudding continued from Mango Rice at 12k steps on the 220; Plain Bagel learned the 220 from the base "
               "model. The bars count the demonstrations that end at each destination, in teal for the set the picked "
               "run trained on and outlined for the other. Blue names π0.5, a darker blue Mango Pudding.")
    return Drawn(body, caption, title)


# ── 4. Plain Bagel against Mango Pudding on the same 31 moves ──────────────────────────────
def paired_moves(data: core.Data):
    """The 31 moves of 9 November, each with both runs' entries in the order of the notes."""
    ex = {r["key"]: r for r in data.json("experiments.json")["rows"]}
    bagel = [m for m in ex["plain-bagel-16000-sync"]["noted_moves"] if m["take"].split("_")[-3] == "20261109"]
    pudding = ex["mango-pudding-16000-sync"]["noted_moves"]
    order = list(dict.fromkeys(m["n"] for m in bagel))
    assert order == list(dict.fromkeys(m["n"] for m in pudding)), "the two runs no longer ran the same moves in order"
    moves = []
    for n in order:
        a = [m for m in bagel if m["n"] == n]
        b = [m for m in pudding if m["n"] == n]
        assert a[-1]["move"] == b[-1]["move"], f"move {n} differs between the runs"
        moves.append({"n": n, "move": a[-1]["move"], "A": a, "B": b})
    return moves


GROUPS = (("1", "to slot 1"), ("3", "to slot 3"), ("6", "to slot 6"), ("bin", "to the bin"),
          ("45", "to slot 4 or 5, held out"))


def group_of(move: str) -> str:
    dest = move.split("->")[1]
    return "bin" if dest == "bin" else ("45" if dest[1] in "45" else dest[1])


def outcome_text(m: dict) -> str:
    """A noted rollout's outcome in the evaluation record's words (the kinds of a rollout card)."""
    o, ended = m["outcome"], m["ended"]
    return {"placed": "in the asked slot", "drop_missed": f"dropped beside {ended}", "off_slot": f"put in {ended}",
            "never_let_go": f"never let go ({ended})", "no_grasp": "never picked it up",
            "wrong_vial": "took another vial"}[o]


@figure(4, "results", "paired", ["experiments.json", RESULTS_RECORD])
def paired(data: core.Data) -> Drawn:
    moves = paired_moves(data)
    assert len(moves) == 31
    final = {k: [mv[k][-1] for mv in moves] for k in "AB"}
    firsts = {k: [m for mv in moves for m in mv[k][:-1]] for k in "AB"}
    for k in "AB":
        assert all(m["try"] == 1 for m in firsts[k]) and len(firsts[k]) == 2, "each run has two failed first tries"
    count = lambda ms, st: sum(m["stage"] == st for m in ms)
    fa, fb = count(final["A"], "released"), count(final["B"], "released")
    ga, gb = count(final["A"], "no_grasp"), count(final["B"], "no_grasp")
    assert (fa, fb, ga, gb) == (21, 11, 1, 7), "the paired totals changed; see the results record"
    na, nb = len(final["A"]) + len(firsts["A"]), len(final["B"]) + len(firsts["B"])
    stages = {k: [count(final[k] + firsts[k], st) for st, _ in results.STAGES] for k in "AB"}
    assert (na, nb, stages["A"], stages["B"]) == (33, 33, [21, 9, 3], [11, 13, 9])
    says(data, RESULTS_RECORD, "Plain Bagel 21 in the asked slot, 9 picked up but not in it, 3 never picked it up; "
         "Mango Pudding 11, 13 and 9.")
    ca, cb = run_color("pi05", "Plain Bagel"), run_color("pi05", "Mango Pudding")
    names = {"A": "Plain Bagel", "B": "Mango Pudding"}
    cols = {"A": ca, "B": cb}
    fid = "fig-paired"
    title = "Plain Bagel against Mango Pudding on the same 31 moves of 8 and 9 November, move by move"

    def ordered(order: str):
        if order == "run":
            return [(None, moves)]
        return [(label, [mv for mv in moves if group_of(mv["move"]) == g]) for g, label in GROUPS]

    def draw(order: str, size: Size) -> str:
        wide = size.variant == "wide"
        s, pad, w = size.label, size.pad, size.w
        sid = f"{fid}-{order}-{size.variant}"
        body = []
        leg, y = results.stage_legend(ca).draw(size, pad)
        body.append(leg)
        y = lines(body, pad, y + s * 1.2, "Plain Bagel, π0.5 A, in blue; Mango Pudding, π0.5 B, in the darker blue. "
                  "Each square is one move's final result; the small squares are the failed first tries.",
                  w - 2 * pad, s, SUB)
        groups = ordered(order)
        assert sum(len(g) for _l, g in groups) == 31
        if wide:
            lab_w, cw, ggap, q = 150, 30, 10, 23
            x = pad + lab_w
            xs = {}
            spans = []
            for label, mv in groups:
                gx = x
                for m in mv:
                    xs[m["n"]] = x
                    x += cw
                spans.append((label, gx, x))
                x += ggap if label else 0
            assert x - (ggap if groups[-1][0] else 0) <= w - pad + 1, "the paired strip is wider than the drawing"
            y += s * (2.6 if order == "dest" else 1.2)
            if order == "dest":
                for label, gx, gx1 in spans:
                    short = label
                    for cut in (label.replace(", held out", ""), "to 4, 5"):  # a narrow group takes a shorter name
                        if text_width(short, s) > gx1 - gx + ggap:
                            short = cut
                    assert gx + text_width(short, s) <= w - 4, f"group name {short} runs off the drawing"
                    body.append(t(gx, y - s * 0.2, short, s, SUB))
                    body.append(line(gx, y + 4, gx1 - 4, y + 4, SUB, 1.5))
            y += s * 0.8
            row_y = {"A": y + q * 0.6, "B": y + q * 0.6 + q + 14}
            for k in "AB":
                body.append(t(pad, row_y[k] + q * 0.72, names[k], s, cols[k], weight=650))
            for mv in moves:
                x = xs[mv["n"]]
                for k in "AB":
                    m = mv[k][-1]
                    tip = f"#{mv['n']} {mv['move'].replace('->', ' → ')}, {names[k]}: {outcome_text(m)}"
                    if len(mv[k]) > 1:
                        tip += f"; first try: {outcome_text(mv[k][0])}"
                    body.append(f"<g><title>{esc(tip)}</title>{stage_mark(m['stage'], x + 3, row_y[k], q, cols[k])}</g>")
                    for i, f in enumerate(mv[k][:-1]):  # the failed first try, above A's square and below B's
                        fy = row_y[k] - q * 0.55 - 3 if k == "A" else row_y[k] + q + 3
                        body.append(core.layer("show", "firsts", f"<g><title>#{esc(mv['n'])}, {names[k]}, first try: "
                                                                 f"{esc(outcome_text(f))}</title>"
                                                                 f"{stage_mark(f['stage'], x + 3 + q * 0.22, fy, q * 0.55, cols[k])}</g>",
                                               True))
                yl = row_y["B"] + q + q * 0.55 + 10
                lab = f"#{mv['n']} {mv['move'].replace('->', '→')}"
                body.append(t(x + 3 + q / 2 + s * 0.35, yl, lab, s, SUB, "end",
                              extra=f' transform="rotate(-90 {x + 3 + q / 2 + s * 0.35:.1f} {yl:.1f})"'))
            y = row_y["B"] + q + q * 0.55 + 10 + text_width("#25b R5→L1", s) + s * 0.6
        else:
            q = 20
            ax, bx = w - pad - 2 * q - 30, w - pad - q - 6
            y += s * 1.6
            body.append(t(ax + q / 2, y, "A", s, ca, "middle", 700))
            body.append(t(bx + q / 2, y, "B", s, cb, "middle", 700))
            y += s * 0.4
            for label, mv in groups:
                if label:
                    y += s * 1.5
                    body.append(t(pad, y, label, s, SUB, weight=600))
                    y += s * 0.2
                for m2 in mv:
                    y += q + 6
                    body.append(t(pad, y - 5, f"#{m2['n']}", s, DIM, mono=True))
                    body.append(t(pad + 50, y - 5, m2["move"].replace("->", " → "), s, INK, weight=600))
                    for k, xk in (("A", ax), ("B", bx)):
                        m = m2[k][-1]
                        tip = f"#{m2['n']} {m2['move'].replace('->', ' → ')}, {names[k]}: {outcome_text(m)}"
                        body.append(f"<g><title>{esc(tip)}</title>{stage_mark(m['stage'], xk, y - q, q, cols[k])}</g>")
                        for f in m2[k][:-1]:
                            fx = xk - q * 0.6 - 3
                            body.append(core.layer("show", "firsts",
                                                   f"<g><title>#{esc(m2['n'])}, {names[k]}, first try: "
                                                   f"{esc(outcome_text(f))}</title>"
                                                   f"{stage_mark(f['stage'], fx, y - q * 0.78, q * 0.55, cols[k])}</g>", True))
            y += s * 0.6
        y += s * 1.4
        for k in "AB":
            st = stages[k]
            txt = (f"{names[k]}: {count(final[k], 'released')} of the 31 moves in the asked slot at the end, "
                   f"{count(final[k], 'no_grasp')} never picked up; with its 2 failed first tries, 33 rollouts: "
                   f"{st[0]} in the asked slot, {st[1]} picked up but not in it, {st[2]} never picked it up.")
            y = lines(body, pad, y, txt, w - 2 * pad, s, cols[k]) + s * 1.5
        desc = " ".join(f"#{mv['n']} {mv['move'].replace('->', ' to ')}: Plain Bagel {outcome_text(mv['A'][-1])}"
                        + (f" (first try {outcome_text(mv['A'][0])})" if len(mv["A"]) > 1 else "")
                        + f"; Mango Pudding {outcome_text(mv['B'][-1])}"
                        + (f" (first try {outcome_text(mv['B'][0])})" if len(mv["B"]) > 1 else "") + "."
                        for _l, g in groups for mv in g)
        return core.svg(sid, size, y + pad * 0.4, title, desc, body)

    orders = (("run", "As run"), ("dest", "By destination"))
    panels = [Panel(o, f"the 31 moves, {label.lower()}", draw(o, WIDE), draw(o, PHONE)) for o, label in orders]
    controls = [Row("order", "Order", [Option(o, label) for o, label in orders]),
                Row("show", "Show", [Option("firsts", "Failed first tries", default=True)], multi=True)]
    body = core.explorer_body(fid, controls, panels, {"order": "run"}, "{order}")
    caption = ("Plain Bagel (π0.5 A) and Mango Pudding (π0.5 B) on the same 31 moves, in the order the operator ran them, "
               "8 and 9 November; each square is the final result of one move, filled by its stage. <i>By destination</i> "
               "groups the moves by the slot asked for: slot 6 shows the clearest difference. Each run retried two "
               "moves, and since 6 December the failed first try counts too; <i>Failed first tries</i> shows or hides "
               "them as small squares. A pointer on a square shows the move and its outcome, and the next chapter lists "
               "every move in words. From <code>noted_moves</code> in <code>src/data/experiments.json</code>.")
    return Drawn(body, caption, title)


# ── 7. Where the written accounts and the data disagree ───────────────────────────────────
@dataclass
class Side:
    label: str
    groups: list           # one list of square kinds per group: "on", "half" or "off"
    count: str             # what the squares count, in words
    color: str


@dataclass
class Case:
    key: str
    button: str
    title: str
    key_on: str            # what a solid square means here
    key_half: str | None
    pairs: list            # (Side written, Side data)
    verdict: str
    key_off: str = "the others"


def squares(on: int, total: int, half: int = 0) -> list[str]:
    return ["on"] * on + ["half"] * half + ["off"] * (total - on - half)


def disagreement_cases(data: core.Data) -> list[Case]:
    res = data.json("results.json")
    rows = {r["key"]: r for r in res["rows"]}
    rec = lambda phrase: says(data, RESULTS_RECORD, phrase)
    grey = SUB
    pi05, isaac = run_color("pi05", ""), core.family_color("isaac")
    cases = []
    # 1. The rollouts of 4 Nov.
    rec("The Lab note counts 35 rollouts for B at 4000 (6 full successes, 14 failed at the grasp), 10 for `004000_q37` "
        "(9 picked up, 1 placed) and 4 for `004000_q37g` (0 grasped). The data, scored from the arm, has Mango Lassi 37 "
        "rollouts (21 picked up, 6 in the asked slot), Mango Sorbet 11 (10, 1) and Mango Chutney 7 (1, 1)")
    la, so, ch = rows["mango-lassi-4000-sync"], rows["mango-sorbet-4000-sync"], rows["mango-chutney-4000-sync"]
    assert [(r["rollouts"], r["grasped_right"], r["released"]) for r in (la, so, ch)] == [(37, 21, 6), (11, 10, 1), (7, 1, 1)]
    cases.append(Case("4nov", "Rollouts of 4 Nov", "How many rollouts 4 November had",
                      "in the asked slot: the note's full successes or placed", None,
                      [(Side("The Lab note: B at 4000", [squares(6, 35)], "35 rollouts, 6 full successes", grey),
                        Side(f"The data: {la['name']}", [squares(la["released"], la["rollouts"])],
                             f"{la['rollouts']} rollouts, {la['released']} in the asked slot", pi05)),
                       (Side("The Lab note: 004000_q37", [squares(1, 10)], "10 rollouts, 1 placed", grey),
                        Side(f"The data: {so['name']}", [squares(so["released"], so["rollouts"])],
                             f"{so['rollouts']} rollouts, {so['released']} in the asked slot", pi05)),
                       (Side("The Lab note: 004000_q37g", [squares(0, 4)], "4 rollouts, 0 grasped", grey),
                        Side(f"The data: {ch['name']}", [squares(ch["released"], ch["rollouts"])],
                             f"{ch['rollouts']} rollouts, {ch['released']} in the asked slot", pi05))],
                      "Both right. The note numbers the operator's moves; the data counts every recorded rollout of 3 s "
                      "or more, with restarts and rollouts after the note."))
    # 2. Mango Rice in sync mode.
    rec("Its account says two of six rollouts in the asked slot, both slot 3. The data has two sync runs: 12k with 1 of 6 "
        "(at L3) and 10k with 1 of 2 (at R3), so 2 of 8 together.")
    r12, r10 = rows["mango-rice-12000-sync"], rows["mango-rice-10000-sync"]
    assert (r12["rollouts"], r12["released"], r10["rollouts"], r10["released"]) == (6, 1, 2, 1)
    cases.append(Case("rice", "Mango Rice", "Mango Rice in sync mode", "in the asked slot", None,
                      [(Side("Its written account", [squares(2, 6)], "2 of 6", grey),
                        Side("The data: two sync runs, 12k and 10k",
                             [squares(r12["released"], r12["rollouts"]), squares(r10["released"], r10["rollouts"])],
                             f"12k {r12['released']} of {r12['rollouts']}, 10k {r10['released']} of {r10['rollouts']}",
                             pi05))],
                      "Both right. The account counted both runs together."))
    # 3. Crispy Falafel at 30k.
    rec("Its account says it grasped the asked vial in 4 of 4 grasps; the data has 2 of 4 rollouts picking up the right vial")
    cf = rows["crispy-falafel-30000-sync"]
    assert (cf["rollouts"], cf["grasped_right"]) == (4, 2)
    cases.append(Case("falafel", "Crispy Falafel", "Crispy Falafel at 30k", "the asked vial grasped or picked up", None,
                      [(Side("Its written account: grasps", [squares(4, 4)], "4 of 4 grasps", grey),
                        Side("The data: rollouts, raw weights only", [squares(cf["grasped_right"], cf["rollouts"])],
                             f"{cf['grasped_right']} of {cf['rollouts']} rollouts", core.family_color("flux")))],
                      "Both right. The 4 grasps came from 7 rollouts with the raw and the averaged (EMA) weights; the "
                      "data's row is raw only."))
    # 4. Isaac at slot 4.
    rec("Its account says the vial went to slot 4 five times; the matrix has slot 4 three times, plus one dropped behind R4 "
        "(#23) and one wrong vial put in R4 (#4, counted as never picked up)")
    conf = rows["isaac-expert-21000-sync"]["confusion"]
    at4 = sum(n for v in conf.values() for c, n in v.items() if c in ("L4", "R4"))
    assert at4 == 3 and conf["R4"].get("beside") == 1 and conf["R5"].get("none") == 1
    cases.append(Case("isaac4", "Isaac at slot 4", "Isaac 0.5 Expert at slot 4", "ended at slot 4", "dropped behind R4",
                      [(Side("Its written account", [squares(5, 5)], "slot 4 five times", grey),
                        Side("The data: where each vial ended", [squares(at4, 5, 1)],
                             f"slot 4 {at4} times; 1 dropped behind R4; 1 another vial put in R4", isaac))],
                      "Both right. The account counts where the vial ended; the matrix sorts by outcome.",
                      "another vial put in R4, counted as never picked up"))
    # 5. Reaching the slot in the 12-move gate.
    rec("Settled on 2026-12-04: the gate follows the data's rule too, so Plain Bagel does not pass it (7 of 12 in the right "
        "slot against 9)")
    moves = paired_moves(data)
    gate = [mv["A"][-1] for mv in moves if mv["n"] in GATE]
    placed = sum(m["stage"] == "released" for m in gate)
    reached = placed + sum(m["outcome"] == "drop_missed" for m in gate)
    assert (len(gate), placed, reached) == (12, 7, 9), "Plain Bagel's 12 gate moves changed"
    cases.append(Case("gate", "Reaching the slot", "Plain Bagel in the 12-move gate", "in the asked slot",
                      "a missed drop at the asked slot",
                      [(Side("The Lab note: a missed drop counts", [squares(placed, 12, reached - placed)],
                             f"{reached} of 12: right slot", grey),
                        Side("The data: a missed drop does not", [squares(placed, 12, reached - placed)],
                             f"{placed} of 12 in the asked slot", run_color("pi05", "Plain Bagel")))],
                      "Settled on 4 December: the gate follows the data's rule; 9 are needed, so Plain Bagel does "
                      "not pass."))
    # 6. Pretzel Two's table-top test.
    rec("the test is the last six of its 17 scored rollouts")
    pt = rows["pretzel-two-500-rtc"]
    tail = pretzel_tail(data, pt)
    assert pt["rollouts"] == 17 and [m for m in tail].count("no_grasp") == 5 and tail.count("carried") == 1
    cases.append(Case("pretzel", "Pretzel Two", "Pretzel Two's table-top test", "in the asked slot",
                      "picked up, not in the asked slot",
                      [(Side("Its written account: a “separate” test", [], "no count given", grey),
                        Side("The data: its 17 scored rollouts", [stage_kinds(data, pt)[:-6],
                                                                  stage_kinds(data, pt)[-6:]],
                             "the last 6 are the table-top test: 5 never picked up, 1 held over the bin",
                             pi05))],
                      "“Separate” meant its protocol: the test is the last six of its 17 rollouts, run with fixed "
                      "layouts.", "never picked it up"))
    return cases


GATE = {"1", "2", "3", "4", "5", "6", "7", "9", "10", "11", "12", "13"}   # the Lab note's three blocks of four


def stage_kinds(data: core.Data, row: dict) -> list[str]:
    """A run's scored rollouts from the arm, in order, as square kinds."""
    ro = {s["name"]: s for s in data.json("rollouts.json")["sessions"]}
    kinds = {"released": "on", "carried": "half", "no_grasp": "off"}
    return [kinds[tk["stage"]] for sn in row["sessions"] for tk in ro[sn]["takes"]
            if tk["stage"] and not tk["restart"] and tk["move"]]


def pretzel_tail(data: core.Data, row: dict) -> list[str]:
    back = {"on": "released", "half": "carried", "off": "no_grasp"}
    return [back[k] for k in stage_kinds(data, row)[-6:]]


@figure(7, "results", "disagreements", ["results.json", "rollouts.json", "experiments.json", RESULTS_RECORD])
def disagreements(data: core.Data) -> Drawn:
    cases = disagreement_cases(data)
    fid = "fig-disagreements"

    def draw(case: Case, size: Size) -> str:
        wide = size.variant == "wide"
        s, pad, w = size.label, size.pad, size.w
        sid = f"{fid}-{case.key}-{size.variant}"
        q, gap = (20, 5) if wide else (15, 4)
        body = []
        y = lines(body, pad, pad + size.head, case.title, w - 2 * pad, size.head, INK, weight=650)
        # The key of the squares.
        y += s * 1.8
        x = pad
        keys = [("on", case.key_on), ("half", case.key_half), ("off", case.key_off)] if case.key_half else \
               [("on", case.key_on), ("off", case.key_off)]
        for kind, label in keys:
            wl = q + 8 + text_width(label, s)
            if x > pad and x + wl > w - pad:
                x, y = pad, y + s * 1.5
            body.append(square(kind, x, y - q * 0.8, q * 0.9, SUB))
            body.append(t(x + q + 6, y, label, s, SUB))
            x += wl + 20
        y += s * 1.2
        lab_w = 380 if wide else 0
        for written, datum in case.pairs:
            for side in (written, datum):
                y += s * 1.5
                if wide:
                    body.append(t(pad, y + q * 0.1, side.label, s, side.color if side is datum else SUB, weight=600))
                    x0 = pad + lab_w
                else:
                    body.append(t(pad, y, side.label, s, side.color if side is datum else SUB, weight=600))
                    y += s * 0.6
                    x0 = pad
                yy = y - q * 0.75 if wide else y
                x = x0
                for gi, group in enumerate(side.groups):
                    if gi:
                        x += q  # a wider gap between groups
                    for kind in group:
                        if x + q > w - pad:
                            x, yy = x0, yy + q + gap
                        body.append(square(kind, x, yy, q, side.color))
                        x += q + gap
                if not side.groups:
                    yy -= q
                ty = lines(body, x0, yy + q + s * 1.3, side.count, w - pad - x0, s, INK)
                y = ty + s * 0.4
            y += s * 0.8
        y = lines(body, pad, y + s * 1.2, case.verdict, w - 2 * pad, s, SUB)
        desc = f"{case.title}. " + " ".join(f"{a.label}: {a.count}; {b.label}: {b.count}." for a, b in case.pairs) + \
               f" {case.verdict}"
        return core.svg(sid, size, y + pad, case.title, desc, body)

    assert len(cases) == 6, "the caption and the chapter heading say six places"
    panels = [Panel(c.key, c.title, draw(c, WIDE), draw(c, PHONE)) for c in cases]
    controls = [Row("case", "Case", [Option(c.key, c.button) for c in cases])]
    body = core.explorer_body(fid, controls, panels, {"case": "4nov"}, "{case}")
    caption = ("The six places where a written account or a Lab note gives other counts than the data, each drawn as "
               "squares, one per rollout, grasp or move: the written source in grey above, the data in the run's colour "
               "below. Pick a case; the sentence under the squares says what was found when it was traced on 4 December. "
               "The table below gives each case in words.")
    return Drawn(body, caption, "Where the written accounts and the data disagree, case by case")


def square(kind: str, x: float, y: float, q: float, color: str) -> str:
    if kind == "on":
        return rect(x, y, q, q, color, rx=2)
    if kind == "half":
        return rect(x + 0.75, y + 0.75, q - 1.5, q - 1.5, color, color, 1.5, rx=2, extra=' fill-opacity="0.32"')
    return rect(x + 0.75, y + 0.75, q - 1.5, q - 1.5, "none", color, 1.5, rx=2)
