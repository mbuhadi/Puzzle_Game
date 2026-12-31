import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import './style.css';
import { puzzles as puzzleDefs, givens as givenDefs } from './cards.js';
import { cardBack, cardFront, wood, check, glow, setSharpness } from './faces.js';
import { mat, brass, mesh, cyl, box, makeModel } from './models.js';
import { makePuzzle } from './puzzles.js';
import { tween, wait, clearTweens, runTweens, ease, mix } from './tween.js';

const $ = id => document.getElementById(id);
const V = (x, y, z) => new THREE.Vector3(x, y, z);

// ── Scene, light and table ────────────────────────────────────────────────
let renderer;
try { renderer = new THREE.WebGLRenderer({ canvas: $('scene'), antialias: true }); }
catch (e) { $('message').textContent = 'This game needs 3D graphics (WebGL), and this browser has it turned off.'; throw e; }
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.1;
setSharpness(Math.min(8, renderer.capabilities.getMaxAnisotropy()));

const scene = new THREE.Scene();
scene.background = new THREE.Color('#14100c');
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.32;
const camera = new THREE.PerspectiveCamera(36, 1, 0.1, 80);

scene.add(new THREE.HemisphereLight('#ffdcae', '#3a2010', 0.75));
const lamp = new THREE.SpotLight('#ffcf94', 330, 30, 0.75, 0.7, 2);
lamp.position.set(-3.5, 9.5, 3.5); lamp.target.position.set(0, 0, 0);
lamp.castShadow = true; lamp.shadow.mapSize.set(2048, 2048); lamp.shadow.bias = -0.0004; lamp.shadow.normalBias = 0.03; lamp.shadow.radius = 4;
lamp.shadow.camera.near = 3; lamp.shadow.camera.far = 20;
scene.add(lamp, lamp.target);

const STAGE = V(0, 0, -1.75);
const top = mesh(box(15, 0.4, 15.4), mat('#fff', 0.62, 0, { map: wood('#8a5128', '#2a1408', 6) }), 0, -0.2, 2.3, scene);
top.castShadow = false;
mesh(box(15.4, 0.5, 15.8), mat('#4a2814', 0.7), 0, -0.29, 2.3, scene);
const mark = mesh(new THREE.RingGeometry(1.7, 1.77, 80), mat('#d29a3a', 0.4, 0.7), STAGE.x, 0.006, STAGE.z, scene);
mark.rotation.x = -Math.PI / 2; mark.castShadow = false;

const flames = [-6, 6].map(x => {
  const z = -3.9;
  mesh(cyl(0.5, 0.6, 0.12), brass(), x, 0.06, z, scene);
  mesh(cyl(0.24, 0.26, 1.1), mat('#f1dfb8', 0.6, 0, { emissive: '#d98a3a', emissiveIntensity: 0.25 }), x, 0.65, z, scene);
  const f = new THREE.Mesh(new THREE.SphereGeometry(0.1, 14, 12), new THREE.MeshBasicMaterial({ color: '#ffc558', toneMapped: false }));
  f.position.set(x, 1.4, z); f.scale.y = 2;
  const light = new THREE.PointLight('#ff9a3c', 14, 14, 2); light.position.set(x * 0.95, 2, z + 0.2);
  scene.add(f, light);
  return { f, light };
});

// ── Cards ─────────────────────────────────────────────────────────────────
const CW = 1.3, CH = 1.82, GAP = 0.32;
const PUZZLE_Z = 1.75, GIVEN_Z = 3.9;
const outline = new THREE.Shape();
{ const w = CW / 2, h = CH / 2, r = 0.09;
  outline.moveTo(-w + r, -h); outline.lineTo(w - r, -h); outline.quadraticCurveTo(w, -h, w, -h + r);
  outline.lineTo(w, h - r); outline.quadraticCurveTo(w, h, w - r, h); outline.lineTo(-w + r, h);
  outline.quadraticCurveTo(-w, h, -w, h - r); outline.lineTo(-w, -h + r); outline.quadraticCurveTo(-w, -h, -w + r, -h); }
const faceGeo = new THREE.ShapeGeometry(outline, 6);
{ const p = faceGeo.attributes.position, uv = faceGeo.attributes.uv;
  for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / CW + 0.5, p.getY(i) / CH + 0.5); }
const THICK = 0.04;
const bodyGeo = new THREE.ExtrudeGeometry(outline, { depth: THICK, bevelEnabled: false, curveSegments: 6 });
const backs = { puzzle: cardBack('puzzle'), given: cardBack('given') };
const sealMap = check();

function makeCard(kind, def, x, z) {
  const group = new THREE.Group(), spin = new THREE.Group();
  group.position.set(x, 0.03, z); group.add(spin); scene.add(group);
  const body = mesh(bodyGeo, mat('#e9d9b4', 0.8), 0, -THICK / 2, 0, spin); body.rotation.x = -Math.PI / 2;
  const back = mesh(faceGeo, mat('#fff', 0.55, 0, { map: backs[kind] }), 0, THICK / 2 + 0.002, 0, spin); back.rotation.x = -Math.PI / 2;
  const under = new THREE.Group(); under.rotation.z = Math.PI; spin.add(under);
  const front = mesh(faceGeo, mat('#fff', 0.7, 0, { map: cardFront(kind, def) }), 0, THICK / 2 + 0.002, 0, under); front.rotation.x = -Math.PI / 2;
  back.castShadow = front.castShadow = false;
  const seal = mesh(new THREE.CircleGeometry(0.27, 32), mat('#fff', 0.4, 0.2, { map: sealMap, transparent: true }), CW / 2 - 0.16, 0.05, -CH / 2 + 0.16, group);
  seal.rotation.x = -Math.PI / 2; seal.visible = false; seal.castShadow = false;
  const card = { kind, def, group, spin, seal, up: false, lift: 0, hover: false };
  body.userData.card = card;
  return card;
}
function flip(card, up) {
  card.up = up;
  const from = card.spin.rotation.z, to = up ? Math.PI : 0;
  return tween(0.55, k => {
    card.spin.rotation.z = mix(from, to, k);
    card.spin.position.y = Math.sin(k * Math.PI) * 0.85;
  }, { key: card });
}
const row = (defs, kind, z) => defs.map((d, i) => makeCard(kind, d, (i - (defs.length - 1) / 2) * (CW + GAP), z));
const puzzleCards = row(puzzleDefs, 'puzzle', PUZZLE_Z);
const givenCards = row(givenDefs, 'given', GIVEN_Z);
const cards = [...puzzleCards, ...givenCards];

// ── Messages and progress ─────────────────────────────────────────────────
function say(text, good = false) { $('message').textContent = text; $('message').className = good ? 'good' : ''; }
const pips = puzzleDefs.map(() => $('progress').appendChild(document.createElement('i')));
const solvedCount = () => puzzleCards.filter(c => c.puzzle.solved).length;
const WELCOME = 'Turn over a red card to raise a puzzle, and green cards to find things that may help.';

// ── Sparks ────────────────────────────────────────────────────────────────
const sparkMap = glow(), bursts = [];
function burst(pos, count = 110, power = 1) {
  const at = new Float32Array(count * 3), col = new Float32Array(count * 3), vel = [], c = new THREE.Color();
  for (let i = 0; i < count; i++) {
    pos.toArray(at, i * 3);
    const a = Math.random() * 6.28, s = (0.6 + Math.random() * 1.9) * power;
    vel.push(Math.cos(a) * s, (2.5 + Math.random() * 3.2) * power, Math.sin(a) * s);
    c.set(['#ffd76a', '#ff9d3c', '#fff1c4', '#ff6f4d'][i % 4]).toArray(col, i * 3);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(at, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  const m = new THREE.PointsMaterial({ size: 0.2, map: sparkMap, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
  const points = new THREE.Points(g, m); points.frustumCulled = false; scene.add(points);
  bursts.push({ points, vel, t: 0 });
}
function endBurst(b) { scene.remove(b.points); b.points.geometry.dispose(); b.points.material.dispose(); }
function runBursts(dt) {
  for (let i = bursts.length - 1; i >= 0; i--) {
    const b = bursts[i], p = b.points.geometry.attributes.position; b.t += dt;
    for (let j = 0; j < b.vel.length; j += 3) {
      b.vel[j + 1] -= 6.5 * dt;
      p.array[j] += b.vel[j] * dt; p.array[j + 1] = Math.max(0.05, p.array[j + 1] + b.vel[j + 1] * dt); p.array[j + 2] += b.vel[j + 2] * dt;
    }
    p.needsUpdate = true; b.points.material.opacity = Math.max(0, 1 - b.t / 1.9);
    if (b.t > 1.9) { endBurst(b); bursts.splice(i, 1); }
  }
}
const ring = mesh(new THREE.RingGeometry(0.93, 1, 80), new THREE.MeshBasicMaterial({ color: '#ffd676', transparent: true, depthWrite: false }), STAGE.x, 0.12, STAGE.z, scene);
ring.rotation.x = -Math.PI / 2; ring.castShadow = ring.receiveShadow = false; ring.visible = false;

// ── Givens ────────────────────────────────────────────────────────────────
// Resting spots go left, right, left, right... from front to back.
// On tall phone screens they tuck in closer so everything can be bigger.
let narrow = innerWidth < innerHeight * 0.8;
const slotOf = i => (narrow ? V((i % 2 ? 1 : -1) * 2.95, 0, 0.1 - Math.floor(i / 2) * 3.8) : V((i % 2 ? 1 : -1) * 3.65, 0, -0.55 - Math.floor(i / 2) * 2.1));
const items = givenDefs.map((def, i) => {
  const model = makeModel(def), group = model.group;
  const [y, r] = model.grab, grab = new THREE.Mesh(new THREE.SphereGeometry(r, 12, 8), new THREE.MeshBasicMaterial({ visible: false }));
  grab.position.y = y; group.add(grab); group.visible = false; group.rotation.order = 'YXZ'; scene.add(group);
  const item = { def, model, group, grab, card: givenCards[i], slot: slotOf(i), state: 'hidden', goal: null };
  grab.userData.item = item; givenCards[i].item = item;
  return item;
});
const homeYaw = item => (item.model.reflects ? 0.35 : item.def.model === 'key' ? 0.7 : 0);

function moveTo(item, pos, { yaw = item.group.rotation.y, size = 1, arc = 1, time = 0.65 } = {}) {
  const g = item.group;
  item.state = 'busy'; item.goal = null; scene.attach(g);
  const a = g.position.clone(), s0 = g.scale.x, ry = g.rotation.y, rz = g.rotation.z;
  return tween(time, k => {
    g.position.lerpVectors(a, pos, k); g.position.y += Math.sin(k * Math.PI) * arc;
    g.scale.setScalar(mix(s0, size, k)); g.rotation.set(0, mix(ry, yaw, k), mix(rz, 0, k));
  }, { key: item });
}
async function giveBack(item) {
  if (active?.puzzle.onStand === item) active.puzzle.remove();
  await moveTo(item, item.slot.clone().setY(item.model.rest), { yaw: homeYaw(item) });
  item.state = 'free';
}
async function openGiven(card) {
  const { item } = card;
  if (item.state === 'busy' || item.state === 'drag') return;
  if (item.state === 'used') return say(`The ${item.def.title} has already done its job.`);
  if (card.up) { // put it back in its card
    if (selected === item) select(null);
    if (active?.puzzle.onStand === item) active.puzzle.remove();
    await moveTo(item, V(card.group.position.x, 0.1, card.group.position.z), { size: 0.01 });
    item.group.visible = false; item.state = 'hidden';
    return flip(card, false);
  }
  item.state = 'busy';
  await flip(card, true);
  const g = item.group;
  g.visible = true; g.scale.setScalar(0.01); g.position.set(card.group.position.x, 0.15, card.group.position.z); g.rotation.set(0, -3, 0);
  say(item.def.clue);
  await moveTo(item, item.slot.clone().setY(item.model.rest), { yaw: homeYaw(item), arc: 1.6, time: 0.9 });
  item.state = 'free';
}

// ── Puzzles ───────────────────────────────────────────────────────────────
let active = null, moving = false;
const DOWN = -4.2;
const ctx = {
  say, giveBack,
  seat(item, puzzle) { item.state = 'used'; item.goal = null; if (selected === item) select(null); puzzle.group.attach(item.group); },
  succeed(puzzle) {
    puzzle.solved = true; puzzle.busy = false;
    const card = puzzleCards.find(c => c.puzzle === puzzle);
    items.forEach(i => { if (i.state === 'seated') i.state = 'used'; });
    pips.forEach((p, i) => p.classList.toggle('on', i < solvedCount()));
    card.seal.visible = true; tween(0.6, k => card.seal.scale.setScalar(Math.max(k, 0.01)), { e: ease.back });
    burst(STAGE.clone().setY(1.3));
    ring.visible = true;
    tween(1.1, k => { ring.scale.setScalar(1 + k * 4.5); ring.material.opacity = 1 - k; if (k === 1) ring.visible = false; }, { e: ease.out, key: ring });
    const all = solvedCount() === puzzleDefs.length;
    say(all ? `${puzzle.def.solved} All the puzzles are solved! Press Reset to play again.` : puzzle.def.solved, true);
    if (all) [-3, 3, 0].forEach((x, i) => wait(0.6 + i * 0.35).then(() => burst(V(x, 0.6, -1), 90, 1.25)));
  },
};
puzzleCards.forEach(card => {
  card.puzzle = makePuzzle(card.def, ctx);
  card.puzzle.group.position.copy(STAGE).setY(DOWN); card.puzzle.group.visible = false;
  scene.add(card.puzzle.group);
});
const raise = (g, to, time, e) => { const from = g.position.y; return tween(time, k => { g.position.y = mix(from, to, k); }, { e }); };
const inStage = (pos, r) => Math.hypot(pos.x - STAGE.x, pos.z - STAGE.z) < r;

async function lower(card) {
  const { puzzle } = card;
  items.forEach(i => { if (i.state === 'placed') giveBack(i); });
  if (!puzzle.solved) flip(card, false);
  active = null;
  await raise(puzzle.group, DOWN, 0.6);
  puzzle.group.visible = false;
}
async function openPuzzle(card) {
  if (moving || active?.puzzle.busy) return;
  moving = true;
  const was = active;
  if (was) await lower(was);
  if (was === card) { say(WELCOME); moving = false; return; }
  const { puzzle } = card;
  items.forEach(i => { if (i.state === 'free' && inStage(i.group.position, puzzle.clear) && !puzzle.allows?.(i)) giveBack(i); });
  if (!card.up) await flip(card, true);
  if (!puzzle.solved) puzzle.reset();
  puzzle.group.visible = true; active = card;
  say(puzzle.solved ? puzzle.def.solved : puzzle.def.hint, puzzle.solved);
  await raise(puzzle.group, 0, 1.15, ease.back);
  moving = false;
}

function reset() {
  clearTweens(); endDrag(); select(null);
  bursts.splice(0).forEach(endBurst); ring.visible = false;
  active = null; moving = false;
  for (const i of items) {
    scene.attach(i.group); i.group.visible = false; i.group.scale.setScalar(1); i.group.rotation.set(0, 0, 0);
    i.state = 'hidden'; i.goal = null;
  }
  for (const c of puzzleCards) {
    Object.assign(c.puzzle, { solved: false, busy: false }); c.puzzle.reset();
    c.puzzle.group.visible = false; c.puzzle.group.position.y = DOWN; c.seal.visible = false;
  }
  cards.forEach(c => { if (c.up || c.spin.rotation.z) flip(c, false); });
  pips.forEach(p => p.classList.remove('on'));
  say(WELCOME);
}
$('reset').onclick = reset;

// ── Selecting and turning ─────────────────────────────────────────────────
let selected = null, turning = 0, turnTime = 0;
const halo = mesh(new THREE.RingGeometry(0.62, 0.69, 48), new THREE.MeshBasicMaterial({ color: '#ffd676', transparent: true, opacity: 0.8, depthWrite: false }), 0, 0.02, 0, scene);
halo.rotation.x = -Math.PI / 2; halo.castShadow = halo.receiveShadow = false; halo.visible = false;
function select(item) { selected = item; $('turn').hidden = !item; if (!item) turning = 0; }
const canTurn = i => i && ['free', 'placed', 'drag'].includes(i.state);
function turn(item, angle) { if (canTurn(item)) item.group.rotation.y += angle; }
document.querySelectorAll('#turn button').forEach(b => {
  const dir = +b.dataset.turn;
  b.addEventListener('pointerdown', e => { b.setPointerCapture(e.pointerId); turning = dir; turnTime = 0; turn(selected, dir * 0.03); });
  for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) b.addEventListener(n, () => { turning = 0; });
  b.addEventListener('contextmenu', e => e.preventDefault());
  b.addEventListener('click', e => { if (e.detail === 0) turn(selected, dir * 0.07); }); // Enter / Space
});
addEventListener('keydown', e => {
  const d = { q: -1, e: 1, ArrowLeft: -1, ArrowRight: 1 }[e.key.length === 1 ? e.key.toLowerCase() : e.key];
  if (d && selected && !turning) { turning = d; turnTime = 0; turn(selected, d * 0.03); }
});
addEventListener('keyup', () => { turning = 0; });
addEventListener('blur', () => { turning = 0; });

// ── Mouse and touch ───────────────────────────────────────────────────────
const el = $('scene'), caster = new THREE.Raycaster(), ndc = new THREE.Vector2();
const plane = new THREE.Plane(V(0, 1, 0), -0.4);
let drag = null, press = null, second = null;
function aim(e) { ndc.set((e.clientX / innerWidth) * 2 - 1, 1 - (e.clientY / innerHeight) * 2); caster.setFromCamera(ndc, camera); }
function pick() {
  const grabbable = items.filter(i => i.state === 'free' || i.state === 'placed').map(i => i.grab);
  const a = caster.intersectObjects(grabbable, false)[0];
  if (a) return { item: a.object.userData.item };
  const c = caster.intersectObjects(cards.map(k => k.spin.children[0]), false)[0];
  return c ? { card: c.object.userData.card } : {};
}
function endDrag() { drag = null; press = null; second = null; el.style.cursor = ''; }

el.addEventListener('pointerdown', e => {
  if (e.button > 0) return;
  aim(e);
  if (drag) { // another finger twists what the first one holds
    if (!second && e.pointerId !== drag.id) second = { id: e.pointerId, x: e.clientX, y: e.clientY, angle: Math.atan2(e.clientY - drag.y, e.clientX - drag.x) };
    return;
  }
  const hit = pick();
  try { el.setPointerCapture(e.pointerId); } catch {}
  if (hit.item) {
    select(hit.item);
    drag = { id: e.pointerId, item: hit.item, x: e.clientX, y: e.clientY, sx: e.clientX, sy: e.clientY, mode: null, over: null };
    el.style.cursor = 'grabbing';
  } else { press = { id: e.pointerId, card: hit.card, x: e.clientX, y: e.clientY }; }
});
el.addEventListener('pointermove', e => {
  if (second && drag) {
    if (e.pointerId === second.id) { second.x = e.clientX; second.y = e.clientY; }
    if (e.pointerId === drag.id) { drag.x = e.clientX; drag.y = e.clientY; }
    const a = Math.atan2(second.y - drag.y, second.x - drag.x);
    turn(drag.item, -Math.atan2(Math.sin(a - second.angle), Math.cos(a - second.angle))); second.angle = a;
    if (e.pointerId === second.id) return;
  }
  if (!drag) {
    if (e.pointerType === 'mouse') { aim(e); const h = pick(); cards.forEach(c => { c.hover = c === h.card; }); el.style.cursor = h.card ? 'pointer' : h.item ? 'grab' : ''; }
    return;
  }
  if (e.pointerId !== drag.id) return;
  const { item } = drag;
  if (!drag.mode) {
    if (Math.hypot(e.clientX - drag.sx, e.clientY - drag.sy) < 6) return;
    drag.mode = item.state === 'placed' ? 'turn' : 'move';
    if (drag.mode === 'move') item.state = 'drag';
  }
  if (drag.mode === 'turn') { if (!second) turn(item, (e.clientX - drag.x) * 0.0085); drag.x = e.clientX; drag.y = e.clientY; return; }
  drag.x = e.clientX; drag.y = e.clientY;
  aim(e);
  const zone = active && !moving && !active.puzzle.solved && !active.puzzle.busy && (active.puzzle.zone.free?.() ?? true) ? active.puzzle.zone : null;
  if (zone && caster.intersectObject(zone.mesh, false).length) {
    const h = zone.hover();
    drag.over = zone; item.goal = { pos: h.pos.add(active.puzzle.group.position), ry: h.ry, rz: h.rz };
  } else {
    drag.over = null;
    const p = caster.ray.intersectPlane(plane, V(0, 0, 0));
    if (p) item.goal = { pos: V(THREE.MathUtils.clamp(p.x, narrow ? -3.1 : -4.1, narrow ? 3.1 : 4.1), 0.35 + item.model.rest, THREE.MathUtils.clamp(p.z, -4.2, 0.35)), ry: null, rz: 0 };
  }
});
async function drop(item, over) {
  const puzzle = active?.puzzle, g = item.group;
  if (over && puzzle && !puzzle.solved && !puzzle.busy) {
    puzzle.busy = true; item.state = 'seated'; item.goal = null;
    const h = over.hover(), to = h.pos.add(puzzle.group.position), a = g.position.clone(), ry = g.rotation.y, rz = g.rotation.z;
    await tween(0.14, k => { g.position.lerpVectors(a, to, k); g.rotation.y = mix(ry, h.ry ?? ry, k); g.rotation.z = mix(rz, h.rz, k); }, { key: item });
    puzzle.group.attach(g);
    await puzzle.place(item);
    puzzle.busy = false;
    return;
  }
  if (puzzle && !puzzle.solved && puzzle.allows && !puzzle.allows(item) && inStage(g.position, puzzle.clear)) { say(puzzle.refuse(item)); return giveBack(item); }
  if (puzzle && inStage(g.position, puzzle.clear) && (puzzle.solved || !puzzle.allows)) return giveBack(item);
  const crowd = items.some(i => i !== item && ['free', 'busy'].includes(i.state) && i.group.position.distanceTo(g.position) < 0.9);
  if (crowd) return giveBack(item);
  await moveTo(item, g.position.clone().setY(item.model.rest), { arc: 0, time: 0.18 });
  item.state = 'free';
}
function release(e, cancelled) {
  if (second?.id === e.pointerId) { second = null; return; }
  if (press?.id === e.pointerId) {
    const { card, x, y } = press; press = null;
    if (cancelled || Math.hypot(e.clientX - x, e.clientY - y) > 14) return;
    if (card) (card.kind === 'puzzle' ? openPuzzle : openGiven)(card); else select(null);
    return;
  }
  if (drag?.id !== e.pointerId) return;
  const { item, over, mode } = drag; endDrag();
  if (mode === 'move') drop(item, cancelled ? null : over);
}
el.addEventListener('pointerup', e => release(e, false));
el.addEventListener('pointercancel', e => release(e, true));
el.addEventListener('wheel', e => { e.preventDefault(); turn(selected, Math.sign(e.deltaY) * 0.05); }, { passive: false });
el.addEventListener('contextmenu', e => e.preventDefault());

// ── Camera: always fit both rows and the stage, on any screen shape ───────
const rowsWide = Math.max(...cards.map(c => Math.abs(c.group.position.x) + CW / 2 + 0.15));
const cornersFor = LEAST => [V(-rowsWide, 0, GIVEN_Z + CH / 2), V(rowsWide, 0, GIVEN_Z + CH / 2), V(-LEAST, 0.9, -3.2), V(LEAST, 0.9, -3.2), V(0, 2.9, STAGE.z), V(-LEAST, 0, 0), V(LEAST, 0, 0)];
function fit() {
  const w = innerWidth, h = innerHeight, was = narrow;
  narrow = w < h * 0.8;
  if (narrow !== was) items.forEach((it, i) => { it.slot = slotOf(i); if (it.state === 'free') giveBack(it); });
  const corners = cornersFor(narrow ? 3.5 : 4.3);
  renderer.setSize(w, h, false); camera.aspect = w / h; camera.clearViewOffset();
  const tilt = THREE.MathUtils.lerp(62, 43, THREE.MathUtils.smoothstep(w / h, 0.5, 1.3)) * Math.PI / 180;
  const dir = V(0, Math.sin(tilt), Math.cos(tilt)), look = V(0, 0, 0.4);
  const headroom = h < 480 ? 60 : 116, free = 2 * (h - headroom - 14) / h, p = V(0, 0, 0);
  for (let d = 7; d < 45; d += 0.2) {
    camera.position.copy(look).addScaledVector(dir, d); camera.lookAt(look); camera.updateProjectionMatrix(); camera.updateMatrixWorld();
    let wide = 0, lo = 9, hi = -9;
    for (const c of corners) { p.copy(c).project(camera); wide = Math.max(wide, Math.abs(p.x)); lo = Math.min(lo, p.y); hi = Math.max(hi, p.y); }
    if (wide < 0.97 && hi - lo < free) {
      const middle = (h + headroom - 14) / 2, now = ((1 - (lo + hi) / 2) / 2) * h;
      camera.setViewOffset(w, h, 0, now - middle, w, h);
      break;
    }
  }
}
addEventListener('resize', fit);

// ── Every frame ───────────────────────────────────────────────────────────
let last = performance.now(), frames = 0, since = last;
function frame(now) {
  const dt = Math.min((now - last) / 1000, 0.1); last = now;
  runTweens(dt); runBursts(dt);
  if (turning && selected) { turnTime += dt; turn(selected, turning * dt * Math.min(0.25 + turnTime * 0.5, 1.1)); }
  const soft = 1 - Math.exp(-dt * 16);
  for (const { state, goal, group: g } of items) {
    if (state !== 'drag' || !goal) continue;
    g.position.lerp(goal.pos, soft); g.rotation.z = mix(g.rotation.z, goal.rz, soft);
    if (goal.ry !== null) g.rotation.y = mix(g.rotation.y, goal.ry, soft);
  }
  for (const c of cards) { c.lift = mix(c.lift, c.hover ? 0.12 : 0, soft); c.group.position.y = 0.03 + c.lift; }
  active?.puzzle.update(dt, items);
  halo.visible = !!selected && ['free', 'drag'].includes(selected.state);
  if (halo.visible) { halo.position.x = selected.group.position.x; halo.position.z = selected.group.position.z; }
  const t = now / 1000;
  flames.forEach(({ f, light }, i) => { const s = Math.sin(t * 9 + i * 2) * 0.5 + Math.sin(t * 17 + i) * 0.5; light.intensity = 14 + s * 1.2; f.scale.set(1, 2 + s * 0.15, 1); });
  renderer.render(scene, camera);
  frames++;
  if (now - since >= 500) { $('fps').textContent = `${Math.round((frames * 1000) / (now - since))} FPS`; frames = 0; since = now; }
}

if (new URLSearchParams(location.search).has('test')) { // lets the automatic test find things on screen
  const at = v => { const p = v.clone().project(camera); return [(p.x + 1) / 2 * innerWidth, (1 - p.y) / 2 * innerHeight]; };
  window.cardTable = {
    sharp: n => { renderer.setPixelRatio(n); fit(); },
    card: id => at(cards.find(c => c.def.id === id).group.position),
    item: id => { const g = items.find(i => i.def.id === id).grab; return at(g.getWorldPosition(V(0, 0, 0))); },
    zone: () => { const m = active.puzzle.zone.mesh; return at(m.getWorldPosition(V(0, 0, 0))); },
    state: () => ({ active: active?.def.id ?? null, moving, busy: !!active?.puzzle.busy, solved: puzzleCards.filter(c => c.puzzle.solved).map(c => c.def.id), items: Object.fromEntries(items.map(i => [i.def.id, i.state])), up: cards.filter(c => c.up).map(c => c.def.id), message: $('message').textContent }),
  };
}

fit(); say(WELCOME);
// wait for the card font so the drawn titles use it (cards still work without it)
Promise.race([document.fonts?.load("700 40px 'Cinzel'") ?? 0, new Promise(r => setTimeout(r, 1500))]).catch(() => {}).then(() => {
  cards.forEach(c => { const m = c.spin.children[2].children[0].material; m.map.dispose(); m.map = cardFront(c.kind, c.def); });
  for (const k of ['puzzle', 'given']) { const fresh = cardBack(k); cards.filter(c => c.kind === k).forEach(c => { c.spin.children[1].material.map = fresh; }); backs[k].dispose(); }
});
renderer.setAnimationLoop(frame);
