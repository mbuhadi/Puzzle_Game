// The 3D objects that given cards produce, made from simple shapes.
// Every model stands on y = 0 of its own group and faces the player (+z).
import * as THREE from 'three';
import { label } from './faces.js';

export const mat = (color, roughness = 0.75, metalness = 0, more = {}) =>
  new THREE.MeshStandardMaterial({ color, roughness, metalness, ...more });
export const brass = () => mat('#d29a3a', 0.3, 0.85);
export function mesh(geo, material, x = 0, y = 0, z = 0, parent) {
  const m = new THREE.Mesh(geo, material);
  m.position.set(x, y, z);
  m.castShadow = m.receiveShadow = true;
  parent?.add(m);
  return m;
}
export const cyl = (top, bottom, h, n = 32) => new THREE.CylinderGeometry(top, bottom, h, n);
export const box = (x, y, z) => new THREE.BoxGeometry(x, y, z);

export function weightBlock(value, color, metalness = 0.6) {
  const g = new THREE.Group();
  const body = mesh(cyl(0.3, 0.46, 0.66, 4), mat(color, 0.45, metalness, { flatShading: true }), 0, 0.33, 0, g);
  body.rotation.y = Math.PI / 4;
  const face = mesh(new THREE.CircleGeometry(0.19, 32),
    new THREE.MeshStandardMaterial({ map: label(value, '#f3e6c6', '#33200f'), roughness: 0.8 }), 0, 0.31, 0.284, g);
  face.rotation.x = -0.17; face.castShadow = false;
  return g;
}

const makers = {
  weight(def) {
    const g = new THREE.Group();
    const block = weightBlock(def.weight, def.color);
    mesh(new THREE.TorusGeometry(0.14, 0.04, 10, 24), mat(def.color, 0.4, 0.6), 0, 0.76, 0, block);
    block.scale.setScalar(Math.cbrt(def.weight / 3) * 1.1);
    g.add(block);
    return { group: g, rest: 0, grab: [0.45, 0.65] };
  },
  key() {
    const g = new THREE.Group(), m = brass();
    const bow = mesh(new THREE.TorusGeometry(0.22, 0.065, 12, 28), m, 0, 0, 0.42, g);
    bow.rotation.x = Math.PI / 2;
    mesh(cyl(0.055, 0.055, 0.8, 16), m, 0, 0, -0.18, g).rotation.x = Math.PI / 2;
    mesh(new THREE.SphereGeometry(0.085, 16, 12), m, 0, 0, 0.17, g);
    mesh(box(0.2, 0.06, 0.09), m, 0.12, 0, -0.52, g);
    mesh(box(0.15, 0.06, 0.09), m, 0.1, 0, -0.35, g);
    return { group: g, rest: 0.08, grab: [0, 0.62] };
  },
  mirror() {
    const g = new THREE.Group(), m = brass();
    mesh(cyl(0.3, 0.38, 0.1), m, 0, 0.05, 0, g);
    mesh(cyl(0.05, 0.05, 0.3, 12), m, 0, 0.24, 0, g);
    mesh(new THREE.TorusGeometry(0.5, 0.055, 12, 40), m, 0, 0.86, 0, g);
    const back = mesh(cyl(0.49, 0.49, 0.04, 40), mat('#6d4a1c', 0.6, 0.4), 0, 0.86, -0.03, g);
    back.rotation.x = Math.PI / 2;
    const glass = mesh(new THREE.CircleGeometry(0.47, 40), mat('#dff1f7', 0.06, 1, { emissive: '#5f7f8c', emissiveIntensity: 0.35 }), 0, 0.86, 0.01, g);
    glass.castShadow = false;
    return { group: g, rest: 0, grab: [0.7, 0.75], reflects: true };
  },
};

export function candle() {
  const group = new THREE.Group();
  mesh(cyl(0.5, 0.6, 0.12), brass(), 0, 0.06, 0, group);
  mesh(cyl(0.24, 0.26, 1.1), mat('#f1dfb8', 0.6, 0, { emissive: '#d98a3a', emissiveIntensity: 0.25 }), 0, 0.65, 0, group);
  const flame = new THREE.Mesh(new THREE.SphereGeometry(0.1, 14, 12), new THREE.MeshBasicMaterial({ color: '#ffc558', toneMapped: false }));
  flame.position.y = 1.4; flame.scale.y = 2; group.add(flame);
  return { group, flame };
}

export const makeModel = def => makers[def.model](def);
