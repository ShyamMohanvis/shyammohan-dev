import { useLayoutEffect, useMemo, useRef } from 'react';
import { Sparkles } from '@react-three/drei';
import { Matrix4 } from 'three';
import { B, GlassRailing, Pergola, Plant, Sign, Skyline, canvasTex, useDispose } from '../kit';
import Hotspot from '../Hotspot';
import SandProp from '../SandProp';
import { GlowLight } from '../lights';
import { story } from '../../lib/store';
import { EDUCATION } from '../../data/content';

export const SKILLS_PANEL = { id: 'skills', type: 'skillset' };
export const JOURNEY_PANEL = { id: 'journey', type: 'journey' };

const LIGHT_ROWS = 7;
const LIGHT_COLUMNS = 8;
const WIRE_SPAN = 18.8;
const wireHeight = (t) => 3.6 - Math.sin(t * Math.PI) * 0.48;

function StringLights() {
  const bulbs = useRef();
  const sockets = useRef();
  const wire = useMemo(() => {
    const positions = [];
    for (let row = 0; row < LIGHT_ROWS; row++) {
      const z = 3 - row * 8.2;
      for (let segment = 0; segment < 24; segment++) {
        const a = segment / 24;
        const b = (segment + 1) / 24;
        positions.push((a - 0.5) * WIRE_SPAN, wireHeight(a), z, (b - 0.5) * WIRE_SPAN, wireHeight(b), z);
      }
    }
    return new Float32Array(positions);
  }, []);

  useLayoutEffect(() => {
    const matrix = new Matrix4();
    for (let row = 0; row < LIGHT_ROWS; row++) {
      const z = 3 - row * 8.2;
      for (let column = 0; column < LIGHT_COLUMNS; column++) {
        const t = column / (LIGHT_COLUMNS - 1);
        const index = row * LIGHT_COLUMNS + column;
        const x = (t - 0.5) * WIRE_SPAN;
        bulbs.current.setMatrixAt(index, matrix.makeTranslation(x, wireHeight(t) - 0.105, z));
        sockets.current.setMatrixAt(index, matrix.makeTranslation(x, wireHeight(t) - 0.035, z));
      }
    }
    for (const mesh of [bulbs.current, sockets.current]) {
      mesh.instanceMatrix.needsUpdate = true;
      mesh.computeBoundingSphere();
    }
  }, []);

  return (
    <group>
      {Array.from({ length: 7 }, (_, i) => {
        const z = 3 - i * 8.2;
        return [-1, 1].map((s) => (
          <mesh key={`${i}${s}`} position={[s * 9.4, 1.8, z]} castShadow>
            <cylinderGeometry args={[0.045, 0.065, 3.6, 12]} />
            <meshStandardMaterial color="#22242a" roughness={0.4} metalness={0.7} />
          </mesh>
        ));
      })}
      <lineSegments>
        <bufferGeometry><bufferAttribute attach="attributes-position" args={[wire, 3]} /></bufferGeometry>
        <lineBasicMaterial color="#383238" />
      </lineSegments>
      <instancedMesh ref={bulbs} args={[undefined, undefined, LIGHT_ROWS * LIGHT_COLUMNS]}>
        <sphereGeometry args={[0.066, 8, 6]} />
        <meshStandardMaterial color="#ffe9ce" emissive="#ffbe76" emissiveIntensity={1.9} />
      </instancedMesh>
      <instancedMesh ref={sockets} args={[undefined, undefined, LIGHT_ROWS * LIGHT_COLUMNS]}>
        <cylinderGeometry args={[0.022, 0.026, 0.075, 6]} />
        <meshStandardMaterial color="#343238" metalness={0.55} roughness={0.55} />
      </instancedMesh>
    </group>
  );
}

// Developer Lab curved workstation screen with realistic syntax code & telemetry
function WorkstationScreen() {
  const tex = useMemo(
    () =>
      canvasTex(1024, 420, (g, w, h) => {
        // Dark IDE background
        g.fillStyle = '#0d1117';
        g.fillRect(0, 0, w, h);

        // Window bar
        g.fillStyle = '#161b22';
        g.fillRect(0, 0, w, 36);
        ['#ff5f56', '#ffbd2e', '#27c93f'].forEach((c, i) => {
          g.fillStyle = c;
          g.beginPath();
          g.arc(24 + i * 18, 18, 5, 0, Math.PI * 2);
          g.fill();
        });
        g.fillStyle = '#8b949e';
        g.font = '500 13px system-ui, sans-serif';
        g.fillText('shyam-core // Developer Lab — Java · React · Node · Python · PyTorch · Three.js', 100, 22);

        // Code lines
        const lines = [
          { text: 'import { chapterAt, groundY, pathX, zAt } from "./world";', color: '#ff7b72' },
          { text: '', color: '#79c0ff' },
          { text: 'function sampleWorld(progress) {', color: '#d2a8ff' },
          { text: '  const z = zAt(progress);', color: '#e6edf3' },
          { text: '  const x = pathX(z);', color: '#a5d6ff' },
          { text: '  return { x, y: groundY(x, z), z, chapter: chapterAt(progress) };', color: '#7ee787' },
          { text: '}', color: '#d2a8ff' },
          { text: '// Scroll progress drives the camera and character path.', color: '#8b949e' },
        ];
        lines.forEach((l, i) => {
          g.fillStyle = l.color;
          g.font = '500 15px "Consolas", monospace';
          g.fillText(l.text, 36, 75 + i * 36);
        });
      }),
    [],
  );
  useDispose(tex);

  return (
    <group position={[0, 0, 0]}>
      {/* Screen Frame */}
      <mesh position={[0, 0, 0]} castShadow>
        <boxGeometry args={[2.2, 0.95, 0.05]} />
        <meshStandardMaterial color="#1a1d24" metalness={0.8} roughness={0.25} />
      </mesh>
      {/* Curved Display Face */}
      <mesh position={[0, 0, 0.03]}>
        <planeGeometry args={[2.14, 0.89]} />
        <meshStandardMaterial map={tex} emissiveMap={tex} emissive="#ffffff" emissiveIntensity={1.05} roughness={0.3} />
      </mesh>
      {/* Stand Neck and Base */}
      <mesh position={[0, -0.48, -0.1]} castShadow>
        <cylinderGeometry args={[0.04, 0.04, 0.36, 12]} />
        <meshStandardMaterial color="#2d3038" metalness={0.85} roughness={0.2} />
      </mesh>
      <mesh position={[0, -0.65, 0]} castShadow>
        <boxGeometry args={[0.55, 0.03, 0.4]} />
        <meshStandardMaterial color="#2d3038" metalness={0.85} roughness={0.2} />
      </mesh>
      {/* Backlight Ambient Glow */}
      <mesh position={[0, 0, -0.04]}>
        <planeGeometry args={[2.3, 1.05]} />
        <meshBasicMaterial color="#388bfd" transparent opacity={0.15} />
      </mesh>
    </group>
  );
}

// Chapter 00: The Arrival & Developer Lab.
// A premium AAA architectural terrace at golden hour / blue hour overlooking an expansive modern skyline.
export default function Rooftop() {
  const high = story.tier === 'high';

  return (
    <group>
      {/* Main Structural Terrace Platform */}
      <B p={[0, -0.2, -22]} s={[28, 0.4, 66]} c="#24262c" r={0.7} surf="concrete" tile={2.8} />

      {/* Perimeter LED Accent Channels */}
      {[-1, 1].map((s) => (
        <mesh key={`led${s}`} position={[s * 13.5, 0.02, -22]}>
          <boxGeometry args={[0.08, 0.02, 66]} />
          <meshStandardMaterial color="#ffd28a" emissive="#ffd28a" emissiveIntensity={1.2} />
        </mesh>
      ))}

      {/* Central Polished Hardwood Promenade */}
      <B p={[0, 0.03, -22]} s={[5.8, 0.06, 64]} c="#6e492b" r={0.42} surf="wood" tile={1.5} />
      {/* Step inlays along the promenade */}
      {Array.from({ length: 32 }, (_, i) => (
        <B key={i} p={[0, 0.065, 8 - i * 2.0]} s={[5.8, 0.01, 0.035]} c="#1e130a" />
      ))}

      {/* Frameless Tempered Glass Railings with LED Base Channels */}
      <GlassRailing length={66} p={[-13.6, 0, -22]} />
      <GlassRailing length={66} p={[13.6, 0, -22]} />
      {/* South Edge Balustrade */}
      <GlassRailing length={28} p={[0, 0, 9.8]} rot={[0, 0, 0]} />

      {/* Expansive Metropolian Skyline with Stepped Setbacks, Spire Beacons & Crowns */}
      <Skyline box={[-180, -26, -170, 70]} y0={-82} hMin={65} hMax={155} seed={7} />
      <Skyline box={[26, 180, -170, 70]} y0={-82} hMin={65} hMax={155} seed={11} />
      <Skyline box={[-24, 24, 26, 110]} y0={-82} hMin={65} hMax={125} seed={5} />

      <StringLights />

      {/* Modern Architectural Pergola Lounge (Left Terrace) */}
      <Pergola p={[-8.5, 0, -14]} w={6.2} d={8.4} h={3.6} />

      {/* Designer Outdoor Modular Sofa */}
      <group position={[-8.5, 0, -14]} rotation={[0, Math.PI / 2, 0]}>
        <B p={[0, 0.38, 0]} s={[3.6, 0.44, 1.2]} c="#242c33" r={0.85} cast />
        <B p={[0, 0.88, -0.48]} s={[3.6, 0.65, 0.28]} c="#1e252b" r={0.85} cast />
        <B p={[-1.7, 0.62, 0]} s={[0.26, 0.65, 1.2]} c="#1e252b" r={0.85} />
        <B p={[1.7, 0.62, 0]} s={[0.26, 0.65, 1.2]} c="#1e252b" r={0.85} />
        {/* Accent Cushions */}
        <B p={[-1.1, 0.8, 0.05]} s={[0.65, 0.42, 0.16]} c="#d48a37" r={0.7} rot={[0, 0.22, 0.12]} />
        <B p={[1.1, 0.8, 0.05]} s={[0.65, 0.42, 0.16]} c="#d48a37" r={0.7} rot={[0, -0.22, -0.12]} />
      </group>

      {/* Modern Architectural Fire-Table / Low Cocktail Table */}
      <group position={[-5.5, 0, -14]}>
        <B p={[0, 0.28, 0]} s={[1.8, 0.5, 1.8]} c="#1b1c20" r={0.4} m={0.2} cast />
        <B p={[0, 0.54, 0]} s={[1.6, 0.03, 1.6]} c="#121316" r={0.2} m={0.4} />
        {/* Recessed Fire Pit with Warm Glowing Embers */}
        <B p={[0, 0.54, 0]} s={[0.9, 0.04, 0.9]} c="#ff852e" e="#ff852e" ei={2.2} />
        <GlowLight position={[-5.5, 0.8, -14]} color="#ff903b" intensity={6} distance={10} flicker={0.08} />
      </group>

      {/* Architectural Fluted Planters Framing Lounge and Walkways */}
      <Plant p={[-11.8, 0, -4]} s={1.35} />
      <Plant p={[11.8, 0, -6]} s={1.45} c="#356844" />
      <Plant p={[-11.8, 0, -22]} s={1.4} />
      <Plant p={[11.8, 0, -24]} s={1.4} c="#356844" />
      <Plant p={[-11.8, 0, -42]} s={1.35} />
      <Plant p={[11.8, 0, -42]} s={1.4} c="#356844" />
      <SandProp name="snake-plant" position={[3.8, 0, -6.4]} rotation={[0, -0.4, 0]} />

      {/* HOTSPOT 1: DEVELOPER JOURNEY (Holographic Book & Pedestal) */}
      <group position={[-5.5, 0.58, -14]}>
        <Hotspot panel={JOURNEY_PANEL} label="Developer Journey" hit={1.1} hitY={0.4} labelY={1.9} hint>
          {/* Glass and Brass Display Stand */}
          <B p={[0, 0.04, 0]} s={[0.95, 0.06, 0.68]} c="#f0e6d6" r={0.5} />
          <B p={[0, 0.08, 0]} s={[0.06, 0.05, 0.64]} c="#d4a359" m={0.8} />
          <B p={[0.42, 0.08, 0.1]} s={[0.38, 0.04, 0.54]} c="#c9803d" r={0.5} />
          <mesh position={[0, 0.12, 0]}>
            <boxGeometry args={[0.92, 0.01, 0.65]} />
            <meshStandardMaterial color="#ffd28a" emissive="#ffd28a" emissiveIntensity={0.6} />
          </mesh>
        </Hotspot>
      </group>

      {/* HOTSPOT 2: CHAPTER 03 DEVELOPER LAB WORKSTATION (Right Terrace) */}
      <group position={[8.4, 0, -18]} rotation={[0, -0.45, 0]}>
        <Hotspot panel={SKILLS_PANEL} label="Developer Lab · Tech Stack" hit={1.6} hitY={1.3} labelY={2.8} hint>
          {/* Executive Minimalist Desk: Dark Oak & Blackened Steel */}
          <B p={[0, 0.82, 0]} s={[2.8, 0.09, 1.25]} c="#4a3525" r={0.5} cast surf="wood" tile={1.2} />
          {[-1, 1].map((s) => (
            <B key={s} p={[s * 1.3, 0.41, 0]} s={[0.09, 0.82, 1.05]} c="#1b1c20" m={0.7} r={0.3} />
          ))}
          {/* Stretcher Bar */}
          <B p={[0, 0.25, 0]} s={[2.5, 0.05, 0.05]} c="#1b1c20" m={0.7} r={0.3} />

          {/* Curved High-Resolution Code Display */}
          <group position={[0, 1.55, -0.05]}>
            <WorkstationScreen />
          </group>

          {/* Secondary AI Training Monitor (Vertical) */}
          <group position={[1.15, 1.48, 0.12]} rotation={[0, -0.35, 0]}>
            <B p={[0, 0, 0]} s={[0.55, 0.9, 0.04]} c="#1a1d24" m={0.8} />
            <mesh position={[0, 0, 0.025]}>
              <planeGeometry args={[0.5, 0.85]} />
              <meshStandardMaterial color="#0c1929" emissive="#1f6feb" emissiveIntensity={0.8} />
            </mesh>
            <mesh position={[0, -0.52, -0.08]}>
              <cylinderGeometry args={[0.03, 0.03, 0.25, 8]} />
              <meshStandardMaterial color="#2d3038" metalness={0.8} />
            </mesh>
          </group>

          {/* Custom Desktop Tower with Tempered Glass & RGB */}
          <group position={[-1.15, 1.25, 0.15]}>
            <B p={[0, 0, 0]} s={[0.3, 0.55, 0.55]} c="#15171c" m={0.6} r={0.3} cast />
            <mesh position={[0.155, 0, 0]}>
              <planeGeometry args={[0.5, 0.5]} />
              <meshStandardMaterial color="#00e5ff" emissive="#00e5ff" emissiveIntensity={0.7} />
            </mesh>
          </group>

          {/* Mechanical Keyboard & Precision Mouse */}
          <B p={[0, 0.88, 0.25]} s={[0.65, 0.02, 0.22]} c="#1e2128" r={0.4} m={0.3} />
          <B p={[0.48, 0.88, 0.25]} s={[0.1, 0.025, 0.16]} c="#1e2128" r={0.4} />

          {/* Designer Task Chair */}
          <group position={[0, 0, 0.85]} rotation={[0, Math.PI, 0]}>
            <B p={[0, 0.52, 0]} s={[0.62, 0.1, 0.58]} c="#242c33" r={0.8} cast />
            <B p={[0, 0.95, -0.25]} s={[0.58, 0.78, 0.1]} c="#242c33" r={0.8} cast />
            <mesh position={[0, 0.26, 0]}>
              <cylinderGeometry args={[0.04, 0.04, 0.5, 8]} />
              <meshStandardMaterial color="#1b1c20" metalness={0.8} />
            </mesh>
          </group>
        </Hotspot>
      </group>

      {/* HOTSPOT 3: CHAPTER 01 THE BEGINNING & EDUCATION (Easel & NIET Credential Plaque) */}
      <group position={[-8.6, 0, -34]} rotation={[0, 0.48, 0]}>
        <Hotspot panel={EDUCATION} label="Education & Credentials" hit={1.4} hitY={1.6} labelY={3.3} hint>
          {/* Architectural Dark Walnut & Brass Easel */}
          {[-0.65, 0.65].map((x) => (
            <B key={x} p={[x, 1.25, -0.22]} s={[0.08, 2.5, 0.08]} c="#36251b" m={0.2} r={0.6} rot={[0.14, 0, 0]} cast />
          ))}
          <B p={[0, 1.2, -0.6]} s={[0.07, 2.4, 0.07]} c="#36251b" m={0.2} r={0.6} rot={[-0.24, 0, 0]} />
          <B p={[0, 0.75, 0.05]} s={[2.2, 0.08, 0.16]} c="#d4a359" m={0.85} r={0.2} />

          {/* Academic Credential Plaque */}
          <B p={[0, 1.6, 0]} s={[2.1, 1.4, 0.07]} c="#121418" r={0.4} m={0.3} />
          <B p={[0, 1.6, 0.04]} s={[2.0, 1.3, 0.02]} c="#1c1f26" r={0.3} />
          <Sign
            text="B.Tech CSE · AI & ML"
            sub="NIET, Greater Noida · Class of 2027"
            w={1.92}
            h={1.22}
            p={[0, 1.6, 0.055]}
            size={0.32}
            font="Georgia, serif"
            color="#f5ede0"
            bg="#14171f"
            accent="#d4a359"
            glow={1.1}
          />
        </Hotspot>
      </group>

      {/* GRAND ARRIVAL PORTAL (Transition to Chapter 01 Achievement Chamber at z = -50) */}
      <group position={[0, 0, -50]}>
        {/* Massive Brushed Architectural Frame */}
        <B p={[-3.4, 2.4, 0]} s={[0.55, 4.8, 0.9]} c="#1c1e24" r={0.4} m={0.5} cast />
        <B p={[3.4, 2.4, 0]} s={[0.55, 4.8, 0.9]} c="#1c1e24" r={0.4} m={0.5} cast />
        <B p={[0, 4.95, 0]} s={[7.35, 0.55, 0.9]} c="#1c1e24" r={0.4} m={0.5} cast />

        {/* Polished Brass Inner Reveal Molding */}
        <B p={[-3.08, 2.35, 0.2]} s={[0.08, 4.6, 0.12]} c="#d4a359" m={0.9} r={0.2} />
        <B p={[3.08, 2.35, 0.2]} s={[0.08, 4.6, 0.12]} c="#d4a359" m={0.9} r={0.2} />
        <B p={[0, 4.64, 0.2]} s={[6.24, 0.08, 0.12]} c="#d4a359" m={0.9} r={0.2} />

        {/* Illuminated Portal Lintel Badge */}
        <Sign
          text="CHAPTER 01 · ACHIEVEMENT CHAMBER"
          sub="ENTER THE AUDITORIUM"
          w={4.8}
          h={0.7}
          p={[0, 5.5, 0.48]}
          size={0.4}
          font="system-ui, sans-serif"
          bg="#12141a"
          color="#f4ebdc"
          accent="#d4a359"
          glow={1.2}
        />

        {/* Warm Portal Threshold Beam */}
        <B p={[0, 2.3, -0.6]} s={[6.4, 4.5, 0.1]} c="#241b14" e="#ffb872" ei={0.45} />
        <B p={[0, 4.65, 0.42]} s={[6.8, 0.06, 0.05]} c="#e8a05a" e="#e8a05a" ei={2.5} />
      </group>

      {/* Side Portals & Architectural Wings */}
      <B p={[-13.5, 1.4, -51]} s={[3, 2.8, 1.2]} c="#1c1e24" m={0.4} />
      <B p={[13.5, 1.4, -51]} s={[3, 2.8, 1.2]} c="#1c1e24" m={0.4} />

      {/* Coordinated Cinematic Warm Accent Lights */}
      <GlowLight position={[-8.5, 3.2, -14]} color="#ffb878" intensity={10} distance={20} />
      <GlowLight position={[8.4, 3.2, -18]} color="#7dc4ff" intensity={8} distance={18} />
      <GlowLight position={[0, 3.5, -45]} color="#ffba70" intensity={12} distance={24} />

      {/* Atmospheric Golden Dust Motes */}
      <Sparkles
        count={high ? 55 : 20}
        scale={[24, 6, 60]}
        position={[0, 3.2, -22]}
        size={3.2}
        speed={0.22}
        opacity={0.45}
        color="#ffdca8"
      />
    </group>
  );
}
