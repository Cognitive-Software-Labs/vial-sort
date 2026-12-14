"""Figures and claims of the Models page (docs/topics/models/index.md).

The figures read the model registry (`src/data/registry.json`), the settings saved with each
checkpoint (`hyper` in `src/data/experiments.json`) and the arm tests (`src/data/results.json`).
A number that only a record states, such as the scaling ranges of 4 November or the offline
check of the Isaac models, is drawn from the record, and the script asserts that the record
still says it word for word (`overview.says`).
"""
from __future__ import annotations

import core
import overview
from core import DIM, INK, LINE, SUB, WIDE, Drawn, Legend, Option, Panel, Row, Size, Takeaway
from core import claim, esc, family_color, figure, grouped, kstep, line, num, premise, rect, t, text_width
from mt_parts import (ACCENT, ALERT, PHONE, STAGES, arrow, arrow_marker, box, facts, family_key, fit, note, picked_ring,
                      squares, stage_bar, stage_legend, stage_mark)

PAGE = "docs/topics/models/index.md"
MODELS = overview.MODELS
TRAINING = overview.TRAINING
says = overview.says

# The family tree, oldest first under each starting checkpoint; `registry.json` names each model's start in `base`.
TREE = [
    ("pi05", "π0.5 base weights", "lerobot/pi05_base", [
        ("Spicy Chicken", [("Pretzel One", []), ("Pretzel Two", [])]),
        ("Mango Rice", [("Mango Lassi", [("Mango Sorbet", []), ("Mango Chutney", [])]), ("Mango Pudding", [])]),
        ("Plain Bagel", []),
    ]),
    ("isaac", "Isaac 0.5 for SO-100 and SO-101", "PerceptronAI/Isaac-0.5-SO100_101", [
        ("Isaac 0.5 Expert", []), ("Isaac Apple", []),
    ]),
    ("flux", "FLUX 3 Action for SO-101", "black-forest-labs/flux-3-action-so101", [
        ("Crispy Falafel", []), ("Sweet Corn", []),
    ]),
]
LEFT_OUT = {"restart": "restarts", "short": "under 3 s", "unreadable": "unreadable", "earlier_scene": "on the earlier scene layout"}


def registry(data: core.Data) -> dict[str, dict]:
    models = {m["name"]: m for m in data.json("registry.json")["models"]}
    for m in models.values():
        m["fam"] = family_key(m["family"])
    return models


def parent_of(m: dict, names: set[str]) -> str | None:
    """The model a fine-tune started from, read from `base`; None for a starting checkpoint."""
    for n in names:
        if m["base"].startswith(n + " "):
            return n
    return None


def flatten(tree) -> list[tuple[str, int, str | None]]:
    """(name, depth, parent) in drawing order."""
    out = []

    def walk(nodes, depth, parent):
        for name, kids in nodes:
            out.append((name, depth, parent))
            walk(kids, depth + 1, name)
    for _fam, _label, _repo, kids in tree:
        walk(kids, 1, None)
    return out


def wrap_any(text: str, width: float, size: float) -> list[str]:
    """Wrap between words; a word too long for the line is broken after a slash or a hyphen."""
    words = []
    for w in text.split(" "):
        while text_width(w, size) > width:
            cut = max((i for i, c in enumerate(w) if c in "/-" and text_width(w[:i + 1], size) <= width), default=None)
            if cut is None:
                break
            words.append(w[:cut + 1])
            w = w[cut + 1:]
        words.append(w)
    lines, cur = [], ""
    for w in words:
        joint = "" if cur.endswith(("/", "-")) else " "
        nxt = f"{cur}{joint}{w}" if cur else w
        if cur and text_width(nxt, size) > width:
            lines.append(cur)
            cur = w
        else:
            cur = nxt
    return lines + ([cur] if cur else [])


def card_facts(x: float, y: float, w: float, items: list[tuple[str, str]], size: Size, label_w: float,
               gap: float = 0.5, lh: float = 1.35) -> tuple[list[str], float]:
    s = size.label
    out = []
    wide = size.variant == "wide"
    for label, value in items:
        out.append(t(x, y, label, s, SUB))
        if wide:
            lines = wrap_any(value, w - label_w, s)
            for j, ln in enumerate(lines):
                out.append(t(x + label_w, y + j * s * lh, ln, s, INK))
            y += max(1, len(lines)) * s * lh + s * gap
        else:
            y += s * 1.3
            for ln in wrap_any(value, w, s):
                out.append(t(x, y, ln, s, INK))
                y += s * 1.3
            y += s * 0.4
    return out, y


def arm_rows(data: core.Data, m: dict) -> list[dict]:
    rows = {r["key"]: r for r in data.json("results.json")["rows"]}
    out = [rows[k] for k in m["rows"]]
    assert sum(r["rollouts"] for r in out) == m["rollouts"], f"{m['name']}: its runs do not add up to its rollouts"
    return out


def card_items(data: core.Data, m: dict) -> list[tuple[str, str]]:
    """The facts of a model's card, from registry.json."""
    length = f"{grouped(m['steps'])} steps"
    if m["hours"] is None and m["base"].startswith("Mango Lassi"):
        length = f"{grouped(m['steps'])} steps, Mango Lassi's, no training of its own"
    elif m["passes"] is not None:
        length += f", {num(m['passes'])} passes over {grouped(m['frames'])} frames"
    else:
        length += f", over {grouped(m['frames'])} frames"
    training = (f"{num(m['hours'])} h, {num(m['step_s'])} s a step, {num(m['mem_gb'])} GB of GPU memory at the peak"
                if m["hours"] is not None else "not in the data")
    if m["hub"]:
        published = "sari-abdan/" + m["hub"].replace("/tree/main/", " · ")
    else:
        says(data, MODELS, "| checkpoint deleted on 22 October |")
        published = "no: the checkpoint was deleted on 22 October"
    return [("Started from", m["base"]), ("Trained on", m["data"]),
            ("Cameras", ", ".join(m["cams"]) if m["cams"] else "not in the data"),
            ("Length", length), ("Training", training), ("Published", published)]


def model_card_wide(data: core.Data, m: dict, size: Size, x: float, y: float, w: float) -> tuple[str, float]:
    """A model's card on a wide drawing, beside the family tree: the name and the family on one line, the
    facts close together, and one line per run on the arm."""
    s = size.label
    color = family_color(m["fam"])
    head = size.head * 1.1
    base = y + size.head * 0.9
    out = [t(x, base, m["name"], head, color, weight=650)]
    fam = f"{core.FAMILY_NAME[m['fam']]} · run id {m['run']}"
    fx = x + text_width(m["name"], head, weight=650) + 16
    if fx + text_width(fam, s) <= x + w:
        out.append(t(fx, base, fam, s, SUB))
        y = base + s * 1.75
    else:
        out.append(t(x, base + s * 1.4, fam, s, SUB))
        y = base + s * 3.15
    marks, y = card_facts(x, y, w, card_items(data, m), size, 150, gap=0.22, lh=1.3)
    out.extend(marks)
    y += s * 0.3
    if not m["scored"]:
        out.append(t(x, y, "On the arm", s, SUB))
        left = ", ".join(f"{k} {LEFT_OUT[r]}" for r, k in m["left_out"].items())
        for j, ln in enumerate(wrap_any(f"Not scored: its rollouts are on the earlier scene layout ({left}).", w - 150, s)):
            out.append(t(x + 150, y + j * s * 1.3, ln, s, INK))
        return "".join(out), y + j * s * 1.3 + s * 0.45
    out.append(t(x, y, "On the arm", s, SUB))
    out.append(t(x + 150, y, f"{m['rollouts']} scored rollouts", s, INK))
    runs = arm_rows(data, m)
    bar_x, bar_w = x + 150, w - 150 - 130
    for r in runs:
        y += s * 1.37
        out.append(t(x, y, r["short"].replace(" · ema", " · EMA"), s, INK))
        by = y - s * 0.85
        bar = stage_bar(bar_x, by, bar_w, s * 0.95, r["stages"], r["rollouts"], color)
        out.append(f'<g><title>{esc(r["label"])}: {r["released"]} of {r["rollouts"]} in the asked slot, '
                   f'{r["stages"]["carried"]} picked up but not in it, {r["stages"]["no_grasp"]} never picked up</title>{bar}</g>')
        out.append(t(bar_x + bar_w + 10, by + s * 0.85, f"{r['released']} of {r['rollouts']}", s, INK, mono=True))
    left = ", ".join(f"{k} {LEFT_OUT[r]}" for r, k in m["left_out"].items())
    if left:
        y += s * 1.5
        for j, ln in enumerate(wrap_any(f"Left out of the count: {left}.", w, s)):
            out.append(t(x, y + j * s * 1.3, ln, s, SUB))
        y += j * s * 1.3
    return "".join(out), y + s * 0.45


def model_card(data: core.Data, m: dict, size: Size, x: float, y: float, w: float) -> tuple[str, float]:
    """The facts of one model, from registry.json, and its runs on the arm, from results.json."""
    s = size.label
    color = family_color(m["fam"])
    if size.variant == "wide":
        return model_card_wide(data, m, size, x, y, w)
    out = [t(x, y + size.head * 0.9, m["name"], size.head * 1.1, color, weight=650)]
    y += size.head * 0.9 + s * 1.5
    out.append(t(x, y, f"{core.FAMILY_NAME[m['fam']]} · run id {m['run']}", s, SUB))
    y += s * 2.0
    marks, y = card_facts(x, y, w, card_items(data, m), size, 150)
    out.extend(marks)
    # The arm: one line per run, its stages as a bar of shares.
    y += s * 0.6
    out.append(t(x, y, "On the arm", s, SUB))
    if not m["scored"]:
        y += s * 1.4
        left = ", ".join(f"{k} {LEFT_OUT[r]}" for r, k in m["left_out"].items())
        for ln in wrap_any(f"Not scored: its rollouts are on the earlier scene layout ({left}).", w, s):
            out.append(t(x, y, ln, s, INK))
            y += s * 1.35
        return "".join(out), y
    runs = arm_rows(data, m)
    bar_x = x + (150 if size.variant == "wide" else 0)
    bar_w = (w - 150 - 130) if size.variant == "wide" else (w - 110)
    for r in runs:
        y += s * 1.6
        label = r["short"].replace(" · ema", " · EMA")
        if size.variant == "wide":
            out.append(t(x, y, label, s, INK))
        else:
            out.append(t(x, y, label, s, INK))
            y += s * 0.6
        by = y - s * 0.85 if size.variant == "wide" else y
        bar = stage_bar(bar_x, by, bar_w, s * 0.95, r["stages"], r["rollouts"], color)
        out.append(f'<g><title>{esc(r["label"])}: {r["released"]} of {r["rollouts"]} in the asked slot, '
                   f'{r["stages"]["carried"]} picked up but not in it, {r["stages"]["no_grasp"]} never picked up</title>{bar}</g>')
        out.append(t(bar_x + bar_w + 10, by + s * 0.85, f"{r['released']} of {r['rollouts']}", s, INK, mono=True))
        if size is not WIDE:
            y += s * 1.0
    left = ", ".join(f"{k} {LEFT_OUT[r]}" for r, k in m["left_out"].items())
    y += s * 1.7
    text = (f"{m['rollouts']} scored rollouts; the bar shows their shares, the number those in the asked slot."
            + (f" Left out of the count: {left}." if left else ""))
    for ln in wrap_any(text, w, s):
        out.append(t(x, y, ln, s, SUB))
        y += s * 1.35
    return "".join(out), y


@figure(1, "models", "family", ["registry.json", "results.json", MODELS])
def family_tree(data: core.Data) -> Drawn:
    models = registry(data)
    order = flatten(TREE)
    assert {n for n, _d, _p in order} == set(models), "the family tree and registry.json name different models"
    names = set(models)
    for name, _depth, parent in order:
        assert parent_of(models[name], names) == parent, f"{name}: registry.json gives another start"
    for fam, _label, repo, kids in TREE:
        for name, _k in kids:
            assert models[name]["base"].startswith(repo) and models[name]["fam"] == fam, f"{name}: not from {repo}"
    fid = "fig-family"
    most = max(models.values(), key=lambda m: m["rollouts"])
    top = max(m["rollouts"] for m in models.values())

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        tree_x1 = 560 if wide else size.w - pad
        num_x = 430 if wide else size.w - pad
        if wide:   # the column's heading stands on the first checkpoint's line
            y = pad - s * 0.45
        else:
            y = pad + s * 0.9
            body.append(t(num_x, y, "scored rollouts", s, SUB, "end"))
            y += s * 0.6
        indent = 26 if wide else 18
        node_pos = {}
        for i, (fam, label, repo, kids) in enumerate(TREE):
            y += s * (1.4 if wide else 1.9)
            body.append(t(pad, y, label, s, INK, weight=650))
            if wide and i == 0:
                fit(label, num_x - text_width("scored rollouts", s) - 20 - pad, s, 650)
                body.append(t(num_x, y, "scored rollouts", s, SUB, "end"))
            y += s * (1.2 if wide else 1.35)
            if text_width(repo, s, mono=True) > size.w - 2 * pad:   # broken after its slash on a phone
                owner, rest = repo.split("/", 1)
                body.append(t(pad, y, owner + "/", s, DIM, mono=True))
                y += s * 1.3
                repo = rest
            body.append(t(pad, y, repo, s, DIM, mono=True))
            root_y = y + s * 0.35
            if wide and pad + text_width(repo, s, mono=True) > num_x - 60:   # clear of the first count below it
                y += s * 0.3

            def walk(nodes, depth, parent_y):
                nonlocal y
                for name, sub in nodes:
                    m = models[name]
                    color = family_color(m["fam"])
                    nx = pad + depth * indent
                    if wide:   # one line: the name, then its length
                        top_y = y + s * 0.1
                        name_y = top_y + s * 0.98
                        h = s * 1.32
                        sub_y = name_y
                    else:
                        top_y = y + s * 0.7
                        name_y = top_y + s * 1.05
                        sub_y = name_y + s * 1.3
                        h = sub_y + s * 0.55 - top_y
                    conn = (f'<path d="M{nx - indent + 7:.1f} {parent_y:.1f}V{name_y - s * 0.35:.1f}H{nx - 4:.1f}" '
                            f'fill="none" stroke="{LINE}" stroke-width="2"/>')
                    if m["hours"] is None and m["base"].startswith("Mango Lassi"):
                        detail = "no training" if wide else "Mango Lassi's weights, no training"
                    else:
                        detail = f"{grouped(m['steps'])} steps"
                    dx = nx + text_width(name, s, weight=650) + 12 if wide else nx
                    if wide:
                        fit(detail, (num_x - 40 if m["scored"] else num_x - 110) - dx, s)
                    marks = [rect(nx - 6, top_y, tree_x1 - nx + 6, h, "transparent"),
                             t(nx, name_y, name, s, color, weight=650), t(dx, sub_y, detail, s, SUB)]
                    if m["scored"]:
                        marks.append(t(num_x, name_y, str(m["rollouts"]), s, color, "end", 600, mono=True))
                        if wide:
                            bw = 110 * m["rollouts"] / top
                            marks.append(rect(num_x + 10, name_y - s * 0.8, max(bw, 2), s * 0.85, color, rx=2))
                    else:
                        marks.append(t(num_x, name_y, "not scored", s, DIM, "end"))
                    fit(name, (num_x - 40 if m["scored"] else num_x - 110) - nx, s, 650)
                    body.append(conn)
                    body.append(core.clickable("".join(marks), {"model": m["id"]}, f"Show {name}'s card"))
                    body.append(core.layer("model", m["id"], picked_ring(nx - 6, top_y, tree_x1 - nx + 6, h, 8),
                                           m["id"] == "plain-bagel"))
                    node_pos[name] = (nx, name_y)
                    y = top_y + h
                    walk(sub, depth + 1, sub_y + s * (0.3 if wide else 0.45))

            walk(kids, 1, root_y)
        tree_bottom = y + s * (0.3 if wide else 0.8)
        # The cards: one layer per model, beside the tree on a wide drawing and under it on a phone.
        if wide:
            cx, cy, cw = 610, pad + s * 0.2, size.w - pad - 610
            body.append(line(588, pad, 588, tree_bottom, LINE, 1))
        else:
            body.append(line(pad, tree_bottom, size.w - pad, tree_bottom, LINE, 1))
            cx, cy, cw = pad, tree_bottom + s * 1.2, size.w - 2 * pad
        bottom = tree_bottom
        for m in models.values():
            marks, yb = model_card(data, m, size, cx, cy, cw)
            body.append(core.layer("model", m["id"], marks, m["id"] == "plain-bagel"))
            bottom = max(bottom, yb)
        height = bottom + pad
        desc = ("The family tree of the thirteen trained models, each under the checkpoint it started from, with its scored "
                "rollouts. " + "; ".join(
                    f"{n}: started from {models[n]['base']}, {grouped(models[n]['steps'])} steps, "
                    f"{models[n]['rollouts'] if models[n]['scored'] else 'no'} scored rollouts" for n, _d, _p in order)
                + ". A card beside the tree gives the picked model's start, data, cameras, length, training and runs on the arm.")
        return core.svg(sid, size, height, "The family tree of every trained model, with the picked model's card", desc, body)

    panel = Panel("all", "The family tree", draw(WIDE), draw(PHONE))
    options = [Option(models[n]["id"], n, color=family_color(models[n]["fam"])) for n, _d, _p in order]
    rows = [Row("model", "Model", options)]
    takeaways = []
    if premise(most["name"] == "Plain Bagel", "Plain Bagel has the most scored rollouts"):
        takeaways.append(Takeaway("The most rollouts", f"{most['name']}, from the π0.5 base on the 220: {most['rollouts']} "
                                  "scored rollouts.", {"model": most["id"]}, []))
    heirs = [n for n, m in models.items() if parent_of(m, names) in ("Mango Rice", "Mango Lassi")]
    assert len(heirs) == 4, "the takeaway names four models that carry Mango Rice's weights"
    takeaways.append(Takeaway("Four models carry Mango Rice's weights",
                              "Mango Lassi and Mango Pudding; Mango Sorbet and Mango Chutney are Mango Lassi's.",
                              {"model": "mango-rice"}, []))
    body = core.explorer_body(fid, rows, [panel], {"model": "plain-bagel"}, "all", takeaways=takeaways)
    caption = ("Every trained model under the public checkpoint it started from, with its length and scored rollouts; "
               "pick one, or click it in the tree, for its card. On the card each run on the arm is a bar of the three "
               "outcome stages: solid in the asked slot, tinted picked up but not in it, outlined never picked up. "
               "Blue is π0.5, violet Isaac 0.5, orange FLUX 3 Action.")
    return Drawn(body, caption, "The family tree of every trained model")


# ── 2. What part of each starting checkpoint trains ───────────────────────────────────────
def hyper(m: dict) -> dict[str, tuple[str, str]]:
    """A model's settings by name: (value, what it means), from `hyper` in experiments.json."""
    return {r[0]: (r[1], r[2]) for g in m["hyper"] for r in g["rows"]}


def experiments(data: core.Data) -> dict[str, dict]:
    models = {m["name"]: m for m in data.json("experiments.json")["models"]}
    for m in models.values():
        m["fam"] = family_key(m["family"])
    return models


@figure(2, "models", "what-trains", ["experiments.json"])
def what_trains(data: core.Data) -> Drawn:
    import re
    ex = experiments(data)
    bagel, isaac, flux = hyper(ex["Plain Bagel"]), hyper(ex["Isaac 0.5 Expert"]), hyper(ex["Crispy Falafel"])
    assert all(hyper(m)["Parameters trained"][0] == "All of them" for m in ex.values() if m["fam"] == "pi05"
               and "Parameters trained" in hyper(m)), "a π0.5 model no longer trains every weight"
    assert hyper(ex["Isaac Apple"])["Parameters trained"] == isaac["Parameters trained"]
    assert hyper(ex["Sweet Corn"])["Method"] == flux["Method"]
    m = re.search(r"About ([\d.]+) billion of the model's ([\d.]+) billion parameters", isaac["Parameters trained"][1])
    i_part, i_all = float(m[1]), float(m[2])
    m = re.search(r"the ([\d.]+)-billion-parameter base stays frozen\. About (\d+) million parameters train", flux["Method"][1])
    f_all, f_part = float(m[1]), int(m[2]) / 1000
    assert (i_part, i_all, f_all, f_part) == (0.58, 36.0, 7.0, 0.137), "the trained shares in the caption changed"
    rows = [("pi05", "π0.5 · all its weights", 1.0, "a full fine-tune: vision encoder, language model and action expert",
             "count not in the data"),
            ("isaac", "Isaac 0.5 · the action expert only", i_part / i_all,
             f"{num(i_part)} of {num(i_all)} billion parameters; the vision encoder and language model stay as released",
             f"{100 * i_part / i_all:.1f}%"),
            ("flux", "FLUX 3 Action · LoRA adapters and the action layers", f_part / f_all,
             f"about {int(f_part * 1000)} million of {num(f_all)} billion; LoRA rank 32 on attention and feed-forward",
             f"{100 * f_part / f_all:.1f}%")]
    assert [r[4] for r in rows[1:]] == ["1.6%", "2.0%"]
    title = "The share of each family's starting checkpoint that trains"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"fig-what-trains-{size.variant}"
        body = []
        y = pad
        frozen = lambda x, yy, w, h: rect(x, yy, w, h, f"url(#{sid}-frozen)", DIM, 1.5, rx=3)
        leg, y = Legend([(lambda x, b, s_: rect(x + s_ * 0.1, b - s_ * 0.85, s_ * 1.3, s_ * 0.9, ACCENT, rx=2), "trains"),
                         (lambda x, b, s_: frozen(x + s_ * 0.1, b - s_ * 0.85, s_ * 1.3, s_ * 0.9), "stays frozen")]).draw(size, y)
        body.append(leg)
        x0, x1 = pad, size.w - pad
        for fam, label, share, detail, pct_text in rows:
            color = family_color(fam)
            y += s * 0.9
            for ln in core.wrap_text(label, x1 - x0, s * 1.04):
                y += s * 1.3
                body.append(t(x0, y, ln, s, color, weight=650))
            y += s * 0.7
            h = s * 1.6
            body.append(frozen(x0, y, x1 - x0, h))
            w = max((x1 - x0) * share, 3)
            body.append(f'<g><title>{esc(label)}: {pct_text if share < 1 else "all"} of the parameters train</title>'
                        f'{rect(x0, y, w, h, color, rx=3)}</g>')
            if share < 1:
                body.append(t(x0 + w + 10, y + h * 0.72, f"{pct_text} trains", s, INK, mono=True))
            else:
                body.append(t(x0 + 12, y + h * 0.72, "every weight trains", s, core.BG, weight=600))
            y += h + s * 1.3
            for ln in core.wrap_text(detail, x1 - x0, s):
                body.append(t(x0, y, ln, s, SUB))
                y += s * 1.35
        y += s * 0.4
        marks, y = note(x0, y, "Each bar is one model's own parameters; the bars are not on one scale.", x1 - x0, size, DIM)
        body.append(marks)
        defs = (f'<pattern id="{sid}-frozen" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
                f'<path d="M0 0V8" stroke="{DIM}" stroke-width="1.2" stroke-opacity="0.55"/></pattern>')
        desc = ("Three bars, each the parameters of one family's starting checkpoint, filled where they train. π0.5: every "
                f"weight, a full fine-tune. Isaac 0.5: the action expert only, {num(i_part)} of {num(i_all)} billion "
                f"parameters, {rows[1][4]}. FLUX 3 Action: LoRA adapters and the action layers, about {int(f_part * 1000)} "
                f"million of {num(f_all)} billion, {rows[2][4]}.")
        return core.svg(sid, size, y + pad, title, desc, body, defs)

    caption = ("What trains when each family is fine-tuned, as the settings saved with the checkpoints give it "
               "(<code>Parameters trained</code> and <code>Method</code> in <code>hyper</code>): every weight of π0.5; "
               "only the action expert of Isaac 0.5, the part that turns what the model sees into joint targets; LoRA "
               "adapters and the action layers of FLUX 3 Action. The filled part is the share of that model's own "
               "parameters that trains; the π0.5 count is not in the data, so its bar is simply full.")
    return Drawn(core.static_body(Panel("all", title, draw(core.wide(760)), draw(PHONE))), caption, title)


# ── 3. Two models' settings side by side ──────────────────────────────────────────────────
# FLUX names two settings differently; the training record sets them beside the π0.5 ones
# ("Peak learning rate" (FLUX: "Learning rate"); FLUX "has a Schedule row in Optimiser instead").
ALIAS = {"Learning rate": "Peak learning rate", "Schedule": "Shape"}


def settings_table(ex: dict[str, dict]) -> tuple[list[str], list[str], dict[str, dict[str, str]], list[str]]:
    """The models with a saved config, the settings that differ between any two of them, every
    model's value of each, and the settings with one value wherever they are recorded."""
    names = [n for n, m in ex.items() if m["hyper_source"] == "the train_config.json saved with the checkpoint"]
    order, values = [], {}
    for n in names:
        for g in ex[n]["hyper"]:
            for r in g["rows"]:
                key = ALIAS.get(r[0], r[0])
                if key not in order:
                    order.append(key)
                assert n not in values.get(key, {}), f"{n}: two settings named {key}"
                values.setdefault(key, {})[n] = r[1]
    shown = [k for k in order if len(set(values[k].values())) > 1]
    same = [k for k in order if k not in shown]
    return names, shown, values, same


@figure(3, "models", "settings", ["experiments.json", TRAINING])
def settings_compare(data: core.Data) -> Drawn:
    says(data, TRAINING, 'The "Batch size" and "Peak learning rate" (FLUX: "Learning rate") rows of `hyper`')
    says(data, TRAINING, 'FLUX has a "Schedule" row in "Optimiser" instead')
    ex = experiments(data)
    names, shown, values, same = settings_table(ex)
    assert len(names) == 11 and "Pretzel One" not in names
    ids = {n: ex[n]["id"] for n in names}
    fid = "fig-settings"
    a0, b0 = "Plain Bagel", "Mango Pudding"
    missing = "not among its settings"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        lh = s * (1.22 if wide else 1.3)
        if wide:   # values close together: the reader sees the shaded rows and the pickers at once
            lx, ax, bx, mx = pad, 270, 730, 715
            aw = bw = 430
            head_y = pad + s
        else:
            lx, ax = pad, pad
            mx = size.w / 2
            aw = bw = (size.w - 2 * pad - 30) / 2
            bx = pad + aw + 30
            head_y = pad + s
        # Headings: the two picked models, as layers.
        body.append(t(lx, head_y, "Setting" if wide else "", s, SUB))
        for n in names:
            c = family_color(ex[n]["fam"])
            for key, x, w, default in (("a", ax, aw, a0), ("b", bx, bw, b0)):
                lines = core.wrap_text(n, w, s)
                marks = "".join(t(x, head_y + j * lh, ln, s, c, weight=650) for j, ln in enumerate(lines))
                body.append(core.layer(key, ids[n], marks, n == default))
        heads = max(len(core.wrap_text(n, aw, s)) for n in names)
        y = head_y + (lh * heads + s * 0.55 if wide else lh * 2 + s * 0.4)
        body.append(line(pad, y - s * 0.9, size.w - pad, y - s * 0.9, LINE, 1))
        bands = {}   # setting -> (top, height)
        cols = {(key, n): [] for key in "ab" for n in names}   # each model's column is one layer
        for k in shown:
            top = y - s * 1.05
            if not wide:
                body.append(t(lx, y, k, s, SUB, weight=600))
                y += lh
            per = {n: wrap_any(values[k].get(n, missing), aw, s) for n in names}
            n_lines = max(len(v) for v in per.values())
            for n in names:
                v = values[k].get(n)
                color, italic = (INK, False) if v is not None else (DIM, True)
                for key, x in (("a", ax), ("b", bx)):
                    cols[(key, n)].extend(t(x, y + j * lh, ln, s, color, italic=italic) for j, ln in enumerate(per[n]))
            if wide:
                for j, ln in enumerate(core.wrap_text(k, ax - lx - 20, s)):
                    body.append(t(lx, y + j * lh, ln, s, SUB))
                n_lines = max(n_lines, len(core.wrap_text(k, ax - lx - 20, s)))
            y += n_lines * lh + s * (0.32 if wide else 0.55)
            bands[k] = (top, y - s * 1.05 - top)
            body.append(line(pad, y - s * 1.05, size.w - pad, y - s * 1.05, LINE, 1, ' stroke-opacity="0.6"'))
        for (key, n), marks in cols.items():
            body.append(core.layer(key, ids[n], "".join(marks), n == (a0 if key == "a" else b0)))
        # The marks of a difference: one group per pair of models, inside the layer of the first.
        diff_groups = []
        for na in names:
            inner = []
            for nb in names:
                if na == nb:
                    continue
                differ = [k for k in shown if values[k].get(na) != values[k].get(nb)]
                d = "".join(f"M{pad - 6:.1f} {bands[k][0]:.1f}h{size.w - 2 * pad + 12:.1f}v{bands[k][1]:.1f}"
                            f"h{-(size.w - 2 * pad + 12):.1f}z" for k in differ)
                glyphs = "".join(f'<use href="#{sid}-ne" x="{mx:.0f}" y="{bands[k][0] + s * 1.15 + (lh if not wide else 0):.0f}"/>'
                                 for k in differ)
                marks = f'<path d="{d}" fill="{INK}" fill-opacity="0.07"/>{glyphs}' if differ else ""
                inner.append(core.layer("b", ids[nb], marks, nb == b0))
            diff_groups.append(core.layer("a", ids[na], "".join(inner), na == a0))
        body.insert(0, "".join(diff_groups))
        y += s * 0.2
        note_text = ("≠ marks a setting whose value differs between the two models; a setting one model's config does "
                     "not have reads “not among its settings”.")
        for ln in ([] if wide else core.wrap_text(note_text, size.w - 2 * pad, s)):   # the caption says it
            body.append(t(pad, y, ln, s, DIM))
            y += lh
        desc = (f"Two columns of settings, one per picked model, for the {len(shown)} settings that differ between at least "
                f"two of the {len(names)} models with a saved config: {', '.join(shown)}. A shaded row with ≠ differs "
                f"between the two picked models. Opens on {a0} beside {b0}.")
        ne = f'<symbol id="{sid}-ne" overflow="visible">{t(0, 0, "≠", s * 1.1, INK, "middle", 700)}</symbol>'
        height = y - s * 1.25 + pad * 0.7 if wide else y + pad * 0.6   # wide: just under the last row's band
        return core.svg(sid, size, height, "Two models' settings side by side", desc, body, ne)

    # No colour dot: without it each row of eleven names takes two lines of buttons, not three; the
    # drawing names each picked model in its family's colour.
    options = [Option(ids[n], n) for n in names]
    rows = [Row("a", "Model", options), Row("b", "Compare with", options)]
    differ = lambda na, nb: [k for k in shown if values[k].get(na) != values[k].get(nb)]
    takeaways = []
    d1 = differ("Plain Bagel", "Mango Pudding")
    if premise(d1 == ["Starting weights", "Peak learning rate"],
               "Plain Bagel and Mango Pudding differ only in their starting weights and peak learning rate"):
        takeaways.append(Takeaway("Same data, two starts",
                                  "They differ in start and peak rate.",
                                  {"a": ids["Plain Bagel"], "b": ids["Mango Pudding"]}, []))
    d2 = differ("Isaac 0.5 Expert", "Isaac Apple")
    if premise(d2 == ["Decay steps", "Steps", "Passes over the data", "Cameras"],
               "the two Isaac models differ only in decay steps, steps, passes and cameras"):
        takeaways.append(Takeaway("Two cameras against five",
                                  "Cameras and length.", {"a": ids["Isaac 0.5 Expert"], "b": ids["Isaac Apple"]}, []))
    d3 = differ("Plain Bagel", "Isaac 0.5 Expert")
    if premise(len(d3) > 0.7 * len(shown) and {"Parameters trained", "Cameras", "Action chunk"} <= set(d3),
               "most settings differ between Plain Bagel and Isaac 0.5 Expert"):
        takeaways.append(Takeaway("Across families", "Most settings differ.",
                                  {"a": ids["Plain Bagel"], "b": ids["Isaac 0.5 Expert"]}, []))
    body = core.explorer_body(fid, rows, [Panel("all", "Two models' settings", draw(WIDE), draw(PHONE))],
                              {"a": ids[a0], "b": ids[b0]}, "all", takeaways=takeaways)
    fams = lambda k: {ex[n]["fam"] for n in values[k]}
    low = lambda k: k if k.startswith("EMA") else k[0].lower() + k[1:]
    every = [f"{low(k)} ({next(iter(values[k].values()))})" for k in same if len(values[k]) == len(names)]
    left = [f"{' and '.join(every)} in all eleven"]
    for fam_set, what in (({"pi05", "isaac"}, "of the π0.5 and Isaac models"), ({"pi05"}, "of the π0.5 models"),
                          ({"isaac"}, "of the Isaac models"), ({"flux"}, "of the FLUX models")):
        ks = [low(k) for k in same if len(values[k]) < len(names) and fams(k) == fam_set]
        if ks:
            left.append(f"the {', '.join(ks)} {what}")
    assert sum(1 for k in same) == len(every) + sum(len([k for k in same if len(values[k]) < len(names) and fams(k) == f])
                                                    for f in ({"pi05", "isaac"}, {"pi05"}, {"isaac"}, {"flux"}))
    caption = ("The settings saved with the eleven checkpoints whose config was kept (<code>hyper</code>); Pretzel One "
               "and Pretzel Two are left out. Rows where the two picked models differ are shaded and marked ≠. FLUX's "
               "learning rate and schedule stand in the rows of the peak learning rate and the shape. Not drawn, with one "
               f"value wherever recorded: {'; '.join(left)}.")
    return Drawn(body, caption, "Two models' settings side by side")


# ── 4. How long each model trained ─────────────────────────────────────────────────────────
@figure(4, "models", "length", ["registry.json"])
def run_length(data: core.Data) -> Drawn:
    models = registry(data)
    order = [n for n, _d, _p in flatten(TREE)]
    fid = "fig-length"
    measures = [("steps", "Steps", lambda m: m["steps"], lambda v: grouped(v)),
                ("passes", "Passes over the data", lambda m: m["passes"], lambda v: num(v)),
                ("frames", "Frames trained on", lambda m: m["frames"], lambda v: grouped(v))]

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        label_w = 230 if wide else 0
        x0 = pad + label_w
        x1 = size.w - pad - (120 if wide else 90)
        y = pad
        row_h = s * 1.75 if wide else s * 2.9
        for name in order:
            m = models[name]
            color = family_color(m["fam"])
            if wide:
                yb = y + s * 0.3
                body.append(t(pad, yb + s * 0.9, name, s, color, weight=600))
            else:
                body.append(t(pad, y + s * 0.95, name, s, color, weight=600))
                yb = y + s * 1.35
            for key, _label, get, fmt in measures:
                top = max(get(x) or 0 for x in models.values())
                v = get(m)
                if v is None:
                    marks = t(x0, yb + s * 0.85, "not recorded", s, DIM, italic=True)
                else:
                    w = max((x1 - x0) * v / top, 2)
                    extra = " (Mango Lassi's)" if key == "steps" and m["hours"] is None and m["base"].startswith("Mango Lassi") else ""
                    marks = (f'<g><title>{esc(name)}: {fmt(v)} {_label.lower()}</title>'
                             f'{rect(x0, yb, w, s * 1.05, color, rx=2)}</g>'
                             + t(x0 + w + 8, yb + s * 0.88, fmt(v) + extra, s, INK, mono=True))
                body.append(core.layer("measure", key, marks, key == "steps"))
            y += row_h
        marks, y = note(pad, y + s * 0.9, "Passes = steps × batch size ÷ frames, as the data records it.", size.w - 2 * pad, size, DIM)
        body.append(marks)
        desc = "; ".join(f"{n}: {grouped(models[n]['steps'])} steps, "
                         f"{num(models[n]['passes']) if models[n]['passes'] is not None else 'no recorded'} passes, "
                         f"{grouped(models[n]['frames'])} frames" for n in order)
        return core.svg(sid, size, y + pad * 0.6, "How long each model trained", f"One bar per model. {desc}.", body)

    rows = [Row("measure", "Show", [Option(k, label) for k, label, _g, _f in measures])]
    by_passes = sorted((m for m in models.values() if m["passes"] is not None), key=lambda m: -m["passes"])
    takeaways = []
    if premise([m["name"] for m in by_passes[:2]] == ["Sweet Corn", "Mango Rice"],
               "Sweet Corn and Mango Rice made the most passes over their data"):
        smallest = min(models.values(), key=lambda m: m["frames"])
        takeaways.append(Takeaway("Most passes",
                                  f"Sweet Corn {num(by_passes[0]['passes'])} times, Mango Rice {num(by_passes[1]['passes'])}"
                                  + ("; Sweet Corn's copy is the smallest." if premise(
                                      smallest["name"] == "Sweet Corn", "Sweet Corn's training copy is the smallest") else "."),
                                  {"measure": "passes"}, []))
    lassi = models["Mango Lassi"]
    if premise(lassi["passes"] < 1, "Mango Lassi made less than one pass over the 220"):
        takeaways.append(Takeaway("Under one pass", f"Mango Lassi: {num(lassi['passes'])} passes over the 220.",
                                  {"measure": "passes"}, []))
    body = core.explorer_body(fid, rows, [Panel("all", "How long each model trained", draw(WIDE), draw(PHONE))],
                              {"measure": "steps"}, "all", takeaways=takeaways)
    caption = ("How long each model trained, from the model registry: its optimiser steps, its passes over the data and "
               "the frames of its training copy. Pick what to show. Mango Sorbet and Mango Chutney did not train; their "
               "steps are Mango Lassi's. The passes of Pretzel One and Pretzel Two are not recorded. The colour names the "
               "family: blue π0.5, violet Isaac 0.5, orange FLUX 3 Action.")
    return Drawn(body, caption, "How long each model trained")


# ── 5. October: each run fixed the last one's failure ─────────────────────────────────────
# (name, when it trained, what it showed: the record's own words, asserted; the change to the next run)
OCTOBER = [
    ("Spicy Chicken", "15 to 16 October", "froze at home",
     "At the start of every demonstration the operator, standing at the leader arm, was in the wrist camera's view, "
     "and the policy learned that as its cue to move.",
     "start frames swapped for views with nobody near the arm"),
    ("Pretzel One", "19 October, 16:09 to step 361", "left home, let go too early",
     "It left home at once and grasped the right vial, but let go too early: the trim cut every demonstration at the "
     "first slight loosening of the gripper over the hole, before the vial was pushed in, so it learned to loosen over "
     "the rack and stop.",
     "trimmed at the real let-go"),
    ("Pretzel Two", "19 October, 17:34 to 18:04", "left home; slot 3 whatever the digit",
     "Over the day, destinations landed at slot 3 whatever the digit.",
     "a new run from the base on a cleaned copy, one sentence per move"),
    ("Mango Rice", "19 October 19:05 to 20 October 06:41", "left home; reach followed the source, never the destination",
     "it leaves home at all 12 checkpoints; its reach follows the source slot named in the command; it never follows "
     "the destination slot.", None),
]


@figure(5, "models", "october", ["registry.json", MODELS])
def october_chain(data: core.Data) -> Drawn:
    models = registry(data)
    for name, when, _short, said, _next in OCTOBER:
        says(data, MODELS, said)
    says(data, MODELS, "**How it was trained:** 15 to 16 October")
    says(data, MODELS, "started on 19 October at 16:09 and stopped at step 361")
    says(data, MODELS, "17:34 to 18:04 on 19 October")
    says(data, MODELS, "started from `lerobot/pi05_base` on 19 October at 19:05")
    says(data, MODELS, "it ran to 20 October 06:41")
    assert [parent_of(models[n], set(models)) for n, *_ in OCTOBER] == [None, "Spicy Chicken", "Spicy Chicken", None]
    fid = "fig-october"
    color = family_color("pi05")
    ids = {n: models[n]["id"] for n, *_ in OCTOBER}

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        mid = f"{sid}-arrow"
        body = []
        x0 = pad
        x1 = 520 if wide else size.w - pad
        y = pad
        for i, (name, _when, short, _said, change) in enumerate(OCTOBER):
            lines = core.wrap_text(short, x1 - x0 - 32, s)
            h = s * 3.0 + len(lines) * s * 1.35
            m = models[name]
            marks = [box(x0, y, x1 - x0, h, color if name == "Mango Rice" else LINE, core.BG, 2),
                     t(x0 + 16, y + s * 1.6, name, s * 1.05, color, weight=650)]
            for j, ln in enumerate(lines):
                marks.append(t(x0 + 16, y + s * 3.0 + j * s * 1.35, ln, s, INK))
            body.append(core.clickable("".join(marks), {"run": m["id"]}, f"Show what {name} showed"))
            body.append(core.layer("run", m["id"], picked_ring(x0, y, x1 - x0, h), name == "Spicy Chicken"))
            y += h
            if change:
                gap = s * 1.5 + len(core.wrap_text(change, x1 - x0 - 70, s)) * s * 1.35
                body.append(arrow(x0 + 34, y + 4, x0 + 34, y + gap - 6, mid))
                for j, ln in enumerate(core.wrap_text(change, x1 - x0 - 70, s)):
                    body.append(t(x0 + 60, y + s * 1.45 + j * s * 1.35, ln, s, SUB))
                y += gap
        chain_bottom = y
        if wide:
            cx, cy, cw = 560, pad, size.w - pad - 560
            body.append(line(540, pad, 540, chain_bottom, LINE, 1))
        else:
            body.append(line(pad, chain_bottom + s * 0.6, size.w - pad, chain_bottom + s * 0.6, LINE, 1))
            cx, cy, cw = pad, chain_bottom + s * 1.8, size.w - 2 * pad
        bottom = chain_bottom
        for name, when, _short, said, change in OCTOBER:
            m = models[name]
            out = [t(cx, cy + size.head * 0.9, name, size.head * 1.1, color, weight=650)]
            yy = cy + size.head * 0.9 + s * 1.9
            items = [("Trained", when), ("Started from", m["base"]), ("Trained on", m["data"]),
                     ("Length", f"{grouped(m['steps'])} steps over {grouped(m['frames'])} frames"),
                     ("What it showed", said[0].upper() + said[1:])]
            if change:
                items.append(("What came next", change[0].upper() + change[1:]))
            marks, yy = card_facts(cx, yy, cw, items, size, 170)
            out.extend(marks)
            body.append(core.layer("run", m["id"], "".join(out), name == "Spicy Chicken"))
            bottom = max(bottom, yy)
        desc = " Then ".join(f"{n}, trained {w}: {sh}" + (f"; next, {c}" if c else "") for n, w, sh, _s, c in OCTOBER) + "."
        return core.svg(sid, size, bottom + pad * 0.6, "The October π0.5 runs in order", desc, body, arrow_marker(mid))

    rows = [Row("run", "Run", [Option(ids[n], n, color=color) for n, *_ in OCTOBER])]
    body = core.explorer_body(fid, rows, [Panel("all", "The October π0.5 runs", draw(WIDE), draw(PHONE))],
                              {"run": ids["Spicy Chicken"]}, "all")
    caption = ("The October π0.5 runs in order, each box what the run showed and each arrow what the next run changed. "
               "Pick a run, or click or press Enter on its box, to see when it trained, what it started from and saw, and "
               "what it showed, in the record's words. The frames and steps are the model registry's.")
    return Drawn(body, caption, "The October π0.5 runs in order")


# ── 6. Every October rollout ───────────────────────────────────────────────────────────────
def run_rows(data: core.Data, names: list[str]) -> list[dict]:
    rows = {r["key"]: r for r in data.json("results.json")["rows"]}
    models = registry(data)
    return [rows[k] for n in names for k in models[n]["rows"]]


def squares_chart(fid: str, size: Size, runs: list[dict], title: str, label_w: float, color_of, desc_extra: str = "",
                  layers: dict | None = None) -> str:
    """One row of squares per run, one square per rollout; `layers` maps a run key to (row key, value, on)."""
    wide = size.variant == "wide"
    s, pad = size.label, size.pad
    sid = f"{fid}-{size.variant}"
    body = []
    leg, y = stage_legend(SUB, short=not wide).draw(size, pad)
    body.append(leg)
    q, gap = (20, 5) if wide else (17, 4)
    x_sq = pad + (label_w if wide else 0)
    x_end = size.w - pad - (90 if wide else 0)
    y += s * 0.6
    for r in runs:
        color = color_of(r)
        y += s * 1.2
        label = f"{r['name']} · {r['short'].replace('ema', 'EMA')}"
        marks = []
        if wide:
            marks.append(t(pad, y + q * 0.75, label, s, color, weight=600))
            sq, h = squares(x_sq, y, x_end, r["stages"], color, q, gap, f"{r['label']}: ")
            marks.append(sq)
            marks.append(t(size.w - pad, y + q * 0.75, f"{r['released']} of {r['rollouts']}", s, INK, "end", mono=True))
            y += max(h, q)
        else:
            marks.append(t(pad, y + s * 0.3, label, s, color, weight=600))
            marks.append(t(size.w - pad, y + s * 0.3, f"{r['released']} of {r['rollouts']}", s, INK, "end", mono=True))
            y += s * 0.9
            sq, h = squares(x_sq, y, x_end, r["stages"], color, q, gap, f"{r['label']}: ")
            marks.append(sq)
            y += h
        group = "".join(marks)
        if layers and r["key"] in layers:
            key, value, on = layers[r["key"]]
            group = core.layer(key, value, group, on)
        body.append(group)
    y += s * 0.8
    marks, y = note(pad, y + s * 0.6, "The number at the end of a row: in the asked slot, of the run's scored rollouts.",
                    size.w - 2 * pad, size, DIM)
    body.append(marks)
    desc = "; ".join(f"{r['label']}: {r['rollouts']} rollouts, {r['released']} in the asked slot, {r['stages']['carried']} "
                     f"picked up but not in it, {r['stages']['no_grasp']} never picked up" for r in runs) + "." + desc_extra
    return core.svg(sid, size, y + pad * 0.4, title, desc, body)


@figure(6, "models", "october-rollouts", ["registry.json", "results.json"])
def october_rollouts(data: core.Data) -> Drawn:
    runs = run_rows(data, [n for n, *_ in OCTOBER])
    for r in runs:
        assert sum(r["stages"].values()) == r["rollouts"]
    title = "Every scored rollout of the October π0.5 runs, one square each"
    color = family_color("pi05")
    panel = Panel("all", title, *(squares_chart("fig-october-rollouts", sz, runs, title, 330, lambda r: color)
                                  for sz in (WIDE, PHONE)))
    total = sum(r["rollouts"] for r in runs)
    slot = sum(r["released"] for r in runs)
    caption = (f"The {total} scored rollouts of the four October runs, one square per rollout, by run, checkpoint and "
               "mode: solid in the asked slot, tinted picked up but not in it, outlined never picked up. Sync and RTC are "
               "the two ways a chunk of actions is run; Mango Rice never lifted the vial in RTC. "
               f"{slot} of the {total} ended in the asked slot.")
    return Drawn(core.static_body(panel), caption, title)


@claim(PAGE, "{} of the {} October rollouts ended in the asked slot", ["registry.json", "results.json"])
def _october_slot(data):
    runs = run_rows(data, [n for n, *_ in OCTOBER])
    return sum(r["released"] for r in runs), sum(r["rollouts"] for r in runs)


# ── 7. The scale the November fine-tunes inherited ────────────────────────────────────────
@figure(7, "models", "ranges", [MODELS])
def ranges(data: core.Data) -> Drawn:
    says(data, MODELS, "the normalisation files give wrist_flex q99 43.20 and gripper q99 37.38 for Mango Rice, 31.52 and "
                       "50.81 for Mango Lassi, and 43.20 and 37.38 for this variant")
    says(data, MODELS, "Its normalisation files give gripper q99 37.38 and wrist_flex q99 31.52")
    joints = [("gripper", [("Mango Rice, and set back", 37.38, "ok"), ("Mango Lassi, after the merge", 50.81, "bad")]),
              ("wrist_flex", [("Mango Rice, and set back", 43.20, "ok"), ("Mango Lassi, after the merge", 31.52, "bad")])]
    title = "The top of the range that scales two joints, before and after the datasets merged"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"fig-ranges-{size.variant}"
        body = []
        marks, y = note(pad, pad + s, "q99, the 99th percentile that scales the joint, in degrees", size.w - 2 * pad, size)
        body.append(marks)
        y -= s * 1.4
        x0 = pad + (330 if wide else 0)
        x1 = size.w - pad - 90
        top = 55.0
        for joint, bars in joints:
            y += s * 2.4
            body.append(t(pad, y, joint, s, INK, weight=600, mono=True))
            if not wide:
                y += s * 0.4
            for label, v, kind in bars:
                if wide:
                    y += s * 0.4
                    body.append(t(pad + 20, y + s * 0.95, label, s, SUB))
                else:
                    y += s * 1.4
                    body.append(t(pad, y, label, s, SUB))
                    y += s * 0.4
                w = (x1 - x0) * v / top
                fill = family_color("pi05") if kind == "ok" else ALERT
                body.append(rect(x0, y, w, s * 1.2, fill, rx=2))
                body.append(t(x0 + w + 8, y + s * 1.0, f"{v:.2f}°", s, fill, weight=600, mono=True))
                y += s * 1.4
        y += s * 1.2
        marks, y = note(pad, y, "Red: the value the merge wrote; a fine-tune from Mango Rice kept Mango Rice's scale.",
                        size.w - 2 * pad, size, DIM)
        body.append(marks)
        desc = ("The gripper's q99 was 37.38° in Mango Rice's data and 50.81° in Mango Lassi's after the datasets merged; "
                "wrist_flex's was 43.20° and 31.52°. Mango Sorbet set both back, Mango Chutney only the gripper.")
        return core.svg(sid, size, y + pad * 0.5, title, desc, body)

    caption = ("The 99th percentile (q99) that scales the gripper and the wrist pitch, as the normalisation files give it: "
               "Mango Rice's own, which Mango Sorbet's patch set back, and Mango Lassi's after the merge. Mango Chutney "
               "set back only the gripper and kept wrist_flex at 31.52°. Red marks the problem value, blue the π0.5 "
               "family's own scale.")
    return Drawn(core.static_body(Panel("all", title, draw(core.wide(680)), draw(PHONE))), caption, title)


# ── 8. How the November models ended ─────────────────────────────────────────────────────
NOVEMBER = ["Mango Lassi", "Mango Sorbet", "Mango Chutney", "Mango Pudding", "Plain Bagel"]


@figure(8, "models", "november", ["registry.json", "results.json"])
def november_stages(data: core.Data) -> Drawn:
    runs = run_rows(data, NOVEMBER)
    assert [r["name"] for r in runs] == NOVEMBER, "each November model has one run"
    fid = "fig-november"
    color = family_color("pi05")
    top = max(r["rollouts"] for r in runs)

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        leg, y = stage_legend(SUB, short=not wide).draw(size, pad)
        body.append(leg)
        x0 = pad + (220 if wide else 0)
        x1 = size.w - pad - (170 if wide else 0)
        for r in runs:
            st = r["stages"]
            y += s * (1.6 if wide else 1.4)
            text = f"{st['released']} in · {st['carried']} not · {st['no_grasp']} never"
            if wide:
                body.append(t(pad, y + s * 1.0, r["name"], s, color, weight=600))
                yb = y
            else:
                body.append(t(pad, y + s * 0.6, r["name"], s, color, weight=600))
                body.append(t(size.w - pad, y + s * 0.6, f"n = {r['rollouts']}", s, SUB, "end", mono=True))
                yb = y + s * 1.2
            h = s * 1.35
            for key, scale in (("counts", r["rollouts"] / top), ("shares", 1.0)):
                bar = stage_bar(x0, yb, (x1 - x0) * scale, h, st, r["rollouts"], color)
                parts = [f'<g><title>{esc(r["label"])}: {st["released"]} of {r["rollouts"]} in the asked slot, '
                         f'{st["carried"]} picked up but not in it, {st["no_grasp"]} never picked up</title>{bar}</g>']
                if key == "shares":
                    parts.append(t(x0 + (x1 - x0) * st["released"] / r["rollouts"] / 2, yb + h * 0.75,
                                   f"{core.pct(st['released'] / r['rollouts'])}", s, core.BG, "middle", 600, mono=True)
                                 if st["released"] / r["rollouts"] >= 0.12 else "")
                body.append(core.layer("show", key, "".join(parts), key == "counts"))
            body.append(core.highlight(f"m-{r['model']}", pad - 6, y - s * 0.75, size.w - 2 * pad + 12,
                                       (yb + h + s * 0.3) - (y - s * 0.75)))
            if wide:
                body.append(t(size.w - pad, yb + s * 1.0, f"{r['released']} of {r['rollouts']}", s, INK, "end", mono=True))
                y = yb + h
            else:
                y = yb + h + s * 0.2
                body.append(t(pad, y + s * 1.0, text, s, SUB))
                y += s * 1.2
        y += s * 0.6
        marks, y = note(pad, y + s * 0.6, "Counts: each bar as long as the model's rollouts. Shares: every bar full width.",
                        size.w - 2 * pad, size, DIM)
        body.append(marks)
        desc = "; ".join(f"{r['name']}: {r['rollouts']} rollouts, {r['stages']['released']} in the asked slot, "
                         f"{r['stages']['carried']} picked up but not in it, {r['stages']['no_grasp']} never picked up"
                         for r in runs) + "."
        return core.svg(sid, size, y + pad * 0.4, "How the five November models' rollouts ended", desc, body)

    by = {r["name"]: r for r in runs}
    lassi, bagel = by["Mango Lassi"], by["Plain Bagel"]
    takeaways = []
    if premise(lassi["stages"]["no_grasp"] > lassi["stages"]["released"],
               "Mango Lassi never picked the vial up more often than it placed it"):
        takeaways.append(Takeaway("Lost the grasp", f"Mango Lassi: {lassi['stages']['no_grasp']} of {lassi['rollouts']} never "
                                  f"picked up, {lassi['released']} in the slot.",
                                  {"show": "counts"}, [f"m-{lassi['model']}"]))
    if premise(bagel["released"] * 2 > bagel["rollouts"], "Plain Bagel put the vial in the asked slot in over half"):
        takeaways.append(Takeaway("Followed the command", f"Plain Bagel: {bagel['released']} of {bagel['rollouts']} in the "
                                  "asked slot.",
                                  {"show": "shares"}, [f"m-{bagel['model']}"]))
    rows = [Row("show", "Show", [Option("counts", "Counts"), Option("shares", "Shares")])]
    body = core.explorer_body(fid, rows, [Panel("all", "How the November models' rollouts ended", draw(WIDE), draw(PHONE))],
                              {"show": "counts"}, "all", takeaways=takeaways)
    caption = ("Every scored rollout of the five November π0.5 models by how it ended: solid in the asked slot, tinted "
               "picked up but not in it, outlined never picked up. <i>Counts</i> draws each bar as long as its rollouts, "
               "<i>Shares</i> every bar at full width. The data counts every recorded rollout of 3 s or more, so Mango "
               "Lassi has 37 here where the 4 Nov Lab note numbers 35 moves; the note's 14 grasp failures are among these "
               "16.")
    assert (lassi["rollouts"], lassi["stages"]["no_grasp"]) == (37, 16), "the caption gives Mango Lassi's 37 and 16"
    return Drawn(body, caption, "How the five November models' rollouts ended")


# ── 9. The two Isaac models, slot by slot ─────────────────────────────────────────────────
ISAAC = [("isaac-expert-21000-sync", "Isaac 0.5 Expert"), ("isaac-apple-26000-sync", "Isaac Apple")]
GROUPS = {"record": [("slots 1, 3 and 6", "136", "trained"), ("slot 2", "2", "held"), ("slots 4 and 5", "45", "held")],
          "each": [(f"slot {n}", n, "held" if n in "245" else "trained") for n in "123456"]}


def by_number(row: dict, numbers: str) -> tuple[int, int]:
    """In the asked slot and asked, over both racks' slots with these numbers."""
    by = row["by_destination"]
    got = [by[f"{rack}{n}"] for rack in "LR" for n in numbers if f"{rack}{n}" in by]
    return sum(g["released"] for g in got), sum(g["rollouts"] for g in got)


def isaac_wide(size: Size, grouping: str, runs: list, sid: str, pid: str, color: str, body: list, y: float) -> str:
    """The two Isaac models by the slot asked for, on a wide drawing: a group's heading beside its first
    bar, so that slot by slot the six groups and the buttons fit on one screen. The caption says what a bar is."""
    import results
    s, pad = size.label, size.pad
    head = lambda label: label[0].upper() + label[1:]
    nx = pad + max(text_width(head(lb), s, weight=650) for g in GROUPS.values() for lb, _n, _k in g) + 24
    x0 = nx + max(text_width(name, s) for _r, name in runs) + 24
    x1 = size.w - pad - 110
    y += s * 0.4
    for label, numbers, kind in GROUPS[grouping]:
        y += s * 0.55
        top = y
        for j, (r, name) in enumerate(runs):
            k, n = by_number(r, numbers)
            if j == 0:
                body.append(t(pad, y + s * 0.95, head(label), s, INK, weight=650))
            elif kind != "trained":
                body.append(t(pad, y + s * 0.95, "held out", s, SUB))
            body.append(t(nx, y + s * 0.95, name, s, SUB))
            w = max((x1 - x0) * k / n, 2)
            body.append(rect(x0, y, x1 - x0, s * 1.15, "none", LINE, 1, rx=2))
            body.append(f'<g><title>{esc(name)}, {esc(label)}: {k} of {n} in the asked slot</title>'
                        f'{results.slot_bar(kind, x0, y, w, s * 1.15, color, pid)}</g>')
            body.append(t(x1 + 10, y + s * 0.95, f"{k} of {n}", s, INK, mono=True))
            y += s * 1.5
        mark = {"45": "s45", "4": "s45", "5": "s45", "2": "s2"}.get(numbers)
        if numbers in ("1", "3"):
            mark = "diff"
        if mark:
            body.append(core.highlight(mark, pad - 8, top - s * 0.45, size.w - 2 * pad + 16, y - top + s * 0.25))
    desc = "; ".join(f"{name}, {label}: {'{} of {}'.format(*by_number(r, numbers))}" for label, numbers, _k in GROUPS[grouping]
                     for r, name in runs) + "."
    return core.svg(sid, size, y + pad * 0.6, "The two Isaac models by the slot asked for", desc, body,
                    defs=core.hatch(pid, color))


@figure(9, "models", "isaac", ["results.json", MODELS])
def isaac_slots(data: core.Data) -> Drawn:
    import results
    rows = {r["key"]: r for r in data.json("results.json")["rows"]}
    runs = [(rows[k], n) for k, n in ISAAC]
    # The record's grouping, word for word.
    says(data, MODELS, "In the asked slot in 20 of 42; to slots 1, 3 and 6: 11 of 12; to slot 2: 9 of 10; to slots 4 and 5: 0 of 20")
    says(data, MODELS, "In the asked slot in 17 of 42, against 20; to slots 1, 3 and 6: 8 of 12; to slot 2: 9 of 10; to slots 4 and 5: 0 of 20")
    assert [by_number(r, g) for r, _n in runs for _l, g, _k in GROUPS["record"]] == [(11, 12), (9, 10), (0, 20), (8, 12), (9, 10), (0, 20)]
    for r, _n in runs:
        assert set(r["by_destination"]) == set(results.RACK_SLOTS), "the Isaac tests asked for every rack slot and no bin"
    fid = "fig-isaac"
    color = family_color("isaac")

    def draw(size: Size, grouping: str) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{grouping}-{size.variant}"
        pid = f"{sid}-hatch"
        body = []
        leg, y = Legend(results.legend(color, pid).items[:2]).draw(size, pad)   # every slot was tried
        body.append(leg)
        if wide:
            return isaac_wide(size, grouping, runs, sid, pid, color, body, y)
        x0 = pad + (330 if wide else 0)
        x1 = size.w - pad - (110 if wide else 100)
        for label, numbers, kind in GROUPS[grouping]:
            y += s * 1.7
            top = y - s * 1.1
            body.append(t(pad, y, label[0].upper() + label[1:] + ("" if kind == "trained" else ", held out"), s, INK, weight=650))
            for r, name in runs:
                k, n = by_number(r, numbers)
                if wide:
                    y += s * 0.55
                    body.append(t(pad + 20, y + s * 0.95, name, s, SUB))
                else:
                    y += s * 1.45
                    body.append(t(pad, y, name, s, SUB))
                    y += s * 0.35
                w = max((x1 - x0) * k / n, 2)
                body.append(rect(x0, y, x1 - x0, s * 1.15, "none", LINE, 1, rx=2))
                body.append(f'<g><title>{esc(name)}, {esc(label)}: {k} of {n} in the asked slot</title>'
                            f'{results.slot_bar(kind, x0, y, w, s * 1.15, color, pid)}</g>')
                body.append(t(x1 + 10, y + s * 0.95, f"{k} of {n}", s, INK, mono=True))
                y += s * 1.35
            mark = {"45": "s45", "4": "s45", "5": "s45", "2": "s2"}.get(numbers)
            if numbers in ("1", "3"):
                mark = "diff"
            if mark:
                body.append(core.highlight(mark, pad - 8, top - s * 0.3, size.w - 2 * pad + 16, y - top + s * 0.5))
        y += s * 0.8
        marks, y = note(pad, y + s * 0.4, "Each bar: the share of the rollouts asked for those slots, on both racks, that "
                        "ended in the asked slot.", size.w - 2 * pad, size, DIM)
        body.append(marks)
        desc = "; ".join(f"{name}, {label}: {'{} of {}'.format(*by_number(r, numbers))}" for label, numbers, _k in GROUPS[grouping]
                         for r, name in runs) + "."
        return core.svg(sid, size, y + pad * 0.4, "The two Isaac models by the slot asked for", desc, body,
                        defs=core.hatch(pid, color))

    panels = [Panel(g, title, draw(WIDE, g), draw(PHONE, g)) for g, title in
              (("record", "Grouped as the record groups them"), ("each", "Slot by slot"))]
    rows_ = [Row("group", "Slots", [Option("record", "1, 3, 6 · 2 · 4, 5"), Option("each", "Slot by slot")])]
    e3, a3 = by_number(rows[ISAAC[0][0]], "3"), by_number(rows[ISAAC[1][0]], "3")
    e1, a1 = by_number(rows[ISAAC[0][0]], "1"), by_number(rows[ISAAC[1][0]], "1")
    takeaways = [Takeaway("Never at slots 4 and 5", "Neither model, on either rack.", {"group": "record"}, ["s45"]),
                 Takeaway("Slot 2 is held out and works", "Both: 9 times in 10.", {"group": "record"}, ["s2"])]
    assert by_number(rows[ISAAC[0][0]], "2") == by_number(rows[ISAAC[1][0]], "2") == (9, 10)
    if premise(e1[0] - a1[0] == 1 and e3[0] - a3[0] == 2, "the three moves the two models differ on are one at slot 1 and two at slot 3"):
        takeaways.append(Takeaway("Where the two differ", "Isaac Apple: one less at 1, two at 3.",
                                  {"group": "each"}, ["diff"]))
    body = core.explorer_body(fid, rows_, panels, {"group": "record"}, "{group}", takeaways=takeaways)
    caption = ("The 42 moves both Isaac models ran, by the slot number asked for, on both racks together: the share that "
               "ended in the asked slot, solid for the trained slots 1, 3 and 6, hatched for the held-out slots 2, 4 and 5. "
               "<i>1, 3, 6 · 2 · 4, 5</i> groups them as the record does; <i>Slot by slot</i> splits them. Asked for slot "
               "4 or 5, Isaac 0.5 Expert's vial went to slot 3 fifteen times and slot 4 five times; Isaac Apple's to slot 3 "
               "twelve times, slot 2 four times and slot 4 twice, and twice it never picked the vial up. Both models are "
               "violet, the Isaac 0.5 family, and named on every bar.")
    says(data, MODELS, "slot 3 twelve times, slot 2 four times, slot 4 twice in place of the asked 5, and twice never picked up")
    says(data, MODELS, "(slot 3 fifteen times; slot 4 five times:")
    return Drawn(body, caption, "The two Isaac models by the slot asked for")


# ── 10. The offline check of the Isaac models ─────────────────────────────────────────────
@figure(10, "models", "isaac-offline", [MODELS, TRAINING])
def isaac_offline(data: core.Data) -> Drawn:
    says(data, TRAINING, "2.83° at 26,000 and 2.94° at 13,000, against 2.79° for Isaac 0.5 Expert's 21,000 and 5.2° for "
                         "holding still; gripper direction right 19 times in 21 for all three")
    says(data, MODELS, "against 5.2° for holding still and 8.4° for the checkpoint before this training")
    bars = [("Isaac 0.5 Expert · 21k", 2.79, "isaac"), ("Isaac Apple · 26k", 2.83, "isaac"), ("Isaac Apple · 13k", 2.94, "isaac"),
            ("holding still", 5.2, None), ("Perceptron's checkpoint, before training", 8.4, None)]
    title = "How far the predicted next second is from the demonstration, per joint"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"fig-isaac-offline-{size.variant}"
        body = []
        marks, y = note(pad, pad + s, "Mean error per joint over the next second, in degrees; lower is closer", size.w - 2 * pad, size)
        body.append(marks)
        x0 = pad + (420 if wide else 0)
        x1 = size.w - pad - 80
        for label, v, fam in bars:
            c = family_color(fam) if fam else DIM
            if wide:
                y += s * 0.6
                body.append(t(pad, y + s * 0.95, label, s, c if fam else SUB, weight=600 if fam else 400))
            else:
                y += s * 0.9
                body.append(t(pad, y + s * 0.4, label, s, c if fam else SUB, weight=600 if fam else 400))
                y += s * 0.8
            w = (x1 - x0) * v / 9
            body.append(rect(x0, y, w, s * 1.15, c, rx=2))
            body.append(t(x0 + w + 8, y + s * 0.95, f"{v:g}°", s, INK, mono=True))
            y += s * 1.5
        y += s * 0.6
        marks, y = note(pad, y + s * 0.4, "The checkpoint before training was scored in Isaac 0.5 Expert's own check; the "
                        "others in the run of 4 December.", size.w - 2 * pad, size, DIM)
        body.append(marks)
        desc = "; ".join(f"{label}: {v:g}°" for label, v, _f in bars) + "."
        return core.svg(sid, size, y + pad * 0.4, title, desc, body)

    caption = ("The offline check of the two Isaac models on the 8 demonstrations set aside for it: how far, on average per "
               "joint, the predicted next second is from what the demonstration did. Both models are about equally close, "
               "and both far closer than holding still or the checkpoint before training; the gripper opened or closed the "
               "right way 19 times in 21 for all three checkpoints. Violet is the Isaac 0.5 family, grey the two baselines.")
    return Drawn(core.static_body(Panel("all", title, draw(core.wide(800)), draw(PHONE))), caption, title)


# ── 11. Why FLUX cannot read the destination ──────────────────────────────────────────────
@figure(11, "models", "flux", ["models.json", MODELS])
def flux_cells(data: core.Data) -> Drawn:
    says(data, MODELS, "a rack of six slots covers about two of the 8 by 8 cells FLUX divides its picture into")
    says(data, MODELS, "ran at 15.5 Hz against a 30 Hz target (`src/data/models.json`: 15.46 Hz")
    rate = next(r["rate_hz"] for r in data.json("models.json")["rows"] if r["id"] == "flux-ws100")
    assert rate == 15.46
    color = family_color("flux")
    title = "A rack of six slots covers about two of FLUX's 8 by 8 picture cells"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"fig-flux-{size.variant}"
        body = [core.schematic(size)]
        g = 320 if wide else size.w - 2 * pad - 40
        gx, gy = pad, pad + s * 1.8
        c = g / 8
        for i in range(9):
            body.append(line(gx + i * c, gy, gx + i * c, gy + g, LINE, 1.5))
            body.append(line(gx, gy + i * c, gx + g, gy + i * c, LINE, 1.5))
        rx, ry = gx + 3 * c, gy + 4 * c
        body.append(rect(rx, ry, 2 * c, c, color, color, 2.5, extra=' fill-opacity="0.2"'))
        for j in range(6):
            body.append(f'<circle cx="{rx + c * 0.2 + j * (1.6 * c / 5):.1f}" cy="{ry + c / 2:.1f}" r="{c * 0.1:.1f}" fill="{INK}"/>')
        if wide:
            tx = gx + g + 40
            body.append(t(tx, gy + s, "the picture FLUX sees,", s, SUB))
            body.append(t(tx, gy + s * 2.4, "divided into 8 × 8 cells", s, SUB))
            body.append(t(tx, ry + c * 0.2, "one rack of six slots:", s, color, weight=600))
            body.append(t(tx, ry + c * 0.2 + s * 1.4, "about two cells, so six slot numbers", s, color, weight=600))
            body.append(t(tx, ry + c * 0.2 + s * 2.8, "share two cells", s, color, weight=600))
            body.append(line(rx + 2 * c + 4, ry + c / 2, tx - 8, ry + c * 0.2, color, 2))
            y = gy + g + s * 2.4
        else:
            y = gy + g + s * 1.6
            for ln in core.wrap_text("The picture, 8 × 8 cells; one rack of six slots covers about two of them.", size.w - 2 * pad, s):
                body.append(t(pad, y, ln, s, color, weight=600))
                y += s * 1.35
            y += s * 0.8
        body.append(t(pad, y, "On the arm, actions a second", s, SUB))
        y += s * 0.7
        bx1 = size.w - pad - (40 if wide else 10)
        scale = (bx1 - pad) / 32
        body.append(rect(pad, y, rate * scale, s * 1.4, color, rx=2))
        body.append(t(pad + rate * scale + 8, y + s * 1.1, f"{num(rate)}", s, INK, mono=True))
        tx30 = pad + 30 * scale
        body.append(line(tx30, y - s * 0.4, tx30, y + s * 2.0, SUB, 2, ' stroke-dasharray="6 5"'))
        body.append(t(tx30, y + s * 3.1, "target 30", s, SUB, "end"))
        y += s * 3.6
        desc = ("A schematic: the picture FLUX 3 Action sees, divided into 8 by 8 cells, with one rack of six slots covering "
                f"about two cells. Below, Crispy Falafel ran {num(rate)} actions a second on the arm against a target of 30.")
        return core.svg(sid, size, y + pad * 0.4, title, desc, body)

    caption = ("Why FLUX 3 Action reads the source slot but not the destination, as <code>models.yaml</code> gives it: the "
               "model divides its picture into 8 by 8 cells, and a rack of six slots covers about two of them. A schematic, "
               "not a capture of the picture. Below, the rate on the arm of Crispy Falafel's one logged session, "
               "<code>rate_hz</code> in <code>src/data/models.json</code>, against the 30 a second the arm is driven at.")
    return Drawn(core.static_body(Panel("all", title, draw(core.wide(800)), draw(PHONE))), caption, title)


# ── 12. Crispy Falafel, checkpoint by checkpoint ──────────────────────────────────────────
@figure(12, "models", "flux-checkpoints", ["registry.json", "results.json"])
def flux_checkpoints(data: core.Data) -> Drawn:
    runs = run_rows(data, ["Crispy Falafel"])
    color = family_color("flux")
    fid = "fig-flux-checkpoints"
    choices = [("raw", "Raw weights", [r for r in runs if not r["ema"]]),
               ("ema", "EMA weights", [r for r in runs if r["ema"]]),
               ("both", "Both", sorted(runs, key=lambda r: (r["step"], r["ema"])))]
    panels = [Panel(k, f"Crispy Falafel, {label.lower()}", *(squares_chart(f"{fid}-{k}", sz, rs, f"Crispy Falafel's rollouts, "
                                                                           f"{label.lower()}", 330, lambda r: color)
                                                             for sz in (WIDE, PHONE))) for k, label, rs in choices]
    ema = [r for r in runs if r["ema"]]
    raw30 = next(r for r in runs if r["step"] == 30000 and not r["ema"])
    ema30 = next(r for r in ema if r["step"] == 30000)
    takeaways = []
    if premise(raw30["released"] == 1 and ema30["released"] == 0 and all(r["released"] == 0 for r in runs if r["step"] < 30000),
               "Crispy Falafel's only rollout in the asked slot is at 30k with the raw weights"):
        takeaways.append(Takeaway("One in the asked slot", f"The only rollout in the asked slot is at 30k with the raw "
                                  f"weights, {raw30['released']} of {raw30['rollouts']}; before 30k none was picked up.",
                                  {"weights": "raw"}, []))
    assert all(r["stages"]["no_grasp"] == r["rollouts"] for r in runs if r["step"] < 30000)
    rows = [Row("weights", "Weights", [Option(k, label) for k, label, _r in choices])]
    body = core.explorer_body(fid, rows, panels, {"weights": "both"}, "{weights}", takeaways=takeaways)
    caption = ("Every scored rollout of Crispy Falafel, one square each, at each checkpoint tested: solid in the asked slot, "
               "tinted picked up but not in it, outlined never picked up. The EMA weights are a running average of the "
               "weights, saved beside them; pick <i>Raw weights</i> or <i>EMA weights</i> to see one kind. Its learning rate "
               "is constant, so every checkpoint is a finished model.")
    return Drawn(body, caption, "Crispy Falafel's rollouts, checkpoint by checkpoint")


# ── 13. The policies before October, and those planned or considered ──────────────────────
ERA = {"paper": "August 2026", "planned": "planned", "considered": "considered"}
FIELDS = [("trained", "What trained"), ("data", "Data"), ("steps", "Steps"), ("time", "Training time"),
          ("memory", "Memory"), ("robot", "On the robot"), ("verdict", "Outcome")]


@figure(13, "models", "earlier", ["models.json"])
def earlier(data: core.Data) -> Drawn:
    rows = [r for r in data.json("models.json")["rows"] if r["era"] in ERA]
    rows.sort(key=lambda r: list(ERA).index(r["era"]))
    assert [r["id"] for r in rows] == ["pi05-v5", "pi0", "groot", "act", "molmoact2", "lingbot"]
    fid = "fig-earlier"

    def value(r, key):
        v = r.get(key)
        if key == "robot" and v:
            return f"{v['rollouts']} rollouts, {v['complete']} complete"
        return v

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        x1 = 520 if wide else size.w - pad
        y = pad + s * 0.9
        body.append(t(pad, y, "Recorded:", s, SUB))
        body.append(t(x1, y, "one dot per field", s, DIM, "end"))
        y += s * 0.6
        for r in rows:
            top = y + s * 0.5
            name_y = top + s * 1.1
            marks = [rect(pad - 6, top, x1 - pad + 6, s * 3.0, "transparent"),
                     t(pad, name_y, r["name"], s, INK, weight=650)]
            fit(r["name"], x1 - pad, s, 650)
            sub_y = name_y + s * 1.35
            marks.append(t(pad, sub_y, ERA[r["era"]], s, SUB))
            dx = x1 - len(FIELDS) * s * 1.1
            for i, (key, label) in enumerate(FIELDS):
                cx = dx + i * s * 1.1 + s * 0.45
                filled = value(r, key) is not None
                marks.append(f'<circle cx="{cx:.1f}" cy="{sub_y - s * 0.35:.1f}" r="{s * 0.36:.1f}" '
                             f'fill="{ACCENT if filled else "none"}" stroke="{ACCENT if filled else DIM}" stroke-width="1.5">'
                             f'<title>{esc(label)}: {"recorded" if filled else "not stated"}</title></circle>')
            body.append(core.clickable("".join(marks), {"policy": r["id"]}, f"Show what is recorded of {r['name']}"))
            body.append(core.layer("policy", r["id"], picked_ring(pad - 6, top, x1 - pad + 6, s * 3.0, 6), r["id"] == "pi05-v5"))
            y = top + s * 3.0
        list_bottom = y + s * 0.6
        if wide:
            cx, cy, cw = 560, pad, size.w - pad - 560
            body.append(line(540, pad, 540, list_bottom, LINE, 1))
        else:
            body.append(line(pad, list_bottom, size.w - pad, list_bottom, LINE, 1))
            cx, cy, cw = pad, list_bottom + s * 1.4, size.w - 2 * pad
        bottom = list_bottom
        for r in rows:
            out = [t(cx, cy + size.head * 0.9, r["name"], size.head * 1.05, INK, weight=650)]
            yy = cy + size.head * 0.9 + s * 1.9
            items = [(label, value(r, key) if value(r, key) is not None else "not stated") for key, label in FIELDS]
            items.append(("Source", r["source"]))
            marks, yy = card_facts(cx, yy, cw, items, size, 150)
            out.extend(marks)
            body.append(core.layer("policy", r["id"], "".join(out), r["id"] == "pi05-v5"))
            bottom = max(bottom, yy)
        desc = ("The four policies of the August work and the two models planned or considered, each with one dot per "
                "field the data records. " + "; ".join(
                    f"{r['name']}, {ERA[r['era']]}: " + ", ".join(f"{lbl.lower()} {value(r, k)}" for k, lbl in FIELDS
                                                                   if value(r, k) is not None) for r in rows) + ".")
        return core.svg(sid, size, bottom + pad * 0.6, "What is recorded of the earlier, planned and considered policies",
                        desc, body)

    rows_ = [Row("policy", "Policy", [Option(r["id"], r["name"].split(" (")[0]) for r in rows])]
    counts = {r["id"]: sum(value(r, k) is not None for k, _l in FIELDS) for r in rows}
    takeaways = []
    robot = [r for r in rows if r.get("robot")]
    if premise([r["id"] for r in robot] == ["pi05-v5"], "only the frozen-backbone π0.5 has a robot result"):
        v = robot[0]["robot"]
        takeaways.append(Takeaway("The one deployed", f"π0.5, frozen backbone: {v['rollouts']} rollouts, {v['complete']} "
                                  "complete.", {"policy": "pi05-v5"}, []))
    if premise(counts["act"] == 1 and rows[3]["verdict"] is not None, "ACT has only its outcome recorded"):
        takeaways.append(Takeaway("Almost nothing recorded", "ACT: only its outcome, a motion baseline.",
                                  {"policy": "act"}, []))
    body = core.explorer_body(fid, rows_, [Panel("all", "Earlier, planned and considered policies", draw(WIDE), draw(PHONE))],
                              {"policy": "pi05-v5"}, "all", takeaways=takeaways)
    caption = ("The four policies of the August work on the Jetson Thor rig and the two models planned or considered, as "
               "<code>src/data/models.json</code> records them. The dots beside each name are its seven fields, in the "
               "order of the card: filled where the data records a value, empty where it is not stated. Pick a policy, or "
               "click or press Enter on it, to read what is recorded and where it comes from. The August values were typed "
               "in from the August report and the project notes, which are not in this repository.")
    return Drawn(body, caption, "What is recorded of the earlier, planned and considered policies")


# ── The page's sentences that state a number of the data ──────────────────────────────────
@claim(PAGE, "Plain Bagel, with {}, has the most scored rollouts", ["registry.json"])
def _most_rollouts(data):
    models = registry(data)
    most = max(models.values(), key=lambda m: m["rollouts"])
    assert most["name"] == "Plain Bagel", "the page names Plain Bagel as the model with the most rollouts"
    return (most["rollouts"],)


@claim(PAGE, "put the vial in the asked slot in {} of {} moves, against {} for Isaac 0.5 Expert", ["results.json"])
def _apple_against_expert(data):
    rows = {r["key"]: r for r in data.json("results.json")["rows"]}
    apple, expert = rows["isaac-apple-26000-sync"], rows["isaac-expert-21000-sync"]
    return apple["released"], apple["rollouts"], expert["released"]


@claim(PAGE, "Isaac 0.5 Expert put the vial in the asked slot {} times and Isaac Apple, the same recipe on all five cameras, "
             "{} times", ["results.json"])
def _isaac_lead(data):
    rows = {r["key"]: r for r in data.json("results.json")["rows"]}
    return rows["isaac-expert-21000-sync"]["released"], rows["isaac-apple-26000-sync"]["released"]


@claim(PAGE, "put the vial in the asked slot in {} of {} rollouts at 30,000 steps, and ran at {} actions a second against 30",
       ["results.json", "models.json"])
def _flux_lead(data):
    r = {x["key"]: x for x in data.json("results.json")["rows"]}["crispy-falafel-30000-sync"]
    rate = next(x["rate_hz"] for x in data.json("models.json")["rows"] if x["id"] == "flux-ws100")
    return r["released"], r["rollouts"], num(round(rate, 1))


@claim(PAGE, "Sweet Corn and Mango Rice went over their data most often, {} and {} times, and Mango Lassi least", ["registry.json"])
def _passes(data):
    ms = sorted((m for m in registry(data).values() if m["passes"] is not None), key=lambda m: -m["passes"])
    lassi = next(m for m in ms if m["name"] == "Mango Lassi")
    assert [m["name"] for m in ms[:2]] == ["Sweet Corn", "Mango Rice"] and ms[-1]["passes"] == lassi["passes"], \
        "the page says Mango Lassi made the fewest passes (Mango Sorbet and Mango Chutney are its weights)"
    return num(ms[0]["passes"]), num(ms[1]["passes"])
