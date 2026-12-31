// Shows one 3D object up close. puzzle-test.html loads this the first time an
// asset is clicked:  const stop = show('key', canvas)
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { puzzles, givens } from './cards.js';
import { cardBack } from './faces.js';
import { makeModel, candle, mat, mesh, box } from './models.js';
import { makePuzzle } from './puzzles.js';

const part = (type, name) => {
  const g = new THREE.Group();
  g.add(...makePuzzle(puzzles.find(p => p.type === type), {}).parts[name]);
  return g;
};
const given = (id, x = 0, y = 0, z = 0) => {
  const g = makeModel(givens.find(d => d.id === id)).group;
  g.rotation.set(x, y, z, 'ZYX');
  return g;
};
const card = kind => {
  const g = new THREE.Group(), edge = mat('#e9d9b4', 0.8), side = () => mat('#fff', 0.6, 0, { map: cardBack(kind) });
  mesh(box(1.3, 1.82, 0.05), [edge, edge, edge, edge, side(), side()], 0, 0, 0, g);
  return g;
};
const makers = {
  chest: () => part('chest', 'chest'),
  scale: () => part('scale', 'scale'),
  lantern: () => part('beam', 'lantern'),
  crystal: () => part('beam', 'crystal'),
  key: () => given('key', 1.1, 0, -0.7),
  mirror: () => given('mirror'),
  weight3: () => given('weight3'),
  weight4: () => given('weight4'),
  'puzzle-card': () => card('puzzle'),
  'given-card': () => card('given'),
  candle: () => candle().group,
};

let kit;
function setUp(canvas) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.2;
  const scene = new THREE.Scene();
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.45;
  scene.add(new THREE.HemisphereLight('#ffe6c4', '#5a3a20', 1.3));
  const camera = new THREE.PerspectiveCamera(30, 1, 0.05, 100);
  const lamp = new THREE.DirectionalLight('#ffdcae', 2.6); lamp.position.set(-3, 5, 5);
  camera.add(lamp); scene.add(camera); // the light follows you, so no side is ever dark
  const controls = new OrbitControls(camera, canvas);
  controls.enablePan = false; controls.enableDamping = true; controls.autoRotateSpeed = 1.6;
  controls.addEventListener('start', () => { controls.autoRotate = false; });
  return { canvas, renderer, scene, camera, controls };
}

export function show(name, canvas) {
  if (!makers[name]) throw new Error(`No 3D object called "${name}"`);
  kit ??= setUp(canvas);
  const { renderer, scene, camera, controls } = kit;
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

  const holder = new THREE.Group(), thing = makers[name](), bounds = new THREE.Box3();
  holder.add(thing); holder.updateMatrixWorld(true);
  thing.traverse(m => { if (m.isMesh && m.material.visible !== false) bounds.expandByObject(m); });
  const size = bounds.getSize(new THREE.Vector3()).length() / 2;
  thing.position.sub(bounds.getCenter(new THREE.Vector3()));
  scene.add(holder);

  const fit = () => {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix();
  };
  fit();
  const far = size / Math.sin((camera.fov / 2) * Math.PI / 180) / Math.min(camera.aspect, 1);
  controls.minDistance = far * 0.4; controls.maxDistance = far * 1.6;
  controls.target.set(0, 0, 0); controls.autoRotate = !calm;
  camera.position.set(0.45, 0.4, 1).normalize().multiplyScalar(far);
  controls.update();

  const start = performance.now(); let last = start;
  renderer.setAnimationLoop(now => {
    const t = calm ? 1 : Math.min(Math.max(now - start, 0) / 450, 1);
    holder.scale.setScalar(0.35 + 0.65 * (1 - (1 - t) ** 3)); // comes toward you
    controls.update(Math.min((now - last) / 1000, 0.1)); last = now;
    renderer.render(scene, camera);
  });
  const watch = new ResizeObserver(fit); watch.observe(canvas);
  if (new URLSearchParams(location.search).has('test')) window.inspecting = { name, angle: () => controls.getAzimuthalAngle(), distance: () => controls.getDistance(), far };

  return () => {
    watch.disconnect(); renderer.setAnimationLoop(null); scene.remove(holder);
    holder.traverse(m => { if (!m.isMesh) return; m.geometry.dispose(); [m.material].flat().forEach(x => { x.map?.dispose(); x.dispose(); }); });
    renderer.clear();
  };
}
