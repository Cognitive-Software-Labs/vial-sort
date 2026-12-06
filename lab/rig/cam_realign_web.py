#!/usr/bin/env python3
"""
Camera re-alignment page for localhost -- built for left_top (/dev/video12).

Shows the LIVE feed next to the FIRST FRAME of any recorded episode (frame 0 = the
robot's start pose, so the scene is comparable), overlays them, measures how far
the camera has drifted (shift / roll / zoom) and tells you which way to nudge it.
Also scans every episode's frame 0 so you can see WHEN the camera moved.

  lab/.venv/bin/python lab/rig/cam_realign_web.py                # then open http://localhost:8770
  lab/.venv/bin/python lab/rig/cam_realign_web.py --cam left_top --device /dev/video12

The camera is closed to anything else while this runs (V4L2 is single-owner), so
stop it before recording / rolling out. Ctrl-C when done.
"""

import argparse
import glob
import json
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import av
import cv2
import numpy as np
import pandas as pd

ROOT = Path(os.environ.get("LAB_DATA", Path.home() / "lerobot")).expanduser()  # the data folder
DATA = ROOT / "data"
CAMS_JSON = Path(__file__).resolve().parents[1] / "config" / "cameras.json"

# ---------------------------------------------------------------- live camera


class Live:
    def __init__(self, device, fourcc, w, h, fps):
        self.device, self.fourcc, self.w, self.h, self.fps = device, fourcc, w, h, fps
        self.frame = None  # latest BGR
        self.jpg = None
        self.error = "starting"
        self.n = 0
        self.t_last = 0.0
        self.lock = threading.Lock()
        threading.Thread(target=self._run, daemon=True).start()

    def _run(self):
        while True:
            cap = cv2.VideoCapture(self.device, cv2.CAP_V4L2)
            cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*self.fourcc))
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.w)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.h)
            cap.set(cv2.CAP_PROP_FPS, self.fps)
            if not cap.isOpened():
                self.error = f"cannot open {self.device} (busy? recording/rollout running?)"
                time.sleep(2)
                continue
            self.error = None
            fails = 0
            while fails < 30:
                ok, f = cap.read()
                if not ok:
                    fails += 1
                    time.sleep(0.03)
                    continue
                fails = 0
                ok, buf = cv2.imencode(".jpg", f, [cv2.IMWRITE_JPEG_QUALITY, 85])
                with self.lock:
                    self.frame, self.jpg, self.n, self.t_last = f, buf.tobytes(), self.n + 1, time.time()
            cap.release()
            self.error = "camera stopped delivering frames, retrying"


# ------------------------------------------------------------ recorded frames


class Datasets:
    def __init__(self, cam):
        self.cam = cam
        self.key = f"observation.images.{cam}"
        self.cache = {}  # (ds, ep) -> BGR frame 0
        self.lock = threading.Lock()

    def list(self):
        out = []
        for d in sorted(DATA.iterdir()):
            if (d / "videos" / self.key).is_dir() and (d / "meta" / "episodes").is_dir():
                out.append(d.name)
        return out

    def episodes(self, ds):
        fs = sorted(glob.glob(str(DATA / ds / "meta/episodes/*/*.parquet")))
        df = pd.concat([pd.read_parquet(f) for f in fs]).sort_values("episode_index")
        k = f"videos/{self.key}/"
        return df[["episode_index", "length", k + "chunk_index", k + "file_index", k + "from_timestamp"]].rename(
            columns={k + "chunk_index": "chunk", k + "file_index": "file", k + "from_timestamp": "t0"}
        )

    def frame0(self, ds, ep):
        with self.lock:
            if (ds, ep) in self.cache:
                return self.cache[(ds, ep)]
        df = self.episodes(ds)
        r = df[df.episode_index == ep].iloc[0]
        path = DATA / ds / "videos" / self.key / f"chunk-{int(r.chunk):03d}" / f"file-{int(r.file):03d}.mp4"
        c = av.open(str(path))
        s = c.streams.video[0]
        c.seek(int(float(r.t0) / s.time_base), stream=s, backward=True)
        img = None
        for fr in c.decode(s):
            if fr.time >= float(r.t0) - 1e-3:
                img = fr.to_ndarray(format="bgr24")
                break
        c.close()
        if img is None:
            raise RuntimeError(f"no frame at t={r.t0} in {path}")
        with self.lock:
            self.cache[(ds, ep)] = img
        return img


# ----------------------------------------------------------------- alignment

_orb = cv2.ORB_create(2500)
_bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)


def _prep(img):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    return cv2.createCLAHE(2.0, (8, 8)).apply(g)


def estimate(live, ref):
    """Similarity transform live->ref (RANSAC on ORB matches, so the moving arm / vials
    are rejected as outliers). Returns None if there is not enough static structure."""
    a, b = _prep(live), _prep(ref)
    ka, da = _orb.detectAndCompute(a, None)
    kb, db = _orb.detectAndCompute(b, None)
    if da is None or db is None or len(ka) < 12 or len(kb) < 12:
        return None
    m = sorted(_bf.match(da, db), key=lambda x: x.distance)[:400]
    if len(m) < 12:
        return None
    pa = np.float32([ka[x.queryIdx].pt for x in m])
    pb = np.float32([kb[x.trainIdx].pt for x in m])
    M, inl = cv2.estimateAffinePartial2D(pa, pb, method=cv2.RANSAC, ransacReprojThreshold=3.0)
    if M is None or inl.sum() < 10:
        return None
    s = float(np.hypot(M[0, 0], M[1, 0]))
    rot = float(np.degrees(np.arctan2(M[1, 0], M[0, 0])))  # image coords, y down: + = clockwise
    h, w = ref.shape[:2]
    # shift of the image CENTRE (what the eye sees), not of the origin
    c = np.array([w / 2, h / 2, 1.0])
    d = (M @ c) - c[:2]
    # residual after warping
    warped = cv2.warpAffine(live, M, (w, h))
    diff = float(np.mean(cv2.absdiff(cv2.cvtColor(warped, cv2.COLOR_BGR2GRAY), cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY))))
    raw = float(np.mean(cv2.absdiff(cv2.cvtColor(live, cv2.COLOR_BGR2GRAY), cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY))))
    return dict(dx=float(d[0]), dy=float(d[1]), rot=rot, scale=s, inliers=int(inl.sum()), matches=len(m), diff_raw=raw, diff_aligned=diff)


def advice(e):
    """Plain-language fix. dx,dy,rot,scale describe how the LIVE picture must move on
    screen to land on the reference; the camera moves the opposite way."""
    if e is None:
        return ["Not enough matching background. Are the same rack / table / lighting in view? Arm at home?"], False
    out = []
    ok = True
    if abs(e["dx"]) > 2:
        ok = False
        out.append(
            f"Picture must slide {'RIGHT' if e['dx'] > 0 else 'LEFT'} {abs(e['dx']):.0f}px "
            f"-> PAN the camera {'LEFT' if e['dx'] > 0 else 'RIGHT'}."
        )
    if abs(e["dy"]) > 2:
        ok = False
        out.append(
            f"Picture must slide {'DOWN' if e['dy'] > 0 else 'UP'} {abs(e['dy']):.0f}px "
            f"-> TILT the camera {'UP' if e['dy'] > 0 else 'DOWN'}."
        )
    if abs(e["rot"]) > 0.4:
        ok = False
        out.append(
            f"Picture must rotate {'CLOCKWISE' if e['rot'] > 0 else 'COUNTER-CLOCKWISE'} {abs(e['rot']):.1f}deg "
            f"-> ROLL the camera {'COUNTER-CLOCKWISE' if e['rot'] > 0 else 'CLOCKWISE'} (level the horizon)."
        )
    if abs(e["scale"] - 1) > 0.01:
        ok = False
        out.append(
            f"Scene is {'too SMALL' if e['scale'] > 1 else 'too BIG'} by {abs(e['scale'] - 1) * 100:.1f}% "
            f"-> move the camera {'CLOSER to' if e['scale'] > 1 else 'FARTHER from'} the table."
        )
    if ok:
        out.append("ALIGNED -- within 2px / 0.4deg / 1%. Tighten the screws without bumping it.")
    return out, ok


# -------------------------------------------------------------------- server

class H(BaseHTTPRequestHandler):
    live: Live
    ds: Datasets
    html: str

    def log_message(self, *a):
        pass

    def _send(self, body, ctype, code=200):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, o, code=200):
        self._send(json.dumps(o).encode(), "application/json", code)

    def do_GET(self):
        u = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        try:
            self.route(u.path, q)
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception as ex:  # report to the page instead of dying silently
            self._json({"error": f"{type(ex).__name__}: {ex}"}, 500)

    def route(self, p, q):
        L, D = self.live, self.ds
        if p == "/":
            return self._send(self.html.encode(), "text/html; charset=utf-8")
        if p == "/api/status":
            return self._json(dict(cam=D.cam, device=L.device, error=L.error, frames=L.n,
                                   age=(time.time() - L.t_last) if L.t_last else None, w=L.w, h=L.h))
        if p == "/api/datasets":
            return self._json(D.list())
        if p == "/api/episodes":
            df = D.episodes(q["ds"])
            return self._json(df.episode_index.astype(int).tolist())
        if p == "/snap.jpg":
            with L.lock:
                jpg = L.jpg
            if jpg is None:
                return self._send(b"no frame yet", "text/plain", 503)
            return self._send(jpg, "image/jpeg")
        if p == "/live.mjpg":
            self.send_response(200)
            self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=f")
            self.end_headers()
            last = -1
            while True:
                with L.lock:
                    jpg, n = L.jpg, L.n
                if jpg is None or n == last:
                    time.sleep(0.01)
                    continue
                last = n
                self.wfile.write(b"--f\r\nContent-Type: image/jpeg\r\nContent-Length: %d\r\n\r\n" % len(jpg) + jpg + b"\r\n")
                time.sleep(1 / 20)
        if p == "/ref.jpg":
            img = D.frame0(q["ds"], int(q["ep"]))
            return self._send(cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 90])[1].tobytes(), "image/jpeg")
        if p == "/api/align":
            with L.lock:
                f = None if L.frame is None else L.frame.copy()
            if f is None:
                return self._json({"error": L.error or "no live frame yet"})
            e = estimate(f, D.frame0(q["ds"], int(q["ep"])))
            msg, ok = advice(e)
            return self._json(dict(est=e, advice=msg, aligned=ok))
        if p == "/api/drift":
            # every episode's frame 0 vs. the chosen reference episode: WHEN did the camera move?
            ref = D.frame0(q["ds"], int(q["ref"]))
            rows = []
            for ep in D.episodes(q["ds"]).episode_index.astype(int):
                e = estimate(D.frame0(q["ds"], ep), ref)
                rows.append(dict(ep=ep, est=e))
            return self._json(rows)
        self._send(b"not found", "text/plain", 404)


def resolve_device(cam):
    cfg = json.loads(CAMS_JSON.read_text())["cameras"][cam]
    path = cfg["match"].get("path")
    dev = f"/dev/v4l/by-path/{path}-video-index0" if path else None
    return dev, cfg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cam", default="left_top", help="dataset camera key / cameras.json name")
    ap.add_argument("--device", default=None, help="override, e.g. /dev/video12")
    ap.add_argument("--port", type=int, default=8770)
    a = ap.parse_args()
    dev, cfg = resolve_device(a.cam)
    dev = a.device or dev
    print(f"camera {a.cam}: {dev} -> {Path(dev).resolve()}  ({cfg['fourcc']} {cfg['width']}x{cfg['height']}@{cfg['fps']})")
    H.live = Live(dev, cfg["fourcc"], cfg["width"], cfg["height"], cfg["fps"])
    H.ds = Datasets(a.cam)
    H.html = (Path(__file__).parent / "cam_realign_web.html").read_text()
    print(f"open http://localhost:{a.port}")
    ThreadingHTTPServer(("127.0.0.1", a.port), H).serve_forever()


if __name__ == "__main__":
    main()
