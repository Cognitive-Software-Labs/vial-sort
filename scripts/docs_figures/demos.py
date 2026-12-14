"""Figures and claims of the Demonstrations page (docs/topics/demonstrations/index.md).

The figures read the two demonstration sets (`src/data/october.json`, `src/data/ws220.json`),
the per-slot counts of the training copies (`demo_sets` in `src/data/results.json`), the
model registry (`src/data/registry.json`) and the published datasets (`src/data/datasets.json`).
What only the record states, such as the batches' names, the release style, the operator in
view or the dark runs, is drawn from the record, and the script asserts that the record still
says it word for word (`says`).
"""
from __future__ import annotations

import collections

import core
from core import DIM, INK, LINE, SUB, WIDE, Drawn, Legend, Option, Panel, Row, Size, Takeaway
from core import claim, esc, figure, grouped, line, premise, rect, t, text_width
from mt_parts import fit
from rd_parts import (ACCENT, ALERT, DEMOS, PHONE, RIG, SLOTS, Days, bullets, day, hbar, held_lists, legend_box, lines,
                      plain, record_table, ring, says, short_day)

PAGE = "docs/topics/demonstrations/index.md"
GREY = core.MEANINGS["shared"][0]
BATCHES = [("ws100", "the old 70", "14 Oct"), ("contrast", "28 Oct", "28 Oct"), ("contrast+depth", "3 Nov", "3 Nov")]
SET_212 = "vial-sort-slots-220 minus 8 set aside for the offline check"
SET_ASIDE = [7, 34, 61, 88, 115, 142, 169, 196]


def sets(data: core.Data) -> tuple[dict, dict]:
    o = data.json("october.json")["coverage"]
    w = data.json("ws220.json")
    b = w["batches"]
    assert sum(b[k]["episodes"] for k, *_ in BATCHES) == w["episodes"] and sum(b[k]["frames"] for k, *_ in BATCHES) == w["frames"]
    return o, w


# ── 1. What the two sets are made of ───────────────────────────────────────────────────────
@figure(1, "demonstrations", "sets", ["october.json", "ws220.json", DEMOS])
def two_sets(data: core.Data) -> Drawn:
    o, w = sets(data)
    b = w["batches"]
    dropped = (o["episodes"] - b["ws100"]["episodes"], o["frames"] - b["ws100"]["frames"])
    says(data, DEMOS, f"The 30 demonstrations of the 100 not in the 220 are {grouped(dropped[1])} frames")
    assert dropped[0] == 30
    table = {r[0].strip("`"): r for r in record_table(data, DEMOS, "Recording batches of the 220")[1:]}
    says(data, DEMOS, "`ws100` 70 demonstrations and 44,322 frames, `contrast` 51 and 36,420 (2026-10-28), `contrast+depth` "
                      "99 and 60,993 (2026-11-03)")
    cards = {
        "ws100": ("The old 70, from the 100", [
            f"{b['ws100']['episodes']} demonstrations, {grouped(b['ws100']['frames'])} frames, recorded on 14 October, one "
            "destination per run.",
            "In the data: ws100. On the Data page: " + plain(table["ws100"][1]) + ". In the Lab notes: the old 70.",
            "Also published as part of vial-sort-slots-100."]),
        "drop": ("The 30 left out", [
            f"{dropped[0]} demonstrations, {grouped(dropped[1])} frames: runs 15 to 20 of the 100, too dark, dropped from "
            "the 220.", "They stay in the 100 and in vial-sort-slots-100."]),
        "contrast": ("The first new sitting, 28 October", [
            f"{b['contrast']['episodes']} demonstrations, {grouped(b['contrast']['frames'])} frames, one layout recorded to "
            "three destinations.", "In the data: contrast. On the Data page: the first sitting. In the Lab notes: batch 1.",
            "Also published alone as vial-sort-contrast-51."]),
        "contrast+depth": ("The second new sitting, 3 November", [
            f"{b['contrast+depth']['episodes']} demonstrations, {grouped(b['contrast+depth']['frames'])} frames, with the "
            "RealSense depth stream as well.",
            "In the data: contrast+depth. On the Data page: the second sitting. In the Lab notes: batch 2.",
            "Also published alone as vial-sort-contrast-99-depth, the only set with the depth stream."]),
    }
    says(data, DEMOS, "| `contrast` | Three destinations per layout, first sitting | \"batch 1, 28 Oct\" | 28 October | `vial-sort-contrast-51` |")
    says(data, DEMOS, "| `contrast+depth` | Three destinations per layout, second sitting, with the RealSense depth stream as well")
    fid = "fig-sets"
    units = [("demos", "Demonstrations", "episodes"), ("frames", "Frames", "frames")]

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        full = size.w - 2 * pad
        bh = s * 2.0
        y = pad + s * 0.9
        rows_y = {}
        for name in ("the 100, recorded on 14 October", "the 220, as the later models learned from them"):
            m_, y = lines(pad, y, name, full, size, INK, 600)
            body.append(m_)
            rows_y[name[:7]] = y - s * 0.6
            y += bh + s * 1.6
        for key, _label, field in units:
            parts100 = [("ws100", b["ws100"][field]), ("drop", dropped[0] if field == "episodes" else dropped[1])]
            parts220 = [(k, b[k][field]) for k, *_ in BATCHES]
            total = w[field]
            scale = full / total
            out = []
            for row, parts in (("the 100", parts100), ("the 220", parts220)):
                x, yy = pad, rows_y[row]
                for part, n in parts:
                    wpx = n * scale
                    fill = {"ws100": GREY, "drop": None, "contrast": ACCENT, "contrast+depth": ACCENT}[part]
                    if fill:
                        mark = rect(x + 1, yy, wpx - 2, bh, fill, rx=3)
                        tc = core.BG
                    else:
                        mark = rect(x + 1, yy, wpx - 2, bh, "none", GREY, 1.5, rx=3, extra=' stroke-dasharray="5 4"')
                        tc = SUB
                    lab = grouped(n)
                    txt = t(x + wpx / 2, yy + bh * 0.68, lab, s, tc, "middle", 650, mono=True) \
                        if text_width(lab, s, mono=True) < wpx - 8 else ""
                    out.append(core.clickable(f"<title>{esc(cards[part][0])}: {lab} {_label.lower()}</title>{mark}{txt}",
                                              {"batch": part}, f"Show {cards[part][0]}"))
                    x += wpx
            body.append(core.layer("unit", key, "".join(out), key == "demos"))
        # The ring of the picked batch, in each unit.
        for key, _label, field in units:
            scale = full / w[field]
            pos = {"ws100": (pad, rows_y["the 100"], b["ws100"][field]),
                   "drop": (pad + b["ws100"][field] * scale, rows_y["the 100"], dropped[0] if field == "episodes" else dropped[1]),
                   "contrast": (pad + b["ws100"][field] * scale, rows_y["the 220"], b["contrast"][field]),
                   "contrast+depth": (pad + (b["ws100"][field] + b["contrast"][field]) * scale, rows_y["the 220"],
                                      b["contrast+depth"][field])}
            rings = "".join(core.layer("batch", p, rect(x - 3, yy - 4, n * scale + 6, bh + 8, "none", INK, 2.5, rx=6), p == "ws100")
                            for p, (x, yy, n) in pos.items())
            body.append(core.layer("unit", key, rings, key == "demos"))
        y -= s * 0.6
        bx0 = pad + b["ws100"]["episodes"] / w["episodes"] * full
        body.append(core.layer("unit", "demos", f'<path d="M{bx0 + 2:.1f} {y:.1f}V{y + 8:.1f}H{size.w - pad - 2:.1f}V{y:.1f}" '
                                                f'fill="none" stroke="{ACCENT}" stroke-width="1.5"/>', True))
        bx1 = pad + b["ws100"]["frames"] / w["frames"] * full
        body.append(core.layer("unit", "frames", f'<path d="M{bx1 + 2:.1f} {y:.1f}V{y + 8:.1f}H{size.w - pad - 2:.1f}V{y:.1f}" '
                                                 f'fill="none" stroke="{ACCENT}" stroke-width="1.5"/>', False))
        m_, y = lines(pad, y + 8 + s * 1.4, "The 150 new ones: one layout recorded to three destinations", full, size, ACCENT)
        body.append(m_)
        items = [(legend_box("solid", GREY, ""), "from the 100"), (legend_box("solid", ACCENT, ""), "new, 28 Oct and 3 Nov"),
                 (legend_box("none", GREY, ""), "left out, too dark")]
        leg, y = Legend(items).draw(size, y)
        body.append(leg)
        body.append(line(pad, y + s * 0.6, size.w - pad, y + s * 0.6, LINE, 1))
        y += s * 2.4
        bottom = y
        for part, (head, facts) in cards.items():
            out = t(pad, y, head, size.head, INK, weight=650)
            m_, yy = bullets(pad, y + s * 1.7, facts, full, size)
            body.append(core.layer("batch", part, out + m_, part == "ws100"))
            bottom = max(bottom, yy)
        desc = (f"The 100: {b['ws100']['episodes']} kept in the 220 ({grouped(b['ws100']['frames'])} frames) and {dropped[0]} "
                f"left out as too dark ({grouped(dropped[1])} frames). The 220: those 70, {b['contrast']['episodes']} recorded "
                f"on 28 October ({grouped(b['contrast']['frames'])} frames) and {b['contrast+depth']['episodes']} on 3 November "
                f"({grouped(b['contrast+depth']['frames'])} frames).")
        return core.svg(sid, size, bottom + pad * 0.3, "What the two sets are made of", desc, body)

    rows_ = [Row("unit", "Count", [Option(k, label) for k, label, _f in units]),
             Row("batch", "Batch", [Option("ws100", "the old 70"), Option("drop", "the 30 left out"),
                                    Option("contrast", "28 Oct"), Option("contrast+depth", "3 Nov")])]
    body = core.explorer_body(fid, rows_, [Panel("all", "What the two sets are made of", draw(WIDE), draw(PHONE))],
                              {"unit": "demos", "batch": "ws100"}, "all")
    caption = ("What the two sets are made of, to scale, in demonstrations or in frames (<code>batches</code> in "
               "<code>src/data/ws220.json</code>, <code>coverage</code> in <code>src/data/october.json</code>): grey the 70 "
               "the 220 keep from the 100, dashed the 30 left out as too dark, teal the 150 recorded on 28 October and 3 "
               "November. Pick a count above, and a batch, or click or press Enter on a bar, to read its size and its three "
               "names.")
    return Drawn(body, caption, "What the two sets are made of")


# ── 2. The sittings, day by day ────────────────────────────────────────────────────────────
@figure(2, "demonstrations", "sittings", ["ws220.json", "datasets.json", DEMOS])
def sittings(data: core.Data) -> Drawn:
    _o, w = sets(data)
    b = w["batches"]
    ds = {d["name"]: d for d in data.json("datasets.json")["datasets"]}
    up = {n: ds[n]["updated"] for n in ("vial-sort-slots-100", "vial-sort-slots-220", "vial-sort-contrast-51",
                                         "vial-sort-contrast-99-depth")}
    assert up["vial-sort-slots-100"] == "2026-10-14" and len({up[n] for n in up if n != "vial-sort-slots-100"}) == 1
    assert b["contrast"]["first"] == b["contrast"]["last"] == "2026-10-28"
    assert b["contrast+depth"]["first"] == b["contrast+depth"]["last"] == "2026-11-03"
    says(data, DEMOS, "all 132 video and data files of `data/vial-sort-ws100` were written that day, between 15:43 and 18:56")
    says(data, DEMOS, "the 51 and the 99 are 17 and 33 whole runs")
    says(data, DEMOS, "The recording sheet of the 150 says the same in its own words: 50 runs of three")
    says(data, DEMOS, "the operator said it \"moved before the 2nd batch\"")
    says(data, DEMOS, "Bumped on 2026-11-04 between 18:31 and 18:33")
    says(data, DEMOS, "`vial-sort-slots-220`, `vial-sort-contrast-51` and `vial-sort-contrast-99-depth` uploaded 2026-11-10")
    ten = day(up["vial-sort-slots-220"])
    DAYS = [
        ("oct14", day("2026-10-14"), "14 Oct", "14 October: the 100", "rec", [
            "One afternoon, 15:43 to 18:56: twenty runs of five, one destination per run.",
            "The light faded through the afternoon; the last runs were too dark for the 220.",
            "Uploaded the same day as vial-sort-slots-100."]),
        ("oct28", day("2026-10-28"), "28 Oct", "28 October: the first new sitting", "rec", [
            f"{b['contrast']['episodes']} demonstrations, 17 whole runs of three: one layout, three destinations.",
            "The across-the-table camera had moved since the 100 (“moved before the 2nd batch”)."]),
        ("nov3", day("2026-11-03"), "3 Nov", "3 November: the second new sitting", "rec", [
            f"{b['contrast+depth']['episodes']} demonstrations, 33 whole runs of three, with the RealSense depth stream too.",
            "The last demonstrations recorded: the camera was bumped the next day, 4 November."]),
        ("nov10", ten, short_day(ten), f"{short_day(ten)}: published", "up", [
            "vial-sort-slots-220, vial-sort-contrast-51 and vial-sort-contrast-99-depth uploaded to Hugging Face.",
            "The training copies, trimmed and in one sentence per move, are not published."]),
    ]
    fid = "fig-sittings"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        # Wide: the calendar on the left, the picked day's card beside it.
        right = pad + 560 if wide else size.w - pad
        card_x = right + 40
        days = Days(day("2026-10-10"), day("2026-11-14"), pad + 10, right - 10)
        y = pad + s * 1.6
        ly = y + s * 1.2
        body.append(line(days.x0, ly, days.x1, ly, LINE, 1.5))
        bump = days.x(day("2026-11-04"))
        body.append(f'<g><title>4 November: the across-the-table camera bumped, after every recording</title>'
                    f'{line(bump, ly - s * 1.0, bump, ly + s * 1.0, ALERT, 2.5)}</g>')
        body.append(t(bump - 6, ly - s * 1.6, "camera bumped", s, ALERT, "end"))
        for key, d, lab, head, kind, _f in DAYS:
            x = days.x(d)
            r = s * 0.6
            mark = (f'<circle cx="{x:.1f}" cy="{ly:.1f}" r="{r:.1f}" fill="{ACCENT if kind == "rec" else core.BG}" '
                    f'stroke="{ACCENT}" stroke-width="2.5"/>')
            hit = f'<circle cx="{x:.1f}" cy="{ly:.1f}" r="{r + 10:.1f}" fill="transparent"/>'
            body.append(core.clickable(f"<title>{esc(head)}</title>{hit}{mark}", {"day": key}, f"Show {head}"))
            body.append(t(x, ly + s * 2.2, lab, s, INK, "middle", 600))
            body.append(core.layer("day", key, ring(x, ly, r + 6), key == "oct14"))
        y = ly + s * 3.4
        items = [(lambda x, base, sz: f'<circle cx="{x + sz * 0.6:.1f}" cy="{base - sz * 0.35:.1f}" r="{sz * 0.45:.1f}" fill="{ACCENT}"/>',
                  "a recording day"),
                 (lambda x, base, sz: f'<circle cx="{x + sz * 0.6:.1f}" cy="{base - sz * 0.35:.1f}" r="{sz * 0.45:.1f}" '
                                      f'fill="none" stroke="{ACCENT}" stroke-width="2"/>', "an upload day")]
        leg, y = Legend(items).draw(size, y)
        body.append(leg)
        if wide:
            body.append(line(card_x - 20, pad, card_x - 20, y, LINE, 1))
            bottom, y = y + s * 0.2, pad + s * 1.1
        else:
            body.append(line(pad, y + s * 0.6, size.w - pad, y + s * 0.6, LINE, 1))
            y += s * 2.4
            bottom = y
        cx_ = card_x if wide else pad
        for key, _d, _l, head, _k, facts in DAYS:
            m_, yy = bullets(cx_, y + s * 1.7, facts, size.w - pad - cx_, size)
            body.append(core.layer("day", key, t(cx_, y, head, size.head, INK, weight=650) + m_, key == "oct14"))
            bottom = max(bottom, yy)
        desc = ("A calendar from 10 October to 14 November 2026: " + "; ".join(f"{head}: " + " ".join(f) for _k, _d, _l, head,
                                                                                    _kind, f in DAYS) +
                "; the camera bumped on 4 November.")
        return core.svg(sid, size, bottom + pad * 0.3, "The recording days and the upload", desc, body)

    rows_ = [Row("day", "Day", [Option(k, lab) for k, _d, lab, *_ in DAYS])]
    body = core.explorer_body(fid, rows_, [Panel("all", "The recording days and the upload", draw(WIDE), draw(PHONE))],
                              {"day": "oct14"}, "all")
    caption = ("The days the demonstrations were recorded (filled) and the day the 220 were published (open), from "
               "<code>batches</code> in <code>src/data/ws220.json</code>, <code>updated</code> in "
               "<code>src/data/datasets.json</code> and the record; the red line is the day the across-the-table camera was "
               "bumped, after every recording. Pick a day, or click or press Enter on it, to read what happened.")
    return Drawn(body, caption, "The recording days and the upload")


# ── 4. The operator in view ────────────────────────────────────────────────────────────────
@figure(4, "demonstrations", "operator", [RIG, DEMOS])
def operator(data: core.Data) -> Drawn:
    says(data, RIG, "It sees both racks, the bin and the arm at once, with no people in it.")
    says(data, RIG, "The operator is in view in every frame, on purpose")
    says(data, RIG, "The operator sits in the right 16% of this camera in every frame.")
    says(data, DEMOS, "at the start in the wrist camera's view, between the gripper jaws (first frames of episodes 10, 40 and 70")
    says(data, DEMOS, "The training copies replace those start frames with views of the arm with nobody near it")
    says(data, DEMOS, "operator removed from the wrist camera's start frames")
    CAMS = [("top_down", "Overhead", "none", "never: no people in it"),
            ("left_top", "Across the table", "all", "in every frame, on purpose"),
            ("left_bottom", "Near table level", "unknown", "not stated"),
            ("right", "From the side", "all", "in every frame, in the right 16% of the picture"),
            ("wrist", "On the gripper", "start", "at the start, between the gripper jaws")]
    fid = "fig-operator"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        pid = f"{sid}-hatch"
        body = []
        name_w = 330 if wide else 0     # the stream's name, then its key at 180
        x0, x1 = pad + name_w, size.w - pad
        y = pad + s * 0.9
        body.append(t(x0, y, "one demonstration, from start to end", s, SUB))
        body.append(core.schematic(size))
        y += s * 1.2
        for key, name, kind, words in CAMS:
            if wide:
                body.append(t(pad, y + s * 1.25, name, s, INK))
                body.append(t(pad + 180, y + s * 1.25, key, s * 0.9, DIM, mono=True))
                by = y + s * 0.3
            else:
                body.append(t(pad, y + s * 0.9, f"{name}", s, INK))
                body.append(t(size.w - pad, y + s * 0.9, key, s, DIM, "end", mono=True))
                by = y + s * 1.4
            bw = x1 - x0
            body.append(rect(x0, by, bw, s * 1.3, core.BG, LINE, 1, rx=4))
            if kind == "all":
                body.append(rect(x0, by, bw, s * 1.3, ACCENT, rx=4, extra=' fill-opacity="0.85"'))
            elif kind == "start":
                body.append(rect(x0, by, bw * 0.12, s * 1.3, ACCENT, rx=4, extra=' fill-opacity="0.85"'))
            elif kind == "unknown":
                body.append(rect(x0, by, bw, s * 1.3, "none", DIM, 1.5, rx=4, extra=' stroke-dasharray="4 4"'))
            yy = by + s * 1.3 + s * 1.2
            m_, yy = lines(x0, yy, words, bw, size, SUB)
            body.append(m_)
            y = yy + s * 0.4
        body.append(line(pad, y, size.w - pad, y, LINE, 1))
        m_, y = lines(pad, y + s * 1.5, "The training copies replace the start frames that show the operator with views of "
                      "the arm with nobody near it; Isaac 0.5 Expert's copy does so for the wrist camera.",
                      size.w - 2 * pad, size, INK)
        body.append(m_)
        desc = "When the operator, standing at the leader arm, is in each camera's view during a demonstration: " + "; ".join(
            f"{name} ({key}): {words}" for key, name, _k, words in CAMS) + "."
        return core.svg(sid, size, y + pad * 0.2, "When the operator is in view", desc, body)

    caption = ("When the operator, standing beside the table at the leader arm, is in each camera's view during a "
               "demonstration, as the records describe it: teal where the operator is in view, dashed where the record does "
               "not say. A schematic of one demonstration; the length of the start is not to scale.")
    return Drawn(core.static_body(Panel("all", "When the operator is in view", draw(core.wide(900)), draw(PHONE))), caption,
                 "When the operator is in view")


# ── 5. Which moves each set covers ─────────────────────────────────────────────────────────
@figure(5, "demonstrations", "coverage", ["october.json", "ws220.json", DEMOS])
def coverage(data: core.Data) -> Drawn:
    o, w = sets(data)
    hs, hd = held_lists(data)
    srcs = [p for p in SLOTS if p not in hs]
    dsts = [p for p in SLOTS if p not in hd] + ["bin"]
    assert len(o["demos"]) == o["wordings"]["moves"] == 32 and w["moves"] == len(w["demos"]) == 48
    assert not any(m.split("->")[1] != "bin" and m[0] == m.split("->")[1][0] for m in o["demos"]), "the 100 have a same-rack move"
    gaps = [f"{a}->{b}" for a in srcs for b in dsts if b != a and f"{a}->{b}" not in w["demos"]]
    assert gaps == ["L1->L6", "L4->L3"]
    same = sum(v for m, v in w["demos"].items() if m.split("->")[1] != "bin" and m[0] == m.split("->")[1][0])
    assert same == w["same_rack"] and sum(v for m, v in w["demos"].items() if m.endswith("bin")) == w["to_bin"]
    says(data, DEMOS, "No demonstration goes from L1 to L6, and none from L4 to L3")
    SETS = [("ws100", "The 100", o), ("ws220", "The 220", w)]
    top = max(max(d["demos"].values()) for _k, _n, d in SETS)
    fid = "fig-coverage"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        lab_w = 70 if wide else 50
        tot_w = 70 if wide else 46
        x0 = pad + lab_w
        cw = min(96 if wide else 99, (size.w - pad - x0 - tot_w) / len(dsts))
        ch = s * 2.0
        y = pad + s * 0.9
        body.append(t(x0, y, "to →", s, SUB))
        body.append(t(pad, y + s * 1.6, "from ↓", s, SUB))
        y += s * 1.0
        for j, b in enumerate(dsts):
            body.append(t(x0 + cw * (j + 0.5), y + s * 1.6, b, s, INK, "middle", 600, mono=True))
        body.append(t(x0 + cw * len(dsts) + tot_w - 6, y + s * 1.6, "all", s, SUB, "end"))
        y += s * 2.4
        top_y = y
        for key, _name, d in SETS:
            out = []
            for i, a in enumerate(srcs):
                cy = top_y + i * ch
                out.append(t(pad, cy + ch * 0.66, a, s, INK, weight=600, mono=True))
                for j, b in enumerate(dsts):
                    cx = x0 + j * cw
                    move = f"{a}->{b}"
                    n = d["demos"].get(move, 0)
                    if a == b:
                        out.append(line(cx + 8, cy + ch / 2, cx + cw - 8, cy + ch / 2, DIM, 1.5))
                        continue
                    if n:
                        op = 0.25 + 0.75 * n / top
                        out.append(f'<g><title>{a} → {b}: {n} in {_name.lower()}</title>'
                                   f'{rect(cx + 2, cy + 2, cw - 4, ch - 4, ACCENT, rx=4, extra=f" fill-opacity=\"{op:.2f}\"")}'
                                   f'{t(cx + cw / 2, cy + ch * 0.68, str(n), s, INK if op < 0.6 else core.BG, "middle", 600, mono=True)}</g>')
                    elif key == "ws220":
                        out.append(f'<g><title>{a} → {b}: no demonstration in the 220</title>'
                                   f'{rect(cx + 2, cy + 2, cw - 4, ch - 4, "none", ALERT, 2, rx=4)}'
                                   f'{t(cx + cw / 2, cy + ch * 0.68, "×", s, ALERT, "middle", 700)}</g>')
                    else:
                        out.append(f'<g><title>{a} → {b}: none in the 100</title>'
                                   f'{rect(cx + 2, cy + 2, cw - 4, ch - 4, "none", LINE, 1.2, rx=4)}</g>')
                out.append(t(x0 + cw * len(dsts) + tot_w - 6, cy + ch * 0.68, str(d["per_source"][a]), s, SUB, "end", mono=True))
            yb = top_y + len(srcs) * ch + s * 0.3
            out.append(t(pad, yb + s * 1.1, "all", s, SUB))
            for j, b in enumerate(dsts):
                out.append(t(x0 + cw * (j + 0.5), yb + s * 1.1, str(d["per_destination"][b]), s, SUB, "middle", mono=True))
            out.append(t(x0 + cw * len(dsts) + tot_w - 6, yb + s * 1.1, str(d["episodes"]), s, INK, "end", 650, mono=True))
            body.append(core.layer("set", key, "".join(out), key == "ws220"))
        for i, a in enumerate(srcs):
            for j, b in enumerate(dsts):
                if b != "bin" and a[0] == b[0] and a != b:
                    cx, cy = x0 + j * cw, top_y + i * ch
                    body.append(rect(cx + 0.5, cy + 0.5, cw - 1, ch - 1, "none", INK, 1, rx=5,
                                     extra=' stroke-dasharray="3 3" stroke-opacity="0.55"'))
        gy = {a: top_y + i * ch for i, a in enumerate(srcs)}
        gx = {b: x0 + j * cw for j, b in enumerate(dsts)}
        hl = "".join(core.highlight("gaps", gx[g.split("->")[1]] - 3, gy[g.split("->")[0]] - 3, cw + 6, ch + 6) for g in gaps)
        body.append(hl)
        y = top_y + len(srcs) * ch + s * 2.6
        notes = ["Dotted outline: a move inside one rack. The 100 have none; the 220 have them from the 150 new ones.",
                 "Red ×: a move between trained slots with no demonstration in the 220.",
                 "Rows and columns not shown are held out: slots 2 and 5 never a source, 2, 4 and 5 never a destination."]
        m_, y = bullets(pad, y + s * 0.4, notes, size.w - 2 * pad, size, SUB)
        body.append(m_)
        desc = ("Demonstrations of each move, source by destination, for the trained slots. " + " ".join(
            f"{name}: " + ", ".join(f"{m.replace('->', ' to ')} {n}" for m, n in d["demos"].items()) + "." for _k, name, d in SETS)
            + " The 220 have no L1 to L6 and no L4 to L3.")
        return core.svg(sid, size, y + pad * 0.2, "Which moves each set covers", desc, body)

    rows_ = [Row("set", "Set", [Option(k, n) for k, n, _d in SETS])]
    takeaways = []
    if premise(not any(m[0] == m.split("->")[1][0] for m in o["demos"] if not m.endswith("bin")), "the 100 have no same-rack move"):
        takeaways.append(Takeaway("No move inside a rack", "In the 100 every rack move goes to the other rack; the dotted "
                                  "cells are empty.", {"set": "ws100"}, []))
    takeaways.append(Takeaway("Two gaps", "In the 220 no demonstration goes from L1 to L6 or from L4 to L3; neither was left "
                              "out on purpose.", {"set": "ws220"}, ["gaps"]))
    body = core.explorer_body(fid, rows_, [Panel("all", "Which moves each set covers", draw(WIDE), draw(PHONE))],
                              {"set": "ws220"}, "all", takeaways=takeaways)
    caption = ("How many demonstrations each move has, source slot by destination, for the trained slots (<code>demos</code> "
               "in <code>src/data/october.json</code> and <code>src/data/ws220.json</code>), with each row's and column's "
               "total (<code>per_source</code>, <code>per_destination</code>). A darker cell holds more. Pick a set above.")
    return Drawn(body, caption, "Which moves each set covers")


# ── 6. Demonstrations per slot, in the three sets the models trained on ───────────────────
@figure(6, "demonstrations", "per-slot", ["results.json", "ws220.json", "october.json"])
def per_slot(data: core.Data) -> Drawn:
    o, w = sets(data)
    ds = data.json("results.json")["demo_sets"]
    assert ds["vial-sort-slots-220"]["per_source"] == w["per_source"] and ds["vial-sort-slots-100"]["per_source"] == o["per_source"]
    assert ds["vial-sort-slots-220"]["per_destination"] == w["per_destination"]
    assert ds["vial-sort-slots-100"]["per_destination"] == o["per_destination"]
    SETS = [("s100", "the 100", "vial-sort-slots-100", GREY, False),
            ("s220", "the 220", "vial-sort-slots-220", ACCENT, False),
            ("s212", "the 212", SET_212, ACCENT, True)]
    for _k, _n, name, *_ in SETS:
        d = ds[name]
        assert sum(d["per_source"].values()) == sum(d["per_destination"].values()) == d["episodes"]
    top = max(v for _k, _n, name, *_ in SETS for k in ("per_source", "per_destination") for v in ds[name][k].values())
    srcs = list(w["per_source"])
    dsts = list(w["per_destination"])
    fid = "fig-per-slot"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []

        def sw(color, hollow):
            def f(x, base, sz):
                if hollow:
                    return rect(x + sz * 0.1, base - sz * 0.85, sz * 1.1, sz * 0.95, "none", color, 2, rx=2)
                return rect(x + sz * 0.1, base - sz * 0.85, sz * 1.1, sz * 0.95, color, rx=2)
            return f
        leg, y = Legend([(sw(c, h), f"{n}" + (" (Isaac 0.5 Expert's copy)" if k == "s212" else ""), n)
                         for k, n, _name, c, h in SETS]).draw(size, pad)
        body.append(leg)
        y += s * 1.0
        col_w = (size.w - 2 * pad - 40) / 2 if wide else size.w - 2 * pad
        bar_h = s * 0.7
        group_h = bar_h * 3 + s * 0.9
        bottom = y
        for c, (title, key, places) in enumerate((("Starting at", "per_source", srcs), ("Ending at", "per_destination", dsts))):
            cx = pad + (c * (col_w + 40) if wide else 0)
            cy = y if wide or c == 0 else bottom + s * 1.4
            body.append(t(cx, cy, title, s, SUB))
            cy += s * 0.8
            lab_w = 56
            bw = col_w - lab_w - 50
            for p in places:
                body.append(t(cx, cy + group_h * 0.55, p, s, INK, weight=600, mono=True))
                for i, (k, n, name, color, hollow) in enumerate(SETS):
                    v = ds[name][key][p]
                    by = cy + i * bar_h
                    wv = bw * v / top
                    mark = (rect(cx + lab_w, by + 1, wv, bar_h - 2, "none", color, 1.6, rx=2) if hollow else
                            rect(cx + lab_w, by + 1, wv, bar_h - 2, color, rx=2))
                    body.append(core.layer("sets", k, f"<g><title>{esc(n)}: {v} {title.lower()} {p}</title>{mark}</g>", True))
                diff = ds["vial-sort-slots-220"][key][p] - ds[SET_212][key][p]
                note = f"{ds['vial-sort-slots-220'][key][p]}" + (f" · −{diff}" if diff else "")
                body.append(t(cx + col_w, cy + group_h * 0.55, note, s, INK, "end", mono=True))
                cy += group_h
            bottom = max(bottom, cy)
        y = bottom + s * 0.6
        m_, y = lines(pad, y + s * 0.6, "The number beside each slot is the 220's; after the dot, how many of them the 212 "
                      "lack.", size.w - 2 * pad, size, SUB)
        body.append(m_)
        desc = ("Demonstrations starting at each source slot and ending at each destination, in the 100, the 220 and the 212 "
                "of Isaac 0.5 Expert's copy. " + " ".join(f"{n}: starting " + ", ".join(f"{p} {ds[name]['per_source'][p]}" for p in srcs)
                                                         + "; ending " + ", ".join(f"{p} {ds[name]['per_destination'][p]}" for p in dsts)
                                                         + "." for _k, n, name, *_ in SETS))
        return core.svg(sid, size, y + pad * 0.2, "Demonstrations per slot in the three training sets", desc, body)

    rows_ = [Row("sets", "Sets", [Option(k, n, default=True, color=c) for k, n, _name, c, _h in SETS], multi=True)]
    body = core.explorer_body(fid, rows_, [Panel("all", "Demonstrations per slot in the three training sets", draw(WIDE),
                                                 draw(PHONE))], {"sets": "s100 s220 s212"}, "all")
    caption = ("How many demonstrations start at each source slot and end at each destination in the three sets the models "
               "trained on (<code>demo_sets</code> in <code>src/data/results.json</code>): grey the 100, teal the 220, teal "
               "outline the 212 of Isaac 0.5 Expert's copy, which leaves out the 8 set aside for the offline check. Bars share "
               "one scale. Turn sets on and off above.")
    return Drawn(body, caption, "Demonstrations per slot in the three training sets")


# ── 7. The wording pools ───────────────────────────────────────────────────────────────────
@figure(7, "demonstrations", "wordings", ["october.json", DEMOS])
def wordings(data: core.Data) -> Drawn:
    o, _w = sets(data)
    pools = o["pools"]
    n = {"verb": len(pools["verb"]), "object": len(pools["object"]), "slot": pools["slot_count"],
         "rack": len(pools["rack"]["left"]), "bin": len(pools["bin"]), "template": len(pools["template"])}
    assert all(len(v) == n["slot"] for v in pools["slot"].values()) and len(pools["rack"]["right"]) == n["rack"]
    rack_move = n["verb"] * n["object"] * (n["slot"] * n["rack"]) ** 2 * n["template"]
    bin_move = n["verb"] * n["object"] * (n["slot"] * n["rack"]) * n["bin"] * n["template"]
    says(data, DEMOS, f"6 × 4 × (5 × 4) × (5 × 4) × 4 = {grouped(rack_move)} wordings of one rack-to-rack move, and 6 × 4 × "
                      f"(5 × 4) × 5 × 4 = {grouped(bin_move)} of one move to the bin")
    says(data, DEMOS, "Slot 6 has \"the last slot\" in place of \"spot 6\".")
    PARTS = [("verb", "Verb"), ("object", "Object"), ("slot", "Slot"), ("rack", "Rack"), ("bin", "Bin"), ("template", "Sentence form")]
    values = {"verb": pools["verb"], "object": pools["object"], "slot": pools["slot"]["3"] + ["(slot 6: " + pools["slot"]["6"][-1] + ")"],
              "rack": pools["rack"]["left"] + pools["rack"]["right"], "bin": pools["bin"], "template": pools["template"]}
    fid = "fig-wordings"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        y = pad + s * 0.9
        body.append(t(pad, y, "One move between racks", s, SUB))
        y += s * 1.1
        # The product as boxes, each part clickable.
        terms = [("verb", str(n["verb"])), ("×", None), ("object", str(n["object"])), ("×", None),
                 ("(", None), ("slot", str(n["slot"])), ("×", None), ("rack", str(n["rack"])), (")", None), ("×", None),
                 ("(", None), ("slot", str(n["slot"])), ("×", None), ("rack", str(n["rack"])), (")", None), ("×", None),
                 ("template", str(n["template"]))]
        narrow = wide and size.w < 900      # the half-width canvas it has beside Figure 8
        bw, gap = (34, 4) if narrow else (62, 8) if wide else (30, 2)
        ow = 12 if narrow else 18 if wide else 10

        def product(y, terms, total):
            x = pad
            for key, v in terms:
                if v is None:
                    body.append(t(x + ow / 2, y + s * 1.25, key, s, SUB, "middle"))
                    x += ow + gap
                    continue
                g = rect(x, y, bw, s * 1.8, core.BG, LINE, 1.2, rx=6) + t(x + bw / 2, y + s * 1.25, v, s, INK, "middle", 650, mono=True)
                body.append(core.clickable(f"<title>{esc(dict(PARTS)[key])}: {v}</title>{g}", {"part": key}, f"Show the {dict(PARTS)[key].lower()} pool"))
                body.append(core.layer("part", key, rect(x - 3, y - 3, bw + 6, s * 1.8 + 6, "none", ACCENT, 2.5, rx=8), key == "slot"))
                x += bw + gap
            if wide:
                body.append(t(x + 4, y + s * 1.25, f"= {grouped(total)}", s, ACCENT, weight=650, mono=True))
                fit(f"= {grouped(total)}", size.w - pad - x - 4, s)
            else:
                body.append(t(pad, y + s * 3.1, f"= {grouped(total)}", s, ACCENT, weight=650, mono=True))
            return x
        product(y, terms, rack_move)
        y += s * (3.2 if wide else 4.6)
        body.append(t(pad, y, "One move to the bin", s, SUB))
        y += s * 1.1
        terms_bin = terms[:10] + [("bin", str(n["bin"])), ("×", None), ("template", str(n["template"]))]
        product(y, terms_bin, bin_move)
        y += s * (3.0 if wide else 4.4)
        body.append(line(pad, y, size.w - pad, y, LINE, 1))
        y += s * 1.8
        bottom = y
        for key, label in PARTS:
            out = [t(pad, y, f"{label}: {n[key]} forms" + (" per slot" if key == "slot" else " per rack" if key == "rack" else ""),
                     size.head, INK, weight=650)]
            vals = values[key]
            cols = 2 if wide else 1
            cw = (size.w - 2 * pad) / cols
            rows_n = -(-len(vals) // cols)
            for i, v in enumerate(vals):
                vx = pad + (i // rows_n) * cw
                vy = y + s * 1.9 + (i % rows_n) * s * 1.4
                out.append(t(vx, vy, f"“{v}”" if not v.startswith("(") else v, s, INK))
            yy = y + s * 1.9 + rows_n * s * 1.4
            if key == "slot":
                m_, yy = lines(pad, yy + s * 0.2, "shown for slot 3; every slot has the same five forms with its own number",
                               size.w - 2 * pad, size, SUB)
                out.append(m_)
            body.append(core.layer("part", key, "".join(out), key == "slot"))
            bottom = max(bottom, yy)
        desc = (f"The wording pools of the 100: {n['verb']} verbs, {n['object']} objects, {n['slot']} forms per slot, {n['rack']} "
                f"per rack, {n['bin']} for the bin and {n['template']} sentence forms. Multiplied: {grouped(rack_move)} wordings "
                f"of one rack-to-rack move and {grouped(bin_move)} of one move to the bin. " +
                " ".join(f"{label}: " + "; ".join(values[k]) + "." for k, label in PARTS))
        return core.svg(sid, size, bottom + pad * 0.2, "The wording pools and what they multiply to", desc, body)

    rows_ = [Row("part", "Pool", [Option(k, label) for k, label in PARTS])]
    body = core.explorer_body(fid, rows_, [Panel("all", "The wording pools and what they multiply to", draw(core.wide(600)),
                                                 draw(PHONE))], {"part": "slot"}, "all")
    caption = ("The pools each part of a command of the 100 was drawn from (<code>coverage.pools</code>) and the wordings "
               "they multiply to, as the Data page computes it: design arithmetic, not a count of recorded wordings. Pick a "
               "pool, or click its box, to read its forms.")
    return Drawn(body, caption, "The wording pools and what they multiply to")


# ── 8. How many commands a move has ────────────────────────────────────────────────────────
@figure(8, "demonstrations", "per-move", ["october.json", "ws220.json", DEMOS])
def per_move(data: core.Data) -> Drawn:
    o, w = sets(data)
    wd = o["wordings"]
    assert wd["distinct"] == o["episodes"] == 100 and wd["moves"] == len(o["demos"]) and wd["max_per_move"] == max(o["demos"].values())
    says(data, DEMOS, "its 220 demonstrations have 48 distinct commands, one for each move")
    assert w["moves"] == 48
    hist = {k: collections.Counter(d["demos"].values()) for k, d in (("ws100", o), ("ws220", w))}
    top_k = max(max(h) for h in hist.values())
    top_n = max(max(h.values()) for h in hist.values())
    fid = "fig-per-move"
    SETS = [("ws100", "The 100", f"{wd['distinct']} commands for {o['episodes']} demonstrations of {len(o['demos'])} moves: "
                                 "every demonstration its own wording."),
            ("ws220", "The 220", f"{w['moves']} commands for {w['episodes']} demonstrations of {w['moves']} moves: one "
                                 "sentence per move, however many demonstrations it has.")]

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        x0, x1 = pad + (60 if wide else 44), size.w - pad
        y0 = pad + s * 1.6
        ph = 300 if wide and size.w >= 900 else 220
        cw = (x1 - x0) / top_k
        body.append(t(pad, pad + s * 0.6, "moves", s, SUB))
        for v in range(0, top_n + 1, 4):
            yy = y0 + ph - ph * v / top_n
            body.append(line(x0, yy, x1, yy, LINE, 1, ' stroke-dasharray="2 4"'))
            body.append(t(x0 - 8, yy + s * 0.35, str(v), s, SUB, "end", mono=True))
        for k in range(1, top_k + 1):
            body.append(t(x0 + cw * (k - 0.5), y0 + ph + s * 1.4, str(k), s, SUB, "middle", mono=True))
        body.append(t((x0 + x1) / 2, y0 + ph + s * 2.9, "demonstrations of the move", s, SUB, "middle"))
        ends = []
        for key, _name, words in SETS:
            out = []
            for k, cnt in sorted(hist[key].items()):
                hh = ph * cnt / top_n
                bx = x0 + cw * (k - 1) + cw * 0.15
                out.append(f'<g><title>{cnt} moves with {k} demonstration{"s" if k > 1 else ""}</title>'
                           f'{rect(bx, y0 + ph - hh, cw * 0.7, hh, ACCENT if key == "ws220" else GREY, rx=3)}</g>')
                out.append(t(bx + cw * 0.35, y0 + ph - hh - s * 0.4, str(cnt), s, INK, "middle", 600, mono=True))
            m_, yy_ = lines(pad, y0 + ph + s * 4.6, words, size.w - 2 * pad, size, INK)
            out.append(m_)
            ends.append(yy_)
            body.append(core.layer("set", key, "".join(out), key == "ws100"))
        body.append(line(x0, y0 + ph, x1, y0 + ph, LINE, 1.5))
        bottom = y0 + ph + s * 4.6 + s * 1.35 * max(len(core.wrap_text(wds, size.w - 2 * pad, s)) for _k, _n, wds in SETS)
        if wide and size.w < 900:  # the lines as drawn, which wrap a little earlier than the estimate
            bottom = max(ends) - s * 0.2
        desc = ("How many moves have each number of demonstrations. " + " ".join(
            f"{name}: " + ", ".join(f"{cnt} moves with {k}" for k, cnt in sorted(hist[key].items())) + ". " + words
            for key, name, words in SETS))
        return core.svg(sid, size, bottom + pad * 0.2, "How many demonstrations, and commands, each move has", desc, body)

    rows_ = [Row("set", "Set", [Option(k, n) for k, n, _w in SETS])]
    body = core.explorer_body(fid, rows_, [Panel("all", "How many demonstrations, and commands, each move has",
                                                 draw(core.wide(600)), draw(PHONE))], {"set": "ws100"}, "all")
    caption = ("How many moves have one, two or more demonstrations (<code>demos</code>). In the 100 every demonstration has "
               "its own wording, so a move's demonstrations are also its wordings; the 220 have one sentence per move. Pick "
               "a set.")
    return Drawn(body, caption, "How many demonstrations, and commands, each move has")


# ── 9. The wrist at release ────────────────────────────────────────────────────────────────
@figure(10, "demonstrations", "release", [DEMOS])
def release(data: core.Data) -> Drawn:
    says(data, DEMOS, "The old 70 released with a flatter wrist (wflex −28 to −43) than batches 1–2 (−42 to −61).")
    RANGES = [("the old 70, 14 Oct", -43, -28, GREY), ("the 150 new, 28 Oct and 3 Nov", -61, -42, ACCENT)]
    fid = "fig-release"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        lab_w = max(text_width(n, s) for n, *_r in RANGES) + 34 if wide else 24
        x0, x1 = pad + lab_w, size.w - pad - 24
        lo, hi = -65, -25
        X = lambda v: x0 + (x1 - x0) * (v - lo) / (hi - lo)
        y = pad + s * 0.9
        body.append(t(x0 if size.w >= 1000 or not wide else pad, y, "wrist_flex (wflex) when the gripper opens", s, SUB))
        y += s * 1.2
        for name, a, b, color in RANGES:
            if wide:
                body.append(t(pad, y + s * 1.2, name, s, INK))
                by = y + s * 0.3
            else:
                body.append(t(pad, y + s * 0.9, name, s, INK))
                by = y + s * 1.4
            body.append(f'<g><title>{esc(name)}: {a} to {b}</title>{rect(X(a), by, X(b) - X(a), s * 1.3, color, rx=4)}</g>')
            body.append(t(X(a) - 6, by + s, f"{a}".replace("-", "−"), s, INK, "end", mono=True))
            body.append(t(X(b) + 6, by + s, f"{b}".replace("-", "−"), s, INK, mono=True))
            y = by + s * 2.6
        for v in range(lo, hi + 1, 10):
            body.append(line(X(v), y - s * 0.4, X(v), y, LINE, 1.5))
            body.append(t(X(v), y + s * 1.2, f"{v}".replace("-", "−"), s, SUB, "middle", mono=True))
        body.append(line(x0, y - s * 0.4, x1, y - s * 0.4, LINE, 1.5))
        y += s * 2.6
        body.append(t(x1, y, "flatter →", s, SUB, "end"))
        desc = "The wrist pitch at release: " + "; ".join(f"{n}, wflex {a} to {b}" for n, a, b, _c in RANGES) + "."
        return core.svg(sid, size, y + pad * 0.4, "The wrist at release, by batch", desc, body)

    caption = ("The wrist pitch (<code>wflex</code>) at the moment the gripper opened, in the old 70 and in the 150 new "
               "demonstrations, as the 9 November Lab note gives the ranges. The old 70 released with a flatter wrist.")
    return Drawn(core.static_body(Panel("all", "The wrist at release, by batch", draw(core.wide(760)), draw(PHONE))), caption,
                 "The wrist at release, by batch")


# ── 10. What differs between the batches ───────────────────────────────────────────────────
DIFFS = [  # key, row of the record's table, button, which batches differ (old 70, 28 Oct, 3 Nov), the record's words
    ("light", "Light", "Light", (True, False, False)),
    ("camera", "`left_top` (across the table) position", "Camera position", (True, False, False)),
    ("depth", "Depth", "Depth stream", (False, False, True)),
    ("release", "Release style", "Release style", (True, False, False)),
    ("racks", "Racks", "Racks", (False, False, False)),
]


@figure(9, "demonstrations", "batch-diffs", ["ws220.json", DEMOS])
def batch_diffs(data: core.Data) -> Drawn:
    _o, w = sets(data)
    table = {r[0]: plain(r[1]) for r in record_table(data, DEMOS, "Camera differences between batches")[1:]}
    for _k, row, *_ in DIFFS:
        assert row in table, row
    says(data, DEMOS, "28 October within +0.4, −0.6 px")
    says(data, DEMOS, "the side cameras are almost black in demonstrations 75 to 99 of the 100. Runs 15 to 20 were dropped "
                      "from the 220 as too dark.")
    fid = "fig-batch-diffs"
    cols = [f"the old 70 ({w['batches']['ws100']['episodes']})", f"28 Oct ({w['batches']['contrast']['episodes']})",
            f"3 Nov ({w['batches']['contrast+depth']['episodes']})"]

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        # Wide: the table on the left, the picked difference's account beside it.
        right = pad + 600 if wide else size.w - pad
        card_x = right + 40
        lab_w = 260 if wide else 160
        cw = (right - pad - lab_w) / 3
        y = pad + s * 0.6
        for i, c in enumerate(cols):
            parts = c.split(" (")
            for j, p in enumerate(parts):
                body.append(t(pad + lab_w + cw * (i + 0.5), y + s * (0.6 + 1.2 * j), p if j == 0 else "(" + p, s, INK, "middle", 600))
        y += s * 2.8
        rh = s * 2.0
        top = y
        for key, _row, label, marks in DIFFS:
            g = [rect(pad - 6, y, right - pad + 12, rh, "transparent"), line(pad, y, right, y, LINE, 1),
                 t(pad, y + rh * 0.65, label, s, INK)]
            for i, m in enumerate(marks):
                cx = pad + lab_w + cw * (i + 0.5)
                if m:
                    g.append(f'<circle cx="{cx:.1f}" cy="{y + rh / 2:.1f}" r="{s * 0.45:.1f}" fill="{ACCENT}"/>')
                else:
                    g.append(line(cx - s * 0.4, y + rh / 2, cx + s * 0.4, y + rh / 2, DIM, 1.5))
            body.append(core.clickable("".join(g), {"diff": key}, f"Show {label.lower()}"))
            body.append(core.layer("diff", key, rect(pad - 8, y + 2, right - pad + 16, rh - 4, "none", INK, 2.5, rx=8),
                                   key == "camera"))
            y += rh
        body.append(line(pad, y, right, y, LINE, 1))
        y += s * 1.4
        m_, y = lines(pad, y, "dot: this batch differs from the others · dash: the same", right - pad, size, SUB)
        body.append(m_)
        y += s * 0.85
        bottom = y
        if wide:
            bottom, y = y - s * 1.6, pad + s * 1.1
        cx_ = card_x if wide else pad
        for key, row, label, _m in DIFFS:
            m_, yy = lines(cx_, y + s * 1.7, table[row], size.w - pad - cx_, size)
            body.append(core.layer("diff", key, t(cx_, y, label, size.head, INK, weight=650) + m_, key == "camera"))
            bottom = max(bottom, yy)
        desc = ("What differs between the three batches of the 220: " + "; ".join(
            f"{label}: " + (", ".join(c for c, m in zip(cols, marks) if m) or "none") for _k, _r, label, marks in DIFFS) +
                ". " + " ".join(f"{label}: {table[row]}" for _k, row, label, _m in DIFFS))
        return core.svg(sid, size, bottom + pad * 0.2, "What differs between the batches", desc, body)

    rows_ = [Row("diff", "Difference", [Option(k, label) for k, _r, label, _m in DIFFS])]
    takeaways = [Takeaway("The old 70 are the odd ones", "They differ from the 150 new demonstrations in light, in where the "
                          "across-the-table camera stood and in how the wrist released.", {"diff": "release"}, [])]
    body = core.explorer_body(fid, rows_, [Panel("all", "What differs between the batches", draw(WIDE), draw(PHONE))],
                              {"diff": "camera"}, "all", takeaways=takeaways)
    caption = ("Which batch of the 220 differs from the others in each respect the record lists, with the batch sizes of "
               "<code>batches</code> in <code>src/data/ws220.json</code>. Pick a difference, or click or press Enter on its "
               "row, to read the record's account.")
    return Drawn(body, caption, "What differs between the batches")


# ── 11. The copies the models trained on ───────────────────────────────────────────────────
@figure(11, "demonstrations", "copies", ["registry.json", "october.json", DEMOS])
def copies(data: core.Data) -> Drawn:
    o, w = sets(data)
    rows = record_table(data, DEMOS, "Training copies of the sets")[1:]
    reg = {m["name"]: m for m in data.json("registry.json")["models"]}
    COPIES = []
    for i, (copy, demos_n, frames, changed, models) in enumerate(rows):
        names = [n.strip() for n in plain(models).replace(" (Mango Sorbet and Mango Chutney are Mango Lassi's weights)", "").split(",")]
        fr = int(frames.replace(",", ""))
        for n in names:
            assert reg[n]["frames"] == fr, f"{n}: registry.json gives other frames than the record"
        COPIES.append((f"c{i}", plain(copy), demos_n, fr, plain(changed), plain(models)))
    assert o["trim_frames"] == COPIES[2][3]
    says(data, DEMOS, "| `vial-sort-slots-220`, cleaned | 220 | 113,010 |")
    LABELS = ["100 as recorded", "100, first trim", "100, at the let-go", "100, cleaned", "220, cleaned", "220 minus 8"]
    fid = "fig-copies"
    top = w["frames"]

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        # Wide: the bars on the left, the picked copy's card beside them.
        right = pad + 640 if wide else size.w - pad
        card_x = right + 40
        lab_w = 250 if wide else 0
        x0 = pad + lab_w
        bw = right - x0 - 110
        y = pad + s * 0.6
        rows_all = [("pub220", "220 as published", w["frames"])] + [(c[0], LABELS[i], c[3]) for i, c in enumerate(COPIES)]
        for key, label, fr in rows_all:
            hh = s * 1.3
            if wide:
                ty, by = y + s * 1.05, y + s * 0.1
            else:
                ty, by = y + s * 0.9, y + s * 1.3
            col = GREY if key == "pub220" else ACCENT
            g = [t(pad, ty, label, s, INK if key != "pub220" else SUB),
                 rect(x0, by, bw * fr / top, hh, col if key != "pub220" else "none", GREY if key == "pub220" else None, 1.5, rx=3),
                 t(x0 + bw * fr / top + 8, by + hh * 0.8, grouped(fr), s, INK, mono=True)]
            hit = rect(pad - 4, y, right - pad + 8, by + hh + 4 - y, "transparent")
            if key == "pub220":
                body.append(f"<g><title>vial-sort-slots-220 as published: {grouped(fr)} frames</title>{''.join(g)}</g>")
            else:
                body.append(core.clickable(hit + "".join(g), {"copy": key}, f"Show the copy {label}"))
                body.append(core.layer("copy", key, rect(pad - 8, y - 2, right - pad + 16, by + hh + 6 - y, "none", INK, 2.5, rx=8),
                                       key == "c4"))
            y = by + hh + s * 0.7
        if wide:
            body.append(line(card_x - 20, pad, card_x - 20, y, LINE, 1))
            bottom, y = y, pad + s * 1.1
        else:
            body.append(line(pad, y + s * 0.2, size.w - pad, y + s * 0.2, LINE, 1))
            y += s * 2.0
            bottom = y
        cx_ = card_x if wide else pad
        for key, copy, demos_n, fr, changed, models in COPIES:
            items = [f"Demonstrations: {demos_n}; frames: {grouped(fr)}.", f"What changed: {changed}.", f"Models: {models}."]
            head, yy = lines(cx_, y, copy, size.w - pad - cx_, size, INK, 650)
            m_, yy = bullets(cx_, yy + s * 0.4, items, size.w - pad - cx_, size)
            body.append(core.layer("copy", key, head + m_, key == "c4"))
            bottom = max(bottom, yy)
        desc = ("Frames of each copy the models trained on, against the 220 as published (" + grouped(w["frames"]) + "): " +
                "; ".join(f"{c[1]}: {grouped(c[3])} frames, for {c[5]}" for c in COPIES) + ".")
        return core.svg(sid, size, bottom + pad * 0.2, "The copies the models trained on", desc, body)

    rows_ = [Row("copy", "Copy", [Option(c[0], LABELS[i]) for i, c in enumerate(COPIES)])]
    body = core.explorer_body(fid, rows_, [Panel("all", "The copies the models trained on", draw(WIDE), draw(PHONE))],
                              {"copy": "c4"}, "all")
    caption = ("The frames of each copy the models trained on, one scale, against the 220 as published (grey outline), from "
               "<code>frames</code> in <code>src/data/registry.json</code> and <code>trim_frames</code> in "
               "<code>src/data/october.json</code>, grouped as the record's table groups them. Pick a copy, or click or "
               "press Enter on its bar, to read what changed and which models trained on it.")
    return Drawn(body, caption, "The copies the models trained on")


# ── 12. The 8 set aside for the offline check ──────────────────────────────────────────────
@figure(12, "demonstrations", "set-aside", ["ws220.json", "results.json", DEMOS])
def set_aside(data: core.Data) -> Drawn:
    _o, w = sets(data)
    b = w["batches"]
    says(data, DEMOS, "are episodes " + ", ".join(str(e) for e in SET_ASIDE[:-1]) + f" and {SET_ASIDE[-1]} of the 220")
    says(data, DEMOS, "They are one every 27 episodes, starting at episode 7")
    says(data, DEMOS, "It is episode 141 of the sheet and 211 of the 220")
    assert all(SET_ASIDE[i + 1] - SET_ASIDE[i] == 27 for i in range(7))
    ds = data.json("results.json")["demo_sets"]
    a, c = ds["vial-sort-slots-220"], ds[SET_212]
    assert a["episodes"] - c["episodes"] == len(SET_ASIDE)
    lost = {k: {p: a[k][p] - c[k][p] for p in a[k] if a[k][p] != c[k][p]} for k in ("per_source", "per_destination")}
    assert sum(lost["per_source"].values()) == sum(lost["per_destination"].values()) == len(SET_ASIDE)
    edges = [0, b["ws100"]["episodes"], b["ws100"]["episodes"] + b["contrast"]["episodes"], w["episodes"]]
    in_batch = [sum(1 for e in SET_ASIDE if edges[i] <= e < edges[i + 1]) for i in range(3)]
    assert all(abs(e - x) > 1 for e in SET_ASIDE for x in edges), "an episode sits at a batch edge: 0- or 1-based matters"
    fid = "fig-set-aside"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        full = size.w - 2 * pad
        X = lambda e: pad + full * e / w["episodes"]
        y = pad + s * 0.9
        m_, y = lines(pad, y, "The 220 in order, one tick per episode set aside", full, size, SUB)
        body.append(m_)
        y += s * 0.6
        bh = s * 2.2
        for i, (key, name, _d) in enumerate(BATCHES):
            xa, xb = X(edges[i]), X(edges[i + 1])
            body.append(rect(xa + 1, y, xb - xa - 2, bh, GREY if key == "ws100" else ACCENT, rx=3, extra=' fill-opacity="0.35"'))
            lab = f"{name}: {in_batch[i]}" if wide else f"{in_batch[i]}"
            body.append(t((xa + xb) / 2, y + bh + s * 1.3, lab, s, INK, "middle"))
        for e in SET_ASIDE:
            body.append(f'<g><title>episode {e}</title>{line(X(e), y - 6, X(e), y + bh + 6, INK, 3)}</g>')
        y += bh + s * 1.6
        if not wide:
            m_, y = lines(pad, y + s * 1.4, "per batch: the old 70, 28 Oct, 3 Nov", full, size, SUB)
            body.append(m_)
        y += s * 1.0
        m_, y = lines(pad, y, "What the 212 lack, slot by slot", full, size, SUB)
        body.append(m_)
        y += s * 0.4
        for title, key in (("starting at", "per_source"), ("ending at", "per_destination")):
            items = [f"{p} −{v}" for p, v in lost[key].items()]
            m_, y = lines(pad, y, f"{title}: " + ", ".join(items), full, size, INK, mono=False)
            body.append(m_)
            y += s * 0.2
        desc = ("The 220 in order, with the 8 episodes set aside for the offline check: " + ", ".join(map(str, SET_ASIDE)) +
                f"; {in_batch[0]} in the old 70, {in_batch[1]} in the 28 October batch, {in_batch[2]} in the 3 November batch. "
                "What the 212 lack: starting at " + ", ".join(f"{p} {v}" for p, v in lost["per_source"].items()) +
                "; ending at " + ", ".join(f"{p} {v}" for p, v in lost["per_destination"].items()) + ".")
        return core.svg(sid, size, y + pad * 0.2, "The 8 demonstrations set aside for the offline check", desc, body)

    caption = ("The 220 in recording order, the old 70 first (grey), then 28 October and 3 November (teal), with the 8 "
               "episodes Isaac 0.5 Expert's copy leaves out so that the offline check scores the model on demonstrations it "
               "never saw; under it, how many demonstrations the 212 lack at each slot (<code>demo_sets</code> in "
               "<code>src/data/results.json</code>, 220 minus 212). The episode numbers are the record's.")
    return Drawn(core.static_body(Panel("all", "The 8 demonstrations set aside for the offline check", draw(core.wide(800)),
                                        draw(PHONE))), caption, "The 8 demonstrations set aside for the offline check")


# ── 13. The published sets ─────────────────────────────────────────────────────────────────
@figure(13, "demonstrations", "published", ["datasets.json", DEMOS])
def published(data: core.Data) -> Drawn:
    sets_ = [d for d in data.json("datasets.json")["datasets"] if d["kind"] == "training"]
    sets_.sort(key=lambda d: (d["updated"], d["name"]))
    assert len(sets_) == 10 and all(d["fps"] == 30 and d["format"] == "v3.0" and not d["private"] for d in sets_)
    says(data, DEMOS, "Earlier sets** (`datasets`): six, uploaded 2026-06-07 to 2026-08-22, from 40 to 150 episodes")
    says(data, DEMOS, "All on Hugging Face under the account `sari-abdan`, public, LeRobot format `v3.0`, 30 frames a second")
    rollouts = sum(1 for d in data.json("datasets.json")["datasets"] if d["kind"] == "rollout")
    fid = "fig-published"
    top = max(d["episodes"] for d in sets_)

    def rig(d):
        return "the earlier rig" if d["cameras"][0].startswith("cam_") else "the current rig"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        days = Days(day("2026-06-01"), day("2026-11-20"), pad + (50 if wide else 40), size.w - pad - 14)
        y0 = pad + s * 1.4
        ph = 220 if wide else 180
        body.append(t(pad, pad + s * 0.6, "episodes", s, SUB))
        for v in (0, 100, 200):
            yy = y0 + ph - ph * v / top
            body.append(line(days.x0, yy, days.x1, yy, LINE, 1, ' stroke-dasharray="2 4"'))
            body.append(t(days.x0 - 8, yy + s * 0.35, str(v), s, SUB, "end", mono=True))
        seen = collections.Counter()
        for d in sets_:
            x = days.x(day(d["updated"]))
            k = seen[d["updated"]]
            seen[d["updated"]] += 1
            x += (k - (1 if d["updated"] == "2026-11-10" else 0)) * (s * 1.1)
            yy = y0 + ph - ph * d["episodes"] / top
            col = ACCENT if rig(d) == "the current rig" else GREY
            g = (f'{line(x, y0 + ph, x, yy, col, 3)}<circle cx="{x:.1f}" cy="{yy:.1f}" r="{s * 0.5:.1f}" fill="{col}"/>'
                 f'<rect x="{x - s * 0.8:.1f}" y="{yy - s * 0.9:.1f}" width="{s * 1.6:.1f}" height="{y0 + ph - yy + s * 0.9:.1f}" fill="transparent"/>')
            body.append(core.clickable(f"<title>{esc(d['name'])}, {d['updated']}, {d['episodes']} episodes</title>{g}",
                                       {"set": d["name"]}, f"Show {d['name']}"))
            body.append(core.layer("set", d["name"], ring(x, yy, s * 0.5 + 6), d["name"] == "vial-sort-slots-220"))
        body.append(days.axis(y0 + ph, size, [day("2026-06-15"), day("2026-08-15"), day("2026-10-15")]))
        y = y0 + ph + s * 2.6
        items = [(legend_box("solid", GREY, ""), "earlier rig"), (legend_box("solid", ACCENT, ""), "current rig")]
        leg, y = Legend(items).draw(size, y)
        body.append(leg)
        body.append(line(pad, y + s * 0.6, size.w - pad, y + s * 0.6, LINE, 1))
        y += s * 2.4
        bottom = y
        for d in sets_:
            items = [f"Uploaded {d['updated']}; {d['episodes']} episodes, {grouped(d['frames'])} frames at {d['fps']} a second.",
                     f"Cameras: {', '.join(d['cameras'])}.", f"Recorded on {rig(d)}."]
            m_, yy = bullets(pad, y + s * 1.7, items, size.w - 2 * pad, size)
            body.append(core.layer("set", d["name"], t(pad, y, d["name"], size.head, INK, weight=650, mono=True) + m_,
                                   d["name"] == "vial-sort-slots-220"))
            bottom = max(bottom, yy)
        desc = ("The demonstration sets on Hugging Face by upload day and size: " + "; ".join(
            f"{d['name']}, {d['updated']}, {d['episodes']} episodes, {grouped(d['frames'])} frames, cameras {', '.join(d['cameras'])}"
            for d in sets_) + ".")
        return core.svg(sid, size, bottom + pad * 0.2, "The published demonstration sets", desc, body)

    rows_ = [Row("set", "Set", [Option(d["name"], d["name"].replace("vial-sort-", "")) for d in sets_])]
    body = core.explorer_body(fid, rows_, [Panel("all", "The published demonstration sets", draw(WIDE), draw(PHONE))],
                              {"set": "vial-sort-slots-220"}, "all")
    caption = (f"The {len(sets_)} demonstration sets on Hugging Face, by upload day and number of episodes (<code>training</code> "
               "entries of <code>src/data/datasets.json</code>): grey the six of the earlier rig, teal the four of the current "
               "one; sets uploaded on the same day stand side by side. All are public, in LeRobot format v3.0 at 30 frames a "
               f"second. The {rollouts} rollout recordings beside them are not demonstrations and are not drawn. Pick a set "
               "above, or click or press Enter on its mark, to read its size and cameras.")
    return Drawn(body, caption, "The published demonstration sets")


# ── 14. Which runs were dark ───────────────────────────────────────────────────────────────
@figure(14, "demonstrations", "dark", [DEMOS])
def dark(data: core.Data) -> Drawn:
    says(data, DEMOS, "the side cameras are almost black in demonstrations 75 to 99 (25 demonstrations)")
    says(data, DEMOS, "The batch table says runs 15 to 20 were dropped as too dark (30 demonstrations, matching 100 − 70)")
    says(data, DEMOS, "how runs and demonstrations are numbered is not stated")
    says(data, DEMOS, "The wrist camera dropped off the bus three times (demonstrations 47, 53 and 60).")
    says(data, DEMOS, "To a new spot every ten demonstrations")
    says(data, DEMOS, "the 5 exceptions are the first run")
    says(data, DEMOS, "Twenty runs of five.")
    fid = "fig-dark"
    LAYERS = [("dark", "Too dark", True), ("again", "Recorded again", True), ("bin", "Bin moved", False),
              ("first", "First run", False)]

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        pid = f"{sid}-hatch"
        body = []
        full = size.w - 2 * pad
        y = pad + s * 0.9
        m_, y = lines(pad, y, "By run, as the batch table numbers them: 20 runs of five", full, size, SUB)
        body.append(m_)
        y += s * 0.2
        rw = full / 20
        bh = s * 2.0
        for r in range(1, 21):
            x = pad + (r - 1) * rw
            body.append(rect(x + 1.5, y, rw - 3, bh, core.BG, LINE, 1, rx=3))
            if wide or r in (1, 5, 10, 15, 20):
                body.append(t(x + rw / 2, y + bh + s * 1.2, str(r), s, SUB, "middle", mono=True))
        body.append(core.layer("show", "dark", "".join(
            rect(pad + (r - 1) * rw + 1.5, y, rw - 3, bh, ALERT, rx=3, extra=' fill-opacity="0.55"') for r in range(15, 21)), True))
        body.append(core.layer("show", "first", rect(pad + 1.5, y, rw - 3, bh, ACCENT, rx=3), False))
        y += bh + s * 2.6
        m_, y = lines(pad, y, "By demonstration, as the recording notes number them: 100", full, size, SUB)
        body.append(m_)
        y += s * 0.2
        dw = full / 100
        body.append(rect(pad, y, full, bh, core.BG, LINE, 1, rx=3))
        body.append(core.layer("show", "dark", f'<g><title>demonstrations 75 to 99: side cameras almost black</title>'
                                               f'{rect(pad + 75 * dw, y, 25 * dw, bh, ALERT, rx=3, extra=" fill-opacity=\"0.55\"")}</g>', True))
        body.append(core.layer("show", "again", "".join(
            f'<g><title>demonstration {e}: recorded again</title>{line(pad + (e + 0.5) * dw, y - 6, pad + (e + 0.5) * dw, y + bh + 6, INK, 3)}</g>'
            for e in (47, 53, 60)), True))
        body.append(core.layer("show", "bin", "".join(line(pad + e * dw, y + 4, pad + e * dw, y + bh - 4, ACCENT, 2)
                                                      for e in range(10, 100, 10)), False))
        labels = [(75, "75"), (99, "99")]
        for e, lab in labels:
            body.append(t(pad + (e + 0.5) * dw, y + bh + s * 1.2, lab, s, SUB, "middle", mono=True))
        again_y = y + bh + s * 1.2 if wide else y - s * 0.6    # wide: under the strip, clear of the heading above it
        body.append(core.layer("show", "again", t(pad + 53.5 * dw, again_y, "47, 53, 60", s, INK, "middle", mono=True), True))
        y += bh + s * (1.4 if wide else 2.6)
        notes = ["Red: too dark. Runs 15 to 20 are 30 demonstrations; demonstrations 75 to 99 are 25. How the two numberings "
                 "line up is not stated.",
                 "Black ticks: the three the wrist camera dropped, recorded again.",
                 "Teal: the bin moved to a new spot every ten demonstrations; the first run has no second vial of the target's "
                 "colour."]
        if not wide:  # the wide figure's caption carries these notes
            m_, y = bullets(pad, y, notes, full, size, INK)
            body.append(m_)
        desc = ("The 100 numbered two ways. By run, 1 to 20: runs 15 to 20 dropped from the 220 as too dark. By demonstration: "
                "the side cameras almost black in 75 to 99; 47, 53 and 60 recorded again after the wrist camera dropped; the "
                "bin moved every ten. How the two numberings line up is not stated.")
        return core.svg(sid, size, y + pad * 0.2, "Which of the 100 were dark, by run and by demonstration", desc, body)

    rows_ = [Row("show", "Show", [Option(k, label, default=on, color=ALERT if k == "dark" else INK if k == "again" else ACCENT)
                                  for k, label, on in LAYERS], multi=True)]
    body = core.explorer_body(fid, rows_, [Panel("all", "Which of the 100 were dark, by run and by demonstration",
                                                 draw(core.wide(900)), draw(PHONE))], {"show": "dark again"}, "all")
    caption = ("The 100 numbered the two ways the Data page numbers them: by run, twenty runs of five, and by demonstration. "
               "Red marks what each count calls too dark: runs 15 to 20, dropped from the 220, and demonstrations 75 to 99, "
               "whose side cameras are almost black; 30 against 25, and how the two numberings line up is not stated. Turn "
               "on the other marks: black ticks for the three demonstrations the wrist camera dropped, recorded again; teal "
               "where the bin moved, every ten demonstrations, and the first run, which has no second vial of the target's "
               "colour.")
    return Drawn(body, caption, "Which of the 100 were dark, by run and by demonstration")


# ── Claims: the numbers the page's prose takes from the data ───────────────────────────────
WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten"}


@claim(PAGE, '<span class="bs-label">The 100</span><b>{} frames</b></div><div><span class="bs-label">Length</span><b>{} min</b>'
             '</div><div><span class="bs-label">Moves</span><b>{}</b>', ["october.json"])
def _specs_100(data):
    o = data.json("october.json")["coverage"]
    return grouped(o["frames"]), o["minutes"], len(o["demos"])


@claim(PAGE, '<span class="bs-label">The 220</span><b>{} frames</b></div><div><span class="bs-label">Length</span><b>{} min</b>'
             '</div><div><span class="bs-label">Moves</span><b>{}</b>', ["ws220.json"])
def _specs_220(data):
    w = data.json("ws220.json")
    return grouped(w["frames"]), w["minutes"], w["moves"]


@claim(PAGE, "<b>The 100</b>: {} moves, none inside a rack; each source slot has {} to {} demonstrations.", ["october.json"])
def _the_100(data):
    o = data.json("october.json")["coverage"]
    return len(o["demos"]), min(o["per_source"].values()), max(o["per_source"].values())


@claim(PAGE, "<b>The 220</b>: {} moves, {} demonstrations inside one rack and {} to the bin.", ["ws220.json"])
def _the_220(data):
    w = data.json("ws220.json")
    return w["moves"], w["same_rack"], w["to_bin"]


@claim(PAGE, "The cleaned copy of the 220 has {} of its {} frames", ["registry.json", "ws220.json"])
def _cleaned(data):
    reg = {m["name"]: m for m in data.json("registry.json")["models"]}
    return grouped(reg["Plain Bagel"]["frames"]), grouped(data.json("ws220.json")["frames"])


@claim(PAGE, "<tr><th><code>{}</code></th><td>{}</td><td>{}</td><td>{}</td>", ["datasets.json"])
def _row_100(data):
    d = {x["name"]: x for x in data.json("datasets.json")["datasets"]}["vial-sort-slots-100"]
    return d["name"], d["episodes"], grouped(d["frames"]), d["updated"]


for _name in ("vial-sort-slots-220", "vial-sort-contrast-51", "vial-sort-contrast-99-depth"):
    def _row(data, _name=_name):
        d = {x["name"]: x for x in data.json("datasets.json")["datasets"]}[_name]
        return d["name"], d["episodes"], grouped(d["frames"]), d["updated"]
    claim(PAGE, "<tr><th><code>{}</code></th><td>{}</td><td>{}</td><td>{}</td>", ["datasets.json"])(_row)


@claim(PAGE, "the 8 set aside come from {} source slots", ["results.json"])
def _set_aside_sources(data):
    ds = data.json("results.json")["demo_sets"]
    a, c = ds["vial-sort-slots-220"]["per_source"], ds[SET_212]["per_source"]
    return (WORDS[sum(1 for p in a if a[p] != c[p])],)


@claim(PAGE, "{} in the old 70, {} in the 28 October batch and {} in the 3 November one", ["ws220.json"])
def _set_aside_batches(data):
    b = data.json("ws220.json")["batches"]
    edges = [0, b["ws100"]["episodes"], b["ws100"]["episodes"] + b["contrast"]["episodes"], 10 ** 6]
    n = [sum(1 for e in SET_ASIDE if edges[i] <= e < edges[i + 1]) for i in range(3)]
    return WORDS[n[0]], WORDS[n[1]], WORDS[n[2]]


@claim(PAGE, "in the 100, {} to {} demonstrations and as many wordings; in the 220, up to {} demonstrations and one sentence",
       ["october.json", "ws220.json"])
def _per_move(data):
    o = data.json("october.json")["coverage"]
    w = data.json("ws220.json")
    assert o["wordings"]["distinct"] == o["episodes"]
    return WORDS[min(o["demos"].values())], WORDS[max(o["demos"].values())], WORDS[max(w["demos"].values())]


@claim(PAGE, "the earlier rig's {} beside the current rig's {}", ["datasets.json"])
def _rigs(data):
    sets_ = [d for d in data.json("datasets.json")["datasets"] if d["kind"] == "training"]
    old = sum(1 for d in sets_ if d["cameras"][0].startswith("cam_"))
    return WORDS[old], WORDS[len(sets_) - old]
