"""Figures and claims of the Results page (docs/topics/results/index.md)."""
from __future__ import annotations

import collections
import math

import core
from core import DIM, INK, LINE, PHONE, SUB, WIDE, Drawn, Legend, Option, Panel, Row, Size, Takeaway
from core import claim, esc, family_color, figure, run_color, hatch, js_round, line, pct, premise, rect, t, text_width

# The score, as src/lib/score.ts defines it (agreed with the supervisor on 24 Nov 2026).
RACK_SLOTS = [f"{rack}{n}" for rack in "LR" for n in range(1, 7)]
HELD_OUT = [s for s in RACK_SLOTS if s[1] in "245"]
TRAINED = [s for s in RACK_SLOTS if s not in HELD_OUT]
MIN_PER_SLOT, PASS_MARK = 10, 0.7
FAMILY_ORDER = ("isaac", "pi05", "flux")


def share(by: dict, slot: str) -> float | None:
    got = by.get(slot)
    return got["released"] / got["rollouts"] if got and got["rollouts"] else None


def mean_share(by: dict, slots: list[str]) -> float | None:
    shares = [x for x in (share(by, s) for s in slots) if x is not None]
    return sum(shares) / len(shares) if shares else None


def score(by: dict) -> dict:
    """scoreRun of src/lib/score.ts."""
    total = mean_share(by, RACK_SLOTS)
    short = sum(1 for s in RACK_SLOTS if by.get(s, {}).get("rollouts", 0) < MIN_PER_SLOT)
    verdict = "disqualified" if short else "passed" if total is not None and total >= PASS_MARK else "below"
    text = ("Passed" if verdict == "passed" else f"Below {js_round(PASS_MARK * 100)}%" if verdict == "below"
            else f"Disqualified: under {MIN_PER_SLOT} rollouts at {short} of 12 slots")
    return {"total": total, "trained": mean_share(by, TRAINED), "held": mean_share(by, HELD_OUT), "short": short,
            "verdict": verdict, "text": text}


def check_row(row: dict, demo_sets: dict) -> None:
    by = row["by_destination"]
    assert set(by) <= set(RACK_SLOTS) | {"bin"}, f"{row['key']}: a destination outside the table"
    for kind in ("rollouts", "released"):
        assert sum(v[kind] for v in by.values()) == row[kind], f"{row['key']}: {kind} per slot do not add up"
    assert sum(row["stages"].values()) == row["rollouts"], f"{row['key']}: stages do not add up"
    assert all(0 <= v["released"] <= v["rollouts"] for v in by.values()), f"{row['key']}: more in the slot than asked"
    demos = demo_sets.get(row.get("train_set") or "")
    if demos:  # the held-out slots are the ones no demonstration ended in
        trained = {s for s in demos["per_destination"] if s != "bin"}
        assert trained == set(TRAINED), f"{row['key']}: its training set's destinations are not slots 1, 3 and 6"


def slot_bar(kind: str, x, y, w, h, color: str, pid: str) -> str:
    if kind == "trained":
        return rect(x, y, w, h, color, rx=2)
    return rect(x, y, w, h, f"url(#{pid})", color, 1.5, rx=2, extra=' stroke-dasharray="5 3"')


def legend(color: str, pid: str) -> Legend:
    def swatch(kind):
        return lambda x, base, s: slot_bar(kind, x + s * 0.15, base - s * 0.85, s * 1.1, s * 0.95, color, pid)

    def untried(x, base, s):
        return rect(x + s * 0.15, base - s * 0.85, s * 1.1, s * 0.95, "none", DIM, 1.5, rx=2,
                    extra=' stroke-dasharray="3 3"')

    return Legend([(swatch("trained"), "trained slot: 1, 3 or 6, a destination in the demonstrations",
                    "trained slot: 1, 3, 6"),
                   (swatch("held"), "held-out slot: 2, 4 or 5, never a destination in training", "held-out slot: 2, 4, 5"),
                   (untried, "not tried")])


def rack_chart(body: list, slots: list[str], by: dict, color: str, pid: str, size: Size,
               x0: float, x1: float, y0: float, y1: float, marks: dict) -> None:
    """Bars of the share in the asked slot, one per slot; `marks` collects each slot's column for highlights."""
    s = size.label
    step = (x1 - x0) / len(slots)
    bw = step * 0.62
    for i, slot in enumerate(slots):
        cx = x0 + step * (i + 0.5)
        got = by.get(slot, {"rollouts": 0, "released": 0})
        n, k = got["rollouts"], got["released"]
        kind = "held" if slot in HELD_OUT else "trained"
        name = f"{slot}, {'held out' if kind == 'held' else 'trained'}"
        if n:
            h = (y1 - y0) * k / n
            bar = slot_bar(kind, cx - bw / 2, y1 - max(h, 2), bw, max(h, 2), color, pid)
            body.append(f'<g><title>{esc(name)}: {k} of {n} in the asked slot, {pct(k / n)}</title>{bar}</g>')
            body.append(t(cx, y1 - h - s * 0.45, pct(k / n), s, INK, "middle", mono=True))
            count = f"{k}/{n}"
        else:
            box = rect(cx - bw / 2, y1 - s * 1.3, bw, s * 1.3, "none", DIM, 1.5, rx=2, extra=' stroke-dasharray="3 3"')
            body.append(f"<g><title>{esc(name)}: not tried</title>{box}</g>")
            count = "–"
        body.append(t(cx, y1 + s * 1.3, slot, s, INK, "middle", 600))
        body.append(t(cx, y1 + s * 2.55, count, s, SUB, "middle", mono=True))
        marks[slot] = (cx - step / 2 + 2, step - 4)


def draw_row(fid: str, row: dict, size: Size) -> str:
    wide = size.variant == "wide"
    by, color = row["by_destination"], run_color(row["family"], row["name"])
    s, pad = size.label, size.pad
    sid = f"{fid}-{row['key']}-{size.variant}"
    pid = f"{sid}-hatch"
    sc = score(by)
    body, y = [], pad
    if wide:   # one line of legend: the phone's short labels; the caption says what a held-out slot is
        leg, y = Legend([(it[0], it[-1]) for it in legend(color, pid).items]).draw(size, y)
    else:
        leg, y = legend(color, pid).draw(size, y)
    body.append(leg)
    bin_n = by.get("bin", {}).get("rollouts", 0)
    rack_n = row["rollouts"] - bin_n
    rack_k = sum(by[sl]["released"] for sl in RACK_SLOTS if sl in by)
    head = f"{row['name']} · {row['short']}"
    detail = f"{core.FAMILY_NAME[row['family']]} · n = {row['rollouts']} rollouts, {row['released']} in the asked slot"
    y += size.head * (1.75 if wide else 2.1)
    body.append(t(pad, y, head, size.head, INK, weight=650))
    if wide:
        body.append(t(pad + text_width(head, size.head, weight=650) + 18, y, detail, s, SUB))
    else:
        for part in core.wrap(detail.split(" · "), size.w - 2 * pad, s):
            y += s * 1.5
            body.append(t(pad, y, part, s, SUB))
    marks = {}
    if wide:
        top = y + s * 3.3
        x0, x1, y0, y1 = 96, 940, top, top + 150
        body.append(t(pad, y0 - s * 1.55, "Share of the rollouts asked for the slot that ended in it", s, SUB))
        for v in (0, 0.5, 1):
            yy = y1 - (y1 - y0) * v
            body.append(line(x0, yy, x1, yy, LINE, 1))
            body.append(t(x0 - 10, yy + s * 0.35, f"{js_round(v * 100)}%", s, DIM, "end", mono=True))
        gap = 36
        half = (x1 - x0 - gap) / 2
        rack_chart(body, RACK_SLOTS[:6], by, color, pid, size, x0, x0 + half, y0, y1, marks)
        rack_chart(body, RACK_SLOTS[6:], by, color, pid, size, x1 - half, x1, y0, y1, marks)
        bottom = y1 + s * 2.9   # L1 to L6 is the left rack, R1 to R6 the right; the caption says it
        cols = (y0, y1, [(x0, x1)])
        sx0 = 980
    else:
        bottom = y + s * 0.6
        cols = None
        for rack, slots in (("left rack", RACK_SLOTS[:6]), ("right rack", RACK_SLOTS[6:])):
            top = bottom + s * 4.0
            x0, x1, y0, y1 = 56, size.w - pad, top, top + 130
            body.append(t(pad, y0 - s * 2.1, f"{rack}, share in the asked slot", s, SUB))
            for v in (0, 0.5, 1):
                yy = y1 - (y1 - y0) * v
                body.append(line(x0, yy, x1, yy, LINE, 1))
                body.append(t(x0 - 6, yy + s * 0.35, f"{js_round(v * 100)}%", s, DIM, "end", mono=True))
            rack_chart(body, slots, by, color, pid, size, x0, x1, y0, y1, marks)
            bottom = y1 + s * 3.0
            cols = cols or {}
            cols[rack] = (y0, y1)
        sx0 = pad
    # The score and its two halves, as short bars on one 0-100% scale.
    parts = [("trained slots", sc["trained"], "trained"), ("held-out slots", sc["held"], "held")]
    if wide:
        sy = y0 - s * 0.6
        body.append(t(sx0, sy, "Score", s, SUB))
        body.append(t(sx0, sy + 50, pct(sc["total"]) if sc["total"] is not None else "–", 42, INK, mono=True, weight=600))
        sy += 50 + s * 2.0
        bar_w = size.w - pad - sx0
        for label, value, kind in parts:
            body.append(t(sx0, sy, label, s, SUB))
            sy += s * 0.5
            if value is not None:
                body.append(slot_bar(kind, sx0, sy, max(bar_w * value * 0.62, 2), s * 0.9, color, pid))
                body.append(t(sx0 + max(bar_w * value * 0.62, 2) + 8, sy + s * 0.8, pct(value), s, INK, mono=True))
            else:
                body.append(t(sx0, sy + s * 0.8, "not tried", s, DIM))
            sy += s * 2.3
    else:
        sy = bottom + s * 2.0
        body.append(t(sx0, sy, f"Score {pct(sc['total']) if sc['total'] is not None else '–'}", size.head, INK, weight=650))
        bar_w = size.w - 2 * pad - 150
        for label, value, kind in parts:
            sy += s * 1.7
            body.append(t(sx0, sy, label, s, SUB))
            if value is not None:
                w = max(bar_w * value, 2)
                body.append(slot_bar(kind, sx0 + 130, sy - s * 0.8, w, s * 0.9, color, pid))
                body.append(t(sx0 + 138 + w, sy, pct(value), s, INK, mono=True))
            else:
                body.append(t(sx0 + 130, sy, "not tried", s, DIM))
        bottom = sy + s * 0.4
    # Highlights a takeaway card can light: the held-out slots, slots 4 and 5, R6.
    def column_box(slots, mark):
        for sl in slots:
            x, w = marks[sl]
            if wide:
                body.append(core.highlight(mark, x, y0 - s * 2.0, w, y1 - y0 + s * 4.8))
            else:
                ya, yb = cols["left rack" if sl[0] == "L" else "right rack"]
                body.append(core.highlight(mark, x, ya - s * 0.6, w, yb - ya + s * 3.6))
    column_box(HELD_OUT, "held")
    column_box(["R6"], "r6")
    for rack in "LR":
        (xa, _wa), (xb, wb) = marks[f"{rack}4"], marks[f"{rack}5"]
        if wide:
            body.append(core.highlight("s45", xa, y0 - s * 2.0, xb + wb - xa, y1 - y0 + s * 4.8))
        else:
            ya, yb = cols["left rack" if rack == "L" else "right rack"]
            body.append(core.highlight("s45", xa, ya - s * 0.6, xb + wb - xa, yb - ya + s * 3.6))
    # Notes: the verdict, and n beyond the rack slots.
    notes = [f"{sc['text']}."]
    if bin_n:
        notes.append(f"{bin_n} of the {row['rollouts']} rollouts asked for the bin, which the score leaves out.")
    if not wide:   # wide: the caption says it
        notes.append("The score is the mean share over the rack slots tried.")
    ny = bottom + s * (1.3 if wide else 1.6)
    for ln in core.wrap_text(" ".join(notes), size.w - 2 * pad, s):
        body.append(t(pad, ny, ln, s, SUB))
        ny += s * 1.45
    height = ny + pad * 0.4 - (s * 0.6 if wide else 0)
    tried = [sl for sl in RACK_SLOTS if by.get(sl, {}).get("rollouts")]
    per_slot = ", ".join(f"{sl} {by[sl]['released']} of {by[sl]['rollouts']}" for sl in tried)
    title = f"{row['label']}: the share in the asked slot at each of the 12 rack slots"
    desc = (f"{row['label']}, n = {row['rollouts']} rollouts, {row['released']} in the asked slot; {rack_n} asked for a "
            f"rack slot, {rack_k} of them ended in it. In the asked slot, per slot: {per_slot or 'no rack slot tried'}. "
            f"Not tried: {', '.join(sl for sl in RACK_SLOTS if sl not in tried) or 'none'}. "
            f"Score {pct(sc['total']) if sc['total'] is not None else 'none'}; trained slots "
            f"{pct(sc['trained']) if sc['trained'] is not None else 'not tried'}, held-out slots "
            f"{pct(sc['held']) if sc['held'] is not None else 'not tried'}. {sc['text']}.")
    return core.svg(sid, size, height, title, desc, body, defs=hatch(pid, color))


def models_of(rows: list[dict]) -> list[tuple[str, list[dict]]]:
    """The runs grouped by model: Isaac, then π0.5, then FLUX, each by its rollouts, most first."""
    groups: dict[str, list[dict]] = {}
    for r in rows:
        groups.setdefault(r["model"], []).append(r)
    for runs in groups.values():
        runs.sort(key=lambda r: (r["step"], r["mode"] != "sync", r["ema"]))
    return sorted(groups.items(), key=lambda kv: (FAMILY_ORDER.index(kv[1][0]["family"]),
                                                   -sum(r["rollouts"] for r in kv[1]), kv[1][0]["name"]))


def default_of(runs: list[dict]) -> dict:
    return max(runs, key=lambda r: (r["rollouts"], -runs.index(r)))


@figure(6, "results", "run-slots", ["results.json"])
def run_slots(data: core.Data) -> Drawn:
    res = data.json("results.json")
    rows = res["rows"]
    for r in rows:
        check_row(r, res["demo_sets"])
    by_key = {r["key"]: r for r in rows}
    fid = "fig-run-slots"
    # The run the website's Results page opens on (topRunKey): the highest score, then the most rollouts.
    top = max(rows, key=lambda r: (score(r["by_destination"])["total"] or 0, r["rollouts"]))
    groups = models_of(rows)
    panels = [Panel(r["key"], r["label"], draw_row(fid, r, WIDE), draw_row(fid, r, PHONE))
              for _m, runs in groups for r in runs]
    # No colour dot: without it the twelve models take two lines of buttons, not three; the heading of the
    # drawing names the run.
    models = [Option(m, runs[0]["name"]) for m, runs in groups]
    ckpts = lambda key: [Option(r["key"], r["short"], when=f"{key}={m}", default=r is default_of(runs))
                         for m, runs in groups for r in runs]
    controls = [Row("model", "Run", models), Row("ckpt", "Checkpoint", ckpts("model")),
                Row("cmodel", "Compare with", models + [Option("none", "None")]),   # None last: two lines of buttons
                Row("cckpt", "Its checkpoint", ckpts("cmodel"), when="cmodel!=none")]
    # Takeaways, each number from the data.
    bagel, apple, expert = (by_key[k] for k in ("plain-bagel-16000-sync", "isaac-apple-26000-sync",
                                                 "isaac-expert-21000-sync"))
    sb = score(bagel["by_destination"])
    far = lambda r: tuple(sum(r["by_destination"].get(sl, {}).get(k, 0) for sl in ("L4", "L5", "R4", "R5"))
                          for k in ("released", "rollouts"))
    (ak, an), (ek, en) = far(apple), far(expert)
    full = [(r["key"], sl) for r in rows for sl in RACK_SLOTS
            if r["by_destination"].get(sl, {}).get("rollouts", 0) >= MIN_PER_SLOT]
    pick = lambda r, c="": {f"{c}model": r["model"], f"{c}ckpt": r["key"]}
    takeaways = []
    if premise(sb["trained"] is not None and sb["held"] is not None and sb["held"] < sb["trained"],
               "Plain Bagel does worse at the held-out slots than at the trained ones"):
        takeaways.append(Takeaway(
            "Trained against held-out slots",
            f"{bagel['name']}: {pct(sb['trained'])} against {pct(sb['held'])}.", {**pick(bagel), "cmodel": "none"}, ["held"]))
    if premise(an > 0 and en > 0, "both Isaac models were asked for slot 4 or 5"):
        takeaways.append(Takeaway(
            "Slots 4 and 5",
            f"{apple['name']} {ak} of {an}, Expert {ek} of {en}.", {**pick(apple), **pick(expert, "c")}, ["s45"]))
    if premise(full == [("plain-bagel-16000-sync", "R6")], "only Plain Bagel's R6 has 10 rollouts"):
        takeaways.append(Takeaway(
            "One slot with 10 rollouts",
            f"Only {bagel['name']}'s R6.", {**pick(bagel), "cmodel": "none"}, ["r6"]))
    state = {**pick(top), "cmodel": "none", "cckpt": ""}
    body = core.explorer_body(fid, controls, panels, state, "{ckpt}", "{cckpt}", takeaways)
    caption = ("The picked run's share of rollouts that ended in the asked slot at each rack slot, L1 to L6 on the left "
               "rack and R1 to R6 on the right, with the count under each (in it / asked). Hatched: the held-out slots. The "
               "score is the mean share over the slots tried, as on the website, without the bin.")
    return Drawn(body, caption, "The share in the asked slot at each rack slot, run by run")


# Both results claims are readings of the arm tests up to 7 December, written in dated sentences. When a new arm
# test changes them, the check names the sentence: give the page the new reading, or drop the claim here and
# leave the sentence as the dated reading it is.
@claim("docs/topics/results/index.md", "in the asked slot in {} of the {} moves on which Isaac 0.5 Expert had {}",
       ["results.json"])
def isaac_apple_against_expert(data):
    rows = {r["key"]: r for r in data.json("results.json")["rows"]}
    apple, expert = rows["isaac-apple-26000-sync"], rows["isaac-expert-21000-sync"]
    n = apple["rollouts"] if apple["rollouts"] == expert["rollouts"] else f"{apple['rollouts']} (against {expert['rollouts']})"
    return apple["released"], n, expert["released"]


@claim("docs/topics/results/index.md", "only {} had {} rollouts at a rack slot, {}", ["results.json"])
def only_full_slot(data):
    rows = data.json("results.json")["rows"]
    full = [(r["name"], sl) for r in rows for sl in RACK_SLOTS
            if r["by_destination"].get(sl, {}).get("rollouts", 0) >= MIN_PER_SLOT]
    if len(full) != 1:
        return " and ".join(n for n, _ in full) or "no run", MIN_PER_SLOT, ", ".join(sl for _, sl in full) or "none"
    return full[0][0], MIN_PER_SLOT, full[0][1]


# ── Shared marks of the Results page's figures ─────────────────────────────────────────────
# A rollout's stage is told by fill, in the run's colour, as on the Training page: solid in the
# asked slot, a pale fill with an outline when picked up but not in it, an outline alone when
# never picked up.
STAGES = (("released", "in the asked slot"), ("carried", "picked up, not in the asked slot"),
          ("no_grasp", "never picked it up"))
STAGE_LABEL = dict(STAGES)
RESULTS_PAGE = "docs/topics/results/index.md"
RESULTS_RECORD = "docs/topics/results/results.md"


def stage_mark(kind: str, x: float, y: float, q: float, color: str, extra: str = "") -> str:
    """One rollout as a square of side q at (x, y), filled by its stage."""
    if kind == "released":
        return rect(x, y, q, q, color, rx=2, extra=extra)
    if kind == "carried":
        return rect(x + 0.75, y + 0.75, q - 1.5, q - 1.5, color, color, 1.5, rx=2, extra=' fill-opacity="0.32"' + extra)
    return rect(x + 0.75, y + 0.75, q - 1.5, q - 1.5, "none", color, 1.5, rx=2, extra=extra)


def stage_legend(color: str, short: bool = False) -> Legend:
    def sw(kind):
        return lambda x, base, s: stage_mark(kind, x + s * 0.2, base - s * 0.82, s * 0.9, color)
    phone = {"released": "in the slot", "carried": "picked up, not in it", "no_grasp": "never picked up"}
    return Legend([(sw(k), label, phone[k]) for k, label in STAGES])


def says(data: core.Data, path: str, phrase: str) -> None:
    """Stop unless the record at `path` states `phrase` (spaces collapsed)."""
    text = " ".join(data.text(path).split())
    assert " ".join(phrase.split()) in text, f"{path} no longer says “{phrase}”; fix the figure or the page"


def lines(body: list, x: float, y: float, text: str, width: float, s: float, color: str = SUB, **kw) -> float:
    """A label wrapped to `width`; returns the baseline of its last line."""
    parts = core.wrap_text(text, width, s * (1.04 if kw.get("weight", 400) >= 600 else 1))
    for i, ln in enumerate(parts):
        body.append(t(x, y + i * s * 1.4, ln, s, color, **kw))
    return y + (len(parts) - 1) * s * 1.4


def rack_counts(row: dict) -> list[int]:
    return [row["by_destination"].get(sl, {}).get("rollouts", 0) for sl in RACK_SLOTS]


def missing(row: dict) -> int:
    """Rollouts still missing for 10 at every rack slot (arithmetic; results record, readings of 2026-12-13)."""
    return sum(max(0, MIN_PER_SLOT - n) for n in rack_counts(row))


def ordered_runs(rows: list[dict]) -> list[dict]:
    return [r for _m, runs in models_of(rows) for r in runs]


# ── 1. Why every verdict is "Disqualified" ─────────────────────────────────────────────────
def takes_split(data: core.Data) -> dict:
    """The 378 takes: scored from the notes, from the arm, left out by reason, in no run."""
    res, ro = data.json("results.json"), data.json("rollouts.json")
    takes = sum(len(s["takes"]) for s in ro["sessions"])
    notes = sum(r["rollouts"] for r in res["rows"] if r["scored_by"] == "notes")
    arm = sum(r["rollouts"] for r in res["rows"] if r["scored_by"] == "arm")
    assert notes + arm == res["total"]
    left = res["left_out"]
    no_run = takes - res["total"] - sum(left.values())
    unnoted = [s for s in ro["sessions"] if s["run"].endswith("-unnoted")]
    assert no_run == sum(len(s["takes"]) for s in unnoted), "the takes in no run are no longer Isaac's first session"
    return {"takes": takes, "scored": res["total"], "notes": notes, "arm": arm, "left": left, "left_n": sum(left.values()),
            "no_run": no_run}


LEFT_OUT = (("restart", "restarts"), ("short", "under 3 s"), ("earlier_scene", "earlier layout"),
            ("unreadable", "unreadable"))


@figure(1, "results", "no-pass", ["results.json", "rollouts.json"])
def no_pass(data: core.Data) -> Drawn:
    res = data.json("results.json")
    rows = res["rows"]
    full = [(r, sl) for r in rows for sl, n in zip(RACK_SLOTS, rack_counts(r)) if n >= MIN_PER_SLOT]
    assert len(full) == 1, "the figure draws the one run with a slot of 10 rollouts"
    best, best_slot = full[0]
    rack = {r["key"]: sum(rack_counts(r)) for r in rows}
    top = max(rows, key=lambda r: rack[r["key"]])
    assert top is best and rack[best["key"]] == 71, "the run with the most rack rollouts changed; see the results record"
    isaacs = [r for r in rows if r["family"] == "isaac"]
    assert {rack[r["key"]] for r in isaacs} == {42} and len(isaacs) == 2
    need = len(RACK_SLOTS) * MIN_PER_SLOT
    sp = takes_split(data)
    assert (sp["takes"], sp["scored"], sp["notes"], sp["arm"], sp["left_n"], sp["no_run"]) == (378, 333, 201, 132, 41, 4)
    bcol, icol = run_color(best["family"], best["name"]), family_color("isaac")
    acc = core.P.accent
    title = "Why every verdict is Disqualified: rack slots with 10 rollouts, rollouts at the rack slots, and the takes"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad, w = size.label, size.pad, size.w
        sid = f"fig-no-pass-{size.variant}"
        body, y = [], pad
        # A. The best run's 12 rack slots against the 10 rollouts each needs.
        y = lines(body, pad, y + s, "Rack slots with 10 rollouts: the best run, Plain Bagel", w - 2 * pad, s)
        counts = rack_counts(best)
        gap = 8 if wide else 4
        bw = ((w * (0.56 if wide else 1)) - 2 * pad - 11 * gap - (gap * 2)) / 12
        bh = s * 2.2
        y += s * 0.8
        x = pad
        for i, (sl, n) in enumerate(zip(RACK_SLOTS, counts)):
            if i == 6:
                x += gap * 2
            if n >= MIN_PER_SLOT:
                body.append(f'<g><title>{esc(sl)}: {n} rollouts, enough</title>{rect(x, y, bw, bh, bcol, rx=3)}</g>')
                body.append(t(x + bw / 2, y + bh * 0.68, str(n), s, core.BG, "middle", 700, mono=True))
            else:
                body.append(f'<g><title>{esc(sl)}: {n} rollouts, {MIN_PER_SLOT - n} short of 10</title>'
                            f'{rect(x, y, bw, bh, "none", DIM, 1.5, rx=3, extra=" stroke-dasharray=\"4 3\"")}</g>')
                body.append(t(x + bw / 2, y + bh * 0.68, str(n), s, SUB, "middle", mono=True))
            body.append(t(x + bw / 2, y + bh + s * 1.2, sl, s, DIM, "middle"))
            x += bw + gap
        if wide:
            bx = x + 30
            body.append(t(bx, y + bh * 0.62, f"1 of {len(RACK_SLOTS)}", 40, bcol, weight=650, mono=True))
            body.append(t(bx, y + bh + s * 1.2, f"a pass needs {MIN_PER_SLOT} at all {len(RACK_SLOTS)}", s, INK))
            y += bh + s * 3.2
        else:
            y += bh + s * 2.9
            body.append(t(pad, y, f"1 of {len(RACK_SLOTS)}: a pass needs {MIN_PER_SLOT} at all {len(RACK_SLOTS)}", s, INK, weight=600))
            y += s * 1.6
        # B. Rollouts at the rack slots against the 120 a pass needs at least.
        y = lines(body, pad, y + s * 0.6, f"Rollouts asked for a rack slot, against the {need} a pass needs at least",
                  w - 2 * pad, s)
        x0, x1 = pad, w - pad
        sx = lambda v: x0 + (x1 - x0) * v / need
        bar = s * 1.3
        y += s * 0.8
        body.append(rect(x0, y, x1 - x0, bar * 2 + 6, "none", INK, 1.5, rx=3, extra=' stroke-dasharray="6 5"'))
        body.append(f'<g><title>{esc(best["label"])}: {rack[best["key"]]} rollouts asked for a rack slot</title>'
                    f'{rect(x0, y, sx(rack[best["key"]]) - x0, bar, bcol, rx=3)}</g>')
        body.append(f'<g><title>{esc(isaacs[0]["name"])} and {esc(isaacs[1]["name"])}: 42 each</title>'
                    f'{rect(x0, y + bar + 6, sx(42) - x0, bar, icol, rx=3)}</g>')
        body.append(t(sx(rack[best["key"]]) + 8, y + bar * 0.8, f"{rack[best['key']]}", s, INK, weight=700, mono=True))
        body.append(t(sx(42) + 8, y + bar * 1.8 + 6, "42", s, INK, weight=700, mono=True))
        y += bar * 2 + 6 + s * 1.4
        if wide:
            body.append(t(x0, y, "Plain Bagel, the most of any run", s, bcol, weight=600))
            body.append(t(x0 + 360, y, "Isaac 0.5 Expert and Isaac Apple", s, icol, weight=600))
            body.append(t(x1, y, f"{need}: {MIN_PER_SLOT} at each of {len(RACK_SLOTS)}", s, INK, "end", 600))
        else:
            body.append(t(x0, y, "Plain Bagel, the most of any run", s, bcol, weight=600))
            y += s * 1.4
            body.append(t(x0, y, "Isaac 0.5 Expert and Isaac Apple", s, icol, weight=600))
            y += s * 1.4
            body.append(t(x0, y, f"{need}: {MIN_PER_SLOT} at each of {len(RACK_SLOTS)} slots", s, INK, weight=600))
        # C. The takes in the data.
        y += s * 2.6
        body.append(t(pad, y, f"The {sp['takes']} takes in the data", s, SUB))
        y += s * 0.8
        tx = lambda v: x0 + (x1 - x0) * v / sp["takes"]
        segs = [("notes", sp["notes"], f"{sp['notes']} scored from the operator's notes", rect, acc, None),
                ("arm", sp["arm"], f"{sp['arm']} scored from the arm", None, acc, "0.32")]
        h = s * 1.7
        v0 = 0
        for key, n, label, _r, c, op in segs:
            extra = f' fill-opacity="{op}"' if op else ""
            body.append(f'<g><title>{esc(label)}</title>{rect(tx(v0), y, tx(v0 + n) - tx(v0), h, c, c if op else None, 1.5, extra=extra)}</g>')
            v0 += n
        for key, label in LEFT_OUT:
            n = sp["left"][key]
            body.append(f'<g><title>{n} left out: {esc(label)}</title>'
                        f'{rect(tx(v0), y, tx(v0 + n) - tx(v0), h, SUB, core.PANEL, 1, extra=" fill-opacity=\"0.55\"")}</g>')
            v0 += n
        body.append(f'<g><title>{sp["no_run"]} takes in no run</title>'
                    f'{rect(tx(v0), y, tx(v0 + sp["no_run"]) - tx(v0), h, "none", DIM, 1.5)}</g>')
        assert v0 + sp["no_run"] == sp["takes"]
        y += h
        sx_end = tx(sp["scored"])
        lx = tx(sp["scored"] + sp["left_n"] / 2)
        left_txt = (f"{sp['left_n']} left out: " + ", ".join(f"{sp['left'][k]} {lab}" for k, lab in LEFT_OUT))
        if wide:
            body.append(line(x0, y + 6, sx_end, y + 6, acc, 2))
            body.append(t(x0, y + s * 1.6, f"{sp['scored']} scored: {sp['notes']} from the operator's notes (solid), "
                                           f"{sp['arm']} from the arm (pale)", s, INK))
            body.append(line(sx_end + 2, y + 6, x1 - (tx(sp["no_run"]) - x0) - 2, y + 6, SUB, 2))
            body.append(t(x1, y + s * 3.1, left_txt, s, SUB, "end"))
            body.append(t(x1, y + s * 4.6, f"{sp['no_run']} in no run: Isaac's first session, 25 Nov", s, DIM, "end"))
            y += s * 4.6
        else:
            y += s * 1.6
            for ln in core.wrap_text(f"{sp['scored']} scored: {sp['notes']} from the operator's notes (solid), "
                                     f"{sp['arm']} from the arm (pale).", w - 2 * pad, s):
                body.append(t(x0, y, ln, s, INK))
                y += s * 1.4
            for ln in core.wrap_text(left_txt + ".", w - 2 * pad, s):
                body.append(t(x0, y, ln, s, SUB))
                y += s * 1.4
            for ln in core.wrap_text(f"{sp['no_run']} in no run: Isaac's first session, 25 Nov.", w - 2 * pad, s):
                body.append(t(x0, y, ln, s, DIM))
                y += s * 1.4
        desc = (f"Plain Bagel, the best run, has 10 rollouts at 1 of the 12 rack slots, {best_slot}; per slot: "
                + ", ".join(f"{sl} {n}" for sl, n in zip(RACK_SLOTS, counts)) +
                f". It has {rack[best['key']]} rollouts asked for a rack slot, the most of any run; Isaac 0.5 Expert and "
                f"Isaac Apple have 42 each; a pass needs at least {need}. Of the {sp['takes']} takes in the data, "
                f"{sp['scored']} are scored, {sp['notes']} from the operator's notes and {sp['arm']} from the arm; "
                f"{left_txt}; {sp['no_run']} belong to no run.")
        return core.svg(sid, size, y + pad, title, desc, body)

    k = len(RACK_SLOTS)
    caption = (f"Why no run passed. Top: the {k} rack slots of Plain Bagel, the run with the most rollouts, with the "
               f"rollouts asked for each; only {best_slot} has the {MIN_PER_SLOT} a pass needs at every slot. Middle: the "
               f"rollouts asked for a rack slot by Plain Bagel and by each Isaac run, against the {need} a pass needs at "
               f"the least, {MIN_PER_SLOT} at each of the {k}. Bottom: every take in the data, the scored ones in teal, the "
               f"ones left out in grey with the reason, and the {sp['no_run']} that belong to no run. Colours name the "
               "model family, blue π0.5 and violet Isaac 0.5.")
    panel = Panel("all", title, draw(WIDE), draw(PHONE))
    return Drawn(core.static_body(panel), caption, title)


# ── 2. Rollouts at each rack slot, every run ───────────────────────────────────────────────
CELL_MODES = (("n", "Rollouts"), ("k", "In the asked slot"), ("missing", f"Still missing for {MIN_PER_SLOT}"))
TOTAL_HEAD = {"n": "at rack slots", "k": "score", "missing": "missing"}


@figure(2, "results", "slot-counts", ["results.json", RESULTS_RECORD])
def slot_counts(data: core.Data) -> Drawn:
    res = data.json("results.json")
    rows = ordered_runs(res["rows"])
    for r in rows:
        check_row(r, res["demo_sets"])
    by_key = {r["key"]: r for r in rows}
    fid = "fig-slot-counts"
    title = "Rollouts asked for each of the 12 rack slots, every run"

    def total(r, mode):
        if mode == "n":
            return str(sum(rack_counts(r)))
        if mode == "k":
            sc = score(r["by_destination"])["total"]
            return pct(sc) if sc is not None else "–"
        return str(missing(r))

    def cell_text(r, sl, mode):
        got = r["by_destination"].get(sl)
        if not got or not got["rollouts"]:
            return str(MIN_PER_SLOT) if mode == "missing" else ""  # an untried slot misses all 10
        return {"n": str(got["rollouts"]), "k": str(got["released"]),
                "missing": str(max(0, MIN_PER_SLOT - got["rollouts"]))}[mode]

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad, w = size.label, size.pad, size.w
        sid = f"{fid}-{size.variant}"
        pid = f"{sid}-hatch"
        body, y = [], pad

        def sw_full(x, base, q):
            return rect(x + q * 0.15, base - q * 0.85, q * 1.1, q * 0.95, family_color("pi05"), rx=2)

        def sw_few(x, base, q):
            return rect(x + q * 0.15, base - q * 0.85, q * 1.1, q * 0.95, family_color("pi05"), rx=2,
                        extra=' fill-opacity="0.3"')

        def sw_none(x, base, q):
            return rect(x + q * 0.15, base - q * 0.85, q * 1.1, q * 0.95, "none", DIM, 1.2, rx=2,
                        extra=' stroke-dasharray="3 3"')

        def sw_held(x, base, q):
            return rect(x + q * 0.15, base - q * 0.85, q * 1.1, q * 0.95, f"url(#{pid})", SUB, 1, rx=2)

        if not wide:   # wide: the caption gives the key, so that all 23 runs and the buttons fit on one screen
            leg, y = Legend([(sw_full, "10 rollouts or more: enough", "10 or more"),
                             (sw_few, "fewer: paler the fewer", "fewer, paler"),
                             (sw_none, "not tried"), (sw_held, "held-out slot (heading)", "held out")]).draw(size, y)
            body.append(leg)
        if wide:   # rows close together, so that all 23 runs and the buttons fit on one screen
            lab_w, cw, rgap, tot_w = 330, 50, 14, 120
            rh = s * 1.4
        else:
            lab_w, cw, rgap, tot_w = 0, 26.5, 8, 50
            rh = s * 1.55
        x0 = pad + lab_w
        col_x = {}
        x = x0
        for i, sl in enumerate(RACK_SLOTS):
            if i == 6:
                x += rgap
            col_x[sl] = x
            x += cw
        tx = x + (12 if wide else 6)
        assert tx + tot_w <= w - pad + 1, f"{size.variant}: grid wider than the drawing"
        # Column heads.
        y += s * (1.0 if wide else 3.0)
        for sl in RACK_SLOTS:
            if sl in HELD_OUT:
                body.append(rect(col_x[sl] + 2, y - s * 1.05, cw - 4, s * 1.4, f"url(#{pid})", SUB, 1, rx=2))
            body.append(t(col_x[sl] + cw / 2, y, sl, s, INK, "middle", 600))
        for mode, _label in CELL_MODES:  # above the slot names on a phone, where the column is narrow
            hy = y if wide else y - s * 1.45
            body.append(core.layer("cells", mode, t(tx + tot_w, hy, TOTAL_HEAD[mode], s, SUB, "end"), mode == "n"))
        y += s * 0.6
        marks = {}
        model = None
        for r in rows:
            color = run_color(r["family"], r["name"])
            if r["model"] != model and model is not None:
                body.append(line(pad, y + 2, tx + tot_w, y + 2, LINE, 1))
            model = r["model"]
            if not wide:
                y += s * 1.45
                body.append(t(pad, y, r["label"], s, color, weight=600))
                y += s * 0.35
            top = y + 4
            if wide:
                body.append(t(pad, top + rh * 0.68, r["label"], s, color, weight=600))
            for sl in RACK_SLOTS:
                got = r["by_destination"].get(sl, {"rollouts": 0, "released": 0})
                n, k = got["rollouts"], got["released"]
                cx, cy, cwid, chh = col_x[sl] + 2, top, cw - 4, rh - 4
                tip = (f"{r['label']}, {sl}: {n} rollouts, {k} in the asked slot" if n
                       else f"{r['label']}, {sl}: not tried")
                if n >= MIN_PER_SLOT:
                    cell = rect(cx, cy, cwid, chh, color, rx=3)
                    ink = core.BG
                elif n:
                    cell = rect(cx, cy, cwid, chh, color, rx=3, extra=f' fill-opacity="{0.1 + 0.45 * n / MIN_PER_SLOT:.2f}"')
                    ink = INK
                else:
                    cell = rect(cx + 1, cy + 1, cwid - 2, chh - 2, "none", LINE, 1.2, rx=3, extra=' stroke-dasharray="3 3"')
                    ink = INK
                body.append(f"<g><title>{esc(tip)}</title>{cell}</g>")
                for mode, _label in CELL_MODES:
                    txt = cell_text(r, sl, mode)
                    if txt:
                        body.append(core.layer("cells", mode, t(cx + cwid / 2, cy + chh * 0.72, txt, s, ink, "middle",
                                                                 700 if n >= MIN_PER_SLOT else 400, mono=True), mode == "n"))
                marks[(r["key"], sl)] = (cx, cy, cwid, chh)
            for mode, _label in CELL_MODES:
                body.append(core.layer("cells", mode, t(tx + tot_w, top + rh * 0.68, total(r, mode), s, INK, "end", 600,
                                                         mono=True), mode == "n"))
            marks[(r["key"], "total")] = (tx, top, tot_w, rh - 4)
            y = top + rh - 4
        # Rings for the takeaways.
        x, yy, ww, hh = marks[("plain-bagel-16000-sync", "R6")]
        body.append(core.highlight("r6", x - 4, yy - 4, ww + 8, hh + 8, 5))
        for k in ("plain-bagel-16000-sync", "isaac-expert-21000-sync", "isaac-apple-26000-sync"):
            x, yy, ww, hh = marks[(k, "total")]
            body.append(core.highlight("miss", x - 4, yy - 4, ww + 8, hh + 8, 5))
        x, yy, ww, hh = marks[("mango-rice-10000-sync", "total")]
        x2, _, w2, _ = marks[("mango-rice-10000-sync", "L1")]
        body.append(core.highlight("rice", x2 - 4, yy - 4, x + ww - x2 + 8, hh + 8, 5))
        if wide:   # the caption says what a row is
            y += s * 0.15
        else:
            y += s * 1.4
            y = lines(body, pad, y + s * 0.2, "Each row is a run; a pass needs 10 rollouts in every cell of its row. "
                      "The bin is left out, as in the score.", w - 2 * pad, s, DIM)
        desc = " ".join(
            f"{r['label']}: " + ", ".join(f"{sl} {n}" for sl, n in zip(RACK_SLOTS, rack_counts(r)) if n) +
            f"; {sum(rack_counts(r))} at rack slots, {missing(r)} missing." for r in rows)
        return core.svg(sid, size, y + pad, title, "Rollouts asked for each rack slot, per run. " + desc, body,
                        defs=hatch(pid, SUB))

    panel = Panel("all", title, draw(WIDE), draw(PHONE))
    controls = [Row("cells", "Cells show", [Option(m, label) for m, label in CELL_MODES])]
    # Takeaways, each number from the data.
    bagel, expert, apple = (by_key[k] for k in ("plain-bagel-16000-sync", "isaac-expert-21000-sync",
                                                 "isaac-apple-26000-sync"))
    rice = by_key["mango-rice-10000-sync"]
    full = [(r["key"], sl) for r in rows for sl, n in zip(RACK_SLOTS, rack_counts(r)) if n >= MIN_PER_SLOT]
    others = max(n for r in rows for sl, n in zip(RACK_SLOTS, rack_counts(r)) if (r["key"], sl) not in full)
    takeaways = []
    if premise(full == [("plain-bagel-16000-sync", "R6")] and others == 9,
               "only Plain Bagel's R6 has 10 rollouts, and the next most at one slot is 9"):
        takeaways.append(Takeaway("One cell of 276 has 10",
                                  f"{bagel['name']}'s R6.", {"cells": "n"}, ["r6"]))
    if premise(missing(bagel) < missing(expert) == missing(apple) == min(missing(r) for r in rows if r is not bagel),
               "Plain Bagel is missing the fewest rollouts, then the two Isaac runs"):
        takeaways.append(Takeaway("Still missing",
                                  f"{bagel['name']} {missing(bagel)}; Isaac {missing(expert)} each.",
                                  {"cells": "missing"}, ["miss"]))
    rs = score(rice["by_destination"])
    if premise(rs["total"] == 0.5 and rice["rollouts"] == 2, "Mango Rice at 10k scores 50% on 2 rollouts"):
        takeaways.append(Takeaway("A score on 2 rollouts",
                                  f"{rice['name']}: {pct(rs['total'])} on {rice['rollouts']}.",
                                  {"cells": "k"}, ["rice"]))
    assert len(rows) * len(RACK_SLOTS) == 276
    for r in rows:  # every row of the results record's table of rack rollouts (readings of 2026-12-13)
        ns = rack_counts(r)
        says(data, RESULTS_RECORD, f"| {r['label']} | {r['rollouts']} | {sum(ns)} | {sum(n > 0 for n in ns)} | "
                                   f"{max(ns)} | {missing(r)} |")
    body = core.explorer_body(fid, controls, [panel], {"cells": "n"}, "all", None, takeaways)
    caption = (f"Every run, one row each, against the {len(RACK_SLOTS)} rack slots, the held-out slots 2, 4 and 5 hatched "
               f"in the heading; the bin is left out, as in the score. A pass needs {MIN_PER_SLOT} rollouts in every cell "
               f"of a row: a cell is solid from {MIN_PER_SLOT}, paler the fewer, dashed if not tried. <i>Cells show</i> "
               "switches the number in "
               "each cell and the last column's total.")
    return Drawn(body, caption, title)


# ── 5. Where the vial ended, per slot asked for ────────────────────────────────────────────
ENDED_EXTRA = (("beside", "beside the asked slot", ("beside", "the slot")),
               ("held", "never let go", ("never", "let go")),
               ("none", "never picked it up", ("never", "picked up")))
ASKED = RACK_SLOTS + ["bin"]


def far_counts(conf: dict) -> tuple[int, collections.Counter]:
    """The rollouts asked for slot 4 or 5, and where they ended: by slot number, or 'none'."""
    out = collections.Counter()
    for asked in ("L4", "L5", "R4", "R5"):
        for ended, n in conf.get(asked, {}).items():
            out[ended[1] if ended[:1] in "LR" and ended[1:].isdigit() else ended] += n
    return sum(out.values()), out


@figure(5, "results", "pulls", ["results.json", RESULTS_RECORD])
def pulls(data: core.Data) -> Drawn:
    res = data.json("results.json")
    rows = [r for r in ordered_runs(res["rows"]) if r["confusion"]]
    by_key = {r["key"]: r for r in rows}
    cols = RACK_SLOTS + ["bin"] + [k for k, _l, _h in ENDED_EXTRA]
    for r in rows:
        conf = r["confusion"]
        assert set(conf) <= set(ASKED), f"{r['key']}: an asked slot outside the matrix"
        assert all(set(v) <= set(cols) for v in conf.values()), f"{r['key']}: an ending outside the matrix"
        assert sum(sum(v.values()) for v in conf.values()) == r["rollouts"], f"{r['key']}: the matrix does not add up"
        for asked, v in conf.items():
            assert v.get(asked, 0) == r["by_destination"][asked]["released"], f"{r['key']} {asked}: diagonal"
            assert sum(v.values()) == r["by_destination"][asked]["rollouts"]
    fid = "fig-pulls"
    title = "Where the vial ended, for each slot asked for: the runs scored from the operator's notes"
    top = max(n for r in rows for v in r["confusion"].values() for n in v.values())

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad, w = size.label, size.pad, size.w
        sid = f"{fid}-{size.variant}"
        pid = f"{sid}-hatch"
        body = []

        def dot(kind):
            def sw(x, base, q):
                cx, cy, r0 = x + q * 0.7, base - q * 0.35, q * 0.45
                c = SUB  # the fill tells the ending; the colour of the picked run is named in its heading
                if kind == "asked":
                    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r0:.1f}" fill="{c}"/>'
                if kind == "other":
                    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r0:.1f}" fill="{c}" fill-opacity="0.32" stroke="{c}" stroke-width="1.5"/>'
                return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r0:.1f}" fill="none" stroke="{c}" stroke-width="1.5"/>'
            return sw

        def sw_held(x, base, q):
            return rect(x + q * 0.15, base - q * 0.85, q * 1.1, q * 0.95, f"url(#{pid})", SUB, 1, rx=2)

        leg, y = Legend([(dot("asked"), "in the asked slot", "in the slot"),
                         (dot("other"), "picked up, ended elsewhere", "elsewhere"),
                         (dot("none"), "never picked it up", "never picked up"),
                         (sw_held, "held-out slot")]).draw(size, pad)
        body.append(leg)
        if wide:
            lab_w, cw, gap, xw = 120, 52, 12, 100
        else:
            lab_w, cw, gap, xw = 34, 21.6, 3, 21.6
        x = pad + lab_w
        cx = {}
        for i, c in enumerate(cols):
            if i in (6, 12, 13):
                x += gap
            width = xw if c in ("beside", "held", "none") else cw
            cx[c] = (x, width)
            x += width
        right = x
        assert right <= w - pad + 1, f"{size.variant}: the matrix is wider than the drawing"
        # Headings: where it ended (columns), asked for (rows).
        y += s * 1.8
        for k in runs_keys:
            r = by_key[k]
            head = f"{r['label']}: {r['rollouts']} rollouts, {r['released']} in the asked slot"
            if wide:
                body.append(core.layer("run", k, t(pad, y, head, size.head, run_color(r["family"], r["name"]), weight=650),
                                       k == default))
            else:
                parts = core.wrap(head.split(": "), w - 2 * pad, size.head * 1.04, sep=": ")
                body.append(core.layer("run", k, "".join(t(pad, y + i * size.head * 1.3, p, size.head,
                                                             run_color(r["family"], r["name"]), weight=650)
                                                           for i, p in enumerate(parts)), k == default))
        y += s * (1.0 if wide else 2.4)
        y += s * 1.4
        body.append(t(pad + lab_w, y, "where the vial ended", s, SUB))
        if wide:
            y += s * 1.6
            for c in cols:
                x0, cwid = cx[c]
                extra = {k: h for k, _l, h in ENDED_EXTRA}.get(c)
                if extra:
                    body.append(t(x0 + cwid / 2, y, extra[0], s, SUB, "middle"))
                    body.append(t(x0 + cwid / 2, y + s * 1.2, extra[1], s, SUB, "middle"))
                else:
                    body.append(t(x0 + cwid / 2, y + s * 1.2, c, s, INK, "middle", 600))
            y += s * 1.6
        else:
            hy = y + s * 0.6 + 8 * s
            for c in cols:
                x0, cwid = cx[c]
                label = {k: lab for k, lab, _h in ENDED_EXTRA}.get(c, c)
                body.append(t(x0 + cwid / 2 + s * 0.35, hy, label, s, INK if label == c else SUB, "start",
                              600 if label == c else 400, extra=f' transform="rotate(-90 {x0 + cwid / 2 + s * 0.35:.1f} {hy:.1f})"'))
            y = hy + s * 0.3
        if wide:  # a phone's rotated column names leave no room; the note under the matrix says it
            body.append(t(pad, y, "asked", s, SUB))
        y += s * 0.5
        rh = 31 if wide else 25   # wide: the 13 rows and the buttons fit on one screen
        grid_top = y
        ry = {}
        for i, a in enumerate(ASKED):
            if i in (6, 12):
                y += gap
            ry[a] = y
            mid = y + rh / 2
            if a in HELD_OUT:  # a hatched tab between the slot's name and the matrix
                tab = s * (0.9 if wide else 0.55)
                body.append(rect(pad + lab_w - tab - (10 if wide else 3), mid - s * 0.7, tab, s * 1.4, f"url(#{pid})", SUB, 1,
                                 rx=2))
            body.append(t(pad, mid + s * 0.35, a, s, INK, weight=600))
            body.append(line(pad + lab_w, mid, right, mid, LINE, 1))
            if a in cx:
                x0, cwid = cx[a]
                body.append(rect(x0 + 1, y + 1, cwid - 2, rh - 2, "none", LINE, 1.5, rx=4))
            y += rh
        for c in cols:
            x0, cwid = cx[c]
            body.append(line(x0 + cwid / 2, grid_top, x0 + cwid / 2, y, LINE, 1, ' stroke-opacity="0.5"'))
        rmax = (rh / 2 - 3) if wide else (cw / 2 - 0.5)
        rmin = rmax * 0.45
        for k in runs_keys:
            r = by_key[k]
            color = run_color(r["family"], r["name"])
            g = []
            for a in ASKED:
                ends = r["confusion"].get(a)
                mid = ry[a] + rh / 2
                if not ends:
                    x0, _ = cx[cols[0]]
                    g.append(t(right - 4, mid + s * 0.35, "not asked", s, DIM, "end", italic=True))
                    continue
                for c, n in ends.items():
                    x0, cwid = cx[c]
                    rad = rmin + (rmax - rmin) * math.sqrt(n / top)
                    cxx = x0 + cwid / 2
                    if c == a:
                        circ = f'<circle cx="{cxx:.1f}" cy="{mid:.1f}" r="{rad:.1f}" fill="{color}"/>'
                        ink = core.BG
                    elif c == "none":
                        circ = f'<circle cx="{cxx:.1f}" cy="{mid:.1f}" r="{rad:.1f}" fill="{core.PANEL}" stroke="{color}" stroke-width="1.5"/>'
                        ink = INK
                    else:
                        circ = (f'<circle cx="{cxx:.1f}" cy="{mid:.1f}" r="{rad:.1f}" fill="{color}" fill-opacity="0.32" '
                                f'stroke="{color}" stroke-width="1.5"/>')
                        ink = INK
                    where = {k2: lab for k2, lab, _h in ENDED_EXTRA}.get(c, f"at {c}")
                    tip = f"{r['label']}, asked {a}: {n} {where}"
                    g.append(f"<g><title>{esc(tip)}</title>{circ}"
                             f"{t(cxx, mid + s * 0.36, str(n), s, ink, 'middle', 700, mono=True)}</g>")
            body.append(core.layer("run", k, "".join(g), k == default))
        # Rings for the takeaways: the far slots, and the right rack's held-out slots 2 and 4.
        def row_ring(mark, slots):
            for a in slots:
                body.append(core.highlight(mark, pad - 4, ry[a] + 1, right - pad + 8, rh - 2, 6))
        row_ring("s45", ["L4", "L5", "R4", "R5"])
        row_ring("rr", ["R2", "R4"])
        if wide:   # the caption says how to read it
            y += s * 0.1
        else:
            y += s * 0.6
            y = lines(body, pad, y + s, "A row is the slot the command asked for; a column, where the vial ended. Larger "
                      "circles, more rollouts. The bin is a destination too.", w - 2 * pad, s, DIM)
        desc = " ".join(f"{by_key[k]['label']}: " + "; ".join(
            f"asked {a}, " + ", ".join(f"{n} {dict((k2, lab) for k2, lab, _h in ENDED_EXTRA).get(c, 'at ' + c)}"
                                       for c, n in by_key[k]["confusion"][a].items())
            for a in ASKED if a in by_key[k]["confusion"]) + "." for k in runs_keys)
        return core.svg(sid, size, y + pad, title, desc, body, defs=hatch(pid, SUB))

    runs_keys = [r["key"] for r in rows]
    assert len(rows) == 4, "the caption says four runs"
    default = "isaac-expert-21000-sync"
    assert default in runs_keys
    panel = Panel("all", title, draw(WIDE), draw(PHONE))
    controls = [Row("run", "Run", [Option(r["key"], r["name"], color=run_color(r["family"], r["name"])) for r in rows])]
    # Takeaways: the record's readings, recomputed from the matrices.
    expert, apple, bagel = (by_key[k] for k in ("isaac-expert-21000-sync", "isaac-apple-26000-sync",
                                                 "plain-bagel-16000-sync"))
    ne, ce = far_counts(expert["confusion"])
    na, ca = far_counts(apple["confusion"])
    takeaways = []
    if premise(ne == 20 and ce["3"] == 15 and ce["5"] == 0, "Isaac 0.5 Expert put 15 of 20 far vials at slot 3"):
        says(data, RESULTS_RECORD, "Of the 20 rollouts asked for slot 4 or 5, 15 ended at slot 3 and none at slot 5")
        takeaways.append(Takeaway("Isaac 0.5 Expert, slots 4 and 5",
                                  f"{ce['3']} of {ne} at slot 3, none at 5.",
                                  {"run": expert["key"]}, ["s45"]))
    if premise(na == 20 and (ca["3"], ca["2"], ca["4"], ca["none"], ca["5"]) == (12, 4, 2, 2, 0),
               "Isaac Apple put 12 of 20 far vials at slot 3 and 4 at slot 2"):
        says(data, RESULTS_RECORD, "Of the 20 rollouts asked for slot 4 or 5, 12 ended at slot 3, 4 at slot 2, 2 at slot 4 "
             "and none at slot 5; twice the vial was never picked up")
        takeaways.append(Takeaway("Isaac Apple, the same moves",
                                  f"{ca['3']} at slot 3, none at slot 5.",
                                  {"run": apple["key"]}, ["s45"]))
    c2, c4 = bagel["confusion"].get("R2", {}), bagel["confusion"].get("R4", {})
    if premise(c2.get("R1") == 3 and c4.get("R3") == 4 and sum(c4.values()) == 5, "Plain Bagel's R2 and R4 pull inward"):
        says(data, RESULTS_RECORD, "asked R2, it went to R1 three times; asked R4, to R3 four times of five")
        takeaways.append(Takeaway("Plain Bagel's right rack",
                                  f"R2 → R1 {c2['R1']}; R4 → R3 {c4['R3']} of {sum(c4.values())}.",
                                  {"run": bagel["key"]}, ["rr"]))
    body = core.explorer_body(fid, controls, [panel], {"run": default}, "all", None, takeaways)
    caption = ("Where every vial ended in the four runs scored from the operator's notes, the only ones with the table "
               "(<code>confusion</code>). A row is the slot the command asked for; a column, where the vial ended, then "
               "three other endings. The ringed cell of each row is the asked slot; larger circles, more rollouts. The "
               "held-out slots 2, 4 and 5 are hatched.")
    return Drawn(body, caption, title)


# ── The page's sentences that carry a number ──────────────────────────────────────────────
# Each number of the Results page's prose is filled from the data here, or, where only a record holds
# it, checked against the results record (`from_record`). A takeaway's numbers come through premise().
def from_record(data: core.Data, phrase: str, *values):
    """The values of a sentence whose numbers only the results record holds; stops if it no longer says them."""
    says(data, RESULTS_RECORD, phrase)
    return values


def _rows(data):
    return data.json("results.json")["rows"]


def _by(data):
    return {r["key"]: r for r in _rows(data)}


def _full_slots(data):
    return {r["key"]: sum(n >= MIN_PER_SLOT for n in rack_counts(r)) for r in _rows(data)}


@claim(RESULTS_PAGE, "none of the {} runs had passed, since a pass needs {} rollouts at each of the {} rack slots",
       ["results.json"])
def _none_passed(data):
    assert all(score(r["by_destination"])["verdict"] != "passed" for r in _rows(data))
    return len(_rows(data)), MIN_PER_SLOT, len(RACK_SLOTS)


@claim(RESULTS_PAGE, "no run has {} rollouts at more than one of the {} rack slots", ["results.json"])
def _at_most_one(data):
    assert max(_full_slots(data).values()) == 1
    return MIN_PER_SLOT, len(RACK_SLOTS)


@claim(RESULTS_PAGE, "the data held {} runs and {} scored rollouts", ["results.json"])
def _held(data):
    res = data.json("results.json")
    return len(res["rows"]), res["total"]


@claim(RESULTS_PAGE, "a pass needs {} at all {}", ["results.json"])
def _pass_needs(data):
    return MIN_PER_SLOT, len(RACK_SLOTS)


@claim(RESULTS_PAGE, "A pass needs at least {} rollouts asked for a rack slot, and the most any run has is Plain Bagel's {}; "
       "the two Isaac runs have {} each", ["results.json"])
def _rack_rollouts(data):
    rack = {r["key"]: sum(rack_counts(r)) for r in _rows(data)}
    assert max(rack, key=rack.get) == "plain-bagel-16000-sync"
    isaac = {rack[r["key"]] for r in _rows(data) if r["family"] == "isaac"}
    assert len(isaac) == 1
    return len(RACK_SLOTS) * MIN_PER_SLOT, rack["plain-bagel-16000-sync"], isaac.pop()


@claim(RESULTS_PAGE, "Of the {} takes in the data, {} are scored, {} from the operator's notes and {} from the arm",
       ["results.json", "rollouts.json"])
def _takes(data):
    sp = takes_split(data)
    return sp["takes"], sp["scored"], sp["notes"], sp["arm"]


@claim(RESULTS_PAGE, "The {} left out are {} restarts of noted moves, {} rollouts that ended within {} s, {} from the earlier "
       "table layout of 7 Oct and {} commands the scorer cannot read; the {} takes of Isaac's first session",
       ["results.json", "rollouts.json", RESULTS_RECORD])
def _left_out(data):
    sp = takes_split(data)
    lo = sp["left"]
    (short_s,) = from_record(data, "11 rollouts that ended within 3 s", 3)
    return sp["left_n"], lo["restart"], lo["short"], short_s, lo["earlier_scene"], lo["unreadable"], sp["no_run"]


@claim(RESULTS_PAGE, "Plain Bagel reached its {} at R6", ["results.json"])
def _r6(data):
    n = _by(data)["plain-bagel-16000-sync"]["by_destination"]["R6"]["rollouts"]
    assert n >= MIN_PER_SLOT
    return (n,)


@claim(RESULTS_PAGE, "Plain Bagel is {} rollouts short, each Isaac run {}", ["results.json"])
def _short(data):
    by = _by(data)
    e, a = missing(by["isaac-expert-21000-sync"]), missing(by["isaac-apple-26000-sync"])
    assert e == a
    return missing(by["plain-bagel-16000-sync"]), e


@claim(RESULTS_PAGE, "{} runs have a rollout asked for a held-out destination", ["results.json"])
def _held_out_runs(data):
    return (sum(1 for r in _rows(data) if any(r["by_destination"].get(sl, {}).get("rollouts") for sl in HELD_OUT)),)


@claim(RESULTS_PAGE, "On the same {} moves, Plain Bagel, trained from the base model on the {} demonstrations, put {} vials in "
       "the asked slot; Mango Pudding, continued from the {}-demonstration model, put {}",
       ["results.json", "experiments.json"])
def _paired_lead(data):
    import results_runs
    moves = results_runs.paired_moves(data)
    sets = data.json("results.json")["demo_sets"]
    a = sum(mv["A"][-1]["stage"] == "released" for mv in moves)
    b = sum(mv["B"][-1]["stage"] == "released" for mv in moves)
    return len(moves), sets["vial-sort-slots-220"]["episodes"], a, sets["vial-sort-slots-100"]["episodes"], b


@claim(RESULTS_PAGE, "the first {} demonstrations and two of the models trained on the {}", ["results.json"])
def _sets(data):
    sets = data.json("results.json")["demo_sets"]
    return sets["vial-sort-slots-100"]["episodes"], sets["vial-sort-slots-220"]["episodes"]


@claim(RESULTS_PAGE, "Each retried {} of them, and since 6 December the failed first try counts too, so each has {} rollouts",
       ["experiments.json"])
def _each_33(data):
    import results_runs
    moves = results_runs.paired_moves(data)
    a, b = (sum(len(mv[k]) for mv in moves) for k in "AB")
    ra, rb = (sum(len(mv[k]) > 1 for mv in moves) for k in "AB")
    assert a == b and ra == rb
    return ra, a


@claim(RESULTS_PAGE, "the Lab note ranks Plain Bagel better on {} moves, Mango Pudding on {} and the same on {}",
       [RESULTS_RECORD])
def _ranking(data):
    return from_record(data, "The Lab note ranks A better on 16 moves, B on 5, the same on 10", 16, 5, 10)


@claim(RESULTS_PAGE, "at {} it has the highest score of the {} runs", ["results.json"])
def _highest(data):
    rows = _rows(data)
    top = max(rows, key=lambda r: score(r["by_destination"])["total"] or 0)
    assert top["key"] == data.json("results.json")["headline"]
    return pct(score(top["by_destination"])["total"]), len(rows)


@claim(RESULTS_PAGE, "Isaac Apple · 26k · sync, scores {}", ["results.json"])
def _apple_score(data):
    return (pct(score(_by(data)["isaac-apple-26000-sync"]["by_destination"])["total"]),)


@claim(RESULTS_PAGE, "Of the {} vials asked for slot 4 or 5, Isaac 0.5 Expert put {} at slot 3 and Isaac Apple {} at slot 3 "
       "and {} at slot 2", ["results.json"])
def _far_lead(data):
    by = _by(data)
    ne, ce = far_counts(by["isaac-expert-21000-sync"]["confusion"])
    na, ca = far_counts(by["isaac-apple-26000-sync"]["confusion"])
    assert ne == na
    return ne, ce["3"], ca["3"], ca["2"]


@claim(RESULTS_PAGE, "asked for slot 4, it went to slot 2 in {} rollouts", ["results.json"])
def _apple_slot2(data):
    conf = _by(data)["isaac-apple-26000-sync"]["confusion"]
    return (conf["L4"].get("L2", 0) + conf["R4"].get("R2", 0),)


@claim(RESULTS_PAGE, "the gripper's range widened from {}° to {}°", [RESULTS_RECORD])
def _gripper(data):
    return from_record(data, "the gripper's range widened from 37.4° to 50.8°", "37.4", "50.8")


@claim(RESULTS_PAGE, "Plain Bagel: slot 6 in {} of {}", [RESULTS_RECORD])
def _slot6(data):
    return from_record(data, "Plain Bagel reached slot 6 in 9 of 9", 9, 9)


@claim(RESULTS_PAGE, "shows Plain Bagel at {} over the trained slots and {} over the held-out ones", ["results.json"])
def _bagel_halves(data):
    sc = score(_by(data)["plain-bagel-16000-sync"]["by_destination"])
    return pct(sc["trained"]), pct(sc["held"])


@claim(RESULTS_PAGE, "Mango Pudding, on 8 and 9 November, never picked the vial up in {} of its {} rollouts",
       ["results.json"])
def _pudding_grasp(data):
    r = _by(data)["mango-pudding-16000-sync"]
    return r["stages"]["no_grasp"], r["rollouts"]


@claim(RESULTS_PAGE, "Isaac Apple put {} of {} vials in the asked slot on trained moves and {} of {} on untrained ones",
       ["results.json", "rollouts.json", "experiments.json"])
def _apple_split(data):
    import results_tests
    apple = {x.key: x for x in results_tests.tests_of(data)}["7dec"]
    (nt, kt, _c, _g), (nu, ku, _c2, _g2) = (results_tests.split_counts(apple, v) for v in (True, False))
    return kt, nt, ku, nu


@claim(RESULTS_PAGE, "No run has reached {} with at least {} rollouts at every slot", ["results.json"])
def _pass_mark(data):
    return pct(PASS_MARK), MIN_PER_SLOT


@claim(RESULTS_PAGE, "Plain Bagel missed {} drops at the right slot, the gripper opening within {}° per joint",
       [RESULTS_RECORD])
def _drops(data):
    return from_record(data, "6 missed drops at the right slot, opening within 3–5° per joint", 6, "3–5")


@claim(RESULTS_PAGE, "when it beats Plain Bagel's {} at the held-out slots", ["results.json"])
def _bar(data):
    return (pct(score(_by(data)["plain-bagel-16000-sync"]["by_destination"])["held"]),)


@claim(RESULTS_PAGE, "Pick *Still missing for {}*", ["results.json"])
def _button(data):
    assert CELL_MODES[2][1] == f"Still missing for {MIN_PER_SLOT}"
    return (MIN_PER_SLOT,)
