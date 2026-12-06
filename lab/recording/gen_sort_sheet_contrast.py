#!/usr/bin/env python3
"""Generate the CONTRASTIVE workstation vial-sort sheet (deterministic, seed=7).

WHY (proven 2026-10-21 with lab/evaluation/probes/probe_shortcut.py). SORT_SHEET_WS recorded ONE
destination per run and moved the bin / changed the light between runs, so the scene
alone named the destination: the first frame finds another episode with the same
destination 80-91% of the time (chance 15%), and pi05 follows the camera images, not
the prompt (all cameras swapped -> follows them 81%; destination swapped in the prompt
-> 19%, the same as no prompt). Even v5, with the racks frozen and the bin fixed, still
leaked 55% on cam_top (chance 14%): a sitting drifts in ways nobody sees. So nothing
that changes from episode to episode may line up with the destination -- shuffling the
episodes AFTER recording can't help, the leak is inside each episode's frames.

THE FIX = TRIPLETS. One run = one layout + one source vial, recorded THREE times with
three different destinations, the vial put back between episodes. Same pixels,
different prompt, different place: only the prompt can tell them apart. Each triplet:
  * a SAME-rack move -- never in SORT_SHEET_WS, where the destination was always the
    other rack, so "left"/"right" never had to be read
  * the SAME slot number on the OTHER rack -- only the rack word differs
  * the bin, or another slot on the other rack -- only the number differs
Destinations, colours and sources are balanced, and each sitting is balanced on its own.
The first distractor is the target's colour, on the source rack, at the number of a
destination when it can be: neither the colour nor a number alone finds the target.

Same 7 destinations as SORT_SHEET_WS (slots 1/3/6 + bin; 2/4/5 stay held out) and the
same sources 1/3/4/6, so the 100 old episodes keep counting.

LABEL. lerobot-record takes one --dataset.single_task per run. A run is one SOURCE, so
the recorded label is the source only ("Move the vial from position 4 of the right
rack."); lab/recording/relabel_prompts.py --sheet writes the full canonical prompt per episode
afterwards, from this sheet.

Run:  lab/.venv/bin/python lab/recording/gen_sort_sheet_contrast.py [--triplets 50] [--sittings 2]
"""
import argparse
import os
import random
from collections import Counter
from pathlib import Path

SEED = 7
COLORS = {"R": "red", "C": "cyan", "G": "dark green"}
LETTERS = list(COLORS)                       # R C G -- 3 physical vials of each
MAX_PER_RACK = 3
DEST_SLOTS = [1, 3, 6]                       # as SORT_SHEET_WS (2/4/5 held out)
SOURCE_SLOTS = [1, 3, 4, 6]                  # as SORT_SHEET_WS (2/5 held out)
RACKS = ["left", "right"]
BIN = ("bin", None)
DESTS = [(r, s) for r in RACKS for s in DEST_SLOTS] + [BIN]
SOURCES = [(r, s) for r in RACKS for s in SOURCE_SLOTS]
EPS_PER_RUN = 3
OUT = os.path.relpath(Path(__file__).resolve().parents[1] / "recording/sheets/SORT_SHEET_WS_CONTRAST.txt")


def other_rack(r):
    return "left" if r == "right" else "right"


def dest_label(d):
    return "BIN" if d == BIN else f"{d[0].upper()} pos {d[1]}"


def run_label(src):
    """The label passed to lerobot-record: the SOURCE only, constant over the triplet."""
    return f"Move the vial from position {src[1]} of the {src[0]} rack."


def least(rng, items, *counters):
    """The item with the lowest weighted count (earlier counters weigh more), random ties."""
    def key(x):
        return sum(c[x] * 10 ** (len(counters) - k) for k, c in enumerate(counters)) + rng.random()
    return min(items, key=key)


def pick_dests(rng, src, sit, tot):
    """Same-rack slot w, slot w on the other rack, and the bin or another other-rack slot."""
    s_rack, s_slot = src
    o_rack = other_rack(s_rack)
    trios = []
    for w in DEST_SLOTS:
        if abs(w - s_slot) < 2:              # not the source itself, nor right beside it
            continue
        for third in [BIN] + [(o_rack, d) for d in DEST_SLOTS if d != w]:
            trios.append(((s_rack, w), (o_rack, w), third))
    return list(min(trios, key=lambda t: sum(3 * sit[d] + tot[d] for d in t) + rng.random()))


def build_layout(rng, target, src, trio):
    """(left[6], right[6]) under SORT_SHEET_WS's physical rules: every vial spaced (no two
    adjacent), each destination slot empty with both neighbours free, <=3 vials per rack,
    <=3 of any colour. 2-4 distractors."""
    slots = {r: [None] * 6 for r in RACKS}
    slots[src[0]][src[1] - 1] = target + "*"
    forbidden = {(r, s - 1 + k) for r, s in trio if r != "bin" for k in (-1, 0, 1)}
    colour = Counter({target: 1})
    per_rack = Counter({src[0]: 1})

    def legal(r, i):
        if not 0 <= i < 6 or slots[r][i] or (r, i) in forbidden or per_rack[r] >= MAX_PER_RACK:
            return False
        return not ((i > 0 and slots[r][i - 1]) or (i < 5 and slots[r][i + 1]))

    def place(r, i, c):
        slots[r][i] = c
        colour[c] += 1
        per_rack[r] += 1

    x = rng.random()
    want = 4 if x < 0.30 else 3 if x < 0.70 else 2
    # 1) the decoy: target's colour, source rack, at a destination's number if possible
    digits = {s for r, s in trio if r != "bin"}
    on_src = [(src[0], i) for i in range(6) if legal(src[0], i)]
    pool = ([c for c in on_src if c[1] + 1 in digits] or on_src
            or [(r, i) for r in RACKS for i in range(6) if legal(r, i)])
    decoy = None
    if pool:
        decoy = rng.choice(pool)
        place(*decoy, target)
    # 2) the rest, any colour
    cells = [(r, i) for r in RACKS for i in range(6)]
    rng.shuffle(cells)
    for r, i in cells:
        if sum(per_rack.values()) - 1 >= want:
            break
        avail = [c for c in LETTERS if colour[c] < 3]
        if legal(r, i) and avail:
            place(r, i, rng.choice(avail))
    named = decoy is not None and decoy[0] == src[0] and decoy[1] + 1 in digits
    return slots["left"], slots["right"], named


def fmt_row(row):
    return " ".join(f"{(c if c else '.'):<2}" for c in row).rstrip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--triplets", type=int, default=50)
    ap.add_argument("--sittings", type=int, default=2)
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    rng = random.Random(SEED)
    n_runs, n_eps = a.triplets, a.triplets * EPS_PER_RUN
    sizes = [a.triplets // a.sittings + (k < a.triplets % a.sittings) for k in range(a.sittings)]

    lines = []
    P = lines.append
    P("=" * 78)
    P(f" SORT_SHEET_WS_CONTRAST -- contrastive vial-sort sheet (generated, seed={SEED})")
    P(" adds to the 100 episodes of SORT_SHEET_WS: same racks, slots, prompt grammar")
    P("=" * 78)
    P("")
    P("WHY: in SORT_SHEET_WS every run had ONE destination and the bin/light changed")
    P("between runs, so the camera picture told pi05 where to go and it never read the")
    P("destination in the prompt (lab/evaluation/probes/probe_shortcut.py, 2026-10-21). Here the")
    P("SAME scene goes to DIFFERENT places, so only the prompt can tell them apart.")
    P("")
    P("ONE RUN = ONE TRIPLET = 3 episodes:")
    P("  * set the vials ONCE, exactly as shown -- the three lines are the same scene")
    P("  * episode 1: move the * vial to the first destination")
    P("  * PUT THAT VIAL BACK in its * slot, HOME the arm")
    P("  * episode 2: same vial, second destination. Put it back, home.")
    P("  * episode 3: same vial, third destination")
    P("Every triplet has a SAME-rack move, the SAME number on the other rack, and the")
    P("bin or another number. The order inside a triplet is shuffled: go by the line.")
    P("")
    P("KEEP FIXED for every episode of every sitting (and for the rollouts later):")
    P("  * racks AND the BIN taped down -- the bin does NOT move in this sheet")
    P("  * light: the same lamps on, blinds closed, no daylight")
    P("  * cameras untouched; check with  lab/.venv/bin/python lab/rig/ws_cams.py snap")
    P("  * you: teleoperate from ONE spot outside the wrist and left_bottom views")
    P("    (pi05 learned 'operator leans in = go' from the last recording)")
    P("")
    P(f"{n_runs} triplets = {n_eps} episodes in {a.sittings} sittings. Every sitting has every")
    P("destination, colour and source in it, so a break between sittings (or a different")
    P("day) can't line up with any destination.")
    P("Episodes are 0-indexed = lerobot episode_index.")
    P("")
    P("HOW TO READ:  ep 000 | L: R* .  G  .  .  .  | R: .  C  .  .  .  . | -> RIGHT pos 3")
    P("  6 cols/rack = slots 1..6.  . = empty.  R=red C=cyan G=dark-green.")
    P("  * = the vial to grasp.  '-> DEST' = where it goes THIS episode.")
    P("  The * vial's colour is NOT unique -- go by the SLOT, like the policy has to.")
    P("")
    P("PERSPECTIVE (same as SORT_SHEET_WS, from the FOLLOWER ARM):")
    P("  LEFT rack  = left of the arm  = TOP rack in top_down.")
    P("  RIGHT rack = right of the arm = BOTTOM rack in top_down.")
    P("  Slot 1 = nearest the arm (leftmost in top_down), slot 6 = farthest.")
    P("")
    P("LABELS: the recorded label is the run's SOURCE only. After the last run, once:")
    P("    lab/.venv/bin/python lab/recording/relabel_prompts.py data/<new> data/<new>_canon \\")
    P(f"        --sheet {a.out}")
    P("writes \"Move the vial from position S of the X rack to slot D of the Y rack.\"")
    P("(or \"... to the bin.\") per episode. Screen it before any training:")
    P("    lab/.venv/bin/python lab/evaluation/probes/probe_shortcut.py --data-only \\")
    P(f"        --root data/<new>_canon --sheet {a.out}")

    tot, src_tot, col_tot = Counter(), Counter(), Counter()
    sit_dest = []
    kinds, named_n, run_i, ep = Counter(), 0, 0, 0
    for k, size in enumerate(sizes):
        sit, sit_src = Counter(), Counter()
        P("")
        P("-" * 78)
        P(f"  SITTING {k + 1}  (runs {run_i + 1:02d}-{run_i + size:02d}, "
          f"eps {ep:03d}-{ep + size * EPS_PER_RUN - 1:03d})")
        P("-" * 78)
        for _ in range(size):
            src = least(rng, SOURCES, sit_src, src_tot)
            trio = pick_dests(rng, src, sit, tot)
            target = least(rng, LETTERS, Counter({c: sum(col_tot[(c, d)] for d in trio) for c in LETTERS}))
            left, right, named = build_layout(rng, target, src, trio)
            named_n += named
            for c in (sit_src, src_tot):
                c[src] += 1
            for d in trio:
                sit[d] += 1
                tot[d] += 1
                col_tot[(target, d)] += 1
                kinds["bin" if d == BIN else "same-rack" if d[0] == src[0] else "other-rack"] += 1
            run_i += 1
            P("")
            P(f'RUN {run_i:02d}/{n_runs}   "{run_label(src)}"   [SITTING {k + 1}]')
            for d in rng.sample(trio, len(trio)):
                P(f"  ep {ep:03d} | L: {fmt_row(left)} | R: {fmt_row(right)} | -> {dest_label(d)}")
                ep += 1
        sit_dest.append(sit)

    def row(c):
        return " ".join(f"{c[d]:>5}" for d in DESTS)

    head = " ".join(f"{dest_label(d).replace(' pos ', ''):>5}" for d in DESTS)
    P("")
    P("=" * 78)
    P(f"  TOTAL: {ep} episodes, {n_runs} triplets, {a.sittings} sittings")
    P(f"  {'':12s}{head}")
    for k, s in enumerate(sit_dest):
        P(f"  sitting {k + 1:<3d}{row(s)}")
    P(f"  {'all':12s}{row(tot)}")
    P(f"  moves: {kinds['same-rack']} same-rack | {kinds['other-rack']} other-rack | {kinds['bin']} bin")
    P(f"  target colour per destination: " + " | ".join(
        f"{c} " + "/".join(str(col_tot[(c, d)]) for d in DESTS) for c in LETTERS))
    P(f"  same-colour decoy on the source rack at a destination's number: {named_n}/{n_runs} triplets")
    P("=" * 78)

    with open(a.out, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines[-9:]))
    print(f"wrote {a.out}")
    assert ep == n_eps


if __name__ == "__main__":
    main()
