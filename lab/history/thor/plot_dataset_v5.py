#!/usr/bin/env python3
"""Training-dataset scenario distribution (v5). Parses ee/SCENARIOS_v5_trained.md
(the ground-truth recording sheet) and renders docs/imgs/dataset_distribution.png:
  (A) source x destination heatmap of episode counts (with marginal totals)
  (B) rack vs bin episode split
Run: python ee/plot_dataset_v5.py
"""
import re, os
from collections import Counter
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(__file__)
SHEET = os.path.join(HERE, "SCENARIOS_v5_trained.md")
OUT = os.path.abspath(os.path.join(HERE, "..", "docs", "imgs", "dataset_distribution.png"))

txt = open(SHEET).read()
pairs = re.findall(r'source:\s*\*\*(LEFT|RIGHT) slot (\d)\*\*\s*→\s*dest:\s*\*\*(BIN|LEFT pos \d|RIGHT pos \d)\*\*', txt)
def dcode(d):
    if d == 'BIN': return 'BIN'
    r, _, s = d.split(); return ('L' if r == 'LEFT' else 'R') + s
def scode(r, s): return ('L' if r == 'LEFT' else 'R') + s

SRC = ['L1', 'L3', 'L4', 'L6', 'R1', 'R3', 'R4', 'R6']
DST = ['L1', 'L3', 'L6', 'R1', 'R3', 'R6', 'BIN']
M = np.zeros((len(SRC), len(DST)), int)
for r, s, d in pairs:
    M[SRC.index(scode(r, s)), DST.index(dcode(d))] += 1
assert M.sum() == 150, M.sum()
rack = int(M[:, :-1].sum()); binc = int(M[:, -1].sum())

plt.rcParams.update({"font.size": 11, "font.family": "DejaVu Sans", "figure.dpi": 170,
                     "savefig.bbox": "tight", "axes.titleweight": "bold"})
fig = plt.figure(figsize=(11.5, 4.6))
gs = fig.add_gridspec(1, 2, width_ratios=[3.0, 1.0], wspace=0.28)

# ---- Panel A: heatmap ----
axA = fig.add_subplot(gs[0, 0])
cmap = plt.cm.Blues
im = axA.imshow(M, cmap=cmap, vmin=0, vmax=M.max())
axA.set_xticks(range(len(DST))); axA.set_xticklabels(DST)
axA.set_yticks(range(len(SRC))); axA.set_yticklabels(SRC)
axA.set_xlabel("destination"); axA.set_ylabel("source slot")
axA.set_title("Episodes per source $\\rightarrow$ destination pair", pad=8)
for i in range(len(SRC)):
    for j in range(len(DST)):
        v = M[i, j]
        axA.text(j, i, v if v else "·", ha="center", va="center",
                 color="white" if v > M.max() * 0.6 else "#333", fontsize=9,
                 fontweight="bold" if v else "normal")
# vertical separator before BIN column
axA.axvline(len(DST) - 1.5, color="#c1553b", lw=2)
# marginal totals: row sums (right) and column sums (below)
for i in range(len(SRC)):
    axA.text(len(DST) - 0.3, i, f" $\\Sigma${M[i].sum()}", ha="left", va="center",
             fontsize=8, color="#666")
for j in range(len(DST)):
    axA.text(j, -0.72, str(M[:, j].sum()), ha="center", va="center",
             fontsize=8, color="#666", fontweight="bold")
axA.text(-0.75, -0.72, r"$\Sigma$", ha="center", va="center", fontsize=8, color="#666")
axA.set_xlim(-0.9, len(DST) - 0.5 + 0.9)
axA.set_ylim(len(SRC) - 0.4, -1.45)
cb = fig.colorbar(im, ax=axA, fraction=0.03, pad=0.12)
cb.set_label("episodes", fontsize=9)
axA.text(len(DST) - 1, -1.15, "bin", color="#c1553b", ha="center", fontsize=9, fontweight="bold")

# ---- Panel B: rack vs bin ----
axB = fig.add_subplot(gs[0, 1])
bars = axB.bar(["rack", "bin"], [rack, binc], color=["#3b6fb0", "#c1553b"], width=0.6, zorder=3)
axB.set_ylim(0, 140); axB.set_ylabel("episodes")
axB.set_title("Destination type", pad=8)
axB.yaxis.grid(True, color="#ddd", zorder=0); axB.set_axisbelow(True)
for sp in ("top", "right"): axB.spines[sp].set_visible(False)
for b, v in zip(bars, [rack, binc]):
    axB.text(b.get_x() + b.get_width() / 2, v + 2, f"{v}\n({100*v//150}%)",
             ha="center", va="bottom", fontweight="bold", fontsize=10)

fig.suptitle("Training dataset: 150 episodes over 46 source$\\rightarrow$dest pairs",
             fontsize=12, fontweight="bold", y=1.02)
fig.savefig(OUT)
print("distinct pairs:", int((M > 0).sum()), "| rack:", rack, "| bin:", binc,
      "| mean/pair: %.2f" % (150 / (M > 0).sum()), "| max:", M.max())
print("saved", OUT)
