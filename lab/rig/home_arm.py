"""Put the SO-101 follower at the TRAINING home pose before a rollout.

    lab/.venv/bin/python lab/rig/home_arm.py --port /dev/ttyACM1 --calibration-dir lab/config/calibration/robots/so_follower
    lab/.venv/bin/python lab/rig/home_arm.py ... --check     # only report, never move

WHY. lerobot-rollout records whatever pose the arm is in at connect as its
"initial position", and /reset and shutdown drive back THERE. After a crash
(torque off, arm left wherever it stopped) the next session's "home" was 18 deg
off in wrist roll (2026-10-19) and the policy started from a pose it never saw
in training. Every vial-sort-ws100 episode starts from the pose below (median of
the 100 first frames, +-1 deg), so this drives the arm there first: the session
then records the right pose and every /reset returns to it.

JUMP GUARD. Enabling torque makes a Feetech servo drive to its Goal_Position
register, which is still the last commanded pose if the arm was moved by hand
with torque off. This writes Goal_Position = Present_Position before anything
enables torque, so neither this script nor the rollout that follows can jump.
"""
import argparse
import sys
import time
from pathlib import Path

from lerobot.robots.so_follower import SOFollower, SOFollowerRobotConfig

# median first frame of the 100 vial-sort-ws100 training episodes (degrees; gripper 0-100)
TRAINING_HOME = {"shoulder_pan": -2.9, "shoulder_lift": -106.2, "elbow_flex": 96.4,
                 "wrist_flex": -102.8, "wrist_roll": -165.8, "gripper": 0.3}

p = argparse.ArgumentParser()
p.add_argument("--port", required=True)
p.add_argument("--id", default="so_follower")
p.add_argument("--calibration-dir", required=True)
p.add_argument("--tol", type=float, default=3.0, help="deg: closer than this on every joint counts as home")
p.add_argument("--ask-above", type=float, default=45.0,
               help="deg: further than this, ask before moving (a straight joint move could sweep the table)")
p.add_argument("--check", action="store_true", help="report only, never move")
p.add_argument("--yes", action="store_true", help="never ask")
a = p.parse_args()

robot = SOFollower(SOFollowerRobotConfig(port=a.port, id=a.id, calibration_dir=Path(a.calibration_dir)))
bus = robot.bus
bus.connect()
if not bus.is_calibrated:
    bus.disconnect(disable_torque=False)
    sys.exit("follower calibration does not match the motors -- run lerobot-calibrate first")

pos = bus.sync_read("Present_Position")
bus.sync_write("Goal_Position", pos)  # jump guard, see above: no motion, torque untouched

diff = {m: pos[m] - TRAINING_HOME[m] for m in TRAINING_HOME}
worst = max(abs(v) for v in diff.values())
print("joint          now     home    off")
for m in TRAINING_HOME:
    flag = "  <--" if abs(diff[m]) > a.tol else ""
    print(f"  {m:13s}{pos[m]:7.1f}  {TRAINING_HOME[m]:7.1f}  {diff[m]:+6.1f}{flag}")

if worst <= a.tol:
    print(f"arm is at the training home pose (every joint within {a.tol:.0f} deg)")
    bus.disconnect(disable_torque=False)
    sys.exit(0)
if a.check:
    print(f"arm is {worst:.0f} deg off the training home pose -- not moving (--check)")
    bus.disconnect(disable_torque=False)
    sys.exit(2)
if worst > a.ask_above and not a.yes:
    if input(f"arm is {worst:.0f} deg off home -- clear the table path and move it home now? [y/N] ").strip().lower() != "y":
        bus.disconnect(disable_torque=False)
        sys.exit(3)

# position mode, PID and gripper limits as the rollout uses them; re-enables torque (goal = present: no jump)
robot.configure()
duration = min(8.0, max(2.0, worst / 30.0))  # ~30 deg/s
steps = int(duration * 50)
print(f"moving home over {duration:.1f} s ...")
for i in range(1, steps + 1):
    t = i / steps
    t = t * t * (3 - 2 * t)  # ease in and out
    bus.sync_write("Goal_Position", {m: pos[m] + (TRAINING_HOME[m] - pos[m]) * t for m in TRAINING_HOME})
    time.sleep(1 / 50)
time.sleep(0.7)
now = bus.sync_read("Present_Position")
left = max(abs(now[m] - TRAINING_HOME[m]) for m in TRAINING_HOME)
print(f"done -- within {left:.1f} deg of the training home pose (torque stays on, the rollout takes over)")
bus.disconnect(disable_torque=False)
