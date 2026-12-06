#!/usr/bin/env python3
"""Resolve logical camera names (left / right / top / wrist) to devices.

/dev/videoN numbering is not stable -- it shifts on replug and reboot. This
resolves by physical identity instead, using lab/config/cameras.json:

    serial     strongest. Unique per unit, so the camera can move to any usb port.
    path       the usb port. Fallback for cameras that report no serial, which is
               the case for both ELP modules here (vid:pid 32e4:9230, serial
               absent). They are told apart ONLY by which port they occupy.
    rs_serial  Intel RealSense ("type": "intelrealsense"). Opened through
               librealsense by its serial, never through /dev/videoN, so its
               uvc nodes are hidden from the opencv side entirely.

Commands
    list      every capture-capable camera attached, with its full identity
    resolve   logical name -> node, and why it matched (exit 1 if any failed)
    snap      grab a frame from each resolved camera into the data folder's ee/cam_ref/
    assign    re-pin names to ports interactively, after moving a cable
    json      emit the --robot.cameras JSON for lerobot
"""

import json
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MAP_FILE = REPO / "config" / "cameras.json"
REF_DIR = Path(os.environ.get("LAB_DATA", Path.home() / "lerobot")).expanduser() / "ee" / "cam_ref"  # in the data folder


def _udev_props(node: str) -> dict[str, str]:
    out = subprocess.run(
        ["udevadm", "info", "-q", "property", "-n", node],
        capture_output=True, text=True,
    ).stdout
    return dict(
        line.split("=", 1) for line in out.splitlines() if "=" in line
    )


REALSENSE_VID = "8086"


def realsense_devices() -> list[dict]:
    """Attached RealSense units as librealsense sees them ([] if pyrealsense2 is missing)."""
    try:
        import pyrealsense2 as rs
    except ImportError:
        return []
    return [
        {
            "rs_serial": d.get_info(rs.camera_info.serial_number),
            "product": d.get_info(rs.camera_info.name),
            "usb": d.get_info(rs.camera_info.usb_type_descriptor),
        }
        for d in rs.context().devices
    ]


def is_realsense(spec: dict) -> bool:
    return spec.get("type") == "intelrealsense"


def capture_nodes() -> list[dict]:
    """Every /dev/videoN that can actually capture.

    Each UVC camera also exposes a metadata node (index 1) with zero capture
    formats; opening it for video fails, so it is filtered out here.

    RealSense nodes are hidden too, because they normally belong to
    librealsense (see realsense_devices) -- EXCEPT one that cams.json pins by
    usb path. The D435i exposes its colour sensor on usb interface 1.3 as an
    ordinary UVC YUYV node, openable by OpenCV like any other camera, and a
    "path" match on it is exactly the request to use it that way. Its depth and
    IR nodes share interface 1.0, so they are never claimed and stay hidden.
    """
    claimed_paths = {
        spec["match"]["path"]
        for spec in load_map().values()
        if not is_realsense(spec) and "path" in spec.get("match", {})
    }
    found = []
    for node in sorted(Path("/dev").glob("video*"), key=lambda p: int(p.name[5:])):
        idx = Path(f"/sys/class/video4linux/{node.name}/index")
        if not idx.exists() or idx.read_text().strip() != "0":
            continue
        p = _udev_props(str(node))
        if p.get("ID_VENDOR_ID") == REALSENSE_VID and p.get("ID_PATH") not in claimed_paths:
            continue
        found.append({
            "node": str(node),
            "serial": p.get("ID_SERIAL_SHORT", ""),
            "path": p.get("ID_PATH", ""),
            "model": f"{p.get('ID_VENDOR_ID', '?')}:{p.get('ID_MODEL_ID', '?')}",
            "product": p.get("ID_V4L_PRODUCT", "?"),
        })
    return found


def load_map() -> dict:
    return json.loads(MAP_FILE.read_text())["cameras"]


def resolve(verbose: bool = False) -> tuple[dict[str, str], list[str]]:
    """name -> node. Returns (resolved, problems)."""
    nodes = capture_nodes()
    rs_devs = realsense_devices()
    cams = load_map()
    resolved, problems = {}, []

    for name, spec in cams.items():
        match = spec["match"]
        if is_realsense(spec):
            serial = match["rs_serial"]
            hit = next((d for d in rs_devs if d["rs_serial"] == serial), None)
            if hit is None:
                problems.append(f"{name}: RealSense rs_serial={serial} not found -- not plugged in?")
                continue
            resolved[name] = f"realsense:{serial}"
            if not hit["usb"].startswith("3"):
                problems.append(f"{name}: RealSense is on USB {hit['usb']} -- needs a USB 3 port/cable")
            if verbose:
                print(f"  {name:10s} -> {resolved[name]:13s} matched rs_serial={serial}")
                print(f"  {'':10s}    {hit['product']} [usb {hit['usb']}]")
            continue
        hits = [
            n for n in nodes
            if all(n.get(k) == v for k, v in match.items())
        ]
        key, val = next(iter(match.items()))
        if len(hits) == 1:
            hit = hits[0]
            resolved[name] = hit["node"]
            if hit["model"] != spec["model"]:
                problems.append(
                    f"{name}: expected model {spec['model']} but found "
                    f"{hit['model']} at {key}={val} -- a DIFFERENT camera is "
                    f"in that slot"
                )
            if verbose:
                print(f"  {name:10s} -> {hit['node']:13s} matched {key}={val}")
                print(f"  {'':10s}    {hit['product']} [{hit['model']}]")
        elif not hits:
            problems.append(f"{name}: nothing matches {key}={val} -- not plugged in, or moved ports")
        else:
            problems.append(
                f"{name}: {len(hits)} cameras match {key}={val} "
                f"({', '.join(h['node'] for h in hits)}) -- ambiguous"
            )
    return resolved, problems


def cmd_list() -> int:
    nodes = capture_nodes()
    rs_devs = realsense_devices()
    if not nodes and not rs_devs:
        print("No capture-capable cameras attached.")
        return 1
    cams = load_map()
    owner = {}
    for name, spec in cams.items():
        if is_realsense(spec):
            owner["realsense:" + spec["match"]["rs_serial"]] = name
            continue
        for n in nodes:
            if all(n.get(k) == v for k, v in spec["match"].items()):
                owner[n["node"]] = name
    print(f"{len(nodes) + len(rs_devs)} camera(s) attached:\n")
    for n in nodes:
        who = owner.get(n["node"], "-- UNASSIGNED --")
        print(f"  {n['node']:13s} {who}")
        print(f"      product : {n['product']} [{n['model']}]")
        print(f"      serial  : {n['serial'] or '(none -- can only be pinned by usb port)'}")
        print(f"      usb path: {n['path']}")
    for d in rs_devs:
        who = owner.get("realsense:" + d["rs_serial"], "-- UNASSIGNED --")
        print(f"  {'realsense':13s} {who}")
        print(f"      product : {d['product']} [usb {d['usb']}]")
        print(f"      rs_serial: {d['rs_serial']}  (pin with \"match\": {{\"rs_serial\": ...}})")
    return 0


def cmd_resolve() -> int:
    print("resolving logical cameras from lab/config/cameras.json:\n")
    resolved, problems = resolve(verbose=True)
    if problems:
        print("\nPROBLEMS:")
        for p in problems:
            print(f"  ! {p}")
        print("\nIf you moved a camera to a different port, re-pin it:")
        print("    python lab/rig/ws_cams.py assign")
        return 1
    print(f"\nall {len(resolved)} cameras resolved")
    return 0


def _grab(node: str, w: int, h: int, fourcc: str, warmup_s: float = 2.0):
    """Grab one settled frame.

    Warm up by TIME, not frame count: the ELPs run at 120 fps, so a fixed
    number of frames elapses in a fraction of a second and returns a black
    image with auto-exposure still converging.
    """
    import time

    import cv2
    cap = cv2.VideoCapture(node, cv2.CAP_V4L2)
    if not cap.isOpened():
        return None
    cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*fourcc))
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, w)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, h)
    frame = None
    t0 = time.time()
    while time.time() - t0 < warmup_s:
        ok, f = cap.read()
        if ok:
            frame = f
        else:
            time.sleep(0.01)
    cap.release()
    return frame


def _grab_realsense(spec: dict, warmup_s: float = 2.0):
    """One settled BGR frame from a RealSense, through lerobot's own camera class."""
    import time

    import cv2
    from lerobot.cameras.realsense import RealSenseCamera, RealSenseCameraConfig

    cam = RealSenseCamera(RealSenseCameraConfig(**_realsense_cfg(spec)))
    try:
        cam.connect()
        t0, frame = time.time(), None
        while time.time() - t0 < warmup_s:
            frame = cam.async_read(timeout_ms=1000)
        return None if frame is None else cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
    except Exception as e:
        print(f"  RealSense grab failed: {e}")
        return None
    finally:
        if cam.is_connected:
            cam.disconnect()


# Optional RealSenseCameraConfig fields that cams.json may set per camera. Without
# this passthrough a "use_depth": true in cams.json never reaches lerobot, and the
# depth stream is silently absent from the dataset.
_REALSENSE_OPTS = ("use_rgb", "use_depth", "warmup_s", "color_mode", "rotation")


def _realsense_cfg(spec: dict) -> dict:
    cfg = {
        "serial_number_or_name": spec["match"]["rs_serial"],
        "fps": spec["fps"],
        "width": spec["width"],
        "height": spec["height"],
    }
    cfg.update({k: spec[k] for k in _REALSENSE_OPTS if k in spec})
    return cfg


def cmd_snap() -> int:
    import cv2
    resolved, problems = resolve()
    for p in problems:
        print(f"  ! {p}")
    cams = load_map()
    REF_DIR.mkdir(exist_ok=True)
    for name, node in resolved.items():
        s = cams[name]
        if is_realsense(s):
            frame = _grab_realsense(s)
        else:
            frame = _grab(node, s["width"], s["height"], s["fourcc"])
        if frame is None:
            print(f"  {name:10s} {node}  FAILED to grab")
            continue
        out = REF_DIR / f"{name}.png"
        cv2.imwrite(str(out), frame)
        print(f"  {name:10s} {node}  -> {out.relative_to(REPO)}")
    print(f"\nOpen {REF_DIR.relative_to(REPO)}/ and check each view matches its name.")
    return 1 if problems else 0


def cmd_assign() -> int:
    """Re-pin names to whatever is currently attached, by showing you each view."""
    import cv2
    nodes = capture_nodes()
    if not nodes:
        print("No cameras attached.")
        return 1
    data = json.loads(MAP_FILE.read_text())
    # RealSense entries are pinned by rs_serial in cams.json, never by port
    cams = {k: v for k, v in data["cameras"].items() if not is_realsense(v)}
    REF_DIR.mkdir(exist_ok=True)

    print(f"{len(nodes)} camera(s) attached. Grabbing a frame from each...\n")
    shots = {}
    for n in nodes:
        frame = _grab(n["node"], 640, 480, "MJPG")
        if frame is None:
            print(f"  {n['node']}  could not grab -- skipping")
            continue
        out = REF_DIR / f"ASSIGN_{n['node'].replace('/dev/', '')}.png"
        cv2.imwrite(str(out), frame)
        shots[n["node"]] = n
        print(f"  {n['node']:13s} {n['product']:22s} -> {out.relative_to(REPO)}")

    print(f"\nLook at the images in {REF_DIR.relative_to(REPO)}/, then name each one.")
    print(f"Valid names: {', '.join(cams)}   (blank to leave a camera unassigned)\n")
    for node, n in shots.items():
        while True:
            name = input(f"  {node} is which camera? ").strip()
            if not name:
                break
            if name not in cams:
                print(f"    '{name}' is not one of: {', '.join(cams)}")
                continue
            # serial is the stronger key -- prefer it whenever the unit has one
            if n["serial"]:
                cams[name]["match"] = {"serial": n["serial"]}
                cams[name]["label"] = f"{n['product']} - has a serial, port-independent"
            else:
                cams[name]["match"] = {"path": n["path"]}
                cams[name]["label"] = f"{n['product']} (no serial - pinned to usb port)"
            cams[name]["model"] = n["model"]
            print(f"    {name} pinned by {'serial' if n['serial'] else 'usb port'}")
            break

    MAP_FILE.write_text(json.dumps(data, indent=2) + "\n")
    print(f"\nwrote {MAP_FILE.relative_to(REPO)}")
    return cmd_resolve()


def cmd_json() -> int:
    """Emit the --robot.cameras JSON.

    SKIP_CAMS (comma separated) drops cameras from the output. Originally needed
    because three UVC streams would not run concurrently behind the UGREEN hub
    (see ee/UDEV.md); left+top+wrist+right all ran at 30 fps together 2026-09-30.
    ONLY_CAMS (comma separated) keeps just those cameras, e.g. the two a FLUX
    policy uses at rollout: ONLY_CAMS=left,wrist.
    """
    import os

    def _names(var):
        return {s.strip() for s in os.environ.get(var, "").split(",") if s.strip()}

    skip, only = _names("SKIP_CAMS"), _names("ONLY_CAMS")
    cams = load_map()
    unknown = (skip | only) - set(cams)
    if unknown:
        print(f"  ! unknown camera name(s) {sorted(unknown)}; cams.json has {list(cams)}", file=sys.stderr)
        return 1
    drop = skip | (set(cams) - only if only else set())
    resolved, problems = resolve()
    if drop:
        resolved = {k: v for k, v in resolved.items() if k not in drop}
        problems = [p for p in problems if not any(p.startswith(s + ":") for s in drop)]
    if problems:
        for p in problems:
            print(f"  ! {p}", file=sys.stderr)
        return 1
    out = {}
    for name, node in resolved.items():
        s = cams[name]
        if is_realsense(s):
            out[name] = {"type": "intelrealsense", **_realsense_cfg(s)}
        else:
            out[name] = {
                "type": "opencv",
                "index_or_path": node,
                "fps": s["fps"],
                "width": s["width"],
                "height": s["height"],
                "fourcc": s["fourcc"],
            }
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "resolve"
    fn = {
        "list": cmd_list, "resolve": cmd_resolve, "snap": cmd_snap,
        "assign": cmd_assign, "json": cmd_json,
    }.get(cmd)
    if fn is None:
        print(__doc__)
        sys.exit(2)
    sys.exit(fn())
