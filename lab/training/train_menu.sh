#!/usr/bin/env bash
# Training menu: model (pi05 / FLUX / depth placeholder) -> dataset folder -> recipe -> confirm.
#     bash lab/training/train_menu.sh
# Details: train_menu.py
cd "$(dirname "$0")/.." && exec .venv/bin/python training/train_menu.py "$@"
