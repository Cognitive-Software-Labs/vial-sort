"""The `isaac_remote` stand-in policy: our rollout calls it every tick, it asks the Isaac server for a chunk when needed.

Per tick (select_action): Isaac's clock is the number of frames since the take started (reset) / 30, exactly as
Isaac's own online select_action counts it. When the queue is empty, the frame of every camera the checkpoint reads
(two, or five for the 5-camera fine-tune; uint8, exactly as the cameras gave them), the 6 joint positions (our convention, degrees) and the task go to lab/rollout/isaac/isaac_server.py,
which predicts a 60-step chunk the way tools/isaac/offline_check.py does; the first n_action_steps are queued.
The server runs in the Isaac venv, in its own process group (Ctrl-C in the session does not reach it), logs to
<session>/isaac_server.log, and exits when this process does.
"""

import atexit
import logging
import os
import shutil
import subprocess
import tempfile
import time
from collections import deque
from multiprocessing.connection import Client
from pathlib import Path

import torch

from lerobot.policies.pretrained import PreTrainedPolicy

from .configuration_isaac_remote import IsaacRemoteConfig

logger = logging.getLogger(__name__)
SERVER = Path(__file__).resolve().parents[1] / "isaac_server.py"
REPO = Path(os.environ.get("LAB_DATA", Path.home() / "lerobot")).expanduser()  # the data folder


class _Server:
    """The Isaac server process and its connection."""

    def __init__(self, cfg: IsaacRemoteConfig):
        python = Path(os.path.expanduser(cfg.isaac_python))
        ckpt = Path(cfg.isaac_checkpoint)
        if not python.is_file():
            raise FileNotFoundError(f"Isaac venv not found: {python}")
        if not (ckpt / "config.json").is_file() or not (ckpt / "hf_model").is_dir():
            raise FileNotFoundError(f"no Isaac checkpoint at {ckpt} (rebuild one with tools/isaac/expert_export.py)")
        self._dir = tempfile.mkdtemp(prefix="isaac_srv_")
        self.address = os.path.join(self._dir, "s")
        key = os.urandom(32)
        self.log = Path(os.environ.get("ROLLOUT_SESSION_DIR") or REPO / "outputs/isaac") / "isaac_server.log"
        self.log.parent.mkdir(parents=True, exist_ok=True)
        env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "VIRTUAL_ENV", "PYTHONHOME")}
        env.update(ISAAC_SERVER_AUTHKEY=key.hex(), HF_HUB_OFFLINE="1", PYTHONUNBUFFERED="1")
        with open(self.log, "ab") as out:
            self.proc = subprocess.Popen(
                [str(python), str(SERVER), "--ckpt", str(ckpt), "--socket", self.address],
                stdout=out, stderr=subprocess.STDOUT, env=env, cwd=str(REPO), start_new_session=True)
        atexit.register(self.close)
        print(f"Isaac: loading {ckpt} in the Isaac venv (about 1 min, 67 GiB of the GPU); log {self.log}", flush=True)
        t0, said = time.time(), 0
        self.conn = None
        while self.conn is None:
            if self.proc.poll() is not None:
                raise RuntimeError(f"the Isaac server exited (code {self.proc.returncode}) while loading:\n"
                                   + self._tail())
            if time.time() - t0 > cfg.load_timeout_s:
                self.close()
                raise TimeoutError(f"the Isaac server did not come up in {cfg.load_timeout_s:.0f} s:\n" + self._tail())
            if os.path.exists(self.address):
                try:
                    self.conn = Client(self.address, family="AF_UNIX", authkey=key)
                    break
                except (ConnectionRefusedError, FileNotFoundError):
                    pass
            if time.time() - t0 > said + 20:
                said += 20
                print(f"Isaac: still loading ({said} s)", flush=True)
            time.sleep(0.5)
        ready = self.call({"op": "ping"})
        print(f"Isaac: ready after {time.time() - t0:.0f} s ({ready.get('gpu_gib', '?')} GiB on the GPU)", flush=True)

    def _tail(self, n: int = 25) -> str:
        try:
            return "\n".join(self.log.read_text(errors="replace").splitlines()[-n:])
        except OSError:
            return "(no server log)"

    def call(self, req: dict) -> dict:
        try:
            self.conn.send(req)
            rep = self.conn.recv()
        except (EOFError, OSError) as e:
            raise RuntimeError(f"lost the Isaac server ({e!r}); its log:\n" + self._tail()) from e
        if not rep.get("ok"):
            raise RuntimeError("the Isaac server failed:\n" + str(rep.get("error")))
        return rep

    def close(self) -> None:
        if getattr(self, "proc", None) is None:
            return
        try:
            if self.conn is not None and self.proc.poll() is None:
                self.conn.send({"op": "close"})
            self.proc.wait(timeout=20)
        except Exception:
            self.proc.kill()
        self.proc = None
        shutil.rmtree(self._dir, ignore_errors=True)


def _frame(x: torch.Tensor) -> tuple[bytes, int, int]:
    """(1, 3, H, W) float in [0, 1] (prepare_observation_for_inference of a uint8 frame) -> uint8 HWC bytes, exact."""
    img = x[0].detach().to("cpu", torch.float32).mul(255).round().clamp(0, 255).to(torch.uint8)
    img = img.permute(1, 2, 0).contiguous()
    return img.numpy().tobytes(), int(img.shape[0]), int(img.shape[1])


class IsaacRemotePolicy(PreTrainedPolicy):
    config_class = IsaacRemoteConfig
    name = "isaac_remote"
    _action_queue_attrs = ("_action_queue",)

    def __init__(self, config: IsaacRemoteConfig, **kwargs):
        super().__init__(config)
        self.register_buffer("_device_anchor", torch.zeros(1), persistent=False)
        self._server = _Server(config)
        self.reset()

    @classmethod
    def from_pretrained(cls, pretrained_name_or_path, *, config: IsaacRemoteConfig | None = None, **kwargs):
        if config is None:
            config = IsaacRemoteConfig.from_pretrained(pretrained_name_or_path)
        return cls(config).eval()

    def reset(self) -> None:
        """A new take: empty queue, Isaac's clock back to 0."""
        self._action_queue: deque[torch.Tensor] = deque()
        self._frame = 0

    def get_optim_params(self):
        raise NotImplementedError("inference only")

    def forward(self, batch):
        raise NotImplementedError("inference only")

    def _request(self, batch: dict, t: float) -> torch.Tensor:
        task = batch.get("task", "")
        if isinstance(task, (list, tuple)):
            task = task[0] if task else ""
        c = self.config
        pairs = c.camera_map or [["top", c.wrist_camera], ["side", c.fixed_camera]]
        req = {
            "op": "chunk", "t": float(t), "task": str(task),
            "state": [float(v) for v in batch["observation.state"][0].tolist()],
            "images": {slot: _frame(batch[f"observation.images.{cam}"]) for slot, cam in pairs},
        }
        t0 = time.perf_counter()
        rep = self._server.call(req)
        chunk = torch.tensor(rep["chunk"], dtype=torch.float32)          # (60, 6), our convention, degrees
        logger.info("isaac chunk at t=%.2f s: server %.0f ms, round trip %.0f ms", t, rep.get("ms", -1),
                    (time.perf_counter() - t0) * 1000)
        return chunk

    @torch.no_grad()
    def predict_action_chunk(self, batch: dict, **kwargs) -> torch.Tensor:
        return self._request(batch, self._frame / self.config.fps).unsqueeze(0)

    @torch.no_grad()
    def select_action(self, batch: dict, **kwargs) -> torch.Tensor:
        t = self._frame / self.config.fps     # Isaac's online clock: this frame's index since reset / fps
        self._frame += 1
        if not self._action_queue:
            chunk = self._request(batch, t)
            self._action_queue.extend(chunk[: self.config.n_action_steps])
        return self._action_queue.popleft().unsqueeze(0)
