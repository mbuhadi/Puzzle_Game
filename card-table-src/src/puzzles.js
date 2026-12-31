// The three kinds of puzzle. Each maker returns:
//   group    everything that rises from the table (origin = middle of the stage)
//   clear    radius that must stay free of loose givens
//   zone     where a given can be dropped: { mesh, hover() -> pose }
//   place    what happens when a given is dropped there
//   parts    its objects by name, for the asset close-ups
//   update   runs every frame while the puzzle is up;  reset  back to the start
import * as THREE from 'three';
import { mat, brass, mesh, cyl, box, weightBlock } from './models.js';
import { tween, wait, ease, mix } from './tween.js';
import { glow } from './faces.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const hidden = () => new THREE.MeshBasicMaterial({ visible: false });

function base(radius) {
  const group = new THREE.Group();
  mesh(cyl(radius, radius, 0.1, 64), mat('#3b2214', 0.7), 0, 0.03, 0, group);
  const rim = mesh(new THREE.TorusGeometry(radius, 0.05, 10, 80), brass(), 0, 0.07, 0, group);
  rim.rotation.x = Math.PI / 2;
  return group;
}

// ── A chest that opens for one given ──────────────────────────────────────
function chest(def, ctx) {
  const group = base(1.75), box3 = new THREE.Group(), gold = brass(), oak = mat('#8a4f27', 0.7);
  group.add(box3);
  mesh(box(2.2, 0.95, 1.4), oak, 0, 0.56, 0, box3);
  mesh(box(2.0, 0.02, 1.2), mat('#1c0f08', 1), 0, 1.04, 0, box3);
  for (const x of [-0.85, 0.85]) mesh(box(0.2, 0.99, 1.46), gold, x, 0.57, 0, box3);
  const lid = new THREE.Group(); lid.position.set(0, 1.04, -0.7); box3.add(lid);
  const half = (r, len) => new THREE.CylinderGeometry(r, r, len, 32, 1, false, 0, Math.PI);
  const top = mesh(half(0.7, 2.2), oak, 0, 0, 0.7, lid); top.rotation.z = Math.PI / 2; top.scale.x = 0.75;
  mesh(box(2.16, 0.03, 1.36), mat('#2a160b', 1), 0, 0.02, 0.7, lid); // dark lining
  for (const x of [-0.85, 0.85]) {
    const b = mesh(half(0.73, 0.2), gold, x, 0, 0.7, lid); b.rotation.z = Math.PI / 2; b.scale.x = 0.76;
  }
  mesh(box(0.5, 0.56, 0.08), gold, 0, 0.7, 0.72, box3);
  const dark = mat('#160b05', 1);
  mesh(cyl(0.085, 0.085, 0.02, 20), dark, 0, 0.76, 0.765, box3).rotation.x = Math.PI / 2;
  mesh(box(0.07, 0.2, 0.02), dark, 0, 0.63, 0.765, box3);

  const treasure = new THREE.Group(); treasure.position.y = 0.95; box3.add(treasure);
  const coin = cyl(0.13, 0.13, 0.04, 18), shine = mat('#ffc53d', 0.3, 0.7, { emissive: '#c97a10', emissiveIntensity: 0.6 });
  for (let i = 0; i < 26; i++) {
    const c = mesh(coin, shine, Math.sin(i * 2.4) * 0.17 * Math.sqrt(i), 0.22 - i * 0.004, Math.cos(i * 2.4) * 0.09 * Math.sqrt(i), treasure);
    c.rotation.set(Math.sin(i) * 0.5, 0, Math.cos(i * 1.7) * 0.5);
  }
  const gem = mesh(new THREE.OctahedronGeometry(0.3), mat('#ff5a4a', 0.15, 0.1, { emissive: '#c31f12', emissiveIntensity: 0.8, flatShading: true }), 0, 0.3, 0, treasure);
  treasure.visible = false;

  const target = mesh(box(2.7, 2.2, 2), hidden(), 0, 1, 0.15, group);
  target.castShadow = target.receiveShadow = false;
  const p = {
    group, clear: 1.95, parts: { chest: [box3] },
    zone: { mesh: target, hover: () => ({ pos: V(0, 0.76, 1.55), ry: 0, rz: Math.PI / 2 }) },
    async place(item) {
      const g = item.group;
      if (item.def.id === def.needs) {
        await tween(0.35, k => { g.position.z = mix(1.55, 1.12, k); });
        await tween(0.45, k => { g.rotation.z = mix(Math.PI / 2, 0, k); });
        treasure.visible = true;
        ctx.succeed(p);
        tween(1.0, k => { lid.rotation.x = -1.9 * k; }, { e: ease.back });
        tween(1.6, k => { gem.position.y = mix(0.3, 1.35, k); }, { e: ease.out });
      } else {
        ctx.say(`The ${item.def.title} doesn’t fit the lock.`);
        await tween(0.5, k => { box3.rotation.y = Math.sin(k * Math.PI * 4) * 0.06 * (1 - k); }, { e: ease.line });
        ctx.giveBack(item);
      }
    },
    update(dt) { if (p.solved) gem.rotation.y += dt * 1.6; },
    reset() { lid.rotation.x = 0; treasure.visible = false; gem.position.y = 0.3; box3.rotation.y = 0; },
  };
  return p;
}

// ── Light that must be bounced onto a crystal ─────────────────────────────
function beam(def, ctx) {
  const R = 2.42, Y = 0.94, group = base(R), gold = brass();
  const from = { x: -1.9, z: 0.6 }, stand = { x: 1.2, z: 0.6 }, goal = { x: def.crystal[0], z: def.crystal[1] };

  // lantern
  const first = group.children.length;
  mesh(cyl(0.3, 0.38, 0.55), mat('#4a2c18', 0.7), from.x, 0.35, from.z, group);
  mesh(box(0.55, 0.55, 0.55), gold, from.x, Y, from.z, group);
  mesh(cyl(0.05, 0.4, 0.3, 4), gold, from.x, Y + 0.42, from.z, group).rotation.y = Math.PI / 4;
  const lens = mesh(cyl(0.2, 0.2, 0.06, 28), new THREE.MeshBasicMaterial({ color: '#ffe9a8' }), from.x + 0.29, Y, from.z, group);
  lens.rotation.z = Math.PI / 2;
  const lantern = group.children.slice(first);
  // stand for the mirror
  mesh(cyl(0.48, 0.54, 0.08), gold, stand.x, 0.1, stand.z, group);
  const spot = mesh(new THREE.RingGeometry(0.56, 0.64, 48), new THREE.MeshBasicMaterial({ color: '#ffd676', transparent: true }), stand.x, 0.1, stand.z, group);
  spot.rotation.x = -Math.PI / 2; spot.castShadow = false;
  // crystal
  const foot = mesh(cyl(0.2, 0.34, 0.5), mat('#6d6258', 0.9), goal.x, 0.3, goal.z, group);
  const stone = mat('#7fb8d8', 0.15, 0.1, { emissive: '#ffb13b', emissiveIntensity: 0, flatShading: true });
  const crystal = mesh(new THREE.OctahedronGeometry(0.33), stone, goal.x, Y, goal.z, group);
  crystal.scale.y = 1.35;
  const petals = [];
  for (let i = 0; i < 8; i++) {
    const hinge = new THREE.Group(); hinge.position.set(goal.x, 0.58, goal.z); hinge.rotation.y = (i / 8) * Math.PI * 2; group.add(hinge);
    const tilt = new THREE.Group(); hinge.add(tilt);
    const leaf = mesh(new THREE.SphereGeometry(0.3, 16, 10), mat('#ffb25c', 0.5, 0, { emissive: '#e0671c', emissiveIntensity: 0.5 }), 0, 0.42, 0, tilt);
    leaf.scale.set(0.55, 1.4, 0.14);
    hinge.visible = false;
    petals.push({ hinge, tilt });
  }
  // the light itself: up to 4 straight pieces
  const ray = (r, o) => mesh(cyl(r, r, 1, 10), new THREE.MeshBasicMaterial({ color: '#ffdf8a', transparent: true, opacity: o, depthWrite: false, blending: THREE.AdditiveBlending }), 0, 0, 0);
  const pieces = Array.from({ length: 4 }, () => {
    const g = new THREE.Group(); g.add(ray(0.035, 1), ray(0.1, 0.35)); g.children.forEach(c => { c.castShadow = false; });
    group.add(g); return g;
  });
  const flare = new THREE.Sprite(new THREE.SpriteMaterial({ map: glow(), color: '#ffcf70', transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
  group.add(flare);

  function trace(mirrors) {
    let x = from.x + 0.3, z = from.z, dx = 1, dz = 0, last = null, bounced = false;
    const path = [[x, z]];
    for (let i = 0; i < pieces.length; i++) {
      const b = x * dx + z * dz;
      let t = -b + Math.sqrt(Math.max(b * b - (x * x + z * z - R * R), 0)), hit = null;
      for (const m of mirrors) {
        if (m === last) continue;
        const nx = Math.sin(m.yaw), nz = Math.cos(m.yaw), dn = dx * nx + dz * nz;
        if (Math.abs(dn) < 1e-3) continue;
        const s = ((m.x - x) * nx + (m.z - z) * nz) / dn;
        const off = (x + dx * s - m.x) * nz - (z + dz * s - m.z) * nx;
        if (s > 0.01 && s < t && Math.abs(off) < 0.5) { t = s; hit = { m, nx, nz, dn }; }
      }
      const along = (goal.x - x) * dx + (goal.z - z) * dz;
      const miss = Math.abs((goal.x - x) * dz - (goal.z - z) * dx);
      if (along > 0 && along < t && miss < 0.27) { path.push([x + dx * along, z + dz * along]); return { path, hit: true, bounced }; }
      x += dx * t; z += dz * t; path.push([x, z]);
      if (!hit || hit.dn > 0) return { path, hit: false, bounced, near: bounced && along > 0 && miss < 0.8 }; // rim, or a mirror's back
      dx -= 2 * hit.dn * hit.nx; dz -= 2 * hit.dn * hit.nz; last = hit.m; bounced = true;
    }
    return { path, hit: false, bounced };
  }

  const target = mesh(cyl(0.75, 0.75, 1.7, 20), hidden(), stand.x, 0.8, stand.z, group);
  target.castShadow = target.receiveShadow = false;
  let charge = 0, still = 0, lastYaw = null, time = 0;
  const p = {
    group, clear: R + 0.35, parts: { lantern, crystal: [foot, crystal] }, onStand: null,
    // loose things may not sit in here, but a mirror is welcome to try
    allows: item => !!item.model.reflects,
    refuse: item => `Light goes nowhere with the ${item.def.title}.`,
    zone: { mesh: target, hover: () => ({ pos: V(stand.x, 0.35, stand.z), ry: null, rz: 0 }), free: () => !p.onStand },
    async place(item) {
      const g = item.group;
      if (!item.model.reflects) {
        ctx.say(`Light doesn’t bounce off the ${item.def.title}.`);
        await tween(0.4, k => { g.rotation.z = Math.sin(k * Math.PI * 4) * 0.12 * (1 - k); }, { e: ease.line });
        return ctx.giveBack(item);
      }
      p.onStand = item;
      const y0 = g.rotation.y, y1 = -1.05;
      await tween(0.35, k => { g.position.y = mix(0.35, 0.14, k); g.rotation.y = mix(y0, y1, k); });
      item.state = 'placed'; lastYaw = null; still = 9;
      ctx.say('Drag sideways on the mirror to turn it.');
    },
    remove() { p.onStand = null; },
    update(dt, items) {
      time += dt;
      const inv = group.position;
      const mirrors = items.filter(i => i.model.reflects && i.state !== 'hidden' && i.state !== 'busy').map(i => {
        const on = i.group.parent === group, q = i.group.position;
        return { x: on ? q.x : q.x - inv.x, z: on ? q.z : q.z - inv.z, yaw: i.group.rotation.y, item: i };
      });
      const r = trace(mirrors);
      pieces.forEach((g, i) => {
        const a = r.path[i], b = r.path[i + 1];
        g.visible = !!b; if (!b) return;
        const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
        g.position.set((a[0] + b[0]) / 2, Y, (a[1] + b[1]) / 2);
        g.scale.set(1, Math.max(len, 0.001), 1);
        g.quaternion.setFromUnitVectors(V(0, 1, 0), V((b[0] - a[0]) / (len || 1), 0, (b[1] - a[1]) / (len || 1)));
      });
      const end = r.path.at(-1); flare.position.set(end[0], Y, end[1]);
      flare.scale.setScalar((r.hit ? 1.1 + charge : 0.55) + Math.sin(time * 9) * 0.04);
      spot.visible = !p.onStand; spot.material.opacity = 0.55 + Math.sin(time * 3) * 0.35;
      if (p.solved) { crystal.rotation.y += dt * 1.5; return; }

      charge = Math.max(0, Math.min(1, charge + (r.hit ? dt / 0.6 : -dt * 2)));
      stone.emissiveIntensity = charge * 1.6;
      const user = mirrors.find(m => m.item.state !== 'drag');
      if (charge === 1 && user) {
        p.onStand = null; ctx.seat(user.item, p); ctx.succeed(p);
        petals.forEach(({ hinge, tilt }, i) => {
          hinge.visible = true;
          wait(0.05 * i).then(() => tween(1.1, k => { tilt.scale.setScalar(Math.max(k, 0.01)); tilt.rotation.x = 1.15 * k; }, { e: ease.back }));
          tilt.scale.setScalar(0.01);
        });
        const y0 = crystal.position.y;
        tween(1.4, k => { crystal.position.y = y0 + 0.45 * k; }, { e: ease.out });
        return;
      }
      // once the player stops turning, say how close they are
      if (p.onStand && p.onStand.state === 'placed') {
        const yaw = p.onStand.group.rotation.y;
        if (yaw !== lastYaw) { if (lastYaw !== null) still = 0; lastYaw = yaw; }
        else if (still < 1) { still += dt; if (still >= 1 && !r.hit) ctx.say(r.near ? 'So close! Just a tiny turn more.' : 'The light misses the crystal. Keep turning the mirror.'); }
      }
    },
    reset() {
      charge = 0; still = 0; lastYaw = null; p.onStand = null; stone.emissiveIntensity = 0;
      crystal.position.y = Y; crystal.rotation.y = 0; petals.forEach(q => { q.hinge.visible = false; });
    },
  };
  return p;
}

// ── A scale where both sides must weigh the same ──────────────────────────
function scale(def, ctx) {
  const group = base(2.0), first = group.children.length, gold = brass(), ARM = 1.35, DROP = 1.2, TOP = 2.15;
  mesh(cyl(0.42, 0.6, 0.16), gold, 0, 0.15, 0, group);
  mesh(cyl(0.07, 0.1, TOP, 20), gold, 0, TOP / 2 + 0.1, 0, group);
  const jewel = mesh(new THREE.OctahedronGeometry(0.17), mat('#ffb02e', 0.2, 0.1, { emissive: '#ff8a00', emissiveIntensity: 0.15, flatShading: true }), 0, TOP + 0.38, 0, group);
  const arm = new THREE.Group(); arm.position.y = TOP; group.add(arm);
  mesh(box(ARM * 2 + 0.1, 0.09, 0.12), gold, 0, 0, 0, arm);
  mesh(new THREE.SphereGeometry(0.13, 20, 14), gold, 0, 0, 0, arm);
  const pans = [-1, 1].map(s => {
    const pan = new THREE.Group(); pan.position.x = s * ARM; arm.add(pan);
    mesh(cyl(0.64, 0.5, 0.09, 40), gold, 0, -DROP, 0, pan);
    for (let i = 0; i < 3; i++) {
      const a = (i / 3) * Math.PI * 2 + Math.PI / 6 + Math.PI, x = Math.cos(a) * 0.6, z = Math.sin(a) * 0.6;
      const cord = mesh(cyl(0.012, 0.012, Math.hypot(0.6, DROP), 6), gold, x / 2, -DROP / 2, z / 2, pan);
      cord.quaternion.setFromUnitVectors(V(0, 1, 0), V(-x, DROP, -z).normalize());
    }
    return pan;
  });
  def.leftSide.forEach((v, i, all) => {
    const b = weightBlock(v, '#8d8578', 0.05), a = (i / all.length) * Math.PI * 2 + Math.PI / 6, r = all.length > 1 ? 0.3 : 0;
    b.scale.setScalar(0.62 * Math.cbrt(v)); b.position.set(Math.cos(a) * r, -DROP + 0.045, Math.sin(a) * r); pans[0].add(b);
  });
  const left = def.leftSide.reduce((a, b) => a + b, 0);
  const lean = right => THREE.MathUtils.clamp((left - right) * 0.17, -0.33, 0.33);
  let right = 0, angle = lean(0), speed = 0;
  const whole = group.children.slice(first);
  const target = mesh(box(4.2, 3, 1.8), hidden(), 0, 1.4, 0, group);
  target.castShadow = target.receiveShadow = false;
  const p = {
    group, clear: 2.2, parts: { scale: whole },
    zone: { mesh: target, hover: () => ({ pos: V(Math.cos(angle) * ARM, TOP + Math.sin(angle) * ARM - DROP + 0.45, 0), ry: 0, rz: 0 }) },
    async place(item) {
      const g = item.group, fit = item.model.reflects ? 0.6 : 0.85;
      pans[1].attach(g);
      const a = g.position.clone(), b = V(0, -DROP + 0.05 + item.model.rest, 0);
      await tween(0.3, k => { g.position.lerpVectors(a, b, k); g.scale.setScalar(mix(1, fit, k)); });
      right = item.def.weight ?? 1; speed -= 0.5;
      await wait(1.7);
      if (right === left) {
        ctx.succeed(p);
        tween(1.4, k => { jewel.position.y = TOP + 0.38 + 0.35 * k; jewel.scale.setScalar(1 + k * 0.7); jewel.material.emissiveIntensity = 0.15 + k * 1.4; }, { e: ease.back });
      } else {
        ctx.say(right > left ? `The ${item.def.title} is too heavy.` : `The ${item.def.title} is too light.`);
        await wait(0.7);
        right = 0; ctx.giveBack(item);
      }
    },
    update(dt) {
      for (let i = 0; i < 4; i++) { speed += ((lean(right) - angle) * 38 - speed * 4.2) * (dt / 4); angle += speed * (dt / 4); }
      arm.rotation.z = angle; pans.forEach(q => { q.rotation.z = -angle; });
      if (p.solved) jewel.rotation.y += dt * 2;
    },
    reset() {
      right = 0; angle = lean(0); speed = 0; jewel.position.y = TOP + 0.38; jewel.scale.setScalar(1); jewel.material.emissiveIntensity = 0.15;
      p.update(0);
    },
  };
  return p;
}

const makers = { chest, beam, scale };
export function makePuzzle(def, ctx) {
  if (!makers[def.type]) throw new Error(`Unknown puzzle type "${def.type}" in cards.js`);
  const p = makers[def.type](def, ctx);
  p.def = def; p.solved = false; p.update(0, []);
  return p;
}
