#!/usr/bin/env bash
# Print every arm and camera currently attached, with the stable identity that
# lab/rig/ws_devices.sh matches on. Run after moving any cable.
echo "=== ARMS (matched by adapter serial) ==="
if [ -d /dev/serial/by-id ]; then
  for d in /dev/serial/by-id/*; do
    printf "  %-14s serial %s\n" "$(readlink -f "$d")" "$(basename "$d" | sed 's/.*Serial_//;s/-if00//')"
  done
else
  echo "  NONE — arms not connected (no /dev/serial/by-id)"
fi
echo
echo "=== CAMERAS (capture nodes only) ==="
for d in /dev/video*; do
  [ -e "$d" ] || continue
  [ "$(cat /sys/class/video4linux/"$(basename "$d")"/index 2>/dev/null)" = "0" ] || continue
  p=$(udevadm info -q property -n "$d" 2>/dev/null)
  card=$(v4l2-ctl -d "$d" --info 2>/dev/null | sed -n 's/.*Card type *: //p')
  ser=$(echo "$p" | sed -n 's/^ID_SERIAL_SHORT=//p'); ser=${ser:-"(none)"}
  printf "  %-13s %-32s vid:pid %s:%s  serial %s\n    path %s\n" \
    "$d" "$card" \
    "$(echo "$p" | sed -n 's/^ID_VENDOR_ID=//p')" \
    "$(echo "$p" | sed -n 's/^ID_MODEL_ID=//p')" "$ser" \
    "$(echo "$p" | sed -n 's/^ID_PATH=//p')"
done
echo
echo "=== how lab/rig/ws_devices.sh resolves right now ==="
source "$(dirname "$0")/ws_devices.sh"
ws_check_devices || true
