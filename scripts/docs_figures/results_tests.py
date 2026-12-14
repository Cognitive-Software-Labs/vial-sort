"""The Results page's chapter on the arm tests, move by move (docs/topics/results/index.md).

Every scored rollout of src/data/ belongs to one arm test, grouped by run and by the Lab note
that describes it: the tests of October, 4 November, 8 and 9 November (Mango Pudding), 9 and 24
November (Plain Bagel), 25 to 27 November (Isaac 0.5 Expert) and 7 December (Isaac Apple). A
rollout scored from the operator's notes is an entry of its run's `noted_moves` in
src/data/experiments.json; one scored from the arm is a take of its run's sessions in
src/data/rollouts.json with a stage, not a restart and a readable move. The counts per test are
in the results record, "Readings of 2026-12-13 for the documentation's figures", and asserted here.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

import core
import results
from core import DIM, INK, LINE, PHONE, SUB, WIDE, Drawn, Option, Panel, Row, Size, Takeaway
from core import claim, esc, family_color, figure, line, premise, rect, run_color, t, text_width
from results import RACK_SLOTS, RESULTS_PAGE, RESULTS_RECORD, STAGES, lines, stage_mark

TRACK = RACK_SLOTS + ["bin"]


@dataclass
class Move:
    """One scored rollout, as the figure draws it."""
    run: dict
    n: str                       # the note's number, or the rollout's place in its run for the arm
    move: str                    # "R1->L3"
    stage: str
    at: str | None               # where it ended (notes) or where the arm let go (arm); None: at the source
    between: tuple | None        # two slots, for a vial stuck between them
    short: str                   # the outcome in a few words
    words: str                   # the operator's note, a person's eye check, or the scorer's reading
    words_from: str
    trained: bool
    badges: list[str] = field(default_factory=list)

    @property
    def src(self) -> str:
        return self.move.split("->")[0]

    @property
    def dst(self) -> str:
        return self.move.split("->")[1]

    @property
    def redo(self) -> bool:
        return bool(self.badges)


@dataclass
class Test:
    key: str
    label: str        # the button
    title: str        # the heading
    runs: list[dict]
    moves: list[Move]
    scored_from: str
    restarts: int
    note: str         # where it is written up, as a sentence


def noted(run: dict, m: dict) -> Move:
    o, ended = m["outcome"], m["ended"]
    between = tuple(ended.split("/")) if "/" in ended else None
    at = None if ended == "source" or between else ended
    short = {"placed": "in the slot", "drop_missed": "dropped beside it", "off_slot": f"put in {ended}",
             "never_let_go": "never let go", "no_grasp": "never picked up", "wrong_vial": "took another vial"}[o]
    badges = []
    if m["restarts"]:
        badges.append("after a restart" if m["restarts"] == 1 else f"after {m['restarts']} restarts")
    if m["try"]:
        badges.append(f"try {m['try']} of 2")
    elif m["retried"]:
        badges.append("grasped again")
    return Move(run, m["n"], m["move"], m["stage"], at, between, short, m["note"], "the operator's note", m["trained"],
                badges)


LET_GO = re.compile(r"^(L[1-6]|R[1-6]|bin)\b")
HELD = re.compile(r"^never let go -- held over (L[1-6]|R[1-6]|bin)\b")


def from_arm(run: dict, i: int, take: dict) -> Move:
    to = take["to"]
    held, let = HELD.match(to), LET_GO.match(to)
    if held:
        at, short = held[1], f"held over {held[1]}"
    elif let:
        at = let[1]
        short = "in the slot" if take["stage"] == "released" else f"let go at {at}"
    else:
        at, short = None, "never picked up" if take["stage"] == "no_grasp" else "picked up"
    if take["checked"]:
        words, words_from = take["checked"]["why"], "a person's eye check"
    else:  # the scorer's reading of the arm: where it closed, where it let go
        src = take["from"]
        parts = [f"grasped at {src}" if re.match(r"^[LR][1-6] ", src) else src]
        if held:
            parts.append(f"never let go, held over {to.split('held over ', 1)[1]}")
        elif to == "bin":
            parts.append("let go over the bin")
        elif let:
            parts.append(f"let go at {to}")
        elif to != "-":
            parts.append(to)
        words, words_from = "The arm log: " + "; ".join(parts) + ".", "the scorer, from the arm"
    return Move(run, str(i), take["move"], take["stage"], at, None, short, words, words_from, take["trained_move"])


def tests_of(data: core.Data) -> list[Test]:
    res, ro, ex = data.json("results.json"), data.json("rollouts.json"), data.json("experiments.json")
    sessions = {s["name"]: s for s in ro["sessions"]}
    xrows = {r["key"]: r for r in ex["rows"]}
    rows = results.ordered_runs(res["rows"])
    moves = {}
    for r in rows:
        if r["scored_by"] == "notes":
            ms = [noted(r, m) for m in xrows[r["key"]]["noted_moves"]]
            days = [m["take"].split("_")[-3] for m in xrows[r["key"]]["noted_moves"]]
            assert sum(m["restarts"] for m in xrows[r["key"]]["noted_moves"]) == r["restarts"], f"{r['key']}: restarts"
        else:
            takes = [(sessions[sn]["day"], tk) for sn in r["sessions"] for tk in sessions[sn]["takes"]
                     if tk["stage"] and not tk["restart"] and tk["move"]]
            ms = [from_arm(r, i + 1, tk) for i, (_d, tk) in enumerate(takes)]
            days = [d for d, _tk in takes]
            assert r["restarts"] == 0
        assert len(ms) == r["rollouts"], f"{r['key']}: {len(ms)} rollouts drawn, {r['rollouts']} in the data"
        assert sum(m.stage == "released" for m in ms) == r["released"], f"{r['key']}: in the asked slot"
        moves[r["key"]] = list(zip(days, ms))
    by_key = {r["key"]: r for r in rows}

    def pick(keys, day=None):
        return [m for k in keys for d, m in moves[k] if day is None or d == day]

    october = [r["key"] for r in rows if min(r["days"]) < "20261101"]
    specs = [
        ("oct", "16–21 Oct", october, None, "No Lab note; each model is in the Models record."),
        ("4nov", "4 Nov", ["mango-lassi-4000-sync", "mango-sorbet-4000-sync", "mango-chutney-4000-sync"], None,
         "Written up in the Lab note of 4 Nov."),
        ("8nov", "8–9 Nov", ["mango-pudding-16000-sync"], None, "Written up in the Lab note of 8 Nov."),
        ("9nov", "9 Nov", ["plain-bagel-16000-sync"], "20261109", "Written up in the Lab note of 9 Nov."),
        ("24nov", "24 Nov", ["plain-bagel-16000-sync"], "20261124", "No Lab note; Plain Bagel is in the Models record."),
        ("25nov", "25–27 Nov", ["isaac-expert-21000-sync"], None, "Written up as the baseline of the five-camera Lab note."),
        ("7dec", "7 Dec", ["isaac-apple-26000-sync"], None, "Written up in the five-camera Lab note."),
    ]
    tests = []
    for key, label, keys, day, note in specs:
        runs = [by_key[k] for k in keys]
        ms = pick(keys, day)
        scored = {r["scored_by"] for r in runs}
        assert len(scored) == 1
        restarts = sum(1 for k in keys for d, m in moves[k] if (day is None or d == day)
                       for b in m.badges if b.startswith("after"))
        names = list(dict.fromkeys(r["name"] for r in runs))
        title = f"{label}: " + (", ".join(names) if len(names) <= 3 else f"{len(runs)} runs of {len(names)} models")
        tests.append(Test(key, label, title, runs, ms, "the operator's notes" if scored == {"notes"} else "the arm",
                          restarts, note))
    assert sum(len(x.moves) for x in tests) == res["total"], "a scored rollout belongs to no test"
    assert sum(not m.trained for x in tests for m in x.moves) == res["untrained"]
    # Every row of the results record's per-test table (readings of 2026-12-13), rebuilt from the data.
    for x in tests:
        st = stage_counts(x)
        results.says(data, RESULTS_RECORD, f"| {RECORD_TEST[x.key][0]} | {RECORD_TEST[x.key][1]} | {len(x.moves)} | "
                     f"{st['released']} | {st['carried']} | {st['no_grasp']} | {sum(not m.trained for m in x.moves)} | "
                     f"{x.restarts} | the {'notes' if x.scored_from != 'the arm' else 'arm'} |")
    return tests


# How the results record names each test and its runs in its tables.
RECORD_TEST = {"oct": ("16, 19 and 21 Oct", "16 runs of Spicy Chicken, Pretzel One, Pretzel Two, Crispy Falafel and Mango Rice"),
               "4nov": ("4 Nov", "Mango Lassi, Mango Sorbet, Mango Chutney"), "8nov": ("8–9 Nov", "Mango Pudding"),
               "9nov": ("9 Nov", "Plain Bagel"), "24nov": ("24 Nov", "Plain Bagel"),
               "25nov": ("25–27 Nov", "Isaac 0.5 Expert"), "7dec": ("7 Dec", "Isaac Apple")}


def stage_counts(test: Test) -> dict:
    return {k: sum(m.stage == k for m in test.moves) for k, _l in STAGES}


def test_color(test: Test) -> str:
    families = {r["family"] for r in test.runs}
    if len(families) > 1:
        return SUB
    names = {r["name"] for r in test.runs}
    return run_color(test.runs[0]["family"], names.pop()) if len(names) == 1 else family_color(families.pop())


# ── 9. The arm tests, move by move ────────────────────────────────────────────────────────
@dataclass
class Geo:
    """Column positions of one block of rows."""
    x: float
    num: float
    move: float
    track: dict
    text: float
    right: float
    words: bool = True   # False: no room for the outcome in words beside the track; a row's tooltip gives it


def geometry(size: Size, x: float, width: float, view: str) -> Geo:
    wide = size.variant == "wide"
    s = size.label
    num_w = 54 if wide else 47
    move_w = 78 if wide else 63
    tx0 = x + num_w + move_w
    if view == "words":  # the stage square at tx0, then the words
        return Geo(x, x, x + num_w, {}, tx0 + s * 1.6, x + width)
    step = 15 if wide else 12
    track, xx = {}, tx0 + step / 2
    for i, sl in enumerate(TRACK):
        if i in (6, 12):
            xx += step * 0.7
        track[sl] = xx
        xx += step
    tx = xx + (6 if wide else 4)
    return Geo(x, x, x + num_w, track, tx, x + width, words=not wide or x + width - tx >= 120)


def slot_x(geo: Geo, slot: str) -> float:
    return geo.track[slot]


def draw_row(m: Move, geo: Geo, y: float, size: Size, view: str, color: str) -> tuple[list[str], float]:
    """One rollout; returns its marks and its height."""
    s = size.label
    wide = size.variant == "wide"
    lh = 1.2 if wide else 1.3   # rows close together on a wide drawing: a test's rollouts fit on one screen
    out = [t(geo.num, y + s, f"#{m.n}", s, DIM, mono=False),
           t(geo.move, y + s, m.move.replace("->", "→"), s, INK, weight=600)]
    width = geo.right - geo.text
    if view == "track":
        cy = y + s * 0.66
        rr = 5.2 if size.variant == "wide" else 4.6
        if m.src in geo.track:  # the source: a small grey square
            sx = slot_x(geo, m.src)
            out.append(rect(sx - 3, cy - 3, 6, 6, SUB, rx=1))
        if m.dst in geo.track:  # the slot asked for: a ring
            out.append(f'<circle cx="{slot_x(geo, m.dst):.1f}" cy="{cy:.1f}" r="{rr + 2.2:.1f}" fill="none" '
                       f'stroke="{INK}" stroke-width="1.4"/>')
        if m.between:
            ex = (slot_x(geo, m.between[0]) + slot_x(geo, m.between[1])) / 2
        elif m.at in geo.track:
            ex = slot_x(geo, m.at)
        elif m.stage == "no_grasp" and m.src in geo.track:
            ex = slot_x(geo, m.src)
        else:  # picked up, but the arm log gives no place where it let go
            ex = None
        if ex is not None:
            if m.stage != "no_grasp" and m.dst in geo.track and abs(ex - slot_x(geo, m.dst)) > 1:
                out.append(line(slot_x(geo, m.dst), cy, ex, cy, color, 1.6, ' stroke-opacity="0.7"'))
            fill = {"released": f'fill="{color}"', "carried": f'fill="{color}" fill-opacity="0.35" stroke="{color}" stroke-width="1.5"',
                    "no_grasp": f'fill="{core.PANEL}" stroke="{color}" stroke-width="1.5"'}[m.stage]
            out.append(f'<circle cx="{ex:.1f}" cy="{cy:.1f}" r="{rr:.1f}" {fill}/>')
        texts = [m.short] + m.badges
        if not geo.words:   # three blocks side by side on a wide drawing: the words are the row's tooltip
            tip = f"#{m.n} {m.move.replace('->', ' to ')}: " + " · ".join(texts)
            return [f"<g><title>{esc(tip)}</title>{''.join(out)}</g>"], s * (lh + 0.12)
        parts = core.wrap(texts, width, s, sep=" · ")
        if any(text_width(p, s) > width for p in parts):  # a narrow column breaks the words too
            parts = [ln for item in texts for ln in core.wrap_text(item, width, s)]
        assert all(text_width(p, s) <= width + 6 for p in parts), f"{size.variant}: {parts} is wider than its column"
        first = len(core.wrap_text(m.short, width, s)) if len(parts) > len(core.wrap(texts, width, s, sep=" · ")) else 1
        for i, p in enumerate(parts):
            out.append(t(geo.text, y + s + i * s * lh, p, s, SUB if i < first else DIM))
        h = s * lh * max(1, len(parts)) + s * (0.12 if wide else 0.25)
    else:
        out.append(stage_mark(m.stage, geo.text - s * 1.45, y + s * 0.15, s * 0.95, color))
        head = " · ".join([m.short] + m.badges)
        quote = f"“{m.words}”" if m.words_from in ("the operator's note", "a person's eye check") else m.words
        parts = core.wrap_text(head, width, s) + core.wrap_text(quote, width, s)
        nh = len(core.wrap_text(head, width, s))
        for i, p in enumerate(parts):
            out.append(t(geo.text, y + s + i * s * lh, p, s, INK if i < nh else SUB, weight=600 if i < nh else 400,
                         italic=i >= nh and m.words_from != "the scorer, from the arm"))
        h = s * lh * len(parts) + s * (0.35 if wide else 0.45)
    return out, h


def track_heads(geo: Geo, y: float, size: Size) -> list[str]:
    s = size.label
    out = []
    for rack, slots in (("left", RACK_SLOTS[:6]), ("right", RACK_SLOTS[6:])):
        x0, x1 = slot_x(geo, slots[0]), slot_x(geo, slots[-1])
        out.append(t((x0 + x1) / 2, y, rack, s, SUB, "middle"))
        for sl in slots:
            held = sl in results.HELD_OUT
            out.append(t(slot_x(geo, sl), y + s * 1.25, sl[1], s, DIM if held else INK, "middle", 400 if held else 600,
                         mono=True))
    out.append(t(slot_x(geo, "bin"), y + s * 1.25, "bin", s, INK, "middle", 600))
    return out


def overview(tests: list[Test], current: str, size: Size, y: float) -> tuple[list[str], float]:
    """Every test as a stacked bar of its stages; a pick on one shows that test."""
    wide = size.variant == "wide"
    s, pad, w = size.label, size.pad, size.w
    per_row = len(tests) if wide else 3
    gap = 10 if wide else 6
    cw = (w - 2 * pad - gap * (per_row - 1)) / per_row
    out = []
    for i, x in enumerate(tests):
        cx = pad + (i % per_row) * (cw + gap)
        cy = y + (i // per_row) * (s * 3.4 + 10)
        col = test_color(x)
        st = stage_counts(x)
        n = len(x.moves)
        g = [rect(cx, cy, cw, s * 3.4, core.PANEL, INK if x.key == current else LINE, 2.2 if x.key == current else 1, rx=6),
             t(cx + 8, cy + s * 1.2, x.label, s, INK if x.key == current else SUB, weight=650 if x.key == current else 400),
             t(cx + cw - 8, cy + s * 1.2, str(n), s, DIM, "end", mono=True)]
        bx, bw, by, bh = cx + 8, cw - 16, cy + s * 1.85, s * 0.95
        v = 0
        for kind, _label in STAGES:
            k = st[kind]
            if k:
                x0 = bx + bw * v / n
                ww = bw * k / n
                g.append(bar(kind, x0, by, ww, bh, col))
            v += k
        label = (f"Show the test of {x.label}: {n} rollouts, {st['released']} in the asked slot, {st['carried']} picked up "
                 f"but not in it, {st['no_grasp']} never picked up")
        out.append(core.clickable("".join(g), {"test": x.key}, label))
    rows_n = -(-len(tests) // per_row)
    return out, y + rows_n * (s * 3.4 + 10)


def bar(kind: str, x: float, y: float, w: float, h: float, color: str) -> str:
    if kind == "released":
        return rect(x, y, w, h, color)
    if kind == "carried":
        return rect(x, y, w, h, color, extra=' fill-opacity="0.35"')
    return rect(x + 0.75, y + 0.75, max(w - 1.5, 0.5), h - 1.5, "none", color, 1.5)


def draw_test(tests: list[Test], test: Test, view: str, size: Size, fid: str) -> str:
    wide = size.variant == "wide"
    s, pad, w = size.label, size.pad, size.w
    sid = f"{fid}-{test.key}-{view}-{size.variant}"
    body, y = [], pad
    if wide:   # the Test buttons pick a test, and Figure 10 draws every test's bar
        y -= s * 0.7
    else:
        body.append(t(pad, y + s, "The arm tests: pick one", s, SUB))
        ov, y = overview(tests, test.key, size, y + s * 1.7)
        body.extend(ov)
    color = test_color(test)
    st = stage_counts(test)
    n = len(test.moves)
    y += s * 1.6
    y = lines(body, pad, y + size.head * 0.6, test.title, w - 2 * pad, size.head, color, weight=650)
    untrained = sum(not m.trained for m in test.moves)
    facts = (f"{n} rollouts: {st['released']} in the asked slot, {st['carried']} picked up but not in it, "
             f"{st['no_grasp']} never picked it up; {untrained} on untrained moves. Scored from {test.scored_from}"
             + (f"; {test.restarts} restarts left out" if test.restarts > 1 else
                "; 1 restart left out" if test.restarts == 1 else "") + f". {test.note}")
    y = lines(body, pad, y + s * (1.45 if wide else 1.6), facts, w - 2 * pad, s, INK)
    # Key of the marks.
    y += s * (1.6 if wide else 1.8)
    if view == "track":
        rr = 5.2 if wide else 4.6
        key_items = [(lambda x, b: rect(x, b - s * 0.45, 6, 6, SUB, rx=1), "source"),
                     (lambda x, b: f'<circle cx="{x + 5:.1f}" cy="{b - s * 0.3:.1f}" r="{rr + 2:.1f}" fill="none" stroke="{INK}" stroke-width="1.4"/>',
                      "slot asked for"),
                     (lambda x, b: f'<circle cx="{x + 5:.1f}" cy="{b - s * 0.3:.1f}" r="{rr:.1f}" fill="{color}"/>',
                      "ended in it"),
                     (lambda x, b: f'<circle cx="{x + 5:.1f}" cy="{b - s * 0.3:.1f}" r="{rr:.1f}" fill="{color}" fill-opacity="0.35" stroke="{color}" stroke-width="1.5"/>',
                      "ended elsewhere" if test.scored_from != "the arm" else "let go elsewhere"),
                     (lambda x, b: f'<circle cx="{x + 5:.1f}" cy="{b - s * 0.3:.1f}" r="{rr:.1f}" fill="none" stroke="{color}" stroke-width="1.5"/>',
                      "never picked up")]
        x = pad
        for draw_mark, label in key_items:
            wl = 20 + text_width(label, s)
            if x + wl > w - pad:
                x, y = pad, y + s * 1.5
            body.append(draw_mark(x, y))
            body.append(t(x + 18, y, label, s, SUB))
            x += wl + (22 if wide else 12)
        if test.scored_from == "the arm":
            y = lines(body, pad, y + s * 1.5, "For a rollout scored from the arm the dot is where the arm let go or held "
                      "the vial, not where the vial ended.", w - 2 * pad, s, DIM)
    else:
        y = lines(body, pad, y, "Each rollout with its outcome and, in italics, "
                  + ("the operator's note, as written." if test.scored_from != "the arm" else
                     "a person's eye check where one was made; otherwise the scorer's reading of the arm."),
                  w - 2 * pad, s, DIM)
    # The rows: one per rollout, in two blocks side by side on a wide drawing, three where it ended.
    y += s * (1.3 if wide else 1.6)
    blocks = (3 if view == "track" else 2) if wide else 1
    bgap = 30 if blocks < 3 else 24
    bw = (w - 2 * pad - bgap * (blocks - 1)) / blocks
    geos = [geometry(size, pad + i * (bw + bgap), bw, view) for i in range(blocks)]
    items = []  # (kind, payload): a run's heading or a rollout
    multi = len(test.runs) > 1
    for r in test.runs:
        ms = [m for m in test.moves if m.run is r]
        if multi:
            k = sum(m.stage == "released" for m in ms)
            items.append(("head", f"{r['label']}: {len(ms)} rollout{'s' if len(ms) != 1 else ''}, {k} in the asked slot", r))
        items.extend(("move", m, r) for m in ms)
    # Heights first, then split at the middle.
    def height(item, geo):
        if item[0] == "head":
            return s * 1.3 * len(core.wrap_text(item[1], geo.right - geo.x, s)) + s * 0.6
        return draw_row(item[1], geo, 0, size, view, color)[1]
    hs = [height(it, geos[0]) for it in items]
    total = sum(hs)
    bounds, acc = [0], 0
    for i, h in enumerate(hs):   # each block about as tall as the others; a run's heading never ends a block
        if len(bounds) < blocks and acc + h / 2 > total * len(bounds) / blocks:
            j = i
            while j > 0 and items[j - 1][0] == "head":
                j -= 1
            bounds.append(j)
        acc += h
    bounds += [len(items)] * (blocks + 1 - len(bounds))
    columns = [items[a:b] for a, b in zip(bounds, bounds[1:])]
    for col in columns[1:]:
        if multi and col and col[0][0] == "move":  # a run that goes on in the next block
            r = col[0][2]
            col.insert(0, ("head", f"{r['label']}, continued", r))
    top = y
    ends = []
    marks = []
    for geo, col in zip(geos, columns):
        yy = top
        if view == "track":
            body.extend(track_heads(geo, yy + s, size))
            yy += s * (2.45 if wide else 2.6)
            guide_top = yy
        guides_at = len(body)
        for item in col:
            if item[0] == "head":
                yy += s * 0.3
                yy = lines(body, geo.x, yy + s, item[1], geo.right - geo.x, s, run_color(item[2]["family"], item[2]["name"]),
                           weight=600) + s * 0.4
                continue
            m = item[1]
            mc = run_color(m.run["family"], m.run["name"])
            out, h = draw_row(m, geo, yy, size, view, mc)
            band = rect(geo.x - 4, yy - 1, geo.right - geo.x + 8, h, INK, rx=3, extra=' fill-opacity="0.09"')
            if not m.trained:
                body.append(core.layer("mark", "untrained", band, False))
            if m.redo:  # a dashed frame, so that both marks stay apart when both are on
                body.append(core.layer("mark", "redo", rect(geo.x - 3, yy, geo.right - geo.x + 6, h - 2, "none", INK, 1.3,
                                                            rx=3, extra=' stroke-dasharray="5 4"'), False))
            if test.key == "7dec" and m.dst[1:] in ("4", "5"):
                marks.append(core.highlight("far", geo.x - 6, yy - 2, geo.right - geo.x + 12, h + 2, 4))
            body.extend(out)
            yy += h
        if view == "track":
            body[guides_at:guides_at] = [line(slot_x(geo, sl), guide_top - 4, slot_x(geo, sl), yy, LINE, 1,
                                              ' stroke-opacity="0.6"') for sl in TRACK]  # under the marks
        ends.append(yy)
    body.extend(marks)
    y = max(ends) + s * (0.3 if wide else 0.6)
    st_text = "; ".join(f"#{m.n} {m.move.replace('->', ' to ')}: {m.short}" + (f" ({', '.join(m.badges)})" if m.badges else "")
                        for m in test.moves)
    desc = f"{test.title}. {facts} Each rollout: {st_text}."
    if view == "words":
        desc = f"{test.title}. {facts} Each rollout in words: " + "; ".join(
            f"#{m.n} {m.move.replace('->', ' to ')}, {m.short}: {m.words}" for m in test.moves) + "."
    return core.svg(sid, size, y + pad * 0.6, f"The rollouts of the arm test of {test.label}, one by one", desc,
                    body)


VIEWS = (("track", "Where it ended"), ("words", "In words"))


@figure(9, "results", "arm-tests", ["results.json", "rollouts.json", "experiments.json", RESULTS_RECORD])
def arm_tests(data: core.Data) -> Drawn:
    tests = tests_of(data)
    fid = "fig-arm-tests"
    panels = [Panel(f"{x.key}-{v}", f"the test of {x.label}, {label.lower()}", draw_test(tests, x, v, WIDE, fid),
                    draw_test(tests, x, v, PHONE, fid)) for x in tests for v, label in VIEWS]
    controls = [Row("test", "Test", [Option(x.key, x.label, color=None if test_color(x) == SUB else test_color(x))
                                     for x in tests]),
                Row("view", "Show", [Option(v, label) for v, label in VIEWS]),
                Row("mark", "Mark", [Option("untrained", "Untrained moves"), Option("redo", "Restarts and retries")],
                    multi=True)]
    by = {x.key: x for x in tests}
    takeaways = []
    apple = by["7dec"]
    far = [m for m in apple.moves if m.dst[1:] in ("4", "5")]
    st = stage_counts(apple)
    if premise(len(far) == 20 and not any(m.stage == "released" for m in far) and st["no_grasp"] == 2,
               "on 7 Dec none of the 20 vials asked for slot 4 or 5 ended there"):
        takeaways.append(Takeaway("7 Dec: picked up, then short",
                                  f"None of {len(far)} at slot 4 or 5.", {"test": "7dec", "view": "track"}, ["far"]))
    octo = by["oct"]
    so = stage_counts(octo)
    if premise(so["no_grasp"] == 57 and len(octo.moves) == 77, "in October 57 of 77 rollouts never picked the vial up"):
        takeaways.append(Takeaway("October: the grasp",
                                  f"{so['no_grasp']} of {len(octo.moves)} never picked up.", {"test": "oct", "view": "track"}, []))
    bagel = by["24nov"]
    if premise(bagel.restarts == 5, "Plain Bagel had 5 restarts on 24 Nov"):
        takeaways.append(Takeaway("Restarts and retries",
                                  f"{bagel.restarts} restarts, left out.",
                                  {"test": "24nov", "view": "track", "mark": "redo"}, []))
    body = core.explorer_body(fid, controls, panels, {"test": "7dec", "view": "track"}, "{test}-{view}", None, takeaways)
    caption = ("Every scored rollout, test by test: a grey square at the source, a ring at the slot asked for and a dot "
               "where the vial ended, solid in the asked slot, pale elsewhere, outlined if never picked up. The colour "
               "names the run; October, with π0.5 and FLUX 3 Action runs, is grey.")
    return Drawn(body, caption, "The arm tests, rollout by rollout")


@claim(RESULTS_PAGE, "never picked the vial up in {} of the {} rollouts of October and {} of the {} of 4 November",
       ["results.json", "rollouts.json", "experiments.json"])
def _october(data):
    by = {x.key: x for x in tests_of(data)}
    o, n = by["oct"], by["4nov"]
    return stage_counts(o)["no_grasp"], len(o.moves), stage_counts(n)["no_grasp"], len(n.moves)


@claim(RESULTS_PAGE, "Plain Bagel and the two Isaac runs never picked it up in {} to {} of a test's rollouts",
       ["results.json", "rollouts.json", "experiments.json"])
def _later(data):
    by = {x.key: x for x in tests_of(data)}
    counts = [stage_counts(by[k])["no_grasp"] for k in ("9nov", "24nov", "25nov", "7dec")]
    return min(counts), max(counts)


# ── 10. Trained and untrained moves, test by test ─────────────────────────────────────────
def split_counts(test: Test, trained: bool | None) -> tuple[int, int, int, int]:
    ms = [m for m in test.moves if trained is None or m.trained == trained]
    return (len(ms),) + tuple(sum(m.stage == k for m in ms) for k, _l in STAGES)


@figure(10, "results", "trained-moves", ["results.json", "rollouts.json", "experiments.json", RESULTS_RECORD])
def trained_moves(data: core.Data) -> Drawn:
    tests = tests_of(data)
    for x in tests:  # every row of the record's table of trained and untrained moves, rebuilt from the data
        cells = " | ".join(str(v) for v in split_counts(x, True) + split_counts(x, False))
        results.says(data, RESULTS_RECORD, f"| {RECORD_TEST[x.key][0]} | {cells} |")
    assert len(tests) == 7, "the caption says seven tests"
    by = {x.key: x for x in tests}
    for k in ("9nov", "24nov", "25nov", "7dec"):  # the record and the page: untrained moves end in the slot less often
        (nt, kt, *_r), (nu, ku, *_r2) = split_counts(by[k], True), split_counts(by[k], False)
        assert ku / nu < kt / nt, f"{k}: untrained moves no longer do worse than trained ones"
    fid = "fig-trained-moves"
    top = max(len(x.moves) for x in tests)

    def draw(view: str, size: Size) -> str:
        wide = size.variant == "wide"
        s, pad, w = size.label, size.pad, size.w
        sid = f"{fid}-{view}-{size.variant}"
        body = []
        leg, y = results.stage_legend(SUB).draw(size, pad)
        body.append(leg)
        if wide:   # the caption says what a bar is
            y += s * 0.3
        else:
            y = lines(body, pad, y + s * 1.3, "One bar per test" + (", split into the moves the run's demonstrations "
                      "contain (trained) and the ones they do not (untrained)" if view == "split" else ", all its rollouts")
                      + "; its length is the number of rollouts.", w - 2 * pad, s, SUB)
            y += s * 0.8
        lab_w = 230 if wide else 0
        x0 = pad + lab_w
        x1 = w - pad - (420 if wide else 0)
        bh = s * 1.15
        marks = []
        for x in tests:
            col = test_color(x)
            parts = [(None, "all rollouts")] if view == "all" else [(True, "trained moves"), (False, "untrained moves")]
            y += s * 1.0
            if not wide:
                y += s * 0.4
                body.append(t(pad, y, x.label, s, col if col != SUB else INK, weight=650))
                y += s * 0.5
            first_y = y
            for trained, label in parts:
                n, k, c, g = split_counts(x, trained)
                if wide:
                    if trained is not False:
                        body.append(t(pad, y + bh * 0.8, x.label, s, col if col != SUB else INK, weight=650))
                    if view == "split":
                        body.append(t(pad + 110, y + bh * 0.8, label.split(" ")[0], s, SUB))
                else:
                    if view == "split":
                        body.append(t(pad, y + bh * 0.8, label.split(" ")[0], s, SUB))
                bx = x0 + (0 if wide else 86 if view == "split" else 0)
                span = (x1 - bx)
                v = 0
                for kind, cnt in zip(("released", "carried", "no_grasp"), (k, c, g)):
                    if cnt:
                        body.append(f"<g><title>{esc(x.label)}, {esc(label)}: {cnt} of {n} "
                                    f"{esc(results.STAGE_LABEL[kind])}</title>"
                                    f"{bar(kind, bx + span * v / top, y, span * cnt / top, bh, col)}</g>")
                    v += cnt
                txt = f"{n}: {k} in the asked slot, {g} never picked up" if n else "none"
                assert not wide or x1 + 14 + text_width(txt, s) <= w - pad + 8, f"{txt} runs off the drawing"
                if wide:
                    body.append(t(x1 + 14, y + bh * 0.8, txt, s, INK))
                    y += bh + 6
                else:
                    y += bh + s * 1.3
                    body.append(t(bx, y, txt, s, INK))
                    y += s * 0.5
            if x.key == "7dec":
                marks.append(core.highlight("dec", pad - 6, first_y - 6, w - 2 * pad + 12, y - first_y + 6, 6))
        body.extend(marks)
        y += s * 0.8
        desc = " ".join(f"{x.label}: " + "; ".join(
            f"{label} {n}, {k} in the asked slot, {c} picked up but not in it, {g} never picked up"
            for trained, label in ([(None, "all rollouts")] if view == "all" else
                                   [(True, "trained moves"), (False, "untrained moves")])
            for n, k, c, g in [split_counts(x, trained)]) + "." for x in tests)
        return core.svg(sid, size, y + pad * 0.6, "The arm tests by stage, on trained and untrained moves", desc, body)

    views = (("split", "Trained and untrained"), ("all", "All rollouts"))
    panels = [Panel(v, f"the tests, {label.lower()}", draw(v, WIDE), draw(v, PHONE)) for v, label in views]
    controls = [Row("view", "Bars", [Option(v, label) for v, label in views])]
    apple = {x.key: x for x in tests}["7dec"]
    (nt, kt, _ct, _gt), (nu, ku, _cu, _gu) = split_counts(apple, True), split_counts(apple, False)
    takeaways = []
    if premise(kt / nt > ku / nu, "Isaac Apple does better on trained moves than on untrained ones"):
        takeaways.append(Takeaway("7 Dec, trained or not",
                                  f"Isaac Apple: {kt} of {nt} on trained moves, {ku} of {nu} on untrained.", {"view": "split"},
                                  ["dec"]))
    body = core.explorer_body(fid, controls, panels, {"view": "split"}, "{view}", None, takeaways)
    caption = ("The seven arm tests, one bar per test as long as its rollouts, by stage. <i>Trained and untrained</i> "
               "splits each test into the moves its run's demonstrations contain and the moves they do not; <i>All "
               "rollouts</i> joins them. Colours as in <a href=\"#fig-arm-tests\">Figure 9</a>.")
    return Drawn(body, caption, "The arm tests by stage, on trained and untrained moves")
