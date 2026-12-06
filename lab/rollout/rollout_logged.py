"""``lerobot-rollout`` that writes down everything a session does.

    ROLLOUT_SESSION_DIR=outputs/pi05_rollouts/_sessions/<name> \\
        lab/.venv/bin/python lab/rollout/rollout_logged.py <the usual lerobot-rollout args>

lab/rollout/pi05.sh and lab/rollout/flux.sh launch every session this way.

Why: on 2026-10-21 a day of takes could not be assessed from the recordings alone.
Nothing said which sessions ran --rtc, two sessions died inside a second without a
trace, interactive mode drops every log line below ERROR, and 3 of 9 typed prompts
were not what the operator meant ("of left rack", "slot 6 of the left rack" for R6).

Files in $ROLLOUT_SESSION_DIR (a sibling of the recording -- lerobot-rollout refuses
to create a dataset in a folder that already exists):
  session.json   checkpoint, its training data, sync/RTC, action steps, duration,
                 launch task, cameras, port, host, start time
  events.jsonl   every typed line, task change, take start/end, reset, failure and
                 note, with wall time and take number (take N = episode N of the recording)
  console.log    everything the session printed, timestamped (cadence summaries included)
  lerobot.log    all INFO+ logs, including the ones interactive mode keeps off the terminal

Commands it adds to the session:
  /t R3 L1      set the task by slot codes; the checkpoint's own training sentence is used
  /go R3 bin    the same, then /start
  /note <text>  a note on the last take -- a plain line without '/' works too
  /raw <text>   set the instruction exactly as typed, unchecked
and /subtask is checked against the checkpoint's training prompts: the move is echoed
as a code (L1 -> R6) so a wrong digit is visible before /start, the wording is
replaced by the training sentence for that move, untrained moves are flagged, and
text with no readable move is not sent at all (/raw sends it on purpose).
"""

import contextlib
import datetime
import json
import logging
import os
import re
import socket
import sys
import threading
import time
from collections import Counter
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evaluation"))  # vial_prompts
from vial_prompts import canonical, code, parse_codes, parse_move  # noqa: E402

from lerobot.rollout import interactive as I
from lerobot.scripts import lerobot_rollout as R

SESSION = Path(os.environ.get("ROLLOUT_SESSION_DIR") or f"outputs/rollout_sessions/{time.strftime('%Y%m%d_%H%M%S')}")
T0 = time.time()
_lock = threading.Lock()
_take = -1  # current or last take; -1 before the first /start


# ── prompts ──────────────────────────────────────────────────────────────────

def training_prompts(policy_path):
    """{prompt: episodes} of the checkpoint's training data; {} when it is not on disk."""
    root = os.environ.get("ROLLOUT_TRAIN_ROOT")
    try:
        if not root:
            root = json.loads((Path(policy_path) / "train_config.json").read_text())["dataset"]["root"]
        eps = pd.read_parquet(Path(root) / "meta/episodes", columns=["tasks"])
        return dict(Counter(t for ts in eps["tasks"] for t in ts)), str(root)
    except Exception:
        return {}, root


PROMPTS, TRAIN_ROOT = {}, None
MOVES = Counter()


def wording(move):
    """The training sentence for a move: canonical when trained that way, else its most used wording."""
    c = canonical(move)
    if not PROMPTS or c in PROMPTS:
        return c
    same = [(n, p) for p, n in PROMPTS.items() if parse_move(p) == move]
    return max(same)[1] if same else c


def describe(move):
    """'trained: N episodes' or why the move is outside the training data."""
    if not PROMPTS:
        return "(training prompts not on disk -- not checked)"
    if MOVES[move]:
        return f"trained: {MOVES[move]} episodes of this move"
    (sr, ss), (dr, ds) = move
    srcs = {s for s, _ in MOVES}
    dsts = {d for _, d in MOVES}
    if sr == dr:
        why = f"a {sr} -> {dr} move; every training move goes to the other rack or the bin"
    elif (sr, ss) not in srcs:
        why = f"position {ss} of the {sr} rack is never a training source"
    elif (dr, ds) not in dsts:
        why = f"slot {ds} of the {dr} rack is never a training destination"
    else:
        why = "this source/destination pair is not in the training data"
    return f"!! NEVER TRAINED: {why}"


# ── session files ────────────────────────────────────────────────────────────

def event(kind, **kw):
    rec = {"wall": datetime.datetime.now().isoformat(timespec="milliseconds"),
           "t": round(time.time() - T0, 3), "take": _take, "kind": kind, **kw}
    with _lock, open(SESSION / "events.jsonl", "a") as f:
        f.write(json.dumps(rec) + "\n")


def console(text):
    stamp = datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3]
    with _lock, open(SESSION / "console.log", "a") as f:
        for line in text.splitlines() or [""]:
            f.write(f"{stamp}  {line}\n")


def _arg(name):
    for a in sys.argv[1:]:
        if a.startswith(f"--{name}="):
            return a.split("=", 1)[1]
    return None


def manifest():
    policy = _arg("policy.path") or ""
    step = re.search(r"/(\d{6})/", policy + "/")
    train = {}
    with contextlib.suppress(Exception):
        tc = json.loads((Path(policy) / "train_config.json").read_text())
        train = {k: tc.get(k) for k in ("steps", "batch_size", "output_dir")} | {
            "dataset_root": tc["dataset"].get("root"), "dataset_repo_id": tc["dataset"].get("repo_id")}
    cams = _arg("robot.cameras")
    with contextlib.suppress(Exception):
        cams = json.loads(cams)
    return {
        "started": datetime.datetime.now().isoformat(timespec="seconds"),
        "host": socket.gethostname(),
        "launcher": os.environ.get("ROLLOUT_LAUNCHER"),
        "checkpoint": policy,
        "step": int(step.group(1)) if step else None,
        "inference": _arg("inference.type") or "sync",
        "n_action_steps": _arg("policy.n_action_steps"),
        "duration_s": _arg("duration"),
        "fps": _arg("fps"),
        "task": _arg("task"),
        "recording": _arg("dataset.root"),
        "robot_port": _arg("robot.port"),
        "cameras": cams,
        "training": train,
        "training_prompts": {"root": TRAIN_ROOT, "distinct": len(PROMPTS)},
        "argv": sys.argv[1:],
    }


# ── hooks into the interactive session ───────────────────────────────────────

def _set_task(self, move, typed=None):
    text = typed if typed in PROMPTS else wording(move)
    self._print(f"TASK  {code(move)}   \"{text}\"\n      {describe(move)}"
                + (f"\n      (wording replaced -- you typed \"{typed}\")" if typed is not None and typed != text else ""))
    event("task", code=code(move), text=text, typed=typed, trained_episodes=MOVES[move] if PROMPTS else None)
    self._cmd_subtask(I.InteractiveCommand("subtask", text))


def _cmd_t(self, cmd, start):
    move = parse_codes(cmd.args)
    if move is None:
        self._print("Usage: /t R3 L1   (source, then destination: L1..L6, R1..R6 or bin)")
        return
    _set_task(self, move)
    if start:
        self._cmd_start(I.InteractiveCommand("start"))


def _note(self, text):
    text = text.strip()
    if not text:
        self._print("Usage: /note <what happened on the last take>")
        return
    event("note", text=text)
    self._print(f"Noted for take {_take}: {text}" if _take >= 0 else f"Noted (before the first take): {text}")


def _cmd_raw(self, cmd):
    event("task", code=None, text=cmd.args, typed=cmd.args, raw=True)
    self._cmd_subtask(I.InteractiveCommand("subtask", cmd.args))


_orig_init = I.InteractiveSession.__init__
_orig_handle = I.InteractiveSession._handle_line
_orig_event = I.InteractiveSession._on_event
_orig_print = I.InteractiveSession._print


def _init(self, *a, **kw):
    _orig_init(self, *a, **kw)
    self._commands["t"] = (lambda c: _cmd_t(self, c, start=False), " R3 L1",
                           "set the task by slot codes (R3 L1, L6 bin) -- uses the training sentence")
    self._commands["go"] = (lambda c: _cmd_t(self, c, start=True), " R3 L1", "same as /t, then /start")
    self._commands["note"] = (lambda c: _note(self, c.args), " <text>",
                              "note what happened on the last take (a plain line works too)")
    self._commands["raw"] = (lambda c: _cmd_raw(self, c), " <text>", "set the instruction exactly as typed, unchecked")


def _handle_line(self, line):
    console(f"> {line}")
    event("input", line=line)
    if not line.startswith("/"):
        return _note(self, line)
    cmd = I.parse_command(line)
    if cmd is not None and cmd.name == "subtask" and cmd.args:
        typed = I._strip_quotes(cmd.args)
        move = parse_move(typed)
        if move is not None:
            return _set_task(self, move, typed=typed)
        self._print("!! NOT SENT: could not read a move (source slot -> destination) from this, so it is no "
                    "training prompt. /t R3 L1 builds one; /raw <text> sends text as typed.")
        event("task_refused", typed=typed)
        return
    _orig_handle(self, line)


def _on_event(self, ev, payload=None):
    global _take
    if ev is I.RolloutEvent.SEGMENT_STARTED:
        _take += 1
    task = self.controller.task
    event("event", name=ev.name, task=task)
    if ev in (I.RolloutEvent.ENGINE_FAILED, I.RolloutEvent.STRATEGY_FAILED):
        event("failure", name=ev.name, traceback=self.controller.failure_traceback)
    _orig_event(self, ev, payload)
    if ev is I.RolloutEvent.SEGMENT_STARTED:
        move = parse_move(task or "")
        self._print(f"take {_take}: " + (f"{code(move)}   {describe(move)}" if move else f"{task!r} (no move read)"))


def _print(message):
    console(message)
    _orig_print(message)


@contextlib.contextmanager
def _terminal_errors_only():
    """In place of interactive mode's muting: the terminal still shows only ERROR and up,
    but the records are kept in lerobot.log instead of being dropped."""
    raised = []
    loggers = [logging.root] + [lg for lg in logging.root.manager.loggerDict.values() if isinstance(lg, logging.Logger)]
    for lg in loggers:
        for h in lg.handlers:
            if isinstance(h, logging.StreamHandler) and not isinstance(h, logging.FileHandler) and h.level < logging.ERROR:
                raised.append((h, h.level))
                h.setLevel(logging.ERROR)
    try:
        yield
    finally:
        for h, level in raised:
            h.setLevel(level)


_orig_init_logging = R.init_logging


def _init_logging(*a, **kw):
    _orig_init_logging(*a, log_file=SESSION / "lerobot.log", file_level="INFO", **kw)
    logging.captureWarnings(True)


def install():
    global PROMPTS, TRAIN_ROOT, MOVES
    SESSION.mkdir(parents=True, exist_ok=True)
    PROMPTS, TRAIN_ROOT = training_prompts(_arg("policy.path") or "")
    MOVES = Counter()
    for p, n in PROMPTS.items():
        mv = parse_move(p)
        if mv is not None:
            MOVES[mv] += n
    I.InteractiveSession.__init__ = _init
    I.InteractiveSession._handle_line = _handle_line
    I.InteractiveSession._on_event = _on_event
    I.InteractiveSession._print = staticmethod(_print)
    I._mute_system_output = _terminal_errors_only
    R.init_logging = _init_logging


if __name__ == "__main__":
    install()
    (SESSION / "session.json").write_text(json.dumps(manifest(), indent=2))
    launch = parse_move(_arg("task") or "")
    print(f"session log: {SESSION}/  (session.json, events.jsonl, console.log, lerobot.log)")
    if launch:
        print(f"launch task: {code(launch)}   {describe(launch)}")
    print("extra commands: /t R3 L1 (set task by codes)  /go R3 L1 (set + start)  /note <text>  /raw <text>\n")
    event("session_start", manifest="session.json")
    code_ = 0
    try:
        R.main()
    except SystemExit as e:
        code_ = e.code
        raise
    except BaseException as e:
        code_ = repr(e)
        raise
    finally:
        event("session_end", exit=code_)
