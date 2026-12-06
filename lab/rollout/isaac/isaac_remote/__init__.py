"""`isaac_remote`: the stand-in policy that lets our lerobot rollout drive an Isaac 0.5 checkpoint.

Isaac only runs in its own venv (~/isaac/lerobot/.venv: Perceptron's LeRobot fork, torch 2.10, transformers 5.5).
The arm session runs in ours; this policy starts lab/rollout/isaac/isaac_server.py in the Isaac venv and asks it for a
chunk of actions whenever the previous one is used up. Launched by lab/rollout/isaac.sh (via rollout_isaac.py,
which imports this package so `--policy.type isaac_remote` exists before the arguments are parsed).
"""
