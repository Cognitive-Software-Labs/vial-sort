"""Figures and claims of the Results page (docs/topics/results/index.md)."""
from __future__ import annotations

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
    wide = size is WIDE
    by, color = row["by_destination"], run_color(row["family"], row["name"])
    s, pad = size.label, size.pad
    sid = f"{fid}-{row['key']}-{size.variant}"
    pid = f"{sid}-hatch"
    sc = score(by)
    body, y = [], pad
    leg, y = legend(color, pid).draw(size, y)
    body.append(leg)
    bin_n = by.get("bin", {}).get("rollouts", 0)
    rack_n = row["rollouts"] - bin_n
    rack_k = sum(by[sl]["released"] for sl in RACK_SLOTS if sl in by)
    head = f"{row['name']} · {row['short']}"
    detail = f"{core.FAMILY_NAME[row['family']]} · n = {row['rollouts']} rollouts, {row['released']} in the asked slot"
    y += size.head * 2.1
    body.append(t(pad, y, head, size.head, INK, weight=650))
    if wide:
        body.append(t(pad + text_width(head, size.head, weight=650) + 18, y, detail, s, SUB))
    else:
        for part in core.wrap(detail.split(" · "), size.w - 2 * pad, s):
            y += s * 1.5
            body.append(t(pad, y, part, s, SUB))
    marks = {}
    if wide:
        top = y + s * 4.2
        x0, x1, y0, y1 = 96, 940, top, top + 230
        body.append(t(pad, y0 - s * 2.3, "Share of the rollouts asked for the slot that ended in it", s, SUB))
        for v in (0, 0.5, 1):
            yy = y1 - (y1 - y0) * v
            body.append(line(x0, yy, x1, yy, LINE, 1))
            body.append(t(x0 - 10, yy + s * 0.35, f"{js_round(v * 100)}%", s, DIM, "end", mono=True))
        gap = 36
        half = (x1 - x0 - gap) / 2
        rack_chart(body, RACK_SLOTS[:6], by, color, pid, size, x0, x0 + half, y0, y1, marks)
        rack_chart(body, RACK_SLOTS[6:], by, color, pid, size, x1 - half, x1, y0, y1, marks)
        body.append(t(x0 + half / 2, y1 + s * 4.1, "left rack", s, SUB, "middle"))
        body.append(t(x1 - half / 2, y1 + s * 4.1, "right rack", s, SUB, "middle"))
        bottom = y1 + s * 4.6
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
        sy = y0 + s * 0.2
        body.append(t(sx0, sy, "Score", s, SUB))
        body.append(t(sx0, sy + 46, pct(sc["total"]) if sc["total"] is not None else "–", 42, INK, mono=True, weight=600))
        sy += 46 + s * 2.2
        bar_w = size.w - pad - sx0
        for label, value, kind in parts:
            body.append(t(sx0, sy, label, s, SUB))
            sy += s * 0.5
            if value is not None:
                body.append(slot_bar(kind, sx0, sy, max(bar_w * value * 0.62, 2), s * 0.9, color, pid))
                body.append(t(sx0 + max(bar_w * value * 0.62, 2) + 8, sy + s * 0.8, pct(value), s, INK, mono=True))
            else:
                body.append(t(sx0, sy + s * 0.8, "not tried", s, DIM))
            sy += s * 2.6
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
                body.append(core.highlight(mark, x, y0 - s * 2.0, w, y1 - y0 + s * 5.0))
            else:
                ya, yb = cols["left rack" if sl[0] == "L" else "right rack"]
                body.append(core.highlight(mark, x, ya - s * 0.6, w, yb - ya + s * 3.6))
    column_box(HELD_OUT, "held")
    column_box(["R6"], "r6")
    for rack in "LR":
        (xa, _wa), (xb, wb) = marks[f"{rack}4"], marks[f"{rack}5"]
        if wide:
            body.append(core.highlight("s45", xa, y0 - s * 2.0, xb + wb - xa, y1 - y0 + s * 5.0))
        else:
            ya, yb = cols["left rack" if rack == "L" else "right rack"]
            body.append(core.highlight("s45", xa, ya - s * 0.6, xb + wb - xa, yb - ya + s * 3.6))
    # Notes: the verdict, and n beyond the rack slots.
    notes = [f"{sc['text']}."]
    if bin_n:
        notes.append(f"{bin_n} of the {row['rollouts']} rollouts asked for the bin, which the score leaves out.")
    notes.append("The score is the mean share over the rack slots tried.")
    ny = bottom + s * 1.6
    for ln in core.wrap_text(" ".join(notes), size.w - 2 * pad, s):
        body.append(t(pad, ny, ln, s, SUB))
        ny += s * 1.45
    height = ny + pad * 0.4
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


@figure(5, "results", "run-slots", ["results.json"])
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
    models = [Option(m, runs[0]["name"], color=run_color(runs[0]["family"], runs[0]["name"])) for m, runs in groups]
    ckpts = lambda key: [Option(r["key"], r["short"], when=f"{key}={m}", default=r is default_of(runs))
                         for m, runs in groups for r in runs]
    controls = [Row("model", "Run", models), Row("ckpt", "Checkpoint", ckpts("model")),
                Row("cmodel", "Compare with", [Option("none", "None")] + models),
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
    r6 = bagel["by_destination"]["R6"]
    pick = lambda r, c="": {f"{c}model": r["model"], f"{c}ckpt": r["key"]}
    takeaways = []
    if premise(sb["trained"] is not None and sb["held"] is not None and sb["held"] < sb["trained"],
               "Plain Bagel does worse at the held-out slots than at the trained ones"):
        takeaways.append(Takeaway(
            "Trained against held-out slots",
            f"{bagel['name']}'s mean share is {pct(sb['trained'])} over the trained slots and "
            f"{pct(sb['held'])} over the held-out ones.", {**pick(bagel), "cmodel": "none"}, ["held"]))
    if premise(an > 0 and en > 0, "both Isaac models were asked for slot 4 or 5"):
        takeaways.append(Takeaway(
            "Slots 4 and 5",
            f"Asked for slot 4 or 5, {apple['name']} put {ak} of {an} vials there and {expert['name']} "
            f"{ek} of {en}.", {**pick(apple), **pick(expert, "c")}, ["s45"]))
    if premise(full == [("plain-bagel-16000-sync", "R6")], "only Plain Bagel's R6 has 10 rollouts"):
        takeaways.append(Takeaway(
            "One slot with 10 rollouts",
            f"A pass needs {MIN_PER_SLOT} rollouts at every slot; only {bagel['name']}'s R6 has them, "
            f"{r6['released']} of {r6['rollouts']} in the slot.", {**pick(bagel), "cmodel": "none"}, ["r6"]))
    state = {**pick(top), "cmodel": "none", "cckpt": ""}
    body = core.explorer_body(fid, controls, panels, state, "{ckpt}", "{cckpt}", takeaways)
    caption = ("Pick a run, a model at one checkpoint, to see the share of its rollouts that ended in the asked slot "
               "at each of the 12 rack slots, with the count under each slot (in the slot / asked). Solid bars are the "
               "trained slots 1, 3 and 6, hatched bars with a dashed edge the held-out slots 2, 4 and 5; the colour "
               "only names the model's family. The score is the mean of those shares, as on the website; the bin is "
               "left out of it. <i>Compare with</i> shows a second run beside the first.")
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
