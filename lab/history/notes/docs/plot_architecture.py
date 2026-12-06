#!/usr/bin/env python3
"""pi0.5 architecture figure for the report intro -> docs/imgs/pi05_architecture.png.

Facts follow the LeRobot implementation: images + prompt (instruction and the robot state,
discretized into 256 bins and written into the text) enter the frozen VLM backbone
(processor_pi05.py / embed_prefix); the action expert takes only the noisy action chunk and
the flow time and attends to the backbone tokens (embed_suffix), producing a 50-step chunk.
Run: python ee/plot_architecture.py
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "docs", "imgs",
                                   "pi05_architecture.png"))
INK, MUTED = "#222222", "#555555"
VLM_F, VLM_E = "#e3ecf7", "#3b6fb0"     # frozen backbone (blue)
EXP_F, EXP_E = "#fbe6d0", "#d98a29"     # trained action expert (orange)
IN_F, IN_E = "#f2f2f2", "#8a8a8a"       # inputs (grey)
OUT_F, OUT_E = "#e2f1e4", "#2e7d32"     # output (green)

plt.rcParams.update({"font.family": "DejaVu Sans", "figure.dpi": 200, "savefig.bbox": "tight"})
fig, ax = plt.subplots(figsize=(12, 4.6))
ax.set_xlim(0, 100); ax.set_ylim(0, 40); ax.axis("off")


def box(x, y, w, h, fc, ec, lw=1.6, r=1.2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                                fc=fc, ec=ec, lw=lw, zorder=2))


def text(x, y, s, size=9.5, color=INK, weight="normal", style="normal", ha="center"):
    ax.text(x, y, s, ha=ha, va="center", fontsize=size, color=color, fontweight=weight,
            fontstyle=style, zorder=4, linespacing=1.25)


def arrow(x0, y0, x1, y1, color=MUTED, label=None, lx=None, ly=None):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), zorder=3,
                arrowprops=dict(arrowstyle="-|>", color=color, lw=1.5, shrinkA=0, shrinkB=0))
    if label:
        text(lx if lx is not None else (x0 + x1) / 2, ly if ly is not None else (y0 + y1) / 2,
             label, size=8, color=MUTED, style="italic")


# ---- inputs -------------------------------------------------------------------------
box(1, 23, 18, 10, IN_F, IN_E)
text(10, 28, "3 RGB cameras\n(top · wrist · side)", weight="bold")
box(1, 5, 18, 14, IN_F, IN_E)
text(10, 15.3, "Instruction +\nrobot state", weight="bold")
text(10, 9.0, "“Move the vial from position 3\nof the left rack to slot 6\nof the right rack”",
     size=7.6, color=MUTED, style="italic")

# ---- VLM backbone (frozen) ----------------------------------------------------------
box(24, 3, 36, 32, VLM_F, VLM_E, lw=2)
text(42, 32.4, "VLM backbone (PaliGemma) — frozen", weight="bold", color=VLM_E, size=10)
box(27, 20, 13, 9, "white", VLM_E, lw=1.2)
text(33.5, 24.5, "SigLIP\nimage encoder", size=9)
box(44, 6, 13, 23, "white", VLM_E, lw=1.2)
text(50.5, 17.5, "Gemma\nlanguage\nmodel", size=9.5)
text(42, 4.8, "understands the scene and the command", size=8.3, color=VLM_E, style="italic")

arrow(19, 28, 27, 24.5)
arrow(40, 24.5, 44, 24.5)
arrow(19, 12, 44, 12, label="text + state tokens", lx=31.5, ly=13.4)

# ---- action expert (trained) --------------------------------------------------------
box(65, 14, 17, 21, EXP_F, EXP_E, lw=2)
text(73.5, 31.3, "Action expert", weight="bold", color=EXP_E, size=10)
text(73.5, 28.3, "trained on 150 demos", size=8.3, color=EXP_E, style="italic")
text(73.5, 21.8, "flow matching:\nnoise → action chunk", size=8.8)
text(73.5, 16.2, "turns it into motion", size=8.3, color=EXP_E, style="italic")
arrow(57, 21, 65, 21, label="attends to\ntokens", lx=61, ly=24.2)

box(65, 3, 17, 7, IN_F, IN_E)
text(73.5, 6.5, "noisy action chunk\n+ flow time τ", size=8.3)
arrow(73.5, 10, 73.5, 14)

# ---- output --------------------------------------------------------------------------
box(86, 14, 13.5, 21, OUT_F, OUT_E, lw=1.8)
text(92.75, 29.5, "Action chunk", weight="bold", color=OUT_E)
text(92.75, 22.3, "50 steps ×\n7-D end-effector\n(position,\norientation,\ngripper)", size=8.3)
text(92.75, 15.8, "→ SO-101 arm", size=8.3, color=OUT_E, weight="bold")
arrow(82, 24.5, 86, 24.5)

# ---- the gap this figure illustrates -------------------------------------------------
text(42, 38.3, "UNDERSTANDING", size=10.5, color=VLM_E, weight="bold")
text(73.5, 38.3, "ACTING", size=10.5, color=EXP_E, weight="bold")

fig.savefig(OUT)
print("saved", OUT)
