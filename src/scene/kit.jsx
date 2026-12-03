import { useEffect, useMemo } from 'react';
import {
  BoxGeometry,
  CanvasTexture,
  Color,
  CylinderGeometry,
  DoubleSide,
  NoColorSpace,
  RepeatWrapping,
  SphereGeometry,
  SRGBColorSpace,
} from 'three';
import { mergeBufferGeometries } from 'three-stdlib';
import { mulberry32 } from '../lib/world';
import { story } from '../lib/store';
import { surfaceMaps, surfaceMean } from './surfaces';

// ---- textures --------------------------------------------------------------
export function canvasTex(w, h, draw, { repeat = false } = {}) {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new CanvasTexture(c);
  t.colorSpace = SRGBColorSpace;
  t.anisotropy = 4;
  if (repeat) t.wrapS = t.wrapT = RepeatWrapping;
  return t;
}

export function roundRect(g, x, y, w, h, r) {
  g.beginPath();
  g.moveTo(x + r, y);
  g.arcTo(x + w, y, x + w, y + h, r);
  g.arcTo(x + w, y + h, x, y + h, r);
  g.arcTo(x, y + h, x, y, r);
  g.arcTo(x, y, x + w, y, r);
  g.closePath();
}

// Tiling window facade: [base colour map, lit-window emissive map, roughness map].
let facade;
export function facadeTextures() {
  if (facade) return facade;
  const cols = 4;
  const rows = 8;
  const W = 256;
  const H = 512;
  const layout = (() => {
    const rng = mulberry32(11);
    return Array.from({ length: rows }, () => {
      const floorLit = rng() < 0.38;
      return Array.from({ length: cols }, () => {
        const on = floorLit ? rng() < 0.9 : rng() < 0.12;
        return { on, tint: rng() < 0.78 ? 0 : rng() < 0.6 ? 1 : 2, shade: rng() };
      });
    });
  })();
  const LAMP = ['#ffd9a0', '#ffe3b8', '#bcd4ff'];
  const draw = (mode) => (g, w, h) => {
    const cw = w / cols;
    const ch = h / rows;
    g.fillStyle = mode === 'emissive' ? '#000' : mode === 'rough' ? '#e8e8e8' : '#30343f';
    g.fillRect(0, 0, w, h);
    for (let r = 0; r < rows; r++) {
      if (mode === 'base') {
        g.fillStyle = '#3f4450';
        g.fillRect(0, r * ch + ch - 7, w, 7);
      }
      for (let c = 0; c < cols; c++) {
        const cell = layout[r][c];
        const x = c * cw + 6;
        const y = r * ch + 8;
        const pw = cw - 12;
        const ph = ch - 20;
        if (mode === 'base') {
          const grd = g.createLinearGradient(x, y, x + pw * 0.4, y + ph);
          grd.addColorStop(0, cell.on ? '#3a4560' : `rgb(${35 + cell.shade * 14},${45 + cell.shade * 16},${68 + cell.shade * 20})`);
          grd.addColorStop(1, cell.on ? '#263045' : '#121624');
          g.fillStyle = grd;
          g.fillRect(x, y, pw, ph);
          g.fillStyle = 'rgba(190,210,255,0.12)';
          g.beginPath();
          g.moveTo(x, y + ph * 0.45);
          g.lineTo(x + pw, y);
          g.lineTo(x + pw, y + ph * 0.25);
          g.lineTo(x, y + ph * 0.75);
          g.fill();
        } else if (mode === 'emissive') {
          if (cell.on) {
            const grd = g.createLinearGradient(x, y, x, y + ph);
            grd.addColorStop(0, LAMP[cell.tint]);
            grd.addColorStop(1, '#a8896a');
            g.fillStyle = grd;
            g.fillRect(x, y, pw, ph);
          }
        } else {
          g.fillStyle = '#222226';
          g.fillRect(x, y, pw, ph);
        }
      }
    }
  };
  const rough = canvasTex(W, H, draw('rough'), { repeat: true });
  rough.colorSpace = NoColorSpace;
  facade = [canvasTex(W, H, draw('base'), { repeat: true }), canvasTex(W, H, draw('emissive'), { repeat: true }), rough];
  return facade;
}

// Frees a canvas texture's GPU memory when its scene unmounts.
export function useDispose(tex) {
  useEffect(() => () => tex?.dispose(), [tex]);
  return tex;
}

// ---- primitives --------------------------------------------------------------
export function B({ p = [0, 0, 0], s = [1, 1, 1], c = '#888', r = 0.7, m = 0, e, ei = 1, rot, cast = false, recv = true, op, surf, tile = 2, bump = 0.4, children }) {
  const maps = useMemo(() => (surf ? surfaceMaps(surf, s[0], s[2], tile) : null), [surf, s[0], s[2], tile]);
  return (
    <mesh position={p} rotation={rot} castShadow={cast} receiveShadow={recv}>
      <boxGeometry args={s} />
      <meshStandardMaterial
        color={c}
        roughness={maps ? Math.min(1, r / surfaceMean(surf)) : r}
        metalness={m}
        emissive={e || '#000'}
        emissiveIntensity={e ? ei : 0}
        transparent={op !== undefined}
        opacity={op ?? 1}
        {...(maps || {})}
        bumpScale={maps ? bump : 1}
      />
      {children}
    </mesh>
  );
}

// A plane carrying painted text, used for signage and screens.
export function Sign({ text, sub, w = 4, h = 1, p = [0, 0, 0], rot, color = '#f2e9d8', bg = '#10100f', accent = '#e8a05a', glow = 1, font = 'Georgia, serif', size = 0.55 }) {
  const tex = useMemo(
    () =>
      canvasTex(1024, Math.max(128, Math.round(1024 * (h / w))), (g, cw, ch) => {
        g.fillStyle = bg;
        g.fillRect(0, 0, cw, ch);
        g.fillStyle = color;
        g.textAlign = 'center';
        g.textBaseline = 'middle';
        g.font = `${Math.round(ch * size)}px ${font}`;
        g.fillText(text, cw / 2, sub ? ch * 0.42 : ch / 2);
        if (sub) {
          g.fillStyle = accent;
          g.font = `${Math.round(ch * 0.16)}px system-ui, sans-serif`;
          g.fillText(sub, cw / 2, ch * 0.8);
        }
      }),
    [text, sub, w, h, color, bg, accent, font, size],
  );
  useDispose(tex);
  return (
    <mesh position={p} rotation={rot}>
      <planeGeometry args={[w, h]} />
      <meshStandardMaterial map={tex} emissiveMap={tex} emissive="#ffffff" emissiveIntensity={glow} roughness={0.4} side={DoubleSide} />
    </mesh>
  );
}

// ---- skyline ---------------------------------------------------------------
// Merged architectural towers with setbacks, spires, and crowns.
export function Skyline({ box, count = 45, y0 = 0, hMin = 18, hMax = 75, seed = 3, avoid }) {
  const { geometry, beaconGeometry } = useMemo(() => {
    const rng = mulberry32(seed);
    const list = [];
    const beacons = [];
    const n = story.tier === 'high' ? count : Math.ceil(count * 0.6);

    for (let i = 0; i < n; i++) {
      const w = 7 + rng() * 14;
      const d = 7 + rng() * 14;
      const h = hMin + rng() * (hMax - hMin);
      const x = box[0] + rng() * (box[1] - box[0]);
      const z = box[2] + rng() * (box[3] - box[2]);
      if (avoid && Math.abs(x) < avoid) continue;

      // Base tower
      const g = new BoxGeometry(w, h, d);
      const uv = g.attributes.uv;
      for (let k = 0; k < uv.count; k++) uv.setXY(k, (uv.getX(k) * (w + d)) / 22, (uv.getY(k) * h) / 26);
      g.translate(x, y0 + h / 2, z);
      list.push(g);

      // 55% of towers get architectural stepped setbacks or crowns
      if (rng() > 0.45) {
        const topW = w * (0.55 + rng() * 0.2);
        const topD = d * (0.55 + rng() * 0.2);
        const topH = 6 + rng() * 14;
        const topG = new BoxGeometry(topW, topH, topD);
        const topUv = topG.attributes.uv;
        for (let k = 0; k < topUv.count; k++) topUv.setXY(k, (topUv.getX(k) * (topW + topD)) / 18, (topUv.getY(k) * topH) / 20);
        topG.translate(x, y0 + h + topH / 2, z);
        list.push(topG);

        // 35% of crowned towers have communications spire & aviation beacon
        if (rng() > 0.5) {
          const spireH = 8 + rng() * 16;
          const spire = new CylinderGeometry(0.08, 0.35, spireH, 6);
          spire.translate(x, y0 + h + topH + spireH / 2, z);
          list.push(spire);

          const beacon = new SphereGeometry(0.4, 8, 6);
          beacon.translate(x, y0 + h + topH + spireH, z);
          beacons.push(beacon);
        }
      }
    }
    return {
      geometry: mergeBufferGeometries(list),
      beaconGeometry: beacons.length > 0 ? mergeBufferGeometries(beacons) : null,
    };
  }, [box, count, y0, hMin, hMax, seed, avoid]);

  const [base, lit, rough] = facadeTextures();

  return (
    <group>
      <mesh geometry={geometry}>
        <meshStandardMaterial
          color="#aab4cc"
          map={base}
          emissiveMap={lit}
          emissive="#ffffff"
          emissiveIntensity={0.88}
          roughnessMap={rough}
          roughness={0.9}
          metalness={0.2}
        />
      </mesh>
      {beaconGeometry && (
        <mesh geometry={beaconGeometry}>
          <meshBasicMaterial color="#ff3b2a" />
        </mesh>
      )}
    </group>
  );
}

// Architectural tropical planter with organic curved leaves, dark stems, brass collar
export function Plant({ p = [0, 0, 0], s = 1, c = '#254e33' }) {
  const leaves = useMemo(() => {
    const list = [];
    const count = 7;
    for (let i = 0; i < count; i++) {
      const angle = (i / count) * Math.PI * 2 + (i % 2) * 0.28;
      const height = 0.58 + (i / count) * 0.65;
      const spread = 0.22 + (i % 3) * 0.08;
      const tilt = 0.38 + (i % 3) * 0.22;
      const leafScale = 0.72 + (i % 4) * 0.16;
      list.push({ angle, height, spread, tilt, leafScale });
    }
    return list;
  }, []);

  return (
    <group position={p} scale={s}>
      {/* Matte black fluted planter */}
      <mesh position={[0, 0.32, 0]} castShadow receiveShadow>
        <cylinderGeometry args={[0.36, 0.26, 0.64, 20]} />
        <meshStandardMaterial color="#1b1d22" roughness={0.35} metalness={0.25} />
      </mesh>
      {/* Polished brass collar */}
      <mesh position={[0, 0.62, 0]}>
        <cylinderGeometry args={[0.365, 0.365, 0.03, 20]} />
        <meshStandardMaterial color="#d4a359" metalness={0.85} roughness={0.22} />
      </mesh>
      {/* Loam potting bed */}
      <mesh position={[0, 0.61, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <circleGeometry args={[0.34, 16]} />
        <meshStandardMaterial color="#1f1812" roughness={0.95} />
      </mesh>
      {/* Stems and organic leaf blades */}
      {leaves.map((l, i) => (
        <group key={i} position={[0, 0.6, 0]} rotation={[0, l.angle, 0]}>
          <mesh position={[l.spread * 0.5, l.height * 0.45, 0]} rotation={[0, 0, -l.tilt * 0.5]} castShadow>
            <cylinderGeometry args={[0.012, 0.02, l.height, 8]} />
            <meshStandardMaterial color="#2d3f22" roughness={0.6} />
          </mesh>
          <group position={[l.spread, l.height * 0.88, 0]} rotation={[0, 0, -l.tilt]} scale={l.leafScale}>
            <mesh scale={[1, 0.06, 1.85]} castShadow receiveShadow>
              <sphereGeometry args={[0.26, 12, 8]} />
              <meshStandardMaterial color={c} roughness={0.35} metalness={0.06} side={DoubleSide} />
            </mesh>
          </group>
        </group>
      ))}
    </group>
  );
}

// Frameless tempered glass balustrade with stainless steel handrail and warm LED channel
export function GlassRailing({ length = 20, p = [0, 0, 0], rot = [0, 0, 0] }) {
  const posts = useMemo(() => {
    const arr = [];
    const step = 2.4;
    const count = Math.max(1, Math.floor(length / step));
    for (let i = 0; i <= count; i++) {
      arr.push(-length / 2 + (i / count) * length);
    }
    return arr;
  }, [length]);

  return (
    <group position={p} rotation={rot}>
      {/* Tempered Glass Panel */}
      <mesh position={[0, 0.65, 0]} castShadow={false} receiveShadow>
        <boxGeometry args={[length, 1.1, 0.04]} />
        <meshStandardMaterial
          color="#b0d4e8"
          roughness={0.08}
          metalness={0.15}
          transparent
          opacity={0.3}
        />
      </mesh>
      {/* Top Brushed Steel Handrail */}
      <mesh position={[0, 1.22, 0]} castShadow>
        <boxGeometry args={[length, 0.05, 0.09]} />
        <meshStandardMaterial color="#40434a" metalness={0.85} roughness={0.22} />
      </mesh>
      {/* Base Channel with LED glow strip */}
      <mesh position={[0, 0.06, 0]}>
        <boxGeometry args={[length, 0.12, 0.1]} />
        <meshStandardMaterial color="#1b1c20" metalness={0.7} roughness={0.3} />
      </mesh>
      <mesh position={[0, 0.11, 0]}>
        <boxGeometry args={[length, 0.02, 0.06]} />
        <meshStandardMaterial color="#ffd28a" emissive="#ffd28a" emissiveIntensity={0.85} />
      </mesh>
      {/* Posts */}
      {posts.map((x, i) => (
        <mesh key={i} position={[x, 0.62, 0]} castShadow>
          <boxGeometry args={[0.04, 1.18, 0.06]} />
          <meshStandardMaterial color="#3a3c42" metalness={0.8} roughness={0.25} />
        </mesh>
      ))}
    </group>
  );
}

// Architectural Pergola with natural wood louvers and warm downlights
export function Pergola({ p = [0, 0, 0], w = 6, d = 8, h = 3.6 }) {
  const slats = useMemo(() => {
    const arr = [];
    const count = 12;
    for (let i = 0; i <= count; i++) {
      arr.push(-d / 2 + (i / count) * d);
    }
    return arr;
  }, [d]);

  return (
    <group position={p}>
      {/* 4 Blackened Steel Pillars */}
      {[[-w / 2, -d / 2], [w / 2, -d / 2], [-w / 2, d / 2], [w / 2, d / 2]].map(([x, z], i) => (
        <mesh key={i} position={[x, h / 2, z]} castShadow>
          <boxGeometry args={[0.16, h, 0.16]} />
          <meshStandardMaterial color="#1a1c20" metalness={0.75} roughness={0.35} />
        </mesh>
      ))}
      {/* Longitudinal Main Beams */}
      {[-w / 2, w / 2].map((x, i) => (
        <mesh key={i} position={[x, h, 0]} castShadow>
          <boxGeometry args={[0.16, 0.22, d]} />
          <meshStandardMaterial color="#1a1c20" metalness={0.75} roughness={0.35} />
        </mesh>
      ))}
      {/* Cross Slats (Architectural Wood Louvers) */}
      {slats.map((z, i) => (
        <mesh key={i} position={[0, h + 0.1, z]} castShadow>
          <boxGeometry args={[w + 0.3, 0.12, 0.06]} />
          <meshStandardMaterial color="#6a4a2c" roughness={0.65} metalness={0.1} />
        </mesh>
      ))}
      {/* Integrated Downlight Fixtures */}
      {[-w / 4, w / 4].map((x, i) => (
        <mesh key={i} position={[x, h - 0.02, 0]}>
          <boxGeometry args={[0.12, 0.04, d * 0.7]} />
          <meshStandardMaterial color="#ffd59e" emissive="#ffd59e" emissiveIntensity={1.4} />
        </mesh>
      ))}
    </group>
  );
}

export const tint = (hex, amt) => new Color(hex).offsetHSL(0, 0, amt);
