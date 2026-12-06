# ============================================================================
#  Workstation device map — source this, don't run it.
#      source lab/rig/ws_devices.sh
#
#  Prefers the stable /dev/lerobot_* names from
#  /etc/udev/rules.d/99-lerobot.rules. Until those are installed it resolves
#  the same physical devices at runtime by USB identity, so nothing here ever
#  depends on the /dev/videoN or /dev/ttyACMn numbering, which shuffles.
# ============================================================================

REPO="${REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"

# The scripts invoke .venv/bin/lerobot-* directly rather than activating the
# venv, so .venv/bin is not on PATH. rerun's rr.spawn() shells out to the
# `rerun` viewer binary by name, and it lives there -- without this, any run
# with --display_data=true dies with "Failed to find Rerun Viewer executable".
export PATH="$REPO/.venv/bin:$PATH"

CALIB_FOLLOWER="$REPO/config/calibration/robots/so_follower"
CALIB_LEADER="$REPO/config/calibration/teleoperators/so_leader"

# --- serial ports: matched on the CH343 adapter's unique serial -------------
_resolve_tty() {  # $1 = adapter serial
  [ -e "/dev/$2" ] && { echo "/dev/$2"; return 0; }
  for d in /dev/serial/by-id/*"$1"*; do
    [ -e "$d" ] && { readlink -f "$d"; return 0; }
  done
  return 1
}

# --- cameras ---------------------------------------------------------------
# Delegated to lab/rig/ws_cams.py, which resolves each logical name from
# lab/config/cameras.json by physical identity (serial where the camera has one, usb port
# where it does not) and never by /dev/videoN, which renumbers on replug.
#   inspect : python lab/rig/ws_cams.py list
#   verify  : python lab/rig/ws_cams.py resolve
#   re-pin  : python lab/rig/ws_cams.py assign      (after moving a camera's cable)
#   drop one : SKIP_CAMS=top bash lab/rig/teleop_ws.sh
#   keep some: ONLY_CAMS=left,wrist bash lab/rig/teleop_ws.sh
CAMS="$(SKIP_CAMS="${SKIP_CAMS:-}" ONLY_CAMS="${ONLY_CAMS:-}" "$REPO/.venv/bin/python" "$REPO/rig/ws_cams.py" json 2>/dev/null || true)"

# Confirmed 2026-09-22 by behaviour: with these reversed, teleop ran clean but
# the follower never moved. 5B14030219 is the arm you pick up = the LEADER.
FOLLOWER="${FOLLOWER:-$(_resolve_tty 5B14112190 lerobot_follower)}"
LEADER="${LEADER:-$(_resolve_tty   5B14030219 lerobot_leader)}"

ws_check_devices() {
  local bad=0
  for v in FOLLOWER LEADER; do
    if [ -z "${!v}" ] || [ ! -e "${!v}" ]; then echo "  MISSING: $v (arm not connected)"; bad=1
    else printf "  %-10s %s\n" "$v" "${!v}"; fi
  done
  if [ -z "$CAMS" ]; then
    echo "  CAMERAS   UNRESOLVED -- run: python lab/rig/ws_cams.py resolve"; bad=1
  else
    "$REPO/.venv/bin/python" - "$CAMS" <<'PYEOF'
import json, sys
for n, c in json.loads(sys.argv[1]).items():
    where = c.get("index_or_path") or f"realsense:{c.get('serial_number_or_name')}"
    kind = c.get('fourcc') or ('DEPTH' if c.get('use_depth') and c.get('use_rgb') is False else 'RGB')
    print(f"  {n:10s} {where}  {c['width']}x{c['height']}@{c['fps']} {kind}")
PYEOF
  fi
  for f in "$CALIB_FOLLOWER/so_follower.json" "$CALIB_LEADER/so_leader.json"; do
    [ -f "$f" ] || { echo "  MISSING CALIBRATION: $f"; bad=1; }
  done
  return $bad
}
