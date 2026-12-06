"""lab/rollout/rollout_logged.py with the `isaac_remote` stand-in policy registered. Run lab/rollout/isaac.sh, not this.

The session (interactive commands, /t /go /note, session log, recording) is exactly the pi0.5/FLUX one; only the
policy differs. Importing the package before the arguments are parsed makes `type: isaac_remote` known.
"""

import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]       # isaac_remote; lab/rollout (rollout_logged, which adds vial_prompts)

import isaac_remote.configuration_isaac_remote  # noqa: E402,F401  registers the policy type

sys.argv[0] = str(HERE.parent / "rollout_logged.py")
runpy.run_path(sys.argv[0], run_name="__main__")
