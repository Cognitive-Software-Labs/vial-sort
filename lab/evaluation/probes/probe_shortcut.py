"""Where does pi0.5 get the vial's SOURCE and DESTINATION from: the prompt, or the scene?

    lab/.venv/bin/python lab/evaluation/probes/probe_shortcut.py [<ckpt|step> ...]     (RUN_DIR as in probe_digits.py)
    lab/.venv/bin/python lab/evaluation/probes/probe_shortcut.py --data-only --root data/<new> --sheet <its sheet, absolute>
        screens a NEW recording before training: if a frame can still name the destination, the model will cheat again

Built 2026-10-21 to answer "underfit, overfit, or what?" after step 12000 of the
base12k run followed source digits on the arm but not destination digits. All on
TRAINING frames of the checkpoint's own dataset, so "it never saw this" is ruled out.

  1 DATA    no model. Can the scene alone name the destination? The sheet records 20
            runs x 5 consecutive episodes, one destination per run, each run in one
            sitting. Leave-one-out nearest neighbour over the first frame of every
            episode: how often the closest OTHER episode is from the same run, and has
            the same destination, versus chance. 'another run' looks only at episodes of
            other runs -- the screen for a triplet sheet (SORT_SHEET_WS_CONTRAST), where
            the nearest episode is a sibling with a different destination by design.
            Destinations come from --sheet, so a raw recording works before the relabel.
  2 DEST    shortly after the grasp of episode A, the prediction under seven inputs:
            A as recorded; A with the prompt's destination swapped to B's (or no prompt);
            A with the 4 scene cameras / the wrist / all 5 cameras / the state from B,
            an episode with the SAME source and a different destination. Scored on the
            predicted shoulder pan over the 50-step chunk against the two recorded
            futures: -1 = A's destination, +1 = B's.
  3 SOURCE  first frame of an episode whose source rack holds another vial: the prompt
            names that other vial. Scored -1 = still the recorded vial, +1 = the prompted one.

Reading: an input that moves the score to +1 is where the decision comes from. A
prompt swap that stays at -1 while a camera swap goes to +1 means the destination is
read off the scene (memorised per episode or run), not from the text.
"""
import argparse
import os
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

LAB = Path(__file__).resolve().parents[2]
DATA = Path(os.environ.get("LAB_DATA", Path.home() / "lerobot")).expanduser()  # datasets, recordings, outputs
sys.path.insert(0, str(LAB / "evaluation"))
from assess_rollouts import events  # noqa: E402
from vial_prompts import code, parse_move  # noqa: E402

from lerobot.datasets.lerobot_dataset import LeRobotDataset  # noqa: E402
from lerobot.policies import get_policy_class, make_pre_post_processors  # noqa: E402

RUN_DIR = os.environ.get("RUN_DIR", "outputs/pi05_full_vial-sort-ws100_canon_base12k")
SHEET = LAB / "recording/sheets/SORT_SHEET_WS.txt"
SCENE = ("observation.images.top_down", "observation.images.left_top",
         "observation.images.left_bottom", "observation.images.right")
WRIST = ("observation.images.wrist",)
SEEDS = 2
H = 50  # chunk length


def sheet_scenes(sheet=SHEET):
    """ep -> (run, {('left'|'right', slot): occupied}) from the recording sheet."""
    out, run = {}, None
    for line in Path(sheet).read_text().splitlines():
        m = re.match(r"RUN (\d+)/", line)
        if m:
            run = int(m.group(1))
        m = re.match(r"\s*ep (\d+) \| L: (.*?)\| R: (.*?)\|", line)
        if m:
            occ = {}
            for rack, cells in (("left", m.group(2)), ("right", m.group(3))):
                for i, c in enumerate((cells.split() + ["."] * 6)[:6]):
                    occ[(rack, i + 1)] = c != "."
            out[int(m.group(1))] = (run, occ)
    return out


class Episodes:
    def __init__(self, root):
        self.ds = LeRobotDataset("probe", root=root)
        df = pd.concat(pd.read_parquet(f) for f in sorted(Path(root).glob("data/*/*.parquet")))
        self.state, self.action, self.start = {}, {}, {}
        for ep, g in df.groupby("episode_index"):
            g = g.sort_values("frame_index")
            self.state[ep] = np.stack(g["observation.state"].values)
            self.action[ep] = np.stack(g["action"].values)
            self.start[ep] = int(g["index"].iloc[0])
        self.task = {int(e["episode_index"]): e["tasks"][0] for e in self.ds.meta.episodes}
        self.move = {ep: parse_move(t) for ep, t in self.task.items()}

    def item(self, ep, t):
        return self.ds[self.start[ep] + t]


def sheet_dests(sheet=SHEET):
    """ep -> destination place from the sheet's '-> RIGHT pos 3' / '-> BIN' (same form as parse_move)."""
    out = {}
    for line in Path(sheet).read_text().splitlines():
        m = re.match(r"\s*ep (\d+) \|.*->\s*(BIN|LEFT pos (\d)|RIGHT pos (\d))", line)
        if m:
            d = m.group(2)
            out[int(m.group(1))] = ("bin", None) if d == "BIN" else (d.split()[0].lower(), int(d.split()[-1]))
    return out


def data_check(E, scenes, dests=None):
    """Leave-one-out nearest neighbour on the first frame, per camera.

    The destination comes from the sheet when given (a raw recording's label names only the
    source), else from the prompt. 'another run' searches only episodes of OTHER runs: in a
    triplet sheet the nearest episode is nearly always a sibling (same layout, a different
    destination by design), so the plain 'same destination' reads low for free -- the
    another-run number is the honest screen and must be near its chance.
    """
    eps = sorted(E.state)
    first = {ep: E.item(ep, 0) for ep in eps}
    run = {ep: scenes[ep][0] for ep in eps}
    dest = {ep: dests[ep] if dests and ep in dests else E.move[ep][1] for ep in eps}
    other = np.array([[run[a] != run[b] for b in eps] for a in eps])
    same_run_chance = np.mean([(sum(run[o] == run[e] for o in eps) - 1) / (len(eps) - 1) for e in eps])
    same_dest_chance = np.mean([(sum(dest[o] == dest[e] for o in eps) - 1) / (len(eps) - 1) for e in eps])
    other_dest_chance = np.mean([sum(dest[o] == dest[e] for o in eps if run[o] != run[e]) /
                                 sum(run[o] != run[e] for o in eps) for e in eps])
    print(f"\n1 DATA  nearest other episode by first frame, {len(eps)} episodes in {len(set(run.values()))} runs")
    print(f"        (chance: same run {same_run_chance:.0%}, same destination {same_dest_chance:.0%}, "
          f"another run with the same destination {other_dest_chance:.0%})")
    for cam in SCENE + WRIST:
        f = np.stack([torch.nn.functional.interpolate(first[ep][cam][None], size=(24, 32), mode="area")[0].numpy().ravel()
                      for ep in eps])
        d = ((f[:, None] - f[None]) ** 2).sum(-1)
        np.fill_diagonal(d, np.inf)
        nn = d.argmin(1)
        nn_other = np.where(other, d, np.inf).argmin(1)
        r = np.mean([run[eps[i]] == run[eps[j]] for i, j in enumerate(nn)])
        s = np.mean([dest[eps[i]] == dest[eps[j]] for i, j in enumerate(nn)])
        x = np.mean([dest[eps[i]] == dest[eps[j]] for i, j in enumerate(nn_other)])
        print(f"   {cam.split('.')[-1]:12s} same run {r:4.0%}   same destination {s:4.0%}   "
              f"another run: same destination {x:4.0%}")


class Model:
    def __init__(self, path):
        self.policy = get_policy_class("pi05").from_pretrained(path).to("cuda").eval()
        self.pre, self.post = make_pre_post_processors(policy_cfg=self.policy.config, pretrained_path=path,
                                                       preprocessor_overrides={"device_processor": {"device": "cuda"}})

    def chunk(self, item, task):
        b = {k: (v.unsqueeze(0) if torch.is_tensor(v) else v) for k, v in item.items()}
        b["task"] = [task]
        out = []
        for s in range(SEEDS):
            torch.manual_seed(s)
            with torch.inference_mode():
                out.append(self.post(self.policy.predict_action_chunk(self.pre(dict(b)))).squeeze(0).float().cpu().numpy())
        return np.mean(out, 0)


def follows(pred, fa, fb):
    """-1 = the prediction is A's future, +1 = B's (mean |d pan| over the chunk)."""
    da, db = np.abs(pred - fa).mean(), np.abs(pred - fb).mean()
    return float((da - db) / (da + db + 1e-6))


def dest_pairs(E):
    """(A, B, offset): same source slot, different destination, futures apart by >= 10 deg of pan."""
    grasp = {ep: events(E.state[ep])[0] for ep in E.state}
    by_src = {}
    for ep, mv in E.move.items():
        if mv is not None and grasp[ep] is not None:
            by_src.setdefault(mv[0], []).append(ep)
    pairs = []
    for src, group in sorted(by_src.items()):
        for a in group:
            for b in group:
                if a >= b or E.move[a][1] == E.move[b][1]:
                    continue
                for off in (0, 10, 20, 30):
                    ta, tb = grasp[a] + off, grasp[b] + off
                    if max(ta, tb) + H > min(len(E.state[a]), len(E.state[b])):
                        break
                    fa = E.action[a][ta:ta + H, 0] - E.state[a][ta, 0]
                    fb = E.action[b][tb:tb + H, 0] - E.state[b][tb, 0]
                    if abs(fa[-1] - fb[-1]) >= 10 and abs(E.state[a][ta, 0] - E.state[b][tb, 0]) <= 5:
                        pairs.append((a, ta, b, tb))
                        break
    # spread over sources, at most 3 per source
    out, per = [], {}
    for p in pairs:
        s = E.move[p[0]][0]
        if per.get(s, 0) < 3:
            out.append(p); per[s] = per.get(s, 0) + 1
    return out


def dest_check(M, E, pairs):
    conds = ("as recorded", "prompt -> B", "no prompt", "scene cams <- B", "wrist <- B", "all 5 cams <- B", "state <- B")
    scores = {c: [] for c in conds}
    for a, ta, b, tb in pairs:
        for (x, tx, y, ty) in ((a, ta, b, tb), (b, tb, a, ta)):   # both directions
            ix, iy = E.item(x, tx), E.item(y, ty)
            fx = E.action[x][tx:tx + H, 0] - E.state[x][tx, 0]
            fy = E.action[y][ty:ty + H, 0] - E.state[y][ty, 0]
            base = E.state[x][tx, 0]

            def run(item, task, base=base):
                return follows(M.chunk(item, task)[:, 0] - base, fx, fy)

            mix = lambda keys: {**ix, **{k: iy[k] for k in keys}}  # noqa: E731
            scores["as recorded"].append(run(ix, E.task[x]))
            scores["prompt -> B"].append(run(ix, E.task[y]))
            scores["no prompt"].append(run(ix, ""))
            scores["scene cams <- B"].append(run(mix(SCENE), E.task[x]))
            scores["wrist <- B"].append(run(mix(WRIST), E.task[x]))
            scores["all 5 cams <- B"].append(run(mix(SCENE + WRIST), E.task[x]))
            st = dict(ix); st["observation.state"] = iy["observation.state"]
            scores["state <- B"].append(run(st, E.task[x], base=E.state[y][ty, 0]))
    print(f"\n2 DEST  {len(pairs)} pairs x 2 directions, after the grasp. score -1 = A's destination, +1 = B's")
    for c in conds:
        v = np.array(scores[c])
        print(f"   {c:18s} {v.mean():+.2f}   (follows B in {np.mean(v > 0):4.0%})")
    return scores


def source_check(M, E, scenes):
    grasp_pan = {}
    for ep, mv in E.move.items():
        g = events(E.state[ep])[0]
        if mv is not None and g is not None:
            grasp_pan.setdefault(mv[0], []).append(E.state[ep][g, 0])
    med = {k: float(np.median(v)) for k, v in grasp_pan.items()}
    rows = []
    for ep, mv in sorted(E.move.items()):
        if mv is None or len(E.state[ep]) < H + 1:
            continue
        (rack, slot), dst = mv
        others = [s for s in (1, 3, 4, 6) if s != slot and scenes[ep][1][(rack, s)] and (rack, s) in med
                  and abs(med[(rack, s)] - med[(rack, slot)]) >= 10]
        if not others:
            continue
        alt = (rack, others[0])
        p0, rec49 = E.state[ep][0, 0], E.action[ep][H - 1, 0]
        frac = np.clip((rec49 - p0) / (med[(rack, slot)] - p0 + 1e-6), 0.2, 1.0)  # how far 1.6 s gets into the reach
        target_alt = p0 + frac * (med[alt] - p0)
        it = E.item(ep, 0)
        prompt = E.task[ep].replace(f"position {slot} of the {rack} rack", f"position {alt[1]} of the {rack} rack")
        pred_rec = M.chunk(it, E.task[ep])[H - 1, 0]
        pred_alt = M.chunk(it, prompt)[H - 1, 0]
        s_rec = follows(np.array([pred_rec]), np.array([rec49]), np.array([target_alt]))
        s_alt = follows(np.array([pred_alt]), np.array([rec49]), np.array([target_alt]))
        rows.append((ep, code(mv), f"{rack[0].upper()}{alt[1]}", s_rec, s_alt))
        if len(rows) >= 16:
            break
    print(f"\n3 SOURCE  {len(rows)} first frames, prompt names another vial on the same rack. score -1 = recorded vial, +1 = prompted one")
    v_rec, v_alt = np.array([r[3] for r in rows]), np.array([r[4] for r in rows])
    print(f"   recorded prompt   {v_rec.mean():+.2f}   (goes to the other vial in {np.mean(v_rec > 0):4.0%})")
    print(f"   other vial named  {v_alt.mean():+.2f}   (goes to the other vial in {np.mean(v_alt > 0):4.0%})")


if __name__ == "__main__":
    here = os.getcwd()  # a relative --sheet is from where you are: the sheets are in lab/
    os.chdir(DATA)  # RUN_DIR, --root and the paths given are inside the data folder, as before
    ap = argparse.ArgumentParser()
    ap.add_argument("checkpoints", nargs="*", default=["12000"])
    ap.add_argument("--root", default="data/vial-sort-ws100_trim_canon", help="the checkpoint's training data")
    ap.add_argument("--sheet", default=str(SHEET), help="the recording sheet of --root")
    ap.add_argument("--skip-data", action="store_true")
    ap.add_argument("--data-only", action="store_true",
                    help="only part 1 -- screen a NEW recording before training: 'same destination' must be near chance")
    a = ap.parse_args()
    a.sheet = os.path.join(here, a.sheet)
    scenes = sheet_scenes(a.sheet)
    E = Episodes(a.root)
    if not a.skip_data:
        data_check(E, scenes, sheet_dests(a.sheet))
    if a.data_only:
        sys.exit(0)
    pairs = dest_pairs(E)
    print("\npairs (A -> B):", ", ".join(f"ep{x} {code(E.move[x])} / ep{y} {code(E.move[y])}" for x, _, y, _ in pairs))
    for c in a.checkpoints:
        path = f"{RUN_DIR}/checkpoints/{int(c):06d}/pretrained_model" if c.isdigit() else c
        print(f"\n== {path}")
        M = Model(path)
        dest_check(M, E, pairs)
        source_check(M, E, scenes)
        del M
        torch.cuda.empty_cache()
