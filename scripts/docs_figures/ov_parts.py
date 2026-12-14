"""Drawing parts of the Overview pages' figures (overview_pages.py, and the upgrades in overview.py).

Registers no figure. The Overview pages collect and link, so most of their figures are one of
three shapes, drawn here once:

- a board of numbered chips in columns, one picked at a time, its card below (`board`);
- a strip of dated dots in lanes, one picked at a time, its card below (`strip`);
- a card: a title and labelled lines, wrapped to its width (`card`).

A chip or a dot is a `core.clickable` that sets the figure's pick row, and its card is a
`core.layer` of that row, so one drawing holds every state. A filter row veils the chips it does
not keep instead of moving them, so a pick never jumps.

Every text a part draws comes from its caller, who takes it from a record (`overview.says`
asserts it word for word) or from src/data.
"""
from __future__ import annotations

import datetime as dt
from dataclasses import dataclass, field

import core
from core import DIM, INK, LINE, SUB, WIDE, Size, esc, line, rect, t, text_width
from mt_parts import PHONE

ACCENT = core.P.accent
ALERT = core.P.alert
PANEL = core.PANEL
BG = core.BG
SIZES = (WIDE, PHONE)   # the phone drawing is the 18-unit one: in the chapter reader a 390 px phone gives it 262 px


def wrap(text: str, width: float, s: float, weight: int = 400) -> list[str]:
    """A sentence in lines no wider than `width`, with a margin for the estimate of core.text_width."""
    k = 1.05 if weight >= 600 else 1.0
    return core.wrap_text(text, width - s * 0.8, s * k) if text else []


def para(x: float, y: float, text: str, width: float, s: float, color: str = INK, weight: int = 400,
         step: float = 1.36, italic: bool = False, mono: bool = False) -> tuple[str, float]:
    """A wrapped sentence from the first baseline `y`; returns its marks and the next baseline."""
    out = []
    for part in wrap(text, width, s, weight):
        out.append(t(x, y, part, s, color, weight=weight, italic=italic, mono=mono))
        y += s * step
    return "".join(out), y


def wrap_after(text: str, first: float, rest: float, s: float) -> list[str]:
    """A sentence in lines whose first is `first` wide and the others `rest`; the first is empty when no word fits."""
    lines, cur, width = [], "", first - s * 0.8
    for w in text.split(" "):
        nxt = f"{cur} {w}" if cur else w
        if text_width(nxt, s) <= width:
            cur = nxt
        elif not cur:          # the first line takes no word: the text starts on the next
            lines.append("")
            cur, width = w, rest - s * 0.8
        else:
            lines.append(cur)
            cur, width = w, rest - s * 0.8
    return lines + ([cur] if cur else [])


def card(x: float, y: float, w: float, title: str, rows: list[tuple[str, str]], size: Size,
         accent: str = ACCENT, kicker: str = "", run_in: bool = False, row_gap: float = 0.35) -> tuple[str, float]:
    """A card: a coloured edge, an optional kicker, a bold title and labelled lines.

    On a wide drawing a line's label stands left of its text; on a phone above it. A card beside a
    drawing (`run_in`, wide only) is too narrow for a column of labels: each label opens its line and
    the text runs on after it. Returns the marks and the y below the card."""
    s = size.label
    wide = size.variant == "wide"
    inner = x + s * 1.1
    iw = w - s * 1.9
    out = []
    yy = y + s * 1.6
    if kicker:
        m, yy = para(inner, yy, kicker, iw, s * 0.95, SUB, 600, step=1.3)
        out.append(m)
        yy += s * 0.2
    m, yy = para(inner, yy, title, iw, size.head, INK, 650, step=1.3)
    out.append(m)
    yy += s * 0.2
    label_w = 230 if wide else 0
    for label, text in rows:
        if not text:
            continue
        if wide and run_in and label:
            lw = text_width(label, s, weight=600) + s * 0.55
            out.append(t(inner, yy, label, s, SUB, weight=600))
            for j, part in enumerate(wrap_after(text, iw - lw, iw, s)):
                if part:
                    out.append(t(inner + (lw if j == 0 else 0), yy, part, s, INK))
                yy += s * 1.36
            yy += s * 0.2
            continue
        if wide and not run_in and label and text_width(label, s) <= label_w - s * 0.8:
            out.append(t(inner, yy, label, s, SUB))
            m, yy = para(inner + label_w, yy, text, iw - label_w, s)
        else:
            if label:
                m, yy = para(inner, yy, label, iw, s, SUB, step=1.3)
                out.append(m)
            m, yy = para(inner, yy, text, iw, s)
        out.append(m)
        yy += s * row_gap
    bottom = yy - s * 0.4
    frame = (rect(x, y, w, bottom - y, BG, LINE, 1.2, rx=10) + rect(x, y, 5, bottom - y, accent, rx=2))
    return frame + "".join(out), bottom


def ring(x: float, y: float, w: float, h: float, rx: float = 10) -> str:
    return rect(x - 4, y - 4, w + 8, h + 8, "none", INK, 2.5, rx=rx + 3)


def badge(cx: float, cy: float, r: float, text: str, fill: str, s: float, hollow: bool = False, dashed: bool = False,
          hatch_id: str = "") -> str:
    """A numbered disc: filled, hollow, hatched or a dashed outline."""
    if hatch_id:
        disc = (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="url(#{hatch_id})" stroke="{fill}" '
                f'stroke-width="1.6" stroke-dasharray="4 3"/>')
        ink = INK
    elif dashed:
        disc = (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{PANEL}" stroke="{DIM}" stroke-width="1.6" '
                f'stroke-dasharray="3 3"/>')
        ink = SUB
    elif hollow:
        disc = f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{PANEL}" stroke="{fill}" stroke-width="2.2"/>'
        ink = INK
    else:
        disc = f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}"/>'
        ink = BG
    num = t(cx, cy + s * 0.33, text, s * 0.9, ink, "middle", 700, mono=True) if text else ""
    return disc + num


# ── A board of chips ───────────────────────────────────────────────────────────────────────
@dataclass
class Chip:
    key: str
    label: str                     # the chip's text, short
    group: str                     # the column it stands in
    title: str                     # its card's title
    rows: list[tuple[str, str]]    # its card's lines
    color: str = ACCENT            # the badge's colour: a family, or the accent
    style: str = "solid"           # solid, hollow, hatched or dashed
    tag: str = ""                  # the value of the filter row that keeps it
    kicker: str = ""               # a short line above the card's title
    number: str = ""               # the badge's text; the chip's place in the board when empty


@dataclass
class Board:
    fid: str
    title: str                     # what the figure shows, for its labelled region
    desc: str                      # its alternative text
    groups: list[tuple[str, str]]  # (key, heading), in the order of the columns
    chips: list[Chip]
    default: str                   # the chip picked at the start
    pick_key: str = "item"
    pick_label: str = "Item"
    filter_key: str = ""           # a single-choice row that veils the chips it does not keep
    filter_label: str = ""
    filters: list[tuple[str, str]] = field(default_factory=list)  # (value, label); the first keeps every chip
    columns_wide: int = 0          # columns on the wide drawing; 0: one per group
    legend: object = None             # a core.Legend, or a function of the hatch id that gives one
    schematic: bool = False
    note: str = ""                 # a sentence under the board, above the card
    side_w: float = 0              # on the wide drawing, the card's width beside the board; 0: the card below
    columns_side: int = 2          # the board's columns when the card stands beside it
    legend_across: bool = False    # beside a card, the legend spans the drawing and the card starts under it

    def numbered(self) -> list[Chip]:
        for i, c in enumerate(self.chips, 1):
            if not c.number:
                c.number = str(i)
        return self.chips


def left_size(size: Size, width: float) -> Size:
    """The part of a wide drawing left of a card beside it, for a legend that wraps within it."""
    return Size(size.variant, int(width + 2 * size.pad), size.label, size.head, size.pad)


def balanced(heights: list[float], ncol: int) -> list[int]:
    """The first group of each column: groups in order, split so that the tallest column is as short as can be."""
    import itertools
    n = len(heights)
    ncol = min(ncol, n)
    best = None
    for cut in itertools.combinations(range(1, n), ncol - 1):
        starts = (0, *cut)
        tallest = max(sum(heights[a:b]) for a, b in zip(starts, (*cut, n)))
        if best is None or tallest < best[0]:
            best = (tallest, list(starts))
    return best[1]


def board_side_svg(b: Board, size: Size) -> str:
    """The wide drawing of a board with its card beside it, top-aligned, so a pick shows without scrolling.

    Chips whose labels are short stand several to a row, all as wide; long ones one to a row."""
    s, pad = size.label, size.pad
    sid = f"{b.fid}-{size.variant}"
    hid = f"{sid}-hatch"
    gap = s * 1.4
    lw = size.w - 2 * pad - gap - b.side_w
    body = []
    y = pad
    if b.legend:
        leg, y = (b.legend(hid) if callable(b.legend) else b.legend).draw(size if b.legend_across else
                                                                           left_size(size, lw), y)
        body.append(leg)
        y += s * 0.4
    card_top = y + s * 0.3 if b.legend and b.legend_across else pad
    if b.schematic:
        body.append(core.schematic(size))
    ncol = b.columns_side
    col_w = (lw - gap * (ncol - 1)) / ncol
    r = s * 0.8
    cgap = s * 0.5            # between chips, across and down
    room = r * 2 + s * 1.5    # the badge and the margins around the label
    natural = max(room + text_width(c.label, s) + s * 0.8 for c in b.chips)
    per_row = max(1, int((col_w + cgap) // (natural + cgap)))
    chip_w = (col_w - cgap * (per_row - 1)) / per_row

    def chip_lines(c: Chip) -> tuple[list[str], float]:
        lines = wrap(c.label, chip_w - room, s)
        assert len(lines) <= 3, f"{b.fid}: chip label too long: {c.label}"
        return lines, max(r * 2 + s * 0.55, s * (0.75 + 1.25 * len(lines)))

    def chip_rows(gkey: str) -> list[list[Chip]]:
        cs = [c for c in b.chips if c.group == gkey]
        return [cs[i:i + per_row] for i in range(0, len(cs), per_row)]

    def head_h(heading: str) -> float:
        return s * 1.1 + len(wrap(heading, col_w, s, 600)) * s * 1.3 - s * 0.6

    def group_h(gkey: str, heading: str) -> float:
        return head_h(heading) + sum(max(chip_lines(c)[1] for c in row) + cgap for row in chip_rows(gkey)) + s * 0.5

    groups = b.groups
    starts = balanced([group_h(*g) for g in groups], ncol)
    col_y = [y] * ncol
    for gi, (gkey, heading) in enumerate(groups):
        ci = max(i for i, st in enumerate(starts) if st <= gi)
        x = pad + ci * (col_w + gap)
        yy = col_y[ci] + s * 1.1
        m, yy = para(x, yy, heading, col_w, s, SUB, 600, step=1.3)
        body.append(m)
        yy -= s * 0.6
        for row in chip_rows(gkey):
            h = max(chip_lines(c)[1] for c in row)
            for k, c in enumerate(row):
                lines, _h = chip_lines(c)
                xc = x + k * (chip_w + cgap)
                cx, cy = xc + s * 0.4 + r, yy + h / 2
                marks = rect(xc, yy, chip_w, h, BG, LINE, 1.2, rx=8)
                marks += badge(cx, cy, r, c.number, c.color, s, hollow=c.style == "hollow", dashed=c.style == "dashed",
                               hatch_id=hid if c.style == "hatched" else "")
                ty = cy + s * 0.35 - (len(lines) - 1) * s * 0.625
                for j, ln in enumerate(lines):
                    marks += t(cx + r + s * 0.6, ty + j * s * 1.25, ln, s, INK)
                body.append(core.clickable(f"<title>{esc(c.title)}</title>{marks}", {b.pick_key: c.key},
                                           f"Show {c.title}"))
                if b.filter_key:
                    for value, _label in b.filters[1:]:
                        if value != c.tag:
                            body.append(core.layer(b.filter_key, value,
                                                   rect(xc - 1, yy - 1, chip_w + 2, h + 2, PANEL, rx=8,
                                                        extra=' fill-opacity="0.72" pointer-events="none"'), False))
                body.append(core.layer(b.pick_key, c.key, ring(xc, yy, chip_w, h, 8), c.key == b.default))
            yy += h + cgap
        col_y[ci] = yy + s * 0.5
    y = max(col_y) - s * 0.5
    if b.note:
        m, y = para(pad, y + s * 0.9, b.note, lw, s, SUB)
        body.append(m)
        y -= s * 0.4
    bottom = y
    cx = pad + lw + gap
    for c in b.chips:
        m, yb = card(cx, card_top, b.side_w, c.title, c.rows, size, accent=c.color, kicker=c.kicker, run_in=True)
        body.append(core.layer(b.pick_key, c.key, m, c.key == b.default))
        bottom = max(bottom, yb)
    return core.svg(sid, size, bottom + pad * 0.8, b.title, b.desc, body, core.hatch(hid, ACCENT))


def board_svg(b: Board, size: Size) -> str:
    wide = size.variant == "wide"
    if wide and b.side_w:
        return board_side_svg(b, size)
    s, pad = size.label, size.pad
    sid = f"{b.fid}-{size.variant}"
    hid = f"{sid}-hatch"
    body = []
    y = pad
    if b.legend:
        leg, y = (b.legend(hid) if callable(b.legend) else b.legend).draw(size, y)
        body.append(leg)
        y += s * 0.6
    if b.schematic:
        body.append(core.schematic(size))
    groups = b.groups
    ncol = (b.columns_wide or len(groups)) if wide else 1
    gap = s * 1.4
    col_w = (size.w - 2 * pad - gap * (ncol - 1)) / ncol
    r = s * 0.86
    chip_pos: dict[str, tuple[float, float, float, float]] = {}
    # Groups fill the columns in order, a new row of columns when they are full.
    top = y
    col_y = [top] * ncol
    for gi, (gkey, heading) in enumerate(groups):
        ci = gi % ncol if wide else 0
        if wide and gi and ci == 0:
            row_top = max(col_y) + s * 0.6
            col_y = [row_top] * ncol
        x = pad + ci * (col_w + gap)
        yy = col_y[ci] + s * 1.1
        m, yy = para(x, yy, heading, col_w, s, SUB, 600)
        body.append(m)
        yy -= s * 0.55
        for c in (c for c in b.chips if c.group == gkey):
            lines = wrap(c.label, col_w - r * 2 - s * 1.6, s)
            assert len(lines) <= 3, f"{b.fid}: chip label too long: {c.label}"
            h = max(r * 2 + s * 0.7, s * (0.9 + 1.32 * len(lines)))
            cx, cy = x + s * 0.4 + r, yy + h / 2
            marks = rect(x, yy, col_w, h, BG, LINE, 1.2, rx=8)
            marks += badge(cx, cy, r, c.number, c.color, s, hollow=c.style == "hollow", dashed=c.style == "dashed",
                           hatch_id=hid if c.style == "hatched" else "")
            ty = cy + s * 0.35 - (len(lines) - 1) * s * 0.66
            for j, ln in enumerate(lines):
                marks += t(cx + r + s * 0.7, ty + j * s * 1.32, ln, s, INK)
            body.append(core.clickable(f"<title>{esc(c.title)}</title>{marks}", {b.pick_key: c.key},
                                       f"Show {c.title}"))
            if b.filter_key:
                for value, _label in b.filters[1:]:
                    if value != c.tag:
                        body.append(core.layer(b.filter_key, value, rect(x - 1, yy - 1, col_w + 2, h + 2, PANEL, rx=8,
                                                                         extra=' fill-opacity="0.72" pointer-events="none"'),
                                               False))
            body.append(core.layer(b.pick_key, c.key, ring(x, yy, col_w, h, 8), c.key == b.default))
            chip_pos[c.key] = (x, yy, col_w, h)
            yy += h + s * 0.5
        col_y[ci] = yy
    y = max(col_y) + s * 0.4
    if b.note:
        m, y = para(pad, y + s * 0.9, b.note, size.w - 2 * pad, s, SUB)
        body.append(m)
        y -= s * 0.4
    body.append(line(pad, y + s * 0.3, size.w - pad, y + s * 0.3, LINE, 1))
    y += s * 1.1
    bottom = y
    for c in b.chips:
        m, yb = card(pad, y, size.w - 2 * pad, c.title, c.rows, size, accent=c.color, kicker=c.kicker)
        body.append(core.layer(b.pick_key, c.key, m, c.key == b.default))
        bottom = max(bottom, yb)
    return core.svg(sid, size, bottom + pad * 0.8, b.title, b.desc, body, core.hatch(hid, ACCENT))


def board_body(b: Board) -> str:
    b.numbered()
    panel = core.Panel("all", b.title, board_svg(b, WIDE), board_svg(b, PHONE))
    rows = []
    state = {b.pick_key: b.default}
    if b.filter_key:
        rows.append(core.Row(b.filter_key, b.filter_label, [core.Option(v, lab) for v, lab in b.filters]))
        state[b.filter_key] = b.filters[0][0]
    rows.append(core.Row(b.pick_key, b.pick_label, [core.Option(c.key, c.number) for c in b.chips]))
    return core.explorer_body(b.fid, rows, [panel], state, "all")


# ── A strip of dated dots ──────────────────────────────────────────────────────────────────
@dataclass
class Dot:
    key: str
    lane: str
    day: dt.date
    title: str                     # its card's title, and what a pointer shows
    rows: list[tuple[str, str]]
    color: str = ACCENT
    style: str = "solid"           # solid, hollow, hatched or dashed
    end: dt.date | None = None     # a span from `day` to `end`
    number: str = ""
    layers: dict[str, str] = field(default_factory=dict)   # on/off rows: key -> the value this dot belongs to
    kicker: str = ""


@dataclass
class Strip:
    fid: str
    title: str
    desc: str
    lanes: list[tuple[str, str]]   # (key, name)
    dots: list[Dot]
    first: dt.date
    last: dt.date
    ticks_wide: list[dt.date]
    ticks_phone: list[dt.date]
    default: str
    pick_key: str = "item"
    pick_label: str = "Item"
    multi: list[core.Row] = field(default_factory=list)    # on/off rows; each dot names its value in `layers`
    legend: object = None          # a core.Legend, or a function of the hatch id that gives one
    lane_w: float = 250            # the lane names' column on the wide drawing
    note: str = ""
    side_w: float = 0              # on the wide drawing, the card's width beside the strip; 0: the card below
    lane_w_side: float = 0         # the lane names' column when the card stands beside the strip; 0: lane_w
    ticks_side: list[dt.date] | None = None   # the days marked when the card stands beside it; None: ticks_wide
    legend_across: bool = False    # beside a card, the legend spans the drawing and the card starts under it

    def numbered(self) -> list[Dot]:
        for i, d in enumerate(self.dots, 1):
            if not d.number:
                d.number = str(i)
        return self.dots


def nest(dot: Dot, body: str) -> str:
    for key, value in dot.layers.items():
        body = core.layer(key, value, body, True)
    return body


def strip_side_svg(st: Strip, size: Size) -> str:
    """The wide drawing of a strip with its card beside it, top-aligned, so a pick shows without scrolling."""
    s, pad = size.label, size.pad
    sid = f"{st.fid}-{size.variant}"
    hid = f"{sid}-hatch"
    gap = s * 1.4
    lw = size.w - 2 * pad - gap - st.side_w
    right = pad + lw
    lane_w = st.lane_w_side or st.lane_w
    body = []
    y = pad
    if st.legend:
        leg, y = (st.legend(hid) if callable(st.legend) else st.legend).draw(size if st.legend_across else
                                                                             left_size(size, lw), y)
        body.append(leg)
        y += s * 0.4
    card_top = y + s * 0.3 if st.legend and st.legend_across else pad
    x0 = pad + lane_w
    x1 = right - s * 0.6
    span = (st.last - st.first).days
    xd = lambda d: x0 + (x1 - x0) * (d - st.first).days / span
    r = s * 0.84
    ticks = st.ticks_side if st.ticks_side is not None else st.ticks_wide
    y += s * 1.2
    for d in ticks:
        lab = f"{d.day} {d.strftime('%b')}"
        half = len(lab) * s * 0.61 / 2
        x = xd(d)
        anchor = "end" if x + half > right else "start" if x - half < pad else "middle"
        x = min(x, right) if anchor == "end" else max(x, pad) if anchor == "start" else x
        body.append(t(x, y, lab, s, DIM, anchor, mono=True))
    y += s * 0.7
    grid_top = y
    rows = []
    for li, (lkey, name) in enumerate(st.lanes):
        dots = sorted((d for d in st.dots if d.lane == lkey), key=lambda d: d.day)
        step = 2 * r + 6      # dots of near days stack upward, a little closer than below a full-width strip
        level: dict[str, int] = {}
        ends: list[float] = []
        for d in dots:
            x = xd(d.day)
            k = next((i for i, e in enumerate(ends) if e + step <= x), len(ends))
            if k == len(ends):
                ends.append(x)
            ends[k] = x if not d.end else max(x, xd(d.end))
            level[d.key] = k
        most = max(level.values(), default=0) + 1
        stack_h = (most - 1) * step
        h = max(s * 2.6, stack_h + r * 2 + s * 1.2)
        base = y + h - r - s * 0.6
        m, _ = para(pad, base + s * 0.35 - (len(wrap(name, lane_w - s, s)) - 1) * s * 0.68, name, lane_w - s * 0.6, s, INK)
        rows.append(m)
        rows.append(line(x0, base, x1, base, LINE, 1, ' stroke-dasharray="2 4"'))
        for d in dots:
            cx, cy = xd(d.day), base - level[d.key] * step
            marks = ""
            if d.end:
                xe = xd(d.end)
                marks += rect(cx, cy - r * 0.45, max(xe - cx, 2), r * 0.9, d.color, rx=3, extra=' fill-opacity="0.45"')
            marks += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r + 5:.1f}" fill="transparent"/>'
            marks += badge(cx, cy, r, d.number, d.color, s, hollow=d.style == "hollow", dashed=d.style == "dashed",
                           hatch_id=hid if d.style == "hatched" else "")
            pick = core.clickable(f"<title>{esc(d.title)}</title>{marks}", {st.pick_key: d.key}, f"Show {d.title}")
            rows.append(nest(d, pick + core.layer(st.pick_key, d.key, f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r + 4.5:.1f}" '
                                                                    f'fill="none" stroke="{INK}" stroke-width="2.5"/>',
                                                  d.key == st.default)))
        y += h
        if li < len(st.lanes) - 1:
            rows.append(line(pad, y, right, y, LINE, 1, ' stroke-opacity="0.6"'))
    for d in ticks:
        body.append(line(xd(d), grid_top, xd(d), y, LINE, 1, ' stroke-dasharray="2 5" stroke-opacity="0.7"'))
    body.extend(rows)
    if st.note:
        m, y = para(pad, y + s * 1.3, st.note, lw, s, SUB)
        body.append(m)
        y -= s * 0.8
    bottom = y
    cx = right + gap
    for d in st.dots:
        m, yb = card(cx, card_top, st.side_w, d.title, d.rows, size, accent=d.color, kicker=d.kicker, run_in=True)
        body.append(core.layer(st.pick_key, d.key, m, d.key == st.default))
        bottom = max(bottom, yb)
    return core.svg(sid, size, bottom + pad * 0.8, st.title, st.desc, body, core.hatch(hid, ACCENT))


def strip_svg(st: Strip, size: Size) -> str:
    wide = size.variant == "wide"
    if wide and st.side_w:
        return strip_side_svg(st, size)
    s, pad = size.label, size.pad
    sid = f"{st.fid}-{size.variant}"
    hid = f"{sid}-hatch"
    body = []
    y = pad
    if st.legend:
        leg, y = (st.legend(hid) if callable(st.legend) else st.legend).draw(size, y)
        body.append(leg)
        y += s * 0.4
    x0 = pad + (st.lane_w if wide else 0)
    x1 = size.w - pad - s * 0.6
    span = (st.last - st.first).days
    xd = lambda d: x0 + (x1 - x0) * (d - st.first).days / span
    r = s * 0.84
    ticks = st.ticks_wide if wide else st.ticks_phone
    y += s * 1.2
    for d in ticks:
        lab = f"{d.day} {d.strftime('%b')}"
        half = len(lab) * s * 0.61 / 2
        x = xd(d)
        anchor = "end" if x + half > size.w - pad else "start" if x - half < pad else "middle"
        x = min(x, size.w - pad) if anchor == "end" else max(x, pad) if anchor == "start" else x
        body.append(t(x, y, lab, s, DIM, anchor, mono=True))
    y += s * 0.7
    grid_top = y
    rows = []
    for li, (lkey, name) in enumerate(st.lanes):
        dots = sorted((d for d in st.dots if d.lane == lkey), key=lambda d: d.day)
        # Dots of one day stack upward from the lane's line.
        # Dots that would touch stack upward from the lane's line: each takes the lowest level free at its x.
        step = 2 * r + 11
        level: dict[str, int] = {}
        ends: list[float] = []
        for d in dots:
            x = xd(d.day)
            k = next((i for i, e in enumerate(ends) if e + step <= x), len(ends))
            if k == len(ends):
                ends.append(x)
            ends[k] = x if not d.end else max(x, xd(d.end))
            level[d.key] = k
        most = max(level.values(), default=0) + 1
        stack_h = (most - 1) * step
        if wide:
            h = max(s * 2.6, stack_h + r * 2 + s * 1.2)
            base = y + h - r - s * 0.6
            m, _ = para(pad, base + s * 0.35 - (len(wrap(name, st.lane_w - s, s)) - 1) * s * 0.68, name,
                        st.lane_w - s * 0.6, s, INK)
            rows.append(m)
        else:
            rows.append(t(pad, y + s * 1.15, name, s, INK))
            base = y + s * 1.9 + stack_h + r
            h = base + r + s * 0.5 - y
        rows.append(line(x0, base, x1, base, LINE, 1, ' stroke-dasharray="2 4"'))
        for d in dots:
            cx, cy = xd(d.day), base - level[d.key] * step
            marks = ""
            if d.end:
                xe = xd(d.end)
                marks += rect(cx, cy - r * 0.45, max(xe - cx, 2), r * 0.9, d.color, rx=3, extra=' fill-opacity="0.45"')
            marks += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r + 5:.1f}" fill="transparent"/>'
            marks += badge(cx, cy, r, d.number, d.color, s, hollow=d.style == "hollow", dashed=d.style == "dashed",
                           hatch_id=hid if d.style == "hatched" else "")
            pick = core.clickable(f"<title>{esc(d.title)}</title>{marks}", {st.pick_key: d.key}, f"Show {d.title}")
            rows.append(nest(d, pick + core.layer(st.pick_key, d.key, f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r + 4.5:.1f}" '
                                                                    f'fill="none" stroke="{INK}" stroke-width="2.5"/>',
                                                  d.key == st.default)))
        y += h
        if li < len(st.lanes) - 1:
            rows.append(line(pad, y, size.w - pad, y, LINE, 1, ' stroke-opacity="0.6"'))
    for d in ticks:
        body.append(line(xd(d), grid_top, xd(d), y, LINE, 1, ' stroke-dasharray="2 5" stroke-opacity="0.7"'))
    body.extend(rows)
    if st.note:
        m, y = para(pad, y + s * 1.3, st.note, size.w - 2 * pad, s, SUB)
        body.append(m)
        y -= s * 0.8
    body.append(line(pad, y + s * 0.5, size.w - pad, y + s * 0.5, LINE, 1))
    y += s * 1.3
    bottom = y
    for d in st.dots:
        m, yb = card(pad, y, size.w - 2 * pad, d.title, d.rows, size, accent=d.color, kicker=d.kicker)
        body.append(core.layer(st.pick_key, d.key, m, d.key == st.default))
        bottom = max(bottom, yb)
    return core.svg(sid, size, bottom + pad * 0.8, st.title, st.desc, body, core.hatch(hid, ACCENT))


def strip_body(st: Strip, pick_labels: dict[str, str] | None = None) -> str:
    st.numbered()
    panel = core.Panel("all", st.title, strip_svg(st, WIDE), strip_svg(st, PHONE))
    rows = list(st.multi)
    labels = pick_labels or {}
    rows.append(core.Row(st.pick_key, st.pick_label, [core.Option(d.key, labels.get(d.key, d.number)) for d in st.dots]))
    state = {st.pick_key: st.default}
    return core.explorer_body(st.fid, rows, [panel], state, "all")


# ── Legends ────────────────────────────────────────────────────────────────────────────────
def badge_swatch(color: str, style: str = "solid", hatch_id: str = ""):
    def sw(x, base, s):
        return badge(x + s * 0.6, base - s * 0.35, s * 0.5, "", color, s, hollow=style == "hollow",
                     dashed=style == "dashed", hatch_id=hatch_id if style == "hatched" else "")
    return sw


def family_legend(families: list[str], extra: list[tuple] = ()) -> core.Legend:
    names = {"pi05": "π0.5", "isaac": "Isaac 0.5", "flux": "FLUX 3 Action", None: "no model"}
    items = [(badge_swatch(core.family_color(f) if f else SUB), names[f]) for f in families]
    return core.Legend(items + list(extra))


__all__ = ["ACCENT", "ALERT", "BG", "Board", "Chip", "Dot", "PANEL", "PHONE", "SIZES", "Strip", "badge", "badge_swatch",
           "balanced", "board_body", "board_svg", "card", "family_legend", "left_size", "nest", "para", "ring", "strip_body",
           "strip_svg", "wrap", "wrap_after", "text_width"]
