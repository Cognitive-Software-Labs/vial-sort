#!/usr/bin/env python3
"""Generate the WORKSTATION vial-sort recording sheet (deterministic, seed=42).

Architecture: a VLM plans the sort and issues ATOMIC commands; this VLA learns ONE
skill -> "move the vial from {source slot} to {destination}". The target is named by
WHERE IT IS, not by its colour, so two same-coloured vials can't confuse the executor
and the VLM upstream is free to do all the colour reasoning.

    "Move the vial from position 3 of the right rack to position 6 of the left rack."
    "Move the vial from position 4 of the left rack to the bin."

LABELS ARE WRITTEN IN TWO STAGES. lerobot-record takes ONE --dataset.single_task for a
whole run, but the SOURCE slot differs in every episode, so the final prompt cannot be
written while recording:
  1. recording  -> the run's label carries the DESTINATION only
                   ("Move a vial to position 6 of the left rack.")
  2. once, at the end -> lab/recording/relabel_positions.py reads the '*' (source) and '-> DEST'
                   off this sheet and rewrites every episode's task to the full
                   source->dest grammar, with a different paraphrase each time.
                   Metadata only: no re-recording, no video re-encode.
The recorded label is destination-only rather than a dummy on purpose -- relabel_positions
cross-checks it against this sheet and ABORTS if they disagree, which is the only guard
against the dataset and the sheet drifting out of order after a redo.

100 episodes = 20 runs x 5. One run = one DESTINATION (so the recorded label is constant).
Destinations are 6 rack anchors + the bin; the source rack is always the OTHER rack, so
every rack move is cross-rack (within-one-rack moves go in a later dataset). Rack slots
2/4/5 are never destinations and 2/5 are never sources: held out on purpose as a
generalisation benchmark.

Differences from lab/history/thor/gen_sort_sheet.py (the v5/Thor sheet this is adapted from):
  * 20 runs x 5 instead of 60 x 5, and no PHASE A/B split
  * one DESTINATION per run, not one (colour, destination) pair
  * source rack is forced to the opposite rack -- no same-rack moves at all
  * distractors MAY share the target's colour, and one is deliberately planted in the
    SOURCE rack, so colour cannot identify the target (v5 made the target colour-unique)
  * a BIN block header every 10 episodes; the bin position itself is recovered from the
    video afterwards by lab/recording/bin_frames.py, not written down by hand
  * RUN 01 is pinned to what was actually recorded, never regenerated
  * writes a plain .txt

Run:  lab/.venv/bin/python lab/recording/gen_sort_sheet_ws.py
"""
import random
from collections import Counter
from pathlib import Path

SEED = 42
# 3 COLORS (Sari 2026-07-18: max 3, denser data). Colour is NOT what names the target
# any more -- it only tells you which physical vial to pick up when setting the scene.
COLORS = {"R": "red", "C": "cyan", "G": "dark green"}
LETTERS = list(COLORS)                       # R C G
MAX_PER_RACK = 3                             # racks look realistically full, not sparse
ANCHOR_DEST_SLOTS = [1, 3, 6]                # trained rack slots (2/4/5 held out -> interpolation test)
SOURCE_SLOTS = [1, 3, 4, 6]                  # where the TARGET starts (2/5 held out)
RACKS = ["left", "right"]
EPS_PER_RUN = 5
N_RUNS = 20
EPS_PER_BLOCK = 10                           # bin gets nudged after every block
# runs 2-20 split. The bin carries 8 of the 32 source->dest combos (its source rack is
# free) vs 4 for each rack anchor, so 4 bin runs puts every combo at the same density.
RACK_RUNS = 15
BIN_RUNS = 4
OUT = Path(__file__).resolve().parents[1] / "recording/sheets/SORT_SHEET_WS.txt"

# destinations: ("bin", None) + the rack anchors -> 1 + 6 = 7
RACK_DESTS = [(r, s) for r in RACKS for s in ANCHOR_DEST_SLOTS]
BIN_DEST = ("bin", None)

# ── RUN 01 IS ALREADY RECORDED ──────────────────────────────────────────────────────
# 2026-10-14, 5 episodes in data/vial-sort-ws100. These five lines are the physical
# record of what stood in front of the arm, and they are the input lab/recording/relabel_positions.py
# reads to label those episodes. NEVER regenerate or reorder them: a new RNG stream would
# silently mislabel recorded data. (It was recorded under the old colour grammar, which is
# why its label mentions a colour and its scenes have a colour-unique target.)
RECORDED_RUN_1_LABEL = "Put the cyan vial in the bin."
RECORDED_RUN_1 = [
    "  ep 000 | L: C* .  .  .  R  . | R: .  G  .  .  .  R | -> BIN",
    "  ep 001 | L: .  .  G  .  R  . | R: .  .  .  C* .  . | -> BIN",
    "  ep 002 | L: G  .  .  C* .  G | R: R  .  .  .  R  . | -> BIN",
    "  ep 003 | L: .  .  .  .  .  G | R: C* .  .  .  .  R | -> BIN",
    "  ep 004 | L: .  .  .  C* .  . | R: .  .  R  .  .  G | -> BIN",
]
# the (source rack, source slot) of each recorded episode, so the bin allocation below
# tops up the combos run 1 missed instead of repeating the ones it already has.
RECORDED_RUN_1_SOURCES = [("left", 1), ("right", 4), ("left", 4), ("right", 1), ("left", 4)]


def dest_label(rack, slot):
    if rack == "bin":
        return "bin"
    return f"{rack.upper()} pos {slot}"


def run_prompt(rack, slot):
    """The label passed to lerobot-record. DESTINATION ONLY -- it has to be constant
    across the run's 5 episodes, whose source slots differ. lab/recording/relabel_positions.py
    rewrites it per episode afterwards, and its _old_dest() re-parses exactly this
    grammar to check the dataset hasn't drifted out of order."""
    if rack == "bin":
        return "Move a vial to the bin."
    return f"Move a vial to position {slot} of the {rack} rack."


def n_distractors(rng):
    # 2-4 distractors -> realistically full racks (scene = 3-5 vials)
    r = rng.random()
    return 4 if r < 0.30 else 3 if r < 0.70 else 2


def other_rack(r):
    return "left" if r == "right" else "right"


def build_scene(rng, target_letter, dest, src):
    """Return (left[6], right[6]) with the starred target + distractors, under the
    PHYSICAL rules (Sari 2026-07-18, no stacking):
      * EVERY vial is SPACED -- no two vials adjacent (+/-1) in the same rack. So the
        TARGET has both neighbours free (pick works) and so does any placement.
      * DEST slot is EMPTY with BOTH neighbours free (drop works -- one neighbour was
        NOT ok in practice).
      * <=3 vials per rack, <=3 of any colour (that's all the vials that exist).

    COLOUR IS NOT A CUE. Distractors are drawn from all three colours, and one of the
    target's OWN colour is planted in the SOURCE rack whenever a legal cell exists --
    so the source rack holds two same-coloured vials and only the slot index separates
    them. (v5 excluded the target's colour from distractors, which under this grammar
    would let a policy score 100% by grabbing the odd one out.)

    `src` is the (rack, slot) the caller allocated; for rack destinations it is always
    on the opposite rack, so every rack move is cross-rack.
    """
    d_rack, d_slot = dest
    s_rack, s_slot = src
    slots = {"left": [None] * 6, "right": [None] * 6}
    slots[s_rack][s_slot - 1] = target_letter + "*"

    # keep the DEST cell + both its neighbours empty (drop clearance)
    forbidden = set()
    if d_rack != "bin":
        d_i = d_slot - 1
        for di in (-1, 0, 1):
            forbidden.add((d_rack, d_i + di))

    color_count = {target_letter: 1}
    per_rack = {"left": 0, "right": 0}
    per_rack[s_rack] = 1

    def legal(r, i):
        if slots[r][i] is not None or (r, i) in forbidden:
            return False
        if per_rack[r] >= MAX_PER_RACK:
            return False
        # global SPACING: no vial immediately beside this cell (keeps every vial pickable)
        return not ((i > 0 and slots[r][i - 1]) or (i < 5 and slots[r][i + 1]))

    def place(r, i, c):
        slots[r][i] = c
        color_count[c] = color_count.get(c, 0) + 1
        per_rack[r] += 1

    want = n_distractors(rng)
    placed = 0

    # 1) the same-colour decoy: prefer the SOURCE rack, fall back to anywhere legal
    if want > 0 and color_count[target_letter] < 3:
        cand = [(s_rack, i) for i in range(6) if legal(s_rack, i)]
        if not cand:
            cand = [(r, i) for r in RACKS for i in range(6) if legal(r, i)]
        if cand:
            r, i = cand[rng.randrange(len(cand))]
            place(r, i, target_letter)
            placed = 1

    # 2) the rest, any colour
    cells = [(r, i) for r in RACKS for i in range(6)]
    rng.shuffle(cells)
    for (r, i) in cells:
        if placed >= want:
            break
        if not legal(r, i):
            continue
        avail = [l for l in LETTERS if color_count.get(l, 0) < 3]
        if not avail:
            continue
        place(r, i, rng.choice(avail))
        placed += 1
    return slots["left"], slots["right"]


def fmt_row(row):
    # pad each cell to width 2 so the * on the target never breaks alignment
    return " ".join(f"{(c if c else '.'):<2}" for c in row).rstrip()


def plan_runs(rng):
    """Destination for each of runs 2..20: 15 rack anchors (2-3 runs each) + 4 bin runs,
    with the bin runs spread rather than clumped."""
    base, extra = divmod(RACK_RUNS, len(RACK_DESTS))       # 15 = 6*2 + 3
    rack_seq = RACK_DESTS * base + rng.sample(RACK_DESTS, extra)
    rng.shuffle(rack_seq)
    n = RACK_RUNS + BIN_RUNS
    bin_at = {round((k + 0.5) * n / BIN_RUNS) for k in range(BIN_RUNS)}
    out, it = [], iter(rack_seq)
    for i in range(n):
        out.append(BIN_DEST if i in bin_at else next(it))
    return out


def pick_source(rng, dest, counts):
    """Least-covered (source rack, slot) for this destination, ties broken randomly.
    Rack destinations force the opposite rack; the bin leaves the rack free."""
    if dest[0] == "bin":
        cand = [(r, s) for r in RACKS for s in SOURCE_SLOTS]
    else:
        cand = [(other_rack(dest[0]), s) for s in SOURCE_SLOTS]
    lo = min(counts.get((c, dest), 0) for c in cand)
    cand = [c for c in cand if counts.get((c, dest), 0) == lo]
    return cand[rng.randrange(len(cand))]


def main():
    rng = random.Random(SEED)
    run_dests = plan_runs(rng)

    # combo coverage starts from what RUN 01 already recorded, so the bin runs top up
    # the source slots it missed instead of repeating L4 a fourth time.
    counts: Counter = Counter((src, BIN_DEST) for src in RECORDED_RUN_1_SOURCES)

    lines = []
    P = lines.append
    P("=" * 78)
    P(" SORT_SHEET_WS -- workstation vial-sort recording sheet (generated, seed=42)")
    P("=" * 78)
    P("")
    P("VLA learns ONE atomic skill: \"move the vial FROM a slot TO a destination\". The")
    P("target is named by WHERE IT IS, never by colour -- a VLM upstream does the colour")
    P("reasoning and calls this skill. Two vials of the same colour are therefore fine,")
    P("and scenes are built to contain some on purpose.")
    P(f"100 eps = {N_RUNS} runs x {EPS_PER_RUN}. One run = one DESTINATION.")
    P(f"Destinations: {len(RACK_DESTS)} rack anchors + the bin. Source rack is always the OTHER")
    P("rack, so every rack move is CROSS-rack (within-one-rack moves: next dataset).")
    P("Rack slots 2/4/5 are never destinations and 2/5 are never sources: HELD OUT on")
    P("purpose so you can benchmark generalisation to unseen slots.")
    P("Episodes are 0-indexed = lerobot episode_index.")
    P("")
    P("HOW TO READ:  ep 000 | L: R* .  G  .  .  .  | R: .  C  .  .  .  . | -> RIGHT pos 3")
    P("  6 cols/rack = slots 1..6.  . = empty.  R=red C=cyan G=dark-green.")
    P("  * = the TARGET (grasp THIS one).  '-> DEST' = where to place it.")
    P("  The target's colour is NOT unique -- there is usually another vial of the same")
    P("  colour in the same rack. Go by the SLOT, exactly like the policy has to.")
    P("  HOME the arm before EVERY episode. Set the vials EXACTLY as shown.")
    P("")
    P("THE LABEL IS WRITTEN TWICE. While recording, the run's prompt carries only the")
    P("DESTINATION (\"Move a vial to position 6 of the left rack.\") -- lerobot-record")
    P("takes one label per run but the source slot changes every episode. AFTER run 20,")
    P("once:")
    P("    lab/.venv/bin/python lab/recording/relabel_positions.py --root ./data/vial-sort-ws100 \\")
    P("        --repo-id sari-abdan/vial-sort-ws100 --sheet \"$PWD\"/lab/recording/sheets/SORT_SHEET_WS.txt")
    P("rewrites every episode to the full grammar, a different paraphrase each time:")
    P("    \"Move the vial from position 3 of the right rack to slot 6 of the left rack.\"")
    P("Metadata only -- no re-recording, no video re-encode. Run it ONCE (it re-reads the")
    P("old label to check the sheet is still in sync, and a relabelled one won't parse).")
    P("")
    P("PERSPECTIVE (2026-10-14) -- defined from the FOLLOWER ARM, read off the")
    P("top_down camera. NOTE this is NOT the side-camera convention SORT_SHEET_v5")
    P("used; check your rack tape matches before you start:")
    P("  * LEFT rack  = the rack to the LEFT of the follower arm")
    P("                 = the TOP rack in the top_down image.")
    P("  * RIGHT rack = the rack to the RIGHT of the follower arm")
    P("                 = the BOTTOM rack in the top_down image.")
    P("  * Slot 1 = NEAREST the arm = LEFTMOST hole in top_down.")
    P("    Slot 6 = FARTHEST        = RIGHTMOST hole in top_down.")
    P("  Verify any time with:  lab/.venv/bin/python lab/rig/ws_cams.py snap   -> ee/cam_ref/")
    P("")
    P("THE BIN moves on TWO levels:")
    P("  COARSE -- once per block of 10 episodes, put it in a different general AREA and")
    P("     write that area on the block's BIN line below. It is a human note, so a word")
    P("     or two is plenty: \"middle\", \"left of the racks\", \"far side\". The tiles")
    P("     carry an A-F / 1-4 grid if you'd rather write \"D2\".")
    P("  FINE -- every couple of episodes, while you are resetting the vials anyway,")
    P("     nudge it a few cm so no two episodes have it in exactly the same spot.")
    P("     Nothing to write down for these.")
    P("Rules either way: it stays FULLY inside the top_down frame, stays within reach,")
    P("and never covers a rack hole -- the policy has to SEE the slots to ground")
    P("\"position 3\", so the bin must not sit on top of either rack.")
    P("Every nudge is recorded for you. lab/recording/bin_frames.py pulls frame 0 of every episode")
    P("out of the top_down video (that frame IS the scene as you set it up, bin")
    P("included) into ee/bin_ref/epNNN.jpg, tiles each block into block_NN.jpg -- one")
    P("image showing every bin position in that block -- and adds the '@frames:' line")
    P("under each BLOCK header. record_sort_ws.sh runs it after every run.")
    P("")

    ep = 0
    bin_seen = 0
    decoy_in_source = 0
    for run_i in range(N_RUNS):
        if ep % EPS_PER_BLOCK == 0:
            block = ep // EPS_PER_BLOCK + 1
            P("")
            P("-" * 78)
            P(f"  BLOCK {block:02d}  (eps {ep:03d}-{ep + EPS_PER_BLOCK - 1:03d})"
              f"   BIN: ______________________________________")
            P("-" * 78)

        if run_i == 0:
            # pinned: already recorded, see RECORDED_RUN_1 above
            P("")
            P(f'RUN 01/{N_RUNS}   "{RECORDED_RUN_1_LABEL}"      [RECORDED 2026-10-14]')
            lines.extend(RECORDED_RUN_1)
            bin_seen += EPS_PER_RUN
            ep += EPS_PER_RUN
            continue

        drack, dslot = run_dests[run_i - 1]
        arrow = "BIN" if drack == "bin" else dest_label(drack, dslot)
        P("")
        P(f'RUN {run_i + 1:02d}/{N_RUNS}   "{run_prompt(drack, dslot)}"')
        for _ in range(EPS_PER_RUN):
            src = pick_source(rng, (drack, dslot), counts)
            counts[(src, (drack, dslot))] += 1
            target = rng.choice(LETTERS)
            left, right = build_scene(rng, target, (drack, dslot), src)
            rows = {"left": left, "right": right}
            if sum(1 for c in rows[src[0]] if c and c.rstrip("*") == target) > 1:
                decoy_in_source += 1
            if drack == "bin":
                bin_seen += 1
            P(f"  ep {ep:03d} | L: {fmt_row(left)} | R: {fmt_row(right)} | -> {arrow}")
            ep += 1

    n_combos = len(RACK_DESTS) * len(SOURCE_SLOTS) + 2 * len(SOURCE_SLOTS)   # 24 + 8
    P("")
    P("=" * 78)
    P(f"  TOTAL: {ep} episodes, {N_RUNS} runs, {ep // EPS_PER_BLOCK} bin blocks.")
    P(f"  -> BIN {bin_seen} | CROSS-rack {ep - bin_seen} | SAME-rack 0 (by design)")
    P(f"  -> {len(counts)}/{n_combos} source->dest combos covered")
    P("  After run 20, write the real per-episode prompts (no re-encode):")
    P("     lab/.venv/bin/python lab/recording/relabel_positions.py --root ./data/vial-sort-ws100 \\")
    P("         --repo-id sari-abdan/vial-sort-ws100 --sheet \"$PWD\"/lab/recording/sheets/SORT_SHEET_WS.txt")
    P("=" * 78)

    with open(OUT, "w") as f:
        f.write("\n".join(lines) + "\n")

    gen = ep - EPS_PER_RUN          # episodes this script actually generated (run 1 is pinned)
    print(f"wrote {OUT}: {ep} eps, {N_RUNS} runs (RUN 01 pinned to recorded data)")
    print(f"BIN {bin_seen} | CROSS-rack {ep - bin_seen} | SAME-rack 0")
    print(f"combos covered: {len(counts)}/{n_combos}   "
          f"eps/combo: min={min(counts.values())} max={max(counts.values())}")
    print(f"same-colour decoy in the SOURCE rack: {decoy_in_source}/{gen} generated episodes "
          f"({100 * decoy_in_source / gen:.0f}%)")
    assert ep == N_RUNS * EPS_PER_RUN
    assert len(counts) == n_combos, "some source->dest combo was never scheduled"


if __name__ == "__main__":
    main()
