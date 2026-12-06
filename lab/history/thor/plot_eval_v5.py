#!/usr/bin/env python3
"""Charts for the v5 human-labeled deployment evaluation (79 rollouts, 15 tasks).

Single source of truth: ee/eval_runs_v5.csv. Regenerate figures with:
    python ee/plot_eval_v5.py
Outputs PNGs into docs/imgs/ (filenames match \\includegraphics in the report).
"""
import csv, os
from collections import defaultdict, OrderedDict
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

CSV = os.path.join(os.path.dirname(__file__), "eval_runs_v5.csv")
OUT = os.path.join(os.path.dirname(__file__), "..", "docs", "imgs")
OUT = os.path.abspath(OUT)

rows = list(csv.DictReader(open(CSV)))
for r in rows:
    for k in ("trained_source", "missed_drop", "missed_pickup", "collision", "complete_success"):
        r[k] = int(r[k])
N = len(rows)

# ---------- palette (colorblind-safe, print-friendly) ----------
C_SUCCESS = "#2e7d32"   # green
C_MPICK   = "#c1553b"   # terracotta  (dominant failure)
C_MDROP   = "#dd9a3c"   # amber
C_COLL    = "#6d5aa6"   # purple
C_OTHER   = "#8a8a8a"   # gray
C_TRAIN   = "#3b6fb0"   # blue
C_HELD    = "#d98a29"   # orange
C_GRID    = "#dddddd"
INK       = "#222222"
plt.rcParams.update({
    "font.size": 11, "axes.edgecolor": "#888888", "axes.linewidth": 0.8,
    "axes.titlesize": 12, "axes.titleweight": "bold", "figure.dpi": 170,
    "savefig.bbox": "tight", "font.family": "DejaVu Sans",
})

def bare(ax):
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    ax.set_axisbelow(True); ax.yaxis.grid(True, color=C_GRID, zorder=0)

# ================= FIG 1: outcome prevalence (report fig 12) =================
succ = sum(r["complete_success"] for r in rows)
mp   = sum(r["missed_pickup"] for r in rows)
md   = sum(r["missed_drop"] for r in rows)
col  = sum(r["collision"] for r in rows)
other= sum(1 for r in rows if r["complete_success"]==0 and r["missed_pickup"]==0
           and r["missed_drop"]==0 and r["collision"]==0)
fail   = N - succ
mp_rec = sum(1 for r in rows if r["missed_pickup"]==1 and r["complete_success"]==1)
labels = ["Complete\nsuccess", "Failure\nrate", "Missed\npickup",
          "Missed pickup,\nthen recovered", "Missed\ndrop", "Collision", "Wrong target /\nslot (other)"]
vals   = [succ, fail, mp, mp_rec, md, col, other]
cols   = [C_SUCCESS, "#b0413a", C_MPICK, "#6aa84f", C_MDROP, C_COLL, C_OTHER]
fig, ax = plt.subplots(figsize=(9.4, 4.3))
bars = ax.bar(range(len(vals)), [100*v/N for v in vals], color=cols, width=0.66, zorder=3)
bare(ax); ax.set_ylabel("% of 79 rollouts"); ax.set_ylim(0, 88)
ax.set_xticks(range(len(vals))); ax.set_xticklabels(labels, fontsize=9)
ax.set_title("Outcome prevalence across 79 autonomous rollouts", pad=10)
for b, v in zip(bars, vals):
    ax.text(b.get_x()+b.get_width()/2, b.get_height()+1.4, f"{100*v/N:.0f}%\n({v})",
            ha="center", va="bottom", fontsize=9, color=INK)
ax.axvline(1.5, color="#cccccc", lw=1)  # split overall outcome from the failure-mode breakdown
ax.text(0.5, 84, "overall", fontsize=8.5, color="#888", ha="center", style="italic")
ax.text(4.5, 84, "failure-mode breakdown (not mutually exclusive)", fontsize=8.5,
        color="#888", ha="center", style="italic")
fig.savefig(os.path.join(OUT, "eval_outcomes.png")); plt.close(fig)

# ================= FIG 2: per-scenario ROLLOUT COUNTS (stacked success/fail), two panels ===
byt = OrderedDict()
for r in rows:
    byt.setdefault((int(r["task"]), r["prompt"], r["trained_source"]), []).append(r)
tasks = list(byt.items())
trained = [(t, p, rs) for (t, p, tr), rs in tasks if tr == 1]
untr    = [(t, p, rs) for (t, p, tr), rs in tasks if tr == 0]
def _sc(rs):
    s = sum(x["complete_success"] for x in rs); return s, len(rs) - s
maxn = max(len(rs) for _, rs in tasks)
fig, (axL, axR) = plt.subplots(
    1, 2, figsize=(12.6, 4.3),
    gridspec_kw={"width_ratios": [len(trained), len(untr) + 1.3], "wspace": 0.08})
for ax, grp, tcol, ttl in [
        (axL, trained, C_TRAIN, f"Trained pairs ({len(trained)} scenarios)"),
        (axR, untr,    C_HELD,  f"Untrained pairs ({len(untr)} scenarios)")]:
    xs = np.arange(len(grp))
    sv = [_sc(rs)[0] for (_, _, rs) in grp]; fv = [_sc(rs)[1] for (_, _, rs) in grp]
    ax.bar(xs, sv, color=C_SUCCESS, width=0.72, zorder=3, label="success")
    ax.bar(xs, fv, bottom=sv, color="#d9d3cf", width=0.72, zorder=3, label="failure")
    bare(ax); ax.set_ylim(0, maxn + 1)
    ax.set_xticks(xs); ax.set_xticklabels([f"S{t}\n{p}" for (t, p, _) in grp], fontsize=8)
    ax.set_xlim(-0.7, len(grp) - 0.3)
    ax.set_title(ttl, fontsize=11, color=tcol)
    for xi, s, f in zip(xs, sv, fv):
        if s: ax.text(xi, s/2, str(s), ha="center", va="center", color="white", fontweight="bold", fontsize=8)
        ax.text(xi, s+f+0.1, f"{s}/{s+f}", ha="center", va="bottom", fontsize=7.5, color=INK)
axL.set_ylabel("rollouts ($n$)"); axR.tick_params(labelleft=False)
axL.legend(frameon=False, loc="upper right", fontsize=8, ncol=2)
fig.suptitle("Rollouts and successes per scenario", fontsize=12, fontweight="bold", y=1.01)
fig.savefig(os.path.join(OUT, "eval_per_task.png")); plt.close(fig)

# ================= FIG 3: trained vs untrained success, WEIGHTED by rollouts =============
import math
def wilson(s, n, z=1.96):
    if n == 0: return 0.0, 0.0
    p = s / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h) * 100, min(1.0, c + h) * 100
tr_rows = [r for r in rows if r["trained_source"] == 1]
un_rows = [r for r in rows if r["trained_source"] == 0]
tr_s, tr_n = sum(r["complete_success"] for r in tr_rows), len(tr_rows)
un_s, un_n = sum(r["complete_success"] for r in un_rows), len(un_rows)
tr_scn = sum(1 for (_, _, g), _ in tasks if g == 1)
un_scn = sum(1 for (_, _, g), _ in tasks if g == 0)
rate_tr, rate_un = 100 * tr_s / tr_n, 100 * un_s / un_n
lo_tr, hi_tr = wilson(tr_s, tr_n); lo_un, hi_un = wilson(un_s, un_n)
overall = 100 * (tr_s + un_s) / (tr_n + un_n)
fig, ax = plt.subplots(figsize=(7.8, 4.5))
wtr, wun = 1.0, un_n / tr_n            # bar width proportional to #rollouts (trained = 1.0)
xtr, xun = 0.0, 1.35
ax.bar(xtr, rate_tr, width=wtr, color=C_TRAIN, zorder=3)
ax.bar(xun, rate_un, width=wun, color=C_HELD, zorder=3)
ax.errorbar([xtr, xun], [rate_tr, rate_un],
            yerr=[[rate_tr - lo_tr, rate_un - lo_un], [hi_tr - rate_tr, hi_un - rate_un]],
            fmt="none", ecolor="#333", capsize=6, lw=1.6, zorder=5)
ax.axhline(overall, ls="--", lw=1, color="#999", zorder=2)
ax.text(xun + wun / 2 + 0.06, overall, f" overall {overall:.0f}%", va="center", fontsize=8, color="#777")
for xx, rr, hi in [(xtr, rate_tr, hi_tr), (xun, rate_un, hi_un)]:
    ax.text(xx, hi + 2.5, f"{rr:.0f}%", ha="center", va="bottom", fontweight="bold", fontsize=12, color=INK)
bare(ax); ax.set_ylabel("complete-success rate (%)"); ax.set_ylim(0, 82)
ax.set_xticks([xtr, xun])
ax.set_xticklabels([f"Trained source\n{tr_scn} scenarios $\\cdot$ {tr_n} rollouts",
                    f"Untrained source\n{un_scn} scenarios $\\cdot$ {un_n} rollouts"])
ax.set_xlim(-wtr / 2 - 0.25, xun + wun / 2 + 1.35)
ax.set_title("Trained vs. untrained source: success rate\n"
             "(bar width $\\propto$ rollouts; whiskers = 95% CI)", fontsize=11.5, pad=8)
fig.savefig(os.path.join(OUT, "eval_by_condition.png")); plt.close(fig)

# ================= FIG 4: stacked primary-outcome per task =================
# priority partition: success > missed_pickup > missed_drop > collision > other
def primary(r):
    if r["complete_success"]==1: return "success"
    if r["missed_pickup"]==1:    return "mpick"
    if r["missed_drop"]==1:      return "mdrop"
    return "other"
# collision omitted: it never occurs alone (always co-occurs with a missed pickup/drop);
# its overall rate is shown in the outcome-prevalence figure instead.
order = ["success","mpick","mdrop","other"]
cmap  = {"success":C_SUCCESS,"mpick":C_MPICK,"mdrop":C_MDROP,"other":C_OTHER}
lname = {"success":"complete success","mpick":"missed pickup","mdrop":"missed drop",
         "other":"wrong target/slot"}
counts = []
for (t,p,tr),rs in tasks:
    c = {k:0 for k in order}
    for r in rs: c[primary(r)] += 1
    counts.append((t,p,len(rs),c))
fig, ax = plt.subplots(figsize=(11.5, 4.4))
x = np.arange(len(counts)); bottom = np.zeros(len(counts))
for k in order:
    h = np.array([ (c[k]/n) for (_,_,n,c) in counts ])*100
    ax.bar(x, h, bottom=bottom, color=cmap[k], width=0.72, label=lname[k], zorder=3)
    bottom += h
bare(ax); ax.set_ylabel("% of rollouts"); ax.set_ylim(0, 100)
ax.set_xticks(x); ax.set_xticklabels([f"S{t}\n{p}" for (t,p,_,_) in counts], fontsize=8)
ax.set_title("Primary outcome composition per scenario\n(priority: success $>$ missed pickup $>$ missed drop $>$ other)",
             pad=12, fontsize=10.5)
ax.legend(frameon=False, ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.16), fontsize=9)
fig.savefig(os.path.join(OUT, "eval_stacked_per_task.png")); plt.close(fig)

# ================= verification print =================
print("N rollouts:", N, " tasks:", len(tasks))
print("complete success: %d/%d = %.1f%%" % (succ, N, 100*succ/N))
print("missed pickup: %d (%.0f%%)  missed drop: %d (%.0f%%)  collision: %d (%.0f%%)  other: %d"
      % (mp,100*mp/N, md,100*md/N, col,100*col/N, other))
print("primary partition:", {k:sum(c[k] for (_,_,_,c) in counts) for k in order})
print("trained: %d/%d = %.0f%% (CI %.0f-%.0f)  untrained: %d/%d = %.0f%% (CI %.0f-%.0f)  overall %.0f%%"
      % (tr_s, tr_n, rate_tr, lo_tr, hi_tr, un_s, un_n, rate_un, lo_un, hi_un, overall))
print("Saved 4 figures to", OUT)
