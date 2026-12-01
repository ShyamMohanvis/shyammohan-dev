import { useMemo, useRef } from 'react';
import { useFrame } from '@react-three/fiber';
import { CanvasTexture, DoubleSide, SRGBColorSpace } from 'three';
import { B, Sign, Skyline, canvasTex, useDispose } from '../kit';
import Hotspot from '../Hotspot';
import Npc from '../Npc';
import { GlowLight } from '../lights';
import { story } from '../../lib/store';
import { lerp, smoothstep } from '../../lib/world';
import { PROJECTS } from '../../data/content';

const DIGIMARG_PROJECT = PROJECTS.find((p) => p.id === 'digimarg');

// Helper for dynamic canvas screen
function useScreen(w, h, draw) {
  const s = useMemo(() => {
    const c = document.createElement('canvas');
    c.width = w;
    c.height = h;
    const tex = new CanvasTexture(c);
    tex.colorSpace = SRGBColorSpace;
    tex.anisotropy = 4;
    return { c, tex, key: null };
  }, [w, h]);
  useDispose(s.tex);
  const update = (key) => {
    if (key === s.key) return;
    s.key = key;
    draw(s.c.getContext('2d'), w, h, key);
    s.tex.needsUpdate = true;
  };
  return [s.tex, update];
}

// 1. High-Contrast Departure & Telemetry Display
function ArrivalBoard() {
  const [tex, update] = useScreen(840, 560, (g, w, h, state) => {
    g.fillStyle = '#081119';
    g.fillRect(0, 0, w, h);

    // Header banner
    g.fillStyle = '#0f2232';
    g.fillRect(0, 0, w, 74);
    g.fillStyle = '#38bdf8';
    g.font = '700 24px system-ui, sans-serif';
    g.fillText('DIGIMARG SMART TRANSIT · PLATFORM 2', 36, 46);

    // Live status badge
    g.fillStyle = state >= 1 ? '#10b981' : '#f59e0b';
    g.font = '700 18px system-ui, sans-serif';
    g.fillText(state >= 1 ? '● LIVE TELEMETRY' : '○ CONNECTING...', w - 220, 46);

    if (state === 0) {
      g.fillStyle = '#f87171';
      g.font = '700 48px system-ui, sans-serif';
      g.fillText('No Arrival Information', 36, 175);

      g.fillStyle = '#94a3b8';
      g.font = '500 28px system-ui, sans-serif';
      g.fillText('Where is the bus? Is there a seat?', 36, 235);
      g.fillText('Commuters wait in uncertainty without real-time GPS.', 36, 280);

      g.fillStyle = '#f59e0b';
      g.font = '600 22px system-ui, sans-serif';
      g.fillText('PAIN POINT: ZERO TRANSIT VISIBILITY', 36, 360);
    } else {
      // Route Name
      g.fillStyle = '#94a3b8';
      g.font = '600 24px system-ui, sans-serif';
      g.fillText('ROUTE 12 · PUNJAB INTERCITY EXPRESS', 36, 130);

      // ETA
      g.fillStyle = '#ffffff';
      g.font = '800 96px system-ui, sans-serif';
      g.fillText(state >= 2 ? '6 MIN' : '... MIN', 36, 230);

      // Seat availability
      g.fillStyle = state >= 3 ? '#34d399' : '#38bdf8';
      g.font = '700 38px system-ui, sans-serif';
      g.fillText(state >= 3 ? '14 SEATS FREE · 61% LOAD' : 'SEATS: CALCULATING DENSITY...', 36, 305);

      // Conductor sync & tech details
      g.fillStyle = '#cbd5e1';
      g.font = '500 24px system-ui, sans-serif';
      g.fillText(
        state >= 4
          ? '✓ Conductor validated occupancy via tablet'
          : 'Live GPS sync via Firebase Realtime Database',
        36,
        370,
      );

      // Carbon impact note
      g.fillStyle = '#10b981';
      g.font = '600 22px system-ui, sans-serif';
      g.fillText('+120 GREEN POINTS UPON BOARDING · 12.4 KG CO₂ SAVED', 36, 420);
    }

    // Footer note
    g.fillStyle = '#475569';
    g.font = '500 18px system-ui, sans-serif';
    g.fillText('REACT 19 · FIREBASE · LEAFLET · NETLIFY LIVE DEMO', 36, 515);
  });

  useFrame(() => {
    const s = story.seq;
    update(s < 0.2 ? 0 : s < 0.38 ? 1 : s < 0.52 ? 2 : s < 0.68 ? 3 : 4);
  });

  return (
    <group position={[-3.6, 2.6, -322]} rotation={[0, 0.28, 0]}>
      {/* Sleek architectural bezel */}
      <mesh position={[0, 0, -0.04]} castShadow>
        <boxGeometry args={[3.6, 2.45, 0.08]} />
        <meshStandardMaterial color="#0b1118" metalness={0.85} roughness={0.25} />
      </mesh>
      <mesh>
        <planeGeometry args={[3.45, 2.3]} />
        <meshStandardMaterial
          map={tex}
          emissiveMap={tex}
          emissive="#ffffff"
          emissiveIntensity={1.05}
          roughness={0.2}
          side={DoubleSide}
        />
      </mesh>
    </group>
  );
}

// 2. High-Tech GIS Route Map Display
function RouteMap() {
  const [tex, update] = useScreen(1024, 576, (g, w, h, k) => {
    // Dark GIS map canvas
    g.fillStyle = '#0b131e';
    g.fillRect(0, 0, w, h);

    // Map Grid lines
    g.strokeStyle = '#1e293b';
    g.lineWidth = 1.5;
    for (let x = 0; x < w; x += 64) {
      g.beginPath();
      g.moveTo(x, 0);
      g.lineTo(x, h);
      g.stroke();
    }
    for (let y = 0; y < h; y += 64) {
      g.beginPath();
      g.moveTo(0, y);
      g.lineTo(w, y);
      g.stroke();
    }

    // Top Title
    g.fillStyle = '#38bdf8';
    g.font = '700 24px system-ui, sans-serif';
    g.fillText('DIGIMARG GIS ROUTE MAP · PUNJAB CORRIDOR', 40, 52);
    g.fillStyle = '#64748b';
    g.font = '500 18px system-ui, sans-serif';
    g.fillText('LEAFLET TILES · REAL-TIME GPS BUS TELEMETRY (SIMULATED)', 40, 84);

    // Route Polyline
    g.strokeStyle = '#0284c7';
    g.lineWidth = 12;
    g.lineCap = 'round';
    g.beginPath();
    g.moveTo(90, 420);
    g.bezierCurveTo(280, 160, 440, 480, 650, 240);
    g.bezierCurveTo(780, 120, 890, 210, 960, 130);
    g.stroke();

    // Core Transit Waypoints
    const stops = [
      { name: 'Chandigarh Central', pt: [90, 420] },
      { name: 'Mohali Phase 7', pt: [340, 280] },
      { name: 'Ludhiana Bypass', pt: [650, 240] },
      { name: 'Amritsar Terminal', pt: [960, 130] },
    ];

    stops.forEach((st) => {
      const [x, y] = st.pt;
      g.fillStyle = '#ffffff';
      g.beginPath();
      g.arc(x, y, 16, 0, Math.PI * 2);
      g.fill();
      g.strokeStyle = '#0f172a';
      g.lineWidth = 5;
      g.stroke();

      g.fillStyle = '#e2e8f0';
      g.font = '600 18px system-ui, sans-serif';
      g.fillText(st.name, x - 40, y + 36);
    });

    // Dynamic Bus GPS position
    const t = k / 10;
    const bx = 90 + t * 870;
    const by = 420 - Math.sin(t * Math.PI) * 230;

    // Glowing Bus Circle
    g.fillStyle = '#ef4444';
    g.beginPath();
    g.arc(bx, by, 22, 0, Math.PI * 2);
    g.fill();
    g.strokeStyle = '#ffffff';
    g.lineWidth = 4;
    g.stroke();

    g.fillStyle = '#ffffff';
    g.font = '800 16px system-ui, sans-serif';
    g.fillText('BUS', bx - 16, by + 6);
  });

  useFrame(() => update(Math.round(smoothstep(0.2, 0.62, story.seq) * 10)));

  return (
    <group position={[-13.6, 3.6, -334]} rotation={[0, Math.PI / 2, 0]}>
      <mesh position={[0, 0, -0.05]} castShadow>
        <boxGeometry args={[7.4, 3.8, 0.1]} />
        <meshStandardMaterial color="#0c1219" metalness={0.8} roughness={0.3} />
      </mesh>
      <mesh>
        <planeGeometry args={[7.2, 3.6]} />
        <meshStandardMaterial
          map={tex}
          emissiveMap={tex}
          emissive="#ffffff"
          emissiveIntensity={0.8}
          roughness={0.25}
          side={DoubleSide}
        />
      </mesh>
    </group>
  );
}

// 3. Realistic 3D Electric Transit Bus
function Bus() {
  const g = useRef();
  const seats = useRef();

  useFrame(() => {
    const s = story.seq;
    const t = smoothstep(0.24, 0.58, s);
    if (g.current) {
      g.current.position.z = lerp(-392, -330, t);
      g.current.visible = t > 0.001;
    }
    if (seats.current) {
      const occupiedCount = Math.round(smoothstep(0.44, 0.72, s) * 22);
      seats.current.children.forEach((m, i) => {
        m.material.color.set(i < occupiedCount ? '#ef4444' : '#10b981');
      });
    }
  });

  // 36 interior passenger seats
  const seatPositions = useMemo(() => {
    return Array.from({ length: 36 }, (_, i) => {
      const col = i % 4;
      const x = col === 0 ? -0.85 : col === 1 ? -0.45 : col === 2 ? 0.45 : 0.85;
      const z = -3.8 + Math.floor(i / 4) * 0.85;
      return [x, 1.45, z];
    });
  }, []);

  return (
    <group ref={g} position={[7.4, 0, -392]}>
      {/* 1. Main Aerodynamic Chassis */}
      <B p={[0, 1.75, 0]} s={[2.7, 2.9, 10.4]} c="#f8fafc" r={0.35} m={0.1} cast />

      {/* 2. Lower Dark Teal / Crimson Livery Band */}
      <B p={[0, 0.85, 0]} s={[2.75, 0.8, 10.45]} c="#dc2626" r={0.35} />

      {/* 3. Smoked Panoramic Side Windows */}
      <B p={[0, 2.15, 0]} s={[2.76, 0.95, 9.6]} c="#0f172a" m={0.8} r={0.05} />

      {/* Front Windshield */}
      <mesh position={[0, 2.1, 5.22]} rotation={[0.1, 0, 0]}>
        <boxGeometry args={[2.5, 1.3, 0.08]} />
        <meshStandardMaterial color="#0a0f18" metalness={0.9} roughness={0.08} />
      </mesh>

      {/* Front Digital LED Route Sign */}
      <B p={[0, 3.05, 5.22]} s={[1.9, 0.35, 0.06]} c="#030712" e="#f59e0b" ei={1.4} />

      {/* Dual Projector Headlights */}
      {[-0.95, 0.95].map((x) => (
        <mesh key={x} position={[x, 0.95, 5.24]}>
          <boxGeometry args={[0.38, 0.22, 0.06]} />
          <meshStandardMaterial color="#fef9c3" emissive="#fef08a" emissiveIntensity={2.2} />
        </mesh>
      ))}

      {/* 4. Dual Wheel Axles */}
      {[-1, 1].flatMap((sx) =>
        [-3.2, 3.2].map((z) => (
          <group key={`${sx}${z}`} position={[sx * 1.3, 0.5, z]}>
            {/* Rubber Tire */}
            <mesh rotation={[0, 0, Math.PI / 2]} castShadow>
              <cylinderGeometry args={[0.52, 0.52, 0.38, 20]} />
              <meshStandardMaterial color="#111827" roughness={0.9} />
            </mesh>
            {/* Silver Rim */}
            <mesh rotation={[0, 0, Math.PI / 2]}>
              <cylinderGeometry args={[0.3, 0.3, 0.4, 16]} />
              <meshStandardMaterial color="#e2e8f0" metalness={0.9} roughness={0.2} />
            </mesh>
          </group>
        )),
      )}

      {/* 5. Interior Passenger Seats with Dynamic Occupancy LEDs */}
      <group ref={seats}>
        {seatPositions.map((pos, i) => (
          <mesh key={i} position={pos}>
            <sphereGeometry args={[0.12, 10, 8]} />
            <meshBasicMaterial color="#10b981" />
          </mesh>
        ))}
      </group>
    </group>
  );
}

// 4. Carbon Reduction Initiative: Green Points Hologram
function GreenPointsStation() {
  const g = useRef();
  const ring = useRef();

  useFrame(() => {
    const s = story.seq;
    const t = smoothstep(0.84, 0.94, s);
    if (g.current) {
      g.current.scale.setScalar(Math.max(0.0001, t));
      g.current.position.y = 3.4 + Math.sin(story.time * 2) * 0.08;
    }
    if (ring.current) {
      const pulse = (story.time * 0.6) % 1;
      ring.current.scale.setScalar(0.6 + pulse * 3.8);
      ring.current.material.opacity = t * (1 - pulse) * 0.6;
    }
  });

  return (
    <group>
      <group ref={g} position={[0, 3.4, -325]}>
        <Sign
          text="+120 Green Points Earned"
          sub="100g CO₂ SAVED = 1 POINT · REWARD REDEEMABLE IN APP"
          w={3.8}
          h={1.05}
          size={0.34}
          font="system-ui, sans-serif"
          bg="#061e12"
          color="#d1fae5"
          accent="#34d399"
          glow={1.2}
        />
      </group>
      <mesh ref={ring} position={[0, 0.05, -325]} rotation={[-Math.PI / 2, 0, 0]}>
        <ringGeometry args={[0.95, 1.05, 64]} />
        <meshBasicMaterial color="#34d399" transparent opacity={0} depthWrite={false} />
      </mesh>
    </group>
  );
}

// 5. Cantilevered Architectural Transit Shelter & Waiting Lounge
function ModernShelter() {
  return (
    <group position={[-4.8, 0, -326]}>
      {/* 2 Structural Steel Stanchions placed along the west concourse */}
      {[-2.6, 2.6].map((x) => (
        <group key={x} position={[x, 0, 0]}>
          <mesh position={[0, 2.1, 0]} castShadow>
            <cylinderGeometry args={[0.1, 0.14, 4.2, 12]} />
            <meshStandardMaterial color="#1e293b" metalness={0.8} roughness={0.3} />
          </mesh>
          {/* Angled Cantilever Roof Arm */}
          <mesh position={[1.0, 4.2, 0]} rotation={[0, 0, -0.15]} castShadow>
            <boxGeometry args={[2.5, 0.12, 0.16]} />
            <meshStandardMaterial color="#1e293b" metalness={0.8} roughness={0.3} />
          </mesh>
        </group>
      ))}

      {/* Smoked Tempered Glass Canopy */}
      <mesh position={[1.0, 4.4, 0]} rotation={[0, 0, -0.15]}>
        <boxGeometry args={[3.2, 0.06, 8.4]} />
        <meshStandardMaterial color="#38bdf8" transparent opacity={0.35} roughness={0.1} metalness={0.2} />
      </mesh>

      {/* Recessed Warm Ceiling Downlights */}
      <mesh position={[1.0, 4.35, 0]}>
        <boxGeometry args={[0.12, 0.03, 7.8]} />
        <meshStandardMaterial color="#fef08a" emissive="#fef08a" emissiveIntensity={1.4} />
      </mesh>

      {/* Dark Walnut Slat Passenger Waiting Bench */}
      <group position={[0.2, 0, 0]}>
        <mesh position={[0, 0.48, 0]} castShadow>
          <boxGeometry args={[0.85, 0.08, 3.8]} />
          <meshStandardMaterial color="#451a03" roughness={0.65} metalness={0.05} />
        </mesh>
        {/* Bench Metal Legs */}
        {[-1.4, 1.4].map((z) => (
          <mesh key={z} position={[0, 0.24, z]}>
            <boxGeometry args={[0.75, 0.48, 0.08]} />
            <meshStandardMaterial color="#0f172a" metalness={0.8} roughness={0.3} />
          </mesh>
        ))}
      </group>
    </group>
  );
}

// Scene 05: The Transportation World (DigiMARG)
export default function Terminal() {
  const cols = useMemo(() => Array.from({ length: 8 }, (_, i) => -288 - i * 11.2), []);

  return (
    <group>
      {/* 1. Main Terrazzo Passenger Concourse (Width: 16m, Length: 90m) */}
      <B p={[-2, -0.05, -327]} s={[16, 0.1, 90]} c="#e2e8f0" r={0.32} surf="terrazzo" tile={2.5} />

      {/* Bus Docking Lane (Width: 12m, Length: 90m, Asphalt) */}
      <B p={[10, -0.05, -327]} s={[12, 0.08, 90]} c="#1e293b" r={0.9} surf="asphalt" tile={3} />

      {/* Yellow Safety Warning Curb Edge */}
      <B p={[5.95, 0.06, -327]} s={[0.3, 0.14, 90]} c="#eab308" e="#ca8a04" ei={0.6} />

      {/* Tactile Yellow Directional Guidance Pavers along platform */}
      <B p={[4.8, 0.02, -327]} s={[0.45, 0.02, 86]} c="#facc15" />

      {/* Structural Concourse Columns */}
      {cols.map((z) => (
        <group key={z} position={[-8.5, 0, z]}>
          <mesh position={[0, 3.6, 0]} castShadow>
            <cylinderGeometry args={[0.32, 0.4, 7.2, 16]} />
            <meshStandardMaterial color="#334155" metalness={0.8} roughness={0.25} />
          </mesh>
          {/* Illuminated blue accent collar */}
          <mesh position={[0, 6.2, 0]}>
            <cylinderGeometry args={[0.34, 0.34, 0.15, 16]} />
            <meshStandardMaterial color="#38bdf8" emissive="#38bdf8" emissiveIntensity={1.5} />
          </mesh>
        </group>
      ))}

      {/* 2. Elevated Concourse Ceiling with Linear LED Luminaires */}
      <B p={[0, 7.2, -327]} s={[28, 0.4, 90]} c="#0f172a" r={0.6} />
      {[-6, 0, 6].map((x) => (
        <B key={x} p={[x, 6.95, -327]} s={[1.2, 0.08, 86]} c="#ffffff" e="#f8fafc" ei={1.4} />
      ))}

      {/* 3. High-Rise City Skyline in Background */}
      <Skyline box={[-95, -24, -385, -275]} y0={0} hMin={18} hMax={56} seed={23} count={32} />
      <Skyline box={[24, 95, -385, -275]} y0={0} hMin={18} hMax={56} seed={29} count={32} />

      {/* 4. Overhead Terminal Signage */}
      <group position={[0, 5.8, -310]}>
        <B p={[0, 0.6, 0]} s={[0.04, 1.4, 0.04]} c="#64748b" />
        <Sign
          text="DIGIMARG INTERMODAL CONCOURSE"
          sub="PLATFORM 2 · ROUTE 12 (PUNJAB EXPRESS)"
          w={6.8}
          h={1.2}
          size={0.38}
          font="system-ui, sans-serif"
          bg="#0284c7"
          color="#f8fafc"
          accent="#f8fafc"
          glow={0.8}
        />
      </group>

      {/* 5. Cantilevered Modern Shelter & Bench */}
      <ModernShelter />

      {/* 6. Dynamic Arrival Board & GIS Route Map */}
      <ArrivalBoard />
      <RouteMap />

      {/* 7. 3D Electric Transit Bus */}
      <Bus />

      {/* 8. Conductor & Passenger NPCs placed naturally around shelter & boarding area */}
      <Npc
        position={[7.4 + 1.6, 0, -328]}
        yaw={Math.PI}
        outfit={{ Purple: '#dc2626', White: '#f8fafc', LightBlue: '#1e293b' }}
      />
      <Npc
        position={[-4.5, 0, -327]}
        yaw={0.5}
        outfit={{ Purple: '#0284c7', White: '#f1f5f9', LightBlue: '#334155' }}
      />
      <Npc
        position={[-3.8, 0, -323]}
        yaw={-0.3}
        outfit={{ Purple: '#7c3aed', White: '#f8fafc', LightBlue: '#1e293b' }}
      />

      {/* 9. Green Points Reward Station */}
      <GreenPointsStation />

      {/* 10. Fleet Operations Command Centre at North Terminus (z = -356) */}
      <group position={[0, 0, -358]}>
        <B p={[0, 3.8, 0]} s={[24, 7.6, 0.4]} c="#38bdf8" r={0.05} m={0.2} op={0.2} recv={false} />
        <B p={[0, 0.6, -3.2]} s={[18, 1.2, 3.2]} c="#1e293b" r={0.5} />
        <Sign
          text="DIGIMARG FLEET OPERATIONS CENTER"
          sub="REAL-TIME TELEMETRY · DISPATCH SCHEDULER · DRIVER HEALTH"
          w={10.5}
          h={1.6}
          p={[0, 6.2, 0.25]}
          size={0.4}
          font="system-ui, sans-serif"
          bg="#081119"
          color="#f0f9ff"
          accent="#38bdf8"
          glow={1.1}
        />
        {[-6, 0, 6].map((x) => (
          <B key={x} p={[x, 2.8, -3.6]} s={[4.8, 2.4, 0.1]} c="#081119" e="#0284c7" ei={0.8} />
        ))}
      </group>

      {/* Interactive Project Hotspot for DigiMARG */}
      {DIGIMARG_PROJECT && (
        <group position={[2.6, 1.4, -325]}>
          <Hotspot
            panel={DIGIMARG_PROJECT}
            label="DigiMARG Details"
            hit={2.2}
            hitY={0.8}
            labelY={2.2}
            hint
          />
        </group>
      )}

      {/* 11. Cinematic Atmospheric Lighting */}
      <GlowLight position={[0, 6, -304]} color="#f0f9ff" intensity={10} distance={30} />
      <GlowLight position={[0, 6, -328]} color="#f0f9ff" intensity={10} distance={30} />
      <GlowLight position={[-3.6, 3.5, -322]} color="#38bdf8" intensity={8} distance={16} />
      <GlowLight position={[0, 5, -354]} color="#38bdf8" intensity={12} distance={24} />
    </group>
  );
}
