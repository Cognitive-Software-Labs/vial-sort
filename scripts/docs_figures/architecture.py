"""Figures of the Architecture pages (docs/topics/system/<page>/index.md): from a typed command
to arm motion, the code, and the how-tos.

The pages explain the architecture record, docs/topics/architecture/architecture.md, which was
written from the code. What is checked against the record, and what is not:

- checked: every card under a drawing (quoted with `q` or read from a record table with
  `table`), every table a figure draws from, the settings and file counts it plots, and the
  phrases a figure asserts with `q`; a run stops when the record no longer says them;
- not checked: the short titles and subtitles of the boxes, which paraphrase the cards, and the
  legends and captions, which the page author keeps in step by hand.

The file counts come from the record's dated readings at commit 190d318, not from the live tree.
"""
from __future__ import annotations

import re

import core
import overview
from arch_parts import ACCENT, ALERT, PHONE, B, Diagram, F, L, stacked_card
from core import DIM, INK, LINE, SUB, WIDE, Drawn, Option, Panel, Row, Size, figure, line, rect, t, text_width

REC = "docs/topics/architecture/architecture.md"
CMD = "system/command-to-motion"
CODE = "system/the-code"
HOW = "system/how-to"
BLUE, VIOLET, ORANGE = core.family_color("pi05"), core.family_color("isaac"), core.family_color("flux")
FAMILY_COLOR = {"pi05": BLUE, "isaac": VIOLET, "flux": ORANGE}
ALL = frozenset(FAMILY_COLOR)


# ── Reading the record ─────────────────────────────────────────────────────────────────────
def plain(md: str) -> str:
    """Record text as a drawing prints it: no code ticks, no emphasis, links as their text."""
    md = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", md)
    return md.replace("`", "").replace("**", "")


def _flat(data: core.Data) -> str:
    return " ".join(plain(data.text(REC)).split())


def q(data: core.Data, phrase: str) -> str:
    """The phrase, after checking that the record states it, word for word."""
    assert " ".join(phrase.split()) in _flat(data), f"{REC} no longer says “{phrase}”; fix the figure or the page"
    return phrase


def table(data: core.Data, heading: str, path: str = REC) -> list[list[str]]:
    """The first table under a heading of a record, any level, as rows of cells (header first)."""
    text = data.text(path)
    m = re.search(rf"^#+ {re.escape(heading)}\n", text, re.M)
    assert m, f"{path} has no heading “{heading}”"
    rows = []
    for ln in text[m.end():].splitlines():
        if ln.startswith("|"):
            cells = [c.strip() for c in re.split(r"(?<!\\)\|", ln.strip().strip("|"))]
            if not all(set(c) <= set("-: ") for c in cells):
                rows.append([c.replace("\\|", "|") for c in cells])
        elif rows:
            break
        elif ln.startswith("#"):
            break
    assert rows, f"no table under “{heading}”"
    return rows


def cell(rows: list[list[str]], row: str, col: str) -> str:
    head = rows[0]
    for r in rows[1:]:
        if plain(r[0]) == row:
            return r[head.index(col)]
    raise AssertionError(f"no row “{row}” in the table")


def clean(md: str) -> str:
    """A cell without its evidence: parentheses that name a file or a line go."""
    md = re.sub(r"\s*\((?:[^()]*?(?:\.py|\.sh|\.md|\.json|\.sbatch|\.yml|:\d)[^()]*?)\)", "", md)
    return plain(md).strip().rstrip(".")


FAMILY_ROW = Row("family", "Model family", [Option("pi05", "π0.5", color=BLUE), Option("isaac", "Isaac 0.5", color=VIOLET),
                                            Option("flux", "FLUX 3 Action", color=ORANGE)])
FAMILY_COL = {"pi05": "pi05", "isaac": "Isaac", "flux": "FLUX"}


def settings(data: core.Data) -> list[list[str]]:
    return table(data, "Each family's settings")


def setting(data: core.Data, row: str, fam: str) -> str:
    return clean(cell(settings(data), row, FAMILY_COL[fam]))


def launcher_facts(data: core.Data, fam: str) -> list[tuple[str, str]]:
    return [("Policy runs", setting(data, "Where the policy runs", fam)),
            ("Cameras", setting(data, "Cameras it reads", fam)),
            ("Chunk", setting(data, "Actions in a chunk", fam)),
            ("Run per chunk", setting(data, "Actions run before the next chunk", fam)),
            ("Upload", setting(data, "Upload after /stop", fam))]


# ══ Page 1: from a typed command to arm motion ═════════════════════════════════════════════
@figure(1, CMD, "path", [REC])
def path(data: core.Data) -> Drawn:
    stages = table(data, "The path, stage by stage")
    typed = table(data, "How the typed command reaches the policy")
    s_ = lambda name, col: clean(cell(stages, name, col))
    fam = {"pi05": frozenset({"pi05"}), "isaac": frozenset({"isaac"}), "flux": frozenset({"flux"})}
    # The wide grid has four columns, so that the card fits beside it: the operator's two steps and the
    # Isaac server, which the stand-in beside it asks, at the left, then Isaac 0.5, π0.5 and FLUX 3 Action.
    boxes = [
        B("run", "You start the menu", "bash lab/rollout/rollout.sh", at=(0, 0), short="You start", wsub="rollout.sh",
          facts=[("Command", q(data, "bash lab/rollout/rollout.sh")), ("Where", q(data, "the workstation")),
                 ("Or directly", q(data, "RUN_DIR=outputs/isaac_expert_ws212_5cam_b12_26000 bash lab/rollout/isaac.sh 26000"))]),
        B("menu", "Menu", "rollout_menu.py", at=(1, 0), span=(3, 1),
          facts=[("Files", s_("Menu", "File")), ("What it does", s_("Menu", "What it hands on")),
                 ("Training?", q(data, "The menu warns and asks before it starts a rollout while a training runs on the GPU"))]),
        B("l_pi05", "pi05.sh", "lab/rollout/", at=(2, 1), lit=fam["pi05"], mono=True, facts=launcher_facts(data, "pi05")),
        B("l_isaac", "isaac.sh", "lab/rollout/", at=(1, 1), lit=fam["isaac"], mono=True,
          facts=launcher_facts(data, "isaac")),
        B("l_flux", "flux.sh", "lab/rollout/", at=(3, 1), lit=fam["flux"], mono=True, facts=launcher_facts(data, "flux")),
        B("dev", "Devices and home pose", "ws_devices.sh, then home_arm.py", at=(1, 2), span=(3, 1), short="Devices",
          facts=[("Devices", s_("Devices", "What it hands on")), ("Home pose", s_("Home pose", "What it hands on"))]),
        B("type", "You type", "/go R3 L1", at=(0, 3),
          facts=[("/t R3 L1", clean(cell(typed, "/t R3 L1", "What happens"))),
                 ("/go R3 L1", clean(cell(typed, "/go R3 L1", "What happens"))),
                 ("Where", q(data, "the session reads what the operator types in its terminal"))]),
        B("session", "Session", "rollout_logged.py, LeRobot's interactive rollout with a session log", at=(1, 3), span=(3, 1),
          facts=[("Files", s_("Session", "File")), ("Hands on", s_("Session", "What it hands on"))]),
        B("p_pi05", "π0.5 checkpoint", "on the GPU, in the session's process", at=(2, 4), lit=fam["pi05"], short="π0.5",
          wsub="GPU, in the session",
          facts=[("Runs", setting(data, "Where the policy runs", "pi05")), ("Gives", q(data, "A chunk of joint targets"))]),
        B("standin", "isaac_remote stand-in", "on the CPU, in the session's process", at=(1, 4), lit=fam["isaac"],
          wsub="CPU, in the session",
          short="Stand-in", facts=[("What it is", q(data, "a stand-in policy, isaac_remote, on the CPU, which asks "
                                                            "lab/rollout/isaac/isaac_server.py in a second process")),
                                   ("Why", q(data, "Isaac 0.5 runs only in Perceptron's LeRobot, with its own torch and "
                                                   "transformers, so it cannot load in the session's environment"))]),
        B("server", "isaac_server.py", "second process, ~/isaac/lerobot/.venv, GPU", at=(0, 4), lit=fam["isaac"], mono=True,
          wsub="own process, GPU",
          short="Isaac server",
          facts=[("Link", q(data, "The two talk over a Unix-domain socket in a temporary folder, with a random 32-byte key; "
                                  "no network port is opened")),
                 ("Answer", q(data, "The answer is a 60 × 6 chunk in degrees, in the project's joint convention, "
                                    "and the milliseconds it took"))]),
        B("p_flux", "FLUX 3 Action checkpoint", "on the GPU, in the session's process", at=(3, 4), lit=fam["flux"],
          wsub="GPU, in the session",
          short="FLUX", facts=[("Runs", setting(data, "Where the policy runs", "flux")),
                               ("Gives", q(data, "A chunk of joint targets"))]),
        B("arm", "SO-101 follower", "one joint target per tick, 30 ticks a second", at=(1, 5), span=(3, 1), short="Arm",
          facts=[("Arm", s_("Arm", "File")), ("Gets", s_("Arm", "What it hands on"))]),
    ]
    links = [L("run", "menu"), L("menu", "l_pi05", lit=fam["pi05"]), L("menu", "l_isaac", lit=fam["isaac"]),
             L("menu", "l_flux", lit=fam["flux"]), L("l_pi05", "dev", lit=fam["pi05"]), L("l_isaac", "dev", lit=fam["isaac"]),
             L("l_flux", "dev", lit=fam["flux"]), L("dev", "session"), L("type", "session"),
             L("session", "p_pi05", "frames, joints, task", lit=fam["pi05"]), L("session", "standin", lit=fam["isaac"]),
             L("session", "p_flux", lit=fam["flux"]), L("standin", "server", "socket", lit=fam["isaac"]),
             L("p_pi05", "arm", "joint targets", lit=fam["pi05"]), L("standin", "arm", lit=fam["isaac"]),
             L("p_flux", "arm", lit=fam["flux"])]
    q(data, "Nothing the policy reads or sends crosses the network while the arm moves")
    d = Diagram("fig-path", boxes, links, "From a typed command to arm motion",
                "Two things the operator does, start the menu and type a command, lead through the menu, one launcher "
                "per model family, the devices and home pose, the session, the policy and the arm. Pick a model family "
                "to light its path; pick a stage to read its file and what it hands on.",
                cols=4, light=FAMILY_ROW, light_color=FAMILY_COLOR, pick_label="Stage", pick="session",
                light_state={"family": "pi05"}, gap_y=1.2, gap_x=1.3, card="beside", card_w=300,
                phone_order=["run", "menu", "l_pi05", "l_isaac", "l_flux", "dev", "type", "session", "p_pi05", "standin",
                             "server", "p_flux", "arm"])
    caption = ("The path from a typed command to the arm. Pick a model family to light its path and dim the others; "
               "pick a stage, or click or press Enter on its box, to read its file and what it hands on. Everything "
               "here runs on the workstation; Isaac 0.5's server is a second process there, not a second machine. From "
               "the record's stage and settings tables.")
    return d.drawn(caption)


@figure(2, CMD, "checks", [REC])
def checks(data: core.Data) -> Drawn:
    rows = table(data, "Before the arm moves")
    fams = {"all three": ALL, "Isaac 0.5": frozenset({"isaac"}), "π0.5 and Isaac 0.5": frozenset({"pi05", "isaac"}),
            "FLUX 3 Action": frozenset({"flux"}), "all three, unless --no-home": ALL}
    boxes, links, prev = [], [], []
    layout = [(0, 0, 2), (0, 1, 1), (1, 1, 1), (0, 2, 2), (0, 3, 1), (1, 3, 1), (0, 4, 2)]
    for i, (r, (c, rr, sp)) in enumerate(zip(rows[1:], layout)):
        who = fams[plain(r[1])]
        key = f"c{i}"
        title = plain(r[0])
        boxes.append(B(key, title, plain(r[1]), at=(c, rr), span=(sp, 1), lit=None if who == ALL else who,
                       short=f"Check {i + 1}", facts=[("Check", title), ("Families", plain(r[1])),
                                                      ("Where", ", ".join(x.strip("`") for x in r[2].split("; ")))]))
    q(data, "Then the session loads the model once, and the arm does not move until the operator types /start or /go")
    boxes.append(B("load", "The model loads once; the arm waits for /start or /go", "for Isaac 0.5, in the server",
                   at=(0, 5), span=(2, 1), short="Then",
                   facts=[("Then", q(data, "Then the session loads the model once, and the arm does not move until the "
                                           "operator types /start or /go"))]))
    isaac, pi_is, flux = frozenset({"isaac"}), frozenset({"pi05", "isaac"}), frozenset({"flux"})
    links = [L("c0", "c1", lit=isaac), L("c1", "c2", lit=isaac), L("c2", "c3", lit=isaac),
             L("c0", "c3", lit=frozenset({"pi05", "flux"}), phone=True),
             L("c3", "c4", lit=pi_is), L("c3", "c5", lit=flux), L("c4", "c6", lit=pi_is), L("c5", "c6", lit=flux),
             L("c6", "load")]
    d = Diagram("fig-checks", boxes, links, "What a launcher checks before the arm moves",
                "The checks of the three launchers, in the order they run; a launcher stops at the first that fails. "
                "Pick a model family to light the checks its launcher makes.",
                cols=2, light=FAMILY_ROW, light_color=FAMILY_COLOR, pick_label="Check", pick="c2",
                light_state={"family": "isaac"}, gap_y=1.6, card="beside", card_w=400)
    caption = ("What each launcher checks before the arm moves, in order; it stops at the first check that fails. Pick a "
               "model family to light its checks: only Isaac 0.5 checks the GPU's free memory and the weights in "
               "<code>hf_model/</code>, and FLUX 3 Action looks only for its scene camera and <code>wrist</code>. From "
               "the record's table of checks.")
    return d.drawn(caption)


@figure(3, CMD, "machines", [REC])
def machines(data: core.Data) -> Drawn:
    isaac = frozenset({"isaac"})
    up = frozenset({"pi05", "isaac"})
    q(data, "Every camera is opened at 640 × 480 pixels, 30 frames a second")
    session_facts = {f: [("Policy", setting(data, "Where the policy runs", f)),
                         ("Cameras", setting(data, "Cameras it reads", f))] for f in FAMILY_COLOR}
    boxes = [
        B("term", "Terminal", "where you type /go, /note, /stop", at=(0, 0), wsub="/go, /note, /stop",
          facts=[("What", q(data, "the session reads what the operator types in its terminal")),
                 ("Not verified", q(data, "The launchers turn the viewer off \"over ssh\""))]),
        B("session", "Session process", "lab/.venv: rollout_logged.py", at=(1, 0), span=(1, 2), facts=session_facts),
        B("server", "Isaac server process", "~/isaac/lerobot/.venv, on the GPU", at=(2, 0), lit=isaac, short="Isaac server",
          wsub="its own venv, GPU",
          facts=[("Started by", q(data, "The stand-in starts isaac_server.py with ~/isaac/lerobot/.venv/bin/python, in its "
                                        "own process group, with HF_HUB_OFFLINE=1")),
                 ("Link", q(data, "The two talk over a Unix-domain socket in a temporary folder, with a random 32-byte "
                                  "key; no network port is opened"))]),
        B("cams", "Five cameras", "USB, 640 × 480, 30 frames a second", at=(0, 1), wsub="USB, 640 × 480",
          facts=[("Opened at", q(data, "Every camera is opened at 640 × 480 pixels, 30 frames a second")),
                 ("Found by", q(data, "lab/rig/ws_devices.sh, sourced by the launcher, with lab/rig/ws_cams.py"))]),
        B("data", "Data folder ~/lerobot", "the recording and the session log, under outputs/", at=(2, 1), short="Data folder",
          wsub="recording, session log",
          facts=[("Holds", q(data, "Datasets, recordings, checkpoints, training logs")),
                 ("Upload", q(data, "After the session, the π0.5 and Isaac 0.5 launchers upload the recording to Hugging "
                                    "Face; the FLUX 3 Action launcher has no upload step"))]),
        B("arm", "SO-101 follower", "USB serial", at=(1, 2), short="Arm",
          facts=[("Gets", q(data, "One joint target per tick, 30 ticks a second"))]),
        B("hf", "Public dataset repository", "after /stop, with a card", at=(2, 3), lit=up, short="Hugging Face",
          facts=[("What", q(data, "It creates a public dataset repository, uploads the folder, writes a card that links "
                                  "the checkpoint's other sessions, and checks every file arrived")),
                 ("Decided", q(data, "That every recorded session goes to Hugging Face, public, is Sari Abdan's decision "
                                     "of 2026-11-24"))]),
    ]
    links = [L("term", "session", "typed lines"), L("cams", "session", "frames"), L("session", "arm", "joint targets"),
             L("session", "server", "socket", lit=isaac), L("session", "data", "files"),
             L("data", "hf", "after /stop", lit=up)]
    frames = [F("The workstation", ["term", "session", "server", "cams", "data", "arm"]), F("Hugging Face", ["hf"])]
    d = Diagram("fig-machines", boxes, links, "Which process runs where during a rollout",
                "The workstation holds the terminal, the cameras, the arm, the session process, for Isaac 0.5 a second "
                "process with the model, and the data folder; after the session the π0.5 and Isaac 0.5 launchers "
                "upload the recording to Hugging Face, and the FLUX 3 Action launcher has no upload step.",
                cols=3, frames=frames, light=FAMILY_ROW, light_color=FAMILY_COLOR, pick_label="Part", pick="server",
                light_state={"family": "isaac"},
                phone_order=["term", "cams", "session", "server", "arm", "data", "hf"], gap_y=2.0, card="beside",
                card_w=340)
    caption = ("Which process runs where in a rollout. Everything is on the workstation; pick Isaac 0.5 to see its "
               "second process, which the session reaches over a Unix-domain socket, not over the network. After "
               "<code>/stop</code> the π0.5 and Isaac 0.5 launchers upload the recording; the FLUX 3 Action launcher "
               "has no upload step. Click or press Enter on a box for its card.")
    return d.drawn(caption)


@figure(4, CMD, "isaac-hop", [REC])
def isaac_hop(data: core.Data) -> Drawn:
    steps = [
        ("s_start", "Stand-in: start", "isaac_server.py in the Isaac environment", (0, 0),
         "The stand-in starts isaac_server.py with ~/isaac/lerobot/.venv/bin/python, in its own process group, with "
         "HF_HUB_OFFLINE=1"),
        ("v_load", "Server: load", "the checkpoint, then one throwaway chunk", (1, 0),
         "The server loads the checkpoint, makes one throwaway chunk so the first take does not pay for warming up, "
         "and waits"),
        ("v_ready", "Server: listen", "a Unix-domain socket, a random key", (1, 1),
         "The two talk over a Unix-domain socket in a temporary folder, with a random 32-byte key; no network port is "
         "opened"),
        ("s_wait", "Stand-in: connect", "it waits up to 900 s", (0, 1), "The stand-in waits up to 900 s for it"),
        ("s_req", "Stand-in: ask", "when its queue is empty", (0, 2),
         "Each request is {\"op\": \"chunk\"} with Isaac's clock t, the task, the six joint positions and one raw frame "
         "per image slot"),
        ("v_pred", "Server: predict", "joints to Isaac's convention and back", (1, 2),
         "The server converts the joints to Isaac's convention and back, with signs [1, -1, 1, 1, 1, 1] and offsets "
         "[0, 90, 90, 0, 0, 0]"),
        ("v_chunk", "Server: answer", "a 60 × 6 chunk in degrees", (1, 3),
         "The answer is a 60 × 6 chunk in degrees, in the project's joint convention, and the milliseconds it took"),
        ("s_queue", "Stand-in: queue", "the first 30, one a tick", (0, 3),
         "asks the server when the queue is empty, queues the first n_action_steps actions and returns one"),
        ("s_close", "Stand-in: close", "at the end of the session", (0, 4),
         "It exits on {\"op\": \"close\"}, or when the process that started it is gone"),
        ("v_exit", "Server: exit", "also when its parent is gone", (1, 4),
         "It exits on {\"op\": \"close\"}, or when the process that started it is gone"),
    ]
    boxes = [B(k, ti, sub, at=at, facts=[("Record", q(data, fact))]) for k, ti, sub, at, fact in steps]
    links = [L("s_start", "v_load", "start"), L("v_load", "v_ready"), L("v_ready", "s_wait", "ready"),
             L("s_wait", "s_req"), L("s_req", "v_pred", "request"), L("v_pred", "v_chunk"),
             L("v_chunk", "s_queue", "chunk"), L("s_queue", "s_close", dash=True), L("s_close", "v_exit", "close")]
    frames = [F("Session process, lab/.venv", [k for k, *_ in steps if k[0] == "s"]),
              F("Isaac server process, ~/isaac/lerobot/.venv", [k for k, *_ in steps if k[0] == "v"])]
    d = Diagram("fig-isaac-hop", boxes, links, "How the session talks to the Isaac server",
                "Two processes on the workstation: the session's stand-in starts the server, which loads the "
                "checkpoint and listens on a Unix-domain socket; the stand-in asks for a chunk whenever its queue is "
                "empty and gets 60 actions back; at the end it closes the server.",
                cols=2, frames=frames, pick_label="Step", pick="s_req", card_label_w=110, schematic=True,
                phone_order=[k for k, *_ in steps], gap_y=1.6, card="beside", card_w=300)
    caption = ("How the session's stand-in and the Isaac server talk: two processes on the workstation, one per Python "
               "environment, over a Unix-domain socket with a random key. Pick a step, or click or press Enter on "
               "its box, for the record's words. The dashed arrow is the session's end; until then the stand-in asks "
               "again whenever its 30 actions are used up.")
    return d.drawn(caption)


def _first_int(text: str) -> int | None:
    m = re.match(r"\s*(\d+)", text)
    return int(m.group(1)) if m else None


@figure(5, CMD, "chunks", [REC])
def chunks(data: core.Data) -> Drawn:
    """Three lanes on one axis of actions: each chunk a row, its sent part filled, the rest outlined."""
    fid = "fig-chunks"
    fams = list(FAMILY_COLOR)
    name = {"pi05": "π0.5", "isaac": "Isaac 0.5", "flux": "FLUX 3 Action"}
    chunk = {f: _first_int(setting(data, "Actions in a chunk", f)) for f in fams}
    run = {f: _first_int(setting(data, "Actions run before the next chunk", f)) for f in fams}
    assert (chunk, run) == ({"pi05": 50, "isaac": 60, "flux": None}, {"pi05": 15, "isaac": 30, "flux": 32}), (chunk, run)
    assert _first_int(setting(data, "Ticks a second", "pi05")) == 30
    q(data, "At 30 ticks a second, 15 actions last half a second, 30 one second, 45 one and a half and 60 two seconds")
    timing = {f: setting(data, "What the script's comment says of its timing", f) for f in fams}
    rtc = {f: setting(data, "Real-time chunking", f) for f in fams}
    end = 66
    secs = {0: "0 s", 15: "0.5 s", 30: "1 s", 45: "1.5 s", 60: "2 s"}

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        y = pad + s * 0.4
        legend = core.Legend([
            (lambda x, b, s_: rect(x + s_ * 0.1, b - s_ * 0.8, s_ * 1.3, s_ * 0.8, SUB, rx=2), "sent to the arm"),
            (lambda x, b, s_: rect(x + s_ * 0.1, b - s_ * 0.8, s_ * 1.3, s_ * 0.8, "none", SUB, 1.5, rx=2),
             "predicted, not sent"),
            (lambda x, b, s_: f'<path d="M{x + s_ * 0.2:.1f} {b - s_ * 0.85:.1f}h{s_ * 1.1:.1f}l{-s_ * 0.55:.1f} '
                              f'{s_ * 0.8:.1f}z" fill="{INK}"/>', "a new chunk is predicted"),
        ])
        # Wide, the card of the picked family stands in a column at the right of the lanes.
        right = size.w - 400 if wide else size.w
        plot = Size(size.variant, right, size.label, size.head, size.pad)
        body.append(core.schematic(plot))
        if not wide:
            y += s * 1.3
        m, y = legend.draw(Size(size.variant, right - (text_width("schematic", s) + s if wide else 0), size.label,
                                size.head, size.pad), y)
        body.append(m)
        y += s * 1.0
        x0 = pad + (s * 8.6 if wide else 0)
        x1 = right - pad - s * 0.6
        X = lambda a: x0 + (x1 - x0) * a / end
        # axis
        body.append(t(x0, y, "actions sent", s * 0.85, DIM))
        y += s * 1.5
        for a, lab in secs.items():
            body.append(t(X(a), y, str(a), s * 0.9, SUB, "middle", mono=True))
            body.append(t(X(a), y + s * 1.15, lab, s * 0.8, DIM, "middle"))
        y += s * 1.6
        top_grid = y
        lanes = []
        row_h, gap = s * 0.95, s * 0.35
        for f in fams:
            n_chunks = -(-end // run[f])
            lane_h = s * 1.5 + n_chunks * (row_h + gap) + s * 0.6
            lanes.append((f, y, lane_h, n_chunks))
            y += lane_h + s * 0.6
        bottom_grid = y - s * 0.6
        for a in secs:
            body.append(line(X(a), top_grid, X(a), bottom_grid, LINE, 1, ' stroke-dasharray="2 4"'))
        for f, ly, lh, n_chunks in lanes:
            c = FAMILY_COLOR[f]
            band = rect(pad * 0.5, ly - s * 0.2, right - pad, lh, c, rx=10, extra=' fill-opacity="0.09"')
            body.append(core.layer("family", f, band, f == "pi05"))
            label = f"{name[f]}: {run[f]} of {chunk[f]}" if chunk[f] else f"{name[f]}: {run[f]} each"
            marks = []
            if wide:
                marks.append(t(pad, ly + s * 1.0, name[f], s, c, weight=650))
                sub_ = f"{run[f]} of {chunk[f]}" if chunk[f] else f"{run[f]}; chunk not set"
                marks.append(t(pad, ly + s * 2.3, sub_, s * 0.85, SUB))
                ry = ly + s * 0.3
            else:
                marks.append(t(pad, ly + s * 0.9, label, s * 0.95, c, weight=650))
                ry = ly + s * 1.5
            for i in range(n_chunks):
                a0 = i * run[f]
                yy = ry + i * (row_h + gap)
                if chunk[f]:
                    a1 = min(a0 + chunk[f], end)
                    marks.append(rect(X(a0), yy, X(a1) - X(a0), row_h, "none", c, 1.3, rx=2,
                                      extra=' stroke-opacity="0.75"'))
                a1 = min(a0 + run[f], end)
                marks.append(rect(X(a0), yy, X(a1) - X(a0), row_h, c, rx=2))
                tx = X(a0)
                marks.append(f'<path d="M{tx - s * 0.45:.1f} {yy - s * 0.55:.1f}h{s * 0.9:.1f}l{-s * 0.45:.1f} '
                             f'{s * 0.5:.1f}z" fill="{INK}"/>')
            body.append(core.clickable("".join(marks), {"family": f}, f"Show {name[f]}"))
        if wide:
            last = bottom_grid
            body.append(line(right, pad * 0.6, right, bottom_grid, LINE, 1))
            cx, cy, cw_ = right + pad * 0.5, pad * 0.6, size.w - right - pad * 1.5
        else:
            y = bottom_grid + s * 1.4
            body.append(line(pad, y, size.w - pad, y, LINE, 1))
            cx, cy, cw_, last = pad, y + s * 0.8, size.w - 2 * pad, y
        from related import fact_card
        for f in fams:
            items = [("Chunk", setting(data, "Actions in a chunk", f)),
                     ("Run per chunk", setting(data, "Actions run before the next chunk", f)),
                     ("Comment says", timing[f]), ("Real-time chunking", rtc[f])]
            if wide:
                m, yb = stacked_card(cx, cy, cw_, name[f], FAMILY_COLOR[f], items, size)
            else:
                m, yb = fact_card(cx, cy, cw_, name[f], FAMILY_COLOR[f], items, size, 200)
            body.append(core.layer("family", f, m, f == "pi05"))
            last = max(last, yb)
        desc = ("Three lanes on one axis of actions sent, 0 to 66: π0.5 predicts 50 and sends 15 before the next chunk, "
                "Isaac 0.5 predicts 60 and sends 30, FLUX 3 Action sends 32, its chunk length not set by the launcher. "
                "Each chunk is a row: filled where its actions are sent, outlined where they are predicted and dropped.")
        return core.svg(sid, size, last + pad * 0.6, "How many actions each family predicts and sends", desc, body)

    rows = [FAMILY_ROW]
    body = core.explorer_body(fid, rows, [Panel("all", "How many actions each family predicts and sends", draw(WIDE),
                                                draw(PHONE))], {"family": "pi05"}, "all")
    caption = ("How many actions each family predicts and how many it sends before it predicts again, on one axis of "
               "actions sent, at 30 a second. Each chunk is a row: filled where its actions go to the arm, outlined "
               "where they are predicted and then dropped; a triangle marks each new chunk, where in sync mode the arm "
               "waits. FLUX 3 Action's chunk length is not set by its launcher, so only its 32 sent actions are drawn. "
               "Pick a family, or click its lane, for its settings and what its script's comment says of the wait; the "
               "comments are not measurements. From the record's settings table.")
    return Drawn(body, caption, "How many actions each family predicts and sends")


CAMERAS = ["top_down", "left_top", "left_bottom", "right", "wrist"]
CAMERAS_W = 860       # a table of five rows and four columns of names needs no more


@figure(6, CMD, "cameras", [REC])
def cameras(data: core.Data) -> Drawn:
    fid = "fig-cameras"
    q(data, "the five the checkpoint names: top_down, left_top, left_bottom, right, wrist")
    q(data, "wrist as Isaac's top, top_down as side, and in the five-camera fine-tune left_top, left_bottom and right "
            "under their own names")
    q(data, "one scene camera, renamed scene, and wrist; the scene camera is top_down unless the run's rename_map names "
            "another")
    cols = [("pi05", "π0.5", {c: c for c in CAMERAS}),
            ("isaac", "Isaac 0.5, two cameras", {"wrist": "top", "top_down": "side"}),
            ("isaac", "Isaac 0.5, five cameras", {"wrist": "top", "top_down": "side", "left_top": "left_top",
                                                  "left_bottom": "left_bottom", "right": "right"}),
            ("flux", "FLUX 3 Action", {"top_down": "scene", "wrist": "wrist"})]

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        y = pad + s * 0.4
        head = "The name each policy reads a camera under; — : not read" if wide else "Name read under; —: not read"
        body.append(t(pad, y + s * 0.8, head, s * 0.9, SUB))
        y += s * 2.4
        lab_w = s * 7.2 if wide else s * 6.6
        rh = s * 2.2
        if wide:
            groups = [(None, cols)]
        else:
            groups = [(f, [c for c in cols if c[0] == f]) for f in FAMILY_COLOR]
        bottom = y
        for f, group in groups:
            gx0 = pad + lab_w
            cw = (size.w - pad - gx0) / len(group)
            out = []
            yy = y
            for i, (fam, head, m) in enumerate(group):
                cx = gx0 + i * cw
                hl = core.layer("family", fam, rect(cx + 3, yy - s * 0.4, cw - 6, rh * 6 + s * 0.6, FAMILY_COLOR[fam],
                                                    rx=10, extra=' fill-opacity="0.12"'), fam == "pi05")
                out.append(hl)
                heads = core.wrap_text(head, cw - 14, s * 0.95)
                hm = "".join(t(cx + 10, yy + s * 1.0 + j * s * 1.15, ln, s * 0.95, FAMILY_COLOR[fam], weight=650)
                             for j, ln in enumerate(heads))
                out.append(core.clickable(hm, {"family": fam}, f"Show {head}"))
            yy += rh
            for r, cam in enumerate(CAMERAS):
                ry = yy + r * rh
                out.append(line(pad, ry, size.w - pad, ry, LINE, 1))
                out.append(t(pad, ry + rh * 0.66, cam, s * 0.92, INK, mono=True))
                for i, (fam, head, m) in enumerate(group):
                    cx = gx0 + i * cw
                    v = m.get(cam)
                    if v:
                        same = v == cam
                        out.append(t(cx + 10, ry + rh * 0.66, v, s * 0.92, INK if same else FAMILY_COLOR[fam],
                                     weight=400 if same else 650, mono=True))
                    else:
                        out.append(t(cx + 10, ry + rh * 0.66, "—", s, DIM))
            yy += 5 * rh
            body.append(core.layer("family", f, "".join(out), f == "pi05") if f else "".join(out))
            bottom = max(bottom, yy)
        y = bottom + s * 1.2
        note = ("A name in colour is a rename; for FLUX 3 Action the scene camera is top_down unless the run names "
                "another." if wide else "In colour: a rename.")
        for i, ln in enumerate(core.wrap_text(note, size.w - 2 * pad, s * 0.85)):
            body.append(t(pad, y + i * s * 1.2, ln, s * 0.85, SUB))
        y += s * 1.4 + i * s * 1.2
        desc = ("Which of the five cameras each policy reads, and under which name: π0.5 all five under their own names; "
                "Isaac 0.5 wrist as top and top_down as side, and in its five-camera fine-tune also left_top, left_bottom "
                "and right; FLUX 3 Action top_down as scene and wrist.")
        return core.svg(sid, size, y + pad * 0.3, "Which cameras each policy reads", desc, body)

    body = core.explorer_body(fid, [FAMILY_ROW], [Panel("all", "Which cameras each policy reads", draw(core.wide(CAMERAS_W)),
                                                        draw(PHONE))],
                              {"family": "pi05"}, "all")
    caption = ("Which of the five cameras each policy reads, and the name it reads each under. π0.5 reads all five "
               "under their own names; Isaac 0.5 reads <code>wrist</code> as its slot <code>top</code> and "
               "<code>top_down</code> as <code>side</code>, and its five-camera fine-tune also the other three; FLUX 3 "
               "Action reads one scene camera, renamed <code>scene</code>, and <code>wrist</code>. Pick a family, or "
               "click its column's name, to light its columns. From the record's settings table, row \"Cameras it "
               "reads\".")
    return Drawn(body, caption, "Which cameras each policy reads")


@figure(7, CMD, "typed", [REC])
def typed(data: core.Data) -> Drawn:
    rows = table(data, "How the typed command reaches the policy")
    what = lambda k: clean(cell(rows, k, "What happens"))
    go, sub_ok, sub_no, raw, note = (frozenset({x}) for x in ("go", "sub_ok", "sub_no", "raw", "note"))
    q(data, "The new task reaches LeRobot as a /subtask command, without reloading the model")
    boxes = [
        B("in", "You type a line", "into LeRobot's interactive session", at=(0, 0), span=(5, 1), short="You type",
          facts=[("Where", q(data, "The operator types into LeRobot's interactive session")),
                 ("Hooked", q(data, "rollout_logged.py hooks in before LeRobot reads the line"))]),
        B("codes", "Read the slot codes", "R3 L1 becomes a move", at=(0, 1), lit=go, short="Codes",
          facts=[("/t R3 L1", what("/t R3 L1")), ("/go R3 L1", what("/go R3 L1"))]),
        B("readmove", "Read a move from the text", "", at=(1, 1), lit=sub_ok | sub_no, short="Read a move",
          facts=[("/subtask <text>", what("/subtask <text>"))]),
        B("refused", "Not sent", "no move read, nothing reaches the policy", at=(2, 1), lit=sub_no, wsub="no move read",
          facts=[("/subtask <text>", what("/subtask <text>"))]),
        B("asis", "Taken as typed", "unchecked", at=(3, 1), lit=raw, facts=[("/raw <text>", what("/raw <text>"))]),
        B("note", "A note on the last take", "", at=(4, 1), lit=note, short="Note",
          facts=[("/note <text>, or any line without /", what("/note <text>, or any line without /"))]),
        B("sentence", "The training sentence", "Move the vial from position 3 of the right rack to slot 1 of the left rack.",
          at=(0, 2), span=(2, 1), lit=go | sub_ok, short="Sentence",
          facts=[("Example", q(data, "Move the vial from position 3 of the right rack to slot 1 of the left rack.")),
                 ("From", q(data, "The training sentence comes from the checkpoint's own training data when it is on "
                                  "disk"))]),
        B("log", "events.jsonl", "in the session log", at=(4, 2), lit=note | go | sub_ok | sub_no | raw, mono=True,
          facts=[("Holds", q(data, "events.jsonl (every typed line, task change, take, reset, failure and note)"))]),
        B("subtask", "/subtask to LeRobot", "the task changes, the model is not reloaded", at=(0, 3), span=(4, 1),
          lit=go | sub_ok | raw, short="/subtask",
          facts=[("Then", q(data, "The new task reaches LeRobot as a /subtask command, without reloading the model"))]),
        B("start", "/start", "one take begins", at=(4, 3), lit=go, mono=True, facts=[("/start", what("/start"))]),
        B("policy", "The policy reads the task", "", at=(0, 4), span=(5, 1), lit=go | sub_ok | raw, short="Policy",
          facts=[("Where", q(data, "π0.5 and FLUX 3 Action read the task inside the session's process. For Isaac 0.5 "
                                   "the stand-in sends it to the server with each request"))]),
    ]
    links = [L("in", "codes", lit=go), L("in", "readmove", lit=sub_ok | sub_no), L("in", "asis", lit=raw),
             L("in", "note", lit=note), L("readmove", "refused", lit=sub_no), L("codes", "sentence", lit=go),
             L("readmove", "sentence", lit=sub_ok), L("note", "log", lit=note), L("sentence", "subtask", lit=go | sub_ok),
             L("asis", "subtask", lit=raw), L("subtask", "start", lit=go), L("subtask", "policy", lit=go | sub_ok | raw)]
    light = Row("typed", "Typed", [Option("go", "/go R3 L1"), Option("sub_ok", "/subtask, a move read"),
                                   Option("sub_no", "/subtask, no move"), Option("raw", "/raw"), Option("note", "/note")])
    d = Diagram("fig-typed", boxes, links, "What happens to a typed line",
                "A typed line goes first to rollout_logged.py: slot codes become the training sentence for the move, a "
                "/subtask text is read for a move and replaced by the training sentence or not sent, /raw goes as typed, "
                "and a note goes to the session log; the task reaches LeRobot as /subtask, and /go also starts a take.",
                cols=5, light=light, light_color={k: ACCENT for k in ("go", "sub_ok", "sub_no", "raw", "note")},
                pick_label="Stage", pick="sentence", light_state={"typed": "go"}, card_label_w=160, gap_y=1.3,
                gap_x=1.3, card="cols")
    caption = ("What happens to a line the operator types in the session. Pick what is typed to light its path; pick a "
               "stage, or click or press Enter on its box, for what the record says. Every typed line is also written "
               "to <code>events.jsonl</code>. From the record's table of typed commands.")
    return d.drawn(caption)


@figure(8, CMD, "saved", [REC])
def saved(data: core.Data) -> Drawn:
    rows = table(data, "How a rollout stops and what is saved")
    up, isaac, flux = frozenset({"pi05", "isaac"}), frozenset({"isaac"}), frozenset({"flux"})
    folder = {"pi05": "outputs/pi05_rollouts/", "isaac": "outputs/isaac_rollouts/", "flux": "outputs/flux_rollouts/"}
    for f in folder.values():
        q(data, f)
    log_facts = {f: [("Files", clean(cell(rows, plain(rows[2][0]), "What"))),
                     ("Where", f"{folder[f]}_sessions/<session>/")] for f in FAMILY_COLOR}
    log_facts["isaac"].append(("Isaac 0.5 also", clean(cell(rows, plain(rows[3][0]), "What"))))
    q(data, "outputs/<family>_rollouts/_sessions/<session>/")
    boxes = [
        B("stop", "/stop, or one Ctrl-C", "ends the session", at=(0, 0), short="/stop",
          facts=[("Ends", q(data, "The session ends at /stop, or at one Ctrl-C, which LeRobot handles cleanly")),
                 ("A take", q(data, "A take ends when its seconds run out or at /reset"))]),
        B("home", "The arm returns home", "then its torque goes off", at=(1, 0), span=(2, 1), short="Arm home",
          facts=[("Then", q(data, "The arm returns home and its torque goes off"))]),
        B("rec", "The recording", "a LeRobot dataset, one episode per take", at=(0, 1), span=(2, 1), short="Recording",
          facts={f: [("What", clean(cell(rows, plain(rows[1][0]), "What"))), ("Where", folder[f])] for f in FAMILY_COLOR}),
        B("log", "The session log", "session.json, events.jsonl, console.log, lerobot.log, stderr.log, home_arm.log",
          at=(2, 1), short="Session log", facts=log_facts),
        B("up", "upload_session.py", "public repository, card, every file checked", at=(0, 2), lit=up, mono=True,
          short="Upload", facts=[("What", q(data, "It creates a public dataset repository, uploads the folder, writes a "
                                                  "card that links the checkpoint's other sessions, and checks every file "
                                                  "arrived")),
                                 ("Skip or redo", q(data, "--no-upload skips it, and a failed upload can be run again by "
                                                          "hand"))]),
        B("noup", "No upload step", "after /stop", at=(1, 2), lit=flux, problem="flux.sh never calls the upload",
          facts=[("Found", q(data, "flux.sh does not upload its recording after /stop: it has no upload step and ends "
                                   "with exec")),
                 ("Recorded", q(data, "flux.sh has no upload"))]),
        B("assess", "assess_rollouts.py", "scores the takes from the arm", at=(2, 2), mono=True, short="Scorer",
          facts=[("Reads", q(data, "lab/evaluation/assess_rollouts.py reads the session logs together with the recordings "
                                   "to score the takes from the arm"))]),
        B("hf", "Hugging Face", "a public dataset, its card linking the other sessions", at=(0, 3), lit=up,
          facts=[("Decided", q(data, "That every recorded session goes to Hugging Face, public, is Sari Abdan's decision "
                                     "of 2026-11-24")),
                 ("Never during", q(data, "Nothing uploads during a session: on 24 November a background upload held the "
                                          "arm still for minutes"))]),
    ]
    links = [L("stop", "home"), L("home", "rec"), L("home", "log"), L("rec", "up", lit=up),
             L("rec", "noup", lit=flux, problem=True), L("log", "assess", "with the recording"), L("up", "hf", lit=up)]
    d = Diagram("fig-saved", boxes, links, "How a session ends and what it leaves",
                "/stop or one Ctrl-C ends the session; the arm returns home and its torque goes off. The recording and "
                "the session log stay in the data folder; π0.5 and Isaac 0.5 then upload the recording to a public "
                "Hugging Face dataset; flux.sh never calls the upload after /stop. The scorer reads the logs with the recordings.",
                cols=3, light=FAMILY_ROW, light_color=FAMILY_COLOR, pick_label="Part", pick="up",
                light_state={"family": "pi05"},
                phone_order=["stop", "home", "rec", "up", "noup", "hf", "log", "assess"], gap_y=2.0, card="beside",
                card_w=340)
    caption = ("How a session ends and what it leaves in the data folder. Pick a model family: π0.5 and Isaac 0.5 "
               "upload the recording after <code>/stop</code>; FLUX 3 Action's launcher never calls the upload, a "
               "problem found in the code (red). Click or press Enter on a box for its card, with the folders of the "
               "picked family.")
    return d.drawn(caption)


# ══ Page 2: the code ═══════════════════════════════════════════════════════════════════════
READINGS = "Readings of 2026-12-13 from the code"
GROUPS = [("lab/: the project's code", ["lab/rollout/", "lab/training/", "lab/recording/", "lab/evaluation/", "lab/rig/",
                                         "lab/publishing/", "lab/quest/", "lab/arm_lab/", "lab/config/", "lab/ (its own files)",
                                         "lab/history/"]),
          ("scripts/: the site's pipeline and the documentation's figures",
           ["scripts/ (its own files)", "scripts/docs_figures/"]),
          ("The website", ["src/", "public/"]),
          ("The records and the notes", ["docs/", "notes/"])]


def counts(data: core.Data) -> dict[str, int]:
    rows = table(data, READINGS)
    assert rows[0] == ["Folder", "Tracked files"], rows[0]
    out = {plain(r[0]): int(r[1].replace(",", "")) for r in rows[1:]}
    lab = sum(v for k, v in out.items() if k.startswith("lab/"))
    q(data, f"lab/ holds {lab} files")
    q(data, f"of which lab/history/ holds {out['lab/history/']}, more than half")
    q(data, f"scripts/ holds {out['scripts/ (its own files)'] + out['scripts/docs_figures/']}")
    q(data, "Read on 2026-12-13 from commit 190d318")
    return out


FOLDER_CARD_W = 400   # the wide drawing's card column, beside the bars


def code_map(data: core.Data) -> dict[str, tuple[str, str]]:
    rows = table(data, "The code map")
    return {plain(r[0]): (plain(r[1]), plain(r[2])) for r in rows[1:]}


@figure(1, CODE, "folders", [REC])
def folders(data: core.Data) -> Drawn:
    fid = "fig-folders"
    n = counts(data)
    cmap = code_map(data)
    assert set(n) == set(cmap) == {f for _g, fs in GROUPS for f in fs}, "the code map and the readings name other folders"
    top = max(n.values())
    q(data, "lab/history/ | An archive")
    keyf = lambda f: re.sub(r"[^a-z0-9]+", "-", f.lower()).strip("-")

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        y = pad + s * 0.6
        body.append(t(pad, y + s * 0.4, "Tracked files at commit 190d318, one bar a folder" if wide else
                      "Tracked files at 190d318", s * 0.9, SUB))
        y += s * 1.8
        # Wide, the card of the picked folder stands in a column at the right of the bars.
        right = size.w - FOLDER_CARD_W if wide else size.w
        name_w = s * 11.5 if wide else 0
        bx0 = pad + name_w
        bx1 = right - pad - s * 2.6
        rh = s * 1.4 if wide else s * 2.9
        for head, fs in GROUPS:
            y += s * 0.3 if wide else s * 0.6
            body.append(t(pad, y + s * 0.6, head if wide or len(head) < 40 else head.split(":")[0], s * 0.92, INK,
                          weight=650))
            y += s * 1.25 if wide else s * 1.4
            for f in fs:
                k = keyf(f)
                v = n[f]
                w = (bx1 - bx0) * v / top
                archive = f == "lab/history/"
                color = SUB if archive else ACCENT
                yy = y + (rh - s * 1.35) if not wide else y + (rh - s) / 2
                bar = (rect(bx0, yy, max(w, 3), s * 1.0, "url(#%s-h)" % sid if archive else color, color if archive else None,
                            1.3, rx=2, extra=' stroke-dasharray="4 3"' if archive else "") +
                       t(bx0 + max(w, 3) + s * 0.4, yy + s * 0.85, str(v), s * 0.9, INK, mono=True))
                label = t(pad, (yy + s * 0.85) if wide else (y + s * 1.05), f, s * 0.9, INK if not archive else SUB,
                          mono=True)
                hit = rect(pad - 4, y - 2, right - 2 * pad + 8, rh - 2, "none", extra=' pointer-events="all"')
                ring = core.layer("part", k, rect(pad - 6, y - 3, right - 2 * pad + 12, rh, "none", INK, 2.2, rx=8),
                                  k == "lab-rollout")
                marks = core.clickable(hit + label + bar, {"part": k}, f"Show {f}")
                if archive:
                    body.append(core.layer("archive", "shown", marks + ring, True))
                    body.append(core.layer("archive", "hidden", t(pad, y + rh * 0.62, "lab/history/, the archive: hidden",
                                                                  s * 0.85, DIM, italic=True), False))
                else:
                    body.append(marks + ring)
                y += rh
        if wide:
            bottom = y + s * 0.4
            body.append(line(right, pad * 0.6, right, bottom - pad * 0.2, LINE, 1))
            cx, cy, cw_, last = right + pad * 0.5, pad * 0.6, FOLDER_CARD_W - pad * 1.5, bottom
        else:
            y += s * 0.8
            body.append(line(pad, y, size.w - pad, y, LINE, 1))
            cx, cy, cw_, last = pad, y + s * 0.8, size.w - 2 * pad, y
        from related import fact_card
        for _h, fs in GROUPS:
            for f in fs:
                purpose, start = cmap[f]
                items = [("What it is for", purpose), ("Start with", start), ("Tracked files", f"{n[f]} at 190d318")]
                if wide:
                    m, yb = stacked_card(cx, cy, cw_, f, INK, items, size)
                else:
                    m, yb = fact_card(cx, cy, cw_, f, INK, items, size, 190)
                body.append(core.layer("part", keyf(f), m, keyf(f) == "lab-rollout"))
                last = max(last, yb)
        desc = ("One bar per folder, its length the number of tracked files at commit 190d318: " +
                "; ".join(f"{f} {n[f]}" for _h, fs in GROUPS for f in fs) + ". lab/history/ is an archive, hatched.")
        return core.svg(sid, size, last + pad * (0.4 if wide else 0.6), "The folders and their tracked files", desc,
                        body, core.hatch(f"{sid}-h", SUB))

    # The buttons name each folder briefly, so that the row takes two lines.
    button = lambda f: f.split("/")[0] + "/ itself" if "(its own files)" in f else f.rstrip("/").split("/")[-1]
    rows = [Row("archive", "lab/history/", [Option("shown", "shown"), Option("hidden", "hidden")]),
            Row("part", "Folder", [Option(keyf(f), button(f)) for _h, fs in GROUPS for f in fs])]
    body = core.explorer_body(fid, rows, [Panel("all", "The folders and their tracked files", draw(WIDE), draw(PHONE))],
                              {"archive": "shown", "part": "lab-rollout"}, "all")
    caption = ("Every top-level folder of <code>lab/</code> and <code>scripts/</code>, and <code>src/</code>, "
               "<code>public/</code>, <code>docs/</code> and <code>notes/</code>, with its tracked files at commit "
               "<code>190d318</code>, on one scale. <code>lab/history/</code> is an archive (hatched); hide it with "
               "the first row. Pick a folder, or click or press Enter on its row, for what it is for and where to start. "
               "From the record's code map and readings of 2026-12-13, not the live tree.")
    return Drawn(body, caption, "The folders and their tracked files")


@figure(2, CODE, "calls", [REC])
def calls(data: core.Data) -> Drawn:
    rows = table(data, "Who calls whom across folders")
    edges = [("rollout", "rig", ""), ("rollout", "config", ""), ("rollout", "publishing", ""),
             ("rollout", "evaluation", ""), ("rig", "config", ""), ("publishing", "evaluation", ""),
             ("evaluation", "recording", ""), ("training", "rollout", ""), ("training", "evaluation", ""),
             ("scripts", "evaluation", ""), ("scripts", "recording", ""), ("scripts", "history", "")]
    for a, b, _l in edges:
        found = [r for r in rows[1:] if f"lab/{a}/" in r[0] or (a == "scripts" and "scripts/" in r[0])]
        assert any(f"lab/{b}/" in r[1] for r in found), f"the record lists no call from {a} to {b}"
    q(data, "lab/history/thor/eval_runs_v5.csv, lab/history/robometer/robometer_runs.csv")
    nodes = {"rig": ("lab/rig/", (0, 0)), "rollout": ("lab/rollout/", (1, 0)), "training": ("lab/training/", (3, 0)),
             "config": ("lab/config/", (0, 1)), "publishing": ("lab/publishing/", (1, 1)),
             "evaluation": ("lab/evaluation/", (2, 1)), "scripts": ("scripts/", (3, 1)),
             "recording": ("lab/recording/", (2, 2)), "history": ("lab/history/", (3, 2))}
    cmap = code_map(data)
    near = {k: {k} for k in nodes}
    for a, b, _l in edges:
        near[a].add(b)
        near[b].add(a)
    facts = {}
    for k in nodes:
        out = []
        for r in rows[1:]:
            frm, to = clean(r[0]), clean(r[1])
            if k == "scripts" and frm.startswith("scripts/") or f"lab/{k}/" in frm:
                out.append(("Calls or reads", f"{frm} → {to}"))
            elif k != "scripts" and f"lab/{k}/" in to:
                out.append(("Called by", f"{frm} → {to}"))
        facts[k] = out[:5] or [("Links", "none in the record's table")]
    span = {"rollout": (2, 1)}
    first = lambda name: cmap[name if name != "scripts/" else "scripts/ (its own files)"][0].split(",")[0].split(":")[0]
    boxes = [B(k, name, first(name),
               at=at, span=span.get(k, (1, 1)), lit=frozenset(near[k]) and frozenset(v for v in nodes if k in near[v]),
               mono=True, color=ACCENT, facts=facts[k]) for k, (name, at) in nodes.items()]
    links = [L(a, b, lab, lit=frozenset({a, b})) for a, b, lab in edges]
    # The buttons name a folder without its lab/ prefix, so that each row fits on one line.
    short = {k: name.removeprefix("lab/") for k, (name, _a) in nodes.items()}
    light = Row("folder", "Folder", [Option(k, short[k]) for k in nodes])
    d = Diagram("fig-calls", boxes, links, "Which folder calls which",
                "The folders of lab/ and scripts/ as boxes, an arrow where a file of one calls or reads a file of another: "
                "the rollout launchers call rig/, config/, publishing/ and evaluation/; scripts/ reads evaluation/, "
                "recording/ and two tables of history/; training/ calls the probes and the Isaac unlock.",
                cols=4, light=light, light_color={k: ACCENT for k in nodes}, pick_label="Card", pick="rollout",
                light_state={"folder": "rollout"}, gap_y=2.0, card="cols", card_label_w=150)
    for b in d.boxes:
        b.short = short[b.key]
    caption = ("Which folder's files call or read which, from the record's table \"Who calls whom across folders\". Pick "
               "a folder to light its links and dim the folders it does not touch; pick a card, or click or press Enter "
               "on a box, to list its calls with the files. <code>lab/history/</code> is an archive, yet "
               "<code>scripts/build_data.py</code> still reads two of its tables.")
    return d.drawn(caption)


def _stage(rows, name: str, col: str) -> str:
    return clean(cell(rows, name, col))


@figure(3, CODE, "pipeline", [REC])
def pipeline(data: core.Data) -> Drawn:
    a = table(data, "From the arms to a trained model")
    w = table(data, "From the arm test to the website")
    sites = table(data, "Two sites")
    show = Row("show", "Show", [Option("quest", "the Quest", default=True), Option("docs", "the documentation site",
                                                                                 default=True)], multi=True)
    A = lambda n: [("Code", _stage(a, n, "Code")), ("Runs on", _stage(a, n, "Runs on")), ("Writes", _stage(a, n, "Writes"))]
    W = lambda n: [("Code", _stage(w, n, "Code")), ("Writes", _stage(w, n, "Writes"))]
    boxes = [
        B("hf", "Hugging Face", "datasets, checkpoint backups, recordings", at=(2, 0), span=(3, 1),
          facts=[("Datasets", _stage(a, "Publish the data", "Code")), ("Backups", _stage(a, "Back up", "Code")),
                 ("Recordings", q(data, "After the session, pi05.sh and isaac.sh run lab/publishing/upload_session.py on "
                                        "the recording"))]),
        B("quest", "Meta Quest", "an alternative input", at=(1, 0), dash=True, only=("show", "quest"),
          facts=[("What", q(data, "The Quest is an alternative input whose episodes \"can be appended to an existing "
                                  "dataset\"")),
                 ("Code", "lab/quest/record.py")]),
        B("teleop", "Teleoperate", "the leader arm drives the follower", at=(0, 1), facts=A("Teleoperate"),
          wsub="with the leader arm"),
        B("record", "Record", "a LeRobot dataset under data/", at=(1, 1), facts=A("Record"), wsub="a LeRobot dataset"),
        B("fix", "Fix and build", "new copies, never changing their inputs", at=(2, 1), facts=A("Fix and build"),
          wsub="into new copies"),
        B("train", "Train", "the workstation, or the cluster", at=(3, 1), facts=A("Train"), wsub="workstation or cluster"),
        B("rollout", "Run on the arm", "lab/rollout/rollout.sh", at=(4, 1), short="Rollout", facts=A("Run on the arm"),
          wsub="rollout.sh"),
        B("notes", "Operator's notes", "notes/<name>.txt", at=(4, 2), short="Notes",
          facts=W("Note each move at the robot") + [("Scored from the arm", _stage(w, "Score from the arm", "Code"))]),
        B("yaml", "Read the notes", "scripts/notes_to_yaml.py", at=(3, 2), facts=W("Read the notes"),
          wsub="notes_to_yaml.py"),
        B("build", "Build the data", "scripts/build_data.py", at=(2, 2), facts=W("Build the data")),
        B("astro", "Build the website", "npm run build, Astro", at=(1, 2), short="Website", facts=W("Build the website")),
        B("pages", "GitHub Pages", "a push to main publishes both sites", at=(0, 2), facts=W("Publish"),
          wsub="a push to main"),
        B("records", "The records", "docs/", at=(0, 3), only=("show", "docs"),
          facts=[("Source", clean(cell(sites, "Source", "The documentation site")))]),
        B("kit", "Build the documentation", ".docs-kit/docsite.py", at=(1, 3), only=("show", "docs"), short="Kit",
          wsub="docsite.py",
          facts=[("Built by", clean(cell(sites, "Built by", "The documentation site")))]),
        B("figs", "Draw its figures", "scripts/docs_figures", at=(2, 3), only=("show", "docs"), short="Figures",
          wsub="docs_figures",
          facts=W("Draw the documentation's figures")),
    ]
    links = [L("teleop", "record"), L("quest", "record", dash=True, only=("show", "quest")), L("record", "fix"),
             L("fix", "train"), L("fix", "hf", "datasets"), L("train", "hf", "backups"), L("train", "rollout"),
             L("rollout", "hf", "recordings"), L("rollout", "notes"), L("notes", "yaml"), L("yaml", "build"),
             L("build", "astro"), L("astro", "pages"), L("build", "figs", only=("show", "docs")),
             L("records", "kit", only=("show", "docs")), L("figs", "kit", only=("show", "docs")),
             L("kit", "pages", only=("show", "docs"))]
    q(data, "\"The site\" means two things in this project")
    d = Diagram("fig-pipeline", boxes, links, "The data path from the arms to the website",
                "Top row: teleoperate, record, fix and build, train, run on the arm; datasets, checkpoint backups and "
                "recordings go to Hugging Face. Second row, right to left: the operator's notes, notes_to_yaml.py, "
                "build_data.py, the website's build and GitHub Pages. Third row: the records and the figures drawn "
                "from the same data feed the documentation site, published with the website.",
                cols=5, toggles=[show], pick_label="Stage", pick="build", gap_y=1.7, gap_x=1.3, card="cols",
                phone_order=["teleop", "quest", "record", "fix", "train", "hf", "rollout", "notes", "yaml", "build",
                             "figs", "records", "kit", "astro", "pages"])
    caption = ("The data path, end to end. The top row makes a model from demonstrations and runs it; the second row, "
               "right to left, turns the arm test into the website; the third, the documentation site, draws its "
               "figures from the same data. The Meta Quest (dashed) is an alternative to the leader arm. Hide the "
               "Quest or the documentation site with the Show row; pick a stage, or click or press Enter on its box, "
               "for its code, where it runs and what it writes. From the record's two data-path tables.")
    return d.drawn(caption)


@figure(4, CODE, "stores", [REC])
def stores(data: core.Data) -> Drawn:
    rows = table(data, "Where each kind of file lives")
    kind = lambda k: [("Holds", plain(k)), ("Where", clean(cell(rows, plain(k), "Where")))]
    names = [plain(r[0]) for r in rows[1:]]
    assert len(names) == 6, names
    boxes = [
        B("repo", "This repository", "code, records, notes, the website's data and media", at=(1, 0), span=(2, 1),
          facts=kind(names[0])),
        B("data", "The data folder ~/lerobot", "datasets, recordings, checkpoints, training logs", at=(0, 1),
          short="Data folder", facts=kind(names[1])),
        B("hf", "Hugging Face", "datasets, rollout recordings, checkpoint backups", at=(1, 1), facts=kind(names[2])),
        B("cluster", "The cluster", "~/vial-sort and ~/lerobot there", at=(2, 1), facts=kind(names[3])),
        B("isaac", "~/isaac/lerobot", "Perceptron's LeRobot, for Isaac 0.5", at=(0, 2), mono=True, short="Isaac's LeRobot",
          facts=kind(names[4])),
        B("pages", "GitHub Pages", "the built sites", at=(1, 2), span=(2, 1), facts=kind(names[5])),
    ]
    links = [L("data", "hf", "uploads"), L("repo", "cluster", "a clone"), L("repo", "pages", "deploy")]
    frames = [F("The workstation", ["data", "isaac"])]
    d = Diagram("fig-stores", boxes, links, "Where each kind of file lives",
                "This repository holds the code, records and the site's data; the workstation's data folder holds the "
                "datasets, recordings, checkpoints and logs, and Perceptron's LeRobot sits beside it; Hugging Face holds "
                "what is published; the cluster has its own clone and data; GitHub Pages serves the built sites.",
                cols=3, frames=frames, pick_label="Place", pick="data", gap_y=2.4, card="beside", card_w=360,
                phone_order=["repo", "cluster", "data", "isaac", "hf", "pages"])
    caption = ("Where each kind of file lives. Only the code, the records, the notes and the website's generated data "
               "and media are in this repository; the recordings, checkpoints and logs stay in the workstation's data "
               "folder. Pick a place, or click or press Enter on its box, for what it holds. From the record's table "
               "\"Where each kind of file lives\".")
    return d.drawn(caption)


@figure(5, CODE, "two-sites", [REC])
def two_sites(data: core.Data) -> Drawn:
    rows = table(data, "Two sites")
    c = lambda r, col: clean(cell(rows, r, col))
    web, doc, both = frozenset({"web"}), frozenset({"docs"}), frozenset({"web", "docs"})
    boxes = [
        B("src", "src/, public/", "the pages and the media", at=(0, 0), lit=web, mono=True, short="src/, public/",
          facts=[("What", c("What it is", "The website")), ("Source", c("Source", "The website"))]),
        B("json", "src/data/*.json", "made by scripts/build_data.py", at=(1, 0), lit=both, mono=True, short="src/data",
          facts=[("Website", c("Its figures", "The website")), ("Documentation", c("Its figures", "The documentation site"))]),
        B("docs", "docs/", "the records and the pages", at=(2, 0), lit=doc, mono=True,
          facts=[("What", c("What it is", "The documentation site")), ("Source", c("Source", "The documentation site"))]),
        B("astro", "npm run build", "Astro", at=(0, 1), lit=web, mono=True, short="Astro",
          facts=[("Built by", c("Built by", "The website"))]),
        B("frag", "scripts/docs_figures", "into docs/site/fragments/", at=(1, 1), lit=doc, mono=True, short="Figures",
          facts=[("Figures", c("Its figures", "The documentation site"))]),
        B("kit", "docsite.py build", "the documentation kit", at=(2, 1), lit=doc, mono=True, short="Kit",
          facts=[("Built by", c("Built by", "The documentation site"))]),
        B("dist", "dist/", "the website, with the documentation copied into dist/docs/", at=(0, 2), span=(3, 1), lit=both,
          mono=True, facts=[("Deploy", q(data, "The deploy builds the website with Node 24, builds and strictly lints the "
                                               "documentation with Python 3.12, copies the documentation's export into "
                                               "dist/docs/ and publishes dist/"))]),
        B("web", "/vial-sort/", "the website", at=(0, 3), lit=web, mono=True, short="Website address",
          facts=[("Address", c("Address", "The website"))]),
        B("docsite", "/vial-sort/docs/", "the documentation site", at=(2, 3), lit=doc, mono=True, short="Docs address",
          facts=[("Address", c("Address", "The documentation site")),
                 ("Lint", q(data, "A lint error in the documentation therefore stops the website's publication too"))]),
    ]
    links = [L("src", "astro", lit=web), L("json", "astro", lit=web), L("json", "frag", lit=doc), L("docs", "kit", lit=doc),
             L("frag", "kit", lit=doc), L("astro", "dist", lit=web), L("kit", "dist", "publish", lit=doc),
             L("dist", "web", lit=web), L("dist", "docsite", lit=doc)]
    light = Row("site", "Site", [Option("web", "the website"), Option("docs", "the documentation site")])
    d = Diagram("fig-two-sites", boxes, links, "The two sites, built side by side",
                "The website is built by Astro from src/ and public/; the documentation site by the kit from docs/, with "
                "figures scripts/docs_figures draws from the same src/data/*.json; the deploy copies the documentation "
                "into dist/docs/ and publishes dist/.",
                cols=3, light=light, light_color={"web": ACCENT, "docs": ACCENT}, pick_label="Part", pick="json",
                light_state={"site": "docs"}, gap_y=1.6, card="beside", card_w=360)
    caption = ("\"The site\" means two things: the public website and this documentation site. Pick one to light how it "
               "is built; both read <code>src/data/*.json</code> and are published together from <code>dist/</code>. "
               "Pick a part, or click or press Enter on its box, for its card. From the record's table \"Two sites\".")
    return d.drawn(caption)


@figure(6, CODE, "deploy", [REC, "docs/topics/website/website.md"])
def deploy(data: core.Data) -> Drawn:
    W = "docs/topics/website/website.md"
    overview.says(data, W, "`.github/workflows/deploy.yml` runs on every push to `main`")
    q(data, "every push to main builds both sites and publishes them to GitHub Pages")
    steps = [("push", "A push to main", "needs the person's go", q(data, "A push is a publication, so it needs the person's "
                                                                       "go for that push")),
             ("node", "Build the website", "Node 24, into dist/", q(data, "The deploy builds the website with Node 24")),
             ("py", "Build and lint the documentation", "Python 3.12, lint --strict",
              q(data, "builds and strictly lints the documentation with Python 3.12")),
             ("copy", "Copy it into dist/docs/", "docsite.py publish, then cp",
              q(data, "copies the documentation's export into dist/docs/ and publishes dist/")),
             ("pages", "GitHub Pages", "the website and /docs/", q(data, "GitHub Pages"))]
    boxes = [B(k, ti, sub, at=(0, i), facts=[("Record", fact)]) for i, (k, ti, sub, fact) in enumerate(steps)]
    boxes.append(B("stop", "A lint error stops it", "the website is not published either", at=(1, 2),
                   facts=[("Record", q(data, "A lint error in the documentation therefore stops the website's publication "
                                             "too"))]))
    links = [L(a.key, b.key) for a, b in zip(boxes[:4], boxes[1:5])] + [L("py", "stop", "lint fails", dash=True)]
    d = Diagram("fig-deploy", boxes, links, "What a push to main does",
                "A push to main builds the website with Node 24, builds and strictly lints the documentation with "
                "Python 3.12, copies it into dist/docs/ and publishes both to GitHub Pages; a lint error stops all of it.",
                cols=2, pick_label="Step", pick="py", gap_y=1.6, card="beside", card_w=380)
    caption = ("What a push to <code>main</code> does, from <code>.github/workflows/deploy.yml</code> as the record and the "
               "website record give it. There is no staging site, so a push is a publication. Pick a step, or click or "
               "press Enter on its box, for the record's words.")
    return d.drawn(caption)


@figure(7, CODE, "outside", [REC, "lab/lab.md"])
def outside(data: core.Data) -> Drawn:
    LAB = "lab/lab.md"
    say = lambda p: overview.says(data, LAB, p) or plain(p)
    boxes = [
        B("lab", "lab/", "the code", at=(0, 0), mono=True, facts=[("Record", q(data, "lab/pyproject.toml installs it from "
                                                                                     "the fork lerebot"))]),
        B("scripts", "scripts/, src/, docs/", "the site, its data, the records", at=(1, 0), mono=True, short="scripts/, src/, docs/",
          facts=[("Holds", q(data, "Code, records, notes, the website's generated data and media"))]),
        B("lerebot", "LeRobot, from the fork lerebot", "installed by uv sync; private", at=(0, 1), short="LeRobot",
          facts=[("Lab guide", say("LeRobot from the fork `lerebot` at `7f75b99a`")),
                 ("Private", say("`lerebot` is private, so `uv sync` needs a GitHub login with access to it"))]),
        B("data", "The data folder ~/lerobot", "datasets, recordings, checkpoints, logs", at=(1, 1), short="Data folder",
          facts=[("Lab guide", say("Datasets, recordings, checkpoints and logs are not in this repository")),
                 ("Also there", say("the working notes of November"))]),
        B("isaac", "~/isaac/lerobot", "Perceptron's LeRobot, for Isaac 0.5", at=(2, 1), mono=True, short="Isaac's LeRobot",
          facts=[("Lab guide", say("The Isaac 0.5 code runs in a second environment: Perceptron's LeRobot"))]),
        B("so101", "lab/arm_lab/SO101/", "the arm's 3D model, fetched", at=(0, 2), mono=True, short="SO101 model",
          facts=[("Lab guide", say("is fetched once, into `lab/arm_lab/SO101/` (kept out of Git)"))]),
        B("env", "cluster.env", "the cluster's host names, local only", at=(1, 2), mono=True,
          facts=[("Lab guide", say("a local file that `.gitignore` keeps out of the repository"))]),
        B("certs", "lab/quest/certs/", "the Quest's certificate", at=(2, 2), mono=True, short="Quest certificate",
          facts=[("Lab guide", say("it makes a self-signed certificate on its first run, in `lab/quest/certs/`, which "
                                   "`.gitignore` keeps out"))]),
    ]
    links = [L("lab", "lerebot", "needs"), L("lab", "data", "reads, writes"), L("lab", "isaac", "Isaac 0.5")]
    frames = [F("In this repository", ["lab", "scripts"]), F("Outside it", ["lerebot", "data", "isaac", "so101", "env", "certs"])]
    d = Diagram("fig-outside", boxes, links, "What the code needs that is not in this repository",
                "The code in lab/ needs LeRobot from the private fork lerebot, the data folder ~/lerobot and, for Isaac "
                "0.5, Perceptron's LeRobot in ~/isaac/lerobot; the arm's 3D model, the cluster's host names and the "
                "Quest's certificate are kept out of Git.",
                cols=3, frames=frames, pick_label="Part", pick="data", gap_y=2.4, card="beside", card_w=360)
    caption = ("What the code needs that is not in this repository, as the lab guide records it. Pick a part, or click "
               "or press Enter on its box, for the lab guide's words. The data folder is the largest gap: the site's "
               "scripts still read from it, which is step 5 of the code migration.")
    return d.drawn(caption)


# ══ Page 3: how to ═════════════════════════════════════════════════════════════════════════
EVAL = "docs/topics/evaluation/evaluation.md"
WEBSITE = "docs/topics/website/website.md"
TRAINING = "docs/topics/training/training.md"
TASKS = [("rollout", "Run a rollout", "Step", "Command"), ("notes", "Write the operator's notes", "Step", "What"),
         ("site", "Update the site", "Step", "Command"), ("train", "Train", "What", "Command")]


def mono_wrap(text: str, width: float, size: float) -> list[str]:
    """Words of a monospaced label in lines no wider than `width`."""
    lines, cur = [], ""
    for w in text.split(" "):
        nxt = f"{cur} {w}" if cur else w
        if cur and text_width(nxt, size, mono=True) > width:
            lines.append(cur)
            cur = w
        else:
            cur = nxt
    return lines + ([cur] if cur else [])


def said(data: core.Data, path: str, phrase: str) -> str:
    """A phrase of another record, checked there word for word, as a drawing prints it."""
    overview.says(data, path, phrase)
    return plain(phrase)


@figure(1, HOW, "steps", [REC])
def steps(data: core.Data) -> Drawn:
    boxes, links, opts = [], [], []
    for task, heading, first, second in TASKS:
        rows = table(data, heading)
        assert rows[0][:3] == [first, second, "Where"], (heading, rows[0])
        prev = None
        for i, r in enumerate(rows[1:]):
            k = f"{task}{i}"
            title, cmd, where = plain(r[0]), clean(r[1]), plain(r[2])
            boxes.append(B(k, title, cmd, at=(i % 4, i // 4), mono=False, only=("task", task), short=title,
                           facts=[("Command" if second == "Command" else "What", cmd), ("Where", where)]))
            opts.append(Option(k, title, when=f"task={task}"))
            if prev:
                links.append(L(prev, k, only=("task", task)))
            prev = k
    task_row = Row("task", "Task", [Option(t_, h, default=(t_ == "rollout")) for t_, h, *_ in TASKS])
    d = Diagram("fig-steps", boxes, links, "The steps of the four tasks",
                "Pick a task: run a rollout, write the operator's notes, update the site or train. Its steps appear in "
                "order, four to a row, each with its command; pick a step for the command and the machine it runs on.",
                cols=4, toggles=[task_row], pick_label="Step", pick="rollout0", light_state={"task": "rollout"},
                gap_y=1.8, phone_split="task", card="cols", card_label_w=110)
    # The pick row shows only the steps of the picked task.
    drawn = d.drawn("")
    rows = [task_row, Row("part", "Step", opts)]
    body = core.explorer_body("fig-steps", rows, [Panel("all", d.title, d.draw(d.wide_size), d.draw(PHONE))],
                              {"task": "rollout", "part": "rollout0"}, "all")
    caption = ("The steps of each task with its exact command, as the record's how-tos give them. Pick a task, then a "
               "step, or click or press Enter on a box, for the command and the machine it runs on. Run the commands "
               "from the repository root on the workstation unless the card says otherwise.")
    return Drawn(body, caption, drawn.title)


@figure(3, HOW, "menu", [REC])
def menu(data: core.Data) -> Drawn:
    rows = table(data, "Run a rollout")
    menu_rows = table(data, "Write the operator's notes")
    del menu_rows
    text = data.text(REC)
    i = text.index("What the menu asks, in order")
    part = text[i:]
    m_rows = []
    for ln in part.splitlines()[1:]:
        if ln.startswith("|"):
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if not all(set(c) <= set("-: ") for c in cells):
                m_rows.append(cells)
        elif m_rows:
            break
    assert [r[0] for r in m_rows] == ["Step", "Model", "Checkpoint", "Weights", "Training", "Start"], m_rows
    del rows
    flux = frozenset({"flux"})
    subs = {"Model": "newest first; Enter picks the newest", "Checkpoint": "Enter picks the last",
            "Weights": "FLUX 3 Action only: raw or EMA", "Training": "on the GPU? it asks", "Start": "the launcher, in the data folder"}
    boxes = []
    for i, r in enumerate(m_rows[1:]):
        name = plain(r[0])
        boxes.append(B(name.lower(), name, subs[name], at=(i, 0), lit=flux if name == "Weights" else None,
                       facts=[("Shows or asks", plain(r[1])), ("Code", plain(r[2]))]))
    for b in boxes:
        q(data, b.facts[0][1])
    links = [L(a.key, b.key) for a, b in zip(boxes, boxes[1:]) if b.key != "weights" and a.key != "weights"]
    links += [L("checkpoint", "weights", lit=flux), L("weights", "training", lit=flux)]
    links.append(L("checkpoint", "training", lit=frozenset({"pi05", "isaac"}), phone=True))
    d = Diagram("fig-menu", boxes, links, "What the rollout menu asks",
                "bash lab/rollout/rollout.sh asks for a model, then a checkpoint, for FLUX 3 Action also raw or EMA "
                "weights, warns when a training is on the GPU, and starts the launcher.",
                cols=5, light=FAMILY_ROW, light_color=FAMILY_COLOR, pick_label="Step", pick="model",
                light_state={"family": "flux"}, canvas=1000)
    caption = ("What <code>bash lab/rollout/rollout.sh</code> asks, in order. Pick a model family: only FLUX 3 Action "
               "gets the question about raw or EMA weights. Pick a step, or click or press Enter on its box, for what "
               "the menu shows. From the record's table of the menu's steps.")
    return d.drawn(caption)


@figure(4, HOW, "session", [REC])
def session(data: core.Data) -> Drawn:
    typed = table(data, "How the typed command reaches the policy")
    what = lambda k: clean(cell(typed, k, "What happens"))
    boxes = [
        B("launch", "Launch", "checks, home pose, the model loads", at=(0, 0),
          facts=[("Then", q(data, "Then the session loads the model once, and the arm does not move until the operator "
                                  "types /start or /go"))]),
        B("note", "/note <text>", "any time: a note on the last take", at=(1, 0), mono=False,
          facts=[("/note", what("/note <text>, or any line without /"))]),
        B("wait", "Waiting", "the model is loaded, the arm still", at=(0, 1),
          facts=[("While waiting", q(data, "the arm does not move until the operator types /start or /go"))]),
        B("stop", "/stop or one Ctrl-C", "ends the session", at=(2, 1),
          facts=[("/stop", what("/stop")), ("Ctrl-C", q(data, "or at one Ctrl-C, which LeRobot handles cleanly"))]),
        B("take", "A take", "/go R3 L1, or /t R3 L1 then /start", at=(0, 2),
          facts=[("/go R3 L1", what("/go R3 L1")), ("/t R3 L1", what("/t R3 L1")), ("/start", what("/start"))]),
        B("end", "Arm home, torque off", "the recording is closed", at=(2, 2),
          facts=[("Then", q(data, "The arm returns home and its torque goes off"))]),
        B("reset", "Back home", "/reset, or the take's seconds run out", at=(1, 3),
          facts=[("/reset", what("/reset")), ("A take ends", q(data, "A take ends when its seconds run out or at /reset"))]),
        B("upload", "Upload", "π0.5 and Isaac 0.5; not FLUX 3 Action", at=(2, 3),
          facts=[("After /stop", q(data, "After the session, pi05.sh and isaac.sh run lab/publishing/upload_session.py on "
                                         "the recording")),
                 ("By hand", q(data, "lab/.venv/bin/python lab/publishing/upload_session.py <recording folder>"))]),
    ]
    links = [L("launch", "wait"), L("wait", "note", "any time", dash=True), L("wait", "take", "/go"),
             L("take", "reset"), L("reset", "wait", "again"), L("wait", "stop", "/stop"), L("stop", "end"),
             L("end", "upload")]
    d = Diagram("fig-session", boxes, links, "A session, from launch to upload",
                "After launch the model is loaded and the arm waits; /go starts a take; /reset or the end of its seconds "
                "brings the arm home and back to waiting; /note can be typed any time; /stop ends the session, the arm "
                "goes home, and π0.5 and Isaac 0.5 upload the recording.",
                cols=3, pick_label="Part", pick="take", gap_y=2.2, schematic=True,
                phone_order=["launch", "wait", "note", "take", "reset", "stop", "end", "upload"], card="beside",
                card_w=380)
    caption = ("A session from launch to upload, as the commands move it. Pick a part, or click or press Enter on its "
               "box, for the command's words in the record. A take is one recorded episode; a session holds several, "
               "all with the same checkpoint.")
    return d.drawn(caption)


@figure(5, HOW, "note-line", [EVAL])
def note_line(data: core.Data) -> Drawn:
    fid = "fig-note-line"
    guide = table(data, "The notes format", EVAL)
    assert guide[0] == ["What happened", "Write", "Example"], guide[0]
    fmt = "<n>: <source> <destination>: <what happened>"
    overview.says(data, EVAL, f"{fmt}")
    cases = [(plain(r[0]), plain(r[1]), plain(r[2])) for r in guide[1:]]
    keys = [re.sub(r"[^a-z]+", "-", c[0].lower()).strip("-")[:24] for c in cases]
    parts = [("n", "the move's number"), ("source", "where the vial starts"), ("destination", "where it should go"),
             ("what happened", "in the guide's words")]

    def split(ex: str) -> list[str]:
        m = re.match(r"(\w+): (\S+) (\S+): (.*)$", ex)
        assert m, ex
        return [m.group(1), m.group(2), m.group(3), m.group(4)]

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        y = pad + s * 0.6
        body.append(t(pad, y + s * 0.4, "One line per move, in notes/<name>.txt:", s * 0.9, SUB))
        y += s * 2.2
        fs = size.head * (1.1 if wide else 0.95)
        colors = [SUB, BLUE, VIOLET, ACCENT]
        # The format, each part in its colour, labelled under it.
        x = pad
        segs = ["<n>", "<source>", "<destination>", "<what happened>"]
        seps = [": ", " ", ": ", ""]
        if wide:
            for seg, sep, c, (_nm, lab) in zip(segs, seps, colors, parts):
                w = text_width(seg, fs, mono=True)
                body.append(t(x, y, seg, fs, c, weight=600, mono=True))
                body.append(line(x, y + s * 0.5, x + w, y + s * 0.5, c, 2))
                body.append(t(x, y + s * 1.7, lab, s * 0.8, c))
                x += w + text_width(sep, fs, mono=True) + (s * 3.2 if sep else 0)
            y += s * 3.4
        else:
            for seg, c, (_nm, lab) in zip(segs, colors, parts):
                body.append(t(pad, y, seg, fs, c, weight=600, mono=True))
                body.append(t(pad + max(text_width(g, fs, mono=True) for g in segs) + s, y, lab, s * 0.85, c))
                y += fs * 1.5
            y += s * 0.6
        body.append(line(pad, y, size.w - pad, y, LINE, 1))
        y += s * 1.6
        top = y
        last = y
        for k, (what, write, ex) in zip(keys, cases):
            yy = top
            out = [t(pad, yy, "Example", s * 0.85, SUB)]
            yy += fs * 1.3
            x = pad
            ex_parts = split(ex)
            if wide:
                for seg, sep, c in zip(ex_parts, seps, colors):
                    out.append(t(x, yy, seg, fs, c, weight=600, mono=True))
                    x += text_width(seg + sep, fs, mono=True)
                yy += s * 2.0
            else:
                out.append(t(pad, yy, f"{ex_parts[0]}: {ex_parts[1]} {ex_parts[2]}:", fs, INK, weight=600, mono=True))
                yy += fs * 1.55
                for ln in mono_wrap(ex_parts[3], size.w - 2 * pad, fs):
                    out.append(t(pad, yy, ln, fs, ACCENT, weight=600, mono=True))
                    yy += fs * 1.55
                yy += s * 0.6
            from related import fact_card
            m, yb = fact_card(pad, yy, size.w - 2 * pad, what, INK, [("Write", write)], size, 120)
            out.append(m)
            body.append(core.layer("case", k, "".join(out), k == keys[0]))
            last = max(last, yb)
        desc = ("The format of a line of the operator's notes, <n>: <source> <destination>: <what happened>, and for each "
                "case of the writing guide what to write, with its example: " +
                "; ".join(f"{w}: {e}" for w, _wr, e in cases) + ".")
        return core.svg(sid, size, last + pad * 0.5, "How to write a line of the operator's notes", desc, body)

    rows = [Row("case", "What happened", [Option(k, c[0]) for k, c in zip(keys, cases)])]
    body = core.explorer_body(fid, rows, [Panel("all", "How to write a line of the operator's notes", draw(WIDE),
                                                draw(PHONE))], {"case": keys[0]}, "all")
    caption = ("How to write one line of the operator's notes: the move's number, where the vial starts, where it "
               "should go, and what happened in the guide's words. Pick what happened for what to write and the guide's "
               "example. From the writing guide in the evaluation record, which owns it.")
    return Drawn(body, caption, "How to write a line of the operator's notes")


@figure(6, HOW, "notes-flow", [REC, EVAL])
def notes_flow(data: core.Data) -> Drawn:
    stages = table(data, "The outcome kinds and how they map to the stages", EVAL)
    out_stage = [(plain(r[0]), plain(r[2])) for r in stages[1:]]
    boxes = [
        B("txt", "notes/<name>.txt", "one line per move, typed at the robot", at=(0, 0), mono=True, short="The notes",
          facts=[("Typed", said(data, EVAL, "The operator types one line per move at the robot into `notes/<name>.txt`")),
                 ("First line", q(data, "The first line of notes/<name>.txt names it, such as A 16000: plain bagel"))]),
        B("rules", "scripts/notes_to_yaml.py", "rules on the part after the last \"then\"", at=(1, 0), mono=True,
          short="notes_to_yaml.py",
          facts=[("Reads", said(data, EVAL, "The script reads only the part of a note after the last \"then\" (the final result) "
                                            "and applies these rules in this order; the first that matches decides")),
                 ("Stops", said(data, EVAL, "A note that no rule reads stops the script (\"so nothing is guessed\")"))]),
        B("yaml", "notes/<name>.yaml", "n, move, outcome, ended, retried, takes", at=(2, 0), mono=True, short="The yaml",
          facts=[("Holds", said(data, EVAL, "one entry per noted move with `n`, `move`, `outcome`, `ended`, `retried`, "
                                            "`first_try` (for a retried move), `note` and `takes`"))]),
        B("build", "scripts/build_data.py", "scores the sessions from the yaml", at=(2, 1), mono=True, short="build_data.py",
          facts=[("Scores", said(data, EVAL, "`scripts/build_data.py` scores the sessions from the yaml")),
                 ("Stages", "; ".join(f"{o} → {st}" for o, st in out_stage))]),
        B("score", "The score of a run", "src/lib/score.ts", at=(1, 1), short="Score",
          facts=[("Defined", said(data, EVAL, "Defined once in `src/lib/score.ts` (`scoreRun`)")),
                 ("Is", said(data, EVAL, "the plain mean of those shares. The bin is left out."))]),
        B("site", "The website and these pages", "src/data/*.json", at=(0, 1), short="The site",
          facts=[("Writes", q(data, "src/data/*.json")),
                 ("Runs it all", q(data, "scripts/update_site.py runs these steps in order, with checks between them"))]),
    ]
    links = [L("txt", "rules"), L("rules", "yaml"), L("yaml", "build"), L("build", "score", "stages"),
             L("score", "site")]
    d = Diagram("fig-notes-flow", boxes, links, "From a line of notes to the score",
                "notes/<name>.txt is read by scripts/notes_to_yaml.py into notes/<name>.yaml, which scripts/build_data.py "
                "scores into the three outcome stages; the score of a run is defined in src/lib/score.ts and shown on the "
                "website and these pages.",
                cols=3, pick_label="Part", pick="rules", gap_y=3.0, canvas=1000)
    caption = ("From a line of the operator's notes to a run's score. Pick a part, or click or press Enter on its box, "
               "for what the evaluation record says of it; the card of <code>build_data.py</code> lists which outcome "
               "goes to which stage.")
    return d.drawn(caption)


@figure(7, HOW, "update-steps", [REC, WEBSITE])
def update_steps(data: core.Data) -> Drawn:
    w = lambda p_: said(data, WEBSITE, p_)
    publish, check = frozenset({"publish"}), frozenset({"publish", "check"})
    rows = table(data, "From the arm test to the website")
    boxes = [
        B("notes", "1. The notes", "notes/<name>.txt", at=(0, 0), lit=check,
          facts=[("Website record", w("The operator writes one line per move at the robot into `notes/<name>.txt`."))]),
        B("yaml", "2. notes_to_yaml.py", "the yaml a model is scored from", at=(1, 0), lit=check, mono=False,
          facts=[("Website record", w("`scripts/notes_to_yaml.py` turns each notes file into the yaml a model is scored "
                                      "from."))]),
        B("build", "3. build_data.py", "src/data/*.json", at=(2, 0), lit=check,
          facts=[("Website record", w("`scripts/build_data.py` reads those, the training logs and the rollout reports "
                                      "from the `~/lerobot` checkout and writes `src/data/*.json`."))]),
        B("clips", "4. make_clips.py", "videos and posters, public/media/", at=(3, 0), lit=check,
          facts=[("Website record", w("`scripts/make_clips.py` cuts the videos and posters named in `curation.yaml` into "
                                      "`public/media/`"))]),
        B("pages", "5. The pages", "import the JSON and render it", at=(0, 1), lit=check,
          facts=[("Website record", w("The pages import the JSON and render it."))]),
        B("figs", "6. docs_figures", "the documentation's figures", at=(1, 1), lit=check,
          facts=[("Code", clean(cell(rows, "Draw the documentation's figures", "Code"))),
                 ("Writes", clean(cell(rows, "Draw the documentation's figures", "Writes")))]),
        B("push", "Push to main", "publishes both sites", at=(2, 1), lit=publish,
          facts=[("Website record", w("`scripts/update_site.py` runs these steps in order with checks between them and, "
                                      "unless told otherwise, pushes to `main`")),
                 ("Go", q(data, "A push is a publication, so it needs the person's go for that push"))]),
        B("stop", "Stops on notes for a model the site lacks", "a known defect", at=(3, 1),
          problem="the wrong reason",
          facts=[("Known defect", w("When no model in `models.yaml` has that name and the file has no yaml yet, it stops "
                                    "at step 3 with \"put the model's name on the first line\", although the name is "
                                    "there."))]),
    ]
    links = [L("notes", "yaml", lit=check), L("yaml", "build", lit=check), L("build", "clips", lit=check),
             L("clips", "pages", lit=check), L("pages", "figs", lit=check), L("figs", "push", lit=publish)]
    light = Row("run", "Run", [Option("check", "--no-deploy"), Option("publish", "publish")])
    d = Diagram("fig-update-steps", boxes, links, "What update_site.py does",
                "The notes, notes_to_yaml.py, build_data.py, make_clips.py, the pages and docs_figures, then a push to "
                "main unless --no-deploy is given; it stops for the wrong reason on notes for a model the site lacks.",
                cols=4, light=light, light_color={"check": ACCENT, "publish": ACCENT}, pick_label="Step", pick="build",
                light_state={"run": "check"}, gap_y=3.0)
    caption = ("What <code>scripts/update_site.py</code> runs, in the website record's order. Pick <i>--no-deploy</i> to "
               "check and rebuild only, or <i>publish</i> to push to <code>main</code> as well, which publishes both "
               "sites. The red box is its known defect. Pick a step, or click or press Enter on its box, for the "
               "website record's words; that record owns this path.")
    return d.drawn(caption)


@figure(2, HOW, "who-runs", [REC])
def who_runs(data: core.Data) -> Drawn:
    fid = "fig-who-runs"
    places = ["at the robot", "the workstation", "in the session", "any machine with the repository", "any machine with Python 3.12",
              "the cluster's login node"]
    heads = {"at the robot": "At the robot", "the workstation": "Workstation", "in the session": "In the session",
             "any machine with the repository": "Any machine", "any machine with Python 3.12": "With Python 3.12",
             "the cluster's login node": "Cluster login node"}
    items = []
    for task, heading, first, second in TASKS:
        rows = table(data, heading)
        for r in rows[1:]:
            where = plain(r[2])
            assert where in places, f"a place the figure does not draw: {where}"
            items.append((task, plain(r[0]), clean(r[1]), where))
    task_names = {t_: h for t_, h, *_ in TASKS}

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        y = pad + s * 0.4
        if wide:
            # Each task's name stands in a column at the left of its steps, not on a line of its own.
            gut_w, lab_w = s * 6.4, s * 17
            cw = (size.w - 2 * pad - gut_w - lab_w) / len(places)
            x_pl = pad + gut_w + lab_w
            for i, pl in enumerate(places):
                for j, ln in enumerate(core.wrap_text(heads[pl], cw - 8, s * 0.85)):
                    body.append(t(x_pl + (i + 0.5) * cw, y + s * 0.9 + j * s * 1.05, ln, s * 0.85, SUB, "middle",
                                  weight=600))
            y += s * 2.9
            rh = s * 1.35
            for task, *_h in TASKS:
                steps_ = [it for it in items if it[0] == task]
                if task != TASKS[0][0]:
                    y += s * 0.35
                    body.append(line(pad, y - s * 0.17, size.w - pad, y - s * 0.17, SUB, 1))
                band = rect(pad - 4, y, size.w - 2 * pad + 8, rh * len(steps_), ACCENT, rx=6, extra=' fill-opacity="0.10"')
                body.append(core.layer("task", task, band, task == "rollout"))
                for j, ln in enumerate(core.wrap_text(task_names[task], gut_w - s * 0.6, s * 0.92 * 1.04)):
                    body.append(t(pad, y + rh * 0.68 + j * s * 1.1, ln, s * 0.92, INK, weight=650))
                for _t, step, cmd, where in steps_:
                    body.append(t(pad + gut_w + s * 0.4, y + rh * 0.68, step, s * 0.85, INK))
                    i = places.index(where)
                    cx = x_pl + (i + 0.5) * cw
                    body.append(f'<circle cx="{cx:.1f}" cy="{y + rh / 2:.1f}" r="{s * 0.36:.1f}" fill="{ACCENT}"/>')
                    body.append(line(pad + gut_w, y + rh, size.w - pad, y + rh, LINE, 0.8))
                    y += rh
        else:
            for task, step, cmd, where in items:
                pass
            cur = None
            for task, step, cmd, where in items:
                if task != cur:
                    y += s * 0.4
                    body.append(t(pad, y + s * 0.9, task_names[task], s * 0.95, INK, weight=650))
                    y += s * 1.6
                    cur = task
                band_h = s * 2.7
                band = rect(pad - 4, y, size.w - 2 * pad + 8, band_h, ACCENT, rx=6, extra=' fill-opacity="0.10"')
                body.append(core.layer("task", task, band, task == "rollout"))
                body.append(t(pad + s * 0.4, y + s * 1.05, step, s * 0.85, INK))
                body.append(t(pad + s * 0.4, y + s * 2.25, heads[where], s * 0.8, ACCENT, weight=600))
                y += band_h + s * 0.2
        desc = "Where each step of the four how-tos runs: " + "; ".join(f"{st}: {w_}" for _t, st, _c, w_ in items) + "."
        return core.svg(sid, size, y + pad * 0.6, "Where each step runs", desc, body)

    rows = [Row("task", "Task", [Option(t_, h) for t_, h, *_ in TASKS])]
    body = core.explorer_body(fid, rows, [Panel("all", "Where each step runs", draw(WIDE), draw(PHONE))],
                              {"task": "rollout"}, "all")
    caption = ("Where each step of the four how-tos runs, one dot a step. Almost everything needs the workstation, "
               "where the arm, the recordings and the data folder are; only the documentation's figures and build run "
               "on any machine with the repository. Pick a task to light its steps. From the \"Where\" column of the "
               "record's how-tos.")
    return Drawn(body, caption, "Where each step runs")


@figure(8, HOW, "train-choice", [REC])
def train_choice(data: core.Data) -> Drawn:
    fid = "fig-train-choice"
    rows = table(data, "Train")
    cmd = {plain(r[0]): (clean(r[1]), plain(r[2])) for r in rows[1:]}
    q(data, "lab/training/cluster/ holds no job for FLUX 3 Action")
    grid = {
        ("pi05", "ws"): [cmd["π0.5 or FLUX 3 Action, from the menu"], cmd["π0.5 directly"],
                         cmd["Walk the menu without starting anything"]],
        ("flux", "ws"): [cmd["π0.5 or FLUX 3 Action, from the menu"], cmd["Walk the menu without starting anything"]],
        ("isaac", "ws"): [cmd["Isaac 0.5, the action expert only"], cmd["Stop the Isaac 0.5 training for good"]],
        ("pi05", "cl"): [cmd["A π0.5 retrain on the cluster"], cmd["Follow the cluster's trainings"]],
        ("isaac", "cl"): [cmd["Isaac 0.5 on the cluster"], cmd["Follow the cluster's trainings"]],
        ("flux", "cl"): [],
    }
    notes = {("flux", "cl"): q(data, "lab/training/cluster/ holds no job for FLUX 3 Action"),
             ("pi05", "ws"): q(data, "It starts the training as a systemd user unit, so it survives a closed terminal"),
             ("flux", "ws"): q(data, "It starts the training as a systemd user unit, so it survives a closed terminal"),
             ("isaac", "ws"): q(data, "The Isaac 0.5 training is the systemd user service isaac-expert, which restarts "
                                      "after a crash or a reboot"),
             ("pi05", "cl"): q(data, "The π0.5 retrains, Plain Bagel and Mango Pudding, in chained 12-hour jobs on A100s"),
             ("isaac", "cl"): q(data, "A chained job for Isaac 0.5 exists too, but both Isaac models trained on the "
                                      "workstation")}
    fams = list(FAMILY_COLOR)
    name = {"pi05": "π0.5", "isaac": "Isaac 0.5", "flux": "FLUX 3 Action"}
    where = [("ws", "On the workstation"), ("cl", "On the cluster")]

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        y = pad + s * 0.4
        lab_w = s * 7.5 if wide else 0
        cw = (size.w - 2 * pad - lab_w) / 2
        if wide:
            for i, (wk, wl) in enumerate(where):
                body.append(core.clickable(t(pad + lab_w + i * cw + s * 0.6, y + s, wl, s, SUB, weight=650),
                                           {"where": wk}, wl))
            y += s * 2.0
        cell_h = s * 4.1
        for f in fams:
            if wide:
                body.append(core.clickable(t(pad, y + cell_h * 0.6, name[f], s, FAMILY_COLOR[f], weight=650),
                                           {"family": f}, f"Show {name[f]}"))
            for i, (wk, wl) in enumerate(where):
                if wide:
                    x0, yy, w_ = pad + lab_w + i * cw, y, cw - s * 0.6
                else:
                    x0, yy, w_ = pad + i * cw, y + s * 1.5, cw - s * 0.4
                cmds = grid[(f, wk)]
                first = cmds[0][0] if cmds else "no job"
                label = core.wrap_text(first.split(" ")[0] if not wide else first, w_ - s, s * 0.8)
                mark = rect(x0, yy, w_, cell_h, core.BG, FAMILY_COLOR[f] if cmds else LINE, 1.5 if cmds else 1.2, rx=8,
                            extra="" if cmds else ' stroke-dasharray="5 4"')
                from arch_parts import _hard
                txt = _hard(core.wrap_text(first, w_ - s * 1.2, s * 0.8 * 1.1), w_ - s * 1.2, s * 0.8, bool(cmds))[:3]
                mark += "".join(t(x0 + s * 0.5, yy + s * 1.15 + j * s * 1.05, ln, s * 0.8, INK if cmds else DIM,
                                  mono=bool(cmds)) for j, ln in enumerate(txt))
                del label
                body.append(core.clickable(mark, {"family": f, "where": wk}, f"{name[f]}, {wl}"))
                ring = rect(x0 - 4, yy - 4, w_ + 8, cell_h + 8, "none", INK, 2.5, rx=11)
                body.append(core.layer("family", f, core.layer("where", wk, ring, wk == "ws"), f == "pi05"))
            if not wide:
                body.append(t(pad, y + s * 1.0, name[f], s * 0.95, FAMILY_COLOR[f], weight=650))
                y += s * 1.5
            y += cell_h + s * 0.9
        y += s * 0.4
        body.append(line(pad, y, size.w - pad, y, LINE, 1))
        cy, last = y + s * 0.8, y
        from related import fact_card
        for f in fams:
            for wk, wl in where:
                cmds = grid[(f, wk)]
                items = [(where_, c) for c, where_ in cmds] or [("Command", "none")]
                items = [("Run", c) for c, _w in cmds] or [("Command", "none in lab/training/cluster/")]
                items.append(("Note", notes[(f, wk)]))
                if cmds:
                    items.append(("Where", cmds[0][1]))
                m, yb = fact_card(pad, cy, size.w - 2 * pad, f"{name[f]}, {wl.lower()}", FAMILY_COLOR[f], items, size, 120)
                body.append(core.layer("family", f, core.layer("where", wk, m, wk == "ws"), f == "pi05"))
                last = max(last, yb)
        desc = ("Which command trains which family where: π0.5 and FLUX 3 Action on the workstation from the training "
                "menu, Isaac 0.5 there with train_expert_ws.sh; π0.5 on the cluster with its sbatch jobs; a job for Isaac 0.5 "
                "exists there too, but both Isaac models trained on the workstation; no cluster job for FLUX 3 Action.")
        return core.svg(sid, size, last + pad * 0.6, "Which command trains which family where", desc, body)

    rows_ = [FAMILY_ROW, Row("where", "Where", [Option("ws", "the workstation"), Option("cl", "the cluster")])]
    body = core.explorer_body(fid, rows_, [Panel("all", "Which command trains which family where", draw(WIDE),
                                                 draw(PHONE))], {"family": "pi05", "where": "ws"}, "all")
    caption = ("Which command trains which model family, on the workstation or on the cluster. Pick a family and a "
               "place, or click or press Enter on a cell, for the commands and how the training keeps running. FLUX 3 "
               "Action has no cluster job. From the record's training how-to.")
    return Drawn(body, caption, "Which command trains which family where")


@figure(9, HOW, "cluster-chain", [REC, TRAINING])
def cluster_chain(data: core.Data) -> Drawn:
    tr = lambda p_: said(data, TRAINING, p_)
    chain = tr("each job saves a checkpoint, works out whether the next one would still fit in its time limit, and if "
               "not stops and hands over to a job it queued beforehand, which resumes from the last checkpoint")
    boxes = [
        B("submit", "Submit once", "from ~/lerobot on the login node", at=(0, 0), short="Submit",
          facts=[("Command", q(data, "cd ~/lerobot && sbatch ~/vial-sort/lab/training/cluster/slurm_train_b.sbatch")),
                 ("Where", q(data, "the cluster's login node"))]),
        B("job1", "Job 1", "queues job 2 first, then trains", at=(1, 0), facts=[("Training record", chain)]),
        B("ckpt", "After each checkpoint", "does the next one still fit?", at=(2, 0), short="Checkpoint",
          facts=[("Training record", chain)]),
        B("hand", "No: it stops there", "and hands over", at=(2, 1), short="Stop", facts=[("Training record", chain)]),
        B("job2", "Job 2", "resumes from the last checkpoint", at=(1, 1), facts=[("Training record", chain)]),
        B("follow", "Follow it", "from the workstation", at=(0, 1),
          facts=[("Command", q(data, "bash lab/training/cluster/progress_cluster.sh")),
                 ("Where", q(data, "Follow the cluster's trainings"))]),
    ]
    tr("Each run took two jobs. A chained test with 40 steps was run first.")
    boxes[4].facts.append(("Recorded", tr("Each run took two jobs. A chained test with 40 steps was run first.")))
    links = [L("submit", "job1"), L("job1", "ckpt"), L("ckpt", "hand", "no"), L("hand", "job2"),
             L("job2", "ckpt", "again", dash=True), L("follow", "job2", "progress", dash=True)]
    d = Diagram("fig-cluster-chain", boxes, links, "How a training runs on the cluster in 12-hour jobs",
                "Submit once from the login node; each job queues its successor, trains, and after every checkpoint "
                "checks whether the next one still fits in its time limit; if not it stops and the successor resumes "
                "from the last checkpoint. Its progress is followed from the workstation.",
                cols=3, pick_label="Part", pick="ckpt", schematic=True, gap_y=3.0, canvas=960)
    caption = ("How a training runs on the cluster in chained 12-hour jobs, as the training record describes it; a "
               "schematic, not a log. Pick a part, or click or press Enter on its box, for the record's words. The lab "
               "guide owns how to set the cluster up.")
    return d.drawn(caption)


@figure(10, HOW, "problems", [REC])
def problems(data: core.Data) -> Drawn:
    found = table(data, "Known problems")
    rows = [(plain(r[0]), plain(r[1])) for r in found[1:]]
    assert len(rows) == 7, len(rows)
    q(data, "None of these is fixed. Four are recorded elsewhere, and linked here")
    q(data, "Seven were found in the code while this record was written, on 2026-12-13, and are not fixed")
    short = ["flux.sh: no upload step", "flux.sh: no upload limit", "Old tools/ paths", "isaac.sh: two cameras",
             "upload_session.py: names", "Train menu: Isaac rollouts", "Evaluation record: sources"]
    recorded = [
        ("noop", "train.sh stops silently", "NOOP=0", "The lab guide",
         q(data, "lab/training/pi05/train.sh stops without a message when NOOP=0")),
        ("site", "update_site.py stops for the wrong reason", "notes for a model the site lacks", "The website record",
         q(data, "scripts/update_site.py stops for the wrong reason on notes whose model the site lacks")),
        ("cards", "Isaac recordings' cards", "name no model", "Open work",
         q(data, "The Hugging Face cards of the Isaac rollout recordings name no model")),
        ("repoint", "The site still reads ~/lerobot", "code migration, step 5", "Open work",
         q(data, "The site's scripts still read the data, and some code, from ~/lerobot")),
    ]
    # The wide grid: the four recorded before in the first row, the seven found below them, four to a row.
    button = ["train.sh NOOP", "update_site.py", "Isaac cards", "~/lerobot reads"]
    wsub = {"site": "for a model it lacks"}       # the wide grid's boxes are narrow
    boxes = []
    for i, (k, ti, sub, where, fact) in enumerate(recorded):
        boxes.append(B(k, ti, sub, at=(i, 0), problem=f"recorded in {where.lower()}", wsub=wsub.get(k),
                       short=button[i], facts=[("Recorded in", where), ("Problem", fact)]))
    for i, ((what, ev), sh) in enumerate(zip(rows, short)):
        boxes.append(B(f"f{i}", sh, "", at=(i % 4, 1 + i // 4), problem="found on 2026-12-13", short=sh,
                       facts=[("Found", what), ("Evidence", ev)]))
    frames = [F("Recorded before", [b.key for b in boxes[:4]]), F("Found in the code on 2026-12-13",
                                                                   [b.key for b in boxes[4:]])]
    d = Diagram("fig-problems", boxes, [], "The known problems of the code",
                "Four problems recorded before in the lab guide, the website record and open work, and seven found in "
                "the code on 2026-12-13 while the architecture record was written; none is fixed.",
                cols=4, frames=frames, pick_label="Problem", pick="f0", gap_y=1.0, gap_x=1.2, card="cols", card_label_w=130,
                phone_order=["noop", "site", "f0", "f1", "cards", "repoint", "f2", "f3", "f4", "f5", "f6"])
    caption = ("The known problems of the code, none fixed: four recorded before, and seven found in the code while the "
               "architecture record was written. Pick one, or click or press Enter on its box, for the problem and its "
               "evidence. From the record's known problems.")
    return d.drawn(caption)
