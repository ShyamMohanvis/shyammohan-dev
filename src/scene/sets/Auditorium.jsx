import { useEffect, useLayoutEffect, useMemo, useRef } from 'react';
import { useFrame } from '@react-three/fiber';
import { MeshReflectorMaterial, Sparkles } from '@react-three/drei';
import { AdditiveBlending, CanvasTexture, Color, DoubleSide, ExtrudeGeometry, LatheGeometry, MeshStandardMaterial, Object3D, Shape, Vector2 } from 'three';
import { B, canvasTex, useDispose } from '../kit';
import Hotspot from '../Hotspot';
import Crew from '../Crew';
import SandProp from '../SandProp';
import { GlowLight } from '../lights';
import { story } from '../../lib/store';
import { clamp, lerp, mulberry32, smoothstep } from '../../lib/world';

export const ACHIEVEMENT_PANEL = { id: 'achievement', type: 'achievement' };

// Everything in this scene is staged on one clock: `story.seq` (0..1 across the stand stretch).
//   0.00 dark hall        0.10 spotlights fade up     0.16-0.44 trophy rises
//   0.46 medal appears    0.62-0.86 celebration      0.80-0.92 gold confetti burst
// The trophy stands centre-back; the four-person team line is in front of it (see data/team.js).
const TROPHY = [0, 0.9, -107];
const GOLD = { color: '#f0c060', metalness: 1, roughness: 0.16, envMapIntensity: 1.7, emissive: '#5a3a08', emissiveIntensity: 0.25 };

function Seats() {
  const base = useRef();
  const back = useRef();
  const items = useMemo(() => {
    const out = [];
    for (let row = 0; row < 16; row++) {
      for (const side of [-1, 1]) {
        for (let col = 0; col < 8; col++) out.push([side * (2.6 + col * 1.25), -56 - row * 1.55]);
      }
    }
    return out;
  }, []);
  useLayoutEffect(() => {
    const d = new Object3D();
    const c = new Color();
    items.forEach(([x, z], i) => {
      d.position.set(x, 0.42, z);
      d.updateMatrix();
      base.current.setMatrixAt(i, d.matrix);
      d.position.set(x, 0.95, z + 0.36);
      d.updateMatrix();
      back.current.setMatrixAt(i, d.matrix);
      c.set(i % 7 === 0 ? '#4a1f2a' : '#3a1a22');
      base.current.setColorAt(i, c);
      back.current.setColorAt(i, c);
    });
    [base, back].forEach((r) => {
      r.current.instanceMatrix.needsUpdate = true;
      r.current.instanceColor.needsUpdate = true;
    });
  }, [items]);
  return (
    <group>
      <instancedMesh ref={base} args={[undefined, undefined, items.length]} frustumCulled={false}>
        <boxGeometry args={[0.95, 0.5, 0.9]} />
        <meshStandardMaterial roughness={0.9} />
      </instancedMesh>
      <instancedMesh ref={back} args={[undefined, undefined, items.length]} frustumCulled={false}>
        <boxGeometry args={[0.95, 0.9, 0.18]} />
        <meshStandardMaterial roughness={0.9} />
      </instancedMesh>
    </group>
  );
}

function starShape(outer, inner) {
  const s = new Shape();
  for (let i = 0; i < 10; i++) {
    const a = (i / 10) * Math.PI * 2 + Math.PI / 2;
    const r = i % 2 ? inner : outer;
    s[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r);
  }
  s.closePath();
  return s;
}

// A detailed trophy: tiered marble pedestal, engraved plate, turned cup, handles, finial star.
function Trophy() {
  const rise = useRef();
  const spin = useRef();
  const medal = useRef();
  const cup = useMemo(
    () =>
      new LatheGeometry(
        [
          [0, 0], [0.64, 0], [0.64, 0.07], [0.52, 0.13], [0.52, 0.2], [0.34, 0.26], [0.3, 0.3], [0.17, 0.36], [0.14, 0.52], [0.2, 0.6],
          [0.13, 0.7], [0.12, 0.98], [0.2, 1.04], [0.34, 1.1], [0.62, 1.34], [0.84, 1.78], [0.88, 2.2], [0.8, 2.22], [0.76, 1.86], [0.52, 1.5], [0, 1.42],
        ].map(([x, y]) => new Vector2(x, y)),
        64,
      ),
    [],
  );
  const gold = useMemo(() => new MeshStandardMaterial(GOLD), []);
  useEffect(() => () => gold.dispose(), [gold]);
  const halo = useRef();
  const haloTex = useMemo(() => {
    const c = document.createElement('canvas');
    c.width = c.height = 128;
    const g = c.getContext('2d');
    const grad = g.createRadialGradient(64, 64, 2, 64, 64, 64);
    grad.addColorStop(0, 'rgba(255,214,130,0.9)');
    grad.addColorStop(1, 'rgba(255,214,130,0)');
    g.fillStyle = grad;
    g.fillRect(0, 0, 128, 128);
    return new CanvasTexture(c);
  }, []);
  useDispose(haloTex);
  const star = useMemo(() => new ExtrudeGeometry(starShape(0.34, 0.15), { depth: 0.08, bevelEnabled: true, bevelSize: 0.02, bevelThickness: 0.02, bevelSegments: 2 }), []);
  const plate = useMemo(
    () =>
      canvasTex(512, 160, (g, w, h) => {
        g.fillStyle = '#1a1308';
        g.fillRect(0, 0, w, h);
        g.strokeStyle = '#f0c060';
        g.lineWidth = 4;
        g.strokeRect(10, 10, w - 20, h - 20);
        g.fillStyle = '#f0c060';
        g.textAlign = 'center';
        g.font = '600 40px Georgia, serif';
        g.fillText('SECOND RUNNER-UP', w / 2, 70);
        g.font = '500 24px system-ui, sans-serif';
        g.fillText('GLOBAL AI SUMMIT · JAN 2026', w / 2, 116);
      }),
    [],
  );
  useDispose(plate);

  useFrame((_, dt) => {
    const r = smoothstep(0.16, 0.44, story.seq);
    rise.current.position.y = lerp(-3.4, 0, r);
    spin.current.rotation.y += dt * (0.25 + r * 0.55);
    const m = smoothstep(0.46, 0.58, story.seq);
    medal.current.scale.setScalar(Math.max(0.0001, m));
    medal.current.position.y = 3.3 + Math.sin(story.time * 1.5) * 0.06;
    medal.current.rotation.y += dt * 0.7;
    // After the celebration starts the trophy takes on a subtle golden glow.
    const glow = smoothstep(0.62, 0.8, story.seq);
    gold.emissiveIntensity = 0.25 + glow * (0.4 + Math.sin(story.time * 2) * 0.06);
    halo.current.material.opacity = glow * 0.2;
  });

  return (
    <group position={TROPHY} scale={1.28}>
      <Hotspot panel={ACHIEVEMENT_PANEL} label="Trophy · details" hit={1.5} hitY={1.9} labelY={4.7} hint>
        {/* pedestal */}
        <B p={[0, 0.09, 0]} s={[2.1, 0.18, 2.1]} c="#e8b64a" m={1} r={0.25} />
        <B p={[0, 0.56, 0]} s={[1.8, 0.76, 1.8]} c="#e9e4dc" r={0.22} m={0.05} cast />
        <B p={[0, 0.96, 0]} s={[1.95, 0.08, 1.95]} c="#e8b64a" m={1} r={0.2} />
        <mesh position={[0, 0.58, 0.91]}>
          <planeGeometry args={[1.32, 0.4]} />
          <meshStandardMaterial map={plate} emissiveMap={plate} emissive="#fff" emissiveIntensity={0.55} roughness={0.4} />
        </mesh>
        <group ref={rise} position={[0, -3.4, 0]}>
          <group ref={spin} position={[0, 1.0, 0]}>
            <mesh geometry={cup} castShadow material={gold} />
            {[-1, 1].map((s) => (
              <mesh key={s} position={[s * 0.92, 1.72, 0]} rotation={[0, 0, s * 0.25]} castShadow material={gold}>
                <torusGeometry args={[0.34, 0.055, 14, 32, Math.PI * 1.25]} />
              </mesh>
            ))}
            <mesh geometry={star} position={[0, 2.5, -0.04]} castShadow material={gold} />
            <mesh position={[0, 2.26, 0]} material={gold}>
              <cylinderGeometry args={[0.05, 0.1, 0.2, 12]} />
            </mesh>
            <mesh ref={halo} position={[0, 1.4, -0.6]}>
              <planeGeometry args={[4.6, 4.6]} />
              <meshBasicMaterial map={haloTex} transparent opacity={0} depthWrite={false} blending={AdditiveBlending} />
            </mesh>
          </group>
        </group>
      </Hotspot>
      <group ref={medal} position={[-1.7, 3.3, 0.5]} scale={0.0001}>
        <mesh castShadow>
          <cylinderGeometry args={[0.4, 0.4, 0.07, 48]} />
          <meshStandardMaterial color="#d7dbe3" metalness={1} roughness={0.18} envMapIntensity={1.6} />
        </mesh>
        <mesh position={[0, 0.045, 0]} rotation={[Math.PI / 2, 0, 0]}>
          <torusGeometry args={[0.29, 0.025, 12, 48]} />
          <meshStandardMaterial {...GOLD} />
        </mesh>
        <mesh position={[0, 0.8, -0.02]}>
          <planeGeometry args={[0.15, 0.9]} />
          <meshStandardMaterial color="#c9803d" side={DoubleSide} roughness={0.6} />
        </mesh>
      </group>
      <group scale={1}>
        <Dust />
      </group>
    </group>
  );
}

// Subtle golden motes around the trophy once it has risen.
function Dust() {
  const ref = useRef();
  useFrame(() => {
    ref.current.scale.setScalar(Math.max(0.0001, smoothstep(0.4, 0.55, story.seq)));
  });
  return (
    <group ref={ref} position={[0, 2.2, 0]}>
      <Sparkles count={story.tier === 'high' ? 16 : 8} scale={[3.4, 3.6, 3.4]} size={2.2} speed={0.25} opacity={0.7} color="#ffd98a" />
    </group>
  );
}

// One short burst of gold confetti. Position is a pure function of the sequence,
// so scrolling backwards plays it in reverse.
const CONFETTI = 90;
function Confetti() {
  const ref = useRef();
  const parts = useMemo(() => {
    const rng = mulberry32(21);
    return Array.from({ length: CONFETTI }, () => ({
      v: [(rng() - 0.5) * 8, 4 + rng() * 6, (rng() - 0.5) * 5],
      spin: [rng() * 8, rng() * 8, rng() * 8],
      color: ['#f0c060', '#f6d58a', '#fff2cf', '#c9803d'][Math.floor(rng() * 4)],
      size: 0.09 + rng() * 0.1,
    }));
  }, []);
  useLayoutEffect(() => {
    const c = new Color();
    parts.forEach((p, i) => ref.current.setColorAt(i, c.set(p.color)));
    ref.current.instanceColor.needsUpdate = true;
  }, [parts]);
  const d = useMemo(() => new Object3D(), []);
  useFrame(() => {
    const t = clamp((story.seq - 0.8) / 0.12, 0, 1) * 3.2;
    const active = t > 0.001 && t < 3.19;
    ref.current.visible = active;
    if (!active) return;
    parts.forEach((p, i) => {
      d.position.set(TROPHY[0] + p.v[0] * t * 0.8, 8.5 + p.v[1] * t * 0.5 - 4.9 * t * t * 0.5, TROPHY[2] + 7 + p.v[2] * t * 0.5);
      d.rotation.set(p.spin[0] * t, p.spin[1] * t, p.spin[2] * t);
      d.scale.setScalar(p.size * (1 - smoothstep(2.4, 3.19, t)));
      d.updateMatrix();
      ref.current.setMatrixAt(i, d.matrix);
    });
    ref.current.instanceMatrix.needsUpdate = true;
  });
  return (
    <instancedMesh ref={ref} args={[undefined, undefined, CONFETTI]} frustumCulled={false} visible={false}>
      <planeGeometry args={[1, 0.6]} />
      <meshStandardMaterial roughness={0.45} metalness={0.7} side={DoubleSide} emissive="#5a3a08" emissiveIntensity={0.35} />
    </instancedMesh>
  );
}

// Soft light beams (fading along their length) and the real stage spotlights.
function Beams() {
  const mats = useRef([]);
  const pools = useRef([]);
  const key = useRef();
  const fill = useRef();
  const keyTarget = useRef();
  const fillTarget = useRef();
  const tex = useMemo(() => {
    const c = document.createElement('canvas');
    c.width = 8;
    c.height = 128;
    const g = c.getContext('2d');
    const grad = g.createLinearGradient(0, 0, 0, 128);
    grad.addColorStop(0, '#ffffff');
    grad.addColorStop(0.55, '#5a5040');
    grad.addColorStop(1, '#000000');
    g.fillStyle = grad;
    g.fillRect(0, 0, 8, 128);
    return new CanvasTexture(c);
  }, []);
  const pool = useMemo(() => {
    const c = document.createElement('canvas');
    c.width = c.height = 128;
    const g = c.getContext('2d');
    const grad = g.createRadialGradient(64, 64, 4, 64, 64, 64);
    grad.addColorStop(0, 'rgba(255,224,160,0.55)');
    grad.addColorStop(1, 'rgba(255,224,160,0)');
    g.fillStyle = grad;
    g.fillRect(0, 0, 128, 128);
    return new CanvasTexture(c);
  }, []);
  useDispose(tex);
  useDispose(pool);
  const heads = [
    { from: [-7, 13, -96], to: [-3, 0.95, -99] },
    { from: [0, 13, -112], to: [TROPHY[0], 1.8, TROPHY[2]] },
    { from: [7, 13, -96], to: [3, 0.95, -99] },
  ];
  useFrame(() => {
    const on = smoothstep(0.08, 0.2, story.seq);
    mats.current.forEach((m, i) => m && (m.opacity = 0.065 * on * (i === 1 ? 1.15 : 1)));
    pools.current.forEach((m) => m && (m.material.opacity = on * 0.9));
    key.current.intensity = 62 * on;
    fill.current.intensity = 30 * on;
    keyTarget.current.position.set(0, 1.2, -99);
    key.current.target = keyTarget.current;
    fillTarget.current.position.set(TROPHY[0], 1.8, TROPHY[2]);
    fill.current.target = fillTarget.current;
  });
  return (
    <group>
      {heads.map(({ from, to }, i) => {
        const dx = to[0] - from[0];
        const dy = to[1] - from[1];
        const dz = to[2] - from[2];
        const h = Math.hypot(dx, dy, dz);
        return (
          <group key={i}>
            <B p={[from[0], from[1] + 0.3, from[2]]} s={[0.7, 0.5, 0.7]} c="#1b1a1e" m={0.8} r={0.4} />
            <mesh position={[(from[0] + to[0]) / 2, (from[1] + to[1]) / 2, (from[2] + to[2]) / 2]} rotation={[-Math.atan2(dz, -dy), 0, Math.atan2(dx, -dy)]}>
              <cylinderGeometry args={[0.22, 1.5, h, 28, 1, true]} />
              <meshBasicMaterial ref={(el) => (mats.current[i] = el)} map={tex} color="#ffe2a8" transparent opacity={0} depthWrite={false} blending={AdditiveBlending} side={DoubleSide} />
            </mesh>
            <mesh ref={(el) => (pools.current[i] = el)} position={[to[0], 0.93 + (i === 1 ? 0 : 0), to[2]]} rotation={[-Math.PI / 2, 0, 0]}>
              <circleGeometry args={[2.3, 40]} />
              <meshBasicMaterial map={pool} transparent opacity={0} depthWrite={false} blending={AdditiveBlending} />
            </mesh>
          </group>
        );
      })}
      <spotLight ref={key} position={[0, 13, -91]} angle={0.62} penumbra={1} color="#ffe6b8" distance={40} decay={1.4} castShadow={story.tier === 'high'} shadow-mapSize={[1024, 1024]} shadow-bias={-0.0004} shadow-radius={2} />
      <spotLight ref={fill} position={[0, 13, -113]} angle={0.3} penumbra={1} color="#ffd9a0" distance={40} decay={1.4} />
      <object3D ref={keyTarget} />
      <object3D ref={fillTarget} />
    </group>
  );
}

// Hackathon Award Cheque on stage easel (GLA University × TASL, ₹15,000)
function AwardCheque() {
  const tex = useMemo(
    () =>
      canvasTex(1024, 460, (g, w, h) => {
        g.fillStyle = '#0b1324';
        g.fillRect(0, 0, w, h);

        g.strokeStyle = '#d4a359';
        g.lineWidth = 6;
        g.strokeRect(16, 16, w - 32, h - 32);
        g.strokeStyle = 'rgba(212,163,89,0.45)';
        g.lineWidth = 2;
        g.strokeRect(26, 26, w - 52, h - 52);

        g.fillStyle = '#f8fafc';
        g.textAlign = 'center';
        g.font = '700 32px Georgia, serif';
        g.fillText('GLOBAL AI SUMMIT 2026 · HACKATHON', w / 2, 75);

        g.fillStyle = '#d4a359';
        g.font = '600 20px system-ui, sans-serif';
        g.fillText('GLA UNIVERSITY × TATA ADVANCED SYSTEMS LIMITED (TASL)', w / 2, 110);

        g.fillStyle = '#94a3b8';
        g.textAlign = 'left';
        g.font = '500 18px system-ui, sans-serif';
        g.fillText('AWARDED TO:', 60, 165);

        g.fillStyle = '#38bdf8';
        g.font = '700 26px system-ui, sans-serif';
        g.fillText('CIVIC LENS AI TEAM (Shyam, Arpit, Prakhar, Pranav)', 60, 205);

        g.fillStyle = '#e2e8f0';
        g.font = '600 21px system-ui, sans-serif';
        g.fillText('SECOND RUNNER-UP · AI FOR SOCIAL GOOD TRACK', 60, 255);

        g.fillStyle = 'rgba(212,163,89,0.18)';
        g.fillRect(w - 320, 165, 260, 95);
        g.strokeStyle = '#d4a359';
        g.lineWidth = 3;
        g.strokeRect(w - 320, 165, 260, 95);

        g.fillStyle = '#ffd28a';
        g.textAlign = 'center';
        g.font = '800 42px system-ui, sans-serif';
        g.fillText('₹ 15,000', w - 190, 230);

        g.fillStyle = '#64748b';
        g.textAlign = 'left';
        g.font = '500 16px monospace';
        g.fillText('1,000+ COMPETING TEAMS · NATIONAL LEVEL FINALS', 60, 390);
        g.textAlign = 'right';
        g.fillText('AUTHORIZED SIGNATORY · TASL & GLA', w - 60, 390);
      }),
    [],
  );
  useDispose(tex);

  return (
    <group position={[10, 0.9, -103]} rotation={[0, -0.45, 0]}>
      {[-0.6, 0.6].map((x) => (
        <B key={x} p={[x, 1.1, -0.2]} s={[0.07, 2.2, 0.07]} c="#2e221b" m={0.2} r={0.6} rot={[0.14, 0, 0]} cast />
      ))}
      <B p={[0, 1.05, -0.55]} s={[0.06, 2.1, 0.06]} c="#2e221b" m={0.2} r={0.6} rot={[-0.22, 0, 0]} />
      <B p={[0, 0.65, 0.04]} s={[2.1, 0.07, 0.14]} c="#d4a359" m={0.9} r={0.2} />

      <B p={[0, 1.45, 0]} s={[2.0, 0.95, 0.06]} c="#0b0f19" r={0.3} m={0.4} />
      <mesh position={[0, 1.45, 0.035]}>
        <planeGeometry args={[1.94, 0.9]} />
        <meshStandardMaterial map={tex} emissiveMap={tex} emissive="#fff" emissiveIntensity={0.95} roughness={0.35} />
      </mesh>
    </group>
  );
}

// Scene 02: the achievement chamber. A dark hall, controlled gold light, a trophy rising from the stage.
export default function Auditorium() {
  const high = story.tier === 'high';
  const backdrop = useMemo(
    () =>
      canvasTex(1024, 420, (g, w, h) => {
        const grd = g.createRadialGradient(w / 2, h * 0.4, 40, w / 2, h * 0.4, w * 0.6);
        grd.addColorStop(0, '#10162a');
        grd.addColorStop(0.7, '#070911');
        grd.addColorStop(1, '#020306');
        g.fillStyle = grd;
        g.fillRect(0, 0, w, h);

        for (let i = 0; i < 48; i++) {
          g.strokeStyle = `rgba(212,163,89,${0.04 + (i % 6) * 0.015})`;
          g.beginPath();
          g.arc(w / 2, h * 1.15, 50 + i * 16, Math.PI, 0);
          g.stroke();
        }

        g.fillStyle = '#ffd28a';
        g.font = '700 28px Georgia, serif';
        g.textAlign = 'center';
        g.fillText('GLOBAL AI SUMMIT 2026', w / 2, 70);

        g.fillStyle = '#94a3b8';
        g.font = '600 16px system-ui, sans-serif';
        g.fillText('GLA UNIVERSITY × TATA ADVANCED SYSTEMS LIMITED (TASL)', w / 2, 105);

        g.fillStyle = '#ffffff';
        g.font = '800 36px system-ui, sans-serif';
        g.fillText('SECOND RUNNER-UP · ₹15,000 PRIZE', w / 2, 165);

        g.fillStyle = '#38bdf8';
        g.font = '700 24px system-ui, sans-serif';
        g.fillText('CIVIC LENS AI', w / 2, 215);

        g.fillStyle = 'rgba(241,245,249,0.75)';
        g.font = '500 16px monospace';
        g.fillText('SHYAM MOHAN VISHWAKARMA · ARPIT SHARMA · PRAKHAR · PRANAV', w / 2, 260);

        g.fillStyle = '#e8a05a';
        g.font = '600 14px system-ui, sans-serif';
        g.fillText('NATIONAL LEVEL · 1,000+ COMPETING TEAMS · AI FOR SOCIAL GOOD', w / 2, 305);
      }),
    [],
  );
  useDispose(backdrop);

  return (
    <group>
      {/* shell */}
      <B p={[0, -0.05, -88]} s={[42, 0.1, 76]} c="#1a1620" r={0.55} surf="stage" tile={4} />
      <B p={[0, 0.03, -80]} s={[3.2, 0.03, 52]} c="#5a1f2e" r={0.9} />
      <B p={[0, 14.2, -88]} s={[42, 0.4, 76]} c="#0c0b0f" r={1} />
      {[-1, 1].map((s) => (
        <group key={s}>
          <B p={[s * 21, 7, -88]} s={[0.6, 14, 76]} c="#1a1417" r={0.9} />
          {Array.from({ length: 30 }, (_, i) => (
            <B key={i} p={[s * 20.6, 4.2, -54 - i * 2.4]} s={[0.25, 7, 0.9]} c="#3b2c24" r={0.7} />
          ))}
          {Array.from({ length: 8 }, (_, i) => (
            <B key={`l${i}`} p={[s * 20.3, 6.5, -58 - i * 9]} s={[0.12, 0.9, 0.12]} c="#ffdca0" e="#ffcf8a" ei={1.4} />
          ))}
        </group>
      ))}
      {[-1, 1].map((s) => (
        <B key={s} p={[s * 12.2, 7, -51.4]} s={[17.6, 14, 0.6]} c="#1a1417" r={0.9} />
      ))}
      <B p={[0, 10.5, -51.4]} s={[7, 7, 0.6]} c="#1a1417" r={0.9} />
      <B p={[0, 0.8, -52]} s={[6, 1.6, 0.1]} c="#2a1f18" e="#ffb872" ei={0.5} />

      <Seats />

      {/* stage: polished floor that mirrors the trophy */}
      <B p={[0, 0.45, -107.5]} s={[34, 0.9, 27]} c="#26222c" r={0.42} m={0.08} surf="stage" tile={3} />
      {[-1, 1].map((side) => (
        <SandProp key={side} name="snake-plant" position={[side * 10.8, 0.9, -103]} rotation={[0, side * 0.4, 0]} />
      ))}
      <mesh position={[0, 0.904, -107.5]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[33.8, 26.8]} />
        {high ? (
          <MeshReflectorMaterial blur={[0, 0]} resolution={256} mixBlur={0} mixStrength={0.35} mirror={0.35} depthScale={0} minDepthThreshold={0.9} color="#17151d" metalness={0.05} roughness={0.85} />
        ) : (
          <meshStandardMaterial color="#17151d" roughness={0.7} metalness={0.05} />
        )}
      </mesh>
      <B p={[0, 0.39, -92]} s={[5.8, 0.12, Math.hypot(4, 0.9)]} rot={[Math.atan2(0.9, 4), 0, 0]} c="#393240" r={0.55} surf="stage" />
      <B p={[0, 0.39, -122.5]} s={[3.6, 0.12, Math.hypot(3, 0.9)]} rot={[-Math.atan2(0.9, 3), 0, 0]} c="#393240" r={0.55} surf="stage" />
      {[-1, 1].map((side) => (
        <B key={side} p={[side * 9.95, 0.92, -94]} s={[14.1, 0.04, 0.12]} c="#d7a457" e="#ffcf8a" ei={0.22} />
      ))}

      {/* backdrop with a central exit */}
      {[-1, 1].map((s) => (
        <group key={s}>
          <B p={[s * 9.5, 7, -122.4]} s={[15, 14, 0.5]} c="#0b0a10" r={0.9} />
          <mesh position={[s * 9.5, 7.2, -122.1]}>
            <planeGeometry args={[14, 7.2]} />
            <meshStandardMaterial map={backdrop} emissiveMap={backdrop} emissive="#fff" emissiveIntensity={0.88} />
          </mesh>
          <B p={[s * 17.6, 6, -118]} s={[2.6, 12, 4]} c="#2a0f18" r={1} />
        </group>
      ))}
      <B p={[0, 11, -122.4]} s={[4, 6, 0.5]} c="#0b0a10" />
      <B p={[0, 6.3, -122.2]} s={[4, 3.4, 0.2]} c="#0b0a10" />
      <B p={[0, 2.3, -122.2]} s={[4, 4.6, 0.1]} c="#0d1519" e="#3f7480" ei={0.12} />

      {/* podium and mic */}
      <group position={[-10, 0.9, -103]} rotation={[0, 0.5, 0]}>
        <B p={[0, 0.55, 0]} s={[1.15, 1.1, 0.75]} c="#2b2530" r={0.6} cast />
        <B p={[0, 1.15, 0.05]} s={[1.25, 0.08, 0.9]} c="#3a3440" r={0.6} rot={[0.16, 0, 0]} />
        <B p={[0, 0.7, 0.39]} s={[0.55, 0.3, 0.02]} c="#e8b64a" e="#e8b64a" ei={0.6} />
        <mesh position={[0.1, 1.55, 0.1]} castShadow>
          <cylinderGeometry args={[0.012, 0.012, 0.8, 8]} />
          <meshStandardMaterial color="#b9bcc4" metalness={1} roughness={0.25} />
        </mesh>
      </group>

      <AwardCheque />
      <Trophy />
      <Crew />
      <Confetti />
      <Beams />

      <GlowLight position={[TROPHY[0], 3.4, TROPHY[2] - 1.5]} color="#ffd27a" intensity={3.5} distance={10} />
      <GlowLight position={[-12, 4, -70]} color="#ffb878" intensity={7} distance={22} />
      <GlowLight position={[12, 4, -70]} color="#ffb878" intensity={7} distance={22} />
      <GlowLight position={[0, 5, -62]} color="#ffb070" intensity={6} distance={22} />
    </group>
  );
}
