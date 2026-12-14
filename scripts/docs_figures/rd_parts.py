"""Drawing parts shared by the figures of the Task and rig and Demonstrations pages (task_rig.py, demos.py).

Registers no figure. What is here draws the marks these two pages repeat: the table with its
two racks and the bin, a slot split into its two roles, a card of facts beside a pick, a day
axis, and short bars with their numbers.
"""
from __future__ import annotations

import datetime as dt
import re

import core
import overview
from core import DIM, INK, LINE, SUB, WIDE, Size, esc, line, rect, t, text_width
from mt_parts import ACCENT, ALERT, PHONE, picked_ring

RIG = overview.RIG
DEMOS = overview.DEMOS
RESULTS = overview.RESULTS
NOTE_9NOV = "docs/experiments/2026-11-09-a16000-arm-test/a16000-arm-test.md"
says = overview.says

SLOTS = [f"{r}{n}" for r in "LR" for n in range(1, 7)]
PLACES = SLOTS[:6] + ["bin"] + SLOTS[6:]          # the drawing order: left rack, bin, right rack
RACK = {"L": "left rack", "R": "right rack"}


def place_name(p: str) -> str:
    return "the bin" if p == "bin" else f"slot {p[1]} of the {RACK[p[0]]}"


def held_lists(data: core.Data) -> tuple[list[str], list[str]]:
    """The held-out sources and destinations, the same in the 100 and the 220."""
    w = data.json("ws220.json")
    o = data.json("october.json")["coverage"]
    assert w["slots"] == SLOTS and o["slots"] == SLOTS, "the slot list changed"
    assert w["heldout_sources"] == o["heldout_sources"] and w["heldout_destinations"] == o["heldout_destinations"]
    return w["heldout_sources"], w["heldout_destinations"]


def record_table(data: core.Data, path: str, heading: str) -> list[list[str]]:
    """The first Markdown table under a `## heading` of a record, as rows of cells (header row first)."""
    text = data.text(path)
    part = text.split(f"\n## {heading}\n", 1)[1]
    rows = []
    for ln in part.splitlines():
        if ln.startswith("|"):
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if not all(set(c) <= set("-: ") for c in cells):
                rows.append(cells)
        elif rows:
            break
    return rows


def plain(md: str) -> str:
    """A record's cell as drawing text: no code ticks, no link targets, no emphasis."""
    md = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", md)
    return md.replace("`", "").replace("**", "")


# ── The table: two racks of six slots and the bin ─────────────────────────────────────────
def table_layout(size: Size, y: float, wide_hole: float = 52, phone_hole: float = 44) -> tuple[dict, dict, float]:
    """Slot centres and the bin's box: side by side on a wide drawing, stacked on a phone.

    Returns ({slot: (cx, cy, r)}, {"bin": (x, y, w, h), "L"/"R": rack box}, the y below)."""
    wide = size.variant == "wide"
    s = size.label
    hole = wide_hole if wide else phone_hole
    gap = 16 if wide else 12
    rack_w, rack_h = 6 * hole + 7 * gap, hole + 2 * gap
    boxes, centres = {}, {}
    if wide:
        bin_w = 120
        total = 2 * rack_w + bin_w + 2 * 44
        lx = (size.w - total) / 2
        boxes["L"] = (lx, y, rack_w, rack_h)
        boxes["bin"] = (lx + rack_w + 44, y, bin_w, rack_h)
        boxes["R"] = (lx + rack_w + 44 + bin_w + 44, y, rack_w, rack_h)
        bottom = y + rack_h + s * 1.9
    else:
        lx = (size.w - rack_w) / 2
        boxes["L"] = (lx, y + s * 1.3, rack_w, rack_h)
        by = y + s * 1.3 + rack_h + s * 1.7
        boxes["bin"] = ((size.w - 110) / 2, by, 110, hole + 8)
        ry = by + hole + 8 + s * 2.6
        boxes["R"] = (lx, ry, rack_w, rack_h)
        bottom = ry + rack_h + s * 1.9
    for side in "LR":
        rx, ry, _w, h = boxes[side]
        for n in range(1, 7):
            centres[f"{side}{n}"] = (rx + gap + hole / 2 + (n - 1) * (hole + gap), ry + h / 2, hole / 2)
    return centres, boxes, bottom


def draw_table_frame(size: Size, boxes: dict) -> list[str]:
    """The racks' and the bin's outlines and names."""
    s = size.label
    out = []
    for side in "LR":
        rx, ry, w, h = boxes[side]
        out.append(rect(rx, ry, w, h, core.BG, LINE, 1.5, rx=10))
        if size.variant == "wide":
            out.append(t(rx + w / 2, ry - s * 0.6, RACK[side], s, SUB, "middle"))
        else:
            out.append(t(rx, ry - s * 0.5, RACK[side], s, SUB))
    bx, by, bw, bh = boxes["bin"]
    out.append(rect(bx, by, bw, bh, core.BG, SUB, 1.5, rx=10, extra=' stroke-dasharray="6 4"'))
    return out


def half_disc(cx: float, cy: float, r: float, side: str, trained: bool, color: str, pid: str) -> str:
    """The left (as a source) or right (as a destination) half of a slot: solid when trained,
    hatched with a dashed edge when held out."""
    sweep = 0 if side == "left" else 1
    d = f"M{cx:.1f} {cy - r:.1f}A{r:.1f} {r:.1f} 0 0 {sweep} {cx:.1f} {cy + r:.1f}Z"
    if trained:
        return f'<path d="{d}" fill="{color}"/>'
    return f'<path d="{d}" fill="url(#{pid})" stroke="{color}" stroke-width="1.6" stroke-dasharray="4 3"/>'


def slot_disc(cx, cy, r, src_trained: bool, dst_trained: bool, color: str, pid: str) -> str:
    return (half_disc(cx, cy, r, "left", src_trained, color, pid) + half_disc(cx, cy, r, "right", dst_trained, color, pid)
            + line(cx, cy - r, cx, cy + r, core.PANEL, 2))


def ring(cx, cy, r, color=INK, dashed=False, sw=3.0) -> str:
    dash = ' stroke-dasharray="6 4"' if dashed else ""
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" stroke="{color}" stroke-width="{sw:g}"{dash}/>'


# ── Cards, bars and axes ───────────────────────────────────────────────────────────────────
def lines(x: float, y: float, text: str, width: float, size: Size, color: str = INK, weight: int = 400,
          step: float = 1.35, mono: bool = False) -> tuple[str, float]:
    """A wrapped sentence from y (the first baseline); returns the marks and the next baseline."""
    s = size.label
    out = []
    # The width estimate of core.text_width runs a little short on digits; wrap with a margin.
    for part in core.wrap_text(text, width - s * 0.9, s * (1.08 if mono else 1.0)):
        out.append(t(x, y, part, s, color, weight=weight, mono=mono))
        y += s * step
    return "".join(out), y


def bullets(x: float, y: float, items: list[str], width: float, size: Size, color: str = INK) -> tuple[str, float]:
    """Sentences one under another, each after a short dash."""
    s = size.label
    out = []
    for item in items:
        out.append(t(x, y, "–", s, DIM))
        marks, y = lines(x + s * 1.0, y, item, width - s * 1.0, size, color)
        out.append(marks)
        y += s * 0.3
    return "".join(out), y


def hbar(x: float, y: float, w_full: float, h: float, value: float, top: float, color: str, label: str,
         size: Size, title: str = "") -> str:
    """A bar of `value` on a scale to `top`, its number after it."""
    w = w_full * value / top if top else 0
    bar = rect(x, y, max(w, 2 if value else 0), h, color, rx=2) if value else line(x, y, x, y + h, DIM, 2)
    num = t(x + max(w, 2) + 8, y + h * 0.8, label, size.label, INK, mono=True)
    body = bar + num
    return f"<g><title>{esc(title)}</title>{body}</g>" if title else body


class Days:
    """A day axis from `start` to `end`, mapped onto x0..x1."""

    def __init__(self, start: dt.date, end: dt.date, x0: float, x1: float):
        self.start, self.end, self.x0, self.x1 = start, end, x0, x1

    def x(self, d: dt.date) -> float:
        span = (self.end - self.start).days
        return self.x0 + (self.x1 - self.x0) * (d - self.start).days / span

    def axis(self, y: float, size: Size, ticks: list[dt.date], label_fmt=None, color=SUB) -> str:
        s = size.label
        out = [line(self.x0, y, self.x1, y, LINE, 1.5)]
        for d in ticks:
            x = self.x(d)
            out.append(line(x, y, x, y + 6, LINE, 1.5))
            lab = label_fmt(d) if label_fmt else f"{d.day} {d.strftime('%b')}"
            out.append(t(x, y + s * 1.35, lab, s, color, "middle"))
        return "".join(out)


def day(s: str) -> dt.date:
    return dt.date.fromisoformat(s)


def short_day(d: dt.date) -> str:
    return f"{d.day} {d.strftime('%b')}"


def legend_box(kind: str, color: str, pid: str):
    """A legend swatch: solid, hatched or a dashed outline."""
    def sw(x, base, s):
        if kind == "solid":
            return rect(x + s * 0.1, base - s * 0.85, s * 1.1, s * 0.95, color, rx=2)
        if kind == "hatched":
            return rect(x + s * 0.1, base - s * 0.85, s * 1.1, s * 0.95, f"url(#{pid})", color, 1.4, rx=2,
                        extra=' stroke-dasharray="4 3"')
        return rect(x + s * 0.1, base - s * 0.85, s * 1.1, s * 0.95, "none", DIM, 1.4, rx=2, extra=' stroke-dasharray="3 3"')
    return sw


__all__ = ["ACCENT", "ALERT", "Days", "DEMOS", "NOTE_9NOV", "PHONE", "PLACES", "RACK", "RESULTS", "RIG", "SLOTS", "bullets",
           "day", "draw_table_frame", "half_disc", "hbar", "held_lists", "legend_box", "lines", "picked_ring", "place_name",
           "plain", "record_table", "ring", "says", "short_day", "slot_disc", "table_layout"]
