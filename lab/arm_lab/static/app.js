// Arm Lab front end: 3D SO-101 (URDF), IK drag handle, real-arm ghost + teleop, FLUX normalisation view.
// Joint values everywhere are lerobot units: degrees for the 5 arm joints, 0..100 for the gripper.
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { TransformControls } from 'three/examples/jsm/controls/TransformControls.js';
import URDFLoader from 'urdf-loader';

const $ = (id) => document.getElementById(id);
const DEG = Math.PI / 180;
const info = await (await fetch('/api/info')).json();
const J = info.joints;
const N = J.length;

let sim = (info.rest_pose ?? new Array(N).fill(0)).slice();
let real = null;
let armState = { mode: 'off' };
let iControl = false;   // this page started teleop -> it streams targets
let teleopPending = 0;  // time teleop_start was sent; until the server confirms, a 'mirror' state is expected
let dragging = false;

const log = (s) => { const el = $('log'); el.textContent = `${new Date().toLocaleTimeString()} ${s}\n` + el.textContent; };

// ── scene ─────────────────────────────────────────────────────────────────────
const canvas = $('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
renderer.setPixelRatio(window.devicePixelRatio);
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x16181d);
const camera = new THREE.PerspectiveCamera(45, 1, 0.01, 10);
camera.position.set(0.55, 0.42, 0.5);
const orbit = new OrbitControls(camera, canvas);
orbit.target.set(0.1, 0.12, 0);
orbit.update();
scene.add(new THREE.HemisphereLight(0xffffff, 0x404040, 1.3));
const sun = new THREE.DirectionalLight(0xffffff, 1.6);
sun.position.set(1, 2, 1.5);
scene.add(sun);
scene.add(new THREE.GridHelper(1, 20, 0x555555, 0x2a2a2a));    // 5 cm squares

const ghostMat = new THREE.MeshStandardMaterial({ color: 0x3fa9f5, transparent: true, opacity: 0.35, depthWrite: false });

function loadRobot(ghost) {
  return new Promise((resolve, reject) => {
    const loader = new URDFLoader();
    if (ghost) {
      const def = loader.loadMeshCb;
      loader.loadMeshCb = (path, manager, material, done) =>
        def(path, manager, ghostMat, (obj, err) => {
          if (obj) obj.traverse((o) => { if (o.isMesh) o.material = ghostMat; });
          done(obj, err);
        });
    }
    loader.load('/urdf/so101_new_calib.urdf', resolve, undefined, reject);
  });
}

const robot = await loadRobot(false);
const ghost = await loadRobot(true);
for (const r of [robot, ghost]) {
  r.rotation.x = -Math.PI / 2;                          // URDF is Z-up, three.js is Y-up
  for (const j of Object.values(r.joints)) j.ignoreLimits = true;   // show the arm where it really is
  scene.add(r);
}
ghost.visible = false;

// lerobot gripper 0..100 -> URDF jaw angle (linear over the URDF limits; approximate, display only)
const gLim = robot.joints.gripper.limit;
const gripperRad = (pct) => gLim.lower + (gLim.upper - gLim.lower) * Math.min(Math.max(pct, 0), 100) / 100;

function applyPose(r, q) {
  for (let i = 0; i < 5; i++) r.setJointValue(J[i], q[i] * DEG);
  r.setJointValue('gripper', gripperRad(q[5]));
  r.updateMatrixWorld(true);
}
const tipWorld = (r) => r.frames.gripper_frame_link.getWorldPosition(new THREE.Vector3());

// ── IK drag handle ────────────────────────────────────────────────────────────
const handle = new THREE.Mesh(new THREE.SphereGeometry(0.012, 24, 16),
  new THREE.MeshStandardMaterial({ color: 0xffd23f, emissive: 0x332200 }));
scene.add(handle);
const tc = new TransformControls(camera, canvas);
tc.setSize(0.7);
tc.attach(handle);
scene.add(tc);
tc.addEventListener('dragging-changed', (e) => { orbit.enabled = !e.value; dragging = e.value; if (!e.value) syncHandle(); });
tc.addEventListener('objectChange', () => { if (dragging) requestIK(); });

function syncHandle() { if (!dragging) handle.position.copy(tipWorld(robot)); }

let ikBusy = false, ikPending = false, ikId = 0;
function requestIK() {
  if (!wsOpen()) return;
  if (ikBusy) { ikPending = true; return; }
  ikBusy = true; ikPending = false;
  const t = robot.worldToLocal(handle.position.clone());   // metres in the URDF base frame
  ws.send(JSON.stringify({ op: 'ik', id: ++ikId, target: [t.x, t.y, t.z], seed: sim.slice(0, 5) }));
}
function onIK(m) {
  ikBusy = false;
  for (let i = 0; i < 5; i++) sim[i] = m.joints[i];
  applyPose(robot, sim);
  refreshSliders();
  $('ikInfo').innerHTML = m.err_mm > 5
    ? `<span class="warnc">IK: target out of reach (${m.err_mm.toFixed(0)} mm off)</span>`
    : `IK residual ${m.err_mm.toFixed(1)} mm`;
  if (ikPending) requestIK();
}

// ── sliders ───────────────────────────────────────────────────────────────────
const sliders = [];
for (let i = 0; i < N; i++) {
  const [lo, hi] = info.limits[J[i]];
  const row = document.createElement('div');
  row.className = 'slider';
  row.innerHTML = `<span>${J[i]}</span><input type="range" min="${lo}" max="${hi}" step="0.1"><input type="number" step="0.5">`;
  const [rng, num] = row.querySelectorAll('input');
  const set = (v) => { sim[i] = Math.min(Math.max(+v, lo), hi); applyPose(robot, sim); refreshSliders(); syncHandle(); };
  rng.addEventListener('input', () => set(rng.value));
  num.addEventListener('change', () => set(num.value));
  $('sliders').appendChild(row);
  sliders.push({ rng, num });
}
function refreshSliders() {
  sliders.forEach(({ rng, num }, i) => { rng.value = sim[i]; if (document.activeElement !== num) num.value = sim[i].toFixed(1); });
  renderFlux();
}
$('sliders').insertAdjacentHTML('beforeend',
  `<div class="muted">Ranges = your calibrated joint ranges (${info.calibration_file}). Gripper 0–100 is drawn approximately.</div>`);

function setSim(q) { sim = q.slice(); applyPose(robot, sim); refreshSliders(); syncHandle(); }
$('bRest').onclick = () => info.rest_pose ? setSim(info.rest_pose) : log('no dataset rest pose');
$('bZero').onclick = () => setSim([0, 0, 0, 0, 0, sim[5]]);
$('bFromReal').onclick = () => real ? setSim(real) : log('connect the real arm first');

// ── websocket ─────────────────────────────────────────────────────────────────
let ws;
const wsOpen = () => ws && ws.readyState === WebSocket.OPEN;
const send = (o) => { if (wsOpen()) ws.send(JSON.stringify(o)); else log('not connected to the server'); };
function connectWS() {
  ws = new WebSocket(`${location.protocol === 'https:' ? 'wss' : 'ws'}://${location.host}/ws`);
  ws.onopen = () => log('server connected');
  ws.onclose = () => { iControl = false; ikBusy = false; $('armStatus').textContent = 'server connection lost — retrying…'; setTimeout(connectWS, 1000); };
  ws.onmessage = (ev) => {
    const m = JSON.parse(ev.data);
    if (m.op === 'state') onState(m);
    else if (m.op === 'ik') onIK(m);
    else if (m.op === 'error') { teleopPending = 0; iControl = false; log('ERROR ' + m.error); alert(m.error); }
  };
}
connectWS();

// stream the 3D model to the real arm at 30 Hz while this page controls it (also the dead-man signal)
setInterval(() => { if (iControl && armState.mode === 'teleop' && wsOpen()) ws.send(JSON.stringify({ op: 'target', joints: sim })); },
  1000 / info.hz);

// ── real arm ──────────────────────────────────────────────────────────────────
function onState(s) {
  const prevMode = armState.mode;
  armState = s;
  real = s.present;
  // Right after Teleoperate the server may still report 'mirror' for a moment: don't drop control for that.
  if (s.mode === 'teleop') teleopPending = 0;
  else if (teleopPending && Date.now() - teleopPending > 5000) { teleopPending = 0; iControl = false; }
  else if (!teleopPending) iControl = false;
  if (prevMode !== s.mode && s.msg) log(s.msg);

  ghost.visible = !!real;
  if (real) applyPose(ghost, real);

  const tq = s.torque ? (s.torque.every(Boolean) ? 'ON (holding)' : s.torque.some(Boolean) ? 'partly on' : 'off (limp)') : '–';
  $('armStatus').textContent =
    `mode: ${s.mode}${s.port ? '   port: ' + s.port : ''}\n` +
    `torque: ${tq}   calibration matches file: ${s.calibrated === null ? '–' : s.calibrated ? 'yes' : 'NO'}\n` +
    `${s.msg || ''}${s.error ? '\nerror: ' + s.error : ''}`;
  $('armStatus').classList.toggle('teleop', s.mode === 'teleop' || s.mode === 'returning');

  $('bConnect').disabled = s.mode !== 'off';
  $('bDisconnect').disabled = s.mode === 'off';
  $('bTeleop').disabled = !(s.mode === 'mirror' && s.calibrated && real);
  $('bReturn').disabled = !((s.mode === 'teleop' || s.mode === 'mirror') && s.torque && s.torque.every(Boolean));
  $('bFromReal').disabled = !real;

  renderCompare();
  renderHealth(s.health);
  if (fluxSource() === 'real') renderFlux();
}

function renderHealth(h) {
  if (!h) { $('health').innerHTML = ''; return; }
  const rows = h.map((x, i) => {
    const bad = x.temp_c >= 55 || x.flags.length;
    return `<tr class="${bad ? 'bad' : ''}"><td>${J[i]}</td><td class="num">${x.temp_c} °C</td><td class="num">${x.volt.toFixed(1)} V</td>` +
      `<td class="num">${x.load_pct.toFixed(0)} %</td><td class="num">${x.current_ma} mA</td><td>${x.flags.join(', ') || 'ok'}</td></tr>`;
  }).join('');
  $('health').innerHTML = `<table><tr><th>motor</th><th class="num">temp</th><th class="num">volt</th><th class="num">load</th>` +
    `<th class="num">current</th><th>status</th></tr>${rows}</table>`;
}

$('bConnect').onclick = () => send({ op: 'connect' });
$('bDisconnect').onclick = () => send({ op: 'disconnect' });
$('bStop').onclick = () => { iControl = false; teleopPending = 0; send({ op: 'stop' }); };
window.addEventListener('keydown', (e) => {
  if (e.code === 'Space' && !['INPUT', 'TEXTAREA'].includes(document.activeElement.tagName)) {
    e.preventDefault(); iControl = false; teleopPending = 0; send({ op: 'stop' });
  }
});
$('bTeleop').onclick = () => {
  const speed = (info.max_step * info.hz).toFixed(0);
  if (!confirm(
    'Teleoperate the REAL arm?\n\n' +
    '• Torque turns on and the arm holds its current pose.\n' +
    '• The 3D model is first snapped to the real arm, so nothing jumps.\n' +
    `• Then the arm follows the 3D model at most ${info.max_step}° per tick (~${speed}°/s).\n` +
    '• STOP / Space = hold. If this page stops sending for 0.5 s, the arm holds.\n\n' +
    'Keep the workspace clear and a hand near the power switch.')) return;
  setSim(real);              // start from where the arm actually is
  iControl = true;
  teleopPending = Date.now();
  send({ op: 'teleop_start' });
};
$('bReturn').onclick = () => {
  if (!confirm('The arm drives (at the teleop speed) to the rest pose your episodes start from. Torque turns OFF only ' +
               'once every joint is within 5° of it; otherwise it keeps holding and tells you which joint did not make it.\n\n' +
               'Clear the path to the rest pose. Continue?')) return;
  iControl = false;
  send({ op: 'return_release' });
};

function renderCompare() {
  if (!real) { $('cmp').textContent = ''; return; }
  const d = sim.map((v, i) => v - real[i]);
  const tip = tipWorld(robot).distanceTo(tipWorld(ghost)) * 1000;
  $('cmp').innerHTML = `model − real: ` + d.map((v, i) => `${J[i].replace('_', ' ')} <b>${v.toFixed(1)}</b>`).join(' · ') +
    `<br>gripper-tip distance model ↔ real: <b>${tip.toFixed(1)} mm</b>`;
}

// ── FLUX normalisation view ───────────────────────────────────────────────────
const fluxSource = () => document.querySelector('input[name=fsrc]:checked').value;
document.querySelectorAll('input[name=fsrc]').forEach((r) => r.addEventListener('change', renderFlux));
const statSets = Object.entries(info.stats);          // [['shipped', {...}], ['own', {...}]]

function bar(n) {
  const c = Math.abs(n) <= 1 ? 'var(--ok)' : Math.abs(n) <= 2 ? 'var(--warn)' : 'var(--bad)';
  const x = (Math.min(Math.max(n, -6), 6) + 6) / 12 * 100;
  return `<div class="bar"><div class="band"></div><div class="mark" style="left:${x}%;background:${c}"></div></div>`;
}
const cls = (n) => Math.abs(n) <= 1 ? 'ok' : Math.abs(n) <= 2 ? 'warnc' : 'bad';

function renderFlux() {
  const q = fluxSource() === 'real' ? real : sim;
  if (!q) { $('flux').innerHTML = '<p class="muted">connect the real arm to see its values</p>'; return; }
  let head = '<tr><th>joint</th><th class="num">value</th>';
  for (const [, s] of statSets) head += `<th colspan="2">${s.label}</th>`;
  let rows = '';
  const outside = Object.fromEntries(statSets.map(([k]) => [k, 0]));
  for (let i = 0; i < N; i++) {
    rows += `<tr><td>${J[i]}</td><td class="num">${q[i].toFixed(1)}${i === 5 ? '%' : '°'}</td>`;
    for (const [k, s] of statSets) {
      const n = 2 * (q[i] - s.q01[i]) / (s.q99[i] - s.q01[i]) - 1;
      if (Math.abs(n) > 1) outside[k]++;
      rows += `<td>${bar(n)}</td><td class="num ${cls(n)}">${n.toFixed(2)}</td>`;
    }
    rows += '</tr>';
  }
  $('flux').innerHTML = `<table>${head}</tr>${rows}</table>`;
  $('fluxNotes').innerHTML = statSets.map(([k, s]) =>
    `<b>${s.label}</b>: ${outside[k]} of ${N} joints outside −1…1. <i>${s.note}</i>`).join('<br>');
}

// ── render loop ───────────────────────────────────────────────────────────────
function resize() {
  const w = canvas.clientWidth, h = canvas.clientHeight;
  if (canvas.width !== Math.floor(w * devicePixelRatio) || canvas.height !== Math.floor(h * devicePixelRatio)) {
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
  }
}
applyPose(robot, sim);
refreshSliders();
syncHandle();
renderer.setAnimationLoop(() => { resize(); renderer.render(scene, camera); });
