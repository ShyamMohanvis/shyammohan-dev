import { useMemo, useRef } from 'react';
import { useFrame } from '@react-three/fiber';
import { DoubleSide } from 'three';
import { B, GlassRailing, Pergola, Plant, Sign, Skyline, canvasTex, useDispose } from '../kit';
import Hotspot from '../Hotspot';
import SandProp from '../SandProp';
import { GlowLight } from '../lights';
import { story } from '../../lib/store';
import { PROFILE } from '../../data/content';

export const RESUME_PANEL = { id: 'resume', type: 'resume' };

// Luxury Illuminated 3D Résumé Showcase
function ResumeDossier() {
  const g = useRef();
  const tex = useMemo(
    () =>
      canvasTex(720, 960, (c, w, h) => {
        // Luxury ivory textured paper background
        c.fillStyle = '#faf7f2';
        c.fillRect(0, 0, w, h);

        // Header bar
        c.fillStyle = '#1c1510';
        c.fillRect(0, 0, w, 18);

        // Name & Identity
        c.fillStyle = '#1c1510';
        c.font = '700 48px Georgia, serif';
        c.fillText('SHYAM MOHAN', 48, 86);
        c.fillText('VISHWAKARMA', 48, 140);

        c.fillStyle = '#c27830';
        c.font = '700 20px system-ui, sans-serif';
        c.fillText('FULL-STACK SDE · AI & ML UNDERGRADUATE', 48, 184);

        // Education
        c.fillStyle = '#1c1510';
        c.font = '700 24px system-ui, sans-serif';
        c.fillText('EDUCATION & CREDENTIALS', 48, 252);
        c.fillStyle = '#443a32';
        c.font = '500 20px system-ui, sans-serif';
        c.fillText('B.Tech CSE (AI & ML) · NIET Greater Noida (2023–2027)', 48, 288);
        c.fillText('CGPA: 8.0 · Infosys Springboard ReactJS Certified', 48, 318);

        // Key Milestone
        c.fillStyle = '#1c1510';
        c.font = '700 24px system-ui, sans-serif';
        c.fillText('KEY ACHIEVEMENTS', 48, 386);
        c.fillStyle = '#443a32';
        c.font = '500 20px system-ui, sans-serif';
        c.fillText('Global AI Summit Hackathon — 2nd Runner-Up (₹15,000)', 48, 422);
        c.fillText('Smart India Hackathon 2025 Finalist (DigiMARG)', 48, 452);
        c.fillText('Machine Learning Intern @ EliteTech Intern (Python/Scikit)', 48, 482);

        // Core Projects
        c.fillStyle = '#1c1510';
        c.font = '700 24px system-ui, sans-serif';
        c.fillText('VERIFIED PRODUCTION PROJECTS', 48, 550);
        c.fillStyle = '#443a32';
        c.font = '500 20px system-ui, sans-serif';
        c.fillText('1. AI MediBridge · Clinical Decision Support Monorepo', 48, 586);
        c.fillText('2. CivicLens AI · Civic Grievance Triage Platform', 48, 616);
        c.fillText('3. DigiMARG · Real-Time Bus & Fleet Telemetry System', 48, 646);
        c.fillText('4. NamasteStay · Full-Stack Accommodation Platform', 48, 676);

        // Technical Skills
        c.fillStyle = '#1c1510';
        c.font = '700 24px system-ui, sans-serif';
        c.fillText('TECHNICAL SKILLS', 48, 744);
        c.fillStyle = '#443a32';
        c.font = '500 19px system-ui, sans-serif';
        c.fillText('Java · JavaScript · TypeScript · Python · React 19', 48, 780);
        c.fillText('Node.js · Express · MongoDB · Three.js · Tailwind CSS', 48, 808);

        // Gold Seal Badge
        c.fillStyle = '#d4af37';
        c.beginPath();
        c.arc(w - 100, 110, 42, 0, Math.PI * 2);
        c.fill();
        c.fillStyle = '#1c1510';
        c.font = '700 14px system-ui, sans-serif';
        c.textAlign = 'center';
        c.fillText('VERIFIED', w - 100, 108);
        c.fillText('PORTFOLIO', w - 100, 126);
        c.textAlign = 'left';
      }),
    [],
  );
  useDispose(tex);

  useFrame(() => {
    if (g.current) {
      g.current.rotation.y = Math.sin(story.time * 0.5) * 0.18;
      g.current.position.y = 2.2 + Math.sin(story.time * 1.4) * 0.05;
    }
  });

  return (
    <group position={[3.6, 0, -478]}>
      {/* Dark Walnut & Brushed Brass Plinth */}
      <B p={[0, 0.55, 0]} s={[1.3, 1.1, 1.3]} c="#1f1813" r={0.3} m={0.4} cast />
      <B p={[0, 1.12, 0]} s={[1.35, 0.05, 1.35]} c="#d4af37" e="#d4af37" ei={1.2} />

      <Hotspot panel={RESUME_PANEL} label="Download Résumé" hit={1.4} hitY={2.2} labelY={3.5} hint>
        <group ref={g} position={[0, 2.2, 0]}>
          <mesh castShadow>
            <planeGeometry args={[1.3, 1.73]} />
            <meshStandardMaterial
              map={tex}
              emissiveMap={tex}
              emissive="#ffffff"
              emissiveIntensity={0.65}
              side={DoubleSide}
              roughness={0.4}
            />
          </mesh>
          {/* Subtle back panel */}
          <mesh position={[0, 0, -0.01]}>
            <planeGeometry args={[1.32, 1.75]} />
            <meshStandardMaterial color="#2d221a" roughness={0.7} />
          </mesh>
        </group>
      </Hotspot>
    </group>
  );
}

// Scene 07: The Final Destination (Sunrise Penthouse Terrace)
export default function Penthouse() {
  return (
    <group>
      {/* 1. Main Architectural Hardwood Terrace (Width: 32m, Length: 76m) */}
      <B p={[0, -0.05, -473]} s={[32, 0.1, 76]} c="#4a3526" r={0.35} m={0.06} surf="wood" tile={2} />

      {/* Central Polished Slate Promenade */}
      <B p={[0, 0.01, -473]} s={[8.5, 0.02, 74]} c="#25272e" r={0.25} m={0.3} surf="slate" tile={3} />

      {/* Perimeter Warm LED Kickplate Channels */}
      {[-1, 1].map((s) => (
        <B key={s} p={[s * 15.6, 0.03, -473]} s={[0.06, 0.04, 74]} c="#fed7aa" e="#fdba74" ei={1.4} />
      ))}

      {/* 2. Panoramic Floor-to-Ceiling Sunrise Glass Mullion Wall at South Edge */}
      <B p={[0, 7.6, -473]} s={[32, 0.4, 76]} c="#1c1611" r={0.9} />
      {[-8, 0, 8].map((x) => (
        <B key={x} p={[x, 7.35, -473]} s={[0.6, 0.06, 70]} c="#fed7aa" e="#fed7aa" ei={1.4} />
      ))}

      {/* Side Architectural Enclosure Walls */}
      {[-1, 1].map((s) => (
        <group key={s}>
          <B p={[s * 15.8, 3.8, -473]} s={[0.6, 7.6, 76]} c="#1c1611" r={0.8} />
          {Array.from({ length: 11 }, (_, i) => (
            <B
              key={i}
              p={[s * 15.4, 5.2, -438 - i * 7.0]}
              s={[0.1, 0.9, 3.2]}
              c="#fef3c7"
              e="#fed7aa"
              ei={1.2}
            />
          ))}
        </group>
      ))}

      {/* 3. Frameless Glass Balustrade at the Sunrise Terrace Overlook (z = -510) */}
      <GlassRailing length={31} p={[0, 0, -508]} rot={[0, 0, 0]} />

      {/* 4. Expansive City Skyline in the Golden Sunrise Horizon */}
      <Skyline box={[-220, 220, -700, -520]} y0={-140} hMin={90} hMax={240} seed={31} count={95} />
      <Skyline box={[-220, 220, -700, -520]} y0={-140} hMin={90} hMax={190} seed={37} count={65} />

      {/* Rising Sun Orb in the Horizon */}
      <mesh position={[45, 68, -580]}>
        <sphereGeometry args={[10, 32, 24]} />
        <meshBasicMaterial color="#ffedd5" fog={false} />
      </mesh>

      {/* Volumetric Morning Glow Sphere */}
      <mesh position={[45, 68, -579]}>
        <sphereGeometry args={[24, 24, 18]} />
        <meshBasicMaterial color="#fed7aa" transparent opacity={0.22} depthWrite={false} fog={false} />
      </mesh>

      {/* 5. Architectural Lounge & Pergola */}
      <Pergola p={[-6.8, 0, -480]} w={7} d={9} h={3.8} />

      {/* Penthouse Outdoor Lounge Seating */}
      <group position={[-6.8, 0, -480]}>
        {/* Modern Linear Fire Pit Table */}
        <B p={[0, 0.45, 0]} s={[1.2, 0.5, 4.2]} c="#1e2026" metalness={0.7} roughness={0.3} cast />
        {/* Fire Glass Embers Channel */}
        <B p={[0, 0.72, 0]} s={[0.5, 0.05, 3.4]} c="#ff9a2b" e="#ff7a10" ei={2.2} />

        {/* Modular Lounge Sofas around Fire Pit */}
        {[-1, 1].map((s) => (
          <group key={s} position={[s * 2.2, 0, 0]}>
            <B p={[0, 0.4, 0]} s={[1.1, 0.5, 4.4]} c="#35261c" r={0.7} cast />
            <B p={[s * 0.45, 0.9, 0]} s={[0.24, 0.65, 4.4]} c="#281c15" r={0.7} />
          </group>
        ))}
      </group>

      {/* 6. Tropical Architectural Planters */}
      <Plant p={[13.2, 0, -502]} s={2.0} />
      <Plant p={[-13.2, 0, -502]} s={1.9} c="#2f5e3b" />
      <Plant p={[13.2, 0, -450]} s={1.8} />
      <Plant p={[-13.2, 0, -450]} s={1.8} c="#2f5e3b" />
      <SandProp name="snake-plant" position={[-3.5, 0, -477.4]} rotation={[0, 0.2, 0]} />

      {/* 7. Interactive Résumé Dossier */}
      <ResumeDossier />

      {/* 8. Grand Illuminated Partnership Marquee */}
      <Sign
        text="Let us build the future together."
        sub={`${PROFILE.name.toUpperCase()} · SOFTWARE DEVELOPMENT ENGINEER`}
        w={8.8}
        h={1.7}
        p={[-6, 5.6, -507.2]}
        size={0.42}
        font="Georgia, serif"
        bg="#0d0b0a"
        color="#fef3c7"
        accent="#d4af37"
        glow={1.3}
      />

      {/* 9. Cinematic Sunrise Lighting */}
      <GlowLight position={[-6, 4.5, -480]} color="#fed7aa" intensity={18} distance={32} />
      <GlowLight position={[3.6, 3.5, -478]} color="#fde047" intensity={12} distance={20} />
      <GlowLight position={[0, 6, -500]} color="#fed7aa" intensity={16} distance={34} />
    </group>
  );
}
