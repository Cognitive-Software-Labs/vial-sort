"""Vial-sort prompts <-> moves. Shared by rollout_logged.py, which runs a session, and assess_rollouts.py, which scores it.

A move is ((rack, slot), (rack, slot) | ('bin', None)) with rack 'left' | 'right'.
parse_move reads every wording in the training data (100/100 of data/vial-sort-ws100,
whose prompts use ~12 paraphrases: "position 3", "the sixth slot", "hole 3", "the trash").
"""

import re

ORDINALS = {"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6, "last": 6}


def _place(phrase):
    """('left'|'right', slot) or ('bin', None) from one half of a prompt, else None."""
    p = phrase.lower()
    if re.search(r"\b(?:bin|trash)\b", p):
        return ("bin", None)
    racks = set(re.findall(r"\b(left|right)\b", p))
    nums = re.findall(r"\b([1-6])\b", p) + [ORDINALS[w] for w in re.findall(r"\b(" + "|".join(ORDINALS) + r")\b", p)]
    if len(racks) != 1 or len(nums) != 1:
        return None
    return (racks.pop(), int(nums[0]))


def parse_move(text):
    """(source, destination) of a prompt in any of the training wordings, else None."""
    m = re.match(r"(.*)\b(?:to|into)\b(.*)$", (text or "").strip(), re.I | re.S)  # greedy: splits at the last 'to'
    if not m:
        return None
    src, dst = _place(m.group(1)), _place(m.group(2))
    if src is None or src[0] == "bin" or dst is None:
        return None
    return src, dst


def parse_codes(args):
    """'R3 L1', 'r3>l1', 'R3 -> bin' -> (source, destination), else None."""
    m = re.fullmatch(r"\s*([LR])\s*([1-6])\s*(?:->|>|to|,)?\s*(?:([LR])\s*([1-6])|(bin|b))\s*", args, re.I)
    if not m:
        return None
    rack = {"l": "left", "r": "right"}
    dst = ("bin", None) if m.group(5) else (rack[m.group(3).lower()], int(m.group(4)))
    return (rack[m.group(1).lower()], int(m.group(2))), dst


def place_code(place):
    return "bin" if place[0] == "bin" else f"{place[0][0].upper()}{place[1]}"


def code(move):
    return f"{place_code(move[0])} -> {place_code(move[1])}"


def canonical(move):
    (sr, ss), (dr, ds) = move
    head = f"Move the vial from position {ss} of the {sr} rack"
    return f"{head} to the bin." if dr == "bin" else f"{head} to slot {ds} of the {dr} rack."
