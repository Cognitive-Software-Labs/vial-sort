// SO-101 Quest teleop — WebXR client.
//
// Streams the controller grip pose + buttons to the workstation over a WebSocket, one JSON
// message per headset animation frame (~72-90 Hz). Nothing is interpreted here: the clutch,
// the gripper mapping and the IK all live in Python. This page is a sensor.
//
// Frames: poses are reported in the 'local-floor' reference space (WebXR: +X right, +Y up,
// +Z backward, metres, origin at the floor where the session started). Python rebases that
// into the robot base frame via base_T_anchor — do not pre-rotate anything here.

const $ = (id) => document.getElementById(id);

// xr-standard gamepad mapping (W3C WebXR Gamepads Module): 0 trigger, 1 squeeze,
// 2 touchpad, 3 thumbstick click; Oculus Touch adds 4 = A/X, 5 = B/Y.
const BTN = { trigger: 0, squeeze: 1, stick: 3, a: 4, b: 5 };
const CLUTCH_HAPTIC = 0.5; // squeeze value at which we buzz the controller (matches the
                           // Python-side default clutch_threshold; cosmetic only)

// ── WebSocket ────────────────────────────────────────────────────────────────
let ws = null;
let sent = 0;
let lastRateT = performance.now();
let lastRateN = 0;

function connect() {
  const proto = location.protocol === 'https:' ? 'wss' : 'ws';
  ws = new WebSocket(`${proto}://${location.host}/ws`);
  ws.onopen = () => setText('ws', 'connected', 'ok');
  ws.onclose = () => { setText('ws', 'disconnected — retrying', 'bad'); setTimeout(connect, 1000); };
  ws.onerror = () => ws.close();
}

const wsReady = () => ws && ws.readyState === WebSocket.OPEN;

function setText(id, text, cls) {
  const el = $(id);
  el.textContent = text;
  el.className = cls || '';
}

// ── XR session ───────────────────────────────────────────────────────────────
let session = null;
let refSpace = null;
let gl = null;
let mode = '';          // 'ar' | 'vr'
let prevSqueeze = 0;

async function enter() {
  if (!navigator.xr) return;
  $('enter').disabled = true;
  try {
    // immersive-ar first: on Quest 3 / 3S / Pro that is passthrough, so the operator watches
    // the REAL arm while driving it. Quest 2 has no passthrough AR -> fall back to VR.
    mode = 'ar';
    session = await navigator.xr.requestSession('immersive-ar', {
      requiredFeatures: ['local-floor'],
    }).catch(async (e) => {
      mode = 'vr';
      return navigator.xr.requestSession('immersive-vr', { requiredFeatures: ['local-floor'] });
    });
  } catch (e) {
    setText('xr', `could not start: ${e.message}`, 'bad');
    $('enter').disabled = false;
    return;
  }

  const canvas = $('gl');
  gl = canvas.getContext('webgl', { xrCompatible: true, alpha: true, antialias: false });
  await gl.makeXRCompatible();
  session.updateRenderState({ baseLayer: new XRWebGLLayer(session, gl) });
  refSpace = await session.requestReferenceSpace('local-floor');
  initCamera();

  session.addEventListener('end', () => {
    session = null; refSpace = null; mode = '';
    setText('xr', 'ended — press Enter to resume', 'warnc');
    setText('tracked', 'no', 'bad');
    $('enter').disabled = false;
    $('enter').textContent = 'Enter';
  });

  setText('xr', mode === 'ar' ? 'running (passthrough)' : 'running (VR)', 'ok');
  session.requestAnimationFrame(onFrame);
}

function readHand(frame, src) {
  if (!src.gripSpace || !src.handedness) return null;
  const pose = frame.getPose(src.gripSpace, refSpace);
  if (!pose) return null;  // controller not tracked this frame (set down, out of view)
  const p = pose.transform.position;
  const q = pose.transform.orientation;
  const gp = src.gamepad;
  const val = (i) => (gp && gp.buttons[i] ? gp.buttons[i].value : 0);
  const hit = (i) => !!(gp && gp.buttons[i] && gp.buttons[i].pressed);
  const axis = (i) => (gp && gp.axes.length > i ? gp.axes[i] : 0);
  const r = (v, n) => Math.round(v * n) / n;
  return {
    // 1e-4 m = 0.1 mm of position precision, 1e-5 on the quat: far below the arm's
    // repeatability, and it keeps each frame small enough to never queue on Wi-Fi.
    p: [r(p.x, 1e4), r(p.y, 1e4), r(p.z, 1e4)],
    q: [r(q.x, 1e5), r(q.y, 1e5), r(q.z, 1e5), r(q.w, 1e5)],
    trigger: r(val(BTN.trigger), 1e3),
    squeeze: r(val(BTN.squeeze), 1e3),
    a: hit(BTN.a), b: hit(BTN.b), stick_click: hit(BTN.stick),
    stick: [r(axis(2), 1e3), r(axis(3), 1e3)],
  };
}

function onFrame(t, frame) {
  if (!session) return;
  session.requestAnimationFrame(onFrame);

  const hands = {};
  for (const src of session.inputSources) {
    const hand = readHand(frame, src);
    if (hand) hands[src.handedness] = hand;
  }

  const viewer = frame.getViewerPose(refSpace);
  const head = viewer
    ? { p: [viewer.transform.position.x, viewer.transform.position.y, viewer.transform.position.z] }
    : null;

  // bufferedAmount guard: this is a state stream, so a frame that cannot go out NOW is
  // worthless — dropping it keeps latency flat instead of building a backlog on a weak link.
  if (wsReady() && ws.bufferedAmount < 4096) {
    ws.send(JSON.stringify({ session: mode, hands, head }));
    sent++;
  }

  render(hands, viewer);
  updateUI(hands);
}

function render(hands, viewer) {
  const layer = session.renderState.baseLayer;
  gl.bindFramebuffer(gl.FRAMEBUFFER, layer.framebuffer);
  const squeeze = activeHand(hands)?.squeeze ?? 0;
  if (mode === 'ar') {
    gl.clearColor(0, 0, 0, 0);          // transparent -> passthrough, the operator sees the real arm
  } else {
    // No passthrough on Quest 2: tint the void green while the clutch is engaged, so the
    // operator still gets an unmissable "the arm is live" signal.
    if (squeeze > CLUTCH_HAPTIC) gl.clearColor(0.02, 0.16, 0.04, 1);
    else gl.clearColor(0.03, 0.035, 0.05, 1);
  }
  gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
  drawCamera(layer, viewer);
}

// ── UI + haptics ─────────────────────────────────────────────────────────────
const HAND = new URLSearchParams(location.search).get('hand') || 'right';
$('hand').textContent = `(${HAND})`;

const activeHand = (hands) => hands[HAND];

function updateUI(hands) {
  const h = activeHand(hands);
  if (!h) {
    setText('tracked', 'no — pick the controller up', 'warnc');
    return;
  }
  setText('tracked', 'yes', 'ok');
  $('pos').textContent = h.p.map((v) => v.toFixed(3).padStart(6)).join('  ');
  $('sqbar').style.width = `${Math.round(h.squeeze * 100)}%`;
  $('trbar').style.width = `${Math.round(h.trigger * 100)}%`;
  $('btns').textContent = [h.a && 'A', h.b && 'B', h.stick_click && 'stick'].filter(Boolean).join(' ') || '—';

  // Buzz once on the clutch edge: in passthrough the operator is looking at the arm, not at
  // any of this, so touch is the only channel that reaches them.
  if ((h.squeeze > CLUTCH_HAPTIC) !== (prevSqueeze > CLUTCH_HAPTIC)) {
    for (const src of session.inputSources) {
      if (src.handedness !== HAND) continue;
      const act = src.gamepad?.hapticActuators?.[0];
      if (act?.pulse) act.pulse(0.35, 40);
    }
  }
  prevSqueeze = h.squeeze;
}

setInterval(() => {
  const now = performance.now();
  const hz = ((sent - lastRateN) * 1000) / (now - lastRateT);
  lastRateT = now; lastRateN = sent;
  $('hz').textContent = sent ? `${sent} (${hz.toFixed(0)}/s)` : '—';
}, 1000);

// ── camera panel ─────────────────────────────────────────────────────────────
// Driving the SIM through passthrough shows you your room, not the robot — so when the
// bridge is relaying a camera (lab/quest/sim.py sets camera_proxy_url), draw that feed as a
// screen floating in front of the operator. An MJPEG <img> refreshes itself, so uploading it
// to a texture each frame is all the "video decode" needed.
const CAM = new URLSearchParams(location.search).get('cam') ?? 'cam_side';
let camImg = null, camTex = null, camProg = null, camBuf = null, camLoc = {};

function initCamera() {
  if (CAM === 'none') return;
  camImg = new Image();
  camImg.crossOrigin = 'anonymous';
  camImg.onerror = () => { camImg = null; };          // no sim running: just no panel
  camImg.src = `/cam?name=${encodeURIComponent(CAM)}`;

  const vs = `attribute vec2 a_pos; varying vec2 v_uv; uniform vec2 u_scale; uniform vec2 u_offset;
    void main(){ v_uv = vec2((a_pos.x+1.0)*0.5, 1.0-(a_pos.y+1.0)*0.5);
                 gl_Position = vec4(a_pos*u_scale + u_offset, 0.0, 1.0); }`;
  const fs = `precision mediump float; varying vec2 v_uv; uniform sampler2D u_tex;
    void main(){ gl_FragColor = texture2D(u_tex, v_uv); }`;
  const compile = (type, src) => {
    const sh = gl.createShader(type); gl.shaderSource(sh, src); gl.compileShader(sh); return sh;
  };
  camProg = gl.createProgram();
  gl.attachShader(camProg, compile(gl.VERTEX_SHADER, vs));
  gl.attachShader(camProg, compile(gl.FRAGMENT_SHADER, fs));
  gl.linkProgram(camProg);
  camLoc = {
    pos: gl.getAttribLocation(camProg, 'a_pos'),
    scale: gl.getUniformLocation(camProg, 'u_scale'),
    offset: gl.getUniformLocation(camProg, 'u_offset'),
    tex: gl.getUniformLocation(camProg, 'u_tex'),
  };
  camBuf = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, camBuf);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 1,-1, -1,1, -1,1, 1,-1, 1,1]), gl.STATIC_DRAW);
  camTex = gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D, camTex);
  for (const [k, v] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE],
                        [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]]) {
    gl.texParameteri(gl.TEXTURE_2D, k, v);
  }
}

function drawCamera(layer, viewer) {
  if (!camImg || !camImg.complete || !camImg.naturalWidth || !viewer) return;
  gl.bindTexture(gl.TEXTURE_2D, camTex);
  try {
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, camImg);
  } catch (e) {
    return;  // a half-written MJPEG frame; the next one will be fine
  }
  gl.useProgram(camProg);
  gl.bindBuffer(gl.ARRAY_BUFFER, camBuf);
  gl.enableVertexAttribArray(camLoc.pos);
  gl.vertexAttribPointer(camLoc.pos, 2, gl.FLOAT, false, 0, 0);
  gl.uniform1i(camLoc.tex, 0);
  for (const view of viewer.views) {
    const vp = layer.getViewport(view);
    gl.viewport(vp.x, vp.y, vp.width, vp.height);
    // Half-width 0.5 of NDC = a panel covering half the view; height follows the camera's
    // aspect, corrected for the viewport's own aspect so the image is not stretched.
    const halfW = 0.5;
    const halfH = halfW * (camImg.naturalHeight / camImg.naturalWidth) * (vp.width / vp.height);
    gl.uniform2f(camLoc.scale, halfW, halfH);
    gl.uniform2f(camLoc.offset, 0.0, 0.15);   // a little above centre, out of the hands' way
    gl.drawArrays(gl.TRIANGLES, 0, 6);
  }
}

// ── boot ─────────────────────────────────────────────────────────────────────
connect();

(async () => {
  const btn = $('enter');
  if (!navigator.xr) {
    btn.textContent = 'WebXR not available — open over https:// or localhost';
    return;
  }
  const ar = await navigator.xr.isSessionSupported('immersive-ar').catch(() => false);
  const vr = await navigator.xr.isSessionSupported('immersive-vr').catch(() => false);
  if (!ar && !vr) {
    btn.textContent = 'No immersive session on this device';
    return;
  }
  btn.textContent = ar ? 'Enter (passthrough)' : 'Enter (VR)';
  btn.disabled = false;
  btn.onclick = enter;
})();
