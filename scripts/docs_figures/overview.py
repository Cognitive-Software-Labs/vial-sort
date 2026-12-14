"""Figures of the Overview pages How the project got here (timeline), Who decided what, and why (decisions) and
What every name means (glossary), in docs/topics/overview/<page>/index.md. The other Overview pages' figures, and
the newer figures of Decisions and Glossary, are in overview_pages.py.

These pages only collect and link, so their figures draw facts the records state. A date
that no file of src/data/ holds is drawn from the record that states it, and the script
asserts that the record still says it, word for word (`says`): a figure cannot drift from
its record. Dates that src/data/ holds (the arm-test days of each run, the recording days
of the 220, the upload days of the published sets) are read from the data.
"""
from __future__ import annotations

import datetime as dt
from dataclasses import dataclass, field

import core
import ov_parts
from core import DIM, INK, LINE, SUB, WIDE, Drawn, Legend, Panel, Size
from mt_parts import PHONE  # the 18-unit phone drawing: the chapter reader gives a 390 px phone about 262 px
from core import claim, esc, family_color, figure, hatch, line, rect, t, text_width  # noqa: F401

ALERT, ACCENT = core.P.alert, core.P.accent

EVALUATION = "docs/topics/evaluation/evaluation.md"
MODELS = "docs/topics/models/models.md"
TRAINING = "docs/topics/training/training.md"
RESULTS = "docs/topics/results/results.md"
DEMOS = "docs/topics/demonstrations/demonstrations.md"
RIG = "docs/topics/task-and-rig/task-and-rig.md"
WEBSITE = "docs/topics/website/website.md"
CONVENTIONS = "docs/development/conventions.md"
CONTEXT = "docs/PROJECT_CONTEXT.md"
WORKLOG = "docs/worklog.md"
LABNOTES = "docs/experiments/experiments.md"
ISAAC_NOTE = "docs/experiments/2026-12-04-isaac-5cam-arm-test/isaac-5cam-arm-test.md"
MIGRATION = "docs/topics/code-migration/code-migration.md"
REVIEW = "docs/open/human-review.md"
HISTORY = "lab/history/history.md"

DECISIONS_PAGE = "docs/topics/overview/decisions/index.md"


def says(data: core.Data, path: str, phrase: str) -> None:
    """Stop unless the record at `path` states `phrase` (spaces collapsed)."""
    text = " ".join(data.text(path).split())
    assert " ".join(phrase.split()) in text, f"{path} no longer says “{phrase}”; fix the figure or the page"


def day(s: str) -> dt.date:
    return dt.date.fromisoformat(s)


def ymd(s: str) -> dt.date:
    """A day as src/data/results.json writes it, 20261207."""
    return dt.date(int(s[:4]), int(s[4:6]), int(s[6:]))


def short_day(d: dt.date) -> str:
    return f"{d.day} {d.strftime('%b')}"


# ── The decisions ──────────────────────────────────────────────────────────────────────────
SUBJECT_SHORT = {"scoring": "Scoring", "data": "Data", "models": "Models", "next": "Next", "site": "Site and code",
                 "names": "Names"}   # as the Decisions page's chapters are named in its contents
SUBJECTS = {
    "scoring": "Scoring and evaluation",
    "data": "Data and recording",
    "models": "Models and training",
    "next": "What to try next",
    "site": "Website, documentation and code",
    "names": "Names",
}


@dataclass
class Decision:
    date: str
    subject: str
    who: str
    title: str
    detail: str
    words: tuple[str, ...]      # the owner's words as the record quotes them; () when it quotes none
    weakness: str | None        # the known weakness as the record states it; None when it states none
    source: str                 # the record's repository path
    href: str                   # the record section, as the page links it
    where: str                  # the record section's name, as the page shows it
    phrase: str                 # what the record must still say


# Each card's text is taken from its record; `phrase` is asserted in that record, and every
# quote is asserted both there and on the Decisions page.
DECISIONS = [
    Decision("2026-11-23", "scoring", "Sari Abdan", "The operator's notes are the score of a noted run",
             "Not the scorer that reads the arm.", ("My notes (Recommended)",),
             "The score rests on what one operator typed at the robot; only the eye checks compare notes and video.",
             EVALUATION, "evaluation-record.html#decisions-behind-the-scoring", "Evaluation record, decisions behind the scoring",
             "**The operator's notes are the score of a noted run** (2026-11-23)"),
    Decision("2026-11-24", "scoring", "Sari Abdan", "n is the total",
             "A run's count includes every scored rollout, moves the model never trained on included. A share over part "
             "of the rollouts says which part in a note.", ("just n is always the total",),
             "A run tried more often on held-out slots looks worse than one tried mostly on trained moves, so runs with "
             "different mixes of moves are not directly comparable.",
             EVALUATION, "evaluation-record.html#decisions-behind-the-scoring", "Evaluation record, decisions behind the scoring",
             "**n is the total** (2026-11-24)"),
    Decision("2026-11-24", "scoring", "Sari Abdan", "Three outcome stages, each shown with a labelled clip",
             "Never picked it up; picked up, not in the asked slot; in the asked slot.", ("Yes, 3 outcomes",),
             "“Picked up, not in the asked slot” holds both a drop at the asked slot and a vial put in another slot; "
             "only the notes tell them apart.",
             EVALUATION, "evaluation-record.html#decisions-behind-the-scoring", "Evaluation record, decisions behind the scoring",
             "**Three outcome stages, each shown with a labelled clip** (2026-11-24)"),
    Decision("2026-11-24", "scoring", "Sari Abdan", "A missed drop is a failure",
             "A vial dropped in front of or behind the asked slot fails, like one put in another slot. The code calls it "
             "“the operator's rule, 24 Nov”.",
             ("… i dont care about these drop in front of it in general, those are missed drops, failures!!!!!!",),
             None, EVALUATION, "evaluation-record.html#the-outcome-kinds-and-how-they-map-to-the-stages",
             "Evaluation record, the outcome kinds",
             "the operator's rule, 24 Nov"),
    Decision("2026-11-24", "scoring", "Sari Abdan", "Notes #72 and #75 of Plain Bagel count as wrong slot",
             "Both are scored as a vial put in another slot.", ("Count as wrong slot (Recommended)",),
             "None was recorded when it was decided.",
             EVALUATION, "evaluation-record.html#decisions-behind-the-scoring", "Evaluation record, decisions behind the scoring",
             "**Notes #72 and #75 of Plain Bagel count as wrong slot** (2026-11-24)"),
    Decision("2026-11-24", "scoring", "agreed with the supervisor",
             "The score: the mean of the 12 rack-slot shares; a pass needs 70% and 10 rollouts at every slot",
             "Defined once in src/lib/score.ts, “as agreed with the supervisor on 24 Nov 2026”. The agreement is in Sari "
             "Abdan's chat that evening, where they relayed the supervisor's messages.", (), None,
             EVALUATION, "evaluation-record.html#the-score-of-a-run", "Evaluation record, the score of a run",
             "as agreed with the supervisor on 24 Nov 2026"),
    Decision("2026-11-24", "scoring", "Sari Abdan", "Every recorded session goes to Hugging Face, public, and the website links it",
             "Each session is stored as a LeRobot dataset with the cameras the model saw, one episode per rollout.",
             ("i wam=nted em to be at hugging face!!!!!",),
             "The dataset cards of the Isaac sessions name no model.",
             EVALUATION, "evaluation-record.html#how-a-rollout-is-run", "Evaluation record, how a rollout is run",
             "Sari Abdan's decision of 2026-11-24"),
    Decision("2026-12-04", "scoring", "Sari Abdan", "The 12-move gate follows the rule of 24 Nov too",
             "A missed drop fails the gate as well. Restated, no model passed it: Plain Bagel placed 7 of 12 against the 9 needed.",
             ("restate them cuz fall means failed!",), None,
             EVALUATION, "evaluation-record.html#the-12-move-gate", "Evaluation record, the 12-move gate",
             "Sari Abdan decided on 2026-12-04 that the gate follows the rule of 24 Nov"),
    Decision("2026-12-06", "scoring", "Sari Abdan", "A failed first try counts, as a failure",
             "Both tries of a retried move count. A recovery within one rollout stays one rollout.",
             ("both tries should count, once as success and once as failure",), None,
             EVALUATION, "evaluation-record.html#resets-restarts-and-retries", "Evaluation record, resets, restarts and retries",
             "Since 2026-12-06 both tries count, the failed first one as a failure, as Sari Abdan decided that day"),
    Decision("2026-12-04", "data", "Sari Abdan", "The next demonstrations are paraphrased: a different wording for each",
             "Instead of one sentence per move, as the 100 were written. One consequence: a validation split would have to "
             "be made per move.", ("for later i want the episodes to be paraphrased!!!",), None,
             DEMOS, "demonstrations-record.html#how-the-commands-are-worded", "Demonstrations record, how the commands are worded",
             "Sari Abdan decided on 2026-12-04 that later demonstrations keep a different wording"),
    Decision("2026-12-04", "data", "Sari Abdan", "The Lab notes' files that exist only on the workstation stay there",
             "Session logs, scoring, operator notes, job logs and code. Each note's list says where they are and how to "
             "check they are the same files.", (), None,
             LABNOTES, "lab-notes.html#what-these-records-lack", "Lab notes, what these records lack",
             "Sari Abdan decided on 2026-12-04 to keep them on the workstation"),
    Decision("2026-12-09", "data", "Sari Abdan", "The session logs of the five-camera test are kept in its Lab note",
             "A copy of the 27 files of the three sessions.", ("how long for a and b if we wanna put the logs?",),
             "The copies do not match the hashes of the originals; compare them line by line instead.",
             ISAAC_NOTE, "isaac-5cam-arm-test.html#the-session-logs-in-this-folder", "Lab note of 4 Dec, the session logs",
             "Sari Abdan chose on 2026-12-09 to keep a copy here"),
    Decision("2026-11-03", "models", "Sari Abdan", "Train π0.5 from the public base on the trimmed demonstrations",
             "The run that became Plain Bagel: “A”, trained from lerobot/pi05_base on the 220, as the 4 Nov Lab note proposed.",
             ("btw for teh training didnt we say that we will do it on pi05 on the real base w trimmed episodes, or?",), None,
             MODELS, "models-record.html#plain-bagel", "Models record, Plain Bagel",
             "the run the operator asked for on 3 Nov"),
    Decision("2026-11-24", "models", "Sari Abdan", "Plain Bagel's second round: chosen moves, none inside one rack, both days one model",
             "50 to 60 chosen moves rather than random ones, and no moves inside one rack for now.",
             ("intelligent choosing", "Skip same-rack for now", "treat the plain bagel runs as combined"),
             "Chosen moves are not a random sample of the task, moves inside one rack were not tried, and the two days "
             "were not checked for differences in conditions.",
             MODELS, "models-record.html#plain-bagel", "Models record, Plain Bagel",
             "**How its second round was chosen** (Sari Abdan, 2026-11-24)"),
    Decision("2026-11-27", "models", "Sari Abdan", "Train Isaac 0.5 on all five cameras for about 30 hours",
             "Instead of the planned offline check over all 12 slots, which was dropped.", ("forget bout this",),
             "No offline screen for the held-out slots exists.",
             TRAINING, "training-record.html#decisions-about-the-five-camera-run", "Training record, the five-camera run",
             "On 2026-11-27 Sari Abdan dropped the planned offline check over all 12 slots"),
    Decision("2026-11-27", "models", "Sari Abdan", "Keep only two checkpoints of that run, 13,000 and 26,000 steps",
             "To save storage.", ("cuz of the storage",),
             "With two checkpoints the run cannot show how its behaviour changed along the way.",
             TRAINING, "training-record.html#decisions-about-the-five-camera-run", "Training record, the five-camera run",
             "They asked to keep only two checkpoints, 13,000 and 26,000 steps"),
    Decision("2026-12-04", "models", "Sari Abdan", "Test the five-camera fine-tune at 26,000 steps on the same 42 moves",
             "The moves of the two-camera test, in the same order and blocks, scored from the operator's notes.",
             ("yes 5 cam 26000, go ahead",), None,
             ISAAC_NOTE, "isaac-5cam-arm-test.html#the-plan", "Lab note of 4 Dec, the plan",
             "Agreed with Sari Abdan on 2026-12-04"),
    Decision("2026-11-25", "next", "Sari Abdan", "A slot lookup table does not count",
             "Mapping each slot number to a fixed release pose would place the vial, but it is not the generalisation the "
             "project asks for.", ("i dont think that this is generalization",),
             "It rules out the quickest route to a higher score.",
             RESULTS, "results-record.html#what-was-decided-about-the-held-out-slots", "Results record, the held-out slots",
             "**A slot lookup table does not count** (2026-11-25)"),
    Decision("2026-11-25", "next", "Sari Abdan", "The aim is the held-out slots",
             "A new model is worth a full test when it beats Plain Bagel there: 24% in the asked slot over the held-out slots.",
             ("better than the 24 percent",), "One model's share over a few dozen rollouts is the bar.",
             RESULTS, "results-record.html#what-was-decided-about-the-held-out-slots", "Results record, the held-out slots",
             "**The aim is the held-out slots** (2026-11-25)"),
    Decision("2026-11-27", "next", "Sari Abdan", "Target-first is dropped",
             "Turning the slot number into a target position before the model acts was proposed and set aside.",
             ("isnt that hardcoding?",),
             "It was the approach the working report ranked first for the held-out slots, and it was not tried.",
             RESULTS, "results-record.html#what-was-decided-about-the-held-out-slots", "Results record, the held-out slots",
             "**Target-first is dropped** (2026-11-27)"),
    Decision("2026-12-07", "next", "Sari Abdan", "Further Isaac work starts from the two-camera model",
             "Sari Abdan approved this reading of the five-camera test, with the plan to put the test on the site.", (),
             "42 moves, of which three differ.",
             ISAAC_NOTE, "isaac-5cam-arm-test.html#what-it-shows", "Lab note of 4 Dec, what it shows",
             "Sari Abdan approved this reading with the plan to put the test on the site, on 2026-12-07"),
    Decision("2026-11-24", "site", "Sari Abdan", "A pipeline from the operator's notes to the site",
             "The notes become yaml, the yaml and the logs become the site's data, and the pages render it.",
             ("how about we do a pipeline",),
             "It runs only on the workstation, where the recordings are, and stops on notes for a model the site does "
             "not have yet.",
             WEBSITE, "website.html#where-the-numbers-come-from", "Website record, where the numbers come from",
             "Sari Abdan asked for this path from notes to site on 2026-11-24"),
    Decision("2026-11-28", "site", "the project owner", "The hero video of the website is replaced",
             "It was too low in resolution.", ("the res of the hero video si terrible and need to be replaced",), None,
             WEBSITE, "website.html#hero-video", "Website record, hero video",
             "Decided by the project owner on 2026-11-28"),
    Decision("2026-11-28", "site", "the project owner", "The project's code moves into this repository and is documented here",
             "The plan breaks it into steps: 1 and 2 done on 4 December, 3 on 5 December, 4 and 5 under way.",
             ("all the code from the repo needs to be moved and dcoumented here (big task break it down a bit)",), None,
             MIGRATION, "docs.topics.code-migration.code-migration.md.html#scope", "Code migration plan, scope",
             "The project owner decided on 2026-11-28 that the project's code moves into this repository"),
    Decision("2026-11-28", "site", "the project owner", "Sari Abdan reviews the records",
             "The records were written by AI agents and checked only by the build and lint; Sari Abdan reviewed eight of "
             "the nine on 5 and 6 December.", (), None,
             REVIEW, "docs.open.human-review.md.html", "Review by a person",
             "The project owner decided the same day that Sari Abdan reviews them."),
    Decision("2026-12-04", "site", "Sari Abdan", "The new hero comes from the rig's own camera at full resolution",
             "Filmed during three uncounted rollouts of Isaac 0.5 Expert, which leaves that camera free.",
             ("do it as the rig's own camera at full resolution, see the best and use it",), None,
             WEBSITE, "website.html#hero-video", "Website record, hero video",
             "**Chosen on 2026-12-04:** Sari Abdan chose a new recording from the rig's own camera at full resolution"),
    Decision("2026-12-05", "site", "Sari Abdan", "The code goes into lab/, reorganised by what it does, and runs from there",
             "The website stays at the root of the repository.",
             ("i want teh files to be in a dir in which it would make sense and the whole thing wont be like a spaghetti",),
             None, MIGRATION, "docs.topics.code-migration.code-migration.md.html#step-3-decisions-for-the-person",
             "Code migration plan, step 3",
             "**Decided on 2026-12-05** by Sari Abdan"),
    Decision("2026-12-06", "site", "Sari Abdan", "A README for the whole repository, with an index and photos",
             "It opens with a rollout and shows the task, the rig, a demonstration and how a model is made.",
             ("a readme file for the whole repo with an index and photos so that we make it looking good",), None,
             WORKLOG, "docs.worklog.md.html#2026-12-06-a-readme-for-the-whole-repository-with-pictures", "Worklog, 6 December",
             "## 2026-12-06: A README for the whole repository, with pictures"),
    Decision("2026-12-07", "site", "Sari Abdan", "The website's home page keeps leading with Isaac 0.5 Expert",
             "“The best-scoring model so far”, approved when the newer Isaac Apple scored lower, 48% against 61%. The site's "
             "build stops when a run of 20 rollouts or more scores higher.", (), None,
             WEBSITE, "website.html#page-conventions", "Website record, page conventions",
             "Sari Abdan approved this on 2026-12-07"),
    Decision("2026-12-12", "site", "Sari Abdan", "The documentation is first of all Sari Abdan's own memory of the project",
             "It follows a sibling project's site built with the same kit, with about 1.6 figures a chapter.",
             ("this /docs is gonna be for me to get back to it later to remember so that i wont forget and that i would "
              "understand it fast",),
             "The site is public, so what helps the owner remember stays within the privacy rules.",
             CONTEXT, "docs.project_context.md.html#project-choices", "Project context, project choices",
             "Sari Abdan decided on 2026-12-12 that the documentation site is first of all their own memory"),
    Decision("2026-12-12", "site", "Sari Abdan", "The documentation kit stays at 6.0.0 for now",
             "A move to 6.6.0 was proposed and set aside: the rebuild plan Sari Abdan approved says “No kit upgrade”, in "
             "the assistant's words; Sari Abdan confirmed the older version on 13 December.",
             ("the kit version (old) is right cuz it was for me",),
             "6.1.0 and later add the full-screen zoom view on every drawing and the rules for result figures, which this "
             "site then lacks.",
             CONTEXT, "docs.project_context.md.html#project-choices", "Project context, project choices",
             "**The kit stays at 6.0.0 for now.**"),
    Decision("2026-12-12", "site", "Sari Abdan", "The website stays as it is; the documentation site is rebuilt instead",
             "The website is left unchanged.", ("more than perfect",), None,
             WEBSITE, "website.html#page-conventions", "Website record, page conventions",
             "On 2026-12-12 Sari Abdan chose to leave the website as it is"),
    Decision("2026-12-13", "site", "Sari Abdan", "One colour per meaning in the documentation's figures",
             "Blue π0.5, with Mango Pudding a darker blue, violet Isaac 0.5, orange FLUX 3 Action, as on the website. Trained "
             "and held-out slots differ by fill, never by hue. Proposed by the assistant on 12 December with the rebuild "
             "of the documentation.", ("approve the colours",),
             "Blue and violet are close for a reader with a colour deficiency, so every π0.5 and Isaac mark is named in text as well.",
             CONVENTIONS, "docs.development.conventions.md.html#colours-in-the-documentations-figures",
             "Development conventions, colours", "approved by Sari Abdan on 2026-12-13"),
    Decision("2026-12-13", "site", "Sari Abdan", "The Related work group is gold in the menu",
             "The sidebar colour of the new Related work group, #e6cf5c in the site's settings.", ("gold is ok",), None,
             CONVENTIONS, "docs.development.conventions.md.html#colours-in-the-documentations-figures",
             "Development conventions, colours", "was approved the same day"),
    Decision("2026-12-13", "site", "Sari Abdan", "Agents check the pages by numbers; Sari Abdan reviews them by eye",
             "Agents check console errors, widths, overlaps and every control by numbers, without screenshots; "
             "saving time never means fewer changeable figures.",
             ("what if i saw the section u changed and told u what is happening so that we wont use the vlm. and u would "
              "use me!", "even for teh first point it can be only for the laptop"),
             "What agents check by numbers is only what a script can measure.",
             CONTEXT, "docs.project_context.md.html#the-documentation-site", "Project context, the documentation site",
             "Since 2026-12-13 Sari Abdan reviews the documentation's pages by eye"),
    Decision("2026-12-13", "site", "Sari Abdan", "Task and rig keeps the command for any move and drops the single example",
             "Two figures opened on the same move, R3 → L6; the one that shows any move stays.", ("keep the more important",),
             None, RIG, "task-and-rig-record.html#readings-of-2026-12-13-for-the-documentations-figures",
             "Task and rig record, readings of 2026-12-13", "which Sari Abdan removed on 2026-12-13"),
    Decision("2026-12-13", "data", "Sari Abdan", "Three rollout recordings of 7 October, as the record had it",
             "The record names three; the data files list four each, five names in all.",
             ("i really dunno, u can choose less in this case i guess",),
             "No source says three; nothing depends on the count.",
             RIG, "task-and-rig-record.html#not-verified", "Task and rig record, not verified",
             "chose the lower count on 2026-12-13"),
    Decision("2026-12-03", "names", "Sari Abdan", "The camera left_bottom is “Near table level”",
             "It was “Near eye level” until then.", (), None,
             CONVENTIONS, "docs.development.conventions.md.html#terms", "Development conventions, terms",
             "\"Near eye level\" for `left_bottom` until Sari Abdan's decision of 2026-12-03"),
    Decision("2026-12-03", "names", "Sari Abdan", "The third vial colour is green",
             "Before, the pages said “dark green”, “lime” or “green”; the internal names were renamed too.", (), None,
             RIG, "task-and-rig-record.html#the-vials", "Task and rig record, the vials",
             "Sari Abdan settled the name on 2026-12-03"),
    Decision("2026-12-04", "names", "Sari Abdan", "“Held out” means only the slots",
             "Slots 2 and 5 are never a source, 2, 4 and 5 never a destination. The 8 demonstrations kept out of Isaac 0.5 "
             "Expert's training are “set aside for the offline check”.", ("held our is the slots only (recommentded)",),
             "The new name is long, and worklog entries written before the decision keep the old wording.",
             CONVENTIONS, "docs.development.conventions.md.html#held-out-decided-2026-12-04", "Development conventions, “held out”",
             "Sari Abdan decided on 2026-12-04 that the slots keep the term"),
    Decision("2026-12-07", "names", "Sari Abdan", "The five-camera fine-tune is named Isaac Apple",
             "The two-camera model keeps the name Isaac 0.5 Expert.", ("how about isaac apple :)",),
             "The two names do not show that the two models share a recipe.",
             MODELS, "models-record.html#isaac-apple", "Models record, Isaac Apple",
             "chosen by Sari Abdan on 2026-12-07, after its arm test"),
]


@claim(DECISIONS_PAGE, "{} decisions from 3 November to {} December 2026", [])
def _count(data):
    return len(DECISIONS), int(max(d.date for d in DECISIONS)[-2:])


@claim(DECISIONS_PAGE, "For {} of the {} decisions the records keep no words of the person who made them, and for {} no "
       "known weakness", [])
def _gaps(data):
    return sum(1 for d in DECISIONS if not d.words), len(DECISIONS), sum(1 for d in DECISIONS if not d.weakness)


@claim(DECISIONS_PAGE, "24 November alone holds {}", [])
def _busiest(data):
    return (sum(1 for d in DECISIONS if d.date == "2026-11-24"),)


for _d in DECISIONS:
    for _w in _d.words:
        claim(DECISIONS_PAGE, f"“{_w.replace('&', '&amp;')}”", [])(lambda data: ())


# ── Dates: one shared drawing ──────────────────────────────────────────────────────────────
@dataclass
class Mark:
    kind: str           # train, fuzzy, arm, arm-open, offline, data, doc, problem
    start: dt.date
    end: dt.date | None = None
    note: str = ""      # what a pointer shows over the mark


@dataclass
class Event:
    label: str
    family: str | None   # pi05, isaac, flux, or None for what no model owns
    marks: list[Mark] = field(default_factory=list)
    lane: str = ""       # the lane of the whole-project figure


KIND_ORDER = ["train", "fuzzy", "arm", "arm-open", "offline", "data", "doc", "problem"]
KIND_LABELS = {"train": ("training run", "training"), "fuzzy": ("a span given in words", "span in words"),
               "arm": ("arm test, scored", "arm test"), "arm-open": ("arm test, not scored", "not scored"),
               "offline": ("tested without the arm", "offline"), "data": ("demonstrations", "demonstrations"),
               "doc": ("records, site or code", "records, code"), "problem": ("a problem", "a problem")}
FAMILY_ORDER = ["pi05", "isaac", "flux", None]
# The on/off row "Show" of the timeline's figures groups the marks: the three marks of a test are one kind.
KIND_GROUP = {"train": "train", "fuzzy": "words", "arm": "test", "arm-open": "test", "offline": "test", "data": "data",
              "doc": "doc", "problem": "problem"}
KIND_GROUP_LABEL = {"train": "Training", "words": "Spans in words", "test": "Tests", "data": "Demonstrations",
                    "doc": "Records, site, code", "problem": "Problems"}


def kind_row(kinds: set[str]) -> core.Row:
    groups = [g for g in KIND_GROUP_LABEL if g in {KIND_GROUP[k] for k in kinds}]
    return core.Row("kind", "Show", [core.Option(g, KIND_GROUP_LABEL[g], default=True) for g in groups], multi=True)
FAMILY_LABEL = {"pi05": "π0.5", "isaac": "Isaac 0.5", "flux": "FLUX 3 Action", None: "no model"}


def colour_of(family: str | None, name: str = "") -> str:
    """The family's colour; the second run of a family met in one drawing in its darker shade."""
    return core.run_color(family, name) if family else SUB


def draw_mark(m: Mark, x0: float, x1: float, cy: float, s: float, color: str, pid: str) -> str:
    """One mark: a span between the day edges x0 and x1, or a symbol in the middle of its day."""
    cx = (x0 + x1) / 2
    r = s * 0.42
    if m.kind == "train":
        el = rect(x0 + 1, cy - s * 0.36, max(x1 - x0 - 2, 3), s * 0.72, color, rx=3)
    elif m.kind == "fuzzy":
        el = rect(x0, cy - s * 0.36, x1 - x0, s * 0.72, f"url(#{pid})", rx=3)
    elif m.kind in ("arm", "arm-open"):
        q = r * 1.25
        pts = f"{cx:.1f},{cy - q:.1f} {cx + q:.1f},{cy:.1f} {cx:.1f},{cy + q:.1f} {cx - q:.1f},{cy:.1f}"
        fill = color if m.kind == "arm" else core.PANEL
        el = f'<polygon points="{pts}" fill="{fill}" stroke="{color}" stroke-width="2"/>'
    elif m.kind == "offline":
        el = f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{core.PANEL}" stroke="{color}" stroke-width="2"/>'
    elif m.kind == "data":
        el = rect(cx - r, cy - r, 2 * r, 2 * r, color, rx=2)
    elif m.kind == "doc":
        el = f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{color}"/>'
    elif m.kind == "problem":
        a = r * 0.95
        el = (f'<path d="M{cx - a:.1f} {cy - a:.1f}L{cx + a:.1f} {cy + a:.1f}M{cx + a:.1f} {cy - a:.1f}L{cx - a:.1f} {cy + a:.1f}" '
              f'stroke="{ALERT}" stroke-width="3" fill="none" stroke-linecap="round"/>')
    else:
        raise ValueError(m.kind)
    return f"<g><title>{esc(m.note)}</title>{el}</g>" if m.note else el


def fade(pid: str, color: str, opacity: float, left: bool = True, right: bool = True) -> str:
    """A horizontal gradient whose faded ends mark the edges the records give only in words."""
    a, b = (0 if left else opacity), (0 if right else opacity)
    return (f'<linearGradient id="{pid}" x1="0" x2="1" y1="0" y2="0">'
            f'<stop offset="0" stop-color="{color}" stop-opacity="{a}"/><stop offset="0.25" stop-color="{color}" stop-opacity="{opacity}"/>'
            f'<stop offset="0.75" stop-color="{color}" stop-opacity="{opacity}"/><stop offset="1" stop-color="{color}" stop-opacity="{b}"/>'
            f'</linearGradient>')


def legends(size: Size, sid: str, kinds: list[str], families: list, y: float,
            short: bool = False) -> tuple[list[str], list[str], float]:
    """The legend of marks, then the legend of colours, unless there are no families to name. `short` names the
    marks as the phone does, for a legend of one line."""
    pid = f"{sid}-legend-fuzzy"

    def swatch(kind):
        return lambda x, base, s: draw_mark(Mark(kind, dt.date(2026, 1, 1)), x, x + s * 1.5, base - s * 0.35, s, SUB, pid)

    def dot(color):
        return lambda x, base, s: f'<circle cx="{x + s * 0.6:.1f}" cy="{base - s * 0.35:.1f}" r="{s * 0.42:.1f}" fill="{color}"/>'

    kinds = [k for k in KIND_ORDER if k in kinds]
    families = [f for f in FAMILY_ORDER if f in families]
    a, y = Legend([(swatch(k), *(KIND_LABELS[k][1:] if short else KIND_LABELS[k])) for k in kinds]).draw(size, y)
    if not families:
        return [a], [fade(pid, SUB, 0.75)], y
    b, y = Legend([(dot(colour_of(f)), FAMILY_LABEL[f]) for f in families]).draw(size, y + size.label * 0.5)
    return [a, b], [fade(pid, SUB, 0.75)], y


def date_ticks(first: dt.date, last: dt.date, most: int) -> list[dt.date]:
    days = (last - first).days + 1
    if days > 90:  # the first of each month
        out, d = [], dt.date(first.year, first.month, 1)
        while d <= last:
            if d >= first:
                out.append(d)
            d = dt.date(d.year + (d.month == 12), d.month % 12 + 1, 1)
        return out
    every = next(e for e in (1, 2, 7, 14) if days / e <= most)
    d = first + dt.timedelta(days=(7 - first.weekday()) % 7) if every >= 7 else first
    out = []
    while d <= last:
        out.append(d)
        d += dt.timedelta(days=every)
    return out


def gantt(sid: str, size: Size, events: list[Event], first: dt.date, last: dt.date, title: str, desc: str) -> str:
    """One row per event, one column per day. The label stands left of its marks, above them on the phone."""
    wide = size.variant == "wide"
    s, pad = size.label, size.pad
    kinds = {m.kind for e in events for m in e.marks}
    leg, defs, y = legends(size, sid, kinds, {e.family for e in events}, pad)
    body = list(leg)
    label_w = 400 if wide else 0
    x0, x1 = pad + label_w, size.w - pad
    ndays = (last - first).days + 1
    dw = (x1 - x0) / ndays
    xd = lambda d: x0 + (d - first).days * dw
    y += s * 1.4
    ticks = date_ticks(first, last, 9 if wide else 4)
    for d in ticks:
        lab, x = short_day(d), xd(d) + dw / 2
        half = len(lab) * s * 0.61 / 2
        anchor = "end" if x + half > size.w - pad else "start" if x - half < pad else "middle"
        x = min(x, size.w - pad) if anchor == "end" else max(x, pad) if anchor == "start" else x
        body.append(t(x, y + s, lab, s, DIM, anchor, mono=True))
    y += s * 1.6
    top = y
    rows = []
    for i, e in enumerate(events):
        color = colour_of(e.family, e.label)
        lines = core.wrap_text(e.label, (label_w - s * 1.6) if wide else (size.w - 2 * pad - s * 1.1), s)
        assert len(lines) <= 2, f"timeline label too long for the {size.variant} drawing: {e.label}"
        if wide:
            h = s * (1.3 + 1.3 * len(lines))
            cy = y + h / 2
            ly = cy + s * 0.35 - (len(lines) - 1) * s * 0.65
        else:
            ly = y + s * 1.15
            cy = ly + (len(lines) - 1) * s * 1.3 + s * 1.35
            h = cy + s * 0.95 - y
        rows.append(f'<circle cx="{pad + s * 0.4:.1f}" cy="{ly - s * 0.35:.1f}" r="{s * 0.32:.1f}" fill="{color}"/>')
        for j, part in enumerate(lines):
            rows.append(t(pad + s * 1.1, ly + j * s * 1.3, part, s, INK))
        for k, m in enumerate(e.marks):
            a, b = max(m.start, first), min(m.end or m.start, last)
            if a > last or b < first:
                continue
            pid = f"{sid}-fz{i}-{k}"
            if m.kind == "fuzzy":
                defs.append(fade(pid, color, 0.75))
            rows.append(core.layer("kind", KIND_GROUP[m.kind], draw_mark(m, xd(a), xd(b) + dw, cy, s, color, pid), True))
        y += h
        if i < len(events) - 1:
            rows.append(line(pad, y, x1, y, LINE, 1, ' stroke-opacity="0.6"'))
    for d in ticks:
        body.append(line(xd(d) + dw / 2, top - s * 0.2, xd(d) + dw / 2, y, LINE, 1, ' stroke-dasharray="2 4"'))
    body.extend(rows)
    return core.svg(sid, size, y + pad * 0.8, title, desc, body, "".join(defs))


def describe(events: list[Event]) -> str:
    return ". ".join(f"{e.label}: " + "; ".join(m.note for m in e.marks if m.note) for e in events) + "."


def span_text(a: dt.date, b: dt.date | None) -> str:
    if not b or b == a:
        return short_day(a)
    if a.month == b.month:
        return f"{a.day}–{b.day} {b.strftime('%b')}"
    return f"{short_day(a)} – {short_day(b)}"


# ── The timeline's events ──────────────────────────────────────────────────────────────────
def run_days(data: core.Data, model: str) -> list[dt.date]:
    rows = [r for r in data.json("results.json")["rows"] if r["model"] == model]
    assert rows, f"no run of {model} in results.json"
    return sorted({ymd(d) for r in rows for d in r["days"]})


def arm_marks(data: core.Data, model: str, name: str, within: tuple[str, str] | None = None) -> list[Mark]:
    days = run_days(data, model)
    if within:
        days = [d for d in days if day(within[0]) <= d <= day(within[1])]
    return [Mark("arm", d, note=f"{name} on the arm, {short_day(d)}") for d in days]


def train(data, path, phrase, a, b, name) -> Mark:
    says(data, path, phrase)
    return Mark("train", day(a), day(b), note=f"{name} trained, {span_text(day(a), day(b))}")


def dated(data, path, phrase, kind, a, note, b=None) -> Mark:
    says(data, path, phrase)
    return Mark(kind, day(a), day(b) if b else None, note=note)


def published(data, dataset: str) -> dt.date:
    sets = {d["id"].split("/")[-1]: d for d in data.json("datasets.json")["datasets"]}
    return day(sets[dataset]["updated"])


def batch_day(data, key: str) -> dt.date:
    b = data.json("ws220.json")["batches"][key]
    assert b["first"] == b["last"], f"batch {key} spans more than one day"
    return day(b["first"])


def phase_campaign(data) -> list[Event]:
    says(data, HISTORY, "the Jetson Thor rig, from June to early September 2026")
    says(data, HISTORY, "The Isaac Sim work of July 2026")
    says(data, RIG, "79 human-scored rollouts over 15 commands, 22–24 August 2026")
    says(data, MODELS, "Only π0.5 was deployed and evaluated")
    says(data, DEMOS, "six, uploaded 2026-06-07 to 2026-08-22")
    earlier = sorted(day(d["updated"]) for d in data.json("datasets.json")["datasets"]
                     if d["kind"] == "training" and d["updated"] < "2026-09-01")
    assert len(earlier) == 6 and earlier[0] == day("2026-06-07") and earlier[-1] == day("2026-08-22"), \
        "the earlier demonstration sets no longer match the demonstrations record"
    return [
        Event("The first campaign, on the Jetson Thor rig", None,
              [Mark("fuzzy", day("2026-06-01"), day("2026-09-10"), note="June to early September 2026")]),  # band 1 shows it
        Event("Six earlier demonstration sets published", None,
              [Mark("data", d, note=f"a set published, {short_day(d)}") for d in earlier], "Demonstrations"),
        Event("Isaac Sim work, in simulation", None,
              [Mark("fuzzy", day("2026-07-01"), day("2026-07-31"), note="July 2026")], "Training"),
        Event("π0.5 evaluated: 79 human-scored rollouts", "pi05",
              [Mark("arm", day("2026-08-22"), day("2026-08-24"), note="22–24 August 2026")], "Arm tests"),
    ]


def phase_october(data) -> list[Event]:
    says(data, HISTORY, "from late September and early October (Flux five)")
    says(data, DEMOS, "Recorded on 14 October 2026")
    says(data, MODELS, "17:34 to 18:04 on 19 October")
    assert published(data, "vial-sort-slots-100") == day("2026-10-14")
    assert run_days(data, "pretzel-one") == run_days(data, "pretzel-two")
    return [
        Event("Flux five", "flux", [Mark("fuzzy", day("2026-09-24"), day("2026-10-05"),
                                         note="late September and early October")], "Training"),
        Event("Sweet Corn", "flux", [
            dated(data, TRAINING, "first launch 5 Oct, died at step 141", "problem", "2026-10-05", "first launch died, 5 Oct"),
            train(data, TRAINING, "6 Oct, 14:29 to 20:54 (its logs)", "2026-10-06", "2026-10-06", "Sweet Corn"),
            dated(data, TRAINING, "robot test 7 Oct", "arm-open", "2026-10-07", "on the arm 7 Oct, not scored")], "Training"),
        Event("The 100 demonstrations recorded and published", None,
              [Mark("data", day("2026-10-14"), note="recorded and published, 14 Oct")], "Demonstrations"),
        Event("Crispy Falafel", "flux", [
            train(data, TRAINING, "| 14–15 and 18–19 Oct |", "2026-10-14", "2026-10-15", "Crispy Falafel, run 1,"),
            Mark("train", day("2026-10-18"), day("2026-10-19"), note="Crispy Falafel, run 2, trained 18–19 Oct"),
            *arm_marks(data, "crispy-falafel", "Crispy Falafel")], "Training"),
        Event("Spicy Chicken", "pi05", [
            train(data, TRAINING, "| 15–16 Oct |", "2026-10-15", "2026-10-16", "Spicy Chicken"),
            *arm_marks(data, "spicy-chicken", "Spicy Chicken")], "Training"),
        Event("Pretzel One and Pretzel Two", "pi05", [
            train(data, MODELS, "started on 19 October at 16:09", "2026-10-19", "2026-10-19", "Pretzel One and Two"),
            *arm_marks(data, "pretzel-two", "Pretzel One and Two")], "Training"),
        Event("Mango Rice", "pi05", [
            train(data, TRAINING, "19 Oct 19:05 to 20 Oct 06:41 (its log)", "2026-10-19", "2026-10-20", "Mango Rice"),
            *arm_marks(data, "mango-rice", "Mango Rice")], "Training"),
    ]


def phase_220(data) -> list[Event]:
    says(data, DEMOS, "51 on 28 October and 99 on 3 November")
    assert batch_day(data, "contrast") == day("2026-10-28") and batch_day(data, "contrast+depth") == day("2026-11-03")
    for name in ("vial-sort-slots-220", "vial-sort-contrast-51", "vial-sort-contrast-99-depth"):
        assert published(data, name) == day("2026-11-10"), f"{name} no longer published on 10 Nov"
    says(data, DEMOS, "uploaded 2026-11-10")
    assert run_days(data, "mango-chutney") == run_days(data, "mango-sorbet")
    return [
        Event("51 demonstrations, three destinations per layout", None,
              [Mark("data", batch_day(data, "contrast"), note="recorded 28 Oct")], "Demonstrations"),
        Event("99 more, with the depth stream", None,
              [Mark("data", batch_day(data, "contrast+depth"), note="recorded 3 Nov")], "Demonstrations"),
        Event("Mango Lassi", "pi05", [
            train(data, TRAINING, "4 Nov, 00:04 to 04:13 (its log)", "2026-11-04", "2026-11-04", "Mango Lassi"),
            *arm_marks(data, "mango-lassi", "Mango Lassi")], "Training"),
        Event("Mango Sorbet and Mango Chutney", "pi05",
              arm_marks(data, "mango-sorbet", "Mango Sorbet and Mango Chutney"), "Arm tests"),
        Event("The across-the-table camera bumped", None, [
            dated(data, RIG, "2026-11-04, between 18:31 and 18:33", "problem", "2026-11-04",
                  "left_top bumped, 4 Nov, 18:31 to 18:33")], "Records, site and code"),
        Event("Mango Pudding", "pi05", [
            train(data, TRAINING, "| one A100 80 GB, university cluster | 6–7 Nov |", "2026-11-06", "2026-11-07", "Mango Pudding"),
            *arm_marks(data, "mango-pudding", "Mango Pudding")], "Training"),
        Event("Plain Bagel", "pi05", [
            train(data, TRAINING, "university cluster (`models.yaml`, Lab note) | 7 Nov |", "2026-11-07", "2026-11-07",
                  "Plain Bagel"),
            *arm_marks(data, "plain-bagel", "Plain Bagel", ("2026-11-01", "2026-11-11"))], "Training"),
        Event("The 220 and the two new sets published", None,
              [Mark("data", day("2026-11-10"), note="published 10 Nov")], "Demonstrations"),
    ]


def phase_november(data) -> list[Event]:
    says(data, EVALUATION, "then blocks 32–82 on 24 Nov")
    return [
        Event("Scoring settled", None, [
            dated(data, EVALUATION, "(2026-11-23)", "doc", "2026-11-23", "notes are the score, 23 Nov"),
            dated(data, EVALUATION, "**n is the total** (2026-11-24)", "doc", "2026-11-24",
                  "n, the stages, missed drops, the score, 24 Nov")], "Records, site and code"),
        Event("Plain Bagel, second round", "pi05",
              arm_marks(data, "plain-bagel", "Plain Bagel", ("2026-11-20", "2026-11-30")), "Arm tests"),
        Event("Isaac 0.5 Expert", "isaac", [
            train(data, TRAINING, "| 24–25 Nov |", "2026-11-24", "2026-11-25", "Isaac 0.5 Expert"),
            *arm_marks(data, "isaac-expert", "Isaac 0.5 Expert")], "Training"),
        Event("What to try next decided", None, [
            dated(data, RESULTS, "**A slot lookup table does not count** (2026-11-25)", "doc", "2026-11-25",
                  "aim at the held-out slots, no lookup table, 25 Nov"),
            dated(data, RESULTS, "**Target-first is dropped** (2026-11-27)", "doc", "2026-11-27", "target-first dropped, 27 Nov")],
              "Records, site and code"),
        Event("Isaac Apple, five cameras", "isaac", [
            train(data, TRAINING, "27 Nov, 18:08 to 29 Nov, 00:15 (its log)", "2026-11-27", "2026-11-29", "Isaac Apple")],
              "Training"),
        Event("Records written, documentation published", None, [
            dated(data, WORKLOG, "## 2026-11-28: documentation kit 6.0.0 adopted", "doc", "2026-11-28",
                  "kit adopted, records written, documentation published, 28 Nov")], "Records, site and code"),
    ]


def phase_december(data) -> list[Event]:
    says(data, MODELS, "**Tested without the robot:** on 4 December")
    return [
        Event("Nine open points closed, names chosen", None, [
            dated(data, WORKLOG, "## 2026-12-03: Nine open points closed", "doc", "2026-12-03", "3 Dec")],
              "Records, site and code"),
        Event("Hero video refilmed", None, [
            dated(data, WEBSITE, "Replaced on 2026-12-04", "doc", "2026-12-04", "4 Dec")], "Records, site and code"),
        Event("Isaac Apple", "isaac", [
            Mark("offline", day("2026-12-04"), note="tested without the arm, 4 Dec"),
            dated(data, ISAAC_NOTE, "On 2026-12-06, from 02:08 to 02:22", "problem", "2026-12-06",
                  "four tries, USB dropouts, 6 Dec"),
            *arm_marks(data, "isaac-apple", "Isaac Apple")], "Training"),
        Event("Code moved into lab/", None, [
            dated(data, WORKLOG, "## 2026-12-05: The code starts moving into lab/", "train", "2026-12-05",
                  "moved from 5 Dec, all of it by 6 Dec", "2026-12-06")], "Records, site and code"),
        Event("Records reviewed by Sari Abdan", None, [
            dated(data, WORKLOG, "## 2026-12-05: Task and rig, and Demonstrations, reviewed by Sari Abdan", "doc",
                  "2026-12-05", "two records, 5 Dec"),
            dated(data, WORKLOG, "## 2026-12-06: Models reviewed by Sari Abdan", "doc", "2026-12-06", "six records, 6 Dec")],
              "Records, site and code"),
        Event("A README for the repository", None, [
            dated(data, WORKLOG, "## 2026-12-06: A README for the whole repository", "doc", "2026-12-06", "6 Dec")],
              "Records, site and code"),
    ]


TIMELINE_INPUTS = ["results.json", "ws220.json", "datasets.json", HISTORY, RIG, DEMOS, TRAINING, MODELS, EVALUATION,
                   RESULTS, WORKLOG, WEBSITE, ISAAC_NOTE]

PHASES = [
    # name, events, first day, last day, figure number, title
    ("campaign", phase_campaign, "2026-06-01", "2026-09-10", 2, "The first campaign, June to early September"),
    ("october", phase_october, "2026-09-24", "2026-10-22", 3, "First models on the current rig, late September to 21 October"),
    ("the-220", phase_220, "2026-10-27", "2026-11-11", 4, "The 220 demonstrations and the π0.5 retrains, 28 October to 10 November"),
    ("november", phase_november, "2026-11-22", "2026-11-30", 5, "Scoring, Plain Bagel and the Isaac models, 23 to 29 November"),
    ("december", phase_december, "2026-12-02", "2026-12-08", 6, "Review, code and Isaac Apple, 3 to 7 December"),
]


def phase_figure(name, make, first, last, number, title):
    @figure(number, "overview/timeline", f"phase-{name}", TIMELINE_INPUTS)
    def draw(data: core.Data) -> Drawn:
        events = make(data)
        fid = f"fig-phase-{name}"
        a, b = day(first), day(last)
        desc = describe(events)
        panel = Panel(name, title, *(gantt(f"{fid}-{sz.variant}", sz, events, a, b, title, desc) for sz in (WIDE, PHONE)))
        caption = (f"{title}: one row per model or piece of work, one column per day. Arm-test days are read from "
                   "<code>src/data/results.json</code>, recording and upload days from <code>src/data/ws220.json</code> and "
                   "<code>src/data/datasets.json</code>; every other date is checked, word for word, against the record "
                   "that states it. A pointer over a mark says what it is.")
        rows = [kind_row({m.kind for e in events for m in e.marks})]
        return Drawn(core.explorer_body(fid, rows, [panel], {}, name), caption, title)
    return draw


for _phase in PHASES:
    phase_figure(*_phase)


LANES = ["Demonstrations", "Training", "Arm tests", "Records, site and code"]
LANE_OF = {"data": "Demonstrations", "arm": "Arm tests", "arm-open": "Arm tests", "offline": "Arm tests",
           "doc": "Records, site and code", "problem": None}
BANDS = [("2026-06-01", "2026-09-10", "1", False, True), ("2026-09-24", "2026-10-21", "2", True, False),
         ("2026-10-28", "2026-11-10", "3", False, False), ("2026-11-23", "2026-11-29", "4", False, False),
         ("2026-12-03", "2026-12-07", "5", False, False)]
# Where each phase is recorded: the records its chapter's lines link, in the order of the chapters.
PHASE_RECORDS = {
    "campaign": "the first campaign's files in lab/history/; the demonstrations record, earlier sets; the task and rig "
                "record, earlier rigs; the models record, the August policies",
    "october": "the training record, the runs; the models record, model by model; the demonstrations record, the 100",
    "the-220": "the demonstrations record, the batches; the training record, the mismatch and the cluster retrains; the "
               "task and rig record, camera position changes; the Lab notes of 4, 8 and 9 November",
    "november": "the evaluation record, decisions behind the scoring; the models record, Isaac 0.5 Expert; the results "
                "record, the held-out slots; the training record, the five-camera run; the worklog",
    "december": "the worklog; the website record, hero video; the models record, Isaac Apple; review by a person; the code "
                "migration plan; the Lab note of 4 December",
}


def phase_card_wide(x: float, y: float, w: float, title: str, rows: list[tuple[str, str]], size: Size) -> tuple[str, float]:
    """The card of a phase on the wide drawing: its title, its work in two columns, each with its days before it,
    and where it is recorded. Shorter than a card of labelled lines, so the figure fits a laptop's screen."""
    s = size.label
    inner, iw = x + s * 1.1, w - s * 1.9
    out = []
    m, yy = ov_parts.para(inner, y + s * 1.6, title, iw, size.head, INK, 650, step=1.3)
    out.append(m)
    yy += s * 0.25
    work, (rec_label, rec_text) = rows[:-1], rows[-1]
    gap = s * 1.6
    col_w = (iw - gap) / 2
    per = -(-len(work) // 2)
    ends = []
    for c in range(2):
        yl = yy
        col = work[c * per:(c + 1) * per]
        span_w = max((text_width(b, s, mono=True) for _a, b in col), default=0) + s * 0.7
        for label, span in col:
            xx = inner + c * (col_w + gap)
            out.append(t(xx, yl, span, s, SUB, mono=True))
            m, yl = ov_parts.para(xx + span_w, yl, label, col_w - span_w, s)
            out.append(m)
        ends.append(yl)
    yy = max(ends) + s * 0.2
    lw = text_width(rec_label, s, weight=600) + s * 0.55
    out.append(t(inner, yy, rec_label, s, SUB, weight=600))
    for j, part in enumerate(ov_parts.wrap_after(rec_text, iw - lw, iw, s)):
        if part:
            out.append(t(inner + (lw if j == 0 else 0), yy, part, s, INK))
        yy += s * 1.36
    bottom = yy - s * 0.4
    frame = rect(x, y, w, bottom - y, ov_parts.BG, LINE, 1.2, rx=10) + rect(x, y, 5, bottom - y, ACCENT, rx=2)
    return frame + "".join(out), bottom


def phase_card_rows(events: list[Event], name: str) -> list[tuple[str, str]]:
    rows = []
    for e in events:
        a = min(m.start for m in e.marks)
        b = max((m.end or m.start) for m in e.marks)
        rows.append((e.label, span_text(a, b)))
    return rows + [("Recorded in", PHASE_RECORDS[name])]


@figure(1, "overview/timeline", "whole-project", TIMELINE_INPUTS)
def whole_project(data: core.Data) -> Drawn:
    marks = {lane: [] for lane in LANES}
    for _name, make, *_ in PHASES:
        for e in make(data):
            for m in e.marks:
                lane = LANE_OF.get(m.kind, e.lane)  # a bar or a soft span keeps the lane of its row
                if lane:
                    marks[lane].append((m, e.family, e.label))
    title = "The project from June to 7 December 2026, in five phases"
    first, last = day("2026-06-01"), day("2026-12-12")
    phase_events = [(name, make(data), ptitle, a, b) for name, make, a, b, _n, ptitle in PHASES]
    default_phase = "4"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"fig-whole-project-{size.variant}"
        kinds = {m.kind for lane in LANES for m, _f, _n in marks[lane]}
        fams = {f for lane in LANES for _m, f, _n in marks[lane]}
        # The wide drawing names the families only on the Family buttons, whose dots carry their colours.
        body, defs, y = legends(size, sid, kinds, [] if wide else fams, pad, short=wide)
        label_w = 250 if wide else 0
        x0, x1 = pad + label_w, size.w - pad
        dw = (x1 - x0) / ((last - first).days + 1)
        xd = lambda d: x0 + (d - first).days * dw
        y += s * 1.4
        bh = s * 1.7
        for i, (a, b, text, fa, fb) in enumerate(BANDS):
            bx0, bx1 = xd(day(a)), max(xd(day(b)) + dw, xd(day(a)) + s * 1.5)
            pid = f"{sid}-band{i}"
            defs.append(fade(pid, ACCENT, 0.32, fa, fb))
            band = (rect(bx0, y, bx1 - bx0, bh, f"url(#{pid})", rx=4) +
                    t((bx0 + bx1) / 2, y + bh * 0.7, text, s, INK, "middle", 700, mono=True))
            hit = rect(min(bx0, (bx0 + bx1) / 2 - s * 1.2), y - 4, max(bx1 - bx0, s * 2.4), bh + 8, "transparent")
            body.append(core.clickable(f"<title>{esc(phase_events[i][2])}</title>{hit}{band}", {"phase": text},
                                       f"Show phase {text}: {phase_events[i][2]}"))
            body.append(core.layer("phase", text, rect(min(bx0, (bx0 + bx1) / 2 - s * 1.2) - 3, y - 4,
                                                       max(bx1 - bx0, s * 2.4) + 6, bh + 8, "none", INK, 2.5, rx=6),
                                   text == default_phase))
        y += bh + s * 0.6
        ticks = date_ticks(first, last, 12)
        for d in ticks:
            body.append(t(xd(d) + 3, y + s, d.strftime("%b"), s, DIM))
        y += s * 1.6
        top = y
        rows = []
        for i, lane in enumerate(LANES):
            if wide:
                h = s * 2.0
                cy = y + h / 2
                rows.append(t(pad, cy + s * 0.35, lane, s, INK))
            else:
                h = s * 3.3
                rows.append(t(pad, y + s * 1.15, lane, s, INK))
                cy = y + s * 2.4
            for k, (m, fam, name) in enumerate(marks[lane]):
                color = colour_of(fam, name)
                pid = f"{sid}-fz{i}-{k}"
                if m.kind == "fuzzy":
                    defs.append(fade(pid, color, 0.75))
                a, b = max(m.start, first), min(m.end or m.start, last)
                mark = draw_mark(m, xd(a), xd(b) + dw, cy, s * (1 if wide else 0.85), color, pid)
                rows.append(core.layer("family", fam or "none", core.layer("kind", KIND_GROUP[m.kind], mark, True), True))
            y += h
            if i < len(LANES) - 1:
                rows.append(line(pad, y, x1, y, LINE, 1, ' stroke-opacity="0.6"'))
        for d in ticks:
            body.append(line(xd(d), top - s * 0.2, xd(d), y, LINE, 1, ' stroke-dasharray="2 4"'))
        body.extend(rows)
        body.append(line(pad, y + s * 0.6, x1, y + s * 0.6, LINE, 1))
        y += s * 1.4
        bottom = y
        for i, (name, events, ptitle, a, b) in enumerate(phase_events):
            if wide:
                m, yb = phase_card_wide(pad, y, size.w - 2 * pad, f"Phase {i + 1}: {ptitle}", phase_card_rows(events, name),
                                        size)
            else:
                m, yb = ov_parts.card(pad, y, size.w - 2 * pad, f"Phase {i + 1}: {ptitle}", phase_card_rows(events, name),
                                      size, kicker=span_text(day(a), day(b)))
            body.append(core.layer("phase", str(i + 1), m, str(i + 1) == default_phase))
            bottom = max(bottom, yb)
        y = bottom
        desc = ("Five phases: 1, the first campaign on the Jetson Thor rig, June to early September; 2, the first models "
                "on the current rig, late September to 21 October; 3, the 220 demonstrations and the π0.5 retrains, 28 "
                "October to 10 November; 4, scoring and the Isaac models, 23 to 29 November; 5, review, code and Isaac "
                "Apple, 3 to 7 December. Each lane holds the marks of one kind of work.")
        return core.svg(sid, size, y + pad * 0.8, title, desc, body, "".join(defs))

    panel = Panel("all", title, draw(WIDE), draw(PHONE))
    present = {f or "none" for lane in LANES for _m, f, _n in marks[lane]}
    names = {"pi05": "π0.5", "isaac": "Isaac 0.5", "flux": "FLUX 3 Action", "none": "No model"}
    options = [core.Option(k, names[k], color=colour_of(None if k == "none" else k), default=True)
               for k in ("pi05", "isaac", "flux", "none") if k in present]
    kinds = {m.kind for lane in LANES for m, _f, _n in marks[lane]}
    rows = [core.Row("family", "Family", options, multi=True), kind_row(kinds),
            core.Row("phase", "Phase", [core.Option(str(i + 1), f"{i + 1}") for i in range(len(PHASES))])]
    body = core.explorer_body("fig-whole-project", rows, [panel], {"phase": default_phase}, "all")
    caption = ("The whole project on one axis, June to 12 December 2026: a lane per kind of work, a mark per training run, "
               "arm test, recording or piece of work, coloured by model family as on the <i>Family</i> buttons. The "
               "numbered bands are the phases of the chapters below.")
    return Drawn(body, caption, title)


# ── The decisions over time ────────────────────────────────────────────────────────────────
DECISION_SOURCES = [EVALUATION, MODELS, TRAINING, RESULTS, DEMOS, RIG, WEBSITE, CONVENTIONS, CONTEXT, WORKLOG, LABNOTES,
                    ISAAC_NOTE, MIGRATION, REVIEW]


@figure(1, "overview/decisions", "decisions-over-time", DECISION_SOURCES)
def decisions_over_time(data: core.Data) -> Drawn:
    for d in DECISIONS:
        says(data, d.source, d.phrase)
        for w in d.words:
            says(data, d.source, w)
        assert d.subject in SUBJECTS, d.subject
    first, last = day("2026-11-01"), day("2026-12-13")
    title = "The decisions on this page, by date and subject"
    days = sorted({x.date for x in DECISIONS})
    default_day = "2026-11-24"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"fig-decisions-over-time-{size.variant}"
        body = []
        label_w = 240 if wide else 0
        x0, x1 = pad + label_w, size.w - pad
        dw = (x1 - x0) / ((last - first).days + 1)
        # The wide drawing: every circle as large, the count inside it, so that circles of neighbouring days stand
        # side by side and none has to step up; the sentence that says so is in the caption.
        radius = (lambda n: s * 0.54) if wide else (lambda n: s * (0.62 + 0.17 * (n - 1) ** 0.5))
        assert not wide or 2 * radius(1) + 0.5 <= dw, "circles of neighbouring days would overlap"
        xd = lambda d: x0 + ((d - first).days + 0.5) * dw
        picks = ("2026-11-03", "2026-11-10", "2026-11-17", "2026-11-24", "2026-12-01", "2026-12-08") if wide else \
            ("2026-11-03", "2026-11-17", "2026-12-01")
        ticks = [day(x) for x in picks]
        y = pad
        for part in ([] if wide else
                     core.wrap_text("A circle is one day; its number, how many decisions that day", size.w - 2 * pad, s)):
            body.append(t(pad, y + s, part, s, SUB))
            y += s * 1.35
        y += s * (0.9 if wide else 1.3)
        for d in ticks:
            body.append(t(xd(d), y, short_day(d), s, DIM, "middle", mono=True))
        y += s * 0.8
        top = y
        rows = []
        for i, (key, name) in enumerate(SUBJECTS.items()):
            if wide:
                lines = ov_parts.wrap(name, label_w, s)
                h = s * (2.5 if len(lines) > 1 else 2.2)
                cy = y + h / 2
                for j, part in enumerate(lines):
                    rows.append(t(pad, cy + s * 0.35 + (j - (len(lines) - 1) / 2) * s * 1.2, part, s, INK))
            else:
                h = s * 3.7
                rows.append(t(pad, y + s * 1.15, name, s, INK))
                cy = y + s * 2.55
            by_day = {}
            for dcs in DECISIONS:
                if dcs.subject == key:
                    by_day.setdefault(day(dcs.date), []).append(dcs)
            # Circles of days too close to stand side by side step up, so none hides another's number.
            ends, level = [], {}
            for d, ds in sorted(by_day.items()):
                rr = radius(len(ds))
                k = next((i for i, e in enumerate(ends) if e + (0.5 if wide else 6) <= xd(d) - rr), len(ends))
                if k == len(ends):
                    ends.append(0)
                ends[k] = xd(d) + rr
                level[d] = k
            lift = 2 * max((radius(len(v)) for v in by_day.values()), default=0) + 10
            if level and max(level.values()):
                extra = max(level.values()) * lift
                h += extra
                cy += extra
            for d, ds in sorted(by_day.items()):
                n = len(ds)
                r = radius(n)
                tip = f"{short_day(d)}: " + "; ".join(x.title for x in ds)
                ccy = cy - level[d] * lift
                mark = (f'<circle cx="{xd(d):.1f}" cy="{ccy:.1f}" r="{r + 3:.1f}" fill="transparent"/>'
                        f'<circle cx="{xd(d):.1f}" cy="{ccy:.1f}" r="{r:.1f}" fill="{ACCENT}"/>')
                if n > 1:
                    mark += t(xd(d), ccy + s * 0.32, str(n), s * 0.9, core.BG, "middle", 700, mono=True)
                rows.append(core.clickable(f"<title>{esc(tip)}</title>{mark}", {"day": d.isoformat()},
                                           f"Show the decisions of {short_day(d)}"))
                rows.append(core.layer("day", d.isoformat(), f'<circle cx="{xd(d):.1f}" cy="{ccy:.1f}" r="{r + 4:.1f}" '
                                       f'fill="none" stroke="{INK}" stroke-width="2.5"/>', d.isoformat() == default_day))
            y += h
            if i < len(SUBJECTS) - 1:
                rows.append(line(pad, y, x1, y, LINE, 1, ' stroke-opacity="0.6"'))
        for d in ticks:
            body.append(line(xd(d), top, xd(d), y, LINE, 1, ' stroke-dasharray="2 4"'))
        body.extend(rows)
        body.append(line(pad, y + s * 0.6, x1, y + s * 0.6, LINE, 1))
        y += s * 1.4
        bottom = y
        for dd in days:
            these = [x for x in DECISIONS if x.date == dd]
            # The wide card names each subject as the page's chapters do, short enough for one line a decision.
            card_rows = [((SUBJECT_SHORT if wide else SUBJECTS)[x.subject], x.title) for x in these]
            m, yb = ov_parts.card(pad, y, size.w - 2 * pad, f"{short_day(day(dd))}: {len(these)} decision"
                                  f"{'s' if len(these) > 1 else ''}", card_rows, size, row_gap=0 if wide else 0.35)
            body.append(core.layer("day", dd, m, dd == default_day))
            bottom = max(bottom, yb)
        desc = "; ".join(f"{name}: " + ", ".join(f"{short_day(day(x.date))}, {x.title}" for x in DECISIONS if x.subject == key)
                         for key, name in SUBJECTS.items())
        return core.svg(sid, size, bottom + pad * 0.8, title, desc, body)

    panel = Panel("all", title, draw(WIDE), draw(PHONE))
    caption = (f"The {len(DECISIONS)} decisions this page shows, one row per subject, one column per day from 1 November "
               "to 13 December 2026. A circle holds the decisions of one day, its number how many; click it, or pick its "
               "day, to list them. "
               "The script checks each card's words and date against the record that keeps it.")
    rows = [core.Row("day", "Day", [core.Option(dd, short_day(day(dd))) for dd in days])]
    return Drawn(core.explorer_body("fig-decisions-over-time", rows, [panel], {"day": default_day}, "all"), caption, title)


# ── The glossary: the table and its slots, the colours ─────────────────────────────────────
def slot_map(data: core.Data) -> Drawn:
    """The table as every page draws it: left rack, bin, right rack, slots 1 to 6 from left to right."""
    w = data.json("ws220.json")
    o = data.json("october.json")["coverage"]
    assert w["slots"] == [f"{r}{n}" for r in "LR" for n in range(1, 7)], "the slot list changed"
    for src in (w, o):
        assert src["heldout_sources"] == ["L2", "L5", "R2", "R5"], "held-out sources changed"
        assert src["heldout_destinations"] == ["L2", "L4", "L5", "R2", "R4", "R5"], "held-out destinations changed"
    says(data, RIG, "Every page draws it the same way: left rack, bin, right rack, slots 1 to 6 from left to right in each")
    says(data, RIG, "Move the vial from position 3 of the right rack to slot 6 of the left rack.")
    says(data, RIG, "Slot 1 is the one nearest the follower arm.")
    held_dst = {x[1] for x in w["heldout_destinations"]}
    held_src = {x[1] for x in w["heldout_sources"]}
    title = "The table: two racks of six slots and the bin, and which slots the demonstrations use"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"slot-map-{size.variant}"
        pid = f"{sid}-hatch"
        defs = hatch(pid, ACCENT) + (f'<marker id="{sid}-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" '
                                     f'markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{INK}"/></marker>')
        body = []

        def trained_sw(x, base, sz):
            return f'<circle cx="{x + sz * 0.6:.1f}" cy="{base - sz * 0.35:.1f}" r="{sz * 0.5:.1f}" fill="{ACCENT}"/>'

        def held_sw(x, base, sz):
            return (f'<circle cx="{x + sz * 0.6:.1f}" cy="{base - sz * 0.35:.1f}" r="{sz * 0.5:.1f}" fill="url(#{pid})" '
                    f'stroke="{ACCENT}" stroke-width="1.5" stroke-dasharray="4 3"/>')

        leg, y = Legend([(trained_sw, "trained destination: slots 1, 3, 6", "trained: 1, 3, 6"),
                         (held_sw, "held-out destination: slots 2, 4, 5", "held out: 2, 4, 5")]).draw(size, pad)
        body.append(leg)
        hole, gap = (34, 12) if wide else (24, 8)
        rack_w, rack_h = 6 * hole + 7 * gap, hole + 2 * gap
        bin_w = 120 if wide else 96
        if wide:
            y += 96  # room for the arrow's arc
            total = 2 * rack_w + bin_w + 2 * 48
            lx = (size.w - total) / 2
            racks = {"L": (lx, y), "R": (lx + rack_w + 48 + bin_w + 48, y)}
            bin_xy = (lx + rack_w + 48, y)
            bottom = y + rack_h + s * 2.9
        else:
            y += s * 3.4
            lx = size.w - pad - rack_w
            racks = {"L": (lx, y)}
            bin_xy = (pad, y + rack_h + s * 1.6)
            racks["R"] = (lx, bin_xy[1] + rack_h + s * 1.6)
            bottom = racks["R"][1] + rack_h + s * 2.9
        centres = {}
        for side, (rx, ry) in racks.items():
            body.append(rect(rx, ry, rack_w, rack_h, core.BG, LINE, 1.5, rx=8))
            above = not wide and side == "L"
            name_y = ry - s * 1.75 if above else ry + rack_h + s * 2.6
            body.append(t(rx, name_y, "left rack" if side == "L" else "right rack", s, SUB))
            for n in range(1, 7):
                cx, cy = rx + gap + hole / 2 + (n - 1) * (hole + gap), ry + rack_h / 2
                centres[f"{side}{n}"] = (cx, cy)
                if str(n) in held_dst:
                    el = (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{hole / 2:.1f}" fill="url(#{pid})" stroke="{ACCENT}" '
                          f'stroke-width="1.5" stroke-dasharray="4 3"/>')
                    tip = f"{side}{n}: held out as a destination" + (" and as a source" if str(n) in held_src else
                                                                      "; a source in the demonstrations")
                else:
                    el = f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{hole / 2:.1f}" fill="{ACCENT}"/>'
                    tip = f"{side}{n}: a source and a destination in the demonstrations"
                body.append(f"<g><title>{esc(tip)}</title>{el}</g>")
                ly = ry - s * 0.45 if above else ry + rack_h + s * 1.2
                body.append(t(cx, ly, f"{side}{n}", s, INK, "middle", 600, mono=True))
        bx, by = bin_xy
        body.append(rect(bx, by, bin_w, rack_h, core.BG, SUB, 1.5, rx=8, extra=' stroke-dasharray="6 4"'))
        body.append(t(bx + bin_w / 2, by + rack_h / 2 + s * 0.35, "bin", s, INK, "middle", 600))
        (ax, ay), (bx2, by2) = centres["R3"], centres["L6"]
        if wide:
            peak = ay - hole / 2 - 110
            path = f"M{ax:.1f} {ay - hole / 2 - 4:.1f}C{ax:.1f} {peak:.1f} {bx2:.1f} {peak:.1f} {bx2:.1f} {by2 - hole / 2 - 7:.1f}"
        else:
            path = (f"M{ax:.1f} {ay - hole / 2 - 4:.1f}C{ax:.1f} {ay - hole - 30:.1f} {bx2:.1f} {by2 + hole + 30:.1f} "
                    f"{bx2:.1f} {by2 + hole / 2 + 7:.1f}")
        body.append(f'<path d="{path}" fill="none" stroke="{INK}" stroke-width="2.2" marker-end="url(#{sid}-arrow)"/>')
        y = bottom + s * 2.4
        cmd = "“Move the vial from position 3 of the right rack to slot 6 of the left rack.”"
        for part in core.wrap_text(f"The arrow is the move R3 → L6. One recorded command for it: {cmd}", size.w - 2 * pad, s):
            body.append(t(pad, y, part, s, INK))
            y += s * 1.35
        y += s * 0.3
        facts = ["Sources in the demonstrations: slots 1, 3, 4 and 6; never 2 or 5.",
                 "Destinations: slots 1, 3 and 6 and the bin; never 2, 4 or 5.",
                 "The bin is only a destination. Slot 1 is the one nearest the arm."]
        for f in facts:
            for part in core.wrap_text(f, size.w - 2 * pad, s):
                body.append(t(pad, y, part, s, SUB))
                y += s * 1.35
        if wide:
            body.append(core.schematic(size))
        else:  # on a phone the legend fills the top line, so the mark stands under the facts
            body.append(t(size.w - pad, y + s * 0.4, "schematic", s, DIM, "end", italic=True))
            y += s * 1.4
        desc = ("Left rack with slots L1 to L6, the bin, right rack with slots R1 to R6. Slots 1, 3 and 6 of each rack are "
                "trained destinations; slots 2, 4 and 5 are held-out destinations, and slots 2 and 5 are never a source. "
                "An arrow shows the move R3 to L6.")
        return core.svg(sid, size, y + pad * 0.3, title, desc, body, defs)

    # A small diagram: the racks and the bin need 840 units, so it stands narrower than the column.
    panel = Panel("all", title, draw(core.wide(880)), draw(PHONE))
    caption = ("The table drawn as every page draws it, not to scale: the left rack, the bin, the right rack, slots 1 to "
               "6 from left to right in each, left and right seen from the follower arm. A slot's fill gives its role as a "
               "destination in the 100 and the 220 demonstrations: solid, trained; hatched with a dashed edge, held out. "
               "The held-out lists are read from <code>src/data/ws220.json</code> and <code>src/data/october.json</code>.")
    return Drawn(core.static_body(panel), caption, title)


figure(3, "overview/glossary", "slot-map", ["ws220.json", "october.json", RIG])(slot_map)


COLOUR_ROWS = [  # MEANINGS key, the conventions' name, the conventions' meaning
    ("pi05", "Blue", "π0.5 models"),
    ("isaac", "Violet", "Isaac 0.5 models"),
    ("flux", "Orange", "FLUX 3 Action models"),
    ("single", "Teal, the accent", "the one series of a figure that shows a single kind"),
    ("shared", "Grey", "shared, or not tested"),
    ("problem", "Red", "a problem, with a label; never a series"),
]


@figure(10, "overview/glossary", "colour-key", [CONVENTIONS])
def colour_key(data: core.Data) -> Drawn:
    for _key, name, meaning in COLOUR_ROWS:
        says(data, CONVENTIONS, f"| {name} | {meaning} |")
    says(data, CONVENTIONS, "trained slots solid, held-out slots hatched with a dashed edge, untried slots a dashed grey outline")
    title = "The colours and fills of the documentation's figures"

    def draw(size: Size) -> str:
        wide = size.variant == "wide"
        s, pad = size.label, size.pad
        sid = f"colour-key-{size.variant}"
        pid = f"{sid}-hatch"
        body = []
        y = pad + s
        body.append(t(pad, y, "Colour: one meaning on every page", s, SUB))
        y += s * 2.1
        cols = 2 if wide else 1
        col_w = (size.w - 2 * pad) / cols
        for start in range(0, len(COLOUR_ROWS), cols):
            heights = []
            for c, (key, name, meaning) in enumerate(COLOUR_ROWS[start:start + cols]):
                color = core.MEANINGS[key][0]
                cx = pad + c * col_w
                if key == "problem":
                    a, b = cx + s * 0.3, cx + s * 1.2
                    body.append(f'<path d="M{a:.1f} {y - s * 0.85:.1f}L{b:.1f} {y + s * 0.05:.1f}M{b:.1f} {y - s * 0.85:.1f}'
                                f'L{a:.1f} {y + s * 0.05:.1f}" stroke="{color}" stroke-width="3" stroke-linecap="round"/>')
                else:
                    body.append(rect(cx, y - s * 0.95, s * 1.5, s * 1.3, color, rx=3))
                lines = core.wrap_text(f"{name}: {meaning}", col_w - s * 3, s)
                for j, part in enumerate(lines):
                    body.append(t(cx + s * 2.2, y + j * s * 1.3, part, s, INK))
                heights.append(len(lines) * s * 1.3 + s * 0.8)
            y += max(heights)
        y += s * 0.9
        body.append(t(pad, y, "Fill: the role of a rack slot", s, SUB))
        y += s * 2.1
        fills = [("solid", "trained slot: 1, 3 or 6"), ("hatched", "held-out slot: 2, 4 or 5"), ("untried", "not tried")]
        fx = pad
        for kind, label in fills:
            box = (fx, y - s * 0.95, s * 1.5, s * 1.3)
            if kind == "solid":
                body.append(rect(*box, ACCENT, rx=3))
            elif kind == "hatched":
                body.append(rect(*box, f"url(#{pid})", ACCENT, 1.5, rx=3, extra=' stroke-dasharray="5 3"'))
            else:
                body.append(rect(*box, "none", DIM, 1.5, rx=3, extra=' stroke-dasharray="3 3"'))
            body.append(t(fx + s * 2.2, y, label, s, INK))
            if wide:
                fx += s * 4.4 + text_width(label, s)
            else:
                y += s * 2.0
        if wide:
            y += s * 1.2
        desc = "; ".join(f"{name}: {meaning}" for _k, name, meaning in COLOUR_ROWS) + \
            ". Trained slots solid, held-out slots hatched with a dashed edge, untried slots a dashed grey outline."
        return core.svg(sid, size, y + pad * 0.3, title, desc, body, hatch(pid, ACCENT))

    # A key of six colours and three fills: it stands narrower than the column.
    panel = Panel("all", title, draw(core.wide(900)), draw(PHONE))
    caption = ("The colour table of the development conventions, drawn with the colours the figures use "
               "(<code>MEANINGS</code> in <code>scripts/docs_figures/core.py</code>). Hue marks the model family; the "
               "role of a rack slot is told by fill, never by hue. Blue and violet are close for a reader with a colour "
               "deficiency, so every π0.5 and Isaac mark is named in text as well.")
    return Drawn(core.static_body(panel), caption, title)
