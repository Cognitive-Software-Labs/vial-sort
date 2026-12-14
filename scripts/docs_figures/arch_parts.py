"""Drawing parts of the Architecture pages' figures (architecture.py): boxes, links and frames.

Registers no figure. A figure here is mostly data: boxes on a grid, links between them, frames
around the boxes of one machine or process, and a card of facts for each box. `Diagram`
lays them out twice, wide on a grid and on a phone as one column, and wires two kinds of
change: a single-choice row that lights the boxes and links of one value (a model family, a
task) and dims the rest, and a pick of a box, by its button or by clicking the box, which
shows its card. On the wide drawing the card stands beside the diagram, or under it with its
facts in columns, so that buttons, drawing and card fit on a laptop's screen together; on a
phone it stays under the column of boxes.

The figure module checks each card's words in the architecture record before it draws; the short
titles and subtitles of the boxes paraphrase the cards and are not checked (architecture.py says
which parts are).
"""
from __future__ import annotations

from dataclasses import dataclass, field

import core
from core import DIM, INK, LINE, SUB, WIDE, Drawn, Option, Panel, Row, Size, line, rect, t
from mt_parts import ACCENT, ALERT, PHONE, arrow, arrow_marker, picked_ring
from related import fact_card, lines_of
from related import node_lines as _node_lines

PANEL = core.PANEL


@dataclass
class B:
    """A box: a stage, a file, a process or a folder."""
    key: str
    title: str
    sub: str = ""
    at: tuple = (0, 0)             # wide grid: (column, row)
    span: tuple = (1, 1)           # wide grid: (columns, rows)
    lit: frozenset | None = None   # the light row's values that light it; None: always shown plainly
    color: str | None = None       # its colour when lit; else the light value's colour
    facts: list | dict = field(default_factory=list)   # the card: (label, value); or {light value: [...]}
    mono: bool = False
    dash: bool = False             # a documented optional part
    problem: str = ""              # a recorded problem, in red under the box's text
    only: tuple | None = None      # (row key, value): drawn only while that on/off value is on
    short: str = ""                # its name on the pick row, when the title is long
    wsub: str | None = None        # a shorter subtitle for the wide grid, whose boxes are narrower than a phone's


@dataclass
class L:
    """A link: a call, a hand-over or data moving, from box a to box b."""
    a: str
    b: str
    label: str = ""
    lit: frozenset | None = None
    dash: bool = False
    only: tuple | None = None
    problem: bool = False
    phone: bool | None = None      # True: drawn on a phone only; False: wide only
    color: str | None = None


@dataclass
class F:
    """A frame around boxes: a machine, a process or an environment."""
    title: str
    keys: list
    dash: bool = False
    only: tuple | None = None
    lit: frozenset | None = None


def lit_in(x, v: str) -> bool:
    return x.lit is None or v in x.lit


def _only(x, body: str, defaults: dict) -> str:
    if x.only is None or not body:
        return body
    key, value = x.only
    return core.layer(key, value, body, value in defaults.get(key, ()))


def _hard(lines: list[str], width: float, size: float, mono: bool) -> list[str]:
    """Lines still too wide for the box, broken after an underscore, a slash or a dot, else anywhere."""
    out = []
    for ln in lines:
        while core.text_width(ln, size, mono=mono) > width and len(ln) > 4:
            cut = max((i for i, c in enumerate(ln) if c in "_/.=" and core.text_width(ln[:i + 1], size, mono=mono) <= width),
                      default=None)
            if cut is None:
                cut = max(1, int(width / core.text_width("n", size, mono=mono)) - 1)
            else:
                cut += 1
            out.append(ln[:cut])
            ln = ln[cut:]
        out.append(ln)
    return out


def node_lines(title: str, sub: str, w: float, s: float, mono: bool) -> tuple[list[str], list[str]]:
    tl, sl = _node_lines(title, sub, w, s, mono)
    return _hard(tl, w, s * (0.92 if mono else 1.04), mono), _hard(sl, w, s * 0.9, False)


def _sub(b: B, wide: bool) -> str:
    return b.wsub if wide and b.wsub is not None else b.sub


def _box_marks(b: B, x: float, y: float, w: float, h: float, s: float, color: str | None = None,
               wide: bool = False) -> str:
    border = color or b.color or LINE
    out = rect(x, y, w, h, core.BG, border, 2.2 if border != LINE else 1.5, rx=10,
               extra=' stroke-dasharray="6 4"' if b.dash else "")
    tl, sl = node_lines(b.title, _sub(b, wide), w - 28, s, b.mono)
    yy = y + s * 1.35
    parts = [out]
    for ln in tl:
        parts.append(t(x + 14, yy, ln, s * (0.92 if b.mono else 1.0), INK, weight=650, mono=b.mono))
        yy += s * 1.3
    for ln in sl:
        parts.append(t(x + 14, yy - s * 0.1, ln, s * 0.9, SUB))
        yy += s * 1.18
    if b.problem:
        for ln in core.wrap_text(b.problem, w - 28, s * 0.9):
            parts.append(t(x + 14, yy - s * 0.05, ln, s * 0.9, ALERT, weight=600))
            yy += s * 1.18
    return "".join(parts)


def box_height(b: B, w: float, s: float, wide: bool = False) -> float:
    tl, sl = node_lines(b.title, _sub(b, wide), w - 28, s, b.mono)
    h = s * 0.9 + len(tl) * s * 1.3 + len(sl) * s * 1.18 + s * 0.6
    if b.problem:
        h += len(core.wrap_text(b.problem, w - 28, s * 0.9)) * s * 1.18
    return h


def _link(a: tuple, b: tuple, mid: str, color: str, s: float, label: str, dash: bool, sw: float = 2.2) -> str:
    """An arrow between two box rectangles (x, y, w, h), sideways when they share a band, else down or up."""
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    out = []
    lo, hi = max(ay, by), min(ay + ah, by + bh)
    if hi - lo > s:                                    # side by side
        yy = (lo + hi) / 2
        if ax + aw <= bx:
            p = (ax + aw + 3, yy, bx - 5, yy)
        else:
            p = (ax - 3, yy, bx + bw + 5, yy)
        lx, ly, anchor = (p[0] + p[2]) / 2, yy - s * 0.45, "middle"
    else:
        ox0, ox1 = max(ax, bx), min(ax + aw, bx + bw)
        if ox1 - ox0 > s * 2:
            xa = xb = (ox0 + ox1) / 2
        else:
            xa, xb = ax + aw / 2, bx + bw / 2
        if ay + ah <= by:
            p = (xa, ay + ah + 3, xb, by - 5)
        else:
            p = (xa, ay - 3, xb, by + bh + 5)
        lx, ly, anchor = (p[0] + p[2]) / 2 + s * 0.5, (p[1] + p[3]) / 2 + s * 0.35, "start"
    d = f' stroke-dasharray="7 5"' if dash else ""
    out.append(f'<path d="M{p[0]:.1f} {p[1]:.1f}L{p[2]:.1f} {p[3]:.1f}" stroke="{color}" stroke-width="{sw:g}" '
               f'fill="none" marker-end="url(#{mid})"{d}/>')
    if label:
        out.append(t(lx, ly, label, s * 0.85, SUB if color in (SUB, DIM, LINE) else color, anchor))
    return "".join(out)


def _frame(rects: list[tuple], f: F, s: float, fp: float) -> str:
    x0 = min(r[0] for r in rects) - fp
    y0 = min(r[1] for r in rects) - fp - s * 1.3
    x1 = max(r[0] + r[2] for r in rects) + fp
    y1 = max(r[1] + r[3] for r in rects) + fp
    extra = ' stroke-dasharray="3 5"' if f.dash else ""
    return (rect(x0, y0, x1 - x0, y1 - y0, "none", DIM, 1.3, rx=14, extra=extra) +
            t(x0 + 12, y0 + s * 1.05, f.title, s * 0.85, DIM, weight=600))


def _lines(text: str, width: float, s: float) -> list[str]:
    """A card's value in lines no wider than `width`; a word longer than a line, such as a long path, is
    broken too."""
    return _hard(lines_of(text, width, s), width, s, False)


def para(x: float, y: float, text: str, width: float, s: float) -> tuple[str, float]:
    """A wrapped value starting at baseline y, at the line spacing of related.para; returns the marks and
    the baseline after it."""
    out = []
    for ln in _lines(text, width, s):
        out.append(t(x, y, ln, s, INK))
        y += s * 1.32
    return "".join(out), y


def stacked_card(x: float, y: float, w: float, title: str, color: str, items: list[tuple[str, str]],
                 size: Size) -> tuple[str, float]:
    """A fact card for a narrow column: the title, then each label above its value, at the
    sizes of related.fact_card. Returns the marks and the baseline after the last value."""
    s = size.label
    out, y, last = _card_title(x, y, w, title, color, size)
    for label, value in items:
        out.append(t(x, y, label, s, SUB))
        m, y = para(x, y + s * 1.3, value, w, s)
        out.append(m)
        y += s * 0.25
    return "".join(out), y


def _card_title(x: float, y: float, w: float, title: str, color: str, size: Size) -> tuple[list[str], float, int]:
    out, last = [], 0
    for i, ln in enumerate(lines_of(title, w, size.head * 1.1)):
        out.append(t(x, y + size.head * 0.9 + i * size.head * 1.3, ln, size.head * 1.05, color, weight=650))
        last = i
    return out, y + size.head * 0.9 + last * size.head * 1.3 + size.label * 1.7, last


def column_card(x: float, y: float, w: float, title: str, color: str, items: list[tuple[str, str]], size: Size,
                ncols: int, gap: float, title_w: float, label_w: float) -> tuple[str, float]:
    """A wide fact card under a drawing, the title in a column of its own at the left. The facts
    take whichever is lowest: one column with each label beside its value, or up to `ncols` columns
    with each label above its value, kept in order and split where the tallest column is lowest."""
    s = size.label
    out = []
    tl = lines_of(title, title_w, size.head * 1.1)
    for i, ln in enumerate(tl):
        out.append(t(x, y + size.head * 0.9 + i * size.head * 1.3, ln, size.head * 1.05, color, weight=650))
    end = y + size.head * 0.9 + (len(tl) - 1) * size.head * 1.3 + s * 0.6
    y0 = y + size.head * 0.9
    fx, fw = x + title_w + gap, w - title_w - gap
    lines = lambda v, width: len(_lines(v, width, s)) * s * 1.32
    beside = sum(lines(v, fw - label_w) + s * 0.3 for _l, v in items)
    best = None                          # (height, columns, cuts): the lowest of every column count
    for k in range(1, min(ncols, len(items)) + 1):
        cw = (fw - (k - 1) * gap) / k
        hs = [s * 1.3 + lines(v, cw) + s * 0.25 for _l, v in items]
        for cuts in _splits(len(items), k):
            tallest = max(sum(hs[a:b]) for a, b in zip((0,) + cuts, cuts + (len(items),)))
            if best is None or tallest < best[0] - 0.5:
                best = (tallest, k, cuts)
    if beside <= best[0] + 0.5 and all(core.text_width(lab, s) <= label_w - s * 0.6 for lab, _v in items):
        yy = y0
        for label, value in items:
            out.append(t(fx, yy, label, s, SUB))
            m, yy = para(fx + label_w, yy, value, fw - label_w, s)
            out.append(m)
            yy += s * 0.3
        return "".join(out), max(end, yy)
    _h, k, cuts = best
    cw = (fw - (k - 1) * gap) / k
    for i, (a, b) in enumerate(zip((0,) + cuts, cuts + (len(items),))):
        yy = y0
        for label, value in items[a:b]:
            out.append(t(fx + i * (cw + gap), yy, label, s, SUB))
            m, yy = para(fx + i * (cw + gap), yy + s * 1.3, value, cw, s)
            out.append(m)
            yy += s * 0.25
        end = max(end, yy)
    return "".join(out), end


def _splits(n: int, k: int) -> list[tuple]:
    """Every way to cut n items, in order, into k non-empty runs: the cut positions."""
    if k <= 1:
        return [()]
    out = []
    for c in range(1, n - k + 2):
        out += [(c,) + tuple(c + r for r in rest) for rest in _splits(n - c, k - 1)]
    return out


@dataclass
class Diagram:
    fid: str
    boxes: list[B]
    links: list[L]
    title: str
    desc: str
    cols: int = 3
    frames: list[F] = field(default_factory=list)
    light: Row | None = None             # single choice: lights the boxes and links of one value
    light_color: dict = field(default_factory=dict)
    pick_label: str = "Part"
    pick: str = ""                       # the box picked at the start
    toggles: list[Row] = field(default_factory=list)   # on/off rows, for boxes, links and frames with `only`
    legend: list[tuple[str, str]] = field(default_factory=list)   # (swatch colour or "dash", label)
    schematic: bool = False
    phone_order: list | None = None      # the phone column's order of box keys; else by row, then column
    phone_split: str | None = None       # a single-choice toggle row: on a phone, one column per value
    gap_x: float = 2.6                   # in label sizes
    gap_y: float = 3.0
    card_label_w: float = 200            # "under": the label column of the card
    card: str = "under"                  # wide: "under" the diagram, "beside" it at the right, or "cols",
    #                                      under it with its facts in `card_cols` columns
    card_w: float = 400                  # "beside": the card's column, in units, divider and margins included
    card_cols: int = 3
    card_title_w: float = 230            # "cols": the title's column
    canvas: int = 1200                   # the wide canvas's width: core.wide(canvas) below 1200

    # ── layout ─────────────────────────────────────────────────────────────────────────────
    def wide_rects(self, size: Size, top: float) -> tuple[dict, float]:
        s = size.label
        gxs = [s * self.gap_x] * (self.cols - 1)
        rects, bottom = self._wide_rects(size, top, gxs)
        # A label on a sideways link sits in the gap between two columns: widen that gap to hold it.
        need = list(gxs)
        for ln in self.links:
            if not ln.label or ln.phone is True:
                continue
            (ax, ay, aw, ah), (bx, by, bw, bh) = rects[ln.a], rects[ln.b]
            if min(ay + ah, by + bh) - max(ay, by) > s:
                crosses = any((ln.a in f.keys) != (ln.b in f.keys) for f in self.frames)
                w = core.text_width(ln.label, s * 0.85) + s * 1.4 + (s * 1.4 + s * 1.4 if crosses else 0)
                a, b = sorted((self.by[ln.a], self.by[ln.b]), key=lambda x: x.at[0])
                for g in range(a.at[0] + a.span[0] - 1, b.at[0]):
                    need[g] = max(need[g], w)
            else:
                # A link down or up whose arrow runs in a gap between two columns: its label, at the
                # arrow's right, must fit in the gap's right half.
                a, b = self.by[ln.a], self.by[ln.b]
                c0, c1 = max(a.at[0], b.at[0]), min(a.at[0] + a.span[0], b.at[0] + b.span[0])
                if c1 - c0 >= 2 and (c1 - c0) % 2 == 0:
                    g = (c0 + c1) // 2 - 1
                    need[g] = max(need[g], 2 * (core.text_width(ln.label, s * 0.85) + s * 0.9))
        if need != gxs:
            rects, bottom = self._wide_rects(size, top, need)
        return rects, bottom

    def _wide_rects(self, size: Size, top: float, gxs: list[float]) -> tuple[dict, float]:
        s, pad = size.label, size.pad
        fp = s * 0.7 if self.frames else 0
        inner = size.w - 2 * pad - 2 * fp
        cw = (inner - sum(gxs)) / self.cols
        x0 = pad + fp
        xs = [x0 + c * cw + sum(gxs[:c]) for c in range(self.cols + 1)]
        span_w = lambda b: xs[b.at[0] + b.span[0] - 1] + cw - xs[b.at[0]]
        nrows = max(b.at[1] + b.span[1] for b in self.boxes)
        # A gap where a frame ends or begins also holds the frame's edge and its title.
        rows_of = [[self.by[k].at[1] for k in f.keys] for f in self.frames]
        ends = {max(self.by[k].at[1] + self.by[k].span[1] - 1 for k in f.keys) for f in self.frames}
        starts = {min(r) for r in rows_of}
        gys = [s * self.gap_y + (s * 1.6 if (r in ends or r + 1 in starts) else 0) for r in range(nrows)]
        heights = [0.0] * nrows
        for b in self.boxes:
            if b.span[1] == 1:
                heights[b.at[1]] = max(heights[b.at[1]], box_height(b, span_w(b), s, wide=True))
        heights = [h or s * 3 for h in heights]
        ys, y = [], top + (fp + s * 1.3 if self.frames else 0)
        for r, h in enumerate(heights):
            ys.append(y)
            y += h + gys[r]
        rects = {}
        for b in self.boxes:
            c, r = b.at
            h = sum(heights[r:r + b.span[1]]) + sum(gys[r:r + b.span[1] - 1])
            rects[b.key] = (xs[c], ys[r], span_w(b), h)
        return rects, y - gys[-1] + fp

    def column_rects(self, size: Size, top: float, keys: list[str], rails: int = 0) -> tuple[dict, float]:
        s, pad = size.label, size.pad
        fp = s * 0.7 if self.frames else 0
        w = size.w - 2 * pad - 2 * fp - (rails * s * 0.9 + s * 0.4 if rails else 0)
        y = top + (fp + s * 1.3 if self.frames else 0)
        rects, frame_of = {}, {}
        for f in self.frames:
            for k in f.keys:
                frame_of[k] = f
        prev = None
        for k in keys:
            b = self.by[k]
            f = frame_of.get(k)
            if prev is not None and f is not frame_of.get(prev):
                y += fp * 2 + s * 1.3       # leave room for the next frame's edge and title
            h = box_height(b, w, s)
            rects[k] = (pad + fp, y, w, h)
            y += h + s * 2.6
            prev = k
        return rects, y - s * 2.6 + fp

    @property
    def by(self) -> dict:
        return {b.key: b for b in self.boxes}

    # ── drawing ────────────────────────────────────────────────────────────────────────────
    def defaults(self) -> dict:
        return {r.key: {o.value for o in r.options if o.default} for r in self.toggles}

    def draw(self, size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{self.fid}-{size.variant}"
        mid, mids = f"{sid}-a", {}
        defaults = self.defaults()
        body = []
        y = pad + s * 0.4
        full = size
        beside = wide and self.card == "beside"
        if beside:
            # The diagram takes the canvas left of the card's column.
            size = Size(size.variant, full.w - self.card_w, size.label, size.head, size.pad)
        if self.legend:
            items = []
            for colour, label in self.legend:
                if colour == "dash":
                    sw = lambda x, base, s_: line(x, base - s_ * 0.35, x + s_ * 1.3, base - s_ * 0.35, SUB, 2.2,
                                                  ' stroke-dasharray="5 4"')
                else:
                    sw = (lambda c: lambda x, base, s_: rect(x + s_ * 0.1, base - s_ * 0.85, s_ * 1.2, s_ * 0.9, core.BG,
                                                            c, 2.2, rx=3))(colour)
                items.append((sw, label))
            m, y = core.Legend(items).draw(size, y)
            body.append(m)
            y += s * 0.8
        if self.schematic:
            body.append(core.schematic(size))
            if not self.legend:
                y += s * 1.2

        def marker(color: str) -> str:
            if color not in mids:
                mids[color] = f"{mid}{len(mids)}"
            return mids[color]

        values = [o.value for o in self.light.options] if self.light else [None]

        def lit_color(x, v) -> str:
            return getattr(x, "color", None) or self.light_color.get(v, ACCENT)

        def draw_set(rects: dict, v: str | None, order: list | None = None, rail_x: float = 0) -> list[str]:
            """Frames, links and boxes of `rects`; `order` is the phone column, where a link between
            boxes that are not next to each other runs along a rail at the right."""
            out = []
            for f in self.frames:
                mem = [rects[k] for k in f.keys if k in rects]
                if order is not None and mem:
                    idx = sorted(order.index(k) for k in f.keys if k in rects)
                    if idx[-1] - idx[0] + 1 != len(idx):
                        continue                  # not one run of the phone column: no frame there
                if mem and (v is None or f.lit is None or v in f.lit):
                    out.append(_only(f, _frame(mem, f, s, s * 0.7), defaults))
            rail = 0
            for ln in self.links:
                if ln.a not in rects or ln.b not in rects or (ln.phone is True and order is None) \
                        or (ln.phone is False and order is not None):
                    continue
                if v is not None and ln.lit is not None and v not in ln.lit:
                    continue
                c = ALERT if ln.problem else (lit_color(ln, v) if (v is not None and ln.lit is not None) else SUB)
                if order is not None and abs(order.index(ln.a) - order.index(ln.b)) > 1:
                    (ax, ay, aw, ah), (bx, by_, bw, bh) = rects[ln.a], rects[ln.b]
                    xr = rail_x + rail * s * 0.9
                    ya, yb = ay + ah / 2 + (rail % 2) * s * 0.4, by_ + bh / 2 - (rail % 2) * s * 0.4
                    d = ' stroke-dasharray="7 5"' if ln.dash else ""
                    out.append(_only(ln, f'<path d="M{ax + aw + 2:.1f} {ya:.1f}H{xr:.1f}V{yb:.1f}H{bx + bw + 6:.1f}" '
                                         f'stroke="{c}" stroke-width="2" fill="none" marker-end="url(#{marker(c)})"{d}/>',
                                     defaults))
                    rail += 1
                    continue
                lab = ln.label if (order is None or len(ln.label) * s * 0.5 < size.w * 0.45) else ""
                out.append(_only(ln, _link(rects[ln.a], rects[ln.b], marker(c), c, s, lab, ln.dash), defaults))
            for k, r in rects.items():
                b = self.by[k]
                plain = v is None or b.lit is None
                color = None if plain else lit_color(b, v)
                marks = _box_marks(b, *r, s, color, wide=order is None)
                label = f"Show the card of {b.title}"
                out.append(_only(b, core.clickable(marks, {"part": k}, label), defaults))
                out.append(_only(b, core.layer("part", k, picked_ring(*r, 10), k == self.pick), defaults))
            return out

        if wide:
            rects, bottom = self.wide_rects(size, y)
            body += draw_set(rects, None)
            if self.light:
                for v in values:
                    over = []
                    for b in self.boxes:
                        r = rects[b.key]
                        if b.lit is None:
                            continue
                        if v in b.lit:
                            over.append(rect(r[0], r[1], r[2], r[3], "none", lit_color(b, v), 3, rx=10))
                        else:
                            over.append(rect(r[0] - 2, r[1] - 2, r[2] + 4, r[3] + 4, PANEL, rx=11,
                                             extra=' fill-opacity="0.74" pointer-events="none"'))
                    for ln in self.links:
                        if ln.lit is not None and v in ln.lit and ln.phone is not True:
                            c = lit_color(ln, v)
                            over.append(_only(ln, _link(rects[ln.a], rects[ln.b], marker(c), c, s, "", ln.dash, 3),
                                              defaults))
                    body.append(core.layer(self.light.key, v, "".join(over), v == self.light_default))
        else:
            bottom = y
            ranked = self.phone_order or [b.key for b in sorted(self.boxes, key=lambda b: (b.at[1], b.at[0]))]
            split = [(None, None)]
            if self.phone_split:
                row = next(r for r in self.toggles if r.key == self.phone_split)
                split = [(row.key, o.value) for o in row.options]
            for v in [(sk, sv, lv) for sk, sv in split for lv in values]:
                sk, sv, v = v
                keys = [k for k in ranked if (v is None or self.by[k].lit is None or v in self.by[k].lit)
                        and (sk is None or self.by[k].only in (None, (sk, sv)))]
                far = [ln for ln in self.links if ln.a in keys and ln.b in keys and ln.phone is not False
                       and (v is None or ln.lit is None or v in ln.lit)
                       and abs(keys.index(ln.a) - keys.index(ln.b)) > 1]
                rects, end = self.column_rects(size, y, keys, len(far))
                rail_x = max(r[0] + r[2] for r in rects.values()) + s * 0.8
                part = "".join(draw_set(rects, v, keys, rail_x))
                part = core.layer(self.light.key, v, part, v == self.light_default) if self.light else part
                body.append(core.layer(sk, sv, part, sv in self.defaults().get(sk, ())) if sk else part)
                bottom = max(bottom, end)
        # The card of the picked box: beside the diagram, or under it.
        if beside:
            cx, cw_ = size.w + pad * 0.5, self.card_w - pad * 1.5
            cy = pad * 0.6
            end = bottom
        else:
            cols = wide and self.card == "cols"
            y = bottom + s * (1.0 if cols else 1.4)
            body.append(line(pad, y, size.w - pad, y, LINE, 1))
            cx, cw_, cy = pad, size.w - 2 * pad, y + s * (0.5 if cols else 0.8)
            end = cy

        def card(title: str, color: str, items: list) -> tuple[str, float]:
            if beside:
                return stacked_card(cx, cy, cw_, title, color, items, size)
            if wide and self.card == "cols":
                return column_card(cx, cy, cw_, title, color, items, size, self.card_cols, s * 1.6,
                                   self.card_title_w, self.card_label_w)
            return fact_card(cx, cy, cw_, title, color, items, size, self.card_label_w)

        for b in self.boxes:
            facts = b.facts
            if isinstance(facts, dict):
                inner = []
                for v, items in facts.items():
                    m, yb = card(b.title, b.color or INK, items)
                    inner.append(core.layer(self.light.key, v, m, v == self.light_default))
                    end = max(end, yb)
                body.append(core.layer("part", b.key, "".join(inner), b.key == self.pick))
            else:
                m, yb = card(b.title, b.color or INK, facts)
                body.append(core.layer("part", b.key, m, b.key == self.pick))
                end = max(end, yb)
        height = end + pad * 0.6
        if beside:
            height = max(bottom, end - s * 0.4) + pad * 0.8
            body.insert(0, line(size.w, pad * 0.6, size.w, height - pad * 0.6, LINE, 1))
        defs = "".join(arrow_marker(m, c) for c, m in mids.items())
        return core.svg(sid, full, height, self.title, self.desc, body, defs)

    @property
    def wide_size(self) -> Size:
        return core.wide(self.canvas) if self.canvas < WIDE.w else WIDE

    @property
    def light_default(self) -> str | None:
        return self.light_state.get(self.light.key) if self.light else None

    light_state: dict = field(default_factory=dict)

    def drawn(self, caption: str, takeaways: list = ()) -> Drawn:
        assert self.pick in self.by, f"{self.fid}: the picked box {self.pick} is not drawn"
        rows = []
        if self.light:
            rows.append(self.light)
        rows += self.toggles
        rows.append(Row("part", self.pick_label, [Option(b.key, b.short or b.title) for b in self.boxes]))
        state = dict(self.light_state)
        state["part"] = self.pick
        body = core.explorer_body(self.fid, rows, [Panel("all", self.title, self.draw(self.wide_size), self.draw(PHONE))],
                                  state, "all", takeaways=takeaways)
        return Drawn(body, caption, self.title)


__all__ = ["ACCENT", "ALERT", "B", "Diagram", "F", "L", "PHONE", "arrow", "arrow_marker", "box_height", "column_card", "lit_in",
           "stacked_card"]
