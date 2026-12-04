"""Send the offline check's moments through the arm's inference path (isaac_remote stand-in -> isaac_server.py) and
compare its chunks with the offline check's predictions. Run from ~/lerobot with the lerobot venv:
    .venv/bin/python <this> <pretrained_model> <offline_check json> <out json>
"""
import json, os, sys, tempfile, time
from pathlib import Path
import numpy as np, torch
sys.path[:0] = ["tools/isaac", "tools"]
from isaac_remote import proxy
from isaac_remote.configuration_isaac_remote import IsaacRemoteConfig
from isaac_remote.modeling_isaac_remote import IsaacRemotePolicy
from lerobot.datasets.lerobot_dataset import LeRobotDataset

ckpt, ref_path, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
ref = json.loads(ref_path.read_text()); rows = ref["rows"]
FPS, CHUNK = 30, 60
episodes = ref["summary"]["episodes"]
ds = LeRobotDataset(repo_id="local/vial-sort-ws220_canon_trim", root="data/vial-sort-ws220_canon_trim", episodes=episodes,
                    video_backend="pyav", delta_timestamps={"action": [k / FPS for k in range(CHUNK)]})
pos_of = {int(v): i for i, v in enumerate(np.asarray(ds.hf_dataset["index"]))}
d = Path(tempfile.mkdtemp(prefix="isaac_proxy_"))
proxy.write_proxy(ckpt, d)
cfg = IsaacRemoteConfig.from_pretrained(d)
print("camera_map", cfg.camera_map, flush=True)
os.environ["ROLLOUT_SESSION_DIR"] = str(out.parent)
pol = IsaacRemotePolicy(cfg)
res = []
for r in rows:
    item = ds[pos_of[r["index"]]]
    batch = {f"observation.images.{cam}": item[f"observation.images.{cam}"].unsqueeze(0) for _, cam in cfg.camera_map}
    batch.update({"observation.state": item["observation.state"].unsqueeze(0).float(), "task": [item["task"]]})
    chunk = pol._request(batch, r["t"]).numpy()
    gt = item["action"].float().numpy()[:30]; valid = ~item["action_is_pad"].numpy()[:30]
    err = np.abs(chunk[:30] - gt)[valid].mean(0)
    res.append({"index": r["index"], "first_diff": float(np.abs(chunk[0] - np.array(r["pred_first"])).max()),
                "err": err.tolist(), "err_offline": r["err"]})
pol._server.close()
D = np.array([x["first_diff"] for x in res]); E = np.array([x["err"] for x in res]); O = np.array([x["err_offline"] for x in res])
summary = {"ckpt": str(ckpt), "moments": len(res), "camera_map": cfg.camera_map,
           "first_action_max_abs_diff_deg": round(float(D.max()), 4), "first_action_median_abs_diff_deg": round(float(np.median(D)), 4),
           "mae_mean_remote": round(float(E.mean()), 2), "mae_mean_offline": round(float(O.mean()), 2)}
print(json.dumps(summary, indent=1)); out.write_text(json.dumps({"summary": summary, "rows": res}, indent=1))
sys.stdout.flush(); os._exit(0)
