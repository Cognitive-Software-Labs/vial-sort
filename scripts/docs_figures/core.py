"""The shared machinery and look of the documentation's generated figures.

Every figure of the documentation pages is drawn here, in Python, from the JSON
the website reads (`src/data/`, written by `scripts/build_data.py`). A page
module (`training.py`, `results.py`, one per page) registers each figure with
`@figure(number, page, name, inputs)`; `__main__.py` writes each one as an HTML
fragment, `docs/site/fragments/<page>/<name>.html`, that the page includes
with `<!-- include: fragments/<page>/<name>.html -->`. Each fragment holds a
wide SVG and a phone SVG of every state; `docs/site/assets/vs-figures.css`
shows one of the two by the chapter's width, and
`docs/site/components/vs-explore.js` only shows and hides pre-drawn panels.
A changeable figure belongs at the full width of its chapter, not in a column.

The figure number is a registry field: the page author sets it to the figure's
place in the page's numbering. The page cites the figure by its id with an HTML
link, `<a href="#fig-<name>">Figure 8</a>`: lint checks a Markdown link against
the page's source, which does not hold the included fragment's ids. The page
lists `build-sheet.css` (it loads IBM Plex) and `../site/assets/vs-figures.css`
in `page_css`, and `vs-explore` in `components`.

`claim(page, phrase, inputs)` registers a sentence a page states, with the
values it takes from the data; `--check` fails when the page no longer
contains the sentence filled from the current data.

Stdlib only, plus the kit's `tooling/figure_themes.py` and `tooling/svg_figures.py`.
"""
from __future__ import annotations

import hashlib
import html
import json
import math
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

REPO = Path(__file__).resolve().parents[2]
# figure_themes reads the project's site.toml from here, not from the working directory.
os.environ.setdefault("DOCSITE_PROJECT_ROOT", str(REPO))
sys.path.insert(0, str(REPO / ".docs-kit" / "tooling"))
from figure_themes import palette  # noqa: E402
from svg_figures import MONO, SANS, generated_header  # noqa: E402

SCRIPT = "scripts/docs_figures"
DATA = "src/data"                       # the folder named in fragments and the manifest, whatever --data reads
FRAGMENTS = REPO / "docs" / "site" / "fragments"
MANIFEST = FRAGMENTS / "manifest.json"

P = palette("dark", root=REPO)
INK, SUB, DIM, LINE, PANEL, BG = P.ink, P.sub, P.dim, P.line, P.panel, P.bg

# ── One colour per meaning, in every figure ───────────────────────────────────────────────
# Hue marks the model family and nothing else. Trained and held-out rack slots are told
# apart by fill (solid, hatched), never by hue. Blue and violet are close for a reader
# with a colour deficiency, so every π0.5 and Isaac mark is named in text as well. The hues follow the website (src/styles/global.css: --m-pi05 blue, --m-isaac violet, --m-flux orange).
#   palette name   meaning                                         where it holds
MEANINGS = {
    "pi05": (P.blue, "π0.5 models", "every figure"),
    "isaac": (P.violet, "Isaac 0.5 models", "every figure"),
    "flux": (P.warm, "FLUX 3 Action models", "every figure"),
    "single": (P.accent, "the one series of a figure that shows a single kind", "every figure"),
    "shared": (P.sub, "shared, or not tested (grey; dim for faint marks)", "every figure"),
    "problem": (P.alert, "a problem only, with a label; never a series", "every figure"),
}
FAMILY_NAME = {"pi05": "π0.5", "isaac": "Isaac 0.5", "flux": "FLUX 3 Action"}
FILL_STYLES = {"trained": "solid fill", "held_out": "hatched fill, dashed outline", "untried": "dashed grey outline"}


def family_color(family: str) -> str:
    return MEANINGS[family][0]


# A run drawn in a darker shade of its family's colour on every figure, so that it stays
# told apart from the run it is compared with most (docs/development/conventions.md).
SECOND_SHADE = {"Mango Pudding": "#388bfd"}   # π0.5 B, beside Plain Bagel (π0.5 A)


def run_color(family: str, name: str) -> str:
    return SECOND_SHADE.get(name, family_color(family))


# ── Sizes ──────────────────────────────────────────────────────────────────────────────────
@dataclass(frozen=True)
class Size:
    variant: str   # "wide" or "phone"
    w: int         # viewBox width
    label: float   # labels and numbers
    head: float    # panel headings
    pad: float     # outer margin


# The wide SVG shows from 842 px of chapter up: 19-unit labels in 1200 units stay at 13 px or more.
# The phone SVG fills a 390 px phone's figure of about 306 px: 16 units in 420 stay at 11.6 px.
WIDE = Size("wide", 1200, 19, 22, 24)
PHONE = Size("phone", 420, 16, 17.5, 14)
VARIANTS = (WIDE, PHONE)


def wide(w: int) -> Size:
    """A wide drawing on a narrower canvas, for a figure that does not need the whole column: it
    shows at w/1200 of the column's width, so its labels stay the size of a full figure's.
    Draw code tells the variants apart by `size.variant`, never by `size.variant == "wide"`."""
    assert 360 <= w <= 1200, w
    return Size("wide", w, WIDE.label, WIDE.head, WIDE.pad)


# ── Drawing helpers ────────────────────────────────────────────────────────────────────────
def esc(s) -> str:
    return html.escape(str(s), quote=True)


def t(x, y, s, size, fill=INK, anchor="start", weight=400, mono=False, italic=False, extra=""):
    """A label; the SVG sets IBM Plex Sans, so only numbers in IBM Plex Mono name a family."""
    attrs = f' text-anchor="{anchor}"' if anchor != "start" else ""
    attrs += f' font-weight="{weight}"' if weight != 400 else ""
    attrs += f' font-family="{MONO}"' if mono else ""
    attrs += ' font-style="italic"' if italic else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size:g}" fill="{fill}"{attrs}{extra}>{esc(s)}</text>'


def rect(x, y, w, h, fill="none", stroke=None, sw=1.5, rx=0, extra=""):
    s = f' stroke="{stroke}" stroke-width="{sw:g}"' if stroke else ""
    r = f' rx="{rx:g}"' if rx else ""
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(w, 0):.1f}" height="{max(h, 0):.1f}" fill="{fill}"{s}{r}{extra}/>'


def line(x1, y1, x2, y2, stroke, sw=1.0, extra=""):
    return f'<path d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}" stroke="{stroke}" stroke-width="{sw:g}" fill="none"{extra}/>'


def titled(svg_element: str, title: str) -> str:
    """Give a mark a <title>, the value a pointer shows over it."""
    if svg_element.endswith("/>"):
        tag = re.match(r"<(\w+)", svg_element)[1]
        return f"{svg_element[:-2]}><title>{esc(title)}</title></{tag}>"
    raise ValueError("titled() takes a self-closing element")


def text_width(s: str, size: float, mono=False, weight=400) -> float:
    """An estimate of a label's width in IBM Plex, a little generous, for layout."""
    if mono:
        return len(s) * size * 0.61
    narrow = sum(1 for c in s if c in "il.,:;'|!() ·1tfjr")
    wide = sum(1 for c in s if c in "mwMW%")
    em = (len(s) - narrow - wide) * 0.56 + narrow * 0.32 + wide * 0.86
    return em * size * (1.04 if weight >= 600 else 1.0)


def wrap_text(text: str, width: float, size: float) -> list[str]:
    """A sentence broken into lines no wider than `width`, between words."""
    return wrap(text.split(" "), width, size, sep=" ")


def wrap(words: list[str], width: float, size: float, sep=" · ") -> list[str]:
    """Join phrases with `sep` into lines no wider than `width`."""
    lines, cur = [], ""
    for w in words:
        nxt = f"{cur}{sep}{w}" if cur else w
        if cur and text_width(nxt, size) > width:
            lines.append(cur)
            cur = w
        else:
            cur = nxt
    return lines + ([cur] if cur else [])


def hatch(pid: str, color: str) -> str:
    """A hatch pattern for held-out slots; its id must be unique on the page."""
    return (f'<pattern id="{pid}" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<rect width="7" height="7" fill="{color}" fill-opacity="0.16"/>'
            f'<path d="M0 0V7" stroke="{color}" stroke-width="3"/></pattern>')


def schematic(size: Size) -> str:
    """The corner label of a drawing that illustrates instead of measuring."""
    return t(size.w - size.pad, size.pad + size.label * 0.8, "schematic", size.label, DIM, "end", italic=True)


def num(value, digits=None) -> str:
    out = f"{value:.{digits}f}" if digits is not None else f"{value:g}"
    return out.replace("-", "−")


def grouped(n: int) -> str:
    return f"{n:,}"


def kstep(step: int) -> str:
    return f"{step // 1000}k" if step >= 1000 and step % 1000 == 0 else f"{step / 1000:g}k" if step >= 1000 else str(step)


def js_round(x: float) -> int:
    """Math.round, as the website rounds: halves go up."""
    return math.floor(x + 0.5)


def pct(x: float) -> str:
    return f"{js_round(100 * x)}%"


@dataclass
class Legend:
    """The legend at the top of a figure: swatches and labels, wrapped to the width.

    An item is (swatch, label) or (swatch, label, phone label); swatch(x, baseline, size) draws its mark.
    """
    items: list[tuple]

    def draw(self, size: Size, y: float, x0: float | None = None) -> tuple[str, float]:
        x0 = size.pad if x0 is None else x0
        s, gap, out = size.label, size.label * 1.4, []
        x, base = x0, y + s
        for swatch, label, *phone in self.items:
            label = phone[0] if phone and size.variant == "phone" else label
            w = s * 1.5 + 8 + text_width(label, s)
            if x > x0 and x + w > size.w - size.pad:
                x, base = x0, base + s * 1.6
            assert x + w <= size.w - size.pad + 2, f"legend label too long for the {size.variant} drawing: {label}"
            out.append(swatch(x, base, s))
            out.append(t(x + s * 1.5 + 8, base, label, s, SUB))
            x += w + gap
        return "".join(out), base + s * 0.9


def svg(sid: str, size: Size, height: float, title: str, desc: str, body: list[str], defs: str = "") -> str:
    """One drawing with its own surface; `sid` (figure, panel, variant) keeps its ids unique on the page."""
    h = math.ceil(height)
    d = f"<defs>{defs}</defs>\n" if defs else ""
    return (f'<svg class="vs-svg vs-{size.variant}" viewBox="0 0 {size.w} {h}" font-family="{SANS}" role="img" '
            f'aria-labelledby="{sid}-title {sid}-desc">\n'
            f'<title id="{sid}-title">{esc(title)}</title>\n<desc id="{sid}-desc">{esc(desc)}</desc>\n{d}'
            f'{rect(0, 0, size.w, h, PANEL, rx=14)}\n' + "\n".join(body) + "\n</svg>")


def guide(area: tuple[float, float, float, float], size: Size, color: str) -> str:
    """The pre-drawn, hidden guide line and readout of a line plot; vs-explore.js moves them.

    The plot's points are the `<circle>`s of its `.vs-pts` group, sorted by x, each with a
    `<title>` that the readout shows.
    """
    x0, y0, x1, y1 = area
    s = size.label
    return (f'<g class="vs-guide" visibility="hidden" pointer-events="none">'
            f'{line(x0, y0, x0, y1, INK, 1.2, " stroke-dasharray=\"3 3\"")}'
            f'<circle cx="{x0:.1f}" cy="{y0:.1f}" r="{s * 0.36:.1f}" fill="{color}" stroke="{PANEL}" stroke-width="2"/>'
            f'{rect(x0, y0, 10, 10, BG, LINE, 1, rx=6, extra=" fill-opacity=\"0.94\"")}'
            f'{t(x0, y0 + s * 1.5, "", s, INK, mono=True)}</g>')


def highlight(mark: str, x, y, w, h, rx=8) -> str:
    """A ring that a takeaway card lights up; hidden until then."""
    return (f'<rect class="vs-hl" data-vs-mark="{mark}" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
            f'rx="{rx:g}" fill="none" stroke="{INK}" stroke-width="2.5" stroke-dasharray="7 5" pointer-events="none"/>')


# ── Changeable figures ─────────────────────────────────────────────────────────────────────
@dataclass
class Option:
    value: str
    label: str
    when: str | None = None      # "key=value": shown only in that state
    color: str | None = None     # a dot before the label; the label always names the option
    default: bool = False        # picked when the row's value becomes hidden


@dataclass
class Row:
    key: str
    label: str
    options: list[Option]
    when: str | None = None      # "key=value" or "key!=value": the whole row
    multi: bool = False          # on/off buttons, each showing or hiding its layer() groups;
    #                              the state is the set of values that are on, the options
    #                              with default=True at the start and without JavaScript


@dataclass
class Panel:
    key: str
    title: str                   # what the panel shows, announced when it appears
    wide: str
    phone: str


@dataclass
class Takeaway:
    title: str
    text: str
    state: dict[str, str]
    marks: list[str]


def layer(key: str, value: str, body: str, on: bool) -> str:
    """A group of marks that the on/off row `key` shows while its button `value` is on.

    `on` is its state at the start and without JavaScript; it must agree with the option's
    default. One drawing holds every layer, so turning 9 curves on and off costs 9 groups,
    not 512 pre-drawn panels.
    """
    off = "" if on else ' class="vs-layer-off"'
    return f'<g data-vs-layer="{esc(key)}={esc(value)}"{off}>{body}</g>'


def clickable(body: str, sets: dict[str, str], label: str) -> str:
    """A mark the reader can click or press Enter on, setting the figure's rows as a takeaway
    card does, for example a model in a family tree. `label` names what it picks, for a
    screen reader; a value of an on/off row is the space-separated list of values that are on."""
    parts = ";".join(f"{k}={v}" for k, v in sets.items())
    return (f'<g class="vs-pick" data-vs-set="{esc(parts)}" role="button" tabindex="0" '
            f'aria-label="{esc(label)}">{body}</g>')


def static_body(panel: Panel) -> str:
    """A figure that does not change: its wide and phone drawing."""
    return f'<div class="vs-stage">\n<div class="vs-panel">\n{panel.wide}\n{panel.phone}\n</div>\n</div>'


def explorer_body(fid: str, rows: list[Row], panels: list[Panel], state: dict[str, str], show: str,
                  compare: str | None = None, takeaways: list[Takeaway] = ()) -> str:
    """Controls and pre-drawn panels of a figure the reader can change.

    `show` and `compare` name a panel from the state, such as "{run}"; a row that is
    hidden gives its key no value. Without JavaScript the controls stay hidden and the
    default panel shows.
    """
    keys = {p.key for p in panels}
    assert len(keys) == len(panels), f"{fid}: two panels share a key"
    fill = lambda tpl: re.sub(r"\{([\w-]+)\}", lambda m: state.get(m[1], ""), tpl)
    default = fill(show)
    assert default in keys, f"{fid}: the default state shows no panel ({default})"
    out = ['<div class="vs-controls" data-vs-controls hidden>']
    for row in rows:
        values = [o.value for o in row.options]
        assert len(set(values)) == len(values), f"{fid}: row {row.key} repeats a value"
        when = f' data-vs-when="{esc(row.when)}"' if row.when else ""
        when += " data-vs-multi" if row.multi else ""
        rid = f"{fid}-row-{row.key}"
        out.append(f'<div class="vs-row" data-vs-key="{esc(row.key)}"{when} role="group" aria-labelledby="{rid}">'
                   f'<span class="vs-row-label" id="{rid}">{esc(row.label)}</span><div class="vs-seg" data-reader-horizontal>')
        for o in row.options:
            attrs = f' data-vs-when="{esc(o.when)}"' if o.when else ""
            attrs += " data-vs-default" if o.default else ""
            if row.multi:
                assert not o.when, f"{fid}: an on/off button cannot depend on another row"
                pressed = "true" if o.default else "false"
            else:
                pressed = "true" if state.get(row.key) == o.value else "false"
            dot = f'<i class="vs-dot" style="--c:{o.color}" aria-hidden="true"></i>' if o.color else ""
            out.append(f'<button type="button" class="vs-btn" data-vs-value="{esc(o.value)}"{attrs} '
                       f'aria-pressed="{pressed}">{dot}{esc(o.label)}</button>')
        out.append("</div></div>")
    if takeaways:
        cid = f"{fid}-takeaways"
        out.append(f'<div class="vs-cards" role="group" aria-labelledby="{cid}">'
                   f'<span class="vs-row-label" id="{cid}">Takeaways</span><div class="vs-card-list">')
        for k in takeaways:
            target = fill_state(show, {**state, **k.state})
            assert target in keys, f"{fid}: takeaway {k.title!r} shows no panel"
            sets = ";".join(f"{a}={b}" for a, b in k.state.items())
            out.append(f'<button type="button" class="vs-card" data-vs-set="{esc(sets)}" '
                       f'data-vs-marks="{esc(" ".join(k.marks))}" aria-pressed="false">'
                       f'<b>{esc(k.title)}</b><span>{esc(k.text)}</span></button>')
        out.append("</div></div>")
    out.append('<p class="vs-status" aria-live="polite"></p></div>')
    attrs = f' data-vs-show="{esc(show)}"' + (f' data-vs-compare="{esc(compare)}"' if compare else "")
    out.append(f'<div class="vs-stage" data-vs-stage{attrs}>')
    for p in panels:
        cls = "vs-panel is-default" if p.key == default else "vs-panel"
        hidden = "" if p.key == default else " hidden"
        out.append(f'<div class="{cls}" data-vs-panel="{esc(p.key)}" data-vs-title="{esc(p.title)}"{hidden}>\n'
                   f'{p.wide}\n{p.phone}\n</div>')
    out.append("</div>")
    return "\n".join(out)


def fill_state(tpl: str, state: dict[str, str]) -> str:
    return re.sub(r"\{([\w-]+)\}", lambda m: state.get(m[1], ""), tpl)


# ── Data, registry and output ──────────────────────────────────────────────────────────────
def source_path(name: str) -> str:
    """An input's repository path: a bare name is a file of src/data/, a name with a slash a
    repository file, such as a record whose dates a figure draws."""
    return name if "/" in name else f"{DATA}/{name}"


class Data:
    """The JSON files a run reads, from `src/data/` or the folder `--data` names, and the
    records a figure names by their repository path."""

    def __init__(self, folder: Path):
        self.folder = Path(folder)
        self._json: dict[str, object] = {}

    def file(self, name: str) -> Path:
        return REPO / name if "/" in name else self.folder / name

    def json(self, name: str):
        if name not in self._json:
            self._json[name] = json.loads(self.file(name).read_text(encoding="utf-8"))
        return self._json[name]

    def text(self, name: str) -> str:
        return self.file(name).read_text(encoding="utf-8")

    def sha256(self, name: str) -> str:
        return hashlib.sha256(self.file(name).read_bytes()).hexdigest()


@dataclass
class Drawn:
    body: str      # the figure's content: controls and panels, or one static panel
    caption: str   # trusted HTML, without the number and the generator sentence
    title: str     # what the figure shows, for its labelled region


@dataclass
class Figure:
    number: int
    page: str               # the topic folder: docs/topics/<page>/index.md
    name: str               # fragments/<page>/<name>.html; the figure's id is fig-<name>
    inputs: tuple[str, ...]  # file names under src/data/, or repository paths of records
    draw: Callable[[Data], Drawn]
    module: str = ""

    @property
    def fid(self) -> str:
        return f"fig-{self.name}"

    @property
    def fragment(self) -> Path:
        return FRAGMENTS / self.page / f"{self.name}.html"


@dataclass
class Claim:
    page: str                         # repository path of the page, such as docs/topics/results/index.md
    phrase: str                       # the sentence as the page writes it, with {} for each value
    inputs: tuple[str, ...]
    values: Callable[[Data], tuple]
    module: str = ""


FIGURES: list[Figure] = []
CLAIMS: list[Claim] = []
PREMISES: list[str] = []  # takeaways left out because the data no longer says what they say


def premise(holds: bool, what: str) -> bool:
    """A takeaway's premise: when the data no longer gives it, the card is left out and the run says so.

    Structural facts, such as counts that must add up, stay `assert`s: they stop the run.
    """
    if not holds:
        PREMISES.append(f"takeaway left out, the data no longer says: {what}")
    return holds


def figure(number: int, page: str, name: str, inputs: list[str]):
    """Register a figure: `@figure(8, "training", "model-explorer", ["training.json"])`."""
    def register(draw):
        FIGURES.append(Figure(number, page, name, tuple(inputs), draw, module=draw.__module__))
        return draw
    return register


def claim(page: str, phrase: str, inputs: list[str]):
    """Register a page's sentence and the values it takes from the data, in the order of its {}."""
    def register(values):
        CLAIMS.append(Claim(page, phrase, tuple(inputs), values, module=values.__module__))
        return values
    return register


def fragment_html(fig: Figure, drawn: Drawn, data: Data) -> str:
    sources = [source_path(name) for name in fig.inputs]
    hashes = [data.sha256(name) for name in fig.inputs]
    files = ", ".join(f"<code>{esc(s)}</code>" for s in sources)
    changeable = " vs-explore" if "data-vs-controls" in drawn.body else ""
    # A figure whose wide drawings use a narrower canvas than 1200 units shows narrower, controls and
    # caption included, so its labels keep the size of a full figure's (core.wide).
    widths = [int(w) for w in re.findall(r'class="vs-svg vs-wide" viewBox="0 0 (\d+) ', drawn.body)]
    narrow = (f' style="--vs-w:{max(widths) / WIDE.w * 100:.2f}%"'
              if widths and max(widths) < WIDE.w else "")
    return (generated_header(SCRIPT, sources) +
            f'<figure class="vs-fig{changeable}{" vs-narrow" if narrow else ""}"{narrow} id="{fig.fid}" '
            f'data-source="{esc(" ".join(sources))}" '
            f'data-sha256="{" ".join(hashes)}">\n{drawn.body}\n'
            f'<figcaption><b>Figure {fig.number}.</b> {drawn.caption} Generated by <code>{SCRIPT}</code> '
            f'from {files}.</figcaption>\n</figure>\n')


def outputs(data: Data) -> dict[Path, str]:
    files, manifest = {}, {}
    ids = [(f.page, f.fid) for f in FIGURES]
    assert len(set(ids)) == len(ids), "two figures of one page share a name"
    for fig in FIGURES:
        drawn = fig.draw(data)
        files[fig.fragment] = fragment_html(fig, drawn, data)
        manifest[fig.fragment.relative_to(FRAGMENTS).as_posix()] = {
            "script": SCRIPT, "module": f"{SCRIPT}/{fig.module.rsplit('.', 1)[-1]}.py",
            "page": f"docs/topics/{fig.page}/index.md", "figure": fig.number, "id": fig.fid,
            "inputs": [{"path": source_path(n), "sha256": data.sha256(n)} for n in fig.inputs]}
    files[MANIFEST] = json.dumps(dict(sorted(manifest.items())), indent=2, ensure_ascii=False) + "\n"
    return files


def page_text(page: str) -> str:
    """A page's rendered part as written: no frontmatter, nothing below `<!-- page-end -->`, spaces collapsed."""
    text = (REPO / page).read_text(encoding="utf-8")
    if text.startswith("+++"):
        text = text.split("+++", 2)[2]
    return " ".join(text.split("<!-- page-end -->", 1)[0].split())


def check_claims(data: Data) -> list[str]:
    problems = []
    for c in CLAIMS:
        values = c.values(data)
        expected = c.phrase.format(*values)
        if not (REPO / c.page).is_file():
            problems.append(f"{c.page}: page missing; it should state “{expected}” ({c.module})")
        elif expected not in page_text(c.page):
            problems.append(f"{c.page}: no longer states “{expected}”, which {', '.join(f'{DATA}/{i}' for i in c.inputs)} "
                            f"gives now; fix the page, or the claim in {SCRIPT}/{c.module.rsplit('.', 1)[-1]}.py")
    return problems


def generated_by_us(path: Path) -> bool:
    try:
        return path.read_text(encoding="utf-8").startswith(f"<!-- Generated by {SCRIPT} ")
    except (OSError, UnicodeDecodeError):
        return False


def run(check: bool, data_dir: Path) -> int:
    """0: all current. 1: --check found a fragment that differs, is missing or is orphaned.
    2: the figures are current or written, but a page's claim or a takeaway's premise no longer holds."""
    data = Data(data_dir)
    PREMISES.clear()
    files = outputs(data)
    stale = []
    for path, text in files.items():
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current != text:
            stale.append((path, "missing" if current is None else "differs"))
            if not check:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8", newline="\n")
    orphans = [p for p in sorted(FRAGMENTS.rglob("*.html")) if p not in files and generated_by_us(p)]
    claims = check_claims(data) + PREMISES
    rel = lambda p: p.relative_to(REPO).as_posix()
    if check:
        for path, why in stale:
            print(f"{rel(path)}: {why}; run python3 {SCRIPT}")
    else:
        print(f"wrote {len(stale)} of {len(files)} files" + "".join(f"\n  {rel(p)}" for p, _ in stale))
    for p in orphans:
        print(f"{rel(p)}: written by {SCRIPT} but no figure draws it any more; delete it once no page includes it")
    for problem in claims:
        print(problem)
    if check and (stale or orphans):
        return 1
    if claims:
        return 2
    if check:
        print(f"{len(FIGURES)} figures and {len(CLAIMS)} claims are current.")
    return 0
