#!/usr/bin/env bash
# After run 50: build the training sets from the recordings (CPU only, no arm, no GPU).
#     bash lab/recording/build_ws220.sh
# What it does, step by step: the docstring of lab/recording/build_ws220.py
LAB="$(cd "$(dirname "$0")/.." && pwd)"     # lab/: the code
cd "${LAB_DATA:-$HOME/lerobot}" && exec "$LAB"/.venv/bin/python "$LAB"/recording/build_ws220.py "$@"
