import { useMemo, useRef } from 'react';
import { useFrame } from '@react-three/fiber';
import { AdditiveBlending, DoubleSide } from 'three';
import { B, Sign, Skyline, canvasTex, useDispose } from '../kit';
import Hotspot from '../Hotspot';
import Npc from '../Npc';
import SandProp from '../SandProp';
import { GlowLight } from '../lights';
import { story } from '../../lib/store';
import { lerp, mulberry32, smoothstep } from '../../lib/world';
import { PROJECTS } from '../../data/content';

const CIVIC_PROJECT = PROJECTS.find((p) => p.id === 'civic');
const POT = [1.4, 0, -243];

const CHANNELS = [
  { name: 'Phone helpline', desc: '18 min hold · No ticket' },
  { name: 'Physical letter', desc: '3-4 weeks postal delay' },
  { name: 'Social media DM', desc: 'Lost in notifications' },
  { name: 'Grievance portal', desc: 'HTTP 504 server timeout' },
  { name: 'Ward office line', desc: '45 min queue · Paper log' },
  { name: 'Support email', desc: 'Automated generic reply' },
];

// Luxury Architectural Streetlight with modern curved mast & dual luminaire
function Streetlight({ z, side, broken }) {
  const lamp = useRef();
  useFrame(() => {
    if (!broken || !lamp.current) return;
    const f = Math.sin(story.time * 23) > 0.6 || Math.sin(story.time * 7) > 0.92 ? 1.6 : 0.08;
    lamp.current.material.emissiveIntensity = f;
  });
  return (
    <group position={[side * 8.6, 0, z]}>
      {/* Base mounting flange */}
      <mesh position={[0, 0.12, 0]}>
        <cylinderGeometry args={[0.26, 0.32, 0.24, 12]} />
        <meshStandardMaterial color="#1f2228" metalness={0.8} roughness={0.3} />
      </mesh>
      {/* Vertical architectural pole */}
      <mesh position={[0, 3.8, 0]}>
        <cylinderGeometry args={[0.08, 0.14, 7.6, 12]} />
        <meshStandardMaterial color="#22252c" metalness={0.75} roughness={0.35} />
      </mesh>
      {/* Horizontal curved cantilever arm */}
      <mesh position={[-side * 0.95, 7.5, 0]} rotation={[0, 0, side * 0.18]}>
        <boxGeometry args={[2.1, 0.08, 0.1]} />
        <meshStandardMaterial color="#22252c" metalness={0.75} roughness={0.35} />
      </mesh>
      {/* LED Luminaire head */}
      <mesh position={[-side * 1.9, 7.35, 0]}>
        <boxGeometry args={[0.85, 0.12, 0.34]} />
        <meshStandardMaterial color="#1a1c22" metalness={0.8} roughness={0.25} />
      </mesh>
      {/* Emissive LED panel lens */}
      <mesh ref={lamp} position={[-side * 1.9, 7.28, 0]}>
        <planeGeometry args={[0.78, 0.28]} />
        <meshStandardMaterial
          color="#fff5e4"
          emissive="#ffdca6"
          emissiveIntensity={broken ? 0.12 : 2.2}
          side={DoubleSide}
        />
      </mesh>
      {/* Subtle down-facing spotlight glow pooled via LightPool */}
      {!broken && (
        <GlowLight position={[side * 8.6 - side * 1.9, 6.8, z]} color="#ffdca6" intensity={5} distance={14} />
      )}
    </group>
  );
}

// Realistic Street Tree with cast-iron tree grate, detailed trunk & lush multi-layered canopy
function StreetTree({ position }) {
  return (
    <group position={position}>
      {/* Cast-iron square tree grate flush with sidewalk */}
      <mesh position={[0, 0.015, 0]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[1.7, 1.7]} />
        <meshStandardMaterial color="#1a1b1f" metalness={0.65} roughness={0.6} />
      </mesh>
      {/* Inner dark potting soil circle */}
      <mesh position={[0, 0.02, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <circleGeometry args={[0.55, 16]} />
        <meshStandardMaterial color="#231b14" roughness={1.0} />
      </mesh>
      {/* Decorative vertical tree guard railing */}
      {[0, 1, 2, 3].map((i) => {
        const ang = (i / 4) * Math.PI * 2 + Math.PI / 4;
        return (
          <mesh key={i} position={[Math.cos(ang) * 0.42, 0.65, Math.sin(ang) * 0.42]}>
            <cylinderGeometry args={[0.02, 0.02, 1.3, 6]} />
            <meshStandardMaterial color="#2d3038" metalness={0.8} roughness={0.3} />
          </mesh>
        );
      })}
      <mesh position={[0, 1.28, 0]}>
        <torusGeometry args={[0.42, 0.02, 6, 16]} />
        <meshStandardMaterial color="#2d3038" metalness={0.8} roughness={0.3} />
      </mesh>
      {/* Organic tapered trunk */}
      <mesh position={[0, 1.8, 0]}>
        <cylinderGeometry args={[0.11, 0.19, 3.6, 8]} />
        <meshStandardMaterial color="#3d2d22" roughness={0.95} />
      </mesh>
      {/* Main canopy clusters with rich foliage tones */}
      <mesh position={[0, 3.7, 0]}>
        <sphereGeometry args={[1.35, 12, 10]} />
        <meshStandardMaterial color="#2c5436" roughness={0.85} />
      </mesh>
      <mesh position={[0.2, 4.4, -0.1]}>
        <sphereGeometry args={[1.05, 10, 8]} />
        <meshStandardMaterial color="#35663f" roughness={0.82} />
      </mesh>
    </group>
  );
}

// Fragmented complaint channels that converge into the single CivicLens mobile app
function FragmentedChannels() {
  const refs = useRef([]);
  const items = useMemo(() => {
    const rng = mulberry32(42);
    return CHANNELS.map((ch, idx) => ({
      x: idx % 2 === 0 ? 1.6 + rng() * 2.2 : -2.0 - rng() * 1.8,
      y: 1.9 + (idx % 3) * 0.45 + rng() * 0.2,
      z: -238 - rng() * 8,
      rot: (rng() - 0.5) * 0.25,
    }));
  }, []);

  useFrame(() => {
    const show = smoothstep(0.06, 0.14, story.seq) * (1 - smoothstep(0.24, 0.32, story.seq));
    const merge = smoothstep(0.22, 0.32, story.seq);
    refs.current.forEach((m, i) => {
      if (!m) return;
      const it = items[i];
      m.position.set(
        lerp(it.x, 0.65, merge),
        lerp(it.y, 1.15, merge) + Math.sin(story.time * 2 + i) * 0.05 * (1 - merge),
        lerp(it.z, -239.5, merge),
      );
      m.rotation.z = it.rot * (1 - merge);
      m.scale.setScalar(Math.max(0.0001, show));
    });
  });

  return CHANNELS.map((ch, i) => (
    <group key={ch.name} ref={(el) => (refs.current[i] = el)}>
      <Sign
        text={ch.name}
        sub={ch.desc}
        w={2.3}
        h={0.7}
        size={0.28}
        font="system-ui, sans-serif"
        bg="#1e1814"
        color="#f4eee4"
        accent="#e0823d"
        glow={0.5}
      />
    </group>
  ));
}

// The Incident: Asphalt Crater, Safety Cones, AR Scanner HUD, Municipal Routing & Repair
function IncidentSystem() {
  const patch = useRef();
  const arScanner = useRef();
  const hudCard = useRef();
  const scanRing = useRef();
  const phone = useRef();
  const routeBeam = useRef();
  const dispatchMarker = useRef();
  const serviceTruck = useRef();
  const verifiedProof = useRef();
  const citizenStatus = useRef();

  // Dynamic texture for AR Scanner HUD
  const hudTex = useMemo(
    () =>
      canvasTex(640, 420, (c, w, h) => {
        c.fillStyle = 'rgba(12, 18, 26, 0.94)';
        c.fillRect(0, 0, w, h);
        c.strokeStyle = '#38bdf8';
        c.lineWidth = 4;
        c.strokeRect(10, 10, w - 20, h - 20);

        // Header
        c.fillStyle = '#38bdf8';
        c.font = '700 22px system-ui, sans-serif';
        c.fillText('CIVICLENS AI · REAL-TIME AR SCANNER', 28, 48);

        // Reticle details
        c.fillStyle = '#f87171';
        c.font = '700 28px system-ui, sans-serif';
        c.fillText('DEFECT: ROAD SURFACE DEPRESSION', 28, 98);

        c.fillStyle = '#fbbf24';
        c.font = '600 24px system-ui, sans-serif';
        c.fillText('SEVERITY SCORE: 8.4 / 10 · HIGH RISK', 28, 142);

        c.fillStyle = '#94a3b8';
        c.font = '500 20px system-ui, sans-serif';
        c.fillText('DIMENSIONS: 88cm × 65cm · DEPTH: ~7.5cm', 28, 182);
        c.fillText('GPS: 28.4744° N, 77.4938° E (GREATER NOIDA)', 28, 222);

        // Deduplication badge
        c.fillStyle = '#10b981';
        c.font = '700 22px system-ui, sans-serif';
        c.fillText('✓ DEDUPLICATION CHECK: 0 DUPLICATES (100m)', 28, 276);

        c.fillStyle = '#38bdf8';
        c.fillText('ROUTED TO: PWD ROAD INFRASTRUCTURE WARD 12', 28, 318);

        c.fillStyle = '#64748b';
        c.font = '500 17px system-ui, sans-serif';
        c.fillText('TICKET #CL-2026-0894 · STATUS: DISPATCHED', 28, 372);
      }),
    [],
  );
  useDispose(hudTex);

  useFrame(() => {
    const s = story.seq;

    // Fresh asphalt patch scales in at repair stage
    if (patch.current) {
      patch.current.scale.setScalar(Math.max(0.0001, smoothstep(0.76, 0.86, s)));
    }

    // AR Scanner bracket & HUD panel visible during detection beat
    const arVisible = smoothstep(0.3, 0.38, s) * (1 - smoothstep(0.58, 0.64, s));
    if (arScanner.current) {
      arScanner.current.scale.setScalar(Math.max(0.0001, arVisible));
      arScanner.current.rotation.y = story.time * 0.4;
    }
    if (hudCard.current) {
      hudCard.current.scale.setScalar(Math.max(0.0001, arVisible));
      hudCard.current.position.y = 2.45 + Math.sin(story.time * 2.2) * 0.08;
    }

    // Pulsing laser geo-ring
    if (scanRing.current) {
      const r = smoothstep(0.38, 0.52, s);
      scanRing.current.scale.setScalar(Math.max(0.0001, 0.3 + r * 3.6));
      scanRing.current.material.opacity = 0.75 * r * (1 - smoothstep(0.54, 0.62, s));
    }

    // Citizen smartphone
    if (phone.current) {
      const phVisible = smoothstep(0.2, 0.28, s) * (1 - smoothstep(0.36, 0.44, s));
      phone.current.scale.setScalar(Math.max(0.0001, phVisible));
      phone.current.rotation.y = Math.sin(story.time * 1.5) * 0.15;
    }

    // Optical route beam from pothole to municipal department
    if (routeBeam.current) {
      const rt = smoothstep(0.56, 0.72, s);
      routeBeam.current.scale.set(1, 1, Math.max(0.0001, rt));
    }
    if (dispatchMarker.current) {
      const rt = smoothstep(0.56, 0.72, s);
      dispatchMarker.current.position.z = lerp(-246, -282, (story.time * 0.35) % 1);
      dispatchMarker.current.visible = rt > 0.4 && s < 0.9;
    }

    // Municipal service truck advances along the street
    if (serviceTruck.current) {
      const tk = smoothstep(0.68, 0.8, s);
      serviceTruck.current.position.z = lerp(-283, -251, tk);
      serviceTruck.current.visible = tk > 0.001;
    }

    // Verified resolution proof
    if (verifiedProof.current) {
      verifiedProof.current.scale.setScalar(
        Math.max(0.0001, smoothstep(0.8, 0.87, s) * (1 - smoothstep(0.92, 0.97, s))),
      );
    }
    if (citizenStatus.current) {
      citizenStatus.current.scale.setScalar(Math.max(0.0001, smoothstep(0.88, 0.95, s)));
    }
  });

  return (
    <group>
      {/* 1. Recessed asphalt crater with fractured rim */}
      <mesh position={[POT[0], 0.012, POT[2]]} rotation={[-Math.PI / 2, 0, 0.3]} scale={[1.25, 0.9, 1]} receiveShadow>
        <circleGeometry args={[1.05, 24]} />
        <meshStandardMaterial color="#0b0a0c" roughness={0.98} metalness={0.05} />
      </mesh>
      {/* Outer asphalt rubble pieces */}
      {Array.from({ length: 12 }, (_, i) => {
        const ang = (i / 12) * Math.PI * 2 + (i % 2) * 0.2;
        const rad = 1.05 + (i % 3) * 0.15;
        return (
          <B
            key={i}
            p={[POT[0] + Math.cos(ang) * rad, 0.04, POT[2] + Math.sin(ang) * rad]}
            s={[0.22, 0.08, 0.18]}
            c="#282a30"
            rot={[0.1, i * 0.6, 0.05]}
            r={0.95}
          />
        );
      })}

      {/* 2. Repaired smooth fresh asphalt patch (appears at repair beat) */}
      <mesh ref={patch} position={[POT[0], 0.024, POT[2]]} rotation={[-Math.PI / 2, 0, 0.3]} scale={[1.35, 1.0, 1]}>
        <circleGeometry args={[1.1, 28]} />
        <meshStandardMaterial color="#32343c" roughness={0.85} metalness={0.15} />
      </mesh>

      {/* 3. Safety Construction Equipment: Reflective Traffic Cones */}
      {[
        [-1.6, -1.3],
        [1.9, -1.1],
        [-1.7, 1.2],
        [2.0, 1.3],
      ].map(([dx, dz], i) => (
        <group key={i} position={[POT[0] + dx, 0, POT[2] + dz]}>
          {/* Black rubber square base */}
          <mesh position={[0, 0.03, 0]} castShadow>
            <boxGeometry args={[0.48, 0.06, 0.48]} />
            <meshStandardMaterial color="#1a1a1c" roughness={0.8} />
          </mesh>
          {/* Orange cone body */}
          <mesh position={[0, 0.42, 0]} castShadow>
            <coneGeometry args={[0.22, 0.78, 16]} />
            <meshStandardMaterial color="#ff5a10" roughness={0.35} />
          </mesh>
          {/* Reflective white collars */}
          <mesh position={[0, 0.38, 0]}>
            <cylinderGeometry args={[0.13, 0.16, 0.14, 16]} />
            <meshStandardMaterial color="#ffffff" emissive="#ffffff" emissiveIntensity={0.65} roughness={0.1} />
          </mesh>
          <mesh position={[0, 0.54, 0]}>
            <cylinderGeometry args={[0.085, 0.11, 0.12, 16]} />
            <meshStandardMaterial color="#ffffff" emissive="#ffffff" emissiveIntensity={0.65} roughness={0.1} />
          </mesh>
        </group>
      ))}

      {/* Construction A-Frame Barricade */}
      <group position={[POT[0] - 0.2, 0, POT[2] + 1.2]} rotation={[0, 0.08, 0]}>
        <B p={[-1.1, 0.55, 0]} s={[0.08, 1.1, 0.08]} c="#26282e" metalness={0.7} />
        <B p={[1.1, 0.55, 0]} s={[0.08, 1.1, 0.08]} c="#26282e" metalness={0.7} />
        <B p={[0, 0.82, 0]} s={[2.4, 0.24, 0.06]} c="#ff6b1a" e="#ff5500" ei={0.3} />
        <B p={[0, 0.46, 0]} s={[2.4, 0.24, 0.06]} c="#f4f5f8" />
        {/* Amber Flashing LED beacon on top */}
        <mesh position={[0, 1.05, 0]}>
          <cylinderGeometry args={[0.1, 0.1, 0.16, 12]} />
          <meshStandardMaterial color="#ffaa10" emissive="#ff9900" emissiveIntensity={1.8} />
        </mesh>
      </group>

      {/* 4. Fragmented Channels (collapse to phone) */}
      <FragmentedChannels />

      {/* 5. Citizen Smartphone Terminal running CivicLens AI */}
      <group ref={phone} position={[0.55, 1.25, -239.4]}>
        {/* Sleek titanium chassis */}
        <B s={[0.32, 0.62, 0.024]} c="#0f1115" m={0.85} r={0.2} />
        {/* Edge-to-edge screen */}
        <mesh position={[0, 0, 0.015]}>
          <planeGeometry args={[0.29, 0.58]} />
          <meshStandardMaterial color="#0284c7" emissive="#38bdf8" emissiveIntensity={1.4} roughness={0.1} />
        </mesh>
      </group>

      {/* 6. AR Holographic Target Reticle hovering over crater */}
      <group ref={arScanner} position={[POT[0], 1.4, POT[2]]}>
        {/* Rotating AR brackets */}
        {[-1, 1].map((sx) =>
          [-1, 1].map((sz) => (
            <group key={`${sx}${sz}`} position={[sx * 0.9, 0, sz * 0.9]}>
              <mesh position={[-sx * 0.15, 0, 0]}>
                <boxGeometry args={[0.3, 0.03, 0.03]} />
                <meshStandardMaterial color="#38bdf8" emissive="#38bdf8" emissiveIntensity={2.0} />
              </mesh>
              <mesh position={[0, 0, -sz * 0.15]}>
                <boxGeometry args={[0.03, 0.03, 0.3]} />
                <meshStandardMaterial color="#38bdf8" emissive="#38bdf8" emissiveIntensity={2.0} />
              </mesh>
            </group>
          )),
        )}
        {/* Downward laser projection grid cone */}
        <mesh position={[0, -0.65, 0]}>
          <cylinderGeometry args={[0.2, 1.1, 1.3, 16, 1, true]} />
          <meshBasicMaterial color="#38bdf8" wireframe transparent opacity={0.35} blending={AdditiveBlending} />
        </mesh>
      </group>

      {/* Floating AR HUD Glass Card */}
      <group ref={hudCard} position={[POT[0] + 0.3, 2.45, POT[2] - 0.4]}>
        <mesh>
          <planeGeometry args={[2.8, 1.85]} />
          <meshStandardMaterial
            map={hudTex}
            emissiveMap={hudTex}
            emissive="#ffffff"
            emissiveIntensity={1.1}
            roughness={0.2}
            transparent
            opacity={0.96}
            side={DoubleSide}
          />
        </mesh>
      </group>

      {/* Expanding deduplication radar ring */}
      <mesh ref={scanRing} position={[POT[0], 0.04, POT[2]]} rotation={[-Math.PI / 2, 0, 0]}>
        <ringGeometry args={[0.98, 1.05, 64]} />
        <meshBasicMaterial color="#38bdf8" transparent opacity={0} depthWrite={false} blending={AdditiveBlending} />
      </mesh>

      {/* 7. High-speed Optical Route Beam to Municipal Dept */}
      <group ref={routeBeam} position={[0, 0.06, -247]}>
        <mesh position={[0, 0, -17]}>
          <boxGeometry args={[0.42, 0.04, 34]} />
          <meshBasicMaterial color="#38bdf8" transparent opacity={0.85} blending={AdditiveBlending} depthWrite={false} />
        </mesh>
      </group>
      <mesh ref={dispatchMarker} position={[0, 0.35, -250]}>
        <sphereGeometry args={[0.32, 16, 14]} />
        <meshBasicMaterial color="#ffffff" />
      </mesh>

      {/* 8. Municipal Field Crew Service Truck */}
      <group ref={serviceTruck} position={[-3.4, 0, -283]}>
        {/* Heavy duty chassis */}
        <B p={[0, 0.5, 0]} s={[2.4, 0.4, 5.2]} c="#1b1c22" m={0.7} />
        {/* Cab */}
        <B p={[0, 1.45, 1.6]} s={[2.3, 1.5, 1.8]} c="#f4f5f8" r={0.3} cast />
        {/* Windshield & windows */}
        <B p={[0, 1.65, 2.42]} s={[2.0, 0.75, 0.06]} c="#1a2536" m={0.5} r={0.1} />
        {/* Service Utility Bed */}
        <B p={[0, 1.35, -0.9]} s={[2.35, 1.3, 3.2]} c="#e67e22" r={0.35} cast />
        {/* Utility Tool Cabinets */}
        {[-1, 1].map((s) => (
          <B key={s} p={[s * 1.2, 1.35, -0.9]} s={[0.1, 1.0, 2.8]} c="#2b2d35" m={0.8} />
        ))}
        {/* Wheels */}
        {[-1, 1].flatMap((sx) =>
          [-1.5, 1.5].map((z) => (
            <mesh key={`${sx}${z}`} position={[sx * 1.25, 0.48, z]} rotation={[0, 0, Math.PI / 2]} castShadow>
              <cylinderGeometry args={[0.48, 0.48, 0.38, 16]} />
              <meshStandardMaterial color="#141518" roughness={0.9} />
            </mesh>
          )),
        )}
        {/* Rooftop Emergency LED Amber Lightbar */}
        <B p={[0, 2.32, 1.6]} s={[1.8, 0.16, 0.35]} c="#ff9a2b" e="#ffb040" ei={1.6} />
      </group>

      {/* Field Engineer NPC */}
      <Npc
        position={[POT[0] + 1.6, 0, POT[2] + 0.4]}
        yaw={-2.2}
        outfit={{ Purple: '#e67e22', White: '#f4efe0', LightBlue: '#1e293b' }}
      />

      {/* 9. Verified Resolution Proof & Status Display */}
      <group ref={verifiedProof} position={[POT[0] + 0.3, 2.45, POT[2]]}>
        <Sign
          text="✓ Geo-Tagged Resolution Verified"
          sub="PHOTO MATCH 100% · TAMPER-EVIDENT GPS CONFIRMED"
          w={3.4}
          h={0.9}
          size={0.28}
          font="system-ui, sans-serif"
          bg="#082216"
          color="#f2fff8"
          accent="#34d399"
          glow={0.8}
        />
      </group>
      <group ref={citizenStatus} position={[0, 3.6, -243]}>
        <Sign
          text="RESOLVED: CITIZEN NOTIFIED"
          sub="ONE ISSUE. ONE REPORT. TRANSPARENT ACTION."
          w={3.6}
          h={1.05}
          size={0.34}
          font="system-ui, sans-serif"
          bg="#082216"
          color="#d1fae5"
          accent="#34d399"
          glow={1.1}
        />
      </group>
    </group>
  );
}

// Scene 04: The Civic City (CivicLens AI)
export default function CivicCity() {
  // Road markings along the 90m boulevard
  const dashMarks = useMemo(() => Array.from({ length: 14 }, (_, i) => -204 - i * 6.2), []);

  return (
    <group>
      {/* 1. Main Asphalt Boulevard (Width: 16m, Length: 90m) */}
      <B p={[0, -0.05, -245]} s={[16, 0.1, 90]} c="#24262c" r={0.9} surf="asphalt" tile={3} />

      {/* Double Solid Yellow Center Line */}
      {[-0.12, 0.12].map((x) => (
        <B key={x} p={[x, 0.012, -245]} s={[0.12, 0.015, 90]} c="#eab308" e="#ca8a04" ei={0.15} />
      ))}

      {/* White Lane Dash Markings on East and West lanes */}
      {[-4.2, 4.2].map((x) =>
        dashMarks.map((z) => (
          <B key={`${x}${z}`} p={[x, 0.012, z]} s={[0.18, 0.015, 2.8]} c="#f1f5f9" />
        )),
      )}

      {/* White Crosswalk Zebra Stripes at South & North Pedestrian Intersections */}
      {[-202, -280].map((baseZ) =>
        Array.from({ length: 14 }, (_, i) => (
          <B key={`${baseZ}${i}`} p={[-6.5 + i * 1.0, 0.014, baseZ]} s={[0.55, 0.016, 3.2]} c="#f8fafc" />
        )),
      )}

      {/* Storm Water Drainage Grates & Gutters */}
      {[-7.8, 7.8].map((x) =>
        [-215, -235, -255, -275].map((z) => (
          <mesh key={`${x}${z}`} position={[x, 0.014, z]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
            <planeGeometry args={[0.5, 1.2]} />
            <meshStandardMaterial color="#15161a" metalness={0.9} roughness={0.4} />
          </mesh>
        )),
      )}

      {/* Cast-iron Manhole Covers */}
      {[
        [-2.4, -220],
        [2.6, -260],
      ].map(([x, z], i) => (
        <mesh key={i} position={[x, 0.015, z]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
          <circleGeometry args={[0.46, 20]} />
          <meshStandardMaterial color="#1e2026" metalness={0.8} roughness={0.5} />
        </mesh>
      ))}

      {/* 2. Dual Elevated Sidewalks & Bevelled Granite Curbs */}
      {[-1, 1].map((s) => (
        <group key={s}>
          {/* Main sidewalk promenade with concrete texture */}
          <B p={[s * 11.2, 0.12, -245]} s={[6.4, 0.24, 90]} c="#585b63" r={0.85} surf="concrete" tile={2} />
          {/* Bevelled granite curb stone */}
          <B p={[s * 8.08, 0.15, -245]} s={[0.24, 0.3, 90]} c="#7d8088" r={0.7} />
          {/* Illuminated ground LED runner along the curb edge */}
          <B p={[s * 8.16, 0.29, -245]} s={[0.04, 0.03, 90]} c="#fef08a" e="#fde047" ei={0.7} />
        </group>
      ))}

      {/* 3. High-Rise City Skyline Architecture */}
      <Skyline box={[-85, -16, -295, -195]} y0={0} hMin={16} hMax={46} seed={13} count={34} />
      <Skyline box={[16, 85, -295, -195]} y0={0} hMin={16} hMax={46} seed={17} count={34} />
      <SandProp name="street-bench" position={[-9.6, 0.24, -236]} rotation={[0, Math.PI / 2, 0]} scale={0.82} />

      {/* Ground-Floor Illuminated Retail / Commercial Portals */}
      {[-1, 1].map((s) =>
        Array.from({ length: 6 }, (_, i) => (
          <group key={`${s}${i}`} position={[s * 14.5, 0, -212 - i * 13.5]}>
            {/* Storefront dark bronze architectural frame */}
            <B p={[0, 2.2, 0]} s={[0.2, 4.4, 8.8]} c="#1b1c20" metalness={0.8} roughness={0.3} />
            {/* Illuminated warm shop window display */}
            <B p={[-s * 0.05, 2.0, 0]} s={[0.08, 3.6, 7.8]} c="#fef3c7" e="#fde68a" ei={0.85} />
            {/* Architectural Entrance Canopy */}
            <B p={[-s * 0.8, 3.9, 0]} s={[1.6, 0.12, 5.0]} c="#23262f" metalness={0.7} roughness={0.3} />
          </group>
        )),
      )}

      {/* 4. Luxury Architectural Streetlights */}
      {[-208, -222, -236, -250, -264, -278].map((z, i) => (
        <Streetlight key={z} z={z} side={i % 2 ? 1 : -1} broken={z === -250} />
      ))}

      {/* 5. Realistic Street Trees with Cast-Iron Grates */}
      {Array.from({ length: 10 }, (_, i) => {
        const side = i % 2 ? 1 : -1;
        const z = -208 - Math.floor(i / 2) * 15;
        return <StreetTree key={i} position={[side * 9.6, 0.24, z]} />;
      })}

      {/* 6. The Incident, AR Scanner & Field Team */}
      <IncidentSystem />

      {/* 7. Municipal Smart Operations Hub & Video Wall at North Terminus (z = -286) */}
      <group position={[0, 0, -288]}>
        {/* Main Administrative Building Facade */}
        <B p={[0, 6.5, 0]} s={[26, 13, 5]} c="#1a202c" r={0.5} />
        {/* Dark glazed glass entrance facade */}
        <B p={[0, 3.5, 2.45]} s={[18, 6.8, 0.15]} c="#0f172a" m={0.7} r={0.1} />
        {/* Architectural Entrance Portal */}
        <B p={[0, 6.8, 3.2]} s={[20, 0.35, 1.8]} c="#334155" metalness={0.8} roughness={0.25} />

        {/* Large Illuminated Municipal Video Wall Display */}
        <Sign
          text="MUNICIPAL AI ROUTING & DISPATCH HUB"
          sub="PWD INFRASTRUCTURE DIVISION · REAL-TIME TRIAGE QUEUE"
          w={11.5}
          h={1.8}
          p={[0, 8.8, 2.55]}
          size={0.42}
          font="system-ui, sans-serif"
          bg="#090d16"
          color="#f8fafc"
          accent="#38bdf8"
          glow={1.2}
        />
      </group>

      {/* Interactive Project Hotspot for CivicLens AI */}
      {CIVIC_PROJECT && (
        <group position={[2.6, 1.4, -241]}>
          <Hotspot
            panel={CIVIC_PROJECT}
            label="CivicLens AI Details"
            hit={2.2}
            hitY={0.8}
            labelY={2.2}
            hint
          />
        </group>
      )}

      {/* 8. Cinematic Atmospheric Lighting */}
      <GlowLight position={[0, 6, -222]} color="#ffeed5" intensity={12} distance={28} />
      <GlowLight position={[0, 6, -262]} color="#ffeed5" intensity={12} distance={28} />
      <GlowLight position={[POT[0], 2.8, POT[2]]} color="#38bdf8" intensity={9} distance={14} />
      <GlowLight position={[0, 6, -284]} color="#38bdf8" intensity={14} distance={24} />
    </group>
  );
}
