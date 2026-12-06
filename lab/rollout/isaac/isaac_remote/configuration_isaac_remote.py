"""Config of the `isaac_remote` stand-in (see this package's __init__). lab/rollout/isaac.sh writes it per session."""

from dataclasses import dataclass

from lerobot.configs.policies import PreTrainedConfig


@PreTrainedConfig.register_subclass("isaac_remote")
@dataclass
class IsaacRemoteConfig(PreTrainedConfig):
    # the Isaac checkpoint (its pretrained_model folder) and the venv that can load it
    isaac_checkpoint: str = ""
    isaac_python: str = "~/isaac/lerobot/.venv/bin/python"
    # our camera names -> Isaac's two image slots (as in the fine-tune's rename_map)
    wrist_camera: str = "wrist"      # -> `top`
    fixed_camera: str = "top_down"   # -> `side`
    # every image slot of the checkpoint, in its camera_order: [[Isaac slot, our camera], ...]. Written by proxy.py;
    # without it the two fields above are the whole list (the 2-camera checkpoints)
    camera_map: list[list[str]] | None = None
    # Isaac predicts 60 actions (2 s at 30 fps); this many are executed before the next prediction
    chunk_size: int = 60
    n_action_steps: int = 30
    fps: int = 30
    action_feature_names: list[str] | None = None
    load_timeout_s: float = 900.0

    def __post_init__(self) -> None:
        super().__post_init__()
        if not 1 <= self.n_action_steps <= self.chunk_size:
            raise ValueError(f"n_action_steps must be 1..{self.chunk_size}, got {self.n_action_steps}")

    @property
    def observation_delta_indices(self) -> None:
        return None

    @property
    def action_delta_indices(self) -> None:
        return None

    @property
    def reward_delta_indices(self) -> None:
        return None

    def get_optimizer_preset(self):
        raise NotImplementedError("isaac_remote only runs inference; Isaac trains with tools/isaac/finetune.py")

    def get_scheduler_preset(self) -> None:
        return None

    def validate_features(self) -> None:
        pass
