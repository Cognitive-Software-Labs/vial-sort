"""`isaac_remote` has no processing on our side: Isaac's own pre/post-processors run in the server (lab/rollout/isaac/isaac_server.py)."""

from lerobot.processor.factory import make_policy_processor_pipelines


def make_isaac_remote_pre_post_processors(config, dataset_stats=None):
    return make_policy_processor_pipelines(input_steps=[], output_steps=[])


def make_isaac_remote_pre_post_processors_from_pretrained(config, pretrained_path, **kwargs):
    return make_policy_processor_pipelines(input_steps=[], output_steps=[])
