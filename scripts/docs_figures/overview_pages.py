"""Figures of the three Overview pages added on 2026-12-14, and the new figures of Decisions and Glossary.

    docs/topics/overview/where-it-stands/index.md   Where the project stands
    docs/topics/overview/what-was-tried/index.md    What was tried, and what came of it
    docs/topics/overview/what-went-wrong/index.md   What went wrong, and how it was found
    docs/topics/overview/decisions/index.md         Who decided what, and why (Figures 2 to 7)
    docs/topics/overview/glossary/index.md          What every name means (Figures 1, 2, 4 to 9)

These pages only collect and link. Every status, verdict, number and quote a figure prints is
taken from a record and asserted there word for word with `overview.says` (the `said` lists
below), or read from src/data/. A card's status word is the record's own: fixed, not solved,
not fixed, not proven, decided. The figures of Timeline and the existing ones of Decisions and
Glossary stay in overview.py.
"""
from __future__ import annotations

import datetime as dt
import html
import re
from dataclasses import dataclass, field

import core
import ov_parts
import overview
import results as res
from core import DIM, INK, LINE, SUB, WIDE, Drawn, Legend, Option, Panel, Row, Size, esc, figure, line, rect, t
from mt_parts import PHONE, family_key
from ov_parts import (ACCENT, BG, PANEL, Board, Chip, Dot, Strip, badge, badge_swatch, board_body, card, para, ring,
                      strip_body, wrap)

says = overview.says
day = overview.day

EVALUATION, MODELS, TRAINING, RESULTS = overview.EVALUATION, overview.MODELS, overview.TRAINING, overview.RESULTS
DEMOS, RIG, WEBSITE, CONVENTIONS = overview.DEMOS, overview.RIG, overview.WEBSITE, overview.CONVENTIONS
WORKLOG, LABNOTES, ISAAC_NOTE, MIGRATION = overview.WORKLOG, overview.LABNOTES, overview.ISAAC_NOTE, overview.MIGRATION
REVIEW, CONTEXT = overview.REVIEW, overview.CONTEXT
OPEN = "docs/open/OPEN.md"
ARCH = "docs/topics/architecture/architecture.md"
RELATED = "docs/topics/related-work/related-work.md"
NOTE_4NOV = "docs/experiments/2026-11-04-b4000-arm-test/b4000-arm-test.md"
NOTE_9NOV = "docs/experiments/2026-11-09-a16000-arm-test/a16000-arm-test.md"
GLOSSARY_PAGE = "docs/topics/overview/glossary/index.md"

STANDS = "overview/where-it-stands"
TRIED = "overview/what-was-tried"
WRONG = "overview/what-went-wrong"

FAM = {"pi05": core.family_color("pi05"), "isaac": core.family_color("isaac"), "flux": core.family_color("flux")}
FAM_NAME = {"pi05": "π0.5", "isaac": "Isaac 0.5", "flux": "FLUX 3 Action"}


def said(data: core.Data, pairs: list[tuple[str, str]]) -> None:
    for path, phrase in pairs:
        says(data, path, phrase)


def short(d: dt.date) -> str:
    return f"{d.day} {d.strftime('%b')}"


def ymd(s: str) -> dt.date:
    return dt.date(int(s[:4]), int(s[4:6]), int(s[6:]))


def caption_links(pairs: list[tuple[str, str]]) -> str:
    return ", ".join(f'<a href="{h}">{esc(n)}</a>' for h, n in pairs)


# ══ Where the project stands ═══════════════════════════════════════════════════════════════
# ── 1. The project in numbers ──────────────────────────────────────────────────────────────
@dataclass
class Tile:
    key: str
    value: str
    label: str            # under the number, short
    title: str            # the card's title
    rows: list[tuple[str, str]]


def score_of(row: dict) -> dict:
    return res.score(row["by_destination"])


def tiles(data: core.Data) -> list[Tile]:
    w = data.json("ws220.json")
    r = data.json("results.json")
    reg = data.json("registry.json")["models"]
    rows = r["rows"]
    assert r["total"] == sum(x["rollouts"] for x in rows)
    fams = {}
    for m in reg:
        fams[family_key(m["family"])] = fams.get(family_key(m["family"]), 0) + 1
    scores = [(score_of(x), x) for x in rows]
    passed = [x for s, x in scores if s["verdict"] == "passed"]
    best_s, best = max(((s["total"] or 0), x["label"]) for s, x in scores)
    assert best == "Isaac 0.5 Expert · 21k · sync" and core.pct(best_s) == "61%", "the best run changed"
    held = w["heldout_destinations"]
    tests = test_rows(data)
    said(data, [(DEMOS, "51 on 28 October and 99 on 3 November"),
                (DEMOS, "its 220 demonstrations have 48 distinct commands, one for each move"),
                (RESULTS, "The data holds 23 runs and 333 scored rollouts"),
                (RESULTS, "Isaac 0.5 Expert · 21k · sync has the highest score of the 23 runs: 61%"),
                (RESULTS, "so every verdict is still \"Disqualified\""),
                (CONVENTIONS, "slots 2 and 5 are never a source, and slots 2, 4 and 5 never a destination")])
    assert w["episodes"] == 220 and w["moves"] == 48 and len(rows) == 23 and r["total"] == 333 and not passed
    assert len(held) == 6 and len(tests) == 7
    n_dec = len(overview.DECISIONS)
    return [
        Tile("demos", str(w["episodes"]), "demonstrations in the training set",
             f"{w['episodes']} demonstrations: the set every model since November trained on",
             [("What it counts", "The episodes of vial-sort-slots-220: 70 of the first 100, then 51 recorded on 28 "
                                 "October and 99 on 3 November. The Isaac models trained on 212 of them."),
              ("Read from", "episodes and batches of src/data/ws220.json"),
              ("Stated in", "Demonstrations record, the two training sets")]),
        Tile("moves", str(w["moves"]), "moves they cover",
             f"{w['moves']} moves: a source slot and a destination each",
             [("What it counts", "The different moves of the 220, each worded as one sentence: 48 distinct commands, "
                                 "one for each move."),
              ("Read from", "moves of src/data/ws220.json"),
              ("Stated in", "Demonstrations record, how the commands are worded")]),
        Tile("held", f"{len(held)} of 12", "rack slots held out as a destination",
             "6 of the 12 rack slots are never a destination in the demonstrations",
             [("What it counts", "Slots 2, 4 and 5 of each rack: never a destination. Slots 2 and 5 are never a "
                                 "source either. They test whether a model can reach slots no demonstration used."),
              ("Read from", "heldout_destinations of src/data/ws220.json and src/data/october.json"),
              ("Stated in", "Development conventions, “held out”")]),
        Tile("models", str(len(reg)), "models on the website",
             f"{len(reg)} models: {fams['pi05']} π0.5, {fams['isaac']} Isaac 0.5, {fams['flux']} FLUX 3 Action",
             [("What it counts", "Every trained model the website names, from Sweet Corn of 6 October to Isaac Apple "
                                 "of 27 to 29 November. Flux five and the August policies have no entry of their own."),
              ("Read from", "models of src/data/registry.json, written from models.yaml"),
              ("Stated in", "Models record, all models")]),
        Tile("tests", str(len(tests)), "arm tests, 16 Oct to 7 Dec",
             "7 arm tests: each scored rollout belongs to one",
             [("What it counts", "; ".join(f"{a}: {b}" for a, b, _n in tests) + "."),
              ("Read from", "The arm tests one by one, a table of the results record"),
              ("Stated in", "Results record, readings of 2026-12-13")]),
        Tile("runs", str(len(rows)), "runs tested on the arm",
             "23 runs: a model at one checkpoint in one mode",
             [("What it counts", "A run is one model at one checkpoint in one mode, such as Isaac 0.5 Expert · 21k · "
                                 "sync; 17 are sync and 6 are RTC."),
              ("Read from", "rows of src/data/results.json"),
              ("Stated in", "Results record, readings of 2026-12-07")]),
        Tile("rollouts", str(r["total"]), "scored rollouts",
             f"{r['total']} scored rollouts, {r['untrained']} of them on moves no demonstration contains",
             [("What it counts", "n is the total: every scored rollout, failed first tries and untrained moves "
                                 "included; restarts and rollouts under 3 s are left out."),
              ("Read from", "total and untrained of src/data/results.json"),
              ("Stated in", "Results record, readings of 2026-12-07; Evaluation record, decisions behind the scoring")]),
        Tile("passed", str(len(passed)), "runs that passed",
             "No run has passed",
             [("What it counts", "A pass needs a score of 70% with at least 10 rollouts at every one of the 12 rack "
                                 "slots. Only Plain Bagel's R6 has 10, so every run is disqualified on the count."),
              ("Read from", "computed as scoreRun in src/lib/score.ts does, from by_destination of each run"),
              ("Stated in", "Results record, readings of 2026-12-07")]),
        Tile("best", core.pct(best_s), "best score: Isaac 0.5 Expert",
             "61%: Isaac 0.5 Expert · 21k · sync has the highest score",
             [("What it counts", "The mean, over the 12 rack slots, of the share of rollouts that ended in the asked "
                                 "slot: 92% on the trained slots and 30% on the held-out ones."),
              ("Read from", "computed as scoreRun in src/lib/score.ts does"),
              ("Stated in", "Results record, readings of 2026-12-07")]),
        Tile("decisions", str(n_dec), "decisions the records keep",
             f"{n_dec} decisions from 3 November to 13 December",
             [("What it counts", "Each with its date, the words it was made in where the record keeps them, its known "
                                 "weakness and the record section that keeps it."),
              ("Read from", "the cards of Who decided what, and why, each checked against its record"),
              ("Stated in", "the records named on each card")]),
    ]


def test_rows(data: core.Data) -> list[tuple[str, str, str]]:
    """The rows of the results record's table "The arm tests one by one": (test, runs, rollouts)."""
    text = data.text(RESULTS)
    head = "| Test | Runs | Rollouts | In the asked slot |"
    part = text.split(head, 1)[1].splitlines()[2:]
    out = []
    for ln in part:
        if not ln.startswith("|"):
            break
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        out.append((cells[0], re.sub(r"\d+ runs of ", "", cells[1]), cells[2]))
    return out


@figure(1, STANDS, "numbers", ["ws220.json", "results.json", "registry.json", DEMOS, RESULTS, CONVENTIONS])
def numbers(data: core.Data) -> Drawn:
    ts = tiles(data)
    fid = "fig-numbers"
    title = "The project in numbers"
    default = "rollouts"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        cols = 5 if wide else 2
        gap = s * 0.8
        tw = (size.w - 2 * pad - gap * (cols - 1)) / cols
        th = s * (6.8 if wide else 7.8)
        y0 = pad
        for i, tl in enumerate(ts):
            x = pad + (i % cols) * (tw + gap)
            y = y0 + (i // cols) * (th + gap)
            big = s * (2.3 if wide else 2.0)
            marks = rect(x, y, tw, th, BG, LINE, 1.2, rx=10)
            marks += t(x + s * 0.8, y + s * 0.6 + big, tl.value, big, ACCENT, weight=700, mono=True)
            lines = wrap(tl.label, tw - s * 1.2, s)
            assert len(lines) <= (2 if wide else 3), f"tile label too long: {tl.label}"
            for j, ln in enumerate(lines):
                marks += t(x + s * 0.8, y + s * 0.6 + big + s * 2.0 + j * s * 1.25, ln, s, SUB)
            body.append(core.clickable(f"<title>{esc(tl.title)}</title>{marks}", {"number": tl.key}, f"Show {tl.title}"))
            body.append(core.layer("number", tl.key, ring(x, y, tw, th, 10), tl.key == default))
        y = y0 + -(-len(ts) // cols) * (th + gap) + s * 0.4
        bottom = y
        for tl in ts:
            m, yb = card(pad, y, size.w - 2 * pad, tl.title, tl.rows, size)
            body.append(core.layer("number", tl.key, m, tl.key == default))
            bottom = max(bottom, yb)
        desc = "Ten numbers of the project: " + "; ".join(f"{tl.value} {tl.label}" for tl in ts) + "."
        return core.svg(sid, size, bottom + pad * 0.8, title, desc, body)

    panel = Panel("all", title, draw(WIDE), draw(PHONE))
    rows = [Row("number", "Number", [Option(tl.key, tl.value if len(tl.value) < 6 else tl.value) for tl in ts])]
    body = core.explorer_body(fid, rows, [panel], {"number": default}, "all")
    caption = ("Ten numbers that say where the project stands, read from the data of 7 December 2026 or counted on the "
               "page Who decided what, and why. Click a tile, or pick its number above, to see what it counts, the file and key it is "
               "read from and the record that states it: " + caption_links([
                   ("demonstrations-record.html#the-two-training-sets", "demonstrations record"),
                   ("results-record.html#readings-of-2026-12-07", "results record, readings of 2026-12-07"),
                   ("models-record.html#all-models", "models record")]) + ".")
    return Drawn(body, caption, title)


# ── 2. Fixed, answered, not solved ─────────────────────────────────────────────────────────
AREAS = [("all", "All"), ("data", "Demonstrations"), ("training", "Training"), ("arm", "On the arm"),
         ("scoring", "Scoring"), ("rig", "Rig")]


@dataclass
class Item:
    key: str
    group: str
    area: str
    label: str
    title: str
    rows: list[tuple[str, str]]
    said: list[tuple[str, str]]
    color: str = ACCENT
    style: str = "solid"


STATUS = [
    Item("picture", "fixed", "data", "The first models read the destination off the picture",
         "Fixed in the data: the first models read the destination off the picture",
         [("The problem", "The first 100 demonstrations were recorded one destination per sitting, so the picture "
                          "said the destination and the words naming it were not needed. The probe of 21 October: a "
                          "command naming another destination was followed 19% of the time, the cameras of another "
                          "demonstration 81%."),
          ("The fix", "The fix was in the data, not the training: 150 new demonstrations record one layout three times, "
                      "to three destinations. On the arm Mango Pudding's destination then followed the command."),
          ("Record", "Training record, why the first models read the destination off the picture")],
         [(TRAINING, "The fix was in the data, not the training"),
          (TRAINING, "On the arm Mango Pudding's destination then followed the command"),
          (TRAINING, "a prompt naming another destination followed 19% of the time, swapping all five camera images "
                     "steering it 81%")]),
    Item("freeze", "fixed", "data", "Spicy Chicken froze at home",
         "Fixed in the data: Spicy Chicken froze at the home pose",
         [("The problem", "At 12,000 steps it left home in only 2 of 11 rollouts. The operator, at the leader arm, is in "
                          "the wrist camera's view at the start of every demonstration, and the policy learned that as "
                          "its cue to move."),
          ("The fix", "Operator-free starts: those start frames replaced by views of the arm with nobody near it. "
                      "Pretzel One then left home at once, and Mango Rice leaves home at all 12 checkpoints."),
          ("Record", "Models record, Spicy Chicken, Pretzel One and Mango Rice")],
         [(MODELS, "At 12,000 steps it left home in only 2 of 11 rollouts on 19 October"),
          (MODELS, "the policy learned that as its cue to move"),
          (MODELS, "It left home at once and grasped the right vial, but let go too early"),
          (MODELS, "it leaves home at all 12 checkpoints")]),
    Item("trim", "fixed", "data", "Pretzel One let go too early",
         "Fixed in the data: Pretzel One let go over the rack too early",
         [("The problem", "The first trim cut each demonstration at the first slight loosening of the gripper over the "
                          "hole, so it learned to loosen over the rack and stop."),
          ("The fix", "The corrected trim cuts at the widest opening after the grasp, the real let-go; Pretzel Two and "
                      "every later π0.5 run used it."),
          ("Record", "Training record, data preparation that training depends on")],
         [(TRAINING, "the first trim taught Pretzel One to loosen over the rack and stop"),
          (TRAINING, "the corrected trim cuts at the widest opening after the grasp, the real let-go")]),
    Item("scale", "fixed", "training", "The merged data widened the gripper's scale",
         "Fixed in training: merging the datasets widened the gripper's scale",
         [("The problem", "Mango Lassi failed at the grasp in 14 of the 35 moves the operator noted: the merge widened "
                          "the gripper's range from 37.4° to 50.8°, so every closing command came out about 36% too "
                          "open."),
          ("The fix", "The quantiles pinned for all six joints before retraining. Mango Sorbet, with both joints set "
                      "back, picked the vial up in 9 of 10; Mango Chutney, with the gripper only, in 0 of 4. After the "
                      "retrain, “the 4 Nov scale problem is gone”."),
          ("Record", "Training record, normalisation and the quantile pinning")],
         [(MODELS, "on 4 November it failed at the grasp in 14 of the 35 moves the operator noted"),
          (TRAINING, "| Mango Sorbet (`004000_q37`) | 37.4 (right) | 43.2 (right) | 90% (9 of 10, varied tasks) |"),
          (TRAINING, "| Mango Chutney (`004000_q37g`) | 37.4 (right) | 31.5 (wrong) | 0% (0 of 4, Mango Sorbet's hard "
                     "cases) |"),
          (TRAINING, 'so "the 4 Nov scale problem is gone"'),
          (MODELS, "so every closing command came out about 36% too open")]),
    Item("base", "answered", "training", "From the public base or from Mango Rice?",
         "Answered: training from the public base did better than continuing Mango Rice",
         [("The comparison", "Plain Bagel, trained from lerobot/pi05_base, and Mango Pudding, continued from Mango Rice, "
                             "on the same 220 demonstrations and the same 31 moves of 8–9 November."),
          ("The answer", "With both failed first tries counted, each has 33 rollouts on them: Plain Bagel 21 in the "
                         "asked slot, Mango Pudding 11."),
          ("Record", "Results record, what the home page compares")],
         [(RESULTS, "each run has 33 rollouts on them: Plain Bagel 21 in the asked slot, 9 picked up but not in it, 3 "
                    "never picked it up; Mango Pudding 11, 13 and 9")], color=FAM["pi05"]),
    Item("cams", "answered", "arm", "Do five cameras help Isaac?",
         "Answered: five cameras did not help on these moves",
         [("The comparison", "Isaac Apple, which sees all five cameras, against Isaac 0.5 Expert, which sees two, on the "
                             "same 42 moves."),
          ("The answer", "17 of 42 in the asked slot against 20. Three moves differ, all the two-camera model's way; "
                         "three is too few to call five cameras worse."),
          ("Record", "Lab note of 4 December, what it shows")],
         [(ISAAC_NOTE, "Five cameras did not help on these moves"),
          (ISAAC_NOTE, "Three is too few to call five cameras worse")], color=FAM["isaac"]),
    Item("path", "answered", "rig", "Does the five-camera rollout work on the arm?",
         "Answered: the five-camera rollout path works on the arm",
         [("The question", "Until 4 December the Isaac rollout sent the model two cameras."),
          ("The answer", "All 43 rollouts of 7 December ran with the five cameras, without an error in the session "
                         "logs, at about 18.5 actions a second on a free GPU."),
          ("Record", "Lab note of 4 December, what it shows")],
         [(ISAAC_NOTE, "The five-camera rollout path works on the arm"),
          (ISAAC_NOTE, "All 43 rollouts ran with the five cameras, without an error in the session logs")],
         color=FAM["isaac"]),
    Item("held", "open", "arm", "Unseen destinations, above all slots 4 and 5",
         "Not solved: the slots no demonstration ended in",
         [("What is not solved", "The models do much worse on the slots no demonstration used as a destination than on "
                                 "the others."),
          ("Latest", "Neither Isaac model put the vial in slot 4 or 5 once in 20 moves; for both, slots 4 and 5 are "
                     "the open problem. Plain Bagel had 24% in the asked slot over the held-out slots."),
          ("Record", "Results record, what is not solved; Lab note of 4 December, next")],
         [(RESULTS, "**Unseen destinations.** The models do much worse on the slots no demonstration used as a "
                    "destination than on the others."),
          (ISAAC_NOTE, "For both models, slots 4 and 5 are the open problem."),
          (RESULTS, "24% over the held-out slots")], style="hollow"),
    Item("drop", "open", "arm", "Plain Bagel's last centimetre: the drop",
         "Not solved: what was left for Plain Bagel was mostly the drop",
         [("What is not solved", "6 missed drops at the right slot, opening within 3–5° per joint of the successful "
                                 "releases, as the Lab note of 9 November names it."),
          ("Record", "Results record, what is not solved")],
         [(RESULTS, "mostly the drop (6 missed drops at the right slot, opening within 3–5° per joint of the successful "
                    "releases)")], style="hollow"),
    Item("pass", "open", "scoring", "The pass mark",
         "Not solved: no run has passed",
         [("What is not solved", "No run has reached 70% with at least 10 rollouts at every slot."),
          ("Record", "Results record, what is not solved")],
         [(RESULTS, "**The pass mark.** No run has reached 70% with at least 10 rollouts at every slot.")], style="hollow"),
    Item("small", "open", "scoring", "Small numbers",
         "Not solved: most runs have a handful of rollouts",
         [("What is not solved", "Many runs have a handful of rollouts, so one rollout moves a run a long way."),
          ("Record", "Results record, what is not solved")],
         [(RESULTS, "**Small numbers.** Many runs have a handful of rollouts, so one rollout moves a run a long way.")],
         style="hollow"),
    Item("planned", "open", "scoring", "Not a planned evaluation",
         "Not solved: these are test runs made during development",
         [("What is not solved", "The arm tests were made during development, uneven in the moves tried, with no fixed "
                                 "number of rollouts per move."),
          ("Record", "Results record, what is not solved; Evaluation record, what the numbers cannot say")],
         [(RESULTS, "**Not a planned evaluation.** These are test runs made during development"),
          (EVALUATION, "uneven in the moves tried, with no fixed number of rollouts per move")], style="hollow"),
    Item("camera", "open", "rig", "The bumped across-the-table camera",
         "Not proven: what the bumped camera costs",
         [("What happened", "The across-the-table camera was bumped on 4 November, between 18:31 and 18:33, about 12 px "
                            "down and 6 px left; every arm test since ran with it there, and it is not exactly back."),
          ("What is not solved", "Its effect is not proven."),
          ("Record", "Results record, what is not solved; Task and rig record, camera position changes")],
         [(RESULTS, "the bumped left_top camera, whose effect is not proven"),
          (RIG, "about 12 px down and 6 px left at 640×480"),
          (RIG, '"it wasnt 100 percent back in its place')], style="hollow"),
]
STATUS_GROUPS = [("fixed", "Fixed"), ("answered", "Answered"), ("open", "Not solved")]


@figure(2, STANDS, "status", [TRAINING, MODELS, RESULTS, ISAAC_NOTE, EVALUATION, RIG])
def status(data: core.Data) -> Drawn:
    chips = []
    for it in STATUS:
        said(data, it.said)
        assert it.area in dict(AREAS) and it.group in dict(STATUS_GROUPS)
        chips.append(Chip(it.key, it.label, it.group, it.title, it.rows, color=it.color, style=it.style, tag=it.area,
                          kicker=dict(STATUS_GROUPS)[it.group] + " · " + dict(AREAS)[it.area]))
    legend = Legend([(badge_swatch(ACCENT), "fixed or answered", "fixed, answered"),
                     (badge_swatch(ACCENT, "hollow"), "not solved or not proven", "not solved"),
                     (badge_swatch(FAM["pi05"]), "π0.5"), (badge_swatch(FAM["isaac"]), "Isaac 0.5")])
    b = Board("fig-status", "What is fixed, what is answered and what is not solved",
              "Three columns. Fixed: " + "; ".join(i.label for i in STATUS if i.group == "fixed") + ". Answered: " +
              "; ".join(i.label for i in STATUS if i.group == "answered") + ". Not solved: " +
              "; ".join(i.label for i in STATUS if i.group == "open") + ".",
              STATUS_GROUPS, chips, "held", pick_key="item", pick_label="Item", filter_key="area", filter_label="Area",
              filters=AREAS, legend=legend, side_w=420, columns_side=2)
    caption = ("The problems the records call fixed, the questions they answer and what they say is not solved, each "
               "with its own words. <i>Area</i> veils the cards of other areas; click a card, or pick its number, to read "
               "the problem, the fix or the answer and the record that keeps it: " + caption_links([
                   ("results-record.html#what-is-not-solved", "results record, what is not solved"),
                   ("training-record.html#why-the-first-models-read-the-destination-off-the-picture", "training record"),
                   ("isaac-5cam-arm-test.html#what-it-shows", "Lab note of 4 December")]) + ".")
    return Drawn(board_body(b), caption, "What is fixed, what is answered and what is not solved")


# ── 3. How far each family got ─────────────────────────────────────────────────────────────
TRAINED_SLOTS = [f"{r}{n}" for r in "LR" for n in (1, 3, 6)]
STEPS = [  # key, label, short label, the slots asked for (None: every rollout)
    ("grasp", "picked up the right vial", "picked up", None),
    ("trained", "in the asked slot: 1, 3 or 6", "slot 1, 3, 6", TRAINED_SLOTS),
    ("bin", "in the bin, when asked", "the bin", ["bin"]),
    ("two", "in the asked slot: 2", "slot 2", ["L2", "R2"]),
    ("far", "in the asked slot: 4 or 5", "slot 4, 5", ["L4", "L5", "R4", "R5"]),
    ("pass", "a run that passed", "passed", "pass"),
]


def ladder(data: core.Data) -> dict:
    rows = data.json("results.json")["rows"]
    out = {}
    for fam in ("flux", "pi05", "isaac"):
        fr = [x for x in rows if x["family"] == fam]
        cells = {}
        for key, _l, _s, slots in STEPS:
            if slots is None:
                n, k = sum(x["rollouts"] for x in fr), sum(x["grasped_right"] for x in fr)
                who = sorted({x["name"] for x in fr if x["grasped_right"]})
            elif slots == "pass":
                n, k = len(fr), sum(1 for x in fr if score_of(x)["verdict"] == "passed")
                who = []
            else:
                n = sum(x["by_destination"].get(s, {}).get("rollouts", 0) for x in fr for s in slots)
                k = sum(x["by_destination"].get(s, {}).get("released", 0) for x in fr for s in slots)
                who = sorted({x["name"] for x in fr for s in slots if x["by_destination"].get(s, {}).get("released", 0)})
            cells[key] = (k, n, who)
        out[fam] = {"rollouts": sum(x["rollouts"] for x in fr), "runs": len(fr), "cells": cells,
                    "models": sorted({x["name"] for x in fr})}
    return out


FAR_SIDE = 540   # the card's width beside the table, on the wide drawing


@figure(3, STANDS, "how-far", ["results.json", RESULTS])
def how_far(data: core.Data) -> Drawn:
    lad = ladder(data)
    says(data, RESULTS, "Six runs have a rollout asked for a held-out destination, Isaac Apple's included.")
    assert lad["isaac"]["cells"]["far"][0] == 0 and lad["isaac"]["cells"]["two"][0] > 0
    assert lad["pi05"]["cells"]["far"][0] > 0
    fid = "fig-how-far"
    title = "How far each model family got on the arm"
    default = "isaac"
    fams = ["flux", "pi05", "isaac"]

    def cell_text(k, n, key):
        if key == "pass":
            return f"{k} of {n} runs"
        return "not tried" if n == 0 else f"{k} of {n}"

    def mark(cx, cy, r, k, n, color):
        if n == 0:
            return badge(cx, cy, r, "", color, 10, dashed=True)
        if k == 0:
            return badge(cx, cy, r, "", color, 10, hollow=True)
        return badge(cx, cy, r, "", color, 10)

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        side = FAR_SIDE if wide else 0     # the card's width beside the table
        right = size.w - pad - (side + s * 1.4 if wide else 0)
        leg, y = Legend([(badge_swatch(INK), "reached at least once", "reached"),
                         (badge_swatch(INK, "hollow"), "tried, never reached", "never reached"),
                         (badge_swatch(INK, "dashed"), "not tried")]).draw(ov_parts.left_size(size, right - pad) if wide
                                                                           else size, pad)
        body.append(leg)
        y += s * 0.8
        r = s * 0.62
        if wide:
            # Beside the card the table stands as on a phone: a column per family, a row per step.
            name_w = 180
            col_w = (right - pad - name_w) / 3
            table_top = y
            for i, fam in enumerate(fams):
                x = pad + name_w + col_w * i
                body.append(f'<circle cx="{x + s * 0.5:.1f}" cy="{y + s * 0.85:.1f}" r="{s * 0.4:.1f}" fill="{FAM[fam]}"/>')
                body.append(t(x + s * 1.2, y + s * 1.2, FAM_NAME[fam].replace(" Action", ""), s, INK, weight=650))
                body.append(t(x + s * 1.2, y + s * 2.45, f"{lad[fam]['runs']} runs", s, SUB))
                body.append(t(x + s * 1.2, y + s * 3.7, f"n = {lad[fam]['rollouts']}", s, SUB, mono=True))
            y += s * 4.25
            for key, label, _sh, _sl in STEPS:
                lines = wrap(label, name_w, s)
                h = s * (0.9 + 1.2 * len(lines))
                for j, ln in enumerate(lines):
                    body.append(t(pad, y + s * 1.15 + j * s * 1.2, ln, s, SUB))
                cy = y + s * 0.8 + (len(lines) - 1) * s * 0.6
                for i, fam in enumerate(fams):
                    k, n, _who = lad[fam]["cells"][key]
                    x = pad + name_w + col_w * i
                    body.append(mark(x + s * 0.5 + r * 0.2, cy, r, k, n, FAM[fam]))
                    body.append(t(x + s * 1.2, cy + s * 0.35, cell_text(k, n, key).replace(" runs", ""), s, INK, mono=True))
                y += h
                body.append(line(pad, y, right, y, LINE, 1, ' stroke-opacity="0.5"'))
            for i, fam in enumerate(fams):
                x = pad + name_w + col_w * i
                hit = rect(x + 2, table_top, col_w - 4, y - table_top, "transparent")
                body.append(core.clickable(f"<title>{esc(FAM_NAME[fam])}</title>{hit}", {"family": fam},
                                           f"Show what {FAM_NAME[fam]} reached"))
                body.append(core.layer("family", fam, ring(x + 4, table_top - 2, col_w - 8, y - table_top + 4, 8),
                                       fam == default))
        else:
            col_w = (size.w - 2 * pad) / 3
            table_top = y
            for i, fam in enumerate(fams):
                cx = pad + col_w * (i + 0.5)
                body.append(t(cx, y + s * 1.2, FAM_NAME[fam].replace(" Action", ""), s, INK, "middle", 650))
            y += s * 2.0
            for key, _l, shortl, _sl in STEPS:
                body.append(t(pad, y + s, shortl, s, SUB))
                y += s * 1.6
                for i, fam in enumerate(fams):
                    k, n, _who = lad[fam]["cells"][key]
                    cx = pad + col_w * (i + 0.5)
                    body.append(mark(cx, y + s * 0.7, r * 0.9, k, n, FAM[fam]))
                    body.append(t(cx, y + s * 2.75, cell_text(k, n, key).replace(" runs", ""), s * 0.92, INK, "middle",
                                  mono=True))
                y += s * 3.4
            # The phone picks by a band under each family's name.
            for i, fam in enumerate(fams):
                x = pad + col_w * i
                top = table_top
                hit = rect(x + 2, top, col_w - 4, y - top, "transparent")
                body.append(core.clickable(f"<title>{esc(FAM_NAME[fam])}</title>{hit}", {"family": fam},
                                           f"Show what {FAM_NAME[fam]} reached"))
                body.append(core.layer("family", fam, ring(x + 4, top + 2, col_w - 8, y - top - 4, 8), fam == default))
        if not wide:
            body.append(line(pad, y + s * 0.2, size.w - pad, y + s * 0.2, LINE, 1))
            y += s * 1.0
        card_top = pad if wide else y
        bottom = y
        for fam in fams:
            f = lad[fam]
            rows_ = [("Runs", f"{f['runs']} runs of {', '.join(f['models'])}; n = {f['rollouts']} scored rollouts")]
            for key, label, short_label, _sl in STEPS:
                k, n, who = f["cells"][key]
                if wide:   # the card beside the table names each step as the phone's table does, to keep it short
                    label = short_label
                if key == "pass":
                    rows_.append(("Passed", f"{k} of {f['runs']} runs"))
                elif n == 0:
                    rows_.append((label[0].upper() + label[1:], "not tried: no rollout asked for it"))
                else:
                    of = "rollouts" if key == "grasp" else "rollouts asked for it"
                    rows_.append((label[0].upper() + label[1:],
                                  f"{k} of the {n} {of}" + (f": {', '.join(who)}" if who else "")))
            m, yb = card(right + s * 1.4 if wide else pad, card_top, side if wide else size.w - 2 * pad,
                         f"{FAM_NAME[fam]}: what its runs reached on the arm", rows_, size, accent=FAM[fam], run_in=wide)
            body.append(core.layer("family", fam, m, fam == default))
            bottom = max(bottom, yb)
        desc = " ".join(f"{FAM_NAME[fam]}, {lad[fam]['rollouts']} rollouts: " + "; ".join(
            f"{label} {cell_text(*lad[fam]['cells'][key][:2], key)}" for key, label, _s, _l in STEPS) + "." for fam in fams)
        return core.svg(sid, size, bottom + pad * 0.8, title, desc, body)

    panel = Panel("all", title, draw(WIDE), draw(PHONE))
    rows = [Row("family", "Family", [Option(f, FAM_NAME[f], color=FAM[f]) for f in fams])]
    body = core.explorer_body(fid, rows, [panel], {"family": default}, "all")
    caption = ("Each model family's runs together, from <code>src/data/results.json</code>: how many rollouts picked up "
               "the right vial, and how many of those asked for each kind of destination ended in the asked slot "
               "(<code>by_destination</code>); n is every scored rollout of the family. A filled disc means at least "
               "once. Pick a family to read its counts and which models reached each step. For the 19 runs scored from "
               "the arm, every FLUX run and the π0.5 runs of October and 4 November, “in the asked slot” means the arm let "
               "go at the asked slot, unless a person's eye check saw otherwise (<a href=\"evaluation-record.html#eye-checks\">"
               "evaluation record</a>). The same rollouts by run and slot are <a href=\"results.html#fig-run-slots\">"
               "Figure 6 of Results</a>.")
    return Drawn(body, caption, title)


# ── 4. Work owed and what comes next ───────────────────────────────────────────────────────
@dataclass
class Owed:
    key: str
    lane: str
    when: str
    title: str
    rows: list[tuple[str, str]]
    said: list[tuple[str, str]]
    color: str = ACCENT


OWED = [
    Owed("review", "owed", "2026-11-28", "A person reviews the records: three are left",
         [("Since", "28 November, when the project owner decided that Sari Abdan reviews the records the agents wrote."),
          ("Where it stands", "Eight of the nine first records were reviewed on 5 and 6 December. Left: the code "
                              "migration, the architecture and the related work."),
          ("Owner", "Review by a person, what to review")],
         [(REVIEW, "The project owner decided the same day that Sari Abdan reviews them."),
          (REVIEW, "Sari Abdan reviewed eight of the nine on 2026-12-05 and 2026-12-06"),
          (REVIEW, "| [Architecture](../topics/architecture/architecture.md) |"),
          (REVIEW, "| [Related work](../topics/related-work/related-work.md) |")]),
    Owed("migration", "owed", "2026-11-28", "The code's move, step 5: repoint the site's scripts, retire the old repository",
         [("Since", "28 November, when the project owner decided that the project's code moves into this repository."),
          ("Where it stands", "The code is in lab/ since 6 December; the site's scripts still read the data, and some "
                              "code, from ~/lerobot."),
          ("Owner", "Code migration, step 5")],
         [(OPEN, "Move the project's code here, step 5: repoint the site's scripts and links, then retire the old "
                 "repository"),
          (ARCH, "The site's scripts still read the data, and some code, from `~/lerobot`")]),
    Owed("script", "owed", "2026-12-06", "scripts/update_site.py stops for the wrong reason on a new model's notes",
         [("Found", "6 December. Since 7 December no sheet hits it, but the next notes for a model the site lacks will."),
          ("Owner", "Website record, known defects")],
         [(OPEN, "`scripts/update_site.py` stops for the wrong reason on notes whose model the site lacks; since "
                 "2026-12-07 no sheet hits it (found 2026-12-06)")]),
    Owed("paraphrase", "owed", "2026-12-04", "Paraphrase the commands of the next demonstrations",
         [("Decided", "4 December: a different wording for each demonstration, instead of one sentence per move, in "
                      "Sari Abdan's words “for later i want the episodes to be paraphrased!!!”."),
          ("Consequence", "A validation split would have to be made per move."),
          ("Owner", "Demonstrations record, how the commands are worded")],
         [(OPEN, "Paraphrase the commands of the next demonstrations, a different wording for each (decided 2026-12-04)"),
          (DEMOS, "for later i want the episodes to be paraphrased!!!"),
          (DEMOS, "so a validation split would have to be made per move instead")]),
    Owed("cards", "owed", "2026-12-07", "The Hugging Face cards of the Isaac recordings name no model",
         [("Found", "7 December: lab/publishing/upload_session.py, which writes the cards, does not recognise the path "
                    "of an Isaac checkpoint."),
          ("Owner", "Lab note of 4 December, next")],
         [(OPEN, "The Hugging Face cards of Isaac rollout recordings name no model (found 2026-12-07)"),
          (ISAAC_NOTE, "does not recognise the path of an Isaac checkpoint")]),
    Owed("stepback", "owed", "2026-12-07", "A step back across the experiments",
         [("Asked", "7 December: five experiments are finished and none has been reviewed across the others."),
          ("Owner", "Lab notes, step back across experiments")],
         [(OPEN, "A step back across experiments is due: five are finished and none has been reviewed. Asked 2026-12-07")]),
    Owed("aim", "next", "2026-11-25", "The aim is the held-out slots: beat Plain Bagel's 24% there",
         [("Decided", "25 November, by Sari Abdan: a new model is worth a full test when it beats Plain Bagel on the "
                      "held-out slots, in their words “better than the 24 percent”."),
          ("Known weakness", "One model's share over a few dozen rollouts is the bar."),
          ("Owner", "Results record, what was decided about the held-out slots")],
         [(RESULTS, "**The aim is the held-out slots** (2026-11-25)"), (RESULTS, "better than the 24 percent"),
          (RESULTS, "Known weakness: one model's share over a few dozen rollouts is the bar.")]),
    Owed("isaac", "next", "2026-12-07", "Further Isaac work starts from the two-camera model",
         [("Decided", "7 December: Sari Abdan approved this reading of the five-camera test."),
          ("What is open", "For both Isaac models, slots 4 and 5 are the open problem."),
          ("Known weakness", "42 moves, of which three differ."),
          ("Owner", "Lab note of 4 December, next")],
         [(ISAAC_NOTE, "Further Isaac work starts from the two-camera model."),
          (ISAAC_NOTE, "For both models, slots 4 and 5 are the open problem."),
          (ISAAC_NOTE, "Its weakness: 42 moves, of which three differ.")], color=FAM["isaac"]),
]


@figure(4, STANDS, "owed", [OPEN, REVIEW, ARCH, DEMOS, ISAAC_NOTE, RESULTS])
def owed(data: core.Data) -> Drawn:
    dots = []
    for o in OWED:
        said(data, o.said)
        dots.append(Dot(o.key, o.lane, day(o.when), o.title, o.rows, color=o.color,
                        kicker=("Work owed" if o.lane == "owed" else "What comes next") + f" · since {short(day(o.when))}"))
    st = Strip("fig-owed", "Work owed and what comes next, by the day each began",
               "Two lanes on a day axis from 22 November to 14 December 2026. Work owed: " +
               "; ".join(f"{o.title} (since {short(day(o.when))})" for o in OWED if o.lane == "owed") +
               ". What comes next: " + "; ".join(f"{o.title} ({short(day(o.when))})" for o in OWED if o.lane == "next") + ".",
               [("owed", "Work owed"), ("next", "What comes next")], dots, day("2026-11-22"), day("2026-12-14"),
               [day(x) for x in ("2026-11-23", "2026-11-30", "2026-12-07", "2026-12-14")],
               [day(x) for x in ("2026-11-23", "2026-12-07")], "isaac", pick_key="work", pick_label="Item",
               lane_w=230, side_w=500)
    caption = ("Every line of <a href=\"docs.open.open.md.html\">open work</a> and the two choices about what comes next "
               "that the records keep, each at the day it was found, decided or asked for. Click a dot, or pick its "
               "number, to read where it stands and the record that owns it.")
    return Drawn(strip_body(st), caption, "Work owed and what comes next")


# ── 5. What no person has checked yet ──────────────────────────────────────────────────────
@dataclass
class Rec:
    key: str
    name: str
    href: str
    reviewed: str | None          # the day Sari Abdan reviewed it, or None
    review_said: tuple[str, str] | None
    unchecked: str                # one thing the record says is not verified
    unchecked_said: tuple[str, str]
    path: str


RECORDS = [
    Rec("rig", "Task and rig", "task-and-rig-record.html#not-verified", "2026-12-05",
        (WORKLOG, "## 2026-12-05: Task and rig, and Demonstrations, reviewed by Sari Abdan"),
        "How many rollout recordings of 7 October there are is not settled; the record keeps three.",
        (RIG, "How many rollout recordings of 2026-10-07 there are is not settled."), RIG),
    Rec("demos", "Demonstrations", "demonstrations-record.html#not-verified", "2026-12-05",
        (WORKLOG, "## 2026-12-05: Task and rig, and Demonstrations, reviewed by Sari Abdan"),
        "The demonstration counts per batch for each move are not in this repository.",
        (DEMOS, "The demonstration counts per batch for each move are not in this repository."), DEMOS),
    Rec("models", "Models", "models-record.html#not-verified", "2026-12-06",
        (WORKLOG, "## 2026-12-06: Models reviewed by Sari Abdan"),
        "Flux five's starting weights are not stated: no training log or config of it survives.",
        (MODELS, "Flux five's starting weights are not stated: no training log or config of it survives."), MODELS),
    Rec("training", "Training", "training-record.html#not-verified", "2026-12-06",
        (WORKLOG, "## 2026-12-06: Training reviewed by Sari Abdan"),
        "Whether the probes proposed in the 4 Nov Lab note for Mango Lassi were run is not stated.",
        (TRAINING, "Whether the probes proposed in the 4 Nov Lab note for Mango Lassi were run is not stated"), TRAINING),
    Rec("evaluation", "Evaluation", "evaluation-record.html#not-verified", "2026-12-06",
        (WORKLOG, "## 2026-12-06: Evaluation reviewed by Sari Abdan"),
        "π0.5's rate in RTC mode was never logged.",
        (EVALUATION, "π0.5's rate in RTC mode was never logged."), EVALUATION),
    Rec("results", "Results", "results-record.html#not-verified", "2026-12-06",
        (WORKLOG, "## 2026-12-06: Results reviewed by Sari Abdan"),
        "The counts in “Where sources disagree” were checked against the logs on the workstation on 4 December. No "
        "other count was.",
        (RESULTS, "No other count was."), RESULTS),
    Rec("labnotes", "Lab notes", "lab-notes.html#what-these-records-lack", "2026-12-06",
        (WORKLOG, "## 2026-12-06: Lab notes and Website reviewed by Sari Abdan"),
        "The files that exist only on the workstation are not in this repository: session logs, scoring, operator "
        "notes, job logs and code.",
        (LABNOTES, "The files that exist only on the workstation are not in this repository: session logs, scoring, "
                   "operator notes, job logs and code"), LABNOTES),
    Rec("website", "Website", "website.html#checked-on-the-workstation", "2026-12-06",
        (WORKLOG, "## 2026-12-06: Lab notes and Website reviewed by Sari Abdan"),
        "The checks of the pages used one browser engine, Chromium, on Linux.",
        (WEBSITE, "These checks used one browser engine, Chromium, on Linux."), WEBSITE),
    Rec("migration", "Code migration", "docs.topics.code-migration.code-migration.md.html#what-is-known", None, None,
        "Which files under src/ and tests/ of the old repository the project changed is not known.",
        (MIGRATION, "Which files under `src/` and `tests/` the project changed is not known."), MIGRATION),
    Rec("architecture", "Architecture", "architecture-record.html#not-verified", None, None,
        "Whether the code works today: nothing was run for the record, which was written from the code.",
        (ARCH, "**Whether the code works today.** Nothing was run for this record."), ARCH),
    Rec("related", "Related work", "related-work-record.html#not-verified", None, None,
        "The numbers quoted from the papers are as their authors report them; none was reproduced.",
        (RELATED, "The numbers quoted from the papers are as their authors report them; none was reproduced"), RELATED),
]


@figure(5, STANDS, "records", [WORKLOG, REVIEW, RIG, DEMOS, MODELS, TRAINING, EVALUATION, RESULTS, LABNOTES, WEBSITE,
                               MIGRATION, ARCH, RELATED])
def records(data: core.Data) -> Drawn:
    says(data, REVIEW, "| [Moving the code here](../topics/code-migration/code-migration.md) |")
    chips = []
    for rc in RECORDS:
        if rc.review_said:
            says(data, *rc.review_said)
        says(data, *rc.unchecked_said)
        when = f"Reviewed by Sari Abdan on {short(day(rc.reviewed))}" if rc.reviewed else "Not reviewed by a person yet"
        chips.append(Chip(rc.key, rc.name, "done" if rc.reviewed else "left", f"{rc.name} record",
                          [("Review", when), ("Not verified", rc.unchecked)], style="solid" if rc.reviewed else "hollow",
                          kicker="Record"))
    b = Board("fig-records", "Which records a person has reviewed, and one thing each says is not verified",
              "Reviewed by Sari Abdan: " + ", ".join(r.name for r in RECORDS if r.reviewed) + ". Not reviewed yet: " +
              ", ".join(r.name for r in RECORDS if not r.reviewed) + ".",
              [("done", "Reviewed by Sari Abdan, 5 and 6 December"), ("left", "Not reviewed by a person yet")],
              chips, "architecture", pick_key="record", pick_label="Record", columns_wide=2, side_w=420,
              columns_side=1)
    caption = ("The records behind the pages, by whether Sari Abdan has reviewed them (<a href=\"docs.open.human-review.md"
               ".html\">review by a person</a>, and the worklog's review entries). Pick a record to read one thing its "
               "own section says is not verified; each record's “Not verified” section has the rest.")
    return Drawn(board_body(b), caption, "Which records a person has reviewed")


# ══ What was tried, and what came of it ════════════════════════════════════════════════════
OUTCOMES = [("worked", "Worked", "solid"), ("partly", "Partly", "hatched"), ("not", "Did not", "hollow")]
OUT_STYLE = {k: st for k, _l, st in OUTCOMES}
OUT_LABEL = {k: lab for k, lab, _s in OUTCOMES}


@dataclass
class Attempt:
    key: str
    family: str | None            # the model family, or None for the demonstrations
    when: str                     # the day it started, as its record dates it
    span: str                     # its days, in words
    idea: str                     # the attempt, short
    result: str                   # what came of it, short
    outcome: str                  # worked, partly, not: the record's verdict, quoted in `rows`
    changed: list[str]            # what it changed, for the grid of Figure 2
    rows: list[tuple[str, str]]
    said: list[tuple[str, str]]
    detail: tuple[str, str]       # (address, name) of the figure with the detail


ATTEMPTS = [
    Attempt("flux", "flux", "2026-09-24", "late September to 19 October", "FLUX 3 Action, LoRA, two cameras",
            "reads the source slot, not the destination", "partly", ["family", "cameras"],
            [("Tried", "Three LoRA fine-tunes of FLUX 3 Action, each with a scene camera and the wrist camera: Flux five, "
                       "Sweet Corn and Crispy Falafel."),
             ("What came of it", "At 30,000 steps the gripper closed on a vial 4 times, each time the asked one; it "
                                 "lifted 3 and put 1 in the asked slot. Source slots are read, destination slots are not."),
             ("What it showed", "A rack of six slots covers about two of the 8 by 8 cells FLUX divides its picture "
                                "into. FLUX has no real-time chunking: it freezes about 1.3 s every 32 actions."),
             ("Record", "Models record, Crispy Falafel")],
            [(MODELS, "the gripper closed on a vial 4 times, each time the asked one; it lifted 3 and put 1 in the asked "
                      "slot"),
             (MODELS, "source slots are read, destination slots are not; a rack of six slots covers about two of the 8 by "
                      "8 cells"),
             (MODELS, "it replans every 32 actions with a freeze of about 1.3 s")],
            ("models.html#fig-flux", "Figure 11 of Models")),
    Attempt("allcams", "pi05", "2026-10-15", "15 to 19 October", "π0.5, full fine-tune on the 100 as recorded",
            "froze at the home pose", "not", ["family", "what"],
            [("Tried", "Spicy Chicken: every weight of π0.5 trained from the public base on the 100 demonstrations as "
                       "recorded, idle start and end included."),
             ("What came of it", "At 12,000 steps it left home in only 2 of 11 rollouts on 19 October."),
             ("What it showed", "About half of the frames at the home pose are the idle start of a demonstration and half "
                                "the idle end, from the identical pose; the operator in the wrist camera's view at the "
                                "start was its cue to move."),
             ("Record", "Models record, Spicy Chicken")],
            [(MODELS, "At 12,000 steps it left home in only 2 of 11 rollouts on 19 October"),
             (MODELS, "about half of all frames at the home pose are the idle start of a demonstration and half the idle "
                      "end, from the identical pose"),
             (MODELS, "the policy learned that as its cue to move")],
            ("models.html#fig-october", "Figure 5 of Models")),
    Attempt("starts", None, "2026-10-19", "19 October", "Operator-free starts, idle frames cut",
            "left home at once; the first trim let go too early", "partly", ["demos"],
            [("Tried", "Pretzel One and Pretzel Two, short fine-tunes of Spicy Chicken: the start frames that show the "
                       "operator replaced by views of the arm with nobody near it, and the idle start and end cut."),
             ("What came of it", "Pretzel One left home at once and grasped the right vial, but let go too early. Pretzel "
                                 "Two, with the trim corrected, left home on all four frozen test frames; on the table, "
                                 "destinations landed at slot 3 whatever the digit."),
             ("What it showed", "The trim must cut at the real let-go, the widest opening after the grasp."),
             ("Record", "Models record, Pretzel One and Pretzel Two; Training record, data preparation")],
            [(MODELS, "It left home at once and grasped the right vial, but let go too early"),
             (MODELS, "it left home on all four frozen test frames"),
             (MODELS, "Over the day, destinations landed at slot 3 whatever the digit."),
             (TRAINING, "the corrected trim cuts at the widest opening after the grasp, the real let-go")],
            ("training.html#fig-data-steps", "Figure 13 of Training")),
    Attempt("sentence", None, "2026-10-19", "19 to 21 October", "One sentence per move, not 100 wordings",
            "leaves home and reads the source, never the destination", "partly", ["wording"],
            [("Tried", "Mango Rice: the same recipe from the same base, on a cleaned copy of the 100 with the 100 "
                       "wordings replaced by 32 canonical sentences, one per move."),
             ("What came of it", "It leaves home at all 12 checkpoints; its reach follows the source slot named in the "
                                 "command; it never follows the destination slot."),
             ("What it showed", "The destination came from the picture, not the words. The next demonstrations go "
                                "back to a different wording each, as decided on 4 December."),
             ("Record", "Models record, Mango Rice; Demonstrations record, how the commands are worded")],
            [(MODELS, "the 100 wordings are replaced by 32 canonical sentences, one per move"),
             (MODELS, "it leaves home at all 12 checkpoints; its reach follows the source slot named in the command; it "
                      "never follows the destination slot"),
             (DEMOS, "for later i want the episodes to be paraphrased!!!")],
            ("training.html#fig-gate", "Figure 3 of Training")),
    Attempt("rtc", "pi05", "2026-10-19", "19 and 21 October", "RTC instead of sync on the arm",
            "Mango Rice never lifted the vial in RTC", "not", ["mode"],
            [("Tried", "Real-time chunking: the model computes the next chunk while the arm still runs the last. Six "
                       "runs of October ran in RTC."),
             ("What came of it", "Mango Rice ran in RTC first, which never lifted the vial with this checkpoint, then in "
                                 "sync mode: 2 of 8 rollouts in the asked slot."),
             ("What it showed", "Every session with a session record since ran in sync mode. π0.5's rate in RTC was "
                                "never logged."),
             ("Record", "Models record, Mango Rice; Evaluation record, execution modes")],
            [(MODELS, "run in RTC first, which never lifted the vial with this checkpoint, then in sync mode at 12,000 and "
                      "10,000 steps: 2 of 8 rollouts in the asked slot"),
             (EVALUATION, "Of the 23 runs in `src/data/results.json`, 17 are sync and 6 are RTC."),
             (EVALUATION, "every session that has one ran in sync mode"),
             (EVALUATION, "π0.5's rate in RTC mode was never logged.")],
            ("evaluation.html#fig-modes", "Figure 9 of Evaluation")),
    Attempt("contrast", None, "2026-10-28", "28 October and 3 November", "One layout, three destinations: the 220",
            "the destination followed the command", "worked", ["demos"],
            [("Tried", "150 new demonstrations: each layout recorded three times, to three different destinations, so "
                       "only the command can tell them apart. With 70 of the 100 they make the 220."),
             ("What came of it", "On the arm Mango Pudding's destination then followed the command."),
             ("What it showed", "The fix was in the data, not the training."),
             ("Record", "Training record, why the first models read the destination off the picture")],
            [(TRAINING, "On the arm Mango Pudding's destination then followed the command"),
             (TRAINING, "The fix was in the data, not the training"),
             (DEMOS, "51 on 28 October and 99 on 3 November")],
            ("training.html#fig-sittings", "Figure 2 of Training")),
    Attempt("continue", "pi05", "2026-11-04", "4 November", "Continue Mango Rice on the 220",
            "lost the grasp: 14 of 35 moves", "not", ["start", "demos"],
            [("Tried", "Mango Lassi: Mango Rice's 12,000-step checkpoint trained on for 4,000 steps on the 220."),
             ("What came of it", "It failed at the grasp in 14 of the 35 moves the operator noted, and the destination "
                                 "was “visibly unbound” after 0.57 of a pass."),
             ("What it showed", "A fine-tune inherits the scale of the model it starts from: merging the datasets had "
                                "widened the gripper's range."),
             ("Record", "Models record, Mango Lassi; Training record, the mismatch that broke Mango Lassi")],
            [(MODELS, "on 4 November it failed at the grasp in 14 of the 35 moves the operator noted"),
             (MODELS, "the destination was \"visibly unbound\" after 0.57 of a pass"),
             (TRAINING, "A fine-tune inherits the scale of the model it starts from.")],
            ("training.html#fig-commands", "Figure 5 of Training")),
    Attempt("pin", "pi05", "2026-11-04", "4 November", "Set the joint ranges back",
            "9 of 10 picked up with both joints set back", "worked", ["scale"],
            [("Tried", "Mango Lassi's weights with the gripper's and the wrist's ranges written back (Mango Sorbet), and "
                       "with the gripper's alone (Mango Chutney); no training."),
             ("What came of it", "Mango Sorbet picked the vial up in 9 of 10; Mango Chutney in 0 of 4."),
             ("What it showed", "Both joints have to be set back; all six were pinned before the retrains."),
             ("Record", "Training record, the fix and the test")],
            [(TRAINING, "| Mango Sorbet (`004000_q37`) | 37.4 (right) | 43.2 (right) | 90% (9 of 10, varied tasks) |"),
             (TRAINING, "| Mango Chutney (`004000_q37g`) | 37.4 (right) | 31.5 (wrong) | 0% (0 of 4, Mango Sorbet's hard "
                        "cases) |"),
             (TRAINING, "pin all six joints in the dataset before retraining")],
            ("training.html#fig-grasp", "Figure 6 of Training")),
    Attempt("base", "pi05", "2026-11-06", "6 to 9 November", "From the public base, not from Mango Rice",
            "21 against 11 of 33 on the same moves", "worked", ["start"],
            [("Tried", "Two retrains on the 220 with pinned ranges: Plain Bagel from lerobot/pi05_base, Mango Pudding "
                       "from Mango Rice."),
             ("What came of it", "On the same 31 moves, with both failed first tries counted, 33 rollouts each: Plain "
                                 "Bagel 21 in the asked slot, Mango Pudding 11."),
             ("What it showed", "Plain Bagel “never had base12k's habit of reading the scene”."),
             ("Record", "Results record, what the home page compares; Training record")],
            [(RESULTS, "each run has 33 rollouts on them: Plain Bagel 21 in the asked slot, 9 picked up but not in it, 3 "
                       "never picked it up; Mango Pudding 11, 13 and 9"),
             (TRAINING, "it \"never had base12k's habit of reading the scene\"")],
            ("results.html#fig-paired", "Figure 4 of Results")),
    Attempt("expert", "isaac", "2026-11-24", "24 to 27 November", "Isaac 0.5, only its action expert trained",
            "20 of 42; slot 2 yes, slots 4 and 5 never", "partly", ["family", "what", "cameras"],
            [("Tried", "Isaac 0.5 Expert: Perceptron's Isaac 0.5 with only its action expert trained, 0.58 billion of "
                       "36 billion parameters, from two cameras."),
             ("What came of it", "In the asked slot in 20 of 42; to slots 1, 3 and 6: 11 of 12; to slot 2: 9 of 10; to "
                                 "slots 4 and 5: 0 of 20. Its score, 61%, is the highest of the 23 runs."),
             ("What it showed", "Training all 36 billion parameters needs far more memory than the project's GPUs have."),
             ("Record", "Models record, Isaac 0.5 Expert")],
            [(MODELS, "In the asked slot in 20 of 42; to slots 1, 3 and 6: 11 of 12; to slot 2: 9 of 10; to slots 4 and 5: "
                      "0 of 20"),
             (RESULTS, "Isaac 0.5 Expert · 21k · sync has the highest score of the 23 runs: 61%"),
             (MODELS, "training all 36 billion parameters needs far more memory than the project's GPUs have")],
            ("models.html#fig-isaac", "Figure 9 of Models")),
    Attempt("fivecam", "isaac", "2026-11-27", "27 November to 7 December", "Five cameras instead of two",
            "17 against 20 of 42", "not", ["cameras"],
            [("Tried", "Isaac Apple: Isaac 0.5 Expert's recipe on all five cameras, on the same 212 demonstrations, "
                       "tested on the same 42 moves."),
             ("What came of it", "In the asked slot in 17 of 42, against 20; to slots 4 and 5 in none of 20, as before. "
                                 "Each chunk takes 0.62 s against 0.46 to 0.48 s."),
             ("What it showed", "Five cameras did not help on these moves. Further Isaac work starts from the two-camera "
                                "model."),
             ("Record", "Lab note of 4 December, what it shows")],
            [(MODELS, "In the asked slot in 17 of 42, against 20; to slots 1, 3 and 6: 8 of 12; to slot 2: 9 of 10; to "
                      "slots 4 and 5: 0 of 20"),
             (ISAAC_NOTE, "Five cameras make each chunk slower to predict, 0.62 s against 0.46 to 0.48 s"),
             (ISAAC_NOTE, "Five cameras did not help on these moves"),
             (ISAAC_NOTE, "Further Isaac work starts from the two-camera model.")],
            ("isaac-5cam-arm-test.html#what-it-shows", "the Lab note of 4 December")),
]
FAMILY_OF = {None: ("demos", "The demonstrations", SUB)}
for _f in ("pi05", "isaac", "flux"):
    FAMILY_OF[_f] = (_f, FAM_NAME[_f], FAM[_f])


def attempt_color(a: Attempt) -> str:
    return FAMILY_OF[a.family][2]


ATTEMPT_INPUTS = ["results.json", "ws220.json", overview.HISTORY, MODELS, TRAINING, EVALUATION, RESULTS, DEMOS,
                  ISAAC_NOTE]


def run_days(data: core.Data, **match) -> list[dt.date]:
    rows = [x for x in data.json("results.json")["rows"] if all(x[k] == v for k, v in match.items())]
    assert rows, match
    return sorted({ymd(d) for x in rows for d in x["days"]})


def check_spans(data: core.Data) -> None:
    """The days each attempt's card gives, against the arm-test days of the data and the training days of the records."""
    d = lambda x: day(x)
    says(data, overview.HISTORY, "from late September and early October (Flux five)")
    assert run_days(data, model="crispy-falafel")[-1] == d("2026-10-19")
    says(data, TRAINING, "| 15–16 Oct |")
    assert run_days(data, model="spicy-chicken") == [d("2026-10-16"), d("2026-10-19")]
    assert run_days(data, model="pretzel-one") == run_days(data, model="pretzel-two") == [d("2026-10-19")]
    says(data, TRAINING, "19 Oct 19:05 to 20 Oct 06:41 (its log)")
    assert run_days(data, model="mango-rice") == [d("2026-10-21")]
    assert run_days(data, mode="rtc") == [d("2026-10-19"), d("2026-10-21")], "the RTC days changed"
    w = data.json("ws220.json")["batches"]
    assert (w["contrast"]["first"], w["contrast+depth"]["first"]) == ("2026-10-28", "2026-11-03")
    for m in ("mango-lassi", "mango-sorbet", "mango-chutney"):
        assert run_days(data, model=m) == [d("2026-11-04")], m
    says(data, TRAINING, "| B (Mango Pudding) | the 12k checkpoint of the earlier 100-demonstration run (Mango Rice) | 1e-5 | "
                         "Fri 6 Nov, 13:41 |")
    assert run_days(data, model="plain-bagel")[0] == d("2026-11-09") and run_days(data, model="mango-pudding")[-1] == d("2026-11-09")
    says(data, TRAINING, "| 24–25 Nov |")
    assert run_days(data, model="isaac-expert")[-1] == d("2026-11-27")
    says(data, TRAINING, "27 Nov, 18:08 to 29 Nov, 00:15 (its log)")
    assert run_days(data, model="isaac-apple") == [d("2026-12-07")]


def check_attempts(data: core.Data) -> None:
    check_spans(data)
    for a in ATTEMPTS:
        said(data, a.said)
        assert a.outcome in OUT_STYLE
        target = a.detail[0].split("#")
        if len(target) == 2 and target[1].startswith("fig-"):
            assert any(core.FRAGMENTS.rglob(f"{target[1][4:]}.html")), f"no figure {a.detail[0]}"


def attempt_card(a: Attempt) -> list[tuple[str, str]]:
    return [("When", a.span), *a.rows, ("Detail", a.detail[1])]


VIEWS = [("month", "By month"), ("family", "By family"), ("outcome", "By outcome")]
ATTEMPT_SIDE = 520   # the card's width beside the list, on the wide drawing


def attempt_groups(view: str) -> list[tuple[str, list[Attempt]]]:
    if view == "month":
        months = {}
        for a in ATTEMPTS:
            months.setdefault(day(a.when).strftime("%B"), []).append(a)
        return list(months.items())
    if view == "family":
        order = ["pi05", None, "isaac", "flux"]
        return [(FAMILY_OF[f][1], [a for a in ATTEMPTS if a.family == f]) for f in order]
    return [(lab, [a for a in ATTEMPTS if a.outcome == k]) for k, lab, _s in OUTCOMES]


@figure(1, TRIED, "attempts", ATTEMPT_INPUTS)
def attempts(data: core.Data) -> Drawn:
    check_attempts(data)
    fid = "fig-attempts"
    title = "Every attempt, its result and what it showed"
    default = "base"
    num = {a.key: str(i) for i, a in enumerate(ATTEMPTS, 1)}

    def draw_side(view: str, size: Size) -> str:
        """The wide drawing: the attempts in a list, each one line, and the picked one's card beside it."""
        s, pad = size.label, size.pad
        sid = f"{fid}-{view}-{size.variant}"
        hid = f"{sid}-hatch"
        body = []
        leg, y = Legend([(badge_swatch(INK), "worked"), (badge_swatch(INK, "hatched", hid), "partly"),
                         (badge_swatch(INK, "hollow"), "did not"), (badge_swatch(FAM["pi05"]), "π0.5"),
                         (badge_swatch(FAM["isaac"]), "Isaac 0.5"), (badge_swatch(FAM["flux"]), "FLUX 3 Action"),
                         (badge_swatch(SUB), "the demonstrations")]).draw(size, pad)
        body.append(leg)
        cw, gap = ATTEMPT_SIDE, s * 1.4
        lw = size.w - 2 * pad - gap - cw
        top = y + s * 0.5
        r = s * 0.8
        gw = 130                      # the groups' names, in a column left of their attempts
        x0 = pad + gw
        idea_x = x0 + r * 2 + s * 0.9
        y = top
        for gi, (gname, group) in enumerate(attempt_groups(view)):
            if gi:
                body.append(line(pad, y + s * 0.1, pad + lw, y + s * 0.1, LINE, 1, ' stroke-opacity="0.6"'))
                y += s * 0.45
            m, _y = para(pad, y + s * 1.25, gname, gw - s * 0.4, s, DIM, 650, step=1.25)
            body.append(m)
            for a in group:
                color = attempt_color(a)
                lines = wrap(a.idea, pad + lw - idea_x, s, 600)
                h = max(r * 2 + s * 0.3, s * (0.55 + 1.3 * len(lines)))
                marks = rect(x0 - 6, y, pad + lw - x0 + 12, h, "transparent")
                marks += badge(x0 + r, y + h / 2, r, num[a.key], color, s,
                               hollow=a.outcome == "not", hatch_id=hid if a.outcome == "partly" else "")
                ty = y + h / 2 + s * 0.35 - (len(lines) - 1) * s * 0.65
                for j, ln in enumerate(lines):
                    marks += t(idea_x, ty + j * s * 1.3, ln, s, INK, weight=600)
                body.append(core.clickable(f"<title>{esc(a.idea)}: {esc(a.result)}</title>{marks}", {"attempt": a.key},
                                           f"Show attempt {num[a.key]}: {a.idea}"))
                body.append(core.layer("attempt", a.key, ring(x0 - 6, y, pad + lw - x0 + 12, h, 6), a.key == default))
                y += h + s * 0.25
            y = max(y, _y - s * 0.6)
        bottom = y
        for a in ATTEMPTS:
            m, yb = card(pad + lw + gap, top, cw, f"{num[a.key]}. {a.idea}: {OUT_LABEL[a.outcome].lower()}",
                         attempt_card(a), size, accent=attempt_color(a), run_in=True)
            body.append(core.layer("attempt", a.key, m, a.key == default))
            bottom = max(bottom, yb)
        desc = f"The {len(ATTEMPTS)} attempts, grouped {dict(VIEWS)[view].lower()}: " + "; ".join(
            f"{num[a.key]}, {a.idea}: {a.result} ({OUT_LABEL[a.outcome].lower()})" for a in ATTEMPTS) + "."
        return core.svg(sid, size, bottom + pad * 0.8, title, desc, body, core.hatch(hid, INK))

    def draw(view: str, size: Size) -> str:
        wide = size.variant == "wide"
        if wide:
            return draw_side(view, size)
        s, pad = size.label, size.pad
        sid = f"{fid}-{view}-{size.variant}"
        hid = f"{sid}-hatch"
        body = []
        leg, y = Legend([(badge_swatch(INK), "worked"), (badge_swatch(INK, "hatched", hid), "partly"),
                         (badge_swatch(INK, "hollow"), "did not"), (badge_swatch(FAM["pi05"]), "π0.5"),
                         (badge_swatch(FAM["isaac"]), "Isaac 0.5"), (badge_swatch(FAM["flux"]), "FLUX 3 Action"),
                         (badge_swatch(SUB), "the demonstrations", "demonstrations")]).draw(size, pad)
        body.append(leg)
        r = s * 0.86
        idea_x = pad + r * 2 + s * 1.0
        idea_w = 420 if wide else size.w - pad - idea_x
        res_x = idea_x + idea_w + s
        if wide:
            y += s * 1.4
            body.append(t(idea_x, y, "Attempt", s, SUB, weight=600))
            body.append(t(res_x, y, "What came of it", s, SUB, weight=600))
        for gname, group in attempt_groups(view):
            y += s * 1.9
            body.append(t(pad, y, gname, s, DIM, weight=650))
            y += s * 0.5
            for a in group:
                color = attempt_color(a)
                lines = wrap(a.idea, idea_w, s, 600)
                rl = wrap(a.result, size.w - pad - res_x, s) if wide else []
                n = max(len(lines), len(rl), 1)
                h = s * (0.9 + 1.32 * n)
                cy = y + h / 2
                marks = rect(pad - 6, y, size.w - 2 * pad + 12, h, "transparent")
                marks += badge(pad + r, y + s * 0.15 + r, r, num[a.key], color, s,
                               hollow=a.outcome == "not", hatch_id=hid if a.outcome == "partly" else "")
                for j, ln in enumerate(lines):
                    marks += t(idea_x, y + s * 1.2 + j * s * 1.32, ln, s, INK, weight=600)
                for j, ln in enumerate(rl):
                    marks += t(res_x, y + s * 1.2 + j * s * 1.32, ln, s, INK)
                body.append(core.clickable(f"<title>{esc(a.idea)}</title>{marks}", {"attempt": a.key},
                                           f"Show attempt {num[a.key]}: {a.idea}"))
                body.append(core.layer("attempt", a.key, ring(pad - 6, y, size.w - 2 * pad + 12, h, 6),
                                       a.key == default))
                y += h + s * 0.25
                del cy
        body.append(line(pad, y + s * 0.6, size.w - pad, y + s * 0.6, LINE, 1))
        y += s * 1.4
        bottom = y
        for a in ATTEMPTS:
            m, yb = card(pad, y, size.w - 2 * pad, f"{num[a.key]}. {a.idea}: {OUT_LABEL[a.outcome].lower()}",
                         attempt_card(a), size, accent=attempt_color(a))
            body.append(core.layer("attempt", a.key, m, a.key == default))
            bottom = max(bottom, yb)
        desc = f"The {len(ATTEMPTS)} attempts, grouped {dict(VIEWS)[view].lower()}: " + "; ".join(
            f"{num[a.key]}, {a.idea}: {a.result} ({OUT_LABEL[a.outcome].lower()})" for a in ATTEMPTS) + "."
        return core.svg(sid, size, bottom + pad * 0.8, title, desc, body, core.hatch(hid, INK))

    panels = [Panel(v, f"the attempts {lab.lower()}", draw(v, WIDE), draw(v, PHONE)) for v, lab in VIEWS]
    rows = [Row("view", "Group", [Option(v, lab) for v, lab in VIEWS]),
            Row("attempt", "Attempt", [Option(a.key, num[a.key], color=attempt_color(a)) for a in ATTEMPTS])]
    body = core.explorer_body(fid, rows, panels, {"view": "month", "attempt": default}, "{view}")
    caption = ("The attempts the records describe from late September to 7 December 2026, each with a verdict that sums up "
               "the record's words quoted on its card. <i>Group</i> sorts them by month, family or outcome; click an "
               "attempt, or pick its number, to read what was tried, what came of it, what it showed, the record and the "
               "figure with the detail.")
    return Drawn(body, caption, title)


CHANGES = [  # key, column heading lines
    ("demos", ["new", "demos"]), ("wording", ["the", "wording"]), ("start", ["start", "weights"]),
    ("what", ["what", "trains"]), ("scale", ["joint", "scaling"]), ("cameras", ["the", "cameras"]),
    ("mode", ["sync", "or RTC"]), ("family", ["model", "family"]),
]
CHANGE_NAME = {"demos": "The demonstrations", "wording": "The commands' wording", "start": "The starting weights",
               "what": "What trains", "scale": "The joints' scaling", "cameras": "The cameras", "mode": "Sync or RTC",
               "family": "The model family"}


CHANGED_SIDE = 440   # the card's width beside the grid, on the wide drawing


@figure(2, TRIED, "what-changed", ATTEMPT_INPUTS)
def what_changed(data: core.Data) -> Drawn:
    check_attempts(data)
    fid = "fig-what-changed"
    title = "What each attempt changed"
    default = "demos"
    num = {a.key: str(i) for i, a in enumerate(ATTEMPTS, 1)}
    for a in ATTEMPTS:
        assert set(a.changed) <= {k for k, _h in CHANGES}, a.key

    def draw_side(size: Size) -> str:
        """The wide drawing: a row per change and a column per attempt, by its number in Figure 1, and the picked
        change's card beside the grid. The phone keeps a row per attempt."""
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        hid = f"{sid}-hatch"
        body = []
        cw_side, gap = CHANGED_SIDE, s * 1.4
        lw = size.w - 2 * pad - gap - cw_side
        right = pad + lw
        leg, y = Legend([(badge_swatch(INK), "worked"), (badge_swatch(INK, "hatched", hid), "partly"),
                         (badge_swatch(INK, "hollow"), "did not")]).draw(ov_parts.left_size(size, lw), pad)
        body.append(leg)
        name_w = 230
        x0 = pad + name_w
        aw = (right - x0) / len(ATTEMPTS)
        r = s * 0.8
        y += s * 0.7
        for n_, a in enumerate(ATTEMPTS):
            cx = x0 + aw * (n_ + 0.5)
            body.append(f"<g><title>{esc(num[a.key])}. {esc(a.idea)}</title>" +
                        badge(cx, y + r, r, num[a.key], attempt_color(a), s, hollow=a.outcome == "not",
                              hatch_id=hid if a.outcome == "partly" else "") + "</g>")
        y += r * 2 + s * 0.5
        top = y
        row_h = s * 1.9
        for k, _h in CHANGES:
            cy = y + row_h / 2
            marks = rect(pad - 6, y, lw + 12, row_h, "transparent")
            marks += t(pad, cy + s * 0.35, CHANGE_NAME[k], s, INK)
            for n_, a in enumerate(ATTEMPTS):
                cx = x0 + aw * (n_ + 0.5)
                if k in a.changed:
                    marks += (f"<g><title>{esc(a.idea)}: {esc(CHANGE_NAME[k].lower())}</title>" +
                              badge(cx, cy, s * 0.62, "", attempt_color(a), s, hollow=a.outcome == "not",
                                    hatch_id=hid if a.outcome == "partly" else "") + "</g>")
                else:
                    marks += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="2" fill="{DIM}"/>'
            body.append(core.clickable(f"<title>{esc(CHANGE_NAME[k])}</title>{marks}", {"changed": k},
                                       f"Show the attempts that changed {CHANGE_NAME[k].lower()}"))
            body.append(core.layer("changed", k, ring(pad - 6, y, lw + 12, row_h, 8), k == default))
            y += row_h
            body.append(line(pad, y, right, y, LINE, 1, ' stroke-opacity="0.5"'))
        for n_ in range(1, len(ATTEMPTS)):
            x = x0 + aw * n_
            body.append(line(x, top, x, y, LINE, 1, ' stroke-opacity="0.35" stroke-dasharray="2 4"'))
        bottom = y
        for k, _h in CHANGES:
            these = [a for a in ATTEMPTS if k in a.changed]
            rows_ = [(f"{num[a.key]}. {a.idea}", f"{a.result} ({OUT_LABEL[a.outcome].lower()})") for a in these]
            m, yb = card(right + gap, pad, cw_side, f"{CHANGE_NAME[k]}: changed in {len(these)} "
                         f"attempt{'s' if len(these) != 1 else ''}", rows_, size, run_in=True)
            body.append(core.layer("changed", k, m, k == default))
            bottom = max(bottom, yb)
        desc = "A grid of the attempts against what each changed: " + "; ".join(
            f"{CHANGE_NAME[k]}: " + ", ".join(num[a.key] for a in ATTEMPTS if k in a.changed) for k, _h in CHANGES) + "."
        return core.svg(sid, size, bottom + pad * 0.8, title, desc, body, core.hatch(hid, INK))

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        if wide:
            return draw_side(size)
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        hid = f"{sid}-hatch"
        body = []
        leg, y = Legend([(badge_swatch(INK), "worked"), (badge_swatch(INK, "hatched", hid), "partly"),
                         (badge_swatch(INK, "hollow"), "did not")]).draw(size, pad)
        body.append(leg)
        name_w = 400 if wide else 0
        x0 = pad + name_w
        cw = (size.w - pad - x0) / len(CHANGES)
        r = s * (0.86 if wide else 0.5)
        y += s * 0.8
        head_top = y
        if wide:
            for i, (k, head) in enumerate(CHANGES):
                cx = x0 + cw * (i + 0.5)
                for j, ln in enumerate(head):
                    body.append(t(cx, y + s + j * s * 1.2, ln, s, SUB, "middle"))
            y += s * 3.0
        else:
            # On a phone the columns are numbered; the key under the grid names them.
            for i, (k, head) in enumerate(CHANGES):
                body.append(t(x0 + cw * (i + 0.5), y + s, chr(65 + i), s, SUB, "middle", 650))
            y += s * 1.8
        grid_top = y
        row_h = s * (1.9 if wide else 2.9)
        for a in ATTEMPTS:
            color = attempt_color(a)
            if wide:
                body.append(badge(pad + r, y + row_h / 2, r, num[a.key], color, s, hollow=a.outcome == "not",
                                  hatch_id=hid if a.outcome == "partly" else ""))
                lab = wrap(a.idea, name_w - r * 2 - s * 1.4, s)[0]
                body.append(t(pad + r * 2 + s * 0.6, y + row_h / 2 + s * 0.35, lab + ("…" if lab != a.idea else ""), s,
                              INK))
            else:
                body.append(t(pad, y + s * 0.95, f"{num[a.key]}. {a.idea}", s * 0.92, INK))
            cyy = y + row_h / 2 if wide else y + s * 2.05
            for i, (k, _h) in enumerate(CHANGES):
                cx = x0 + cw * (i + 0.5)
                if k in a.changed:
                    body.append(f"<g><title>{esc(a.idea)}: {esc(CHANGE_NAME[k].lower())}</title>" +
                                badge(cx, cyy, r, "", color, s, hollow=a.outcome == "not",
                                      hatch_id=hid if a.outcome == "partly" else "") + "</g>")
                else:
                    body.append(f'<circle cx="{cx:.1f}" cy="{cyy:.1f}" r="2" fill="{DIM}"/>')
            y += row_h
            body.append(line(pad, y, size.w - pad, y, LINE, 1, ' stroke-opacity="0.5"'))
        # The columns are the picks: a band over each, its ring when picked; on a phone, where the row names cross
        # the columns, a ring around the column's letter and each of its discs instead.
        for i, (k, head) in enumerate(CHANGES):
            x = x0 + cw * i
            hit = rect(x + 2, head_top, cw - 4, y - head_top, "transparent")
            body.append(core.clickable(f"<title>{esc(CHANGE_NAME[k])}</title>{hit}", {"changed": k},
                                       f"Show the attempts that changed {CHANGE_NAME[k].lower()}"))
            if wide:
                mark = ring(x + 4, head_top + 2, cw - 8, y - head_top - 4, 8)
            else:
                cx = x0 + cw * (i + 0.5)
                mark = f'<circle cx="{cx:.1f}" cy="{head_top + s * 0.62:.1f}" r="{s * 0.78:.1f}" fill="none" stroke="{INK}" stroke-width="2.2"/>'
                for n_, a in enumerate(ATTEMPTS):
                    if k in a.changed:
                        mark += (f'<circle cx="{cx:.1f}" cy="{grid_top + n_ * row_h + s * 2.05:.1f}" r="{r + 4:.1f}" '
                                 f'fill="none" stroke="{INK}" stroke-width="2.2"/>')
            body.append(core.layer("changed", k, mark, k == default))
        if not wide:
            y += s * 0.8
            key_text = "; ".join(f"{chr(65 + i)} {CHANGE_NAME[k].lower()}" for i, (k, _h) in enumerate(CHANGES))
            m, y = para(pad, y + s * 0.6, key_text, size.w - 2 * pad, s * 0.92, SUB)
            body.append(m)
        body.append(line(pad, y + s * 0.4, size.w - pad, y + s * 0.4, LINE, 1))
        y += s * 1.2
        bottom = y
        for k, _h in CHANGES:
            these = [a for a in ATTEMPTS if k in a.changed]
            rows_ = [(f"{num[a.key]}. {a.idea}", f"{a.result} ({OUT_LABEL[a.outcome].lower()})") for a in these]
            m, yb = card(pad, y, size.w - 2 * pad, f"{CHANGE_NAME[k]}: changed in {len(these)} "
                         f"attempt{'s' if len(these) != 1 else ''}", rows_, size)
            body.append(core.layer("changed", k, m, k == default))
            bottom = max(bottom, yb)
        desc = "A grid of the attempts against what each changed: " + "; ".join(
            f"{CHANGE_NAME[k]}: " + ", ".join(num[a.key] for a in ATTEMPTS if k in a.changed) for k, _h in CHANGES) + "."
        return core.svg(sid, size, bottom + pad * 0.8, title, desc, body, core.hatch(hid, INK))

    panel = Panel("all", title, draw(WIDE), draw(PHONE))
    rows = [Row("changed", "Changed", [Option(k, CHANGE_NAME[k]) for k, _h in CHANGES])]
    body = core.explorer_body(fid, rows, [panel], {"changed": default}, "all")
    caption = ("The attempts of <a href=\"#fig-attempts\">Figure 1</a>, with its numbers, against what each changed, from "
               "the records' accounts: a disc where it changed that thing, filled if it worked, hatched partly, hollow "
               "if not. Click a change, or pick it above, to list the attempts that changed it and what came of each.")
    return Drawn(body, caption, title)


@dataclass
class Pair:
    key: str
    title: str
    measure: str
    sides: list[tuple[str, int, int, str]]   # (name, k, n, colour)
    rows: list[tuple[str, str]]
    said: list[tuple[str, str]]
    detail: tuple[str, str]


def pairs(data: core.Data) -> list[Pair]:
    pi, isa = FAM["pi05"], FAM["isaac"]
    rice = {x["key"]: x for x in data.json("results.json")["rows"] if x["model"] == "mango-rice"}
    rtc = [rice["mango-rice-10000-rtc"], rice["mango-rice-12000-rtc"]]
    sync = [rice["mango-rice-10000-sync"], rice["mango-rice-12000-sync"]]
    rk, rn = sum(x["released"] for x in rtc), sum(x["rollouts"] for x in rtc)
    sk, sn = sum(x["released"] for x in sync), sum(x["rollouts"] for x in sync)
    assert (sk, sn) == (2, 8) and rk == 0
    return [
        Pair("base", "From the base or from Mango Rice", "in the asked slot, the same 31 moves",
             [("Plain Bagel", 21, 33, pi), ("Mango Pudding", 11, 33, core.run_color("pi05", "Mango Pudding"))],
             [("Compared", "Plain Bagel, trained from the public base, and Mango Pudding, continued from Mango Rice, on "
                           "the same 31 moves of 8–9 November; both failed first tries count, so 33 rollouts each."),
              ("Result", "21 against 11 in the asked slot."), ("Record", "Results record, what the home page compares")],
             [(RESULTS, "each run has 33 rollouts on them: Plain Bagel 21 in the asked slot, 9 picked up but not in it, "
                        "3 never picked it up; Mango Pudding 11, 13 and 9")],
             ("results.html#fig-paired", "Figure 4 of Results")),
        Pair("cams", "Five cameras or two", "in the asked slot, the same 42 moves",
             [("Isaac 0.5 Expert", 20, 42, isa), ("Isaac Apple", 17, 42, isa)],
             [("Compared", "Isaac 0.5 Expert, two cameras, on 25 to 27 November, and Isaac Apple, five cameras, on 7 "
                           "December, on the same 42 moves in the same order."),
              ("Result", "20 against 17 in the asked slot; three moves differ, all the two-camera model's way."),
              ("Record", "Lab note of 4 December, what it shows")],
             [(ISAAC_NOTE, "The vial ended in the asked slot in 17 of 42 moves; with the two-camera model, on the same "
                           "moves, in 20.")],
             ("models.html#fig-isaac", "Figure 9 of Models")),
        Pair("pin", "Joint ranges set back", "picked up the vial, on its own rollouts",
             [("Mango Sorbet: both", 9, 10, pi), ("Mango Lassi: as trained", 21, 35, pi),
              ("Mango Chutney: gripper only", 0, 4, pi)],
             [("Compared", "Mango Lassi's weights as trained, with the gripper's and the wrist's ranges set back (Mango "
                           "Sorbet) and with the gripper's alone (Mango Chutney), on 4 November, each on its own moves; "
                           "Mango Chutney's four were Mango Sorbet's hard cases."),
              ("Result", "9 of 10, 21 of 35 and 0 of 4 picked up."), ("Record", "Training record, the fix and the test")],
             [(TRAINING, "| Mango Sorbet (`004000_q37`) | 37.4 (right) | 43.2 (right) | 90% (9 of 10, varied tasks) |"),
              (TRAINING, "| Mango Lassi (as trained) | 50.8 (wrong) | 31.5 (wrong) | 60% (21 of 35, varied tasks) |"),
              (TRAINING, "| Mango Chutney (`004000_q37g`) | 37.4 (right) | 31.5 (wrong) | 0% (0 of 4, Mango Sorbet's "
                         "hard cases) |")],
             ("training.html#fig-grasp", "Figure 6 of Training")),
        Pair("probe", "Words or picture, Mango Rice at 12,000 steps", "follows it, on training frames",
             [("the command, another destination", 19, 100, SUB), ("the cameras of another demonstration", 81, 100, SUB)],
             [("Compared", "The destination probe of 21 October on 24 pairs of demonstrations with the same source and "
                           "different destinations: what Mango Rice follows when the command names the other "
                           "destination, and when the cameras are the other demonstration's."),
              ("Result", "19% against 81%, shares of the probe's frames: the cameras, not the command."),
              ("Record", "Training record, the destination probe of 21 October")],
             [(TRAINING, "| The command names another destination: it follows it | 19% | 31% |"),
              (TRAINING, "| Same command, all five camera images from the other demonstration: it follows the cameras | "
                         "81% | 75% |")],
             ("training.html#fig-probe", "Figure 1 of Training")),
        Pair("rtc", "Sync or RTC, Mango Rice on 21 October", "in the asked slot",
             [("sync", sk, sn, pi), ("RTC", rk, rn, pi)],
             [("Compared", "Mango Rice at 10,000 and 12,000 steps, run in RTC first and then in sync mode on 21 October."),
              ("Result", f"{sk} of {sn} in the asked slot in sync; in RTC it never lifted the vial ({rn} rollouts). Few "
                         "rollouts: one more either way moves a share a long way."),
              ("Record", "Models record, Mango Rice; the data, src/data/results.json")],
             [(MODELS, "run in RTC first, which never lifted the vial with this checkpoint, then in sync mode at 12,000 "
                       "and 10,000 steps: 2 of 8 rollouts in the asked slot")],
             ("evaluation.html#fig-modes", "Figure 9 of Evaluation")),
    ]


PAIR_SIDE = 440   # the card's width beside the comparisons, on the wide drawing


@figure(3, TRIED, "head-to-head", ATTEMPT_INPUTS)
def head_to_head(data: core.Data) -> Drawn:
    ps = pairs(data)
    for p in ps:
        said(data, p.said)
    fid = "fig-head-to-head"
    title = "The comparisons the records make, each on its own measure"
    default = "base"

    def draw_side(size: Size) -> str:
        """The wide drawing: the comparisons on the left, the picked one's card beside them."""
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        cw, gap = PAIR_SIDE, s * 1.4
        lw = size.w - 2 * pad - gap - cw
        right = pad + lw
        lab_w = 300
        x0 = pad + lab_w + s * 0.5
        x1 = right - s * 4.2
        xs = lambda v: x0 + (x1 - x0) * v
        y = pad + s * 0.6
        for v in (0, 0.5, 1):
            body.append(t(xs(v), y + s, f"{int(v * 100)}%", s, DIM, "middle", mono=True))
        y += s * 1.6
        top = y
        for p in ps:
            blk_top = y
            m1, ly = para(pad, y + s * 1.2, p.title, lab_w - s * 0.4, s, INK, 650, step=1.25)
            m2, ly = para(pad, ly, p.measure, lab_w - s * 0.4, s * 0.92, SUB, step=1.25)
            marks = m1 + m2
            by = blk_top + s * 0.2
            for name, k, n, color in p.sides:
                v = k / n
                marks += t(x0 + 2, by + s * 0.95, name, s * 0.92, SUB)
                marks += line(x0, by + s * 1.6, x1, by + s * 1.6, LINE, 1)
                marks += rect(x0, by + s * 1.2, max((x1 - x0) * v, 2), s * 0.8, color, rx=2)
                label = f"{k} of {n}" if p.key != "probe" else f"{k}%"
                marks += t(x1 + s * 0.4, by + s * 1.85, label, s, INK, mono=True)
                by += s * 1.95
            h = max(ly - blk_top - s * 0.7, by - blk_top) + s * 0.3
            body.append(core.clickable(f"<title>{esc(p.title)}</title>" + rect(pad - 6, blk_top, lw + 12, h, "transparent")
                                       + marks, {"pair": p.key}, f"Show the comparison {p.title}"))
            body.append(core.layer("pair", p.key, ring(pad - 6, blk_top, lw + 12, h, 8), p.key == default))
            y = blk_top + h + s * 0.55
        for v in (0, 0.5, 1):
            body.append(line(xs(v), top, xs(v), y - s * 0.5, LINE, 1, ' stroke-dasharray="2 4"'))
        bottom = y
        for p in ps:
            m, yb = card(right + gap, pad, cw, p.title, p.rows + [("Detail", p.detail[1])], size, accent=p.sides[0][3],
                         run_in=True)
            body.append(core.layer("pair", p.key, m, p.key == default))
            bottom = max(bottom, yb)
        desc = "; ".join(f"{p.title}, {p.measure}: " + ", ".join(f"{nm} {k} of {n}" for nm, k, n, _c in p.sides)
                         for p in ps) + "."
        return core.svg(sid, size, bottom + pad * 0.6, title, desc, body)

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        if wide:
            return draw_side(size)
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        y = pad
        lab_w = 340 if wide else 0
        x0 = pad + lab_w + (s * 0.5 if wide else 0)
        x1 = size.w - pad - (s * 5.2)
        xs = lambda v: x0 + (x1 - x0) * v
        y += s * 0.6
        for v in (0, 0.5, 1):
            body.append(t(xs(v), y + s, f"{int(v * 100)}%", s, DIM, "middle", mono=True))
        y += s * 1.8
        top = y
        for p in ps:
            blk_top = y
            left_w = lab_w - s if wide else size.w - 2 * pad
            m1, ly = para(pad, y + s * 1.3, p.title, left_w, s, INK, 650)
            m2, ly = para(pad, ly, p.measure, left_w, s * 0.92, SUB)
            marks = m1 + m2
            by = (blk_top + s * 0.3) if wide else ly - s * 0.4
            for name, k, n, color in p.sides:
                v = k / n
                marks += t(x0 + 2, by + s * 1.0, name, s * 0.92, SUB)
                marks += line(x0, by + s * 1.75, x1, by + s * 1.75, LINE, 1)
                marks += rect(x0, by + s * 1.35, max((x1 - x0) * v, 2), s * 0.8, color, rx=2)
                label = f"{k} of {n}" if p.key != "probe" else f"{k}%"
                marks += t(x1 + s * 0.4, by + s * 2.0, label, s, INK, mono=True)
                by += s * 2.45
            h = max(ly - blk_top - s * 0.6, by - blk_top) + s * 0.4
            body.append(core.clickable(f"<title>{esc(p.title)}</title>" + rect(pad - 6, blk_top, size.w - 2 * pad + 12, h,
                                                                             "transparent") + marks,
                                       {"pair": p.key}, f"Show the comparison {p.title}"))
            body.append(core.layer("pair", p.key, ring(pad - 6, blk_top, size.w - 2 * pad + 12, h, 8), p.key == default))
            y = blk_top + h + s * 0.7
        for v in (0, 0.5, 1):
            body.append(line(xs(v), top, xs(v), y - s * 0.5, LINE, 1, ' stroke-dasharray="2 4"'))
        body.append(line(pad, y, size.w - pad, y, LINE, 1))
        y += s * 0.8
        bottom = y
        for p in ps:
            m, yb = card(pad, y, size.w - 2 * pad, p.title, p.rows + [("Detail", p.detail[1])], size,
                         accent=p.sides[0][3])
            body.append(core.layer("pair", p.key, m, p.key == default))
            bottom = max(bottom, yb)
        desc = "; ".join(f"{p.title}, {p.measure}: " + ", ".join(f"{nm} {k} of {n}" for nm, k, n, _c in p.sides)
                         for p in ps) + "."
        return core.svg(sid, size, bottom + pad * 0.8, title, desc, body)

    panel = Panel("all", title, draw(WIDE), draw(PHONE))
    rows = [Row("pair", "Comparison", [Option(p.key, p.title.split(",")[0]) for p in ps])]
    body = core.explorer_body(fid, rows, [panel], {"pair": default}, "all")
    caption = ("Five comparisons the records make, each a bar per side on its own measure and its own rollouts; the "
               "probe's bars are shares of its frames. They are collected here to be found again, not to be compared with "
               "each other. Pick one to read what was compared, the record and the figure with the detail.")
    return Drawn(body, caption, title)


SET_ASIDE = [
    Item("lookup", "ruled", "", "A slot lookup table", "Ruled out: a slot lookup table does not count",
         [("Decided", "25 November, by Sari Abdan: mapping each slot number to a fixed release pose would place the "
                      "vial, but it is not the generalisation the project asks for; in their words, “i dont think that "
                      "this is generalization”."),
          ("Known weakness", "It rules out the quickest route to a higher score."),
          ("Record", "Results record, what was decided about the held-out slots")],
         [(RESULTS, "**A slot lookup table does not count** (2026-11-25)"),
          (RESULTS, "i dont think that this is generalization"),
          (RESULTS, "Known weakness: it rules out the quickest route to a higher score.")], style="hollow"),
    Item("offline12", "ruled", "", "An offline check over all 12 slots", "Dropped: the planned offline check over all 12 slots",
         [("Decided", "27 November, by Sari Abdan, who chose the five-camera run instead: “forget bout this”."),
          ("Known weakness", "No offline screen for the held-out slots exists."),
          ("Record", "Training record, decisions about the five-camera run")],
         [(TRAINING, "On 2026-11-27 Sari Abdan dropped the planned offline check over all 12 slots"),
          (TRAINING, "forget bout this"), (TRAINING, "no offline screen for the held-out slots exists")], style="hollow"),
    Item("august", "later", "", "ACT, GR00T and π0 of August", "Set up in August, not carried through: ACT, GR00T N1.5, π0",
         [("What happened", "On the Jetson Thor rig, in August, only π0.5 was deployed and evaluated; the others were set "
                            "up on the same rig and not carried through."),
          ("Record", "Models record, the August policies")],
         [(MODELS, "Only π0.5 was deployed and evaluated; the others were set up on the same rig and not carried "
                   "through")], style="dashed"),
    Item("molmo", "later", "", "MolmoAct2", "Planned, not trained: MolmoAct2",
         [("What is recorded", "MolmoAct2, by the Allen Institute for AI, is the one planned model: its plan, why it is "
                               "of interest and the authors' memory figure. It was not trained."),
          ("Record", "Models record, planned and considered")],
         [(MODELS, "`era: \"planned\"` (MolmoAct2, by the Allen Institute for AI)"), (MODELS, "Neither was trained.")],
         style="dashed"),
    Item("lingbot", "later", "", "LingBot-VA", "Considered: LingBot-VA, a world-action model",
         [("What is recorded", "Its published time per inference, far too slow for closed-loop control. It was not "
                               "trained."),
          ("Record", "Models record, planned and considered")],
         [(MODELS, "for LingBot-VA its published time per inference, far too slow for closed-loop control")],
         style="dashed"),
    Item("paraphrase", "decided", "", "Paraphrased commands, a different one each",
         "Decided, not done yet: the next demonstrations get a different wording each",
         [("Decided", "4 December, by Sari Abdan: “for later i want the episodes to be paraphrased!!!”."),
          ("Consequence", "A validation split would have to be made per move."),
          ("Record", "Demonstrations record, how the commands are worded; open work")],
         [(DEMOS, "for later i want the episodes to be paraphrased!!!"),
          (DEMOS, "so a validation split would have to be made per move instead")]),
]


@figure(4, TRIED, "set-aside", [RESULTS, TRAINING, MODELS, DEMOS])
def set_aside(data: core.Data) -> Drawn:
    chips = []
    groups = [("ruled", "Ruled out or dropped"), ("later", "Planned, considered, not carried through"),
              ("decided", "Decided, not done yet")]
    for it in SET_ASIDE:
        said(data, it.said)
        chips.append(Chip(it.key, it.label, it.group, it.title, it.rows, style=it.style,
                          kicker=dict(groups)[it.group]))
    b = Board("fig-set-aside", "What was ruled out, dropped, planned or decided and not done",
              "Ruled out or dropped: a slot lookup table; an offline check over all 12 slots. Planned, considered, not "
              "carried through: ACT, GR00T N1.5 and π0 of August; MolmoAct2; LingBot-VA. Decided, not done yet: "
              "paraphrased commands for the next demonstrations.",
              groups, chips, "lookup", pick_key="idea", pick_label="Idea", side_w=500, columns_side=2)
    caption = ("Ideas the records keep that were not tried on this rig, or not yet, each with its reason in the "
               "record's words. Pick one to read the decision, its known weakness where recorded and the record. Every "
               "choice about what to try next is on <a href=\"decisions.html#what-to-try-next\">Who decided what, and "
               "why</a>.")
    return Drawn(board_body(b), caption, "What was ruled out, dropped, planned or decided and not done")


# ══ What went wrong, and how it was found ══════════════════════════════════════════════════
@dataclass
class Incident:
    key: str
    lane: str                     # where it went wrong
    when: str                     # the day it happened or was found, as the record dates it
    title: str
    symptom: str
    found: str
    method: str                   # how it was found, a key of METHODS
    cause: str
    fix: str
    state: str                    # a key of STATES: the record's own word
    said: list[tuple[str, str]]
    detail: tuple[str, str]
    record: str                   # the record section, in words


INCIDENTS = [
    Incident("picture", "data", "2026-10-21", "The first models read the destination off the picture",
             "Mango Rice's reach followed the source slot in the command and never the destination.",
             "The destination probe of 21 October on training frames: a command naming another destination was followed "
             "19% of the time, the cameras of another demonstration 81%.", "probe",
             "The 100 were recorded one destination per sitting, so the picture said the destination and the words "
             "naming it were not needed.",
             "150 new demonstrations record one layout three times, to three destinations; Mango Pudding's destination "
             "then followed the command.", "fixed",
             [(MODELS, "it never follows the destination slot"),
              (TRAINING, "a prompt naming another destination followed 19% of the time, swapping all five camera images "
                         "steering it 81%"),
              (TRAINING, "The fix was in the data, not the training"),
              (TRAINING, "On the arm Mango Pudding's destination then followed the command")],
             ("training.html#fig-probe", "Figure 1 of Training"), "Training record, why the first models read the "
                                                                   "destination off the picture"),
    Incident("operator", "data", "2026-10-19", "An operator in view of the cameras",
             "Spicy Chicken froze at the home pose: at 12,000 steps it left home in only 2 of 11 rollouts.",
             "Offline tests on 19 October: swapping just the wrist or the left_bottom image of a frozen rollout frame for "
             "a demonstration start made it reach.", "probe",
             "The operator, at the leader arm, is in the wrist camera's view at the start of each demonstration, and the "
             "policy learned that as its cue to move. In the across-the-table camera they are in view in every frame, on "
             "purpose.",
             "Operator-free starts: in the training copies those start frames are replaced by views of the arm with "
             "nobody near it. Pretzel One then left home at once.", "out",
             [(MODELS, "At 12,000 steps it left home in only 2 of 11 rollouts on 19 October"),
              (MODELS, "Swapping just the wrist or the left_bottom image of a frozen rollout frame for a demonstration "
                       "start made it reach."),
              (MODELS, "the policy learned that as its cue to move"),
              (RIG, "The operator is in view in every frame, on purpose"),
              (MODELS, "It left home at once and grasped the right vial"),
              (DEMOS, "The training copies replace those start frames with views of the arm with nobody near it")],
             ("demonstrations.html#fig-operator", "Figure 4 of Demonstrations"), "Models record, Spicy Chicken; "
                                                                                 "Demonstrations record, known problems"),
    Incident("trim", "data", "2026-10-19", "Pretzel One let go too early",
             "It grasped the right vial but let go over the rack before pushing it in.",
             "On the arm, 19 October: 3 rollouts at 250 steps, 1 carried the vial, 2 never grasped it.", "arm",
             "The first trim cut each demonstration at the first slight loosening of the gripper over the hole, so it "
             "learned to loosen over the rack and stop.",
             "The corrected trim cuts at the widest opening after the grasp, the real let-go.", "fixed",
             [(TRAINING, "On the robot, 3 rollouts at 250 steps: 1 carried the vial, 2 never grasped it"),
              (TRAINING, "the first trim taught Pretzel One to loosen over the rack and stop"),
              (TRAINING, "the corrected trim cuts at the widest opening after the grasp, the real let-go")],
             ("training.html#fig-data-steps", "Figure 13 of Training"), "Training record, the short fine-tunes"),
    Incident("dark", "data", "2026-10-14", "The dark runs",
             "The side cameras are almost black in demonstrations 75 to 99 of the 100.",
             "The recording notes of the Data page.", "recordings",
             "Through the 14 October afternoon the room got darker.",
             "Runs 15 to 20 were dropped from the 220 as too dark.", "out",
             [(DEMOS, "the side cameras are almost black in demonstrations 75 to 99 of the 100. Runs 15 to 20 were dropped "
                      "from the 220 as too dark."),
              (DEMOS, "Through the 14 October afternoon the room got darker"),
              (DEMOS, "the recording notes say the side cameras are almost black")],
             ("demonstrations.html#fig-dark", "Figure 14 of Demonstrations"), "Demonstrations record, camera differences "
                                                                              "between batches"),
    Incident("flux", "arm", "2026-10-07", "FLUX freezes about 1.3 s every 32 actions",
             "On the arm Sweet Corn ran at 15.3 actions a second, not 30, freezing for 1.3 s every 32 actions.",
             "The rate logged on the arm, 7 October.", "arm",
             "The 7-billion-parameter model takes 95% of each loop, and FLUX has no real-time chunking, so it always runs "
             "in sync mode.",
             "None in the records; no FLUX run followed Crispy Falafel.", "nofix",
             [(MODELS, "On the robot on 7 October it ran at 15.3 Hz, not 30: the 7-billion-parameter model takes 95% of "
                       "each loop and froze for 1.3 s every 32 actions"),
              (MODELS, "always sync mode, since FLUX has no real-time chunking")],
             ("evaluation.html#fig-modes", "Figure 9 of Evaluation"), "Models record, Sweet Corn and Crispy Falafel"),
    Incident("scale", "training", "2026-11-04", "The merge widened the gripper's scale",
             "Mango Lassi failed at the grasp in 14 of the 35 moves the operator noted: “failed pickup (but not missed)”.",
             "The 4 Nov Lab note traced it to the normalisation statistics of the merged data.", "data",
             "LeRobot's merge does not recompute percentiles; it takes a min/max envelope. 15 of the 220 open the gripper "
             "past 37.4°, so its range went to 50.8° and every closing command came out about 36% too open.",
             "The ranges pinned for all six joints before the retrains; Mango Sorbet, with both joints set back, picked "
             "the vial up in 9 of 10.", "fixed",
             [(MODELS, "on 4 November it failed at the grasp in 14 of the 35 moves the operator noted"),
              (TRAINING, "On the arm: \"failed pickup (but not missed)\""),
              (TRAINING, "LeRobot's merge does not recompute percentiles; it takes a min/max envelope over the per-episode "
                         "statistics"),
              (TRAINING, "15 of the 220 episodes (9 from the 28 Oct contrast set, 6 from the depth set) open the gripper "
                         "past 37.4°"),
              (MODELS, "so every closing command came out about 36% too open"),
              (NOTE_4NOV, "min/max envelope over the per-episode stats")],
             ("training.html#fig-commands", "Figure 5 of Training"), "Training record, the mismatch that broke Mango "
                                                                     "Lassi"),
    Incident("usb", "rig", "2026-11-04", "The USB hub dropped the cameras and the arms",
             "Rollouts 8 and 9 of 4 November: “arm was moving very fast that it shutdown”.",
             "The same day's diagnosis: the devices on hub 9-2 re-enumerated about 66 times.", "logs",
             "The hub carries the wrist camera, the right camera and both arms.",
             "Fixed by Sari Abdan, who no longer remembers how; the same symptoms came back on 6 December. The test of 7 "
             "December ran without an error in the session logs.", "back",
             [(RIG, "rollouts 8 and 9 of that session (\"arm was moving very fast that it shutdown\") are not valid data "
                    "because of it"),
              (RIG, "Its devices re-enumerated about 66 times that day"),
              (RIG, "The USB hub `9-2` carries the wrist camera, the right camera and both arms"),
              (RIG, "The same symptoms came back on 2026-12-06"),
              (ISAAC_NOTE, "All 43 rollouts ran with the five cameras, without an error in the session logs")],
             ("task-and-rig.html#fig-incidents", "Figure 4 of Task and rig"), "Task and rig record, wiring incidents"),
    Incident("bump", "rig", "2026-11-09", "The across-the-table camera was bumped",
             "The camera's picture sat about 12 px down and 6 px left of where 150 of the 220 were recorded.",
             "On 9 November, by phase correlation of the first frames' edges against 3 November.", "recordings",
             "Bumped on 4 November between 18:31 and 18:33, during the tests of Mango Lassi.",
             "Sari Abdan tried to put it back, but it is not exactly back where it was; its effect is not proven.",
             "unproven",
             [(NOTE_9NOV, "Phase correlation of the first frames' edges"),
              (RIG, "about 12 px down and 6 px left at 640×480"),
              (RIG, "`left_top` was bumped during the B 4000 tests"),
              (RIG, "Sari Abdan tried, but the camera is not exactly back where it was"),
              (RESULTS, "the bumped left_top camera, whose effect is not proven"),
              (RIG, "Every arm test since ran with it away from where 150 of the 220 training demonstrations were recorded")],
             ("task-and-rig.html#fig-left-top-shift", "Figure 8 of Task and rig"), "Task and rig record, camera position "
                                                                                   "changes"),
    Incident("eye", "scoring", "2026-11-23", "The scorer cannot see the vial",
             "Of the 56 arm-scored rollouts a person watched, 42 had the vial outside the slot.",
             "Eye checks: a person watching the cameras to see where the vial actually ended.", "tracing",
             "The scorer reads the arm's joint angles, finds the grasp and the release, and works out the slot the arm "
             "was at; it cannot see the vial.",
             "Since 23 November the operator's notes are the score of a noted run; the four noted runs hold 201 of the "
             "333 rollouts.", "notes",
             [(EVALUATION, "Of the 56 such rollouts a person watched, 42 had the vial outside the slot"),
              (EVALUATION, "**The scorer cannot see the vial.**"),
              (EVALUATION, "finds each grasp and release, and works out which slot the arm was at"),
              (EVALUATION, "**The operator's notes are the score of a noted run** (2026-11-23)"),
              (RESULTS, "201 from the operator's notes, the four runs whose `scored_by` is `notes`")],
             ("evaluation.html#fig-eye", "Figure 6 of Evaluation"), "Evaluation record, eye checks"),
    Incident("tracing", "scoring", "2026-12-04", "Notes on the wrong rollouts, grasps the scorer missed",
             "The 4 Nov notes for moves #1 to #7 and #10 to #12 were partly on the wrong rollouts, and the scorer read no "
             "grasp in two rollouts where the vial was picked up.",
             "Tracing every count of the records against the session logs on the workstation, 4 December.", "tracing",
             "curation.yaml puts the operator's notes of 4 November on the recorded rollouts, and the scorer reads only the arm.",
             "curation.yaml now follows the moves and the end frames, and can mark a grasp the scorer missed.", "fixed",
             [(EVALUATION, "Until 2026-12-04 the notes for moves #1 to #7 and #10 to #12 were partly on the wrong rollouts"),
              (EVALUATION, "The scorer read no grasp in the first and a grasp at R2 in the second"),
              (EVALUATION, "`curation.yaml` gained `picked_up: true` for a grasp the scorer missed"),
              (EVALUATION, "`curation.yaml` puts the operator's 4 Nov notes on the recorded rollouts")],
             ("results.html#fig-disagreements", "Figure 7 of Results"), "Evaluation record, where sources disagree"),
    Incident("script", "code", "2026-11-27", "The site script stops for the wrong reason",
             "scripts/update_site.py stops at step 3 with “put the model's name on the first line”, although the name is "
             "there.",
             "Running it, on 27 November, on the notes of Isaac 0.5 Expert before it was on the site.", "code",
             "No model in models.yaml has the notes' name and the file has no yaml yet; the message does not say that the "
             "site lacks the model.",
             "Not fixed: the next notes for a model the site lacks will stop it the same way.", "notfixed",
             [(WEBSITE, "it stops at step 3 with \"put the model's name on the first line\", although the name is there"),
              (WEBSITE, "On 2026-11-27 this stopped it on `notes/I_21000.txt`"),
              (WEBSITE, "the next notes file for a model the site lacks will stop it the same way"),
              (WEBSITE, "The defect itself is not fixed")],
             ("how-to.html#fig-problems", "Figure 10 of How to"), "Website record, known defects"),
    Incident("code", "code", "2026-12-13", "Seven problems found in the code",
             "Among them: flux.sh does not upload its recording after /stop, and the training menu does not see an "
             "Isaac 0.5 rollout running.",
             "Reading the code, on 13 December, to write the architecture record.", "code",
             "Comments and messages still name paths of the old repository; the training menu does not look for isaac.sh; "
             "flux.sh has no upload step.",
             "Not fixed: they are listed in the record.", "notfixed",
             [(ARCH, "Seven were found in the code while this record was written, on 2026-12-13, and are not fixed"),
              (ARCH, "`flux.sh` does not upload its recording after `/stop`"),
              (ARCH, "so it does not see an Isaac 0.5 rollout"),
              (ARCH, "Comments and messages still name paths of the old repository"),
              (ARCH, "it has no upload step and ends with `exec`")],
             ("how-to.html#fig-problems", "Figure 10 of How to"), "Architecture record, known problems"),
]
LANES_WRONG = [("data", "Demonstrations"), ("training", "Training"), ("arm", "On the arm"), ("rig", "The rig"),
               ("scoring", "Scoring"), ("code", "The code")]
METHODS = [("probe", "An offline probe"), ("arm", "On the arm"), ("recordings", "The recordings"),
           ("logs", "The logs"), ("data", "The data's statistics"), ("tracing", "Eye checks and tracing"),
           ("code", "Running or reading the code")]
STATES = [("fixed", "Fixed"), ("out", "Taken out of the training data"), ("notes", "Scored from the notes instead"),
          ("unproven", "Effect not proven"), ("back", "Fixed, then came back"), ("notfixed", "Not fixed"),
          ("nofix", "No fix in the records")]
STATE_STYLE = {"fixed": "solid", "out": "hatched", "notes": "hatched", "unproven": "dashed", "back": "hollow",
               "notfixed": "hollow", "nofix": "hollow"}
WRONG_INPUTS = ["registry.json", MODELS, TRAINING, DEMOS, RIG, RESULTS, EVALUATION, WEBSITE, ARCH, NOTE_9NOV, NOTE_4NOV]


def state_legend(hid: str) -> Legend:
    return Legend([(badge_swatch(ACCENT), "fixed"),
                   (badge_swatch(ACCENT, "hatched", hid), "kept out of the data or the score", "kept out"),
                   (badge_swatch(ACCENT, "dashed"), "effect not proven", "not proven"),
                   (badge_swatch(ACCENT, "hollow"), "not fixed, came back, or no fix recorded", "no fix that held")])


def check_incidents(data: core.Data) -> None:
    reg = data.json("registry.json")["models"]
    flux = [m for m in reg if family_key(m["family"]) == "flux"]
    assert max(flux, key=lambda m: m["last_day"] or "")["name"] == "Crispy Falafel", "a FLUX run followed Crispy Falafel"
    for i in INCIDENTS:
        said(data, i.said)
        assert i.lane in dict(LANES_WRONG) and i.method in dict(METHODS) and i.state in dict(STATES), i.key
        fig = i.detail[0].split("#")[1]
        assert any(core.FRAGMENTS.rglob(f"{fig[4:]}.html")), f"no figure {i.detail[0]}"


def incident_rows(i: Incident) -> list[tuple[str, str]]:
    return [("What was seen", i.symptom), ("How it was found", i.found), ("The cause", i.cause), ("The fix", i.fix),
            ("Where it stands", dict(STATES)[i.state]), ("Record", i.record), ("Detail", i.detail[1])]


@figure(1, WRONG, "incidents", WRONG_INPUTS)
def incidents(data: core.Data) -> Drawn:
    check_incidents(data)
    dots = [Dot(i.key, i.lane, day(i.when), i.title,
                [("What was seen", i.symptom), ("Where it stands", dict(STATES)[i.state] + ". " + i.fix),
                 ("Detail", i.detail[1])],
                color=ACCENT, style=STATE_STYLE[i.state], kicker=f"{dict(LANES_WRONG)[i.lane]} · {short(day(i.when))}")
            for i in INCIDENTS]
    legend = state_legend
    st = Strip("fig-incidents", "What went wrong, by where and when",
               "Lanes by where it went wrong, on a day axis from 1 October to 14 December 2026: " +
               "; ".join(f"{i.title} ({dict(LANES_WRONG)[i.lane]}, {short(day(i.when))}, {dict(STATES)[i.state].lower()})"
                         for i in INCIDENTS) + ".",
               LANES_WRONG, dots, day("2026-10-01"), day("2026-12-14"),
               [day(x) for x in ("2026-10-01", "2026-10-15", "2026-11-01", "2026-11-15", "2026-12-01", "2026-12-14")],
               [day(x) for x in ("2026-10-15", "2026-11-15", "2026-12-14")], "scale", pick_key="incident",
               pick_label="Incident", legend=legend, lane_w=210, side_w=420, legend_across=True,
               ticks_side=[day(x) for x in ("2026-10-01", "2026-10-15", "2026-11-01", "2026-11-15", "2026-12-01")])
    body = strip_body(st)
    caption = ("Every incident the records describe, in the lane of where it went wrong, at the day it happened or was "
               "found; the fill says where it stands, in the record's words. Click a dot, or pick its number, to read "
               "what was seen and where it stands; <a href=\"#fig-case\">Figure 2</a> has the whole case.")
    return Drawn(body, caption, "What went wrong, by where and when")


@figure(2, WRONG, "case", WRONG_INPUTS)
def case(data: core.Data) -> Drawn:
    check_incidents(data)
    fid = "fig-case"
    title = "One incident from what was seen to the fix"
    default = "scale"
    steps = [("What was seen", "symptom"), ("How it was found", "found"), ("The cause", "cause"), ("The fix", "fix")]

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        mid = f"{sid}-arrow"
        defs = (f'<marker id="{mid}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" '
                f'orient="auto"><path d="M0 0L10 5L0 10z" fill="{SUB}"/></marker>')
        body = []
        y0 = pad
        bottom = y0
        for i in INCIDENTS:
            parts = []
            m, y = para(pad, y0 + size.head, i.title, size.w - 2 * pad, size.head, INK, 650, step=1.25)
            parts.append(m)
            y += s * 0.2
            if wide:
                gap = s * 2.0
                bw = (size.w - 2 * pad - gap * 3) / 4
                texts = [wrap(getattr(i, attr), bw - s * 1.6, s) for _h, attr in steps]
                bh = s * (3.3 + 1.32 * max(len(x) for x in texts))
                for k, (head, _a) in enumerate(steps):
                    bx = pad + k * (bw + gap)
                    color = ACCENT if k == 3 and i.state == "fixed" else LINE
                    parts.append(rect(bx, y, bw, bh, BG, color, 1.5, rx=10))
                    parts.append(t(bx + s * 0.8, y + s * 1.5, head, s, SUB, weight=600))
                    for j, ln in enumerate(texts[k]):
                        parts.append(t(bx + s * 0.8, y + s * 3.0 + j * s * 1.32, ln, s, INK))
                    if k < 3:
                        parts.append(f'<path d="M{bx + bw + 4:.1f} {y + bh / 2:.1f}L{bx + bw + gap - 4:.1f} '
                                     f'{y + bh / 2:.1f}" stroke="{SUB}" stroke-width="2.2" marker-end="url(#{mid})"/>')
                y += bh
            else:
                bw = size.w - 2 * pad
                for k, (head, attr) in enumerate(steps):
                    lines_ = wrap(getattr(i, attr), bw - s * 1.6, s)
                    bh = s * (3.1 + 1.32 * len(lines_))
                    color = ACCENT if k == 3 and i.state == "fixed" else LINE
                    parts.append(rect(pad, y, bw, bh, BG, color, 1.5, rx=10))
                    parts.append(t(pad + s * 0.8, y + s * 1.5, head, s, SUB, weight=600))
                    for j, ln in enumerate(lines_):
                        parts.append(t(pad + s * 0.8, y + s * 2.9 + j * s * 1.32, ln, s, INK))
                    y += bh
                    if k < 3:
                        parts.append(f'<path d="M{size.w / 2:.1f} {y + 3:.1f}L{size.w / 2:.1f} {y + s * 1.4:.1f}" '
                                     f'stroke="{SUB}" stroke-width="2.2" marker-end="url(#{mid})"/>')
                        y += s * 1.7
            y += s * 1.2
            m, y = para(pad, y, f"Where it stands: {dict(STATES)[i.state].lower()}. Record: {i.record}. Detail: "
                                f"{i.detail[1]}.", size.w - 2 * pad, s, SUB)
            parts.append(m)
            body.append(core.layer("incident", i.key, "".join(parts), i.key == default))
            bottom = max(bottom, y)
        desc = "; ".join(f"{i.title}: seen, {i.symptom} Found: {i.found} Cause: {i.cause} Fix: {i.fix}" for i in INCIDENTS)
        return core.svg(sid, size, bottom + pad * 0.3, title, desc, body, defs)

    panel = Panel("all", title, draw(WIDE), draw(PHONE))
    num = {i.key: str(n) for n, i in enumerate(INCIDENTS, 1)}
    rows = [Row("incident", "Incident", [Option(i.key, num[i.key]) for i in INCIDENTS])]
    body = core.explorer_body(fid, rows, [panel], {"incident": default}, "all")
    caption = ("The case of one incident, in four steps: what was seen, how it was found, the cause and the fix, each in "
               "its record's words; a teal edge on the fix means the record calls it fixed. Pick an incident by its "
               "number in <a href=\"#fig-incidents\">Figure 1</a>.")
    return Drawn(body, caption, title)


@figure(3, WRONG, "how-found", WRONG_INPUTS)
def how_found(data: core.Data) -> Drawn:
    check_incidents(data)
    num = {i.key: str(n) for n, i in enumerate(INCIDENTS, 1)}
    chips = [Chip(i.key, i.title, i.method, i.title,
                  [("How it was found", i.found), ("When", short(day(i.when))), ("Detail", i.detail[1])],
                  style=STATE_STYLE[i.state], kicker=dict(METHODS)[i.method], number=num[i.key]) for i in INCIDENTS]
    groups = [(k, lab) for k, lab in METHODS if any(i.method == k for i in INCIDENTS)]
    b = Board("fig-how-found", "How each incident was found",
              "; ".join(f"{lab}: " + ", ".join(i.title for i in INCIDENTS if i.method == k) for k, lab in groups) + ".",
              groups, chips, "picture", pick_key="incident", pick_label="Incident", columns_wide=4,
              legend=state_legend, side_w=380, columns_side=2, legend_across=True)
    caption = ("The incidents of <a href=\"#fig-incidents\">Figure 1</a>, with the same numbers, by how each was found. "
               "Click one, or pick its number, to read how and when.")
    return Drawn(board_body(b), caption, "How each incident was found")


@figure(4, WRONG, "where-it-stands", WRONG_INPUTS)
def wrong_states(data: core.Data) -> Drawn:
    check_incidents(data)
    num = {i.key: str(n) for n, i in enumerate(INCIDENTS, 1)}
    chips = [Chip(i.key, i.title, i.state, i.title,
                  [("Where it stands", dict(STATES)[i.state]), ("The fix", i.fix), ("Record", i.record),
                   ("Detail", i.detail[1])],
                  style=STATE_STYLE[i.state], kicker=dict(STATES)[i.state], number=num[i.key]) for i in INCIDENTS]
    b = Board("fig-where-it-stands", "Where each incident stands",
              "; ".join(f"{lab}: " + ", ".join(i.title for i in INCIDENTS if i.state == k) for k, lab in STATES) + ".",
              STATES, chips, "usb", pick_key="incident", pick_label="Incident", columns_wide=4,
              side_w=380, columns_side=2)
    assert all(any(i.state == k for i in INCIDENTS) for k, _l in STATES)
    caption = ("The same incidents by where they stand, each group in words its records use: fixed, taken out of the "
               "training data, scored from the notes instead, not proven, fixed and back again, not fixed, or no fix in "
               "the records. Pick one to read the fix, or why there is none. The rig's incidents are drawn by date in "
               "<a href=\"task-and-rig.html#fig-incidents\">Figure 4 of Task and rig</a>, and the problems of the code in "
               "<a href=\"how-to.html#fig-problems\">Figure 10 of How to</a>.")
    return Drawn(board_body(b), caption, "Where each incident stands")


# ══ Who decided what, and why: one strip per subject ═══════════════════════════════════════
DECISIONS_PAGE = overview.DECISIONS_PAGE
SUBJECT_FIG = {"scoring": 2, "data": 3, "models": 4, "next": 5, "site": 6, "names": 7}
SUBJECT_SIDE = {"scoring": 540, "data": 500, "models": 580, "next": 580, "site": 460, "names": 580}  # the card beside
WORDS_ROW = Row("words", "Their words", [Option("kept", "kept", default=True), Option("none", "not recorded", default=True)],
                multi=True)
WEAK_ROW = Row("weak", "Weakness", [Option("kept", "recorded", default=True), Option("none", "not recorded", default=True)],
               multi=True)


def multi_rows(ds) -> list[Row]:
    """The on/off rows, each with the values its subject's decisions have; a row with one value is left out."""
    out = []
    for row, has in ((WORDS_ROW, lambda d: bool(d.words)), (WEAK_ROW, lambda d: bool(d.weakness))):
        present = {"kept" if has(d) else "none" for d in ds}
        opts = [o for o in row.options if o.value in present]
        if len(opts) > 1:
            out.append(Row(row.key, row.label, opts, multi=True))
    return out


def subject_figure(subject: str, number: int):
    name = f"decided-{subject}"

    @figure(number, "overview/decisions", name, overview.DECISION_SOURCES)
    def draw(data: core.Data) -> Drawn:
        ds = [d for d in overview.DECISIONS if d.subject == subject]
        for d in ds:
            says(data, d.source, d.phrase)
            for w in d.words:
                says(data, d.source, w)
        whos = list(dict.fromkeys(d.who for d in ds))
        lanes = [(w, w[0].upper() + w[1:]) for w in whos]
        dots = []
        for i, d in enumerate(ds, 1):
            words = " ".join(f"“{w}”" for w in d.words) if d.words else "not recorded"
            dots.append(Dot(f"d{i}", d.who, day(d.date), d.title,
                            [("Decided by", d.who), ("Decision", d.detail), ("In their words", words),
                             ("Known weakness", d.weakness or "not recorded"), ("Record", d.where)],
                            style="solid" if d.words else "hollow",
                            layers={k: v for k, v in (("words", "kept" if d.words else "none"),
                                                      ("weak", "kept" if d.weakness else "none"))
                                    if k in {r.key for r in multi_rows(ds)}},
                            kicker=f"{short(day(d.date))} 2026 · {overview.SUBJECTS[subject]}"))
        first = min(day(d.date) for d in ds)
        start = day("2026-11-01") if first >= day("2026-11-01") else first
        st = Strip(f"fig-{name}", f"The decisions about {overview.SUBJECTS[subject].lower()}, by date",
                   f"{len(ds)} decisions on a day axis from 1 November to 14 December 2026: " +
                   "; ".join(f"{short(day(d.date))}, {d.title} ({d.who})" for d in ds) + ".",
                   lanes, dots, start, day("2026-12-14"),
                   [day(x) for x in ("2026-11-01", "2026-11-15", "2026-12-01", "2026-12-14")],
                   [day(x) for x in ("2026-11-01", "2026-11-24", "2026-12-14")], "d1", pick_key="decision",
                   pick_label="Decision", multi=multi_rows(ds), lane_w=300, side_w=SUBJECT_SIDE[subject],
                   ticks_side=[day(x) for x in ("2026-11-01", "2026-11-15", "2026-12-01")],
                   lane_w_side=200,
                   legend=Legend([(badge_swatch(ACCENT), "their words kept", "words kept"),
                                  (badge_swatch(ACCENT, "hollow"), "no words recorded", "no words")]))
        caption = (f"The {len(ds)} decisions of this chapter on one axis, a lane for each who decided, numbered in the "
                   "order of the cards below; a dot is filled where the record keeps the words the decision was made in.")
        return Drawn(strip_body(st), caption, st.title)
    return draw


for _subject, _number in SUBJECT_FIG.items():
    subject_figure(_subject, _number)


# The Decisions page's sentences that count the cards of a chapter.
def _subject_count(subject: str):
    return lambda data: (len([d for d in overview.DECISIONS if d.subject == subject]),)


for _subject in SUBJECT_FIG:
    core.claim(DECISIONS_PAGE, f"puts this chapter's {{}} decisions on one axis", [])(_subject_count(_subject))


@core.claim(DECISIONS_PAGE, "in two lanes: {} by the project owner on 28 November", [])
def _owner_count(data):
    ds = [d for d in overview.DECISIONS if d.subject == "site" and d.who == "the project owner"]
    assert {d.date for d in ds} == {"2026-11-28"}
    return (len(ds),)


@core.claim(DECISIONS_PAGE, "{} on 23 and 24 November, while the scoring was built", [])
def _scoring_early(data):
    return (sum(1 for d in overview.DECISIONS if d.subject == "scoring" and d.date in ("2026-11-23", "2026-11-24")),)


# ══ What every name means: the Glossary's figures ══════════════════════════════════════════
GLOSS = "overview/glossary"


def glossary_rows(data: core.Data, label: str) -> dict[str, list[str]]:
    """The rows of one table of the Glossary page, by its aria-label: the row's term, then its cells as plain text.

    The Glossary's tables are the page's own words, each row linking the record that defines it; a figure that draws a
    term reads it here, so the figure and the table cannot say different things."""
    text = data.text(GLOSSARY_PAGE)
    part = text.split(f'aria-label="{label}"', 1)[1].split("</table>", 1)[0]
    out = {}
    for tr in re.findall(r"<tr><th scope=\"row\">(.*?)</th>(.*?)</tr>", part, flags=re.S):
        cells = [plain_html(c) for c in re.findall(r"<td>(.*?)</td>", tr[1], flags=re.S)]
        out[plain_html(tr[0])] = cells
    assert out, f"no table {label} on the Glossary page"
    return out


def plain_html(fragment: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", fragment)).strip()


def term_chip(data, table, key, term, group, label=None, kicker=""):
    rows = glossary_rows(data, table)
    assert term in rows, f"{term} is not in the Glossary's table {table}"
    cells = rows[term]
    return Chip(key, label or term, group, term, [("Meaning", cells[0]), ("Defined in", cells[-1])], kicker=kicker)


# ── 1. A command, part by part ─────────────────────────────────────────────────────────────
@figure(1, GLOSS, "command-parts", ["october.json", GLOSSARY_PAGE, RIG, EVALUATION, DEMOS])
def command_parts(data: core.Data) -> Drawn:
    import task_rig
    o = data.json("october.json")["coverage"]
    pools = o["pools"]
    sentence = task_rig.canonical("R3", "L6")
    assert sentence == "Move the vial from position 3 of the right rack to slot 6 of the left rack." == o["wordings"]["example"][0]
    says(data, RIG, "usually types `/go <source> <destination>` to start a rollout")
    says(data, EVALUATION, "From 21 October a short code (\"R3 L1\") expands to the exact training wording")
    says(data, DEMOS, "The published `vial-sort-slots-220` words every command as one sentence per move")
    says(data, DEMOS, "Slot 6 has \"the last slot\" in place of \"spot 6\".")
    one = "In the 220 and every training copy: this form only, one sentence per move."
    slot_forms = ", ".join(f"“{f}”" for f in pools["slot"]["3"])
    parts = [
        ("code", "/go R3 L6", "typed", "What the operator types at the robot",
         [("What it is", "The short code of the move: R3, slot 3 of the right rack, then L6, slot 6 of the left rack."),
          ("What it becomes", "Since 21 October the code expands to the exact training wording, the sentence below."),
          ("Defined in", "Evaluation record, how a rollout is run")]),
        ("verb", "Move", "sentence", "The verb",
         [("In the 100", f"Drawn from {len(pools['verb'])} verbs: " + ", ".join(pools["verb"]) + "."), ("Since", one)]),
        ("object", "the vial", "sentence", "The object",
         [("In the 100", f"Drawn from {len(pools['object'])} names: " + ", ".join(pools["object"]) + "."), ("Since", one)]),
        ("src", "from position 3", "sentence", "The source slot",
         [("What it is", "The slot the vial starts in, by its number, 1 nearest the arm; never by colour."),
          ("In the 100", f"Each slot written {pools['slot_count']} ways, for slot 3: {slot_forms}; slot 6 has “the last "
                         "slot” in place of “spot 6”."), ("Since", one)]),
        ("srcrack", "of the right rack", "sentence", "The source rack",
         [("In the 100", f"Each rack written {len(pools['rack']['right'])} ways: " +
           ", ".join(pools["rack"]["right"]) + "."), ("Since", one)]),
        ("dst", "to slot 6", "sentence", "The destination: a slot, or the bin",
         [("What it is", "The slot the vial must end in, or the bin; slots 2, 4 and 5 are never a destination in the "
                         "demonstrations."),
          ("In the 100", f"The bin written {len(pools['bin'])} ways: " + ", ".join(pools["bin"]) + "."), ("Since", one)]),
        ("dstrack", "of the left rack.", "sentence", "The destination rack",
         [("In the 100", f"As the source rack: {len(pools['rack']['left'])} forms each."), ("Since", one)]),
    ]
    fid = "fig-command-parts"
    title = "A command, part by part"
    default = "src"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        mid = f"{sid}-arrow"
        body = [f'<defs><marker id="{mid}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" '
                f'orient="auto"><path d="M0 0L10 5L0 10z" fill="{SUB}"/></marker></defs>']
        y = pad
        body.append(t(pad, y + s, "Typed at the robot", s, SUB))
        y += s * 1.6
        h = s * 2.2
        x = pad
        pos = {}
        code = parts[0]
        w = len(code[1]) * s * 0.66 + s * 1.6
        pos["code"] = (x, y, w, h)
        y += h + s * 0.4
        body.append(f'<path d="M{pad + w / 2:.1f} {y:.1f}L{pad + w / 2:.1f} {y + s * 1.2:.1f}" stroke="{SUB}" '
                    f'stroke-width="2" marker-end="url(#{mid})"/>')
        body.append(t(pad + w / 2 + s * 0.6, y + s * 0.95, "expands to", s, SUB))
        y += s * 1.8
        body.append(t(pad, y + s, "The command the model reads", s, SUB))
        y += s * 1.6
        x = pad
        for key, text, _g, _t, _r in parts[1:]:
            w = core.text_width(text, s) + s * 1.4
            if x + w > size.w - pad:
                x = pad
                y += h + s * 0.6
            pos[key] = (x, y, w, h)
            x += w + s * 0.5
        y += h
        for key, text, group, head, rows_ in parts:
            bx, by, bw, bh = pos[key]
            marks = rect(bx, by, bw, bh, BG, ACCENT if key == "code" else LINE, 1.5, rx=8)
            marks += t(bx + bw / 2, by + bh * 0.66, text, s, INK, "middle", mono=key == "code")
            body.append(core.clickable(f"<title>{esc(head)}</title>{marks}", {"part": key}, f"Show {head.lower()}"))
            body.append(core.layer("part", key, ring(bx, by, bw, bh, 8), key == default))
        body.append(core.schematic(size))
        y += s * 1.0
        body.append(line(pad, y, size.w - pad, y, LINE, 1))
        y += s * 0.8
        bottom = y
        for key, text, group, head, rows_ in parts:
            m, yb = card(pad, y, size.w - 2 * pad, f"{head}: “{text.rstrip('.')}”", rows_, size)
            body.append(core.layer("part", key, m, key == default))
            bottom = max(bottom, yb)
        desc = (f"The code /go R3 L6, typed at the robot, expands to the command “{sentence}”, drawn as its parts: the "
                "verb, the object, the source slot, the source rack, the destination slot and the destination rack.")
        return core.svg(sid, size, bottom + pad * 0.8, title, desc, body)

    panel = Panel("all", title, draw(WIDE), draw(PHONE))
    rows = [Row("part", "Part", [Option(k, txt.rstrip(".")) for k, txt, *_ in parts])]
    body = core.explorer_body(fid, rows, [panel], {"part": default}, "all")
    caption = ("One command, the move R3 → L6, as the operator types it and as the model reads it, from "
               "<code>wordings</code> and <code>pools</code> in <code>src/data/october.json</code> and the one sentence "
               "per move of the training copies. Click a part, or pick it above, to read what it is and how the first "
               "100 demonstrations wrote it. Any other move's command is <a href=\"task-and-rig.html#fig-command-builder\">"
               "Figure 9 of Task and rig</a>.")
    return Drawn(body, caption, title)


# ── 2. A run holds sessions; a session holds takes ─────────────────────────────────────────
@figure(2, GLOSS, "run-session-take", [GLOSSARY_PAGE])
def run_session_take(data: core.Data) -> Drawn:
    table = "Terms of the task"
    terms = [("run", "Run"), ("checkpoint", "Checkpoint"), ("mode", "Sync mode"), ("session", "Session"),
             ("take", "Take"), ("rollout", "Rollout")]
    gl = glossary_rows(data, table)
    for _k, term in terms:
        assert term in gl, term
    fid = "fig-run-session-take"
    title = "A run, its sessions, their takes and rollouts"
    default = "take"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        boxes = {}
        y = pad + s * 1.2
        rx0, rw = pad, size.w - 2 * pad
        # Header of the run: its name, then the checkpoint and the mode as their own marks.
        hy = y + s * 1.7
        boxes["run_label"] = (rx0 + s * 0.8, hy, "Run")
        nx = rx0 + s * 0.8 + core.text_width("Run:", s, weight=650) + s * 0.6
        chips = [("model", "Isaac 0.5 Expert"), ("checkpoint", "21k"), ("mode", "sync")]
        chip_pos = {}
        cx = nx
        cy0 = y + s * 0.55
        for key, text in chips:
            w = core.text_width(text, s) + s * 1.2
            if cx + w > rx0 + rw - s * 0.8:
                cx = nx
                cy0 += s * 2.1
            chip_pos[key] = (cx, cy0, w, s * 1.6, text)
            cx += w + s * 0.5
        top_h = cy0 + s * 1.6 - y + s * 0.6
        sess_y = y + top_h + s * 0.2
        n_sess = 2
        if wide:
            sw = (rw - s * 1.6 - s * 1.2) / n_sess
            sess_xy = [(rx0 + s * 0.8 + i * (sw + s * 1.2), sess_y) for i in range(n_sess)]
        else:
            sw = rw - s * 1.6
            sess_xy = [(rx0 + s * 0.8, sess_y)]
        takes = [[("restart", "take 1"), ("rollout", "take 2"), ("rollout", "take 3")],
                 [("rollout", "take 1"), ("restart", "take 2"), ("rollout", "take 3")]]
        th = s * 3.1
        sess_boxes = []
        yy = sess_y
        for i in range(n_sess):
            if wide:
                sx, sy = sess_xy[i]
            else:
                sx, sy = rx0 + s * 0.8, yy
            sh = s * 2.4 + th + s * 0.8
            sess_boxes.append((sx, sy, sw, sh, i))
            yy = sy + sh + s * 0.8
        run_h = (max(b[1] + b[3] for b in sess_boxes) - y) + s * 0.8
        body.append(core.clickable("<title>Run</title>" + rect(rx0, y, rw, run_h, BG, LINE, 1.8, rx=12) +
                                   t(rx0 + s * 0.8, hy, "Run:", s, INK, weight=650), {"term": "run"}, "Show Run"))
        body.append(core.layer("term", "run", ring(rx0, y, rw, run_h, 12), default == "run"))
        for key, (bx, by, bw, bh, text) in chip_pos.items():
            if key == "model":
                body.append(t(bx, by + bh * 0.72, text, s, INK))
                continue
            marks = rect(bx, by, bw, bh, PANEL, ACCENT, 1.5, rx=6) + t(bx + bw / 2, by + bh * 0.72, text, s, INK, "middle",
                                                                        mono=True)
            body.append(core.clickable(f"<title>{esc(dict(terms)[key])}</title>{marks}", {"term": key},
                                       f"Show {dict(terms)[key]}"))
            body.append(core.layer("term", key, ring(bx, by, bw, bh, 6), default == key))
        for sx, sy, sw_, sh, i in sess_boxes:
            body.append(core.clickable("<title>Session</title>" + rect(sx, sy, sw_, sh, PANEL, LINE, 1.5, rx=10) +
                                       t(sx + s * 0.7, sy + s * 1.5, f"Session {i + 1}", s, INK, weight=600),
                                       {"term": "session"}, "Show Session"))
            body.append(core.layer("term", "session", ring(sx, sy, sw_, sh, 10), default == "session"))
            tw = (sw_ - s * 1.4 - s * 0.6 * 2) / 3
            for j, (kind, text) in enumerate(takes[i]):
                tx, ty = sx + s * 0.7 + j * (tw + s * 0.6), sy + s * 2.4
                solid = kind == "rollout"
                marks = rect(tx, ty, tw, th, ACCENT if solid else BG, ACCENT, 1.5, rx=8,
                             extra="" if solid else ' stroke-dasharray="5 3"')
                marks += t(tx + tw / 2, ty + s * 1.3, text, s, BG if solid else INK, "middle", 600)
                marks += t(tx + tw / 2, ty + s * 2.5, "rollout" if solid else "restart", s * 0.92, BG if solid else SUB,
                           "middle")
                key = "rollout" if solid else "take"
                body.append(core.clickable(f"<title>{esc(text)}: {'rollout' if solid else 'restart'}</title>{marks}",
                                           {"term": key}, f"Show {'Rollout' if solid else 'Take'}"))
                body.append(core.layer("term", key, ring(tx, ty, tw, th, 8), default == key))
        y = y + run_h + s * 0.8
        legend, y2 = Legend([(lambda x, b, ss: rect(x, b - ss * 0.85, ss * 1.2, ss * 0.95, ACCENT, rx=2), "a rollout: scored"),
                             (lambda x, b, ss: rect(x, b - ss * 0.85, ss * 1.2, ss * 0.95, BG, ACCENT, 1.5, rx=2,
                                                    extra=' stroke-dasharray="4 2"'), "a restart: left out")]).draw(size, y)
        body.append(legend)
        y = y2 + s * 0.4
        body.append(core.schematic(size))
        body.append(line(pad, y, size.w - pad, y, LINE, 1))
        y += s * 0.8
        bottom = y
        for key, term in terms:
            m, yb = card(pad, y, size.w - 2 * pad, term, [("Meaning", gl[term][0]), ("Defined in", gl[term][-1])], size)
            body.append(core.layer("term", key, m, key == default))
            bottom = max(bottom, yb)
        desc = ("A run, one model at one checkpoint in one mode such as Isaac 0.5 Expert at 21k in sync mode, holds "
                "sessions; each session holds takes. The last take of a noted move is its rollout and counts; an earlier "
                "one is a restart and is left out. The numbers of sessions and takes are illustrative.")
        return core.svg(sid, size, bottom + pad * 0.8, title, desc, body)

    panel = Panel("all", title, draw(WIDE), draw(PHONE))
    rows = [Row("term", "Term", [Option(k, term) for k, term in terms])]
    body = core.explorer_body(fid, rows, [panel], {"term": default}, "all")
    caption = ("How the words of a test nest, as a schematic: the numbers of sessions and takes are made up to show the "
               "nesting, not counted. Click a box, or pick a term, to read its meaning as the table below gives it, with "
               "the record that defines it.")
    return Drawn(body, caption, title)


# ── 4. Five cameras: the page's name against the recording's key ───────────────────────────
@figure(4, GLOSS, "camera-names", ["registry.json", GLOSSARY_PAGE, CONVENTIONS])
def camera_names(data: core.Data) -> Drawn:
    gl = glossary_rows(data, "The five cameras")
    reg = data.json("registry.json")
    assert reg["cameras"] == ["top_down", "left_top", "left_bottom", "right", "wrist"]
    says(data, CONVENTIONS, "| Overhead, Across the table, Near table level, From the side, On the gripper |")
    cams = []
    for name, cells in gl.items():
        key, where = cells[0], cells[1]
        models = [m["name"] for m in reg["models"] if key in (m.get("cams") or [])]
        cams.append((key, name, where, models))
    assert [c[0] for c in cams][:5] == reg["cameras"]
    for key in ("top_down", "wrist"):   # the page: "feed every model but Sweet Corn"
        assert [m["name"] for m in reg["models"] if key not in (m.get("cams") or [])] == ["Sweet Corn"], key
    assert not any("rs_depth" in (m.get("cams") or []) for m in reg["models"])
    fid = "fig-camera-names"
    title = "Each camera's name on the pages and its key in the recordings"
    default = "left_top"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        y = pad
        lx = pad
        kx = size.w * (0.55 if wide else 0.56)
        body.append(t(lx, y + s, "On the pages", s, SUB, weight=600))
        body.append(t(kx, y + s, "In the recordings", s, SUB, weight=600))
        y += s * 1.9
        h = s * 2.2
        for key, name, _where, _m in cams:
            nm = name if name != "(no page name)" else "no page name"
            nw = core.text_width(nm, s) + s * 1.2
            kw = core.text_width(key, s, mono=True) * 1.02 + s * 1.2
            marks = rect(lx - 6, y - 3, size.w - 2 * pad + 12, h + 6, "transparent")
            marks += rect(lx, y, nw, h, BG, LINE if name != "(no page name)" else DIM, 1.5, rx=8,
                          extra="" if name != "(no page name)" else ' stroke-dasharray="4 3"')
            marks += t(lx + s * 0.6, y + h * 0.68, nm, s, INK if name != "(no page name)" else SUB)
            marks += line(lx + nw + 6, y + h / 2, kx - 6, y + h / 2, SUB, 1.5, ' stroke-dasharray="3 3"')
            marks += rect(kx, y, kw, h, PANEL, ACCENT, 1.5, rx=8)
            marks += t(kx + s * 0.6, y + h * 0.68, key, s, INK, mono=True)
            body.append(core.clickable(f"<title>{esc(nm)}: {esc(key)}</title>{marks}", {"camera": key},
                                       f"Show the camera {key}"))
            body.append(core.layer("camera", key, ring(lx - 6, y - 3, size.w - 2 * pad + 12, h + 6, 8), key == default))
            y += h + s * 0.7
        body.append(line(pad, y, size.w - pad, y, LINE, 1))
        y += s * 0.8
        bottom = y
        for key, name, where, models in cams:
            seen = ", ".join(models) if models else "no model"
            m, yb = card(pad, y, size.w - 2 * pad, f"{name if name != '(no page name)' else 'No page name'}: {key}",
                         [("Where and what", where), (f"Read by {len(models)} model{'s' if len(models) != 1 else ''}", seen)],
                         size)
            body.append(core.layer("camera", key, m, key == default))
            bottom = max(bottom, yb)
        desc = "; ".join(f"{name}: {key}, read by {len(models)} models" for key, name, _w, models in cams) + "."
        return core.svg(sid, size, bottom + pad * 0.8, title, desc, body)

    panel = Panel("all", title, draw(WIDE), draw(PHONE))
    rows = [Row("camera", "Camera", [Option(k, k) for k, *_ in cams])]
    body = core.explorer_body(fid, rows, [panel], {"camera": default}, "all")
    caption = ("The cameras of the table below, the page's name against the recording's key, with the models that read "
               "each, from <code>cams</code> of each model in <code>src/data/registry.json</code>. Click a row, or pick a "
               "key, to read where the camera sits and which models see it. Which model sees which camera, all at once, is "
               "<a href=\"task-and-rig.html#fig-camera-matrix\">Figure 7 of Task and rig</a>.")
    return Drawn(body, caption, title)


# ── 5, 6, 8, 9. Boards of terms ────────────────────────────────────────────────────────────
def term_board(data, fid, title, table, groups, picks, default, caption, side_w=420, columns_side=3):
    chips = []
    for key, term, group, label in picks:
        c = term_chip(data, table, key, term, group, label, kicker=dict(groups)[group])
        chips.append(c)
    b = Board(fid, title, "; ".join(f"{lab}: " + ", ".join(c.title for c in chips if c.group == g) for g, lab in groups) +
              ".", groups, chips, default, pick_key="term", pick_label="Term", columns_wide=min(len(groups), 3),
              side_w=side_w, columns_side=columns_side)
    return Drawn(board_body(b), caption, title)


@figure(5, GLOSS, "scoring-terms", [GLOSSARY_PAGE])
def scoring_terms(data: core.Data) -> Drawn:
    groups = [("end", "How a rollout ends"), ("numbers", "A run's numbers"), ("who", "Who reads the outcome"),
              ("tests", "Tests that are not the score")]
    picks = [("placed", "In the asked slot", "end", None), ("carried", "Picked up, not in the asked slot", "end", None),
             ("nograsp", "Never picked it up", "end", None), ("missed", "Missed drop", "end", None),
             ("n", "n", "numbers", "n, the count"), ("score", "Score", "numbers", None), ("pass", "Pass", "numbers", None),
             ("weak", "Weak slot", "numbers", None), ("scorer", "Scorer", "who", None), ("eye", "Eye check", "who", None),
             ("gate", "12-move gate", "tests", None), ("offline", "Offline gate, offline probes", "tests", None)]
    return term_board(data, "fig-scoring-terms", "The words of testing and scoring, grouped",
                      "Terms of testing and scoring", groups, picks, "score",
                      "The words of the table below, grouped by what they describe: how one rollout ends, how a run's "
                      "rollouts are summed up, who reads where the vial ended, and the tests that are not the score. "
                      "Click a term to read its meaning and the record that defines it.")


@figure(6, GLOSS, "set-names", [GLOSSARY_PAGE, "ws220.json"])
def set_names(data: core.Data) -> Drawn:
    gl = glossary_rows(data, "The data sets")
    w = data.json("ws220.json")
    assert w["episodes"] == 220
    groups = [("now", "The current rig"), ("before", "The first campaign")]
    keys = {"The 100": ("hundred", "now"), "The 220": ("w220", "now"), "The 51, the 99": ("contrast", "now"),
            "Set aside for the offline check": ("aside", "now"), "Earlier sets": ("earlier", "before")}
    chips = []
    for name, cells in gl.items():
        key, group = keys[name]
        chips.append(Chip(key, name, group, name, [("What it is", cells[0]), ("Other names", cells[1])],
                          kicker=dict(groups)[group]))
    b = Board("fig-set-names", "Each data set with its other names",
              "; ".join(f"{c.title}: {c.rows[0][1]} Other names: {c.rows[1][1]}" for c in chips), groups, chips, "w220",
              pick_key="set", pick_label="Set", columns_wide=2, side_w=500, columns_side=2)
    caption = ("The data sets of the table below, with what each is and the other names it has in the Lab notes, the "
               "data and on the workstation. Pick one to read them side by side. The sets on Hugging Face by upload "
               "day are <a href=\"demonstrations.html#fig-published\">Figure 13 of Demonstrations</a>.")
    return Drawn(board_body(b), caption, "Each data set with its other names")


@figure(8, GLOSS, "model-terms", [GLOSSARY_PAGE])
def model_terms(data: core.Data) -> Drawn:
    groups = [("io", "What goes in and comes out"), ("parts", "The model's parts"), ("train", "How it was trained")]
    picks = [("arms", "Leader arm, follower arm", "io", None), ("state", "action, observation.state", "io", None),
             ("gripper", "Gripper value", "io", None), ("chunk", "Action chunk", "io", None),
             ("paligemma", "PaliGemma", "parts", None), ("expert", "Action expert", "parts", None),
             ("fast", "FAST", "parts", None), ("flow", "Flow matching", "train", None),
             ("full", "Full fine-tune", "train", None), ("lora", "LoRA", "train", None),
             ("ema", "EMA weights", "train", None), ("quantiles", "Quantiles, q01 and q99", "train", None),
             ("operator", "Operator-free start", "train", None)]
    return term_board(data, "fig-model-terms", "The words of how the models work, grouped",
                      "Terms of how the models work", groups, picks, "chunk",
                      "The words of the table below, grouped: what a model reads and writes, its parts, and how it was "
                      "trained. Click a term to read its meaning and the record that defines it. How a model reads and "
                      "writes, step by step, is <a href=\"learning-basics.html\">Learning from demos, the basics</a>.")


@figure(9, GLOSS, "place-terms", [GLOSSARY_PAGE])
def place_terms(data: core.Data) -> Drawn:
    groups = [("machines", "Machines"), ("programs", "Programs"), ("stores", "Where things are kept")]
    picks = [("ws", "The workstation", "machines", None), ("cluster", "The cluster", "machines", None),
             ("thor", "The Jetson Thor", "machines", None), ("launcher", "Launcher", "programs", None),
             ("isaac", "Isaac server", "programs", None), ("quest", "Quest teleoperation", "programs", None),
             ("folder", "The data folder", "stores", None), ("sites", "The two sites", "stores", None)]
    return term_board(data, "fig-place-terms", "The words of where things run, grouped",
                      "Terms of where things run", groups, picks, "ws",
                      "The words of the table below, grouped: the machines, the programs and where the files and the sites "
                      "are. Click a term to read its meaning and the record that defines it. The machines and what runs on "
                      "each are drawn on <a href=\"command-to-motion.html#fig-machines\">Figure 3 of From a typed command "
                      "to arm motion</a>.")


# ── 7. One model, many names ───────────────────────────────────────────────────────────────
@figure(7, GLOSS, "model-names", ["registry.json", MODELS])
def model_names(data: core.Data) -> Drawn:
    import rd_parts
    rec = rd_parts.record_table(data, MODELS, "All models")
    head = rec[0]
    assert head[:4] == ["Name on the website", "Names in the Lab notes and files", "Run id", "Family"]
    col = {h: i for i, h in enumerate(head)}
    reg = {m["run"]: m for m in data.json("registry.json")["models"]}
    groups = [("pi05", "π0.5"), ("isaac", "Isaac 0.5"), ("flux", "FLUX 3 Action")]
    chips = []
    for row in rec[1:]:
        fam_cell = row[col["Family"]]
        if "August" in fam_cell or "planned" in fam_cell or "considered" in fam_cell:
            continue
        fam = "isaac" if fam_cell.startswith("Isaac") else "flux" if fam_cell.startswith("FLUX") else "pi05"
        name = rd_parts.plain(row[0])
        run = rd_parts.plain(row[col["Run id"]])
        m = reg.get(run)
        if m:
            assert m["name"] == name and family_key(m["family"]) == fam, f"{name}: the registry disagrees"
        published = rd_parts.plain(row[col["Published"]]).replace("sari-abdan/", "")
        notes = rd_parts.plain(row[1])
        chips.append(Chip(name.lower().replace(" ", "-").replace(".", ""), name, fam, name,
                          [("On the website", name),
                           ("In the Lab notes and files", notes),
                           ("Run id", run),
                           ("Hugging Face", published + (" (under Sari Abdan's account)" if "vial-sort-" in published
                                                         else "")),
                           ("Family", rd_parts.plain(fam_cell)),
                           ("Started from", rd_parts.plain(row[col["Started from"]]).replace("sari-abdan/", "")),
                           ("Trained on", rd_parts.plain(row[col["Trained on"]]))],
                          color=FAM[fam], kicker=dict(groups)[fam]))
    assert len(chips) == len(reg) + 1, "the models record and the registry list other models"
    b = Board("fig-model-names", "One model, many names",
              "; ".join(f"{c.title}: " + ", ".join(f"{k} {v}" for k, v in c.rows[1:4]) for c in chips), groups, chips,
              "plain-bagel", pick_key="model", pick_label="Model", columns_wide=3, side_w=420, columns_side=1,
              legend=Legend([(badge_swatch(FAM["pi05"]), "π0.5"), (badge_swatch(FAM["isaac"]), "Isaac 0.5"),
                             (badge_swatch(FAM["flux"]), "FLUX 3 Action")]))
    caption = ("Every trained model with all its names side by side: the website's, the Lab notes' and the files', the "
               "run id the data joins it by and its Hugging Face repository, from the models record's table "
               "(<a href=\"models-record.html#all-models\">all models</a>) checked against "
               "<code>src/data/registry.json</code>. Pick a model to see them together; “A” is Plain Bagel and “B” Mango "
               "Pudding. How the models descend from each other is <a href=\"models.html#fig-family\">Figure 1 of "
               "Models</a>.")
    return Drawn(board_body(b), caption, "One model, many names")


# ══ The sentences of the new pages that count what their figures draw ══════════════════════
WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten",
         11: "eleven", 12: "twelve", 13: "thirteen"}
STANDS_PAGE = "docs/topics/overview/where-it-stands/index.md"
TRIED_PAGE = "docs/topics/overview/what-was-tried/index.md"
WRONG_PAGE = "docs/topics/overview/what-went-wrong/index.md"


def cap(n: int) -> str:
    return WORDS[n][0].upper() + WORDS[n][1:]


@core.claim(STANDS_PAGE, "{} pieces of work are owed", [])
def _owed(data):
    part = data.text(OPEN).split("## Work owed", 1)[1]
    n = sum(1 for ln in part.splitlines() if ln.startswith("- "))
    assert n == sum(1 for o in OWED if o.lane == "owed"), "open work and the figure list other lines"
    return (cap(n),)


@core.claim(TRIED_PAGE, "{} attempts worked, {} partly and {} did not", [])
def _outcomes(data):
    return tuple((cap if i == 0 else WORDS.get)(sum(1 for a in ATTEMPTS if a.outcome == k))
                 for i, (k, _l, _s) in enumerate(OUTCOMES))


@core.claim(TRIED_PAGE, "{} attempts from late September to 7 December", [])
def _attempt_count(data):
    return (cap(len(ATTEMPTS)),)


@core.claim(WRONG_PAGE, "{} incidents from 7 October to 13 December", [])
def _incident_count(data):
    days = sorted(day(i.when) for i in INCIDENTS)
    assert (days[0], days[-1]) == (day("2026-10-07"), day("2026-12-13"))
    return (cap(len(INCIDENTS)),)


@core.claim(WRONG_PAGE, "{} are fixed and {} were taken out of the training data; {} have no fix that held", [])
def _incident_states(data):
    n = {k: sum(1 for i in INCIDENTS if i.state == k) for k, _l in STATES}
    assert n["unproven"] == 1 and n["notes"] == 1 and n["back"] == 1
    return cap(n["fixed"]), WORDS[n["out"]], WORDS[n["back"] + n["notfixed"] + n["nofix"]]


@core.claim(STANDS_PAGE, "{} demonstrations, {} models, {} runs on the arm and {} scored rollouts", [])
def _stands_numbers(data):
    r = data.json("results.json")
    return (data.json("ws220.json")["episodes"], len(data.json("registry.json")["models"]), len(r["rows"]), r["total"])


@core.claim(STANDS_PAGE, "The best score is Isaac 0.5 Expert's {}", [])
def _stands_best(data):
    best = max(data.json("results.json")["rows"], key=lambda x: score_of(x)["total"] or 0)
    assert best["model"] == "isaac-expert"
    return (core.pct(score_of(best)["total"]),)


# ── Decisions, 8. Where the records keep no words or no weakness ───────────────────────────
@figure(8, "overview/decisions", "decided-gaps", overview.DECISION_SOURCES)
def decided_gaps(data: core.Data) -> Drawn:
    subjects = list(overview.SUBJECTS.items())
    fid = "fig-decided-gaps"
    title = "Which decisions keep the owner's words and a known weakness, by subject"
    default = "site"
    per = {k: [d for d in overview.DECISIONS if d.subject == k] for k, _n in subjects}

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"{fid}-{size.variant}"
        body = []
        if wide:   # the headings of the two sets say what a filled square means; the caption says the rest
            y = pad - s * 0.2
        else:
            leg, y = Legend([(lambda x, b, ss: rect(x, b - ss * 0.8, ss * 1.2, ss * 0.8, ACCENT, rx=2), "kept or recorded",
                              "kept"),
                             (lambda x, b, ss: rect(x, b - ss * 0.8, ss * 1.2, ss * 0.8, BG, DIM, 1.4, rx=2,
                                                    extra=' stroke-dasharray="3 3"'), "not recorded")]).draw(size, pad)
            body.append(leg)
            y += s * 0.8
        name_w = 330 if wide else 0
        x0 = pad + name_w
        x1 = size.w - pad
        most = max(len(v) for v in per.values())
        cell = (x1 - x0) / most
        if wide:
            # The two rows of a subject stand side by side, under their headings, so each subject takes one line.
            hgap = s * 1.4
            half = (x1 - x0 - hgap) / 2
            cell = (half - s * 4.2) / most
            starts = {"words": x0, "weak": x0 + half + hgap}
            body.append(t(starts["words"], y + s, "Their words", s, SUB, weight=600))
            body.append(t(starts["weak"], y + s, "Known weakness", s, SUB, weight=600))
            y += s * 1.7
            for key, name in subjects:
                ds = per[key]
                top = y
                rows_ = []
                for layer_key, label, has in (("words", "their words", lambda d: bool(d.words)),
                                              ("weak", "known weakness", lambda d: bool(d.weakness))):
                    xs0 = starts[layer_key]
                    marks = ""
                    for i, d in enumerate(ds):
                        x = xs0 + i * cell
                        if has(d):
                            marks += rect(x + 1.5, y + 2, cell - 3, s * 0.9, ACCENT, rx=2)
                        else:
                            marks += rect(x + 1.5, y + 2, cell - 3, s * 0.9, BG, DIM, 1.4, rx=2,
                                          extra=' stroke-dasharray="3 3"')
                    k = sum(1 for d in ds if has(d))
                    txt = t(xs0 + len(ds) * cell + s * 0.4, y + s * 0.85, f"{k} of {len(ds)}", s * 0.92, SUB, mono=True)
                    rows_.append(core.layer("show", layer_key, f"<g><title>{esc(name)}: {label}, {k} of {len(ds)}</title>"
                                                             f"{marks}{txt}</g>", True))
                y += s * 1.25
                body.append(t(pad, top + s * 0.85, name, s, INK))
                hit = rect(pad - 6, top - 5, size.w - 2 * pad + 12, y - top + 6, "transparent")
                body.append(core.clickable(f"<title>{esc(name)}</title>{hit}" + "".join(rows_), {"subject": key},
                                           f"Show the gaps of {name}"))
                body.append(core.layer("subject", key, ring(pad - 6, top - 5, size.w - 2 * pad + 12, y - top + 6, 6),
                                       key == default))
                y += s * 0.75
        for key, name in ([] if wide else subjects):
            ds = per[key]
            top = y
            if not wide:
                body.append(t(pad, y + s, name, s, INK))
                y += s * 1.4
            rows_ = []
            for layer_key, label, has in (("words", "their words", lambda d: bool(d.words)),
                                          ("weak", "known weakness", lambda d: bool(d.weakness))):
                marks = ""
                for i, d in enumerate(ds):
                    x = x0 + i * cell
                    if has(d):
                        marks += rect(x + 1.5, y + 2, cell - 3, s * 0.9, ACCENT, rx=2)
                    else:
                        marks += rect(x + 1.5, y + 2, cell - 3, s * 0.9, BG, DIM, 1.4, rx=2, extra=' stroke-dasharray="3 3"')
                k = sum(1 for d in ds if has(d))
                txt = t(x0 + len(ds) * cell + s * 0.4, y + s * 0.85, f"{k} of {len(ds)}", s * 0.92, SUB, mono=True) \
                    if len(ds) * cell + s * 4.5 < x1 - x0 else ""
                rows_.append(core.layer("show", layer_key, f"<g><title>{esc(name)}: {label}, {k} of {len(ds)}</title>"
                                                         f"{marks}{txt}</g>", True))
                y += s * 1.25
            if wide:
                body.append(t(pad, top + s * 1.45, name, s, INK))
            hit = rect(pad - 6, top - 4, size.w - 2 * pad + 12, y - top + 4, "transparent")
            body.append(core.clickable(f"<title>{esc(name)}</title>{hit}" + "".join(rows_), {"subject": key},
                                       f"Show the gaps of {name}"))
            body.append(core.layer("subject", key, ring(pad - 6, top - 4, size.w - 2 * pad + 12, y - top + 4, 6),
                                   key == default))
            y += s * 0.8
        body.append(line(pad, y, size.w - pad, y, LINE, 1))
        y += s * 0.8
        bottom = y
        for key, name in subjects:
            ds = per[key]
            no_words = [d.title for d in ds if not d.words]
            no_weak = [d.title for d in ds if not d.weakness]
            m, yb = card(pad, y, size.w - 2 * pad, f"{name}: {len(ds)} decisions",
                         [("No words recorded", "; ".join(no_words) if no_words else "none: every one keeps them"),
                          ("No weakness recorded", "; ".join(no_weak) if no_weak else "none: every one has one")], size)
            body.append(core.layer("subject", key, m, key == default))
            bottom = max(bottom, yb)
        desc = "; ".join(f"{name}: words kept in {sum(1 for d in per[k] if d.words)} of {len(per[k])}, a weakness recorded "
                         f"in {sum(1 for d in per[k] if d.weakness)}" for k, name in subjects) + "."
        return core.svg(sid, size, bottom + pad * 0.8, title, desc, body)

    panel = Panel("all", title, draw(WIDE), draw(PHONE))
    rows = [Row("show", "Show", [Option("words", "their words", default=True),
                                 Option("weak", "known weakness", default=True)], multi=True),
            Row("subject", "Subject", [Option(k, n.split(",")[0].split(" and ")[0]) for k, n in subjects])]
    body = core.explorer_body(fid, rows, [panel], {"subject": default}, "all")
    caption = ("The cards of this page, one square each, by subject, twice: filled under <i>Their words</i> where the "
               "record keeps the words the decision was made in, under <i>Known weakness</i> where it records one, dashed "
               "where it does not (on a phone, the first row and the second). <i>Show</i> turns either set off; click a subject, or pick it, to list the "
               "decisions without them.")
    return Drawn(body, caption, title)


# ── Glossary, 11. Old names and the term that replaced them ────────────────────────────────
@figure(11, GLOSS, "old-names", [CONVENTIONS])
def old_names(data: core.Data) -> Drawn:
    import rd_parts
    text = data.text(CONVENTIONS)
    part = text.split("### One meaning, several names", 1)[1]
    rows = []
    for ln in part.splitlines():
        if ln.startswith("| ") and not ln.startswith("| Term") and not set(ln) <= set("|-: "):
            rows.append([c.strip() for c in ln.strip().strip("|").split("|")])
        elif rows and not ln.startswith("|"):
            break
    assert len(rows) >= 8, "the conventions' table of terms changed"
    scoring = {"Command", "Score", "Picked up the right vial", "In the asked slot", "Picked up, not in the asked slot",
               "Never picked it up"}
    groups = [("words", "Words of the task and the score"), ("things", "Names of cameras, colours and sets")]
    chips = []
    for i, (term, defined, others) in enumerate(rows):
        term_p = rd_parts.plain(term)
        label = term_p if len(term_p) < 40 else term_p.split(",")[0] + ", and the other cameras"
        chips.append(Chip(f"t{i}", label, "words" if term_p in scoring else "things", term_p,
                          [("Other names", rd_parts.plain(others)), ("Defined in", rd_parts.plain(defined))],
                          kicker="The term the pages use"))
    b = Board("fig-old-names", "The term the pages use, and the older names it replaces",
              "; ".join(f"{c.title}: replaces {c.rows[0][1]}" for c in chips) + ".", groups, chips, "t0",
              pick_key="term", pick_label="Term", columns_wide=2, side_w=380, columns_side=1)
    caption = ("Every term the <a href=\"docs.development.conventions.md.html#terms\">development conventions</a> list with "
               "more than one name, for reading an old note: pick one to see the names it replaces and the record that "
               "defines it.")
    return Drawn(board_body(b), caption, "The term the pages use, and the older names it replaces")
