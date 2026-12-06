# Teleoperate the SO-101 with a Meta Quest

Drive the follower arm — and record datasets with it — using a Quest controller, through the
headset's own browser. **No app to install on the headset, no CloudXR, no Unity.** Works on
Quest 2 / 3 / 3S / Pro.

```
Quest browser (WebXR)  ──ws──>  bridge  ──>  Quest teleoperator
   grip pose, trigger, squeeze                      │
                                                    ▼
                      Clutch ──> processor ──> EE bounds ──> placo IK ──> SO-101
```

## Where this comes from

Upstream LeRobot ships an official Quest-controller → SO-101 teleop:
`examples/isaac_teleop_to_so101/` (NVIDIA Isaac Teleop). Everything below the device layer
here — `quest/clutch.py`, `quest/quest_processor.py`, and the loop in `common.py` — is that
code, vendored (Apache-2.0) so upstream fixes can be re-synced:

```bash
git show upstream/main:examples/isaac_teleop_to_so101/isaac_teleop/clutch.py
```

What we replaced is only the **transport**. Upstream reaches the headset over NVIDIA CloudXR,
which needs an extra pip stack, an EULA, a runtime auto-launch, open firewall ports and a
client in the headset. This version serves a WebXR page the Quest browser opens directly.

Three defaults differ from upstream, each measured on _this_ arm — see
[Tuning](#tuning-and-why-these-defaults) for the numbers:

|                      | upstream          | here                                                          |
| -------------------- | ----------------- | ------------------------------------------------------------- |
| `orientation_weight` | 0.01              | **0.001** (0.01 settles ~90 mm off on this arm)               |
| EE `z` floor         | 0.0 m             | **−0.05 m** (this URDF's base origin is not the table plane)  |
| reset pose           | generic mid-range | **this arm's episode start pose** (`vla_server.py` HOME_POSE) |

## First run

**Before the first run:** fetch the arm's 3D model, which the IK needs: `bash lab/arm_lab/fetch_so101.sh`.

**0. Recommended: [practise in the sim](#practise-in-isaac-sim-first-nothing-to-break)** — same controls, nothing to damage.

**1. Check the headset link with no robot attached.** Nothing moves; this only proves the
headset reaches the workstation and the axes/buttons read correctly.

```bash
PYTHONPATH=lab lab/.venv/bin/python -m quest.teleoperate --dry_run=true
```

It prints a URL. Open that in the Quest browser, press **Enter** on the page, pick up the
controller, and watch the terminal: moving your hand **forward** must raise `x`, **right**
must lower `y`, **up** must raise `z`. Squeeze and the trigger must read 0→1.

**2. Drive the arm.** Keep the workspace clear and a hand near the power switch.

```bash
bash lab/quest/run_teleop.sh
```

The arm first slews to the reset pose over 5 s, then waits. **Hold the grip** to drive.

**3. Record a dataset.**

```bash
bash lab/quest/run_record.sh "Move the vial from position 3 of the right rack to the bin."
```

Recorded actions are **joint positions in degrees** — the same schema `lab/recording/record_ws.sh`
produces with the leader arm, so these episodes can be appended to an existing dataset
instead of forking a second action space.

## Practise in Isaac Sim first (nothing to break)

The same clutch → IK pipeline drives the simulated SO-101, so you can learn the grip/trigger
idiom and check the axis directions with no hardware at risk.

Terminal 1 — Isaac's own env (takes a few minutes to build the scene):

```bash
source ~/isaac-venv/bin/activate
python ~/lerobot/isaac/sim_server.py --headless --with-bin
```

Terminal 2 — the normal lerobot env:

```bash
PYTHONPATH=lab lab/.venv/bin/python -m quest.selftest_sim      # verify the chain first, no headset needed
PYTHONPATH=lab lab/.venv/bin/python -m quest.teleoperate_sim   # then drive it from the Quest
```

Watch the arm while you drive it at `http://127.0.0.1:6060/` — three live camera feeds.
`--episode N` stages a sheet episode (vials teleported into slots, arm homed) before you start.

The adapter is `lab/quest/sim.py`: it makes `lab/history/isaac_sim/sim_server.py` look like the lerobot
follower, because the sim already speaks the same `{joint}.pos` dict the Quest device emits.
Nothing in `lab/history/isaac_sim/` was modified.

> **Isaac won't start?** If `sim_server.py` dies with a `librtx.scenedb.plugin.so` backtrace,
> check `nvidia-smi` before debugging the scene: NVIDIA driver **595.x is broken on Blackwell**
> for Isaac Sim 5.1. This workstation is pinned to `nvidia-driver-580-open` for that reason —
> if an upgrade removes the hold, Isaac dies again.

## Controls

| Input                    | Does                                                                    |
| ------------------------ | ----------------------------------------------------------------------- |
| **Grip** (middle finger) | The **clutch**, a deadman. The arm moves only while you hold it.        |
| **Trigger** (index)      | The **gripper**, proportional — half-pressed is half-closed.            |
| **Hand position**        | The EE, 1:1 in metres. Hand forward = arm forward (away from its base). |
| **Hand rotation**        | The wrist, softly (5-DOF arm — it follows only partially, by design).   |

Releasing the grip **freezes** the arm. Each re-grip re-latches the origin from the arm's
_measured_ pose, so you can let go, move your hand somewhere comfortable, and re-grip without
the arm jumping. This is the one control idiom to internalise: **grip, move a little, release,
reposition, grip again.**

## Getting the page into the headset

WebXR refuses to run on a plain `http://<LAN-ip>` origin — it needs a secure context. Two ways:

### Wi-Fi + HTTPS (default, no cable)

The bridge generates a self-signed certificate on first run (`lab/quest/certs/`, SANs for
every local address). In the headset, open the printed `https://…` URL and tap
**Advanced → Proceed**. The page and the WebSocket share one origin, so you accept once.

Delete `lab/quest/certs/` to regenerate — e.g. after the workstation changes subnet.

### USB + `adb reverse` (no certificate)

```bash
USB=1 bash lab/quest/run_teleop.sh     # runs quest_adb.sh, then serves on loopback
```

A port on the headset is forwarded back here, so the headset opens `http://localhost:8443`,
which _is_ a secure context. Needs Developer Mode on for the headset (Meta Horizon phone app
→ your headset → Developer Mode) and the "Allow USB debugging" prompt accepted **in** the
headset the first time. This path also keeps the bridge on loopback, so nothing else on the
network can reach the arm.

## Safety

- **The clutch is a deadman.** The follower is commanded _only_ while the grip is held.
  Otherwise the loop re-sends one _latched_ pose — not the live measurement, which would
  ratchet the arm down under gravity (a P-only servo settles below its goal, so re-commanding
  the measurement lowers the goal by that error every frame).
- **Stale-link guard.** No frame for `stale_after_s` (0.3 s — dropped Wi-Fi, headset taken
  off, page closed) reads as disengaged, and the arm freezes.
- **Rate + workspace limits.** `EEBoundsAndSafety` clamps each frame to 0.1 m and clips the
  target to a box with a floor at `ee_z_floor`. It _clamps and warns_ rather than raising —
  a crash mid-loop would leave the arm uncontrolled.
- **No teleport on engage.** The clutch latches home from forward kinematics on the measured
  joints, so engaging never commands a jump back to a stale target.
- **Wi-Fi mode binds `0.0.0.0`.** Anyone on the network who opens the page can move the arm
  while holding the grip. On an untrusted network use the USB path (`USB=1`), which stays on
  loopback. (`lab/arm_lab` binds loopback only for the same reason.)
- Ctrl-C in the terminal stops the loop and disconnects the follower, which drops torque.

## Tuning (and why these defaults)

All knobs are CLI flags; `--teleop.*` are headset/bridge settings, the rest are loop settings.

| Flag                             | Default         | Notes                                         |
| -------------------------------- | --------------- | --------------------------------------------- |
| `--teleop.hand_side`             | `right`         | `left` to drive with the left controller.     |
| `--teleop.clutch_threshold`      | `0.5`           | Lower it if your grip reads softly.           |
| `--teleop.stale_after_s`         | `0.3`           | The dropped-link deadman.                     |
| `--teleop.port` / `--teleop.tls` | `8443` / `true` | `tls=false` only for the USB path.            |
| `--ee_z_floor`                   | `-0.05`         | Lowest EE `z` the clutch may command.         |
| `--reset_to_origin`              | `true`          | `false` keeps the arm where it is at startup. |
| `--reset_duration`               | `5.0`           | Seconds for the startup slew.                 |

### Smoothness: the one-euro filter and the joint rate limit

The IK amplifies hand tracking noise: measured on this arm, **~1 mm of hand noise becomes
~3° of joint motion** near the working pose. Raw controller poses therefore produce visible
snapping — a few mm of normal hand tremor reaches 10°/frame (300°/s). Two defences, both
borrowed from code already on this rig:

| 3 mm hand noise                        | max Δ/frame | p99       | frames >3° | EE error |
| -------------------------------------- | ----------- | --------- | ---------- | -------- |
| raw (no filter, no limit)              | 11.95°      | 7.27°     | 55/119     | 7.1 mm   |
| rate limit only                        | 3.00°       | 3.00°     | 1/119      | 6.9 mm   |
| **one-euro 1.0/0.3 + limit** (default) | 3.00°       | **1.38°** | **0/119**  | 13.0 mm  |
| one-euro 0.6/0.3 + limit               | 2.37°       | 1.52°     | 0/119      | 19.1 mm  |

The rate limit alone caps the peak but saturates (p99 also 3.00°), which feels like dragging.
The filter is what makes motion genuinely smooth — p99 drops 5× — for ~6 mm of added lag,
which the operator closes by eye. Smoothing harder costs more lag than it is worth.

- `--teleop.filter_min_cutoff` (default 1.0 Hz) — lower smooths more and lags more; `0` disables.
- `--teleop.filter_beta` (default 0.3) — higher reduces lag on fast moves, lets more noise through.
- `--max_joint_step_deg` (default 3.0) — the per-tick clamp, i.e. 90°/s at 30 Hz, the same speed
  `lab/arm_lab` drives the real follower at. It is a safety net; in normal use it should
  never engage.

A one-euro filter is the same choice `lab/history/thor/vla_server.py` already makes on this rig
(`euro_min_cutoff` / `euro_beta`): it smooths hard when the hand is nearly still and backs off
when it moves, which a plain low-pass cannot do.

**`IK_ORIENTATION_WEIGHT = 0.001`** (in `common.py`), not upstream's `0.01`. A 30 Hz
closed-loop simulation of this exact pipeline against reachable goals:

| weight                | settled position error                                                                                                                                 |
| --------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `0.01` (upstream)     | ~90 mm — the gripper lands nowhere near your hand                                                                                                      |
| `0.001` (here)        | ~10 mm                                                                                                                                                 |
| `0.0` (position-only) | 0 mm straight ahead, but ~140 mm off on a sideways goal: with no orientation term the solver has a null space and wanders into a bad arm configuration |

`lab/arm_lab/server.py` independently found the same thing on this arm ("0.01 left ~2 cm of
position error on larger moves"). The residual ~10 mm is the 5-DOF arm trading orientation
against position; you close that loop by eye, and re-gripping re-centres.

**The `z` floor is −0.05 m, not 0.0.** Upstream assumes the URDF base origin sits at the table
plane. It does not here: forward kinematics of an ordinary mid-range pose already returns
`z = −0.015`, so a 0.0 floor would clip the very first engaged frame upward. Re-measure with
`--dry_run` plus `lab/arm_lab` if the arm is re-mounted, and set the floor just below the
lowest `z` the task needs.

**Reachable workspace.** The arm cannot fold tightly enough to reach points close to its own
base: targets inside roughly `x < 0.2 m` are unreachable regardless of IK settings, and the
solver will sit at a joint limit tens of mm away. Work out in front of the base.

## Checking it without hardware

```bash
PYTHONPATH=lab lab/.venv/bin/python -m quest.selftest
```

21 checks: a synthetic headset drives the real bridge over a real WebSocket, then the real
clutch → processor → bounds → IK pipeline against a simulated follower. It asserts the axis
mapping, that engaging never teleports, that a stale link disengages, that a malformed frame
is ignored rather than fatal, that the trigger maps to the jaw absolutely, and that a
reachable table-height goal is tracked. Run it after changing anything here — and when a real
session misbehaves, to separate "headset/bridge/IK" from "arm or calibration".

## Troubleshooting

| Symptom                            | Cause                                                                                                                                                    |
| ---------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Page says "WebXR not available"    | You opened an `http://<LAN-ip>` address. Use the `https://` URL, or the USB path.                                                                        |
| Page loads, terminal still waiting | You have not pressed **Enter** on the page, or the controller is asleep — pick it up.                                                                    |
| Certificate warning loops          | Tap **Advanced → Proceed**. If the address is not in the cert (workstation changed subnet), delete `lab/quest/certs/` and restart.                      |
| Arm does not move                  | The clutch is a deadman — hold the grip. If the grip reads below 0.5 in `--dry_run`, lower `--teleop.clutch_threshold`.                                  |
| Motion is mirrored or sideways     | The session's forward direction is wherever you faced when you pressed Enter. Stand behind the arm, facing the way it faces, and press Enter from there. |
| Jaw opens when it should close     | Gripper polarity (`100 = open`) is a calibration convention — flip it in `quest/quest_processor.py`.                                                     |
| `address already in use`           | An earlier bridge is still running, or pick another `--teleop.port`.                                                                                     |
| Gripper tracks but the arm lags    | Check the loop is holding 30 Hz; a busy workstation (training running) will show up as jitter here.                                                      |

## Files

|                                               |                                                                              |
| --------------------------------------------- | ---------------------------------------------------------------------------- |
| `teleoperate.py`                              | Drive the arm. `--dry_run=true` prints the controller stream only.           |
| `record.py`                                   | Record a LeRobot dataset (joint-space actions).                              |
| `selftest.py`                                 | Hardware-free end-to-end check (simulates the robot too).                    |
| `selftest_sim.py`                             | Same checks against the REAL Isaac sim, with a synthetic headset.            |
| `teleoperate_sim.py`                          | Drive the simulated arm from the Quest.                                      |
| `sim.py`                                      | Adapter making `lab/history/isaac_sim/sim_server.py` look like the lerobot follower.         |
| `common.py`                                   | Device bundle + control loop + reset pose (ported from upstream).            |
| `quest/teleop_quest.py`                       | The `Teleoperator`: reads the newest frame, rebases it into the robot frame. |
| `quest/bridge.py`                             | aiohttp server: the page, the WebSocket, the self-signed cert.               |
| `quest/static/`                               | The WebXR page the headset runs.                                             |
| `quest/clutch.py`, `quest/quest_processor.py` | Vendored from upstream — re-sync, don't edit.                                |
| `run_teleop.sh`, `run_record.sh`              | Wrappers that resolve ports/calibration from `lab/rig/ws_devices.sh`.             |
| `quest_adb.sh`                                | Sets up `adb reverse` for the USB path.                                      |

## Next step, if the headset proves useful

`lab/arm_lab` already renders the arm's URDF in the browser with three.js and drives the
real follower over its own WebSocket. Adding an "Enter VR" button there would put the 3D twin
_in_ the headset — useful on a Quest 2, which has no passthrough, where you currently drive
by looking at the real arm through… nothing. The vendored three.js + `urdf-loader` and the
`op:"ik"` / `op:"target"` protocol are already in place.
