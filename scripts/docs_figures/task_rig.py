"""Figures and claims of the Task and rig page (docs/topics/task-and-rig/index.md).

The figures read the demonstration sets (`src/data/october.json`, `src/data/ws220.json`), the
model registry (`src/data/registry.json`), the published datasets (`src/data/datasets.json`)
and one run's arm test (`src/data/results.json`). What only a record states, such as the
joints of the arm, the rig's incidents, the camera's shift or the earlier rigs, is drawn from
the record, and the script asserts that the record still says it word for word (`says`).
"""
from __future__ import annotations

import datetime as dt

import core
from core import DIM, INK, LINE, SUB, WIDE, Drawn, Legend, Option, Panel, Row, Size, Takeaway
from core import claim, esc, family_color, figure, grouped, line, premise, rect, t, text_width
from mt_parts import arrow, arrow_marker, family_key, fit
from rd_parts import (ACCENT, ALERT, DEMOS, NOTE_9NOV, PHONE, PLACES, RACK, RESULTS, RIG, SLOTS, Days, bullets, day,
                      draw_table_frame, hbar, held_lists, legend_box, lines, picked_ring, place_name, plain, record_table,
                      ring, says, short_day, slot_disc, table_layout)

PAGE = "docs/topics/task-and-rig/index.md"
TEMPLATE = "lab/recording/relabel_prompts.py"


# ── 1. The table, slot by slot ─────────────────────────────────────────────────────────────
@figure(1, "task-and-rig", "racks", ["october.json", "ws220.json", "results.json", RIG, RESULTS])
def racks(data: core.Data) -> Drawn:
    o = data.json("october.json")["coverage"]
    w = data.json("ws220.json")
    hs, hd = held_lists(data)
    assert hs == ["L2", "L5", "R2", "R5"] and hd == ["L2", "L4", "L5", "R2", "R4", "R5"], "the held-out slots changed"
    says(data, RIG, "slots 2 and 5 are held-out sources and slots 2, 4 and 5 held-out destinations")
    says(data, RIG, "The bin is never a source")
    says(data, RIG, "Slot 1 is the one nearest the follower arm.")
    sets = (("the 100", o), ("the 220", w))
    for _n, d in sets:
        assert set(d["per_source"]) == {p for p in SLOTS if p not in hs}, "per_source names other slots"
        assert set(d["per_destination"]) == {p for p in SLOTS if p not in hd} | {"bin"}, "per_destination names other places"
    rows = {r["key"]: r for r in data.json("results.json")["rows"]}
    run = rows["plain-bagel-16000-sync"]
    pb = run["by_destination"]
    held_part = ", ".join(f"{p} {pb[p]['released']}/{pb[p]['rollouts']}" for p in hd)
    trained_part = ", ".join(f"{p} {pb[p]['released']}/{pb[p]['rollouts']}" for p in SLOTS if p not in hd)
    says(data, RESULTS, f"({held_part}; 1.47 ÷ 6)")
    says(data, RESULTS, f"({trained_part}; 4.05 ÷ 6)")
    rack_n = sum(pb[p]["rollouts"] for p in SLOTS)
    says(data, RESULTS, f"Plain Bagel's {rack_n} ({run['rollouts']} rollouts, {pb['bin']['rollouts']} of them asked for the bin)")
    top = max(v for _n, d in sets for k in ("per_source", "per_destination") for v in d[k].values())
    fid = "fig-racks"
    color = ACCENT

    def role(p: str) -> list[str]:
        if p == "bin":
            return ["Only ever a destination; never a source."]
        a = ("As a source: trained, in both sets." if p not in hs else
             "As a source: held out; no demonstration starts here.")
        b = ("As a destination: trained, in both sets." if p not in hd else
             "As a destination: held out; no demonstration ends here.")
        return [a, b]

    def arm(p: str) -> str:
        if p == "bin":
            return (f"On the arm: {run['label']} was asked for the bin in {pb['bin']['rollouts']} of its "
                    f"{run['rollouts']} rollouts; the results record gives its share at the rack slots only.")
        g = pb[p]
        return f"On the arm: {run['label']}, asked for {p}: {g['released']} of {g['rollouts']} in the asked slot."

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        pid = f"{sid}-hatch"
        body = []
        items = [(legend_box("solid", color, pid), "trained"), (legend_box("hatched", color, pid), "held out")]
        leg, y = Legend(items).draw(size, pad)
        body.append(leg)
        if wide:  # the caption says what a slot's halves mean
            y += s * 0.3
        else:
            marks, y = lines(pad, y + s * 1.3, "Left half of a slot: as a source. Right half: as a destination. "
                             "Click a slot, or pick one above.", size.w - 2 * pad, size, SUB)
            body.append(marks)
        centres, boxes, y_table = table_layout(size, y + s * (1.4 if wide else 0.2))
        body.extend(draw_table_frame(size, boxes))
        picks = []
        for p in SLOTS:
            cx, cy, r = centres[p]
            mark = slot_disc(cx, cy, r, p not in hs, p not in hd, color, pid)
            lab = t(cx, cy + r + s * 1.15, p, s, INK, "middle", 600, mono=True)
            hit = f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r + 4:.1f}" fill="transparent"/>'
            picks.append(core.clickable(f"<title>{esc(p)}: {esc(place_name(p))}</title>{hit}{mark}{lab}", {"slot": p},
                                        f"Show {p}, {place_name(p)}"))
            body.append(core.layer("slot", p, ring(cx, cy, r + 6), p == "R3"))
        bx, by, bw, bh = boxes["bin"]
        picks.append(core.clickable(f'<title>the bin</title>{rect(bx + 6, by + 6, bw - 12, bh - 12, color, rx=6)}'
                                    f'{t(bx + bw / 2, by + bh / 2 + s * 0.35, "bin", s, core.BG, "middle", 650)}',
                                    {"slot": "bin"}, "Show the bin"))
        body.append(core.layer("slot", "bin", rect(bx - 5, by - 5, bw + 10, bh + 10, "none", INK, 3, rx=13), False))
        body.extend(picks)
        y = y_table + s * 0.6
        body.append(line(pad, y, size.w - pad, y, LINE, 1))
        y0 = y + s * 1.9
        bottom = y0
        for p in PLACES:
            out = []
            yy = y0
            title = "The bin" if p == "bin" else f"{p} · {place_name(p)}"
            out.append(t(pad, yy, title, size.head, INK, weight=650))
            yy += s * 1.6
            col_w = (size.w - 2 * pad) * (0.46 if wide else 1.0)
            m, yy = bullets(pad, yy, role(p), col_w, size)
            out.append(m)
            # The demonstrations from and to it, in both sets.
            if wide:
                bx0, yb = pad + (size.w - 2 * pad) * 0.52, y0
            else:
                bx0, yb = pad, yy + s * 0.5
            lab_w = 150 if wide else 112
            bar_w = (size.w - pad - bx0 - lab_w - 60)
            out.append(t(bx0, yb, "Demonstrations", s, SUB))
            yb += s * 1.0
            for kind, key in (("from", "per_source"), ("to", "per_destination")):
                for name, d in sets:
                    v = d[key].get(p, 0)
                    out.append(t(bx0, yb + s * 0.95, f"{kind} {p}, {name[4:]}" if wide else f"{kind}, {name[4:]}", s, INK))
                    out.append(hbar(bx0 + lab_w, yb + s * 0.15, bar_w, s * 0.95, v, top, color, str(v), size,
                                    f"{name}: {v} demonstrations {kind} {p}"))
                    yb += s * 1.45
            yy = max(yy, yb) + s * 0.6
            m, yy = lines(pad, yy, arm(p), size.w - 2 * pad, size, INK)
            out.append(m)
            body.append(core.layer("slot", p, "".join(out), p == "R3"))
            bottom = max(bottom, yy)
        desc = ("The table: the left rack L1 to L6, the bin, the right rack R1 to R6. Slots 1, 3 and 6 are trained as a "
                "source and as a destination; slot 4 is trained as a source and held out as a destination; slots 2 and 5 "
                "are held out as both. The bin is only a destination. For the picked place the figure gives the "
                "demonstrations that start and end there in the 100 and the 220, and Plain Bagel's rollouts asked for it. "
                + "; ".join(f"{p}: from it {o['per_source'].get(p, 0)} and {w['per_source'].get(p, 0)}, to it "
                            f"{o['per_destination'].get(p, 0)} and {w['per_destination'].get(p, 0)}" for p in PLACES) + ".")
        return core.svg(sid, size, bottom + pad * 0.3, "The table, slot by slot", desc, body, core.hatch(pid, color))

    options = [Option(p, p) for p in PLACES]
    rows_ = [Row("slot", "Slot", options)]
    takeaways = []
    l4 = (o["per_source"]["L4"], w["per_source"]["L4"])
    takeaways.append(Takeaway("Slot 4 is half trained", f"Never a destination: {l4[0]} start at L4 in the 100, {l4[1]} in "
                              "the 220.", {"slot": "L4"}, []))
    if premise(all(max(d["per_destination"], key=d["per_destination"].get) == "bin" for _n, d in sets),
               "the bin has the most demonstrations of any destination in both sets"):
        takeaways.append(Takeaway("The bin gets the most", f"{o['per_destination']['bin']} of the 100 and "
                                  f"{w['per_destination']['bin']} of the 220 end in the bin.",
                                  {"slot": "bin"}, []))
    if premise(pb["L5"]["released"] > 0, "Plain Bagel put the vial in L5 at least once"):
        takeaways.append(Takeaway("Held out, yet reached", f"No demonstration ends at L5, yet Plain Bagel got "
                                  f"{pb['L5']['released']} of {pb['L5']['rollouts']} there.", {"slot": "L5"}, []))
    body = core.explorer_body(fid, rows_, [Panel("all", "The table, slot by slot", draw(WIDE), draw(PHONE))],
                              {"slot": "R3"}, "all", takeaways=takeaways)
    caption = ("The table as every page draws it, not to scale: the left rack, the bin and the right rack, slots 1 to 6 "
               "from left to right in each, left and right seen from the follower arm, slot 1 nearest it. A slot's left "
               "half is its role as a source, its right half its role as a destination: solid when trained, hatched with a "
               "dashed edge when held out. Pick a place, or click or press Enter on it, to see the demonstrations that "
               "start and end there in the 100 and the 220 (<code>per_source</code>, <code>per_destination</code>) and how "
               "Plain Bagel did when asked for it, as the results record reads it.")
    return Drawn(body, caption, "The table, slot by slot")


# ── 3. The arm and its six joints ──────────────────────────────────────────────────────────
JOINTS = ["shoulder_pan", "shoulder_lift", "elbow_flex", "wrist_flex", "wrist_roll", "gripper"]


@figure(3, "task-and-rig", "joints", [RIG, DEMOS])
def joints(data: core.Data) -> Drawn:
    says(data, RIG, "The six, in order, are `shoulder_pan`, `shoulder_lift`, `elbow_flex`, `wrist_flex`, `wrist_roll` and "
                    "`gripper`")
    says(data, RIG, "gripper, wrist_flex (wrist pitch), and in a release-pose table pan, lift, elbow, wflex")
    says(data, RIG, "A vial between the jaws stops them at about 8° (5.8–10.2°); empty jaws close to 0.4–4.5°.")
    says(data, RIG, "A person moves the leader; the follower copies it during a demonstration and does the work in a rollout.")
    says(data, DEMOS, "The demonstrations' pan per slot is the same in all three batches within 2–3°, so the racks have not "
                      "moved sideways.")
    says(data, DEMOS, "checked from the arm's motion (the shoulder pan stays on the right side)")
    says(data, DEMOS, "The old 70 released with a flatter wrist (wflex −28 to −43) than batches 1–2 (−42 to −61).")
    says(data, DEMOS, "15 of the 220 episodes (9 from the 28 Oct set, 6 from the depth set) open the gripper past 37.4°, up "
                      "to 50.9°, and set the gripper's normalisation span to 50.8° for all 220; the true 99th percentile "
                      "over the merged frames is 36.5°.")
    facts = {
        "shoulder_pan": ["Named pan in the release-pose table of the 9 November Lab note.",
                         "The demonstrations' pan per slot is the same in all three batches within 2–3°, so the racks "
                         "have not moved sideways.",
                         "Episode 211 of the 220 was relabelled from the arm's motion: the shoulder pan stays on the right "
                         "side."],
        "shoulder_lift": ["Named lift in the release-pose table of the 9 November Lab note.",
                          "The records state nothing else about it."],
        "elbow_flex": ["Named elbow in the release-pose table of the 9 November Lab note.",
                       "The records state nothing else about it."],
        "wrist_flex": ["The wrist pitch; wflex in the release-pose table.",
                       "The old 70 demonstrations released with a flatter wrist (wflex −28 to −43) than the 150 new ones "
                       "(−42 to −61)."],
        "wrist_roll": ["The sixth joint, named in the offline check of 4 December.",
                       "The records state nothing else about it."],
        "gripper": ["A vial between the jaws stops them at about 8° (5.8–10.2°); empty jaws close to 0.4–4.5°.",
                    "Merging the 220 widened the gripper's normalisation span to 50.8°: 15 episodes open past 37.4°, "
                    "while the 99th percentile over all frames is 36.5°."],
    }
    says(data, DEMOS, "It is episode 141 of the sheet and 211 of the 220")
    fid = "fig-joints"
    color = ACCENT

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        # The follower arm as a chain, side on; a schematic, not its geometry.
        ax, ay, sc = (pad + 40, pad + 30, 1.0) if wide else (pad + 4, pad + 26, 0.78)
        P = lambda x, y: (ax + x * sc, ay + y * sc)
        base = P(60, 330)
        js = {"shoulder_pan": P(110, 312), "shoulder_lift": P(110, 262), "elbow_flex": P(250, 120),
              "wrist_flex": P(390, 160), "wrist_roll": P(430, 196), "gripper": P(452, 262)}
        body.append(t(pad, pad + s * 0.9, "The follower arm, side on", s, SUB))
        body.append(core.schematic(size))
        body.append(rect(base[0], base[1], 100 * sc, 40 * sc, core.BG, LINE, 2, rx=8))
        chain = [js["shoulder_pan"], js["shoulder_lift"], js["elbow_flex"], js["wrist_flex"], js["wrist_roll"], js["gripper"]]
        d = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in chain)
        body.append(f'<path d="{d}" fill="none" stroke="{SUB}" stroke-width="{14 * sc:.1f}" stroke-linecap="round" '
                    f'stroke-linejoin="round" stroke-opacity="0.55"/>')
        gx, gy = js["gripper"]
        body.append(f'<path d="M{gx - 14 * sc:.1f} {gy + 4:.1f}L{gx - 18 * sc:.1f} {gy + 44 * sc:.1f}M{gx + 14 * sc:.1f} '
                    f'{gy + 4:.1f}L{gx + 18 * sc:.1f} {gy + 44 * sc:.1f}" stroke="{SUB}" stroke-width="{7 * sc:.1f}" '
                    f'stroke-linecap="round"/>')
        r = 17 * sc
        for i, j in enumerate(JOINTS):
            x, y = js[j]
            mark = (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{core.BG}" stroke="{color}" stroke-width="2.5"/>'
                    + t(x, y + s * 0.36, str(i + 1), s, INK, "middle", 650, mono=True))
            body.append(core.clickable(f"<title>{i + 1} {j}</title>{mark}", {"joint": j}, f"Show joint {i + 1}, {j}"))
            body.append(core.layer("joint", j, ring(x, y, r + 5, INK), j == "gripper"))
        arm_bottom = base[1] + 40 * sc + s * 1.2
        # The list of the six, each clickable, and the picked joint's card.
        if wide:
            lx, ly, lw = 600, pad + s * 0.9, size.w - pad - 600
        else:
            lx, ly, lw = pad, arm_bottom + s * 1.0, size.w - 2 * pad
        body.append(t(lx, ly, "The six joints, in order", s, SUB))
        ly += s * 0.6
        cols = 2
        cw = lw / cols
        for i, j in enumerate(JOINTS):
            cx = lx + (i % cols) * cw
            cy = ly + (i // cols) * s * 2.2
            label = f"{i + 1}  {j}"
            fit(label, cw - 16, s * 1.05)
            g = rect(cx, cy, cw - 10, s * 1.8, core.BG, LINE, 1.2, rx=8) + t(cx + 10, cy + s * 1.25, label, s, INK, mono=True)
            body.append(core.clickable(g, {"joint": j}, f"Show joint {i + 1}, {j}"))
            body.append(core.layer("joint", j, rect(cx - 3, cy - 3, cw - 4, s * 1.8 + 6, "none", INK, 2.5, rx=10), j == "gripper"))
        y = ly + 3 * s * 2.2 + s * 1.0
        bottom = max(y, arm_bottom)
        for j in JOINTS:
            out = [t(lx, y, j, size.head, color, weight=650, mono=True)]
            m, yy = bullets(lx, y + s * 1.7, facts[j], lw, size)
            out.append(m)
            if j == "gripper":   # the jaw angles on one scale
                yy += s * 0.4
                x0, x1 = lx + 10, lx + lw - 20
                deg = lambda v: x0 + (x1 - x0) * v / 12
                out.append(line(x0, yy + s * 2.6, x1, yy + s * 2.6, LINE, 1.5))
                for v in (0, 4, 8, 12):
                    out.append(t(deg(v), yy + s * 3.9, f"{v}°", s, SUB, "middle"))
                out.append(rect(deg(0.4), yy + s * 0.2, deg(4.5) - deg(0.4), s * 0.9, core.MEANINGS["shared"][0], rx=2))
                out.append(t(deg(0.4), yy - s * 0.2, "empty", s, SUB))
                out.append(rect(deg(5.8), yy + s * 1.3, deg(10.2) - deg(5.8), s * 0.9, color, rx=2))
                out.append(line(deg(8), yy + s * 1.0, deg(8), yy + s * 2.5, INK, 2))
                out.append(t(deg(10.2) + 8 if wide else deg(5.8), yy + s * (2.0 if wide else -0.2), "a vial", s, SUB))
                yy += s * 4.6
            body.append(core.layer("joint", j, "".join(out), j == "gripper"))
            bottom = max(bottom, yy)
        desc = ("The follower arm drawn as a chain of its six joints, from the base: 1 shoulder_pan, 2 shoulder_lift, "
                "3 elbow_flex, 4 wrist_flex, 5 wrist_roll, 6 gripper. For the picked joint the figure gives what the records "
                "say about it. " + " ".join(f"{j}: " + " ".join(facts[j]) for j in JOINTS))
        return core.svg(sid, size, bottom + pad * 0.4, "The follower arm and its six joints", desc, body)

    rows_ = [Row("joint", "Joint", [Option(j, f"{i + 1} {j}") for i, j in enumerate(JOINTS)])]
    body = core.explorer_body(fid, rows_, [Panel("all", "The follower arm and its six joints", draw(WIDE), draw(PHONE))],
                              {"joint": "gripper"}, "all")
    caption = ("The follower arm of the SO-101 pair as a chain of its six joints, numbered from the base, in the order the "
               "recordings name them. A schematic: the joints' order is the record's, the shape and the lengths are not "
               "the arm's. Pick a joint above, or click or press Enter on it in the drawing or the list, to see what the "
               "records say about it; for the gripper, the jaw angles with and without a vial are drawn on one scale.")
    return Drawn(body, caption, "The follower arm and its six joints")


# ── 4. What went wrong with the rig, and when ──────────────────────────────────────────────
EVENTS = [  # key, lane, first day, last day, button, heading, facts, the record's words
    ("oct", "camera", "2026-10-14", "2026-10-28", "Oct: camera moved", "Between the recordings of 14 and 28 October",
     ["The across-the-table camera (left_top) sits slightly differently in the first 70 of the 220 than in the later 150.",
      "The operator said it “moved before the 2nd batch”."],
     [(RIG, "| Between the 14 October recording and the 28 October recording |")]),
    ("usb", "wiring", "2026-11-04", "2026-11-04", "4 Nov: USB hub", "4 November: the USB hub",
     ["The hub 9-2 carries the wrist camera, the right camera and both arms; its devices re-enumerated about 66 times.",
      "Rollouts 8 and 9 of that session are not valid data because of it.",
      "Fixed since, but the same symptoms came back on 6 December."],
     [(RIG, "Its devices re-enumerated about 66 times that day; rollouts 8 and 9 of that session")]),
    ("bump", "camera", "2026-11-04", "2026-11-04", "4 Nov: camera bumped", "4 November, 18:31 to 18:33: the camera bumped",
     ["left_top was bumped during the B 4000 tests: about 12 px down and 6 px left at 640 × 480.",
      "Every arm test since ran with it away from where 150 of the 220 training demonstrations were recorded.",
      "It is not exactly back (Sari Abdan, 5 December)."],
     [(RIG, "| 2026-11-04, between 18:31 and 18:33 | `left_top` was bumped during the B 4000 tests: about 12 px down and 6 px left")]),
    ("bus", "wiring", "2026-11-09", "2026-11-09", "9 Nov: motor bus", "9 November, 00:05:28: the motor bus",
     ["The follower stopped answering (Failed to sync read 'Present_Position'): the motor bus dropped out, once."],
     [(RIG, "| 2026-11-09, 00:05:28 | The follower stopped answering")]),
    ("dec", "wiring", "2026-12-06", "2026-12-06", "6 Dec: USB again", "6 December, 02:10 and 02:14: the USB again",
     ["During tries of Isaac Apple the follower stopped answering mid-rollout; both arms and two cameras reconnected at "
      "02:10:54.", "Four minutes later the wrist camera failed to read, and two cameras reconnected at 02:14:48."],
     [(RIG, "| 2026-12-06, 02:10 and 02:14 | During tries of Isaac Apple")]),
]
LANES = [("camera", "Camera position"), ("wiring", "USB and motor bus")]


@figure(4, "task-and-rig", "incidents", [RIG, DEMOS])
def incidents(data: core.Data) -> Drawn:
    for *_r, said in EVENTS:
        for path, words in said:
            says(data, path, words)
    says(data, RIG, "about 12 px down and 6 px left at 640×480")
    says(data, RIG, '"it wasnt 100 percent back in its place')
    says(data, RIG, "Resolved since: Sari Abdan fixed it and no longer remembers how (2026-12-05). The same symptoms came "
                    "back on 2026-12-06")
    says(data, DEMOS, "Recorded on 14 October 2026")
    says(data, DEMOS, "51 on 28 October and 99 on 3 November")
    recordings = [day("2026-10-14"), day("2026-10-28"), day("2026-11-03")]
    fid = "fig-incidents"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        x0 = pad + (220 if wide else 6)
        days = Days(day("2026-10-10"), day("2026-12-10"), x0, size.w - pad - 10)
        y = pad + s * 0.6
        lane_h = s * 3.0
        lane_y = {}
        names = [("record", "Demonstrations recorded")] + LANES
        for key, name in names:
            if wide:
                y += lane_h * 0.5
                body.append(t(pad, y + s * 0.35, name, s, SUB))
                lane_y[key] = y
                y += lane_h * 0.5
            else:
                y += s * 1.1
                body.append(t(pad, y, name, s, SUB))
                y += s * 1.3
                lane_y[key] = y
                y += s * 0.9
            body.append(line(x0, lane_y[key], days.x1, lane_y[key], LINE, 1, ' stroke-dasharray="2 4"'))
        for d in recordings:
            x = days.x(d)
            body.append(f'<g><title>Demonstrations recorded on {short_day(d)}</title>'
                        f'{rect(x - 4, lane_y["record"] - s * 0.6, 8, s * 1.2, SUB, rx=2)}</g>')
        y += s * 0.6
        ticks = [day("2026-10-15"), day("2026-11-01"), day("2026-11-15"), day("2026-12-01")]
        body.append(days.axis(y, size, ticks))
        y += s * 2.4
        rr = s * 0.55
        for key, lane, a, b, _btn, head, *_ in EVENTS:
            ly = lane_y[lane]
            xa, xb = days.x(day(a)), days.x(day(b))
            col = ALERT
            if xb > xa:
                mark = (rect(xa, ly - rr * 0.7, xb - xa, rr * 1.4, col, rx=4, extra=' fill-opacity="0.35"')
                        + rect(xa, ly - rr * 0.7, xb - xa, rr * 1.4, "none", col, 1.5, rx=4) +
                        f'<rect x="{xa - 4:.1f}" y="{ly - rr - 6:.1f}" width="{xb - xa + 8:.1f}" height="{2 * rr + 12:.1f}" fill="transparent"/>')
                cx = (xa + xb) / 2
            else:
                mark = (f'<circle cx="{xa:.1f}" cy="{ly:.1f}" r="{rr + 8:.1f}" fill="transparent"/>'
                        f'<circle cx="{xa:.1f}" cy="{ly:.1f}" r="{rr:.1f}" fill="{col}"/>')
                cx = xa
            body.append(core.clickable(f"<title>{esc(head)}</title>{mark}", {"event": key}, f"Show {head}"))
            body.append(core.layer("event", key, rect(min(xa, cx) - rr - 5, ly - rr - 5, (xb - xa) + 2 * rr + 10, 2 * rr + 10,
                                                      "none", INK, 2.5, rx=rr + 5), key == "bump"))
        body.append(line(pad, y - s * 0.5, size.w - pad, y - s * 0.5, LINE, 1))
        y += s * 0.8
        bottom = y
        for key, lane, a, b, _btn, head, facts, _said in EVENTS:
            out = [t(pad, y, head, size.head, INK, weight=650)] if text_width(head, size.head, weight=650) < size.w - 2 * pad else []
            yy = y
            if not out:
                m, yy = lines(pad, y, head, size.w - 2 * pad, size, INK, 650)
                out.append(m)
                yy -= s * 1.35
            m, yy = bullets(pad, yy + s * 1.7, facts, size.w - 2 * pad, size)
            out.append(m)
            body.append(core.layer("event", key, "".join(out), key == "bump"))
            bottom = max(bottom, yy)
        desc = ("A timeline from 10 October to 10 December 2026 with three lanes: the days demonstrations were recorded "
                "(14 and 28 October, 3 November), the camera position (left_top moved between 14 and 28 October; bumped on "
                "4 November) and the USB and motor bus (4 November, 9 November, 6 December). " +
                " ".join(f"{head}: " + " ".join(facts) for _k, _l, _a, _b, _bt, head, facts, _s in EVENTS))
        return core.svg(sid, size, bottom + pad * 0.3, "What went wrong with the rig, and when", desc, body)

    rows_ = [Row("event", "Event", [Option(k, btn) for k, _l, _a, _b, btn, *_ in EVENTS])]
    takeaways = [Takeaway("After every recording", "The camera was bumped on 4 November, the day after the last "
                          "demonstrations were recorded, so no demonstration has it in the new place.", {"event": "bump"}, [])]
    body = core.explorer_body(fid, rows_, [Panel("all", "What went wrong with the rig, and when", draw(WIDE), draw(PHONE))],
                              {"event": "bump"}, "all", takeaways=takeaways)
    caption = ("The rig's incidents that the records date, from 10 October to 10 December 2026, in two lanes, the camera "
               "position and the USB and motor bus, under the three days the demonstrations were recorded (grey). Red marks "
               "a problem; the October bar spans the weeks in which the camera moved, as the record cannot date it closer. "
               "Pick an event above, or click or press Enter on its mark, to read what happened and what it cost.")
    return Drawn(body, caption, "What went wrong with the rig, and when")


# ── 7. Which model sees which camera ───────────────────────────────────────────────────────
STREAMS = [  # key, page name, column heading lines
    ("top_down", "Overhead"), ("left_top", "Across the table"), ("left_bottom", "Near table level"),
    ("right", "From the side"), ("wrist", "On the gripper"), ("rs_depth", "depth, no page name"), ("left", "earlier layout"),
]


@figure(7, "task-and-rig", "camera-matrix", ["registry.json", RIG])
def camera_matrix(data: core.Data) -> Drawn:
    reg = data.json("registry.json")
    five = [c["key"] if isinstance(c, dict) else c for c in reg["cameras"]]
    assert five == [k for k, _n in STREAMS[:5]], "the cameras changed"
    models = reg["models"]
    order = [m for fam in ("pi05", "isaac", "flux") for m in models if family_key(m["family"]) == fam]
    sees = {}
    for m in order:
        if m["cams"]:
            sees[m["name"]] = set(m["cams"])
        else:
            assert m["cams_note"] == "left (re-aimed high) and wrist, from the earlier camera layout", m["name"]
            sees[m["name"]] = {"left", "wrist"}
    all5 = [m["name"] for m in order if sees[m["name"]] == set(five) and family_key(m["family"]) == "pi05"]
    says(data, RIG, f"| All five colour cameras: `top_down`, `left_top`, `left_bottom`, `right`, `wrist` | {', '.join(all5)} | π0.5 |")
    says(data, RIG, "| All five colour cameras | Isaac Apple | Isaac 0.5 |")
    says(data, RIG, "| `top_down` and `wrist` | Isaac 0.5 Expert | Isaac 0.5 |")
    says(data, RIG, "| `top_down` and `wrist` | Crispy Falafel | FLUX 3 Action |")
    says(data, RIG, "| `left` (re-aimed high) and `wrist`, \"from the earlier camera layout\" | Sweet Corn | FLUX 3 Action |")
    assert sees["Isaac Apple"] == set(five) and sees["Isaac 0.5 Expert"] == sees["Crispy Falafel"] == {"top_down", "wrist"}
    table = record_table(data, RIG, "The five cameras")
    where = {row[0].strip("`"): plain(row[2]) for row in table[1:]}
    assert set(where) == {k for k, _n in STREAMS[:6]}, "the camera table of the record names other streams"
    says(data, RIG, "MJPG for `top_down` and `wrist`, YUYV for `left_top`, `left_bottom` and `right`")
    says(data, RIG, "The early-October `left` camera is today's `left_top`.")
    fmt = {"top_down": "MJPG", "wrist": "MJPG", "left_top": "YUYV", "left_bottom": "YUYV", "right": "YUYV"}
    where["left"] = ("The camera of the early-October layout, re-aimed high: today's left_top. Only Sweet Corn trained on it.")
    fid = "fig-camera-matrix"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        # Wide: the matrix on the left, headed by the stream keys, and the picked camera's card beside it.
        name_w = max(text_width(m["name"], s) for m in order) + 24 if wide else 172
        x0 = pad + name_w
        cw = 70 if wide else (size.w - pad - x0) / len(STREAMS)
        right = x0 + cw * len(STREAMS) if wide else size.w - pad
        card_x = right + 36
        y = pad
        head_h = s * 2.6 if wide else s * 6.9
        cols = {}
        for i, (key, name) in enumerate(STREAMS):
            cx = x0 + cw * (i + 0.5)
            cols[key] = cx
            lab = [key] if key != "left" else ["left"]
            if wide:  # the key in one or two lines, broken after its underscore
                parts = [key[:key.index("_") + 1], key[key.index("_") + 1:]] if "_" in key else [key]
                g = "".join(t(cx, y + s * (1.0 + 1.05 * k), p, s * 0.9, SUB if key in ("rs_depth", "left") else INK, "middle",
                              mono=True) for k, p in enumerate(parts))
            else:
                g = (f'<text transform="translate({cx + s * 0.35:.1f} {y + head_h - s * 0.4:.1f}) rotate(-90)" font-size="{s:g}" '
                     f'fill="{INK if key not in ("rs_depth", "left") else SUB}" font-family="{core.MONO}">{esc(key)}</text>')
            hit = rect(cx - cw / 2 + 2, y, cw - 4, head_h, "transparent")
            body.append(core.clickable(f"<title>{esc(key)}: {esc(name)}</title>{hit}{g}", {"cam": key}, f"Show the camera {key}"))
        y += head_h + s * 0.3
        top = y
        rh = s * 1.75
        fam_prev = None
        for m in order:
            fam = family_key(m["family"])
            if fam != fam_prev and fam_prev is not None:
                y += s * 0.5
            fam_prev = fam
            col = family_color(fam)
            body.append(line(pad, y, right, y, LINE, 1))
            body.append(t(pad, y + rh * 0.68, m["name"], s, col))
            for key, _n in STREAMS:
                if key in sees[m["name"]]:
                    body.append(f'<g><title>{esc(m["name"])} sees {esc(key)}</title><circle cx="{cols[key]:.1f}" '
                                f'cy="{y + rh / 2:.1f}" r="{s * 0.42:.1f}" fill="{col}"/></g>')
            y += rh
        body.append(line(pad, y, right, y, LINE, 1))
        xsep = x0 + cw * 5
        body.append(line(xsep, top - head_h, xsep, y, SUB, 2, ' stroke-dasharray="5 4"'))
        for key, _n in STREAMS:
            cx = cols[key]
            body.append(core.layer("cam", key, rect(cx - cw / 2 + 2, top - head_h - 4, cw - 4, y - top + head_h + 8, "none", INK,
                                                     2.5, rx=8), key == "left_top"))
        y += s * 1.0
        if not wide:
            m_, y = lines(pad, y + s * 0.4, "Right of the dashed line: depth, and the earlier layout's camera.",
                          size.w - 2 * pad, size, SUB)
            body.append(m_)
        y += s * 1.0
        bottom = y
        if wide:
            bottom, y = y - s * 1.6, pad + s
        for key, name in STREAMS:
            who = [m["name"] for m in order if key in sees[m["name"]]]
            head = f"{key} · {name}" if key not in ("rs_depth", "left") else f"{key} · {name}"
            out = [t(card_x if wide else pad, y, head, size.head, ACCENT, weight=650)]
            items = [where[key]]
            if key in fmt:
                items.append(f"Recorded at 640 × 480 and 30 frames a second, as {fmt[key]}.")
            items.append(f"Seen by {len(who)} of the {len(order)} models: {', '.join(who)}." if who else
                         "Seen by no model.")
            m_, yy = (bullets(card_x, y + s * 1.7, items, size.w - pad - card_x, size) if wide else
                      bullets(pad, y + s * 1.7, items, size.w - 2 * pad, size))
            out.append(m_)
            body.append(core.layer("cam", key, "".join(out), key == "left_top"))
            bottom = max(bottom, yy)
        desc = ("A matrix of the camera streams against the thirteen models. " +
                "; ".join(f"{m['name']} sees {', '.join(k for k, _n in STREAMS if k in sees[m['name']])}" for m in order) +
                ". No model sees rs_depth. For the picked camera the figure gives where it sits and what it sees, its "
                "format and the models that use it.")
        return core.svg(sid, size, bottom + pad * 0.3, "Which model sees which camera", desc, body)

    rows_ = [Row("cam", "Camera", [Option(k, n if k not in ("rs_depth", "left") else k) for k, n in STREAMS])]
    takeaways = []
    lt = [m["name"] for m in order if "left_top" in sees[m["name"]]]
    if premise(len(lt) == 10 and "Isaac Apple" in lt, "left_top feeds every π0.5 model and Isaac Apple"):
        takeaways.append(Takeaway("Who the bump reaches", f"The bumped across-the-table camera feeds {len(lt)} models: every "
                                  "π0.5 model and Isaac Apple.", {"cam": "left_top"}, []))
    if premise(not any("rs_depth" in v for v in sees.values()), "no model sees the depth stream"):
        takeaways.append(Takeaway("Depth is in no model", "The RealSense depth stream was recorded in one sitting and no "
                                  "model trains on it.", {"cam": "rs_depth"}, []))
    body = core.explorer_body(fid, rows_, [Panel("all", "Which model sees which camera", draw(WIDE), draw(PHONE))],
                              {"cam": "left_top"}, "all", takeaways=takeaways)
    caption = ("Which camera streams each trained model takes as input, from <code>cams</code> in "
               "<code>src/data/registry.json</code>, one row per model, coloured by family: blue π0.5, violet Isaac 0.5, "
               "orange FLUX 3 Action. The five colour cameras are left of the dashed line; right of it, the depth stream and "
               "the earlier layout's <code>left</code>, which only Sweet Corn saw. Pick a camera, or click or press Enter on "
               "its heading, to see where it sits, what it sees, its format and the models that use it.")
    return Drawn(body, caption, "Which model sees which camera")


# ── 8. Where the across-the-table camera moved ─────────────────────────────────────────────
SHIFTS = [  # key, label, short label, x, y (px at 640×480, + right / lower), group, the Lab note's row
    ("oct28", "28 Oct recording", "28 Oct", 0.4, -0.6, "rec", "| batch 1, 28 Oct | +0.4, −0.6 | ≤ 1 px |"),
    ("old70", "old 70, whole frame", "old 70", -11, -2, "rec",
     "| old ws100, mid-Oct | different again (whole frame: −11, −2; the table area doesn't match the 3 Nov layout) | ≤ 1 px |"),
    ("before", "4 Nov until 18:31", "4 Nov, before", 0.15, -0.05, "arm",
     "| 4 Nov rollouts until 18:31 (5 sessions) | 0.0 to +0.3, −0.2 to +0.1 | |"),
    ("after", "4 Nov from 18:33", "4 Nov, after", -5.3, 12.4, "arm", "| **4 Nov from 18:33** (B 4000, q37, q37g) | **−5.3, +12.4** | |"),
    ("nov89", "8–9 Nov", "8–9 Nov", -5.7, 12.2, "arm", "| 8–9 Nov (B 16000, A 16000) | **−5.7, +12.2** | ≤ 1 px |"),
]


@figure(8, "task-and-rig", "left-top-shift", [NOTE_9NOV, RIG])
def left_top_shift(data: core.Data) -> Drawn:
    for *_r, row in SHIFTS:
        says(data, NOTE_9NOV, row)
    says(data, NOTE_9NOV, "Phase correlation of the first frames' edges, table area only, against batch 2 (3 Nov), at 640×480. "
                          "+ = picture lower / further right")
    says(data, RIG, "about 12 px down and 6 px left at 640×480")
    fid = "fig-left-top-shift"
    color = ACCENT

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        xs, ys = (-13, 6), (-5, 15)
        if wide:
            ox, oy, k = pad + 90, pad + s * 2.2, 22
        else:
            ox, oy, k = pad + 58, pad + s * 2.2, 17.5
        X = lambda v: ox + (v - xs[0]) * k
        Y = lambda v: oy + (v - ys[0]) * k
        body.append(rect(X(xs[0]), Y(ys[0]), (xs[1] - xs[0]) * k, (ys[1] - ys[0]) * k, core.BG, LINE, 1.2, rx=6))
        for v in range(-12, 8, 4):
            body.append(line(X(v), Y(ys[0]), X(v), Y(ys[1]), LINE, 1, ' stroke-dasharray="2 4"'))
            body.append(t(X(v), Y(ys[1]) + s * 1.3, f"{v:+d}".replace("-", "−").replace("+0", "0"), s, SUB, "middle", mono=True))
        for v in range(-4, 16, 4):
            body.append(line(X(xs[0]), Y(v), X(xs[1]), Y(v), LINE, 1, ' stroke-dasharray="2 4"'))
            body.append(t(X(xs[0]) - 8, Y(v) + s * 0.35, f"{v:+d}".replace("-", "−").replace("+0", "0"), s, SUB, "end", mono=True))
        body.append(t(X(xs[0]), pad + s * 0.9, "px at 640 × 480, against 3 November", s, SUB))
        body.append(t((X(xs[0]) + X(xs[1])) / 2, Y(ys[1]) + s * 2.6, "← left · right →", s, SUB, "middle"))
        lab_x = X(xs[0]) - (s * 3.0)
        body.append(f'<text transform="translate({lab_x:.1f} {(Y(ys[0]) + Y(ys[1])) / 2:.1f}) rotate(-90)" font-size="{s:g}" '
                    f'fill="{SUB}" text-anchor="middle">← up · down →</text>')
        # 3 November itself, the reference.
        cx, cy = X(0), Y(0)
        body.append(f'<path d="M{cx - 10:.1f} {cy:.1f}H{cx + 10:.1f}M{cx:.1f} {cy - 10:.1f}V{cy + 10:.1f}" stroke="{INK}" stroke-width="2.5"/>')
        body.append(t(cx - 14, cy - 10, "3 Nov", s, INK, "end"))
        groups = {"rec": [], "arm": []}
        for key, label, short, x, y, grp, _row in SHIFTS:
            px, py = X(x), Y(y)
            if key == "before":
                mark = rect(X(0.0), Y(-0.2), (0.3) * k + 2, 0.3 * k + 2, "none", color, 2, rx=2)
            elif grp == "rec":
                mark = f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{s * 0.45:.1f}" fill="{color}"/>'
            else:
                mark = f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{s * 0.45:.1f}" fill="{core.BG}" stroke="{color}" stroke-width="2.5"/>'
            off = {"oct28": (14, -10, "start"), "old70": (0, -s * 1.0, "middle"), "before": (-6, s * 1.6, "end"),
                   "after": (16, s * 0.4, "start"), "nov89": (-16, s * 0.4, "end")}[key]
            if wide and key == "old70":  # to the right of its dot, clear of the axis's numbers
                off = (-12, -s * 1.0, "start")
            txt = t(px + off[0], py + off[1], short if not wide else label, s, INK, off[2])
            tip = f"{label}: {x:+g}, {y:+g} px".replace("-", "−")
            groups[grp].append(f"<g><title>{esc(tip)}</title>{mark}{txt}</g>")
        body.append(core.layer("show", "rec", "".join(groups["rec"]), True))
        body.append(core.layer("show", "arm", "".join(groups["arm"]), True))
        y = Y(ys[1]) + s * 3.6
        if wide:
            lx, ly, lw = X(xs[1]) + 60, pad + s * 2.2, size.w - pad - X(xs[1]) - 60
        else:
            lx, ly, lw = pad, y, size.w - 2 * pad
        notes = ["Filled: demonstration recordings, against the last one, 3 November. The old 70 are measured over the "
                 "whole frame, as their table area does not match.",
                 "Rings: arm tests. From 18:33 on 4 November the picture sits about 12 px lower and 6 px further left, and "
                 "stays there on 8 and 9 November.",
                 "The other three scene cameras stay within 1 px throughout."]
        m_, yy = bullets(lx, ly + s * 0.4, notes, lw, size, INK)
        body.append(m_)
        bottom = max(y, yy)
        desc = ("The shift of the across-the-table camera's picture against the recording of 3 November, in pixels at "
                "640 by 480, plus meaning lower or further right: " +
                "; ".join(f"{label} {x:+g}, {y:+g}" for _k, label, _s, x, y, _g, _r in SHIFTS) + ".")
        return core.svg(sid, size, bottom + pad * 0.4, "Where the across-the-table camera's picture moved", desc, body)

    rows_ = [Row("show", "Show", [Option("rec", "Demonstration recordings", default=True, color=color),
                                   Option("arm", "Arm tests", default=True)], multi=True)]
    body = core.explorer_body(fid, rows_, [Panel("all", "Where the across-the-table camera's picture moved", draw(WIDE),
                                                 draw(PHONE))], {"show": "rec arm"}, "all")
    caption = ("How far the across-the-table camera's picture (<code>left_top</code>) sat from where it was on 3 November, "
               "the last day of recording, in pixels at 640 × 480: right and down are positive, as in the 9 November Lab "
               "note's table, which measured the first frames by phase correlation over the table area. Filled dots mark the "
               "demonstration recordings, rings the arm tests; the small square near the cross is the span of the five "
               "sessions of 4 November before 18:31. Turn either group off above.")
    return Drawn(body, caption, "Where the across-the-table camera's picture moved")


# ── 10. The command for any move ───────────────────────────────────────────────────────────
def canonical(source: str, dest: str) -> str:
    """`canonical()` of lab/recording/relabel_prompts.py: the one sentence per move of the training copies."""
    head = f"Move the vial from position {source[1]} of the {RACK[source[0]].split()[0]} rack"
    return f"{head} to the bin." if dest == "bin" else f"{head} to slot {dest[1]} of the {RACK[dest[0]].split()[0]} rack."


@figure(9, "task-and-rig", "command-builder", ["october.json", "ws220.json", TEMPLATE, RIG, DEMOS])
def command_builder(data: core.Data) -> Drawn:
    code = data.text(TEMPLATE)
    assert ('head = f"Move the vial from position {source[1]} of the {source[0]} rack"' in code and
            'return f"{head} to the bin." if dest[0] == "bin" else f"{head} to slot {dest[1]} of the {dest[0]} rack."' in code), \
        "canonical() in relabel_prompts.py changed"
    o = data.json("october.json")["coverage"]
    w = data.json("ws220.json")
    hs, hd = held_lists(data)
    ex = o["wordings"]["example"]
    assert o["wordings"]["example_move"] == "R3->L6" and canonical("R3", "L6") == ex[0]
    says(data, RIG, "Move the vial from position 3 of the right rack to slot 6 of the left rack.")
    says(data, RIG, "usually types `/go <source> <destination>` to start a rollout")
    says(data, DEMOS, "The published `vial-sort-slots-220` words every command as one sentence per move")
    gaps = sorted(m for m in (f"{a}->{b}" for a in SLOTS if a not in hs for b in SLOTS + ["bin"] if b not in hd and b != a)
                  if m not in w["demos"])
    assert gaps == ["L1->L6", "L4->L3"], f"the gaps of the 220 changed: {gaps}"
    assert set(o["demos"]) <= set(w["demos"]), "a move of the 100 is missing from the 220"
    says(data, DEMOS, "No demonstration goes from L1 to L6, and none from L4 to L3")
    fid = "fig-command-builder"
    color = ACCENT
    dests = SLOTS + ["bin"]

    def verdict(a: str, b: str) -> list[str]:
        if a == b:
            return ["Not a move: the source and the destination are the same slot."]
        move = f"{a}->{b}"
        out = []
        if a in hs:
            out.append(f"{a} is held out as a source: no demonstration starts there.")
        if b in hd:
            out.append(f"{b} is held out as a destination: no demonstration ends there.")
        if out:
            return out + ["An untrained move: what a model does with it tests whether it reaches slots no "
                          "demonstration used."]
        n100, n220 = o["demos"].get(move, 0), w["demos"].get(move, 0)
        same = b != "bin" and a[0] == b[0]
        if n220 == 0:
            return [f"No demonstration in either set: one of the 220's two gaps, not left out on purpose."]
        first = (f"The 100: {n100} demonstration{'s' if n100 != 1 else ''}." if n100 else
                 "The 100: none; they have no move inside one rack." if same else "The 100: none.")
        return [first, f"The 220: {n220} demonstration{'s' if n220 != 1 else ''}, all with this one sentence."]

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        centres, boxes, y_table = table_layout(size, pad + s * (0.6 if wide else 0.0), 40, 34)
        body.extend(draw_table_frame(size, boxes))
        for p in SLOTS:
            cx, cy, r = centres[p]
            body.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{core.PANEL}" stroke="{LINE}" stroke-width="1.5"/>')
        bx, by, bw, bh = boxes["bin"]
        body.append(t(bx + bw / 2, by + bh / 2 + s * 0.35, "bin", s, SUB, "middle"))
        for p in SLOTS:
            cx, cy, r = centres[p]
            body.append(core.layer("from", p, f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{color}" fill-opacity="0.35" '
                                   f'stroke="{color}" stroke-width="4"/>', p == "R3"))
        for p in SLOTS:
            cx, cy, r = centres[p]
            body.append(t(cx, cy + s * 0.36, p, s, INK, "middle", 600, mono=True))
        for p in dests:
            if p == "bin":
                g = rect(bx - 5, by - 5, bw + 10, bh + 10, "none", INK, 3, rx=13, extra=' stroke-dasharray="7 4"')
            else:
                cx, cy, r = centres[p]
                g = ring(cx, cy, r + 6, INK, dashed=True)
            body.append(core.layer("to", p, g, p == "L6"))
        y = y_table + s * 0.4
        body.append(t(pad, y, "teal: from · dashed ring: to", s, SUB))
        # Wide: the sentence and the forms on the left, the demonstrations of the move beside them.
        left_w = 620 if wide else size.w - 2 * pad
        card_x, card_y = pad + left_w + 36, y
        y += s * 2.2
        # The sentence: its first line follows the source, its second the destination.
        body.append(t(pad, y, "In the one-sentence form of the training copies", s, SUB))
        y += s * 1.6
        hs_ = size.head if wide else s
        if not wide:
            body.append(t(pad, y, "“Move the vial from", hs_, INK, weight=500))
            y += hs_ * 1.35
        for p in SLOTS:
            head = f"position {p[1]} of the {RACK[p[0]].split()[0]} rack"
            head = f"“Move the vial from {head}" if wide else head
            body.append(core.layer("from", p, t(pad if wide else pad + hs_ * 0.45, y, head, hs_, INK, weight=500), p == "R3"))
            fit(head, left_w, hs_)
        y += hs_ * 1.35
        for p in dests:
            tail = "to the bin." if p == "bin" else f"to slot {p[1]} of the {RACK[p[0]].split()[0]} rack."
            body.append(core.layer("to", p, t(pad + (hs_ * 0.45), y, f"{tail}”", hs_, INK, weight=500), p == "L6"))
        y += hs_ * 2.0
        # The move as typed and as written.
        forms = [("Typed at the robot", lambda a: f"/go {a}", lambda b: f" {b}"),
                 ("In the data", lambda a: a, lambda b: f"->{b}"), ("On the pages", lambda a: a, lambda b: f" → {b}")]
        cw = (size.w - 2 * pad) / 3 if wide else size.w - 2 * pad
        for i, (label, fa, fb) in enumerate(forms):
            fx = pad + (210 if wide else 0)     # wide: one form a line, its name before it
            fy = y + i * s * 1.7 - s * 1.4 if wide else y + i * s * 2.9
            body.append(t(pad, fy + s * 1.4, label, s, SUB) if wide else t(fx, fy, label, s, SUB))
            for p in SLOTS:
                body.append(core.layer("from", p, t(fx, fy + s * 1.4, fa(p), s * 1.1, ACCENT, weight=600, mono=True), p == "R3"))
            off = text_width(fa("R3"), s * 1.1, mono=True)
            for p in dests:
                body.append(core.layer("to", p, t(fx + off, fy + s * 1.4, fb(p), s * 1.1, ACCENT, weight=600, mono=True),
                                       p == "L6"))
        if wide:
            y += s * 1.7 * 2 + s * 0.9
            body.append(line(card_x - 18, card_y - s, card_x - 18, y - s * 0.6, LINE, 1))
            bottom, y = y - s * 0.6, card_y
            body.append(t(card_x, y, "Demonstrations of this move", s, SUB))
            y += s * 1.6
        else:
            y += 3 * s * 2.9 + s * 0.5
            body.append(line(pad, y - s * 0.8, size.w - pad, y - s * 0.8, LINE, 1))
            body.append(t(pad, y + s * 0.4, "Demonstrations of this move", s, SUB))
            y += s * 1.9
            bottom = y
        bx_, bw_ = (card_x, size.w - pad - card_x) if wide else (pad, size.w - 2 * pad)
        for a in SLOTS:
            inner = []
            for b in dests:
                items = verdict(a, b)
                m_, yy = bullets(bx_, y, items, bw_, size)
                if f"{a}->{b}" == o["wordings"]["example_move"]:
                    yy += s * 0.4
                    m2, yy = lines(bx_, yy, f"The 100 worded it {len(ex)} ways, one per demonstration:", bw_, size, SUB)
                    m_ += m2
                    m3, yy = bullets(bx_, yy + s * 0.1, [f"“{e}”" for e in ex], bw_, size)
                    m_ += m3
                inner.append(core.layer("to", b, m_, b == "L6"))
                bottom = max(bottom, yy)
            body.append(core.layer("from", a, "".join(inner), a == "R3"))
        desc = ("Pick a source and a destination: the figure marks them on the table, writes the one sentence per move of "
                "the training copies, the /go command, the move as the data and the pages write it, and how many "
                "demonstrations of it the 100 and the 220 hold. For R3 to L6: " + canonical("R3", "L6") + " The 100: "
                f"{o['demos']['R3->L6']}; the 220: {w['demos']['R3->L6']}.")
        return core.svg(sid, size, bottom + pad * 0.3, "The command for any move", desc, body)

    rows_ = [Row("from", "From", [Option(p, p) for p in SLOTS]), Row("to", "To", [Option(p, p) for p in dests])]
    takeaways = [Takeaway("The example move", f"R3 → L6: {o['demos']['R3->L6']} in the 100, all worded differently; "
                          f"{w['demos']['R3->L6']} in the 220.",
                          {"from": "R3", "to": "L6"}, []),
                 Takeaway("A gap of the 220", "L1 → L6 joins trained slots, yet was never demonstrated.",
                          {"from": "L1", "to": "L6"}, []),
                 Takeaway("An untrained move", "R5 → L1 starts at slot 5, where no demonstration starts.",
                          {"from": "R5", "to": "L1"}, [])]
    body = core.explorer_body(fid, rows_, [Panel("all", "The command for any move", draw(WIDE), draw(PHONE))],
                              {"from": "R3", "to": "L6"}, "all", takeaways=takeaways)
    caption = ("Any move as a command. Pick where the vial starts (<i>From</i>) and where it goes (<i>To</i>): the figure "
               "marks both on the table and writes the move in the one-sentence form <code>canonical()</code> in "
               "<code>lab/recording/relabel_prompts.py</code> builds, which the training copies and the published 220 use; "
               "the <code>/go</code> command typed at the robot; the move as the data and the pages write it; and how many "
               "demonstrations of it the 100 and the 220 hold (<code>demos</code>). Only for <code>R3 → L6</code> does the "
               "data keep the 100's own wordings.")
    return Drawn(body, caption, "The command for any move")


# ── 11. The three rigs ─────────────────────────────────────────────────────────────────────
RIGS = [("aug", "August 2026"), ("oct", "Early October 2026"), ("now", "Current (from mid-October 2026)")]
RIG_LABEL = {"aug": "August", "oct": "Early October", "now": "Current"}


def run_in(x: float, y: float, label: str, text: str, width: float, size: Size, step: float = 1.3) -> tuple[str, float]:
    """A grey label run in before its text, both wrapped to `width` from y (the first baseline); returns the marks and
    the next baseline."""
    s = size.label
    lead = text_width(label + "  ", s)
    words, rows_, cur, room = text.split(" "), [], "", width - lead - s * 0.9
    for wd in words:
        nxt = f"{cur} {wd}" if cur else wd
        if cur and text_width(nxt, s) > room:
            rows_.append(cur)
            cur, room = wd, width - s * 0.9
        else:
            cur = nxt
    rows_.append(cur)
    out = [t(x, y, label, s, SUB)]
    for i, part in enumerate(rows_):
        out.append(t(x + (lead if i == 0 else 0), y, part, s, INK))
        y += s * step
    return "".join(out), y


@figure(10, "task-and-rig", "earlier-rigs", ["datasets.json", RIG])
def earlier_rigs(data: core.Data) -> Drawn:
    table = record_table(data, RIG, "Earlier rigs")
    head = table[0]
    assert [h for h in head[1:]] == [n for _k, n in RIGS], f"the record's rig columns changed: {head}"
    facts = [(row[0], [plain(c) for c in row[1:]]) for row in table[1:]]
    says(data, RIG, "| Evaluation recordings | Side, top and wrist cameras at about 3.5 frames a second")
    sets = [d for d in data.json("datasets.json")["datasets"] if d["kind"] == "training"]
    old = [d for d in sets if d["cameras"][0].startswith("cam_")]
    new = [d for d in sets if d["cameras"][0] == "top_down"]
    assert len(old) + len(new) == len(sets) == 10
    says(data, DEMOS, "they were recorded on the earlier rig described in the [task and rig record]")
    says(data, RIG, "Rollout recordings of 2026-10-07 store `left` and `wrist`")
    says(data, DEMOS, "A further set, `vial-flux25` (25 demonstrations of one task")
    fid = "fig-earlier-rigs"
    color = ACCENT

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        # Wide: the timeline and the table of facts on the left, the picked rig's facts beside them on the right.
        right = pad + 520 if wide else size.w - pad
        card_x = right + 40
        days = Days(day("2026-06-01"), day("2026-12-15"), pad + (10 if wide else 6), right - 10)
        y = pad + s * 0.9
        m_, y = lines(pad, y, "Demonstration sets on Hugging Face, by upload day", right - pad, size, SUB)
        body.append(m_)
        y += s * 0.25
        lane = {"aug": y + s * 0.6, "now": y + s * 0.6}
        spans = {"aug": (min(day(d["updated"]) for d in old), max(day(d["updated"]) for d in old)),
                 "oct": (day("2026-10-07"), day("2026-10-07")),
                 "now": (min(day(d["updated"]) for d in new), day("2026-12-07"))}
        band_y, band_h = y - s * 0.4, s * 2.0
        for key, (a, b) in spans.items():
            xa, xb = days.x(a) - 8, days.x(b) + 8
            g = rect(xa, band_y, xb - xa, band_h, color, rx=6, extra=' fill-opacity="0.10"')
            g += rect(xa, band_y, xb - xa, band_h, "none", LINE, 1.2, rx=6)
            body.append(core.clickable(f"<title>{esc(RIG_LABEL[key])}</title>{g}", {"rig": key}, f"Show the {RIG_LABEL[key]} rig"))
            body.append(core.layer("rig", key, rect(xa - 4, band_y - 4, xb - xa + 8, band_h + 8, "none", INK, 2.5, rx=9),
                                   key == "aug"))
        for d in sets:
            x = days.x(day(d["updated"]))
            body.append(f'<g><title>{esc(d["name"])}, uploaded {d["updated"]}, {d["episodes"]} episodes</title>'
                        f'<circle cx="{x:.1f}" cy="{band_y + band_h / 2:.1f}" r="{s * 0.36:.1f}" fill="{color}"/></g>')
        x = days.x(day("2026-10-07"))
        body.append(f'<g><title>rollout recordings of 7 October, cameras left and wrist</title>'
                    f'<rect x="{x - s * 0.3:.1f}" y="{band_y + band_h / 2 - s * 0.3:.1f}" width="{s * 0.6:.1f}" '
                    f'height="{s * 0.6:.1f}" fill="none" stroke="{color}" stroke-width="2"/></g>')
        y = band_y + band_h + s * 0.4
        body.append(days.axis(y, size, [day("2026-06-15"), day("2026-08-15"), day("2026-10-15"), day("2026-12-01")]))
        y += s * 2.4
        m_, y = lines(pad, y, "dot: a demonstration set · square: the 7 October rollouts", right - pad, size, SUB)
        body.append(m_)
        y += s * 0.25
        # Which facts the record states for each rig.
        lab_w = 215 if wide else 150
        cw = (right - pad - lab_w) / 3
        for i, (key, _n) in enumerate(RIGS):
            cx = pad + lab_w + cw * (i + 0.5)
            g = "".join(t(cx, y + s * (0.4 + 1.1 * k), p, s, INK, "middle", 600) for k, p in
                        enumerate(RIG_LABEL[key].split(" ")))
            body.append(core.clickable(f"<title>{esc(RIG_LABEL[key])}</title>"
                                       f"{rect(cx - cw / 2 + 4, y - s * 0.9, cw - 8, s * 3.0, 'transparent')}{g}",
                                       {"rig": key}, f"Show the {RIG_LABEL[key]} rig"))
        y += s * 2.5
        top = y
        for name, cells in facts:
            body.append(line(pad, y, right, y, LINE, 1))
            body.append(t(pad, y + s * 1.2, name, s, SUB))
            for i, c in enumerate(cells):
                cx = pad + lab_w + cw * (i + 0.5)
                known = c.lower() != "not stated"
                mark = (f'<circle cx="{cx:.1f}" cy="{y + s * 0.85:.1f}" r="{s * 0.42:.1f}" fill="{color}"/>' if known else
                        f'<circle cx="{cx:.1f}" cy="{y + s * 0.85:.1f}" r="{s * 0.42:.1f}" fill="none" stroke="{DIM}" '
                        f'stroke-width="1.5" stroke-dasharray="3 3"/>')
                body.append(f"<g><title>{esc(RIG_LABEL[RIGS[i][0]])}, {esc(name)}: {esc(c)}</title>{mark}</g>")
            y += s * 1.7
        body.append(line(pad, y, right, y, LINE, 1))
        for i, (key, _n) in enumerate(RIGS):
            cx = pad + lab_w + cw * (i + 0.5)
            body.append(core.layer("rig", key, rect(cx - cw / 2 + 4, top - s * 3.4, cw - 8,
                                                     y - top + s * 3.6, "none", INK, 2.5, rx=8), key == "aug"))
        y += s * 1.3
        if wide:
            m_, y = lines(pad, y, "filled: stated in the record · dashed: not stated", right - pad, size, SUB)
            body.append(m_)
            bottom = y - s * 0.3
            y = pad + s * 0.9
        else:
            body.append(t(pad, y, "filled: stated in the record · dashed: not stated", s, SUB))
            y += s * 2.4
            bottom = y
        for i, (key, name) in enumerate(RIGS):
            out = [t(card_x if wide else pad, y, name, size.head, ACCENT, weight=650)]
            yy = y + s * (1.6 if wide else 1.8)
            for fname, cells in facts:
                c = cells[i]
                if c.lower() == "not stated":
                    continue
                if wide:
                    m_, yy = run_in(card_x, yy, fname, c, size.w - pad - card_x, size)
                else:
                    out.append(t(pad, yy, fname, s, SUB))
                    m_, yy = lines(pad, yy + s * 1.3, c, size.w - 2 * pad, size)
                out.append(m_)
                yy += s * 0.35
            missing = [f for f, cells in facts if cells[i].lower() == "not stated"]
            if missing:
                x_ = card_x if wide else pad
                m_, yy = lines(x_, yy + s * 0.2, "Not stated: " + ", ".join(m.lower() for m in missing) + ".",
                               size.w - pad - x_, size, SUB)
                out.append(m_)
            body.append(core.layer("rig", key, "".join(out), key == "aug"))
            bottom = max(bottom, yy)
        desc = ("Three rigs. A timeline of the demonstration sets on Hugging Face: " +
                ", ".join(f"{d['name']} {d['updated']}" for d in sets) +
                "; the early-October layout is known from rollout recordings of 7 October. Under it, which facts the "
                "record states for each rig" + ("; beside them, the facts of the picked rig. " if wide else ". ") +
                " ".join(f"{n}, {f}: {c[i]}." for i, (_k, n) in enumerate(RIGS) for f, c in facts))
        return core.svg(sid, size, bottom + pad * 0.3, "The three rigs", desc, body)

    rows_ = [Row("rig", "Rig", [Option(k, RIG_LABEL[k]) for k, _n in RIGS])]
    body = core.explorer_body(fid, rows_, [Panel("all", "The three rigs", draw(WIDE), draw(PHONE))], {"rig": "aug"}, "all")
    caption = ("The three rigs. On top, the demonstration sets on Hugging Face by upload day (<code>training</code> "
               "entries of <code>src/data/datasets.json</code>): the six of the earlier rig, which carry the cameras "
               "<code>cam_top</code>, <code>cam_wrist</code> and <code>cam_side</code>, and the four of the current one; "
               "the early-October layout has none there: its one set, <code>vial-flux25</code>, is known only as Sweet "
               "Corn's training data, and its rollout recordings of 7 October are marked. Under it, which of the record's "
               "facts are stated for each rig. Pick a rig, or click or press Enter on its band or its column, to read them.")
    return Drawn(body, caption, "The three rigs")


WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten"}


@claim(PAGE, "{} published demonstration sets of the earlier rig and {} of the current one", ["datasets.json"])
def _sets_per_rig(data):
    sets = [d for d in data.json("datasets.json")["datasets"] if d["kind"] == "training"]
    old = sum(1 for d in sets if d["cameras"][0].startswith("cam_"))
    return WORDS[old], WORDS[len(sets) - old]
