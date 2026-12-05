"""What happened in each rollout take, and was it what was asked? Offline, CPU only.

    lab/.venv/bin/python lab/evaluation/assess_rollouts.py                    # today's sessions, pi05 + FLUX + Isaac
    lab/.venv/bin/python lab/evaluation/assess_rollouts.py --day 20261021
    lab/.venv/bin/python lab/evaluation/assess_rollouts.py outputs/pi05_rollouts/012000_20261021_152757 [...]

Per take: the prompt as a code (flagged when the move was never trained or the wording
is not a training sentence), each grasp and release with the slot it happened at, how
many grasps it took before the vial was carried, and where it was let go. Per session:
checkpoint, sync/RTC, failures and the operator's notes, from the session log that
tools/rollout_logged.py writes to <rollouts>/_sessions/<name>/. Sessions from before
that log get their mode inferred: sync mode swaps chunks every n_action_steps frames,
which leaves a spike in |d action| at one fixed phase (x2.6-3.6 on 2026-10-21); RTC
blends chunks and leaves none (x1.0-1.3).

Slots are read off the ARM, not the camera (the racks were never taped down, so no fixed
pixel map exists): the joint pose at a grasp or release is matched to the same moment of
the 100 training episodes (5-NN, labels from lab/recording/sheets/SORT_SHEET_WS.txt), and the shoulder pan
is interpolated between the trained slots so untrained ones show too, e.g. "L3 (2.4)".
Treat +-0.5 slot as noise and check the frame strips.

Writes outputs/rollout_reports/<day>/report.md and one strip per take,
<session>_t<take>.jpg: the top-down camera at the start, each grasp/release, the end.
"""

import argparse
import datetime
import glob
import json
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw
from vial_prompts import code, parse_move, place_code

LAB = Path(__file__).resolve().parents[1]
DATA = Path(os.environ.get("LAB_DATA", Path.home() / "lerobot")).expanduser()  # datasets, recordings, outputs
sys.path.insert(0, str(LAB / "recording"))
from relabel_positions import parse_sheet  # noqa: E402

ROLLOUT_ROOTS = ("outputs/pi05_rollouts", "outputs/flux_rollouts", "outputs/isaac_rollouts")
OPEN, HOLD_MAX = 22.0, 15.0  # gripper: 0 closed, ~20-34 open, ~8 holding a vial
# From the 2026-10-21 takes: carrying a vial moved the joints 75-93 deg (L2 over the arm
# joints) with the gripper at a median 7.4-8.6; every hold that was not a carry moved <= 22 deg.
# Closed on nothing reads 2.6-3.4 -- the command is ~8 either way, so only a vial stops it there.
CARRY_POSE_DEG = 40
EMPTY_GRIP = 5.0
SHORT_TAKE_S = 3  # takes this short ended before the policy did anything
SYNC_PEAK = 1.8  # chunk-phase spike above which a session without a log was sync
CROP = (150, 0, 400, 400)  # racks + bin in the 640x480 top-down frame


def load(root):
    files = sorted(glob.glob(f"{root}/data/*/*.parquet"))
    return pd.concat(pd.read_parquet(f) for f in files) if files else None


def events(s, need_open=True):
    """(grasp, release) frame of the first hold; None where it never happened.

    The first hold of a take must follow the gripper opening; a re-grasp follows a
    release, which may only reopen to ~20 (2026-10-21, R3 -> L3 after a slip)."""
    g = s[:, 5]
    opened = np.where(g > OPEN)[0] if need_open else [0]
    if not len(opened):
        return None, None
    for t in range(opened[0], len(g) - 15):
        w = g[t:t + 15]
        if w.max() < HOLD_MAX and w.min() > 3 and w.std() < 1.5:
            hold = np.median(w)
            after = np.where(g[t:] > hold + 5)[0]
            return t, (t + after[0] if len(after) else None)
    return None, None


def all_events(s):
    """[(grasp, release | None), ...] for every hold in the take."""
    out, start = [], 0
    while start < len(s) - 15:
        gi, ri = events(s[start:], need_open=not out)
        if gi is None:
            break
        out.append((start + gi, None if ri is None else start + ri))
        if ri is None:
            break
        start += ri + 1
    return out


class Ref:
    """Training poses at one kind of moment (grasp or release), labelled by slot."""

    def __init__(self, poses, labels):
        self.poses, self.labels = np.array(poses), labels
        self.pan = {lab: float(np.median(self.poses[[i for i, x in enumerate(labels) if x == lab], 0]))
                    for lab in set(labels) if lab != "bin"}

    def where(self, pose):
        """(label, slot estimate) of a 5-joint pose; ('bin', None) for the bin."""
        d = np.linalg.norm(self.poses - pose[:5], axis=1)
        top = [self.labels[i] for i in np.argsort(d)[:5]]
        lab = max(set(top), key=top.count)
        if lab == "bin":
            return "bin", None
        pts = sorted((v, int(k[1])) for k, v in self.pan.items() if k[0] == lab[0])
        return lab, float(np.interp(pose[0], [p for p, _ in pts], [s for _, s in pts]))


def reference():
    sheet = parse_sheet(LAB / "recording/sheets/SORT_SHEET_WS.txt")
    df = load(DATA / "data/vial-sort-ws100")
    G, GL, Rp, RL = [], [], [], []
    for ep, g in df.groupby("episode_index"):
        s = np.stack(g.sort_values("frame_index")["observation.state"].values)
        gi, ri = events(s)
        src, dst = sheet[ep]
        if gi is not None:
            G.append(s[gi, :5]); GL.append(place_code(src))
        if ri is not None:
            Rp.append(s[ri, :5]); RL.append(place_code(dst))
    moves = Counter((src, dst) for src, dst in sheet.values())
    return Ref(G, GL), Ref(Rp, RL), moves


def fmt(place):
    lab, slot = place
    return "bin" if lab == "bin" else f"{lab[0]}{round(slot)} ({slot:.1f})"


def matches(place, want):
    lab, slot = place
    if want[0] == "bin":
        return lab == "bin"
    return lab != "bin" and lab[0] == want[0][0].upper() and abs(slot - want[1]) <= 0.6


def chunk_peak(actions, period=15):
    da = np.abs(np.diff(actions[:, :5], axis=0)).sum(1)
    ph = np.array([np.median(da[k::period]) for k in range(period)])
    return float(ph.max() / np.median(ph))


def session_log(root):
    d = Path(root).parent / "_sessions" / Path(root).name
    man = json.loads((d / "session.json").read_text()) if (d / "session.json").exists() else None
    ev = [json.loads(line) for line in open(d / "events.jsonl")] if (d / "events.jsonl").exists() else []
    return d, man, ev


def training_prompts(man):
    root = ((man or {}).get("training") or {}).get("dataset_root")
    try:
        eps = pd.read_parquet(Path(root) / "meta/episodes", columns=["tasks"])
        return {t for ts in eps["tasks"] for t in ts}
    except Exception:
        return None


def strip(root, ep, marks, out):
    eps = pd.read_parquet(f"{root}/meta/episodes")
    row = eps[eps.episode_index == ep].iloc[0]
    cams = [c[len("videos/"):-len("/chunk_index")] for c in eps.columns if c.startswith("videos/") and c.endswith("/chunk_index")]
    cam = next((c for c in cams if "top_down" in c), None) or next((c for c in cams if "scene" in c), None) \
        or next(c for c in cams if "wrist" not in c)
    video = f"{root}/videos/{cam}/chunk-{int(row[f'videos/{cam}/chunk_index']):03d}/file-{int(row[f'videos/{cam}/file_index']):03d}.mp4"
    t0 = float(row[f"videos/{cam}/from_timestamp"])
    tiles = []
    for idx, cap in marks:
        tmp = out.with_suffix(".tmp.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0 + idx / 30:.3f}", "-i", video, "-frames:v", "1", str(tmp)])
        if tmp.exists():
            im = Image.open(tmp).convert("RGB").crop(CROP).resize((300, 480))
            ImageDraw.Draw(im).text((4, 4), f"{idx / 30:.1f}s {cap}", fill=(255, 0, 0))
            tiles.append(im)
            tmp.unlink()
    if tiles:
        img = Image.new("RGB", (300 * len(tiles), 480), "white")
        for k, t in enumerate(tiles):
            img.paste(t, (300 * k, 0))
        img.save(out, quality=88)


def assess_take(s, G, Rr):
    """Every hold (empty or on a vial, carried or not) and the first carried one."""
    holds = []
    for gi, ri in all_events(s):
        end = ri if ri is not None else len(s) - 1
        empty = bool(np.median(s[gi:end + 1, 5]) < EMPTY_GRIP)
        travel = float(np.linalg.norm(s[gi:end + 1, :5] - s[gi, :5], axis=1).max())
        holds.append({"grasp": gi, "release": ri, "at": G.where(s[gi]),
                      "put": Rr.where(s[ri]) if ri is not None else None,
                      "empty": empty, "carried": not empty and travel > CARRY_POSE_DEG})
    carried = next((h for h in holds if h["carried"]), None)
    return holds, carried


def assess(root, G, Rr, moves, out_dir):
    name = Path(root).name
    try:
        df = load(root)
    except Exception:
        return None, f"### {name}\nsession still open -- its data is written at /stop\n"
    if df is None:
        return None, f"### {name}\nno data\n"
    tasks = pd.read_parquet(f"{root}/meta/tasks.parquet")
    tmap = {int(r.task_index): t for t, r in tasks.iterrows()}
    log_dir, man, ev = session_log(root)
    prompts = training_prompts(man)
    takes = list(df.groupby("episode_index"))
    # flux3 raises NotImplementedError for RTC (modeling_flux3.py), so a FLUX session is always sync;
    # its 32-action chunks simply do not leave the 15-frame spike this detector looks for.
    is_flux = Path(root).parent.name.startswith("flux")
    if man:
        mode = f"{man['inference']} (log)"
        period = int(man.get("n_action_steps") or 15)
    elif is_flux:
        period, mode = 32, "sync (FLUX has no RTC)"
    else:
        period = 15
        peaks = [chunk_peak(np.stack(g["action"].values), period) for _, g in takes if len(g) >= 120]
        mode = "unknown" if not peaks else ("sync" if np.median(peaks) >= SYNC_PEAK else "rtc") + \
            f" (inferred, chunk-phase spike x{np.median(peaks):.1f})"
    step = (man or {}).get("step") or name.split("_")[0]
    head = f"### {name} -- step {step}, {mode}, {len(takes)} take(s)"
    lines = [head]
    if man:
        started = sum(e["kind"] == "event" and e.get("name") == "SEGMENT_STARTED" for e in ev)
        if started != len(takes):
            lines.append(f"!! log has {started} take starts but the recording has {len(takes)} episodes")
        for e in ev:
            if e["kind"] == "failure":
                tb = (e.get("traceback") or "").strip().splitlines()
                lines.append(f"!! take {e['take']}: {e['name']}" + (f": {tb[-1]}" if tb else ""))
        end = next((e for e in ev if e["kind"] == "session_end"), None)
        if end and end.get("exit") not in (0, None):
            lines.append(f"!! session exited with {end['exit']}")
    else:
        lines.append(f"(no session log in {log_dir.parent.name}/ -- recorded before tools/rollout_logged.py)")
    notes = {}
    for e in ev:
        if e["kind"] == "note":
            notes.setdefault(e["take"], []).append(e["text"])
    rows = []
    for ep, g in takes:
        g = g.sort_values("frame_index")
        s = np.stack(g["observation.state"].values)
        task = tmap.get(int(g["task_index"].iloc[0]), "?")
        want = parse_move(task)
        flags = []
        if want is None:
            flags.append("no move readable from the prompt")
        elif not moves[want]:
            flags.append("move NEVER TRAINED")
        if prompts is not None and task not in prompts:
            flags.append("not a training sentence")
        holds, carried = assess_take(s, G, Rr)
        on_vial = [h for h in holds if not h["empty"]]
        empty = [h for h in holds if h["empty"]]
        last = s[-min(10, len(s))]
        short = len(s) / 30 < SHORT_TAKE_S
        if short:
            src_txt, src_ok = f"take ended after {len(s) / 30:.1f} s", False
        elif on_vial:
            src_txt = fmt(on_vial[0]["at"])
            src_ok = want is not None and matches(on_vial[0]["at"], want[0])
        elif empty:
            src_txt, src_ok = f"closed on nothing at {fmt(empty[0]['at'])}", False
        else:
            src_txt, src_ok = f"no grasp (hovered near {fmt(G.where(last))})", False
        if empty and on_vial:
            src_txt += f" (+{len(empty)} empty close{'s' * (len(empty) > 1)})"
        n_try = (on_vial.index(carried) + 1) if carried else len(on_vial)
        if carried is None:
            dst_txt, dst_ok = ("never lifted" if on_vial else "-"), False
        elif carried["put"] is None:
            over = Rr.where(last)
            hit = want is not None and matches(over, want[1])
            dst_txt, dst_ok = f"never let go -- held over {fmt(over)}{' (the right slot)' if hit else ''}", False
        else:
            dst_txt = fmt(carried["put"])
            dst_ok = want is not None and matches(carried["put"], want[1])
        rows.append({"take": int(ep), "secs": len(s) / 30, "asked": code(want) if want else task,
                     "flags": flags, "from": src_txt, "src_ok": src_ok, "grasps": n_try,
                     "lifted": carried is not None, "to": dst_txt, "dst_ok": dst_ok, "short": short,
                     "notes": notes.get(int(ep), []), "task": task, "strip": f"{name}_t{int(ep)}.jpg",
                     # frames of every hold, for --json (the project site times its clips with these)
                     "holds": [{"grasp": int(h["grasp"]), "release": None if h["release"] is None else int(h["release"]),
                                "at": fmt(h["at"]), "put": fmt(h["put"]) if h["put"] else None,
                                "empty": h["empty"], "carried": h["carried"]} for h in holds]})
        marks = [(min(5, len(s) - 1), "start")]
        for h in holds[:3]:
            marks.append((h["grasp"], "grasp"))
            if h["release"] is not None:
                marks.append((h["release"], "release"))
        if carried and carried not in holds[:3]:
            marks += [(carried["grasp"], "grasp")] + ([(carried["release"], "release")] if carried["release"] else [])
        marks.append((max(len(s) - 10, 0), "end"))
        strip(root, int(ep), marks, out_dir / f"{name}_t{int(ep)}.jpg")
    lines.append("")
    lines.append("| take | s | asked | took from | grasps | lifted | let go at | source | dest | notes |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        asked = r["asked"] + ("" if not r["flags"] else " **(" + "; ".join(r["flags"]) + ")**")
        lines.append(f"| [{r['take']}]({name}_t{r['take']}.jpg) | {r['secs']:.0f} | {asked} | {r['from']} | {r['grasps']} | "
                     f"{'yes' if r['lifted'] else 'no'} | {r['to']} | {'ok' if r['src_ok'] else 'WRONG'} | "
                     f"{'ok' if r['dst_ok'] else 'WRONG'} | {' / '.join(r['notes'])} |")
    return {"name": name, "policy": Path(root).parent.name.split("_")[0], "day": name.split("_")[-2],
            "mode": mode.split()[0], "inferred": man is None, "step": step, "rows": rows}, "\n".join(lines) + "\n"


def main():
    os.chdir(DATA)  # recording roots given on the command line are inside the data folder, as before
    ap = argparse.ArgumentParser()
    ap.add_argument("sessions", nargs="*", help="recording roots; default: every session of --day")
    ap.add_argument("--day", default=datetime.date.today().strftime("%Y%m%d"))
    ap.add_argument("--json", action="store_true", help="also write report.json, every take with its hold frames")
    a = ap.parse_args()
    roots = a.sessions or sorted(d for r in ROLLOUT_ROOTS for d in glob.glob(f"{DATA}/{r}/*_{a.day}_*")
                                 if Path(d).is_dir() and not Path(d).name.startswith("_"))
    day = a.day if not a.sessions else Path(roots[0]).name.split("_")[-2]
    out_dir = DATA / "outputs/rollout_reports" / day
    out_dir.mkdir(parents=True, exist_ok=True)
    G, Rr, moves = reference()
    parts, summary = [f"# Rollouts {day}\n"], []
    for root in roots:
        res, text = assess(root, G, Rr, moves, out_dir)
        print(text)
        parts.append(text)
        if res:
            summary.append(res)
    # one line per (checkpoint, mode): takes whose prompt was a trained move
    tally = {}
    for res in summary:
        for r in res["rows"]:
            if r["short"] or any("NEVER" in f or "no move" in f for f in r["flags"]):
                continue
            t = tally.setdefault((res["step"], res["mode"]), Counter())
            t["takes"] += 1; t["source"] += r["src_ok"]; t["lifted"] += r["lifted"]; t["dest"] += r["dst_ok"]
    lines = [f"## Summary (trained moves only; takes under {SHORT_TAKE_S} s left out)", "",
             "| step | mode | takes | right source | lifted | right destination |", "|---|---|---|---|---|---|"]
    for (step, mode), t in sorted(tally.items(), key=lambda kv: str(kv[0])):
        lines.append(f"| {step} | {mode} | {t['takes']} | {t['source']} | {t['lifted']} | {t['dest']} |")
    print("\n".join(lines))
    parts.insert(1, "\n".join(lines) + "\n")
    (out_dir / "report.md").write_text("\n".join(parts))
    if a.json:
        tallies = [{"step": step, "mode": mode, **t} for (step, mode), t in sorted(tally.items(), key=lambda kv: str(kv[0]))]
        (out_dir / "report.json").write_text(json.dumps({"day": day, "summary": tallies, "sessions": summary}, indent=1))
    print(f"\nreport: {out_dir / 'report.md'}   strips: {out_dir}/<session>_t<take>.jpg")


if __name__ == "__main__":
    main()
