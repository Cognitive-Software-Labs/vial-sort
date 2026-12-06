#!/usr/bin/env bash
# Pick a trained model and checkpoint from numbered lists, then run it on the arm.
#   bash lab/rollout/rollout.sh              # menus; new models show up automatically
#   bash lab/rollout/rollout.sh -d 45        # extra flags go to the model's own rollout script
#   DRY_RUN=1 bash lab/rollout/rollout.sh    # print the final command instead of running it
# See rollout_menu.py.
cd "$(dirname "$0")/.."
exec .venv/bin/python rollout/rollout_menu.py "$@"
