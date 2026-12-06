"""Let Isaac 0.5 load on our GPUs: the A100s (SM80) and the RTX PRO 6000 (SM120).

Import this before loading a checkpoint. Perceptron's loader refuses every CUDA device except an
NVIDIA H100 (`_require_qualified_torch_cuda_abi` in policies/perceptron_isaac/modeling_mk1_vla.py):
that is the hardware they checked their outputs on, not a kernel requirement -- the sparse MoE layers
need "BF16 torch grouped_mm on SM80 or newer" (modeling_qwen36_moe.py). This keeps the exact
torch / CUDA version half of the check and replaces only the device-model half with "SM80 or newer".
Outputs on these GPUs are not verified by Perceptron; tools/isaac/offline_check.py is our check.
"""
import torch

import lerobot.policies.perceptron_isaac.modeling_mk1_vla as _mk1

_original = _mk1._require_qualified_torch_cuda_abi
_announced = set()


def _require_torch_abi_and_sm80(contract, device):
    dev = torch.device(device)
    if dev.type != "cuda":
        return _original(contract, device)
    if str(torch.__version__) != _mk1.QUALIFIED_TORCH_CUDA_ABI or torch.version.cuda != _mk1._QUALIFIED_CUDA_VERSION:
        return _original(contract, device)   # raises with Perceptron's own message
    major, minor = torch.cuda.get_device_capability(dev)
    if major < 8:
        raise RuntimeError(f"Isaac's MoE kernels need SM80 or newer, got SM{major}{minor}")
    name = torch.cuda.get_device_name(dev)
    if name not in _announced:
        _announced.add(name)
        print(f"isaac_unlock: H100-only check skipped on {name} (SM{major}{minor}); torch "
              f"{torch.__version__} / CUDA {torch.version.cuda} as qualified", flush=True)


_mk1._require_qualified_torch_cuda_abi = _require_torch_abi_and_sm80
