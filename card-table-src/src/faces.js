// Pictures drawn on canvases: card fronts and backs, wood, number labels.
import * as THREE from 'three';

let sharp = 4;
export const setSharpness = n => { sharp = n; };

function paint(w, h, draw) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = sharp;
  return t;
}

const W = 400, H = 560;
const FONT = "'Cinzel', Georgia, serif";
const kinds = {
  puzzle: { bg: '#74202a', deep: '#4d1119', word: 'PUZZLE' },
  given: { bg: '#1d5a57', deep: '#0f3937', word: 'GIVEN' },
};

function diamond(g, x, y, rx, ry) {
  g.beginPath(); g.moveTo(x, y - ry); g.lineTo(x + rx, y); g.lineTo(x, y + ry); g.lineTo(x - rx, y); g.closePath();
}

export const cardBack = kind => paint(W, H, g => {
  const k = kinds[kind];
  g.fillStyle = k.bg; g.fillRect(0, 0, W, H);
  g.save(); g.beginPath(); g.rect(34, 34, W - 68, H - 68); g.clip();
  g.fillStyle = k.deep; g.fillRect(0, 0, W, H);
  g.strokeStyle = k.bg; g.lineWidth = 7;
  for (let i = -H; i < W + H; i += 34) {
    g.beginPath(); g.moveTo(i, 0); g.lineTo(i + H, H); g.stroke();
    g.beginPath(); g.moveTo(i, 0); g.lineTo(i - H, H); g.stroke();
  }
  g.restore();
  g.strokeStyle = '#e0b354'; g.lineWidth = 6; g.strokeRect(34, 34, W - 68, H - 68);
  g.fillStyle = k.deep; diamond(g, W / 2, H / 2, 150, 168); g.fill(); g.stroke();
  g.fillStyle = '#f2cd7c'; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.font = `700 46px ${FONT}`; g.fillText(k.word, W / 2, H / 2);
  g.lineWidth = 5;
  for (const s of [-1, 1]) { diamond(g, W / 2, H / 2 + s * 74, 15, 20); g.fill(); }
});

const symbols = {
  chest(g) {
    g.strokeRect(-95, -10, 190, 95);
    g.beginPath(); g.moveTo(-95, -10); g.bezierCurveTo(-95, -95, 95, -95, 95, -10); g.stroke();
    g.beginPath(); g.arc(0, 22, 15, 0, 7); g.fill(); g.fillRect(-6, 24, 12, 36);
  },
  beam(g) {
    g.beginPath(); g.moveTo(-105, 60); g.lineTo(55, 60); g.lineTo(-25, -50); g.stroke();
    g.save(); g.translate(62, 66); g.rotate(-0.95); g.fillRect(-60, -6, 120, 14); g.restore();
    diamond(g, -38, -72, 24, 32); g.fill();
  },
  scale(g) {
    g.scale(0.8, 0.8);
    g.beginPath(); g.moveTo(0, -80); g.lineTo(0, 80); g.moveTo(-50, 82); g.lineTo(50, 82);
    g.moveTo(-95, -30); g.lineTo(95, -72); g.stroke();
    for (const [x, y] of [[-95, -30], [95, -72]]) {
      g.beginPath(); g.moveTo(x - 38, y + 68); g.lineTo(x, y); g.lineTo(x + 38, y + 68); g.stroke();
      g.beginPath(); g.arc(x, y + 68, 38, 0, Math.PI); g.fill();
    }
  },
  key(g) {
    g.save(); g.rotate(-0.6);
    g.beginPath(); g.arc(-62, 0, 34, 0, 7); g.moveTo(-28, 0); g.lineTo(100, 0);
    g.moveTo(62, 0); g.lineTo(62, 34); g.moveTo(92, 0); g.lineTo(92, 40); g.stroke(); g.restore();
  },
  mirror(g) {
    g.beginPath(); g.arc(0, -25, 64, 0, 7); g.moveTo(0, 40); g.lineTo(0, 88); g.moveTo(-42, 90); g.lineTo(42, 90); g.stroke();
    g.lineWidth = 8; g.beginPath(); g.moveTo(-32, -12); g.lineTo(10, -58); g.moveTo(-12, 8); g.lineTo(34, -42); g.stroke();
  },
  weight(g, d) {
    g.beginPath(); g.moveTo(-52, -40); g.lineTo(52, -40); g.lineTo(82, 88); g.lineTo(-82, 88); g.closePath(); g.fill();
    g.beginPath(); g.arc(0, -62, 24, 0, 7); g.stroke();
    g.fillStyle = '#f3e6c6'; g.font = `700 92px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(d.weight, 0, 30);
  },
};

export const cardFront = (kind, def) => paint(W, H, g => {
  const k = kinds[kind];
  g.fillStyle = '#f3e6c6'; g.fillRect(0, 0, W, H);
  g.strokeStyle = k.bg; g.lineWidth = 12; g.strokeRect(24, 24, W - 48, H - 48);
  g.lineWidth = 3; g.strokeRect(40, 40, W - 80, H - 80);
  g.save(); g.translate(W / 2, 225); g.scale(1.25, 1.25);
  g.strokeStyle = g.fillStyle = k.deep; g.lineWidth = 13; g.lineCap = g.lineJoin = 'round';
  symbols[def.type || def.model](g, def); g.restore();
  g.fillStyle = k.deep; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `700 45px ${FONT}`;
  const lines = ['']; // wrap the title
  for (const w of def.title.split(' ')) {
    const next = (lines.at(-1) + ' ' + w).trim();
    if (g.measureText(next).width > W - 90 && lines.at(-1)) lines.push(w); else lines[lines.length - 1] = next;
  }
  lines.forEach((l, i) => g.fillText(l, W / 2, 445 + (i - (lines.length - 1) / 2) * 54, W - 90));
});

export const label = (text, bg, ink) => paint(128, 128, g => {
  g.fillStyle = bg; g.beginPath(); g.arc(64, 64, 62, 0, 7); g.fill();
  g.fillStyle = ink; g.font = `700 92px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, 64, 69);
});

export const wood = (base, dark, planks) => {
  let seed = 7;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  return paint(1024, 1024, (g, w, h) => {
    const ph = h / planks;
    for (let p = 0; p < planks; p++) {
      g.fillStyle = base; g.fillRect(0, p * ph, w, ph);
      g.fillStyle = `rgba(0,0,0,${rnd() * 0.22})`; g.fillRect(0, p * ph, w, ph);
      g.strokeStyle = dark;
      for (let i = 0; i < 260 / planks; i++) {
        const y = p * ph + rnd() * ph, a = rnd() * 7;
        g.globalAlpha = 0.08 + rnd() * 0.22; g.lineWidth = 1 + rnd() * 2.5;
        g.beginPath(); g.moveTo(0, y); g.bezierCurveTo(w * 0.3, y + a, w * 0.6, y - a, w, y); g.stroke();
      }
      g.globalAlpha = 0.75; g.fillStyle = '#150b05'; g.fillRect(0, p * ph, w, 4); g.globalAlpha = 1;
    }
  });
};

export const check = () => paint(128, 128, g => {
  g.fillStyle = '#f0b93a'; g.beginPath(); g.arc(64, 64, 62, 0, 7); g.fill();
  g.strokeStyle = '#8a5a10'; g.lineWidth = 5; g.beginPath(); g.arc(64, 64, 52, 0, 7); g.stroke();
  g.strokeStyle = '#4d2c06'; g.lineWidth = 14; g.lineCap = g.lineJoin = 'round';
  g.beginPath(); g.moveTo(38, 66); g.lineTo(57, 86); g.lineTo(92, 44); g.stroke();
});

export const glow = () => paint(64, 64, g => {
  const r = g.createRadialGradient(32, 32, 0, 32, 32, 32);
  r.addColorStop(0, '#fff'); r.addColorStop(0.3, 'rgba(255,255,255,.6)'); r.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = r; g.fillRect(0, 0, 64, 64);
});
