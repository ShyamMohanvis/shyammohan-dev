import { CanvasTexture, NoColorSpace, RepeatWrapping, SRGBColorSpace } from 'three';
import { mulberry32 } from '../lib/world';

// Procedural PBR surface maps (no downloads, a few KB of canvas each): a neutral albedo pattern that modulates the
// material colour, a roughness map (what makes a floor look worn, polished or dusty) and a bump map. Generated once
// per kind and shared; `surfaceMaps` hands out per-mesh clones whose repeat matches the mesh size in metres.
const SIZE = 256;
const cache = new Map();

function canvasMap(draw, srgb) {
  const c = document.createElement('canvas');
  c.width = c.height = SIZE;
  const g = c.getContext('2d');
  draw(g, SIZE);
  const t = new CanvasTexture(c);
  t.colorSpace = srgb ? SRGBColorSpace : NoColorSpace;
  t.wrapS = t.wrapT = RepeatWrapping;
  t.anisotropy = 4;
  return t;
}

const grey = (v) => {
  const n = Math.round(Math.min(255, Math.max(0, v * 255)));
  return `rgb(${n},${n},${n})`;
};

function speckle(g, rng, count, rMin, rMax, light, dark, alpha = 0.5) {
  for (let i = 0; i < count; i++) {
    const x = rng() * SIZE;
    const y = rng() * SIZE;
    const r = rMin + rng() * (rMax - rMin);
    g.fillStyle = rng() < 0.5 ? grey(light + rng() * 0.1) : grey(dark - rng() * 0.1);
    g.globalAlpha = alpha * (0.4 + rng() * 0.6);
    for (const ox of [-SIZE, 0, SIZE]) {
      for (const oy of [-SIZE, 0, SIZE]) {
        if (x + ox + r < 0 || x + ox - r > SIZE || y + oy + r < 0 || y + oy - r > SIZE) continue;
        g.beginPath();
        g.arc(x + ox, y + oy, r, 0, Math.PI * 2);
        g.fill();
      }
    }
  }
  g.globalAlpha = 1;
}

const KINDS = {
  // oak planks, 8 across, with grain and dark seams
  wood: {
    albedo: (g, S) => {
      const rng = mulberry32(21);
      g.fillStyle = grey(0.86);
      g.fillRect(0, 0, S, S);
      const pw = S / 8;
      for (let i = 0; i < 8; i++) {
        g.fillStyle = grey(0.74 + rng() * 0.22);
        g.fillRect(i * pw, 0, pw, S);
        for (let k = 0; k < 26; k++) {
          g.strokeStyle = grey(rng() < 0.5 ? 0.62 : 0.97);
          g.globalAlpha = 0.12 + rng() * 0.16;
          g.lineWidth = 0.6 + rng() * 1.2;
          const x = i * pw + rng() * pw;
          g.beginPath();
          g.moveTo(x, 0);
          g.bezierCurveTo(x + (rng() - 0.5) * 6, S * 0.33, x + (rng() - 0.5) * 6, S * 0.66, x + (rng() - 0.5) * 4, S);
          g.stroke();
        }
        g.globalAlpha = 1;
        g.fillStyle = grey(0.38);
        g.fillRect(i * pw, 0, 1.6, S);
      }
    },
    rough: (g, S) => {
      const rng = mulberry32(22);
      g.fillStyle = grey(0.55);
      g.fillRect(0, 0, S, S);
      for (let i = 0; i < 8; i++) {
        g.fillStyle = grey(0.42 + rng() * 0.2);
        g.globalAlpha = 0.7;
        g.fillRect((i * S) / 8, 0, S / 8, S);
      }
      g.globalAlpha = 1;
      speckle(g, rng, 300, 0.5, 1.6, 0.7, 0.4, 0.25);
    },
    bump: (g, S) => {
      g.fillStyle = grey(0.6);
      g.fillRect(0, 0, S, S);
      for (let i = 0; i < 8; i++) {
        g.fillStyle = grey(0.15);
        g.fillRect((i * S) / 8, 0, 1.8, S);
      }
      speckle(g, mulberry32(23), 240, 0.4, 1.2, 0.8, 0.45, 0.25);
    },
  },
  concrete: {
    albedo: (g, S) => {
      const rng = mulberry32(31);
      g.fillStyle = grey(0.82);
      g.fillRect(0, 0, S, S);
      speckle(g, rng, 90, 14, 46, 0.9, 0.7, 0.07);
      speckle(g, rng, 900, 0.5, 2.2, 0.95, 0.6, 0.28);
    },
    rough: (g, S) => {
      g.fillStyle = grey(0.86);
      g.fillRect(0, 0, S, S);
      speckle(g, mulberry32(32), 120, 10, 38, 0.95, 0.7, 0.1);
      speckle(g, mulberry32(33), 500, 0.5, 1.8, 0.95, 0.7, 0.2);
    },
    bump: (g, S) => {
      g.fillStyle = grey(0.5);
      g.fillRect(0, 0, S, S);
      speckle(g, mulberry32(34), 1100, 0.5, 2.4, 0.75, 0.25, 0.5);
    },
  },
  asphalt: {
    albedo: (g, S) => {
      const rng = mulberry32(41);
      g.fillStyle = grey(0.6);
      g.fillRect(0, 0, S, S);
      speckle(g, rng, 60, 20, 60, 0.7, 0.5, 0.1);
      speckle(g, rng, 2600, 0.4, 1.5, 0.95, 0.3, 0.55);
    },
    rough: (g, S) => {
      g.fillStyle = grey(0.9);
      g.fillRect(0, 0, S, S);
      speckle(g, mulberry32(42), 900, 0.6, 2.4, 0.7, 0.8, 0.2);
    },
    bump: (g, S) => {
      g.fillStyle = grey(0.5);
      g.fillRect(0, 0, S, S);
      speckle(g, mulberry32(43), 2600, 0.5, 1.8, 0.85, 0.2, 0.6);
    },
  },
  carpet: {
    albedo: (g, S) => {
      g.fillStyle = grey(0.85);
      g.fillRect(0, 0, S, S);
      speckle(g, mulberry32(51), 4200, 0.4, 1.0, 0.95, 0.62, 0.35);
    },
    rough: (g, S) => {
      g.fillStyle = grey(0.97);
      g.fillRect(0, 0, S, S);
    },
    bump: (g, S) => {
      g.fillStyle = grey(0.5);
      g.fillRect(0, 0, S, S);
      speckle(g, mulberry32(52), 5200, 0.4, 1.0, 0.8, 0.2, 0.5);
    },
  },
  // polished stone with soft veining
  marble: {
    albedo: (g, S) => {
      const rng = mulberry32(61);
      g.fillStyle = grey(0.93);
      g.fillRect(0, 0, S, S);
      speckle(g, rng, 40, 24, 70, 0.96, 0.82, 0.1);
      for (let v = 0; v < 9; v++) {
        g.strokeStyle = grey(0.55 + rng() * 0.2);
        g.globalAlpha = 0.18 + rng() * 0.2;
        g.lineWidth = 0.6 + rng() * 1.8;
        g.beginPath();
        let x = rng() * S;
        let y = 0;
        g.moveTo(x, y);
        while (y < S) {
          x += (rng() - 0.5) * 34;
          y += 8 + rng() * 18;
          g.lineTo(x, y);
        }
        g.stroke();
      }
      g.globalAlpha = 1;
    },
    rough: (g, S) => {
      g.fillStyle = grey(0.28);
      g.fillRect(0, 0, S, S);
      speckle(g, mulberry32(62), 60, 14, 50, 0.5, 0.15, 0.25);
    },
    bump: (g, S) => {
      g.fillStyle = grey(0.5);
      g.fillRect(0, 0, S, S);
      speckle(g, mulberry32(63), 300, 0.5, 1.2, 0.6, 0.4, 0.15);
    },
  },
  terrazzo: {
    albedo: (g, S) => {
      const rng = mulberry32(71);
      g.fillStyle = grey(0.95);
      g.fillRect(0, 0, S, S);
      for (let i = 0; i < 420; i++) {
        g.fillStyle = grey(0.55 + rng() * 0.4);
        g.globalAlpha = 0.5 + rng() * 0.4;
        g.beginPath();
        g.ellipse(rng() * S, rng() * S, 1 + rng() * 3.4, 0.8 + rng() * 2.4, rng() * 3, 0, Math.PI * 2);
        g.fill();
      }
      g.globalAlpha = 1;
    },
    rough: (g, S) => {
      g.fillStyle = grey(0.3);
      g.fillRect(0, 0, S, S);
      speckle(g, mulberry32(72), 200, 1, 3, 0.55, 0.2, 0.3);
    },
    bump: (g, S) => {
      g.fillStyle = grey(0.5);
      g.fillRect(0, 0, S, S);
      speckle(g, mulberry32(73), 200, 0.6, 1.4, 0.6, 0.4, 0.2);
    },
  },
  // dark lacquered stage: faint brushed streaks and seams
  stage: {
    albedo: (g, S) => {
      const rng = mulberry32(81);
      g.fillStyle = grey(0.9);
      g.fillRect(0, 0, S, S);
      for (let i = 0; i < 140; i++) {
        g.strokeStyle = grey(rng() < 0.5 ? 0.72 : 1);
        g.globalAlpha = 0.1;
        g.lineWidth = 1;
        const y = rng() * S;
        g.beginPath();
        g.moveTo(0, y);
        g.lineTo(S, y + (rng() - 0.5) * 6);
        g.stroke();
      }
      g.globalAlpha = 1;
      g.fillStyle = grey(0.55);
      g.fillRect(0, S / 2 - 0.8, S, 1.6);
      g.fillRect(S / 2 - 0.8, 0, 1.6, S);
    },
    rough: (g, S) => {
      g.fillStyle = grey(0.34);
      g.fillRect(0, 0, S, S);
      speckle(g, mulberry32(82), 500, 0.5, 2, 0.5, 0.2, 0.22);
    },
    bump: (g, S) => {
      g.fillStyle = grey(0.5);
      g.fillRect(0, 0, S, S);
      g.fillStyle = grey(0.2);
      g.fillRect(0, S / 2 - 0.8, S, 1.6);
      g.fillRect(S / 2 - 0.8, 0, 1.6, S);
    },
  },
};

export function surfaceMaps(kind, width, depth, tile = 2) {
  const def = KINDS[kind];
  if (!def) return {};
  let base = cache.get(kind);
  if (!base) {
    base = { map: canvasMap(def.albedo, true), roughnessMap: canvasMap(def.rough, false), bumpMap: canvasMap(def.bump, false) };
    cache.set(kind, base);
  }
  const out = {};
  for (const k of Object.keys(base)) {
    const t = base[k].clone();
    t.repeat.set(Math.max(1, width / tile), Math.max(1, depth / tile));
    out[k] = t;
  }
  return out;
}

// Mean value of each kind's roughness map, so a material's `roughness` prop keeps meaning "average roughness".
const MEAN = { wood: 0.5, concrete: 0.86, asphalt: 0.9, carpet: 0.97, marble: 0.28, terrazzo: 0.3, stage: 0.34 };
export const surfaceMean = (kind) => MEAN[kind] ?? 1;
