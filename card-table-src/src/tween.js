// Tiny animation helper. A new tween with the same key replaces the old one,
// and clearTweens() drops everything (used by Reset).
const live = new Map();
let auto = 0;
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

export const ease = {
  inOut: t => (t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2),
  out: t => 1 - (1 - t) ** 3,
  back: t => 1 + 2.2 * (t - 1) ** 3 + 1.2 * (t - 1) ** 2,
  line: t => t,
};

export function tween(seconds, step, { e = ease.inOut, key = ++auto } = {}) {
  return new Promise(done => {
    live.set(key, { t: 0, d: calm ? seconds * 0.35 : seconds, step, e, done });
    step(0);
  });
}
export const wait = s => tween(s, () => {});
export const clearTweens = () => live.clear();
export function runTweens(dt) {
  for (const [key, w] of [...live]) {
    if (live.get(key) !== w) continue;
    w.t += dt;
    const k = Math.min(w.t / w.d, 1);
    w.step(w.e(k));
    if (k === 1) { if (live.get(key) === w) live.delete(key); w.done(); }
  }
}
export const mix = (a, b, t) => a + (b - a) * t;
