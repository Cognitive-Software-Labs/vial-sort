#!/usr/bin/env bash
# Offline checks of 4 Dec: the 2-camera 21000 again (must equal offline_ft_021000.json), then the 5-camera 26000 and 13000.
set -u
cd ~/lerobot
PY=~/isaac/lerobot/.venv/bin/python
run() {  # ckpt out
  echo "=== $(date +%H:%M:%S) $1"
  HF_HUB_OFFLINE=1 $PY tools/isaac/offline_check.py --ckpt "$1" --root data/vial-sort-ws220_canon_trim --out "$2" > "${2%.json}.log" 2>&1
  echo "exit $? -> $2"; tail -4 "${2%.json}.log"
}
run outputs/isaac_expert_ws212_b12_21000/checkpoints/021000/pretrained_model outputs/isaac/offline_ft_021000_recheck_20261204.json
run outputs/isaac_expert_ws212_5cam_b12_26000/checkpoints/026000/pretrained_model outputs/isaac/offline_5cam_026000.json
run outputs/isaac_expert_ws212_5cam_b12_26000/checkpoints/013000/pretrained_model outputs/isaac/offline_5cam_013000.json
echo "=== done $(date +%H:%M:%S)"
