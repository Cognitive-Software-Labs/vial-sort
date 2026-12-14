"""Drawing parts shared by the figures of the Models and Training pages (models.py, training.py).

Registers no figure. Kept apart from core.py, which is shared by every page: what is here
draws the marks these two pages repeat, such as the three outcome stages of a rollout, a
card of facts beside a picked model, a clickable box in a chain and an arrow.
"""
from __future__ import annotations

import core
from core import DIM, INK, LINE, SUB, WIDE, Legend, Size, esc, line, rect, t, text_width

ACCENT = core.P.accent
ALERT = core.P.alert

# The phone drawing of these pages' figures. In the chapter reader a 390 px phone leaves the
# figure 262 px, not the 306 px core.PHONE assumes, so its 16-unit labels render at 10 px; 18
# units in 420 render at 11.2 px there.
PHONE = core.Size("phone", 420, 18, 20, 14)

# The three outcome stages of a rollout, in the order a bar stacks them (results.json `stages`).
STAGES = (("released", "in the asked slot"), ("carried", "picked up, not in the asked slot"),
          ("no_grasp", "never picked it up"))


def family_key(family: str) -> str:
    """registry.json writes the FLUX family as "flux3"; every other file and core.MEANINGS as "flux"."""
    return "flux" if family == "flux3" else family


def stage_mark(kind: str, x: float, y: float, w: float, h: float, color: str, rx: float = 2) -> str:
    """A stage as the model explorer draws it: solid in the slot, tinted when picked up, an outline when never."""
    if kind == "released":
        return rect(x, y, w, h, color, rx=rx)
    if kind == "carried":
        return rect(x + 0.75, y + 0.75, w - 1.5, h - 1.5, color, color, 1.5, rx=rx, extra=' fill-opacity="0.32"')
    return rect(x + 0.75, y + 0.75, w - 1.5, h - 1.5, "none", color, 1.5, rx=rx)


def stage_legend(color: str, short: bool = False) -> Legend:
    def swatch(kind):
        return lambda x, base, s: stage_mark(kind, x + s * 0.2, base - s * 0.82, s * 0.9, s * 0.9, color)
    labels = {"released": "in the asked slot", "carried": "picked up, not in it" if short else "picked up, not in the asked slot",
              "no_grasp": "never picked it up"}
    return Legend([(swatch(k), labels[k]) for k, _ in STAGES])


def stage_bar(x: float, y: float, w: float, h: float, stages: dict, n: int, color: str) -> str:
    """One stacked bar of a run's rollouts, `w` wide for all `n`, in the order of STAGES."""
    out, cx = [], x
    for kind, _label in STAGES:
        k = stages.get(kind, 0)
        if not k:
            continue
        seg = w * k / n
        out.append(stage_mark(kind, cx, y, seg, h, color, rx=1.5))
        cx += seg
    return "".join(out)


def squares(x0: float, y0: float, x1: float, stages: dict, color: str, q: float, gap: float, title: str = "") -> tuple[str, float]:
    """One square per rollout, wrapped to the width; returns the marks and the height they take."""
    per_line = max(1, int((x1 - x0 + gap) // (q + gap)))
    out, i = [], 0
    for kind, label in STAGES:
        k = stages.get(kind, 0)
        if not k:
            continue
        marks = []
        for _ in range(k):
            marks.append(stage_mark(kind, x0 + (i % per_line) * (q + gap), y0 + (i // per_line) * (q + gap), q, q, color))
            i += 1
        out.append(f'<g><title>{esc(title)}{k} {label}</title>{"".join(marks)}</g>')
    rows = max(1, -(-i // per_line))
    return "".join(out), rows * (q + gap) - gap


def arrow_marker(mid: str, color: str = SUB) -> str:
    return (f'<marker id="{mid}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" '
            f'orient="auto"><path d="M0 0L10 5L0 10z" fill="{color}"/></marker>')


def arrow(x1: float, y1: float, x2: float, y2: float, mid: str, color: str = SUB, sw: float = 2.5) -> str:
    return (f'<path d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}" stroke="{color}" stroke-width="{sw:g}" fill="none" '
            f'marker-end="url(#{mid})"/>')


def facts(x: float, y: float, w: float, items: list[tuple[str, str]], size: Size, label_w: float | None = None) -> tuple[str, float]:
    """Labelled facts, one under another: the label in grey, the value wrapped beside it on a wide
    drawing and under it on a phone. Returns the marks and the y below them."""
    s = size.label
    out = []
    side = size.variant == "wide" and label_w is not None
    for label, value in items:
        if side:
            out.append(t(x, y, label, s, SUB))
            lines = core.wrap_text(value, w - label_w, s)
            for j, ln in enumerate(lines):
                out.append(t(x + label_w, y + j * s * 1.35, ln, s, INK))
            y += max(1, len(lines)) * s * 1.35 + s * 0.45
        else:
            out.append(t(x, y, label, s, SUB))
            y += s * 1.3
            for ln in core.wrap_text(value, w, s):
                out.append(t(x, y, ln, s, INK))
                y += s * 1.3
            y += s * 0.35
    return "".join(out), y


def box(x: float, y: float, w: float, h: float, color: str = LINE, fill: str | None = None, sw: float = 1.5, rx: float = 10) -> str:
    return rect(x, y, w, h, fill or core.BG, color, sw, rx=rx)


def picked_ring(x: float, y: float, w: float, h: float, rx: float = 10) -> str:
    """The ring around the mark that is picked; drawn inside a layer of the pick's row."""
    return rect(x - 4, y - 4, w + 8, h + 8, "none", INK, 2.5, rx=rx + 3)


def wrap_lines(text: str, width: float, size: float) -> list[str]:
    return core.wrap_text(text, width, size) if text else []


def fit(label: str, width: float, size: float, weight: int = 400) -> None:
    assert text_width(label, size, weight=weight) <= width + 1, f"label too wide ({width:.0f}): {label}"


def dim_line(x1, y1, x2, y2):
    return line(x1, y1, x2, y2, LINE, 1)


def note(x: float, y: float, text: str, width: float, size: Size, color: str = SUB) -> tuple[str, float]:
    """A wrapped sentence; returns the marks and the y of the next line."""
    s = size.label
    out = []
    for ln in core.wrap_text(text, width, s):
        out.append(t(x, y, ln, s, color))
        y += s * 1.4
    return "".join(out), y


__all__ = ["ACCENT", "ALERT", "DIM", "PHONE", "STAGES", "arrow", "arrow_marker", "box", "dim_line", "facts", "family_key", "fit",
           "note", "picked_ring", "squares", "stage_bar", "stage_legend", "stage_mark", "wrap_lines"]
