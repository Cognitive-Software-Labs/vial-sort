#!/usr/bin/env python

# Copyright 2026 The HuggingFace Inc. team. All rights reserved.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Browser bridge: the Quest's WebXR page -> this process.

Replaces NVIDIA CloudXR as the transport. An aiohttp server (same pattern as
``lab/arm_lab/server.py``) serves the WebXR page and a WebSocket on ONE origin, so the
headset accepts the self-signed cert once and the socket inherits it. The page streams one
JSON frame per headset animation frame (~72-90 Hz); only the newest is kept — this is a
state stream, not a queue, and a backlog would only add latency.

Secure context: WebXR refuses to start on a plain ``http://<LAN-ip>`` origin. Two ways out,
both supported here:
  * ``tls=True``  — HTTPS with a generated self-signed cert (accept the warning once).
  * ``tls=False`` — plain HTTP, reached as ``http://localhost:<port>`` in the headset via
    ``adb reverse`` (localhost IS a secure context). See ``lab/quest/quest_adb.sh``.
"""

from __future__ import annotations

import asyncio
import json
import logging
import shutil
import socket
import subprocess  # nosec B404  - openssl only, fixed argv, never a shell
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import aiohttp
from aiohttp import WSMsgType, web

logger = logging.getLogger(__name__)

HERE = Path(__file__).resolve().parent
STATIC_DIR = HERE / "static"
DEFAULT_CERT_DIR = HERE.parent / "certs"

# Virtual / bridge / USB-gadget interfaces a headset cannot reach — skipped when listing the
# URLs to type into the headset. Same prefixes upstream's _candidate_ipv4s() skips.
_SKIP_IFACE_PREFIXES = ("docker", "br-", "veth", "virbr", "l4tbr")

# VPN / tunnel interfaces: still listed (a headset CAN be on the tailnet) but sorted last,
# because on this workstation tailscale0 is the primary outbound route and would otherwise be
# the first address offered — which is the wrong one for a headset on the lab Wi-Fi.
_VPN_IFACE_PREFIXES = ("tailscale", "tun", "wg", "zt", "ppp")


@dataclass
class QuestFrame:
    """One parsed sample of headset state, with its arrival time.

    ``hands`` maps ``"left"``/``"right"`` to the raw per-controller dict the page sends:
    ``p`` (position [m], WebXR frame), ``q`` (orientation quat [x,y,z,w]), ``trigger`` and
    ``squeeze`` (analog [0,1]), ``a``/``b``/``stick_click`` (bool), ``stick`` ([x,y]).
    """

    t_recv: float
    hands: dict[str, dict[str, Any]] = field(default_factory=dict)
    head: dict[str, Any] | None = None
    session: str = ""  # "ar" | "vr" | "" (page open, not yet immersive)


def _primary_ipv4() -> str | None:
    """Return the workstation's primary outbound IPv4.

    Uses the UDP-socket trick: ``connect()`` on a datagram socket selects the egress
    interface without sending any packets.
    """
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
        except OSError:
            return None


def candidate_ipv4s() -> list[tuple[str, str]]:
    """``[(interface, ipv4), ...]`` the headset might reach this workstation at, primary first."""
    primary = _primary_ipv4()
    found: list[tuple[str, str]] = []
    try:
        import psutil

        for iface, addrs in psutil.net_if_addrs().items():
            if iface.startswith(_SKIP_IFACE_PREFIXES):
                continue
            for addr in addrs:
                if addr.family != socket.AF_INET:
                    continue
                ip = addr.address
                if ip.startswith(("127.", "169.254.")):
                    continue
                found.append((iface, ip))
    except Exception:  # noqa: BLE001  psutil missing or unreadable -> fall back to the primary IP
        if primary:
            found.append(("default", primary))
    # LAN addresses first (primary outbound route wins among them), VPN/tunnel last.
    found.sort(key=lambda t: (t[0].startswith(_VPN_IFACE_PREFIXES), t[1] != primary))
    return found


def ensure_cert(cert_dir: Path) -> tuple[Path, Path]:
    """Return ``(cert, key)``, generating a self-signed pair on first use.

    The SANs cover every address the headset might use, so one cert works on any interface
    (a SAN mismatch is a *different* browser error from the self-signed warning, and far more
    confusing). Regenerate by deleting the folder — e.g. after the workstation changes subnet.
    """
    cert_dir.mkdir(parents=True, exist_ok=True)
    cert, key = cert_dir / "cert.pem", cert_dir / "key.pem"
    if cert.is_file() and key.is_file():
        return cert, key

    openssl = shutil.which("openssl")
    if openssl is None:
        raise RuntimeError(
            "openssl not found, so no certificate can be generated. Install it, or use the USB "
            "path instead (tls=False + lab/quest/quest_adb.sh), which needs no certificate."
        )
    sans = ["DNS:localhost", "IP:127.0.0.1"] + [f"IP:{ip}" for _iface, ip in candidate_ipv4s()]
    logger.info("Generating a self-signed certificate in %s (SANs: %s)", cert_dir, ", ".join(sans))
    subprocess.run(  # nosec B603  - absolute path from which(), fixed argv, no shell
        [
            openssl,
            "req",
            "-x509",
            "-newkey",
            "rsa:2048",
            "-nodes",
            "-keyout",
            str(key),
            "-out",
            str(cert),
            "-days",
            "825",
            "-subj",
            "/CN=lerobot-quest",
            "-addext",
            f"subjectAltName={','.join(sans)}",
        ],
        check=True,
        capture_output=True,
    )
    key.chmod(0o600)
    return cert, key


class QuestBridge:
    """Serves the WebXR page + WebSocket, and keeps the newest controller frame.

    Thread-safe: :meth:`start` runs aiohttp on its own event loop in a daemon thread, and
    :meth:`read` hands the control loop a snapshot under a lock.
    """

    def __init__(
        self,
        # nosec B104 - the headset connects over the LAN, so binding all interfaces is the
        # point in Wi-Fi mode; the USB path passes 127.0.0.1 instead. See QuestConfig.tls.
        host: str = "0.0.0.0",  # nosec B104
        port: int = 8443,
        tls: bool = True,
        cert_dir: Path | None = None,
        camera_proxy_url: str | None = None,
    ):
        self.host, self.port, self.tls = host, port, tls
        self.camera_proxy_url = camera_proxy_url
        self.cert_dir = Path(cert_dir) if cert_dir else DEFAULT_CERT_DIR

        self._lock = threading.Lock()
        self._frame: QuestFrame | None = None
        self._n_frames = 0
        self._clients = 0

        self._thread: threading.Thread | None = None
        self._loop: asyncio.AbstractEventLoop | None = None
        self._stop_event: asyncio.Event | None = None
        self._started = threading.Event()
        self._start_error: BaseException | None = None

    # ------------------------------------------------------------------ server

    def _build_app(self) -> web.Application:
        async def index(_request):
            # no-store: the page is edited during bring-up and the headset's cache is a pain
            # to clear from inside the browser.
            return web.FileResponse(STATIC_DIR / "index.html", headers={"Cache-Control": "no-store"})

        async def ws_handler(request):
            ws = web.WebSocketResponse(heartbeat=5.0)
            await ws.prepare(request)
            with self._lock:
                self._clients += 1
            peer = request.remote
            logger.info("headset connected (%s)", peer)
            try:
                async for msg in ws:
                    if msg.type is not WSMsgType.TEXT:
                        continue
                    try:
                        data = json.loads(msg.data)
                    except (ValueError, TypeError):
                        continue  # a malformed frame is not worth dropping the socket over
                    if not isinstance(data, dict):
                        continue
                    frame = QuestFrame(
                        t_recv=time.perf_counter(),
                        hands=data.get("hands") or {},
                        head=data.get("head"),
                        session=str(data.get("session") or ""),
                    )
                    with self._lock:
                        self._frame = frame
                        self._n_frames += 1
            finally:
                with self._lock:
                    self._clients -= 1
                logger.info("headset disconnected (%s)", peer)
            return ws

        async def cam_proxy(request):
            """Relay an upstream MJPEG stream so the headset can see it.

            The sim server renders the cameras already and serves them at
            ``/stream?cam=<name>``; this republishes that byte stream on the page's own
            (HTTPS) origin. Without the relay the browser blocks it as mixed content, and on
            a loopback-bound sim the headset could not reach it at all.
            """
            if not self.camera_proxy_url:
                return web.json_response({"error": "no camera source configured"}, status=404)
            name = request.query.get("name", "cam_side")
            upstream_url = f"{self.camera_proxy_url}/stream?cam={name}"
            response = web.StreamResponse(
                headers={
                    "Content-Type": "multipart/x-mixed-replace; boundary=frame",
                    "Cache-Control": "no-store",
                }
            )
            await response.prepare(request)
            try:
                timeout = aiohttp.ClientTimeout(total=None, sock_read=30)
                async with (
                    aiohttp.ClientSession(timeout=timeout) as session,
                    session.get(upstream_url) as upstream,
                ):
                    async for chunk in upstream.content.iter_chunked(16384):
                        await response.write(chunk)
            except (aiohttp.ClientError, ConnectionResetError, asyncio.CancelledError):
                pass  # viewer closed the tab, or the sim went away: not worth logging per frame
            return response

        async def app_js(_request):
            """Served explicitly so it carries no-store like index.html.

            Through ``add_static`` the browser caches it, and the headset then keeps running
            an old build after an edit — which looks exactly like "the change did nothing".
            """
            return web.FileResponse(
                STATIC_DIR / "app.js",
                headers={"Cache-Control": "no-store", "Content-Type": "text/javascript"},
            )

        app = web.Application()
        app.router.add_get("/", index)
        app.router.add_get("/static/app.js", app_js)
        app.router.add_get("/ws", ws_handler)
        app.router.add_get("/cam", cam_proxy)
        app.router.add_static("/static/", STATIC_DIR)
        return app

    async def _run(self) -> None:
        ssl_context = None
        if self.tls:
            import ssl

            cert, key = ensure_cert(self.cert_dir)
            ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            ssl_context.load_cert_chain(cert, key)

        runner = web.AppRunner(self._build_app(), access_log=None)
        await runner.setup()
        site = web.TCPSite(runner, self.host, self.port, ssl_context=ssl_context)
        await site.start()
        self._stop_event = asyncio.Event()
        self._started.set()
        try:
            await self._stop_event.wait()
        finally:
            await runner.cleanup()

    def _serve(self) -> None:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        self._loop = loop
        try:
            loop.run_until_complete(self._run())
        except BaseException as e:  # noqa: BLE001  surfaced to start()'s caller
            self._start_error = e
            self._started.set()  # unblock start(), which re-raises
        finally:
            loop.close()

    def start(self, timeout_s: float = 10.0) -> None:
        """Start serving; raises whatever the server thread failed with (e.g. port in use)."""
        if self._thread is not None:
            return
        self._thread = threading.Thread(target=self._serve, name="quest-bridge", daemon=True)
        self._thread.start()
        if not self._started.wait(timeout_s):
            raise TimeoutError(f"Quest bridge did not start within {timeout_s:.0f}s")
        if self._start_error is not None:
            raise self._start_error

    def stop(self) -> None:
        if self._loop is None or self._thread is None:
            return
        if self._stop_event is not None:
            self._loop.call_soon_threadsafe(self._stop_event.set)
        self._thread.join(timeout=5.0)
        self._thread = None

    # ------------------------------------------------------------------ state

    def read(self) -> QuestFrame | None:
        """The newest frame, or None if the headset has never sent one."""
        with self._lock:
            return self._frame

    @property
    def n_clients(self) -> int:
        with self._lock:
            return self._clients

    @property
    def n_frames(self) -> int:
        with self._lock:
            return self._n_frames

    # ------------------------------------------------------------------ urls

    @property
    def scheme(self) -> str:
        return "https" if self.tls else "http"

    def urls(self) -> list[str]:
        """The URLs to open in the headset, best first."""
        if not self.tls or self.host.startswith("127."):
            return [f"http://localhost:{self.port}"]
        return [f"{self.scheme}://{ip}:{self.port}" for _iface, ip in candidate_ipv4s()]

    def print_connect_help(self) -> None:
        """Print how to reach this bridge from the headset (mirrors upstream's CloudXR help)."""
        print("\n" + "=" * 76)
        print("Open this in the Meta Quest browser (no app to install):")
        if not self.tls or self.host.startswith("127."):
            print(f"      http://localhost:{self.port}")
            print("  This is the USB path: run `bash lab/quest/quest_adb.sh` first so the")
            print("  headset's localhost reaches this workstation.")
        else:
            for iface, ip in candidate_ipv4s():
                print(f"      {self.scheme}://{ip}:{self.port}      ({iface})")
            print("  Use the address on the same network as the headset. The certificate is")
            print("  self-signed, so tap Advanced -> Proceed once.")
        print("  Then press 'Enter' on the page and pick up the controller.")
        print("=" * 76 + "\n")
