import { useMemo, useRef } from 'react';
import { useFrame } from '@react-three/fiber';
import { useTexture } from '@react-three/drei';
import { DoubleSide, SRGBColorSpace } from 'three';
import { B, Plant, Sign, canvasTex, useDispose } from '../kit';
import SandProp from '../SandProp';
import Hotspot from '../Hotspot';
import Npc from '../Npc';
import { GlowLight } from '../lights';
import { story } from '../../lib/store';
import { PROJECTS } from '../../data/content';
import { smoothstep } from '../../lib/world';

const NAMASTE = PROJECTS.find((p) => p.id === 'namaste');
const CARDS = [
  { src: NAMASTE.shots[0].src, label: 'Explore Stays & Filters', z: -392, from: 0.16 },
  { src: NAMASTE.shots[1].src, label: 'Host Listing & Uploads', z: -401, from: 0.48 },
  { src: NAMASTE.shots[2].src, label: 'Rated Guest Reviews', z: -410, from: 0.64 },
];

// Luxury Museum Vitrine Gallery Frame for project screenshots
function ListingCard({ src, label, z, from }) {
  const tex = useTexture(src);
  tex.colorSpace = SRGBColorSpace;
  const frame = useRef();

  useFrame(() => {
    const on = smoothstep(from - 0.04, from + 0.06, story.seq);
    if (frame.current) {
      frame.current.material.emissiveIntensity = 0.2 + on * 1.4;
    }
  });

  return (
    <group position={[14.2, 3.2, z]} rotation={[0, -Math.PI / 2, 0]}>
      <Hotspot panel={NAMASTE} label={label} hit={2.4} hitY={0} labelY={2.2} hint>
        {/* Brushed Gold Vitrine Outer Frame */}
        <mesh ref={frame} position={[0, 0, -0.05]} castShadow>
          <boxGeometry args={[5.6, 3.2, 0.1]} />
          <meshStandardMaterial
            color="#221812"
            emissive="#d4af37"
            emissiveIntensity={0.2}
            roughness={0.3}
            metalness={0.7}
          />
        </mesh>
        {/* Screenshot Artwork Plane */}
        <mesh>
          <planeGeometry args={[5.3, 2.9]} />
          <meshBasicMaterial map={tex} toneMapped={false} />
        </mesh>
        {/* Gallery Spot Accent Lamp */}
        <mesh position={[0, 1.8, 0.5]}>
          <boxGeometry args={[0.8, 0.06, 0.18]} />
          <meshStandardMaterial color="#d4af37" metalness={0.9} roughness={0.2} />
        </mesh>
      </Hotspot>
    </group>
  );
}

// 5-Star Rating Constellation Badge
function ReviewStars() {
  const g = useRef();
  useFrame(() => {
    const t = smoothstep(0.6, 0.72, story.seq);
    if (g.current) {
      g.current.scale.setScalar(Math.max(0.0001, t));
      g.current.rotation.y = story.time * 0.5;
    }
  });

  return (
    <group ref={g} position={[-6.2, 3.8, -405]}>
      {[0, 1, 2, 3, 4].map((i) => (
        <mesh
          key={i}
          position={[
            Math.cos((i / 5) * Math.PI * 2) * 1.05,
            Math.sin((i / 5) * Math.PI * 2) * 0.18,
            Math.sin((i / 5) * Math.PI * 2) * 1.05,
          ]}
          rotation={[0.5, i, 0]}
        >
          <octahedronGeometry args={[0.26, 0]} />
          <meshStandardMaterial
            color="#fbbf24"
            emissive="#f59e0b"
            emissiveIntensity={1.2}
            metalness={0.8}
            roughness={0.2}
          />
        </mesh>
      ))}
      <Sign
        text="5-STAR COMMUNITY REVIEWS"
        sub="AUTHENTICATED GUEST RATINGS & FEEDBACK"
        w={3.6}
        h={0.85}
        p={[0, -1.2, 0]}
        size={0.28}
        font="system-ui, sans-serif"
        bg="#1c130d"
        color="#fef3c7"
        accent="#f59e0b"
      />
    </group>
  );
}

// Owner Security Authorization Lock
function OwnerLock() {
  const g = useRef();
  useFrame(() => {
    const t = smoothstep(0.78, 0.86, story.seq);
    if (g.current) {
      g.current.scale.setScalar(Math.max(0.0001, t));
      g.current.position.y = 2.4 + Math.sin(story.time * 2) * 0.06;
    }
  });

  return (
    <group ref={g} position={[8.5, 2.4, -401]}>
      {/* Heavy Gold Padlock Body */}
      <B p={[0, 0, 0]} s={[1.2, 0.95, 0.36]} c="#d4af37" m={0.85} r={0.25} cast />
      {/* Chrome Shackle */}
      <mesh position={[0, 0.68, 0]}>
        <torusGeometry args={[0.38, 0.08, 12, 24, Math.PI]} />
        <meshStandardMaterial color="#f1f5f9" metalness={0.95} roughness={0.15} />
      </mesh>
      {/* Keyhole */}
      <mesh position={[0, -0.05, 0.19]}>
        <circleGeometry args={[0.09, 16]} />
        <meshBasicMaterial color="#0b0704" />
      </mesh>
      <Sign
        text="OWNER-ONLY EDIT PERMISSIONS"
        sub="SECURED BY PASSPORT.JS & MONGOOSE MIDDLEWARE"
        w={3.8}
        h={0.9}
        p={[0, -1.0, 0]}
        size={0.28}
        font="system-ui, sans-serif"
        bg="#1c130d"
        color="#ffffff"
        accent="#d4af37"
        glow={0.6}
      />
    </group>
  );
}

// Transparent AI Roadmap Disclaimer Plaque
function RoadmapPlaque() {
  const plaqueTex = useMemo(
    () =>
      canvasTex(720, 360, (c, w, h) => {
        c.fillStyle = '#18120d';
        c.fillRect(0, 0, w, h);

        c.strokeStyle = '#d4af37';
        c.lineWidth = 3;
        c.strokeRect(12, 12, w - 24, h - 24);

        c.fillStyle = '#d4af37';
        c.font = '700 22px system-ui, sans-serif';
        c.fillText('NAMASTESTAY · ARCHITECTURE & ROADMAP STATUS', 32, 52);

        c.fillStyle = '#10b981';
        c.font = '700 24px system-ui, sans-serif';
        c.fillText('✓ PRODUCTION BUILT (MAY – JUL 2024)', 32, 102);

        c.fillStyle = '#e2e8f0';
        c.font = '500 20px system-ui, sans-serif';
        c.fillText('• Full MVC on Node.js + Express with EJS Views', 32, 142);
        c.fillText('• MongoDB with Mongoose Schemas & Passport.js Auth', 32, 178);
        c.fillText('• Multer + Cloudinary Photo Uploads & Joi Validation', 32, 214);

        c.fillStyle = '#f59e0b';
        c.font = '700 22px system-ui, sans-serif';
        c.fillText('⚡ FUTURE ROADMAP (PLANNED CONCEPTS)', 32, 268);

        c.fillStyle = '#cbd5e1';
        c.font = '500 19px system-ui, sans-serif';
        c.fillText('• AI Dynamic Pricing & Smart Guest Recommendations', 32, 308);
      }),
    [],
  );
  useDispose(plaqueTex);

  return (
    <group position={[-5.8, 1.8, -388]} rotation={[0, 0.4, 0]}>
      <mesh position={[0, 0, -0.04]} castShadow>
        <boxGeometry args={[3.2, 1.7, 0.08]} />
        <meshStandardMaterial color="#0f0b07" metalness={0.8} roughness={0.3} />
      </mesh>
      <mesh>
        <planeGeometry args={[3.1, 1.6]} />
        <meshStandardMaterial
          map={plaqueTex}
          emissiveMap={plaqueTex}
          emissive="#ffffff"
          emissiveIntensity={0.85}
          roughness={0.25}
          side={DoubleSide}
        />
      </mesh>
    </group>
  );
}

// Architectural Lobby Decor: Fluted Columns, Lounge Sofas & Scenic Window Wall
function LobbyDecor() {
  const rooms = useMemo(() => Array.from({ length: 8 }, (_, i) => -368 - i * 8.6), []);

  return (
    <group>
      {/* 1. Grand Fluted Architectural Columns with Gold Capitals */}
      {Array.from({ length: 6 }, (_, i) => {
        const z = -372 - i * 12;
        return [-1, 1].map((s) => (
          <group key={`${i}${s}`} position={[s * 8.6, 0, z]}>
            {/* Fluted Column Shaft */}
            <mesh position={[0, 3.8, 0]} castShadow>
              <cylinderGeometry args={[0.42, 0.46, 7.6, 24]} />
              <meshStandardMaterial color="#f5f0e6" roughness={0.2} metalness={0.05} />
            </mesh>
            {/* Champagne Gold Base Plinth */}
            <B p={[0, 0.14, 0]} s={[1.3, 0.28, 1.3]} c="#d4af37" m={0.9} r={0.2} />
            {/* Champagne Gold Crown Capital */}
            <B p={[0, 7.5, 0]} s={[1.3, 0.24, 1.3]} c="#d4af37" m={0.9} r={0.2} />
            {/* Pendant Wall Sconce */}
            <mesh position={[-s * 1.5, 5.8, 0]}>
              <sphereGeometry args={[0.26, 16, 12]} />
              <meshStandardMaterial color="#fff0c8" emissive="#fed7aa" emissiveIntensity={1.8} />
            </mesh>
            <B p={[-s * 1.5, 6.9, 0]} s={[0.02, 2.2, 0.02]} c="#1f1610" />
          </group>
        ));
      })}

      {/* 2. Suite Entry Doors along West Gallery Wall */}
      {rooms.map((z, i) => (
        <group key={z} position={[-14.5, 0, z]}>
          <B p={[0, 1.45, 0]} s={[0.14, 2.9, 1.6]} c="#332014" r={0.45} />
          {/* Brushed Brass Handle */}
          <B p={[0.09, 1.5, 0.58]} s={[0.06, 0.14, 0.12]} c="#d4af37" m={1} r={0.2} />
          <Sign
            text={`SUITE ${101 + i}`}
            w={0.55}
            h={0.24}
            p={[0.1, 2.55, 0]}
            rot={[0, Math.PI / 2, 0]}
            size={0.65}
            font="system-ui, sans-serif"
            bg="#18110a"
            color="#d4af37"
            accent="#d4af37"
          />
          {/* Entry Downlight */}
          <B p={[0.3, 3.4, 0]} s={[0.1, 0.1, 0.5]} c="#ffe6b0" e="#fed7aa" ei={1.8} />
        </group>
      ))}

      {/* 3. Reception Lounge: Curvilinear Boucle Sofas & Travertine Table */}
      <group position={[7.2, 0, -388]}>
        {/* Main Curved Sofa */}
        <B p={[0, 0.42, 0]} s={[1.4, 0.6, 3.2]} c="#7c4a2d" r={0.7} cast />
        <B p={[0.55, 1.05, 0]} s={[0.3, 0.85, 3.2]} c="#693b22" r={0.7} />
        {/* Accent Velvet Cushions */}
        <B p={[0, 0.8, -0.9]} s={[0.45, 0.35, 0.55]} c="#d4af37" r={0.8} rot={[0, 0.3, 0.15]} />
        <B p={[0, 0.8, 0.9]} s={[0.45, 0.35, 0.55]} c="#fef3c7" r={0.8} rot={[0, -0.2, -0.15]} />
        {/* Travertine Marble Low Coffee Table */}
        <B p={[-2.4, 0.28, 0]} s={[1.6, 0.08, 1.6]} c="#e6dfd2" r={0.2} m={0.05} />
        <B p={[-2.4, 0.14, 0]} s={[0.4, 0.28, 0.4]} c="#1f1610" />
      </group>

      {/* 4. Luxury Fluted Planters with Tropical Broadleaf Foliage */}
      <Plant p={[-12.6, 0, -388]} s={1.8} />
      <Plant p={[12.6, 0, -396]} s={1.8} c="#2f5e3b" />
      <Plant p={[-12.6, 0, -428]} s={1.7} />
      <Plant p={[12.6, 0, -430]} s={1.8} c="#2f5e3b" />
      <SandProp name="snake-plant" position={[-3.8, 0, -401.2]} rotation={[0, 0.8, 0]} />
    </group>
  );
}

// Scene 06: The Hospitality World (NamasteStay)
export default function Hotel() {
  // Scenic panoramic horizon view through the grand window wall
  const horizonView = useMemo(
    () =>
      canvasTex(1024, 512, (g, w, h) => {
        const sky = g.createLinearGradient(0, 0, 0, h);
        sky.addColorStop(0, '#f97316');
        sky.addColorStop(0.45, '#fbbf24');
        sky.addColorStop(0.75, '#fde68a');
        sky.addColorStop(1, '#60a5fa');
        g.fillStyle = sky;
        g.fillRect(0, 0, w, h);

        // Mountain ridge silhouettes
        g.fillStyle = '#475569';
        g.beginPath();
        g.moveTo(0, 310);
        for (let x = 0; x <= w; x += 64) {
          g.lineTo(x, 240 - Math.sin(x * 0.012) * 65 - (x % 192 ? 0 : 35));
        }
        g.lineTo(w, h);
        g.lineTo(0, h);
        g.fill();

        // Closer mountain tier
        g.fillStyle = '#334155';
        g.fillRect(0, 385, w, h);
      }),
    [],
  );
  useDispose(horizonView);

  return (
    <group>
      {/* 1. Main Calacatta Gold Polished Marble Floor (Width: 30m, Length: 80m) */}
      <B p={[0, -0.05, -400]} s={[30, 0.1, 80]} c="#f5f0e8" r={0.16} m={0.06} surf="marble" tile={4} />

      {/* Central Red-Wine Velvet Ceremonial Carpet Runner */}
      <B p={[0, 0.05, -400]} s={[4.6, 0.03, 78]} c="#7f1d1d" r={0.92} surf="carpet" tile={0.9} bump={0.5} />

      {/* Ceiling Architectural Coffering */}
      <B p={[0, 8, -400]} s={[30, 0.4, 80]} c="#1c130d" r={0.9} />
      {[-1, 1].map((s) => (
        <group key={s}>
          <B p={[s * 15, 4, -400]} s={[0.6, 8, 80]} c="#3e2417" r={0.7} />
          {/* Vertical timber wall louvers */}
          {Array.from({ length: 33 }, (_, i) => (
            <B key={i} p={[s * 14.6, 4, -362 - i * 2.35]} s={[0.2, 7.4, 0.45]} c="#583520" r={0.6} />
          ))}
          {/* Cove illumination runner */}
          <B p={[s * 14.4, 6.8, -400]} s={[0.1, 0.1, 78]} c="#fef08a" e="#fed7aa" ei={1.7} />
        </group>
      ))}

      {/* 2. Grand Scenic Window Wall at North Terminus (z = -438) */}
      <B p={[0, 4, -438.5]} s={[30, 8, 0.6]} c="#1c130d" />
      <mesh position={[0, 4.4, -438.1]}>
        <planeGeometry args={[19, 6.6]} />
        <meshStandardMaterial
          map={horizonView}
          emissiveMap={horizonView}
          emissive="#ffffff"
          emissiveIntensity={0.9}
        />
      </mesh>
      {/* Window mullions & frames */}
      {[-9, -3, 3, 9].map((x) => (
        <B key={x} p={[x, 4.4, -438]} s={[0.18, 6.8, 0.3]} c="#1c130d" m={0.7} r={0.3} />
      ))}

      {/* 3. Concierge & Host Reception Desk */}
      <group position={[-6.2, 0, -405]}>
        {/* Curvilinear Dark Walnut Desk Body */}
        <B p={[0, 0.65, 0]} s={[1.5, 1.3, 6.4]} c="#452614" r={0.35} cast />
        {/* White Carrara Marble Waterfall Countertop */}
        <B p={[0.1, 1.32, 0]} s={[1.7, 0.08, 6.6]} c="#f8fafc" r={0.14} m={0.08} />
        {/* Back Feature Wall */}
        <B p={[-1.1, 2.9, 0]} s={[0.2, 4.6, 8.4]} c="#1c130d" />
        <Sign
          text="NamasteStay"
          sub="CURATED STAYS · AUTHENTIC REVIEWS · VERIFIED HOSTS"
          w={5.6}
          h={1.6}
          p={[-0.96, 3.3, 0]}
          rot={[0, Math.PI / 2, 0]}
          size={0.4}
          bg="#1c130d"
          color="#fef3c7"
          accent="#d4af37"
          glow={1.2}
        />
      </group>

      {/* Concierge Host NPC */}
      <Npc
        position={[-8.0, 0, -405]}
        yaw={Math.PI / 2}
        outfit={{ Purple: '#7f1d1d', White: '#fef3c7', LightBlue: '#1c130d', Hair: '#0f0b08' }}
      />

      {/* 4. Luxury Brass Ring Chandelier */}
      <group position={[0, 6.8, -400]}>
        <mesh rotation={[Math.PI / 2, 0, 0]}>
          <torusGeometry args={[2.4, 0.07, 12, 48]} />
          <meshStandardMaterial color="#d4af37" metalness={0.95} roughness={0.2} />
        </mesh>
        {Array.from({ length: 18 }, (_, i) => (
          <mesh
            key={i}
            position={[
              Math.cos((i / 18) * Math.PI * 2) * 2.4,
              -0.16,
              Math.sin((i / 18) * Math.PI * 2) * 2.4,
            ]}
          >
            <sphereGeometry args={[0.13, 12, 10]} />
            <meshStandardMaterial color="#fffbeb" emissive="#fef08a" emissiveIntensity={1.8} />
          </mesh>
        ))}
      </group>

      {/* 5. 5-Star Reviews & Owner Lock Elements */}
      <ReviewStars />
      <OwnerLock />
      <RoadmapPlaque />

      {/* 6. Museum Vitrine Project Screenshots */}
      {CARDS.map((c) => (
        <ListingCard key={c.src} {...c} />
      ))}

      {/* 7. Architectural Lobby Decor */}
      <LobbyDecor />

      {/* Interactive Project Hotspot for NamasteStay */}
      {NAMASTE && (
        <group position={[2.6, 1.4, -400]}>
          <Hotspot
            panel={NAMASTE}
            label="NamasteStay Details"
            hit={2.2}
            hitY={0.8}
            labelY={2.2}
            hint
          />
        </group>
      )}

      {/* 8. Cinematic Atmospheric Lighting */}
      <GlowLight position={[0, 6.2, -380]} color="#fed7aa" intensity={12} distance={30} />
      <GlowLight position={[0, 6.2, -400]} color="#fed7aa" intensity={14} distance={32} />
      <GlowLight position={[0, 6.2, -425]} color="#fed7aa" intensity={12} distance={30} />
      <GlowLight position={[11, 3.8, -401]} color="#fde047" intensity={9} distance={20} />
    </group>
  );
}
