"""Figures and claims of the home page, "Start here" (docs/topics/home/index.md).

The home page gathers what the records hold into one walk through the project: the task,
how a model is made and tested, what counts as success, the test bed, the arm tests so far
and what the evidence rests on. Its figures read src/data/ where the data holds the values;
the life of a model is a schematic. A run's number is printed only where a record states it.
"""
from __future__ import annotations

import core
import overview
import results
from core import DIM, INK, LINE, PHONE, SUB, WIDE, Drawn, Legend, Panel, Size
from core import claim, esc, family_color, figure, hatch, line, pct, rect, t, text_width

HOME = "docs/topics/home/index.md"
ACCENT = core.P.accent
says = overview.says

# The slot map of the glossary, drawn again for the home page's first section.
figure(1, "home", "slot-map", ["ws220.json", "october.json", overview.RIG])(overview.slot_map)


# ── The home page's sentences that carry a number of the data ──────────────────────────────
@claim(HOME, "{} scored rollouts in {} runs", ["results.json"])
def _totals(data):
    r = data.json("results.json")
    assert r["total"] == sum(x["rollouts"] for x in r["rows"])
    return r["total"], len(r["rows"])


@claim(HOME, "{} of them on moves no demonstration contains", ["results.json"])
def _untrained(data):
    return (data.json("results.json")["untrained"],)


@claim(HOME, "Of the {} arm-scored rollouts a person watched, {} had the vial outside the slot", ["results.json"])
def _eye(data):
    e = data.json("results.json")["eye"]
    return e["checked"], e["not_in_slot"]


@claim(HOME, "{} demonstrations of {} moves", ["ws220.json"])
def _demos(data):
    w = data.json("ws220.json")
    return w["episodes"], w["moves"]


# ── 2. The life of a model ─────────────────────────────────────────────────────────────────
@figure(2, "home", "life-of-a-model", ["ws220.json"])
def life_of_a_model(data: core.Data) -> Drawn:
    w = data.json("ws220.json")
    steps = [
        ("Record", "the moves", f"A person moves the vial with the leader arm: {w['episodes']} demonstrations of {w['moves']} moves."),
        ("Fine-tune", "a model", "A public robot model learns from them: π0.5, Isaac 0.5 or FLUX 3 Action."),
        ("Run", "on the arm", "The model gets a typed command and moves the vial: one rollout."),
        ("Score", "the rollout", "From the operator's notes, or from where the arm let go."),
    ]
    title = "The life of a model: record, fine-tune, run on the arm, score"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"life-of-a-model-{size.variant}"
        body = [core.schematic(size)]
        arrow = (f'<marker id="{sid}-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" '
                 f'orient="auto"><path d="M0 0L10 5L0 10z" fill="{SUB}"/></marker>')
        y = pad + s * 2
        if wide:
            gap = 44
            bw = (size.w - 2 * pad - 3 * gap) / 4
            heights = []
            boxes = []
            for i, (verb, what, text) in enumerate(steps):
                x = pad + i * (bw + gap)
                lines = core.wrap_text(text, bw - 32, s)
                h = s * 5.4 + len(lines) * s * 1.35
                heights.append(h)
                boxes.append((x, verb, what, lines))
            h = max(heights)
            for i, (x, verb, what, lines) in enumerate(boxes):
                body.append(rect(x, y, bw, h, core.BG, LINE, 1.5, rx=10))
                body.append(t(x + 16, y + s * 1.45, f"0{i + 1}", s, ACCENT, weight=600, mono=True))
                assert text_width(f"{verb} {what}", s * 1.12, weight=700) < bw - 32, f"step title too wide: {verb} {what}"
                body.append(t(x + 16, y + s * 3.0, f"{verb} {what}", s * 1.12, INK, weight=700))
                for j, part in enumerate(lines):
                    body.append(t(x + 16, y + s * 4.6 + j * s * 1.35, part, s, SUB))
                if i < 3:
                    ax = x + bw + 6
                    body.append(f'<path d="M{ax:.1f} {y + h / 2:.1f}H{ax + gap - 14:.1f}" stroke="{SUB}" stroke-width="2.5" '
                                f'marker-end="url(#{sid}-arrow)"/>')
            y += h
        else:
            bw = size.w - 2 * pad
            for i, (verb, what, text) in enumerate(steps):
                lines = core.wrap_text(text, bw - 28, s)
                h = s * 3.6 + len(lines) * s * 1.3
                body.append(rect(pad, y, bw, h, core.BG, LINE, 1.5, rx=10))
                body.append(t(pad + 14, y + s * 1.6, f"0{i + 1}", s, ACCENT, weight=600, mono=True))
                body.append(t(pad + 14 + s * 1.9, y + s * 1.6, f"{verb} {what}", s * 1.1, INK, weight=700))
                for j, part in enumerate(lines):
                    body.append(t(pad + 14, y + s * 3.1 + j * s * 1.3, part, s, SUB))
                y += h
                if i < 3:
                    cx = size.w / 2
                    body.append(f'<path d="M{cx:.1f} {y + 3:.1f}V{y + 25:.1f}" stroke="{SUB}" stroke-width="2.5" '
                                f'marker-end="url(#{sid}-arrow)"/>')
                    y += 30
        desc = " Then ".join(f"{verb} {what}: {text}" for verb, what, text in steps)
        return core.svg(sid, size, y + pad, title, desc, body, arrow)

    panel = Panel("all", title, draw(WIDE), draw(PHONE))
    caption = ("How every model in this project was made and tested, as a schematic: the demonstrations recorded by "
               "a person, the fine-tune of a public model on them, the rollouts on the arm and the score of each. The "
               "counts of the demonstrations are read from <code>src/data/ws220.json</code>.")
    return Drawn(core.static_body(panel), caption, title)


# ── 3. What counts as success ──────────────────────────────────────────────────────────────
TOP_RUNS = [  # the four highest scores, in the order the results record names them
    ("isaac-expert-21000-sync", "Isaac 0.5 Expert · 21k"),
    ("mango-rice-10000-sync", "Mango Rice · 10k"),
    ("isaac-apple-26000-sync", "Isaac Apple · 26k"),
    ("plain-bagel-16000-sync", "Plain Bagel · 16k"),
]


@figure(3, "home", "pass-rule", ["results.json", overview.RESULTS, overview.EVALUATION])
def pass_rule(data: core.Data) -> Drawn:
    rows = {r["key"]: r for r in data.json("results.json")["rows"]}
    scored = {k: results.score(r["by_destination"]) for k, r in rows.items()}
    ranked = sorted(scored, key=lambda k: scored[k]["total"] or 0, reverse=True)
    assert ranked[:4] == [k for k, _ in TOP_RUNS], "the four highest scores changed; the results record names them"
    says(data, overview.RESULTS, "has the highest score of the 23 runs: 61%, with 92% on the trained slots and 30% on the "
         "held-out ones. Next come Mango Rice · 10k · sync, 50% on 2 rollouts; Isaac Apple · 26k · sync, 48%; and Plain "
         "Bagel · 16k · sync, 46%")
    says(data, overview.RESULTS, "Plain Bagel has 10 rollouts at R6")
    full = {k: sum(1 for sl in results.RACK_SLOTS if rows[k]["by_destination"].get(sl, {}).get("rollouts", 0)
                   >= results.MIN_PER_SLOT) for k, _ in TOP_RUNS}
    assert full == {"isaac-expert-21000-sync": 0, "mango-rice-10000-sync": 0, "isaac-apple-26000-sync": 0,
                    "plain-bagel-16000-sync": 1}, "slots with 10 rollouts changed"
    title = "The four highest scores against the pass mark of 70%, and the slots with the 10 rollouts a pass needs"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"pass-rule-{size.variant}"
        pid = f"{sid}-hatch"
        defs = "".join(hatch(f"{pid}-{f}", family_color(f)) for f in ("isaac", "pi05"))
        body = []

        def bar(kind, fam):
            def sw(x, base, sz):
                if kind == "score":
                    return rect(x, base - sz * 0.85, sz * 1.3, sz * 0.95, SUB, rx=2)
                if kind == "trained":
                    return rect(x, base - sz * 0.85, sz * 1.3, sz * 0.95, family_color(fam), rx=2)
                return rect(x, base - sz * 0.85, sz * 1.3, sz * 0.95, f"url(#{pid}-{fam})", family_color(fam), 1.5, rx=2,
                            extra=' stroke-dasharray="5 3"')
            return sw

        leg, y = Legend([(bar("score", "isaac"), "score: the mean of the 12 slot shares", "score"),
                         (bar("trained", "isaac"), "trained slots 1, 3, 6", "trained slots"),
                         (bar("held", "isaac"), "held-out slots 2, 4, 5", "held-out slots")]).draw(size, pad)
        body.append(leg)
        fam_leg = Legend([(lambda x, b, sz, c=family_color(f): f'<circle cx="{x + sz * 0.6:.1f}" cy="{b - sz * 0.35:.1f}" '
                           f'r="{sz * 0.42:.1f}" fill="{c}"/>', core.FAMILY_NAME[f]) for f in ("isaac", "pi05")])
        leg2, y = fam_leg.draw(size, y + s * 0.4)
        body.append(leg2)
        y += s * 1.2
        label_w = 290 if wide else 0
        x0 = pad + label_w
        x1 = size.w - pad - (190 if wide else 0)
        xv = lambda v: x0 + v * (x1 - x0)
        top = y
        bh = s * 0.95
        rows_svg = []
        for key, name in TOP_RUNS:
            fam = rows[key]["family"]
            sc = scored[key]
            n = rows[key]["rollouts"]
            if wide:
                rows_svg.append(t(pad, y + s * 1.0, name, s, INK, weight=600))
                rows_svg.append(t(pad, y + s * 2.3, f"{n} rollouts", s, DIM))
                gy = y
            else:
                rows_svg.append(t(pad, y + s, f"{name}, {n} rollouts", s, INK, weight=600))
                gy = y + s * 1.5
            for j, kind in enumerate(("score", "trained", "held")):
                v = sc["total" if kind == "score" else kind]
                by = gy + j * (bh + 4)
                if v is None:
                    rows_svg.append(rect(x0, by, (x1 - x0) * 0.02, bh, "none", DIM, 1.5, rx=2, extra=' stroke-dasharray="3 3"'))
                    rows_svg.append(t(x0 + (x1 - x0) * 0.02 + 8, by + bh * 0.85, "not tried", s, DIM))
                    continue
                w = max(v * (x1 - x0), 2)
                if kind == "score":
                    rows_svg.append(rect(x0, by, w, bh, SUB, rx=2))
                elif kind == "trained":
                    rows_svg.append(rect(x0, by, w, bh, core.run_color(fam, rows[key]["name"]), rx=2))
                else:
                    rows_svg.append(rect(x0, by, w, bh, f"url(#{pid}-{fam})", family_color(fam), 1.5, rx=2,
                                         extra=' stroke-dasharray="5 3"'))
                if kind == "score":
                    rows_svg.append(t(x0 + w + 8, by + bh * 0.85, pct(v), s, INK, weight=700, mono=True))
            y = gy + 3 * (bh + 4) + s * 1.1
            note = ("10 rollouts at 1 slot of 12" if full[key] == 1 else f"10 rollouts at {full[key]} slots of 12")
            if wide:
                rows_svg.append(t(size.w - pad, gy + s * 1.0, note.split(" at ")[0] + " at", s, DIM, "end"))
                rows_svg.append(t(size.w - pad, gy + s * 2.3, note.split(" at ")[1], s, INK, "end", 600))
            else:
                rows_svg.append(t(pad, y + s * 0.2, note, s, DIM))
                y += s * 1.4
            y += s * 0.4
        mx = xv(results.PASS_MARK)
        body.append(line(mx, top - s * 0.4, mx, y - s * 0.6, core.INK, 2, ' stroke-dasharray="6 5"'))
        body.append(t(mx + 6, top - s * 0.6, "pass mark 70%", s, core.INK, weight=600))
        body.extend(rows_svg)
        desc = "; ".join(f"{name}: score {pct(scored[k]['total'])}, trained slots "
                         f"{pct(scored[k]['trained']) if scored[k]['trained'] is not None else 'not tried'}, held-out slots "
                         f"{pct(scored[k]['held']) if scored[k]['held'] is not None else 'not tried'}; 10 rollouts at "
                         f"{full[k]} of 12 slots" for k, name in TOP_RUNS)
        return core.svg(sid, size, y + pad * 0.4, title, desc, body, defs)

    panel = Panel("all", title, draw(core.wide(960)), draw(PHONE))
    caption = ("The four runs with the highest score of the 23, each with its score (grey), its mean over the trained "
               "slots (solid) and over the held-out slots (hatched); Mango Rice at 10k was never asked for a held-out "
               "slot. The dashed line is the pass mark. A pass also needs 10 rollouts at every one of the 12 rack slots; "
               "the count beside or under each run gives the slots that have them. The scores are <code>scoreRun</code> of "
               "<code>src/lib/score.ts</code>, recomputed from <code>src/data/results.json</code>.")
    return Drawn(core.static_body(panel), caption, title)


# ── 4. The test bed ────────────────────────────────────────────────────────────────────────
CAMERAS = [("Overhead", "top_down"), ("Across the table", "left_top"), ("Near table level", "left_bottom"),
           ("From the side", "right"), ("On the gripper", "wrist")]


@figure(4, "home", "test-bed", ["ws220.json", "registry.json", overview.DEMOS, overview.CONVENTIONS])
def test_bed(data: core.Data) -> Drawn:
    w = data.json("ws220.json")
    b = w["batches"]
    assert b["ws100"]["episodes"] + b["contrast"]["episodes"] + b["contrast+depth"]["episodes"] == w["episodes"]
    says(data, overview.DEMOS, "The first 70 of the 100 (runs 15 to 20 were too dark and were dropped)")
    says(data, overview.DEMOS, "in 150, only the command names the destination")
    says(data, overview.CONVENTIONS, "| Overhead, Across the table, Near table level, From the side, On the gripper |")
    cams = data.json("registry.json")["cameras"]
    keys = [c["key"] if isinstance(c, dict) else c for c in cams]
    assert keys == [k for _n, k in CAMERAS], f"the cameras changed: {keys}"
    title = "The test bed: 220 demonstrations built from three recordings, seen by five cameras"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"test-bed-{size.variant}"
        body = []
        y = pad + s
        full = size.w - 2 * pad
        scale = full / 220
        bh = s * 1.9
        parts100 = [(70, "70 kept", SUB, 1.0), (30, "30 dropped as too dark", DIM, 0.0)]
        parts220 = [(b["ws100"]["episodes"], "70 of the 100", SUB, 1.0),
                    (b["contrast"]["episodes"], "51, 28 Oct", ACCENT, 1.0),
                    (b["contrast+depth"]["episodes"], "99, 3 Nov", ACCENT, 1.0)]

        def strip(label, parts, y):
            for part in core.wrap_text(label, full, s):
                body.append(t(pad, y, part, s, INK, weight=600))
                y += s * 1.3
            y -= s * 0.7
            x = pad
            for n, text, color, solid in parts:
                wpx = n * scale
                if solid:
                    body.append(rect(x + 1, y, wpx - 2, bh, color, rx=3, extra=' fill-opacity="0.85"'))
                    tc = core.BG
                else:
                    body.append(rect(x + 1, y, wpx - 2, bh, "none", color, 1.5, rx=3, extra=' stroke-dasharray="5 4"'))
                    tc = color
                if text_width(text, s) < wpx - 12:
                    body.append(t(x + wpx / 2, y + bh * 0.68, text, s, tc, "middle", 600))
                elif not solid and x + wpx + 10 + text_width(text, s) < size.w - pad:
                    body.append(t(x + wpx / 2, y + bh * 0.68, str(n), s, tc, "middle", 600, mono=True))
                    body.append(t(x + wpx + 10, y + bh * 0.68, text.split(" ", 1)[1], s, SUB))
                else:
                    short = text.split(",")[0].split(" ")[0]
                    body.append(t(x + wpx / 2, y + bh * 0.68, short, s, tc, "middle", 600, mono=True))
                x += wpx
            return y + bh

        y = strip("The 100 demonstrations of 14 October", parts100, y)
        y += s * 2.3
        y = strip("The 220 demonstrations the later models learned from", parts220, y)
        y += s * 0.6
        bx0 = pad + 70 * scale
        body.append(f'<path d="M{bx0 + 2:.1f} {y:.1f}V{y + 8:.1f}H{size.w - pad - 2:.1f}V{y:.1f}" fill="none" stroke="{ACCENT}" '
                    f'stroke-width="1.5"/>')
        y += 8 + s * 1.3
        note = "In these 150, only the command names the destination"
        for part in core.wrap_text(note, size.w - pad - bx0, s):
            body.append(t(size.w - pad if wide else bx0, y, part, s, ACCENT, "end" if wide else "start"))
            y += s * 1.3
        y += s * 1.4
        body.append(t(pad, y, "The five cameras of the current rig", s, INK, weight=600))
        y += s * 0.8
        cols = 5 if wide else 2
        cw = full / cols
        for i, (name, key) in enumerate(CAMERAS):
            cx = pad + (i % cols) * cw
            cy = y + (i // cols) * (s * 3.4)
            body.append(rect(cx + 2, cy, cw - 8, s * 2.9, core.BG, LINE, 1.2, rx=8))
            body.append(t(cx + 12, cy + s * 1.25, name, s, INK))
            body.append(t(cx + 12, cy + s * (2.4 if wide else 2.5), key, s * 0.9 if wide else s, DIM, mono=True))   # 11 px or more on a phone
        y += ((len(CAMERAS) - 1) // cols + 1) * s * 3.4
        desc = ("The 100 demonstrations of 14 October: 70 kept, 30 dropped as too dark. The 220: those 70, 51 recorded on 28 "
                "October and 99 on 3 November; in the 150 new ones only the command names the destination. Five cameras: "
                + ", ".join(f"{n} ({k})" for n, k in CAMERAS) + ".")
        return core.svg(sid, size, y + pad * 0.6, title, desc, body)

    panel = Panel("all", title, draw(WIDE), draw(PHONE))
    caption = ("Where the demonstrations come from, to scale: the 100 of 14 October, of which 70 are kept, and the 220 "
               "that the later models learned from. The counts of the three recordings are read from "
               "<code>src/data/ws220.json</code>, the camera keys from <code>src/data/registry.json</code>; the camera "
               "names are the development conventions'.")
    return Drawn(core.static_body(panel), caption, title)


# ── 5. The arm tests so far ────────────────────────────────────────────────────────────────
ARM_TESTS = [  # one run per model, the run whose count a record states
    "spicy-chicken-7000-sync", "crispy-falafel-30000-sync", "mango-rice-12000-sync", "mango-lassi-4000-sync",
    "mango-sorbet-4000-sync", "mango-chutney-4000-sync", "mango-pudding-16000-sync", "plain-bagel-16000-sync",
    "isaac-expert-21000-sync", "isaac-apple-26000-sync",
]


@figure(5, "home", "arm-tests", ["results.json", overview.MODELS, overview.RESULTS])
def arm_tests(data: core.Data) -> Drawn:
    rows = {r["key"]: r for r in data.json("results.json")["rows"]}
    for phrase in ("in the asked slot in 51 of 84", "In the asked slot in 17 of 42", "In the asked slot in 20 of 42"):
        says(data, overview.MODELS, phrase)
    says(data, overview.RESULTS, "Mango Lassi 37 rollouts (21 picked up, 6 in the asked slot), Mango Sorbet 11 (10, 1) "
         "and Mango Chutney 7 (1, 1)")
    says(data, overview.RESULTS, "12k with 1 of 6 (at L3)")
    says(data, overview.MODELS, "9 rollouts at 7,000 sync, 2 in the asked slot")
    says(data, overview.MODELS, "33 rollouts, 11 in the asked slot")
    says(data, overview.MODELS, "4 rollouts, right vial gripped in 2, in the asked slot in 1")
    title = "The arm tests so far, one run per model, in date order"
    most = max(rows[k]["rollouts"] for k in ARM_TESTS)

    def days(r):
        ds = [overview.ymd(d) for d in r["days"]]
        if len(ds) == 1:
            return overview.short_day(ds[0])
        if len(ds) == 2 and (ds[1] - ds[0]).days > 1:
            return f"{ds[0].day}, {overview.short_day(ds[1])}"
        return overview.span_text(ds[0], ds[-1])

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"arm-tests-{size.variant}"
        body = []

        def sw(solid):
            return lambda x, base, sz: rect(x, base - sz * 0.85, sz * 1.3, sz * 0.95, SUB, rx=2,
                                            extra='' if solid else ' fill-opacity="0.28"')

        leg, y = Legend([(sw(True), "in the asked slot"), (sw(False), "the other rollouts of the run")]).draw(size, pad)
        body.append(leg)
        fams = Legend([(lambda x, b, sz, c=family_color(f): f'<circle cx="{x + sz * 0.6:.1f}" cy="{b - sz * 0.35:.1f}" '
                        f'r="{sz * 0.42:.1f}" fill="{c}"/>', core.FAMILY_NAME[f]) for f in ("pi05", "flux", "isaac")])
        leg2, y = fams.draw(size, y + s * 0.4)
        body.append(leg2)
        y += s * 1.0
        date_w, name_w = (150, 290) if wide else (0, 0)
        x0 = pad + date_w + name_w
        x1 = size.w - pad - max(text_width(f"{rows[k]['released']} of {rows[k]['rollouts']}", s, mono=True, weight=600)
                                for k in ARM_TESTS) - 12
        scale = (x1 - x0) / most
        bh = s * 1.15
        for key in ARM_TESTS:
            r = rows[key]
            color = core.run_color(r["family"], r["name"])
            name = f"{r['name']} · {core.kstep(r['step'])}"
            if wide:
                cy = y + s * 0.9
                body.append(t(pad, cy + s * 0.35, days(r), s, DIM, mono=True))
                body.append(t(pad + date_w, cy + s * 0.35, name, s, INK))
                by = cy - bh / 2
                step = s * 2.0
            else:
                body.append(t(pad, y + s, f"{days(r)}  {name}", s, INK))
                by = y + s * 1.5
                step = s * 1.5 + bh + s * 0.9
            n, inslot = r["rollouts"], r["released"]
            body.append(rect(x0, by, max(n * scale, 3), bh, color, rx=2, extra=' fill-opacity="0.28"'))
            if inslot:
                body.append(rect(x0, by, max(inslot * scale, 3), bh, color, rx=2))
            body.append(t(x0 + n * scale + 8, by + bh * 0.82, f"{inslot} of {n}", s, INK, weight=600, mono=True))
            y += step
        desc = "; ".join(f"{rows[k]['name']} at {core.kstep(rows[k]['step'])}, {days(rows[k])}: {rows[k]['released']} of "
                         f"{rows[k]['rollouts']} in the asked slot" for k in ARM_TESTS)
        return core.svg(sid, size, y + pad * 0.5, title, desc, body)

    panel = Panel("all", title, draw(core.wide(960)), draw(PHONE))
    caption = ("Ten of the 23 runs, one per model, in the order of their arm tests: where a model ran several "
               "checkpoints or modes, the run its record counts. The bar is the run's rollouts, its solid part those "
               "that ended in the asked slot. Pretzel One and Pretzel Two, two short fine-tunes, are left out. The runs "
               "were tried on different moves and mixes of moves, so the bars are not a ranking. Read from "
               "<code>src/data/results.json</code>.")
    return Drawn(core.static_body(panel), caption, title)


# ── 6. What the evidence rests on ──────────────────────────────────────────────────────────
@figure(6, "home", "evidence", ["results.json", overview.EVALUATION])
def evidence(data: core.Data) -> Drawn:
    r = data.json("results.json")
    notes = [x for x in r["rows"] if x["scored_by"] == "notes"]
    arm = [x for x in r["rows"] if x["scored_by"] == "arm"]
    says(data, overview.EVALUATION, "For the 19 runs scored from the arm")
    assert len(arm) == 19, "the runs scored from the arm changed"
    says(data, overview.EVALUATION, "Of the 56 such rollouts a person watched, 42 had the vial outside the slot")
    e = r["eye"]
    assert e["in_slot"] + e["not_in_slot"] + e["unclear"] == e["checked"]
    n_notes, n_arm = sum(x["rollouts"] for x in notes), sum(x["rollouts"] for x in arm)
    assert n_notes + n_arm == r["total"]
    title = "What the scored rollouts rest on: who scored them, and what a person saw when checking the arm"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"evidence-{size.variant}"
        body = []
        y = pad + s
        full = size.w - 2 * pad
        bh = s * 1.9

        def strip(label, parts, total, y):
            for part in core.wrap_text(label, full, s):
                body.append(t(pad, y, part, s, INK, weight=600))
                y += s * 1.3
            y -= s * 0.7
            x = pad
            for n, text, phone_text, style in parts:
                wpx = n / total * full
                if style == "solid":
                    body.append(rect(x + 1, y, wpx - 2, bh, ACCENT, rx=3))
                    tc = core.BG
                elif style == "outline":
                    body.append(rect(x + 1, y, wpx - 2, bh, "none", DIM, 1.5, rx=3, extra=' stroke-dasharray="4 3"'))
                    tc = SUB
                else:
                    body.append(rect(x + 1, y, wpx - 2, bh, SUB, rx=3, extra=' fill-opacity="0.35"'))
                    tc = INK
                label_text = text if wide else phone_text
                if text_width(label_text, s) < wpx - 12:
                    body.append(t(x + wpx / 2, y + bh * 0.68, label_text, s, tc, "middle", 600))
                elif label_text and text_width(str(n), s, mono=True) < wpx - 6:
                    body.append(t(x + wpx / 2, y + bh * 0.68, str(n), s, tc, "middle", 600, mono=True))
                x += wpx
            return y + bh

        y = strip(f"The {r['total']} scored rollouts, by who scored them", [
            (n_notes, f"from the operator's notes, {len(notes)} runs", f"notes, {len(notes)} runs", "solid"),
            (n_arm, f"from the arm, {len(arm)} runs", f"the arm, {len(arm)} runs", "grey")], r["total"], y)
        y += s * 1.0
        for part in core.wrap_text("From the arm, “in the asked slot” means the arm let go there: it cannot see the vial.",
                                   full, s):
            body.append(t(pad, y + s * 0.2, part, s, SUB))
            y += s * 1.3
        y += s * 1.6
        y = strip(f"The {e['checked']} arm-scored rollouts a person watched: where the vial was", [
            (e["in_slot"], f"{e['in_slot']} in the slot", f"{e['in_slot']} in", "solid"),
            (e["not_in_slot"], f"{e['not_in_slot']} outside the slot", f"{e['not_in_slot']} outside", "grey"),
            (e["unclear"], "", "", "outline")], e["checked"], y)
        y += s * 1.0
        body.append(t(pad, y + s * 0.2, f"{e['unclear']} could not be told", s, SUB))
        y += s * 1.3
        desc = (f"{r['total']} scored rollouts: those of {len(notes)} runs scored from the operator's notes, those of "
                f"{len(arm)} runs from the arm, drawn to scale. Of the {e['checked']} arm-scored rollouts a person watched, the vial was in "
                f"the slot in {e['in_slot']}, outside it in {e['not_in_slot']} and could not be told in {e['unclear']}.")
        return core.svg(sid, size, y + pad * 0.6, title, desc, body)

    panel = Panel("all", title, draw(core.wide(900)), draw(PHONE))
    caption = ("Above, the scored rollouts by how they were scored, to scale: from the operator's notes, where the note is the "
               "score, or from the arm, which reads where the gripper let go. Below, the eye checks: of the rollouts the "
               "arm scored, those a person watched, and where the vial actually was. Read from "
               "<code>src/data/results.json</code> (<code>scored_by</code> of each run, <code>eye</code>).")
    return Drawn(core.static_body(panel), caption, title)
