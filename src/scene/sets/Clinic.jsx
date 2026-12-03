import { useLayoutEffect, useMemo, useRef } from 'react';
import { useFrame } from '@react-three/fiber';
import { CanvasTexture, Object3D, SRGBColorSpace } from 'three';
import { B, Plant, Sign, canvasTex, roundRect, useDispose } from '../kit';
import Npc from '../Npc';
import SandProp from '../SandProp';
import { GlowLight } from '../lights';
import { story } from '../../lib/store';
import { REPORT_SECTIONS } from '../../data/stories';
import { clamp, lerp, mulberry32, smoothstep } from '../../lib/world';

const KIOSK = [3.6, 1.25, -165];
const PATIENT = [-3.2, 0, -162];
const SHEETS = 26;

// 16-section report wall: cells light up as the report is "built".
function ReportWall() {
  const state = useMemo(() => {
    const c = document.createElement('canvas');
    c.width = 1536;
    c.height = 704;
    const tex = new CanvasTexture(c);
    tex.colorSpace = SRGBColorSpace;
    tex.anisotropy = 4;
    return { c, tex, last: -1 };
  }, []);
  useDispose(state.tex);

  const draw = (filled, banner) => {
    const g = state.c.getContext('2d');
    g.fillStyle = '#0a1a24';
    g.fillRect(0, 0, 1536, 704);

    // Header bar
    g.fillStyle = '#102e3b';
    g.fillRect(0, 0, 1536, 80);
    g.fillStyle = '#7dd3fc';
    g.font = '700 32px system-ui, sans-serif';
    g.fillText('MedInsight · Clinical Decision Support System · Evidence-Grounded Extraction', 48, 52);

    const cw = 342;
    const ch = 126;
    REPORT_SECTIONS.forEach((name, i) => {
      const x = 48 + (i % 4) * (cw + 24);
      const y = 104 + Math.floor(i / 4) * (ch + 20);
      const on = i < filled;
      roundRect(g, x, y, cw, ch, 12);
      g.fillStyle = on ? '#0e495a' : '#112530';
      g.fill();
      g.strokeStyle = on ? '#38bdf8' : '#1d3e4e';
      g.lineWidth = on ? 2.5 : 1.5;
      g.stroke();

      g.fillStyle = on ? '#38bdf8' : '#4d6b77';
      g.font = '700 22px system-ui, sans-serif';
      g.fillText(`${String(i + 1).padStart(2, '0')}`, x + 18, y + 36);

      g.fillStyle = on ? '#f0f9ff' : '#64748b';
      g.font = '600 23px system-ui, sans-serif';
      g.fillText(name, x + 18, y + 78, cw - 36);

      if (on) {
        g.fillStyle = '#34d399';
        g.font = '600 13px system-ui, sans-serif';
        g.fillText('● OCR VERIFIED & CITED', x + 18, y + 106);
      }
    });

    if (banner) {
      g.fillStyle = '#f59e0b';
      g.font = '600 24px system-ui, sans-serif';
      g.fillText('CLINICAL ADVISORY: AI assists and flags anomalies. Qualified medical practitioners retain prescribing & diagnostic authority.', 48, 672);
    }
    state.tex.needsUpdate = true;
  };

  useLayoutEffect(() => draw(0, false), []);
  useFrame(() => {
    const filled = Math.round(smoothstep(0.5, 0.8, story.seq) * 16);
    const banner = story.seq > 0.93;
    const key = filled * 2 + (banner ? 1 : 0);
    if (key !== state.last) {
      state.last = key;
      draw(filled, banner);
    }
  });

  return (
    <mesh position={[0, 3.4, -200.3]}>
      <planeGeometry args={[12, 5.5]} />
      <meshStandardMaterial map={state.tex} emissiveMap={state.tex} emissive="#fff" emissiveIntensity={0.95} roughness={0.35} />
    </mesh>
  );
}

// Paper reports: scattered, then flying into the upload kiosk.
function Papers() {
  const ref = useRef();
  const d = useMemo(() => new Object3D(), []);
  const sheets = useMemo(() => {
    const rng = mulberry32(5);
    return Array.from({ length: SHEETS }, () => {
      const a = rng() * Math.PI * 2;
      const r = 1.1 + rng() * 2.6;
      return {
        from: [PATIENT[0] + Math.cos(a) * r, 0.15 + rng() * 1.8, PATIENT[2] + Math.sin(a) * r],
        rot: [rng() * 3, rng() * 3, rng() * 3],
        delay: rng() * 0.35,
        phase: rng() * 6,
      };
    });
  }, []);

  useFrame(() => {
    const fly = story.seq;
    ref.current.visible = fly < 0.5;
    if (!ref.current.visible) return;
    sheets.forEach((s, i) => {
      const t = clamp((smoothstep(0.26, 0.46, fly) - s.delay * 0.5) / 0.65, 0, 1);
      const bob = Math.sin(story.time * 1.3 + s.phase) * 0.08 * (1 - t);
      const x = lerp(s.from[0], KIOSK[0], t);
      const y = lerp(s.from[1] + bob, KIOSK[1] + 0.2, t) + Math.sin(t * Math.PI) * 0.8;
      const z = lerp(s.from[2], KIOSK[2], t);
      d.position.set(x, y, z);
      d.rotation.set(s.rot[0] * (1 - t) + 0.3, s.rot[1] + story.time * 0.15 * (1 - t), s.rot[2] * (1 - t));
      d.scale.setScalar(1 - smoothstep(0.85, 1, t) * 0.9);
      d.updateMatrix();
      ref.current.setMatrixAt(i, d.matrix);
    });
    ref.current.instanceMatrix.needsUpdate = true;
  });

  return (
    <instancedMesh ref={ref} args={[undefined, undefined, SHEETS]} frustumCulled={false}>
      <boxGeometry args={[0.3, 0.015, 0.4]} />
      <meshStandardMaterial color="#f6f2e8" roughness={0.7} />
    </instancedMesh>
  );
}

// Doctor's clinical workstation with dual diagnostic monitors & charts
function DoctorWorkspace() {
  const chartTex = useMemo(
    () =>
      canvasTex(512, 320, (g, w, h) => {
        g.fillStyle = '#08121a';
        g.fillRect(0, 0, w, h);

        g.fillStyle = '#0e2b38';
        g.fillRect(0, 0, w, 28);
        g.fillStyle = '#38bdf8';
        g.font = '600 14px system-ui, sans-serif';
        g.fillText('ELECTRONIC HEALTH RECORD // FHIR R4', 16, 20);

        // Biomarker summary
        g.fillStyle = '#f0f9ff';
        g.font = '700 18px system-ui, sans-serif';
        g.fillText('PATIENT TIMELINE & VITALS', 16, 60);

        const vitals = [
          { k: 'Hemoglobin', v: '14.2 g/dL', ok: true },
          { k: 'Fasting Glucose', v: '98 mg/dL', ok: true },
          { k: 'Blood Pressure', v: '120/80 mmHg', ok: true },
          { k: 'Serum Creatinine', v: '0.9 mg/dL', ok: true },
        ];
        vitals.forEach((item, i) => {
          g.fillStyle = '#94a3b8';
          g.font = '500 14px monospace';
          g.fillText(item.k, 16, 95 + i * 26);
          g.fillStyle = '#34d399';
          g.fillText(item.v, 220, 95 + i * 26);
        });

        // Diagnostic recommendation panel
        g.fillStyle = 'rgba(56,189,248,0.15)';
        g.fillRect(16, 210, w - 32, 90);
        g.strokeStyle = '#38bdf8';
        g.lineWidth = 1.5;
        g.strokeRect(16, 210, w - 32, 90);

        g.fillStyle = '#38bdf8';
        g.font = '700 14px system-ui, sans-serif';
        g.fillText('AI CLINICAL DECISION SUPPORT:', 26, 235);
        g.fillStyle = '#e2e8f0';
        g.font = '500 13px system-ui, sans-serif';
        g.fillText('No contraindications detected. Follow standard dosage.', 26, 260);
        g.fillText('Evidence source: Lab Panel #4892 · Verified by OCR', 26, 282);
      }),
    [],
  );
  useDispose(chartTex);

  return (
    <group position={[9.2, 0, -170]} rotation={[0, -0.6, 0]}>
      {/* Executive Medical Consultation Desk */}
      <B p={[0, 0.78, 0]} s={[2.6, 0.08, 1.3]} c="#e6ecee" r={0.3} m={0.1} cast />
      {[-1, 1].map((s) => (
        <B key={s} p={[s * 1.2, 0.38, 0]} s={[0.08, 0.76, 1.1]} c="#4a90a4" m={0.7} r={0.25} />
      ))}
      <B p={[0, 0.3, 0]} s={[2.2, 0.45, 0.04]} c="#d1dee2" r={0.4} />

      {/* Primary EHR Diagnostic Monitor */}
      <group position={[-0.45, 1.35, 0]}>
        <B p={[0, 0, 0]} s={[1.1, 0.68, 0.04]} c="#1b252c" m={0.8} />
        <mesh position={[0, 0, 0.025]}>
          <planeGeometry args={[1.05, 0.64]} />
          <meshStandardMaterial map={chartTex} emissiveMap={chartTex} emissive="#fff" emissiveIntensity={0.9} roughness={0.3} />
        </mesh>
        <mesh position={[0, -0.42, -0.05]}>
          <cylinderGeometry args={[0.03, 0.03, 0.2, 8]} />
          <meshStandardMaterial color="#2d3840" metalness={0.8} />
        </mesh>
      </group>

      {/* Secondary Medical Imaging / DICOM Display */}
      <group position={[0.62, 1.35, 0.08]} rotation={[0, -0.28, 0]}>
        <B p={[0, 0, 0]} s={[0.9, 0.68, 0.04]} c="#1b252c" m={0.8} />
        <mesh position={[0, 0, 0.025]}>
          <planeGeometry args={[0.85, 0.64]} />
          <meshStandardMaterial color="#07121b" emissive="#0284c7" emissiveIntensity={0.7} />
        </mesh>
        <mesh position={[0, -0.42, -0.05]}>
          <cylinderGeometry args={[0.03, 0.03, 0.2, 8]} />
          <meshStandardMaterial color="#2d3840" metalness={0.8} />
        </mesh>
      </group>

      {/* Ergonomic Doctor Consultation Chair */}
      <group position={[0, 0, 0.82]} rotation={[0, Math.PI, 0]}>
        <B p={[0, 0.52, 0]} s={[0.58, 0.08, 0.54]} c="#1f657a" r={0.7} cast />
        <B p={[0, 0.92, -0.24]} s={[0.54, 0.72, 0.08]} c="#1f657a" r={0.7} cast />
        <mesh position={[0, 0.26, 0]}>
          <cylinderGeometry args={[0.04, 0.04, 0.48, 8]} />
          <meshStandardMaterial color="#222" metalness={0.8} />
        </mesh>
      </group>
    </group>
  );
}

function Portals() {
  const group = useRef();
  const nodes = [
    ['Patient', '#4aa7b5', -6.2], ['Doctor', '#3d7cc9', -2.1], ['Nurse', '#6fae5a', 2.1], ['Hospital ops', '#d6483b', 6.2],
  ];

  useFrame(() => {
    const t = smoothstep(0.82, 0.92, story.seq);
    group.current.scale.setScalar(Math.max(0.0001, t));
    group.current.visible = t > 0.001;
    group.current.position.y = Math.sin(story.time * 1.2) * 0.05;
  });

  return (
    <group ref={group} position={[0, 0, -186]}>
      <mesh position={[0, 3.2, 0]}>
        <sphereGeometry args={[0.45, 20, 16]} />
        <meshStandardMaterial color="#fff" emissive="#9fd4e4" emissiveIntensity={1.2} />
      </mesh>
      {nodes.map(([label, color, x], i) => (
        <group key={label}>
          <mesh position={[x, 1.7, 0]}>
            <boxGeometry args={[1.5, 1, 0.08]} />
            <meshStandardMaterial color="#10222b" emissive={color} emissiveIntensity={0.5} roughness={0.3} />
          </mesh>
          <Sign text={label} w={1.4} h={0.5} p={[x, 1.7, 0.06]} size={0.38} font="system-ui, sans-serif" bg="#10222b" color="#fff" glow={1.1} />
          <mesh position={[x / 2, 2.45 + (i % 2) * 0.05, 0]} rotation={[0, 0, Math.atan2(1.5, x) + Math.PI / 2]}>
            <cylinderGeometry args={[0.025, 0.025, Math.hypot(x, 1.5), 6]} />
            <meshBasicMaterial color={color} />
          </mesh>
        </group>
      ))}
    </group>
  );
}

function Medicines() {
  const g = useRef();
  useFrame(() => {
    const t = smoothstep(0.7, 0.78, story.seq) * (1 - smoothstep(0.9, 0.95, story.seq));
    g.current.scale.setScalar(Math.max(0.0001, t));
  });

  return (
    <group ref={g} position={[6.2, 0, -172]}>
      <B p={[0, 0.5, 0]} s={[2.6, 0.08, 1.2]} c="#d9e2e5" r={0.3} />
      <B p={[-1.1, 0.25, 0]} s={[0.1, 0.5, 1]} c="#9fb0b5" />
      <B p={[1.1, 0.25, 0]} s={[0.1, 0.5, 1]} c="#9fb0b5" />
      <B p={[-0.6, 0.85, 0]} s={[0.7, 0.55, 0.3]} c="#c9382f" r={0.4} cast />
      <Sign text="₹160" sub="BRANDED · 5" w={0.9} h={0.45} p={[-0.6, 1.4, 0.2]} size={0.5} font="system-ui, sans-serif" bg="#2a1210" color="#fff" accent="#f4b2a8" />
      <B p={[0.6, 0.85, 0]} s={[0.7, 0.55, 0.3]} c="#2f8a57" r={0.4} cast />
      <Sign text="₹38" sub="JAN AUSHADHI · 10" w={0.9} h={0.45} p={[0.6, 1.4, 0.2]} size={0.5} font="system-ui, sans-serif" bg="#0f2418" color="#fff" accent="#a9e6c0" />
    </group>
  );
}

// Scene 03: the healthcare world (AI MediBridge).
export default function Clinic() {
  const scan = useRef();

  useFrame(() => {
    scan.current.material.emissiveIntensity = 0.4 + smoothstep(0.24, 0.5, story.seq) * (0.8 + Math.sin(story.time * 8) * 0.5);
  });

  return (
    <group>
      {/* Polished Hospital Terrazzo Floor */}
      <B p={[0, -0.05, -162]} s={[32, 0.1, 80]} c="#dfe7ea" r={0.24} m={0.05} surf="terrazzo" tile={2.2} />
      {/* Clinical Acoustical Ceiling with Flush Lighting Grid */}
      <B p={[0, 7, -162]} s={[32, 0.3, 80]} c="#eef3f4" r={0.9} />
      {[-1, 1].map((s) => (
        <group key={s}>
          <B p={[s * 16, 3.5, -162]} s={[0.5, 7, 80]} c="#e9f0f2" r={0.8} />
          <B p={[s * 15.7, 1.2, -162]} s={[0.1, 0.35, 78]} c="#4aa7b5" e="#4aa7b5" ei={0.3} />
          {Array.from({ length: 8 }, (_, i) => (
            <B key={i} p={[s * 15.6, 3.6, -130 - i * 9]} s={[0.1, 2.2, 3.4]} c="#cfe3e8" e="#bfe4ee" ei={0.5} />
          ))}
        </group>
      ))}

      {/* Modern Recessed Linear Ceiling Trough Lights */}
      {[-9, -3, 3, 9].map((x) => (
        <B key={x} p={[x, 6.8, -162]} s={[0.45, 0.1, 74]} c="#fff" e="#f6fbff" ei={1.1} />
      ))}

      {/* Back Wall + Frame for the Report Screen */}
      <B p={[0, 3.5, -201]} s={[32, 7, 0.6]} c="#e9f0f2" r={0.8} />
      <B p={[0, 3.4, -200.6]} s={[12.6, 6.1, 0.15]} c="#0b1a21" r={0.4} m={0.5} />
      <ReportWall />
      <B p={[0, 0.9, -122.8]} s={[32, 1.8, 0.4]} c="#e9f0f2" />
      <B p={[-12.5, 3.5, -122.8]} s={[7, 7, 0.4]} c="#e9f0f2" />
      <B p={[12.5, 3.5, -122.8]} s={[7, 7, 0.4]} c="#e9f0f2" />

      {/* Reception Station with Glowing Medical Emblem */}
      <group position={[-10, 0, -186]}>
        <B p={[0, 0.55, 0]} s={[5, 1.1, 1.2]} c="#f6f9fa" r={0.3} cast />
        <B p={[0, 1.12, 0]} s={[5.1, 0.08, 1.3]} c="#4aa7b5" r={0.25} m={0.2} />
        {/* Backlit Medical Cross */}
        <group position={[0, 0.55, 0.62]}>
          <B p={[0, 0, 0]} s={[0.16, 0.5, 0.04]} c="#38bdf8" e="#38bdf8" ei={1.4} />
          <B p={[0, 0, 0]} s={[0.5, 0.16, 0.04]} c="#38bdf8" e="#38bdf8" ei={1.4} />
        </group>
        <Sign text="MediBridge Clinic" sub="SMART HOSPITAL COORDINATION DESK" w={3.6} h={1.1} p={[0, 3.2, -0.8]} size={0.38} font="system-ui, sans-serif" bg="#0c1e28" color="#e9f8fc" accent="#38bdf8" glow={1.1} />
      </group>

      {/* Upgraded Waiting Lounge Chairs */}
      {[-12.5, -9.5, -6.5].map((x) => (
        <group key={x} position={[x, 0, -152]}>
          {/* Contoured Ergonomic Seat */}
          <B p={[0, 0.42, 0]} s={[1.1, 0.08, 0.7]} c="#1f657a" r={0.6} cast />
          <B p={[0, 0.82, -0.32]} s={[1.1, 0.72, 0.08]} c="#1f657a" r={0.6} cast />
          {/* Chrome Sled Base */}
          {[-0.5, 0.5].map((s) => (
            <B key={s} p={[s, 0.2, 0]} s={[0.04, 0.4, 0.65]} c="#94a3b8" m={0.9} r={0.2} />
          ))}
        </group>
      ))}

      {/* Document Upload & OCR Kiosk */}
      <group position={[KIOSK[0], 0, KIOSK[2]]} rotation={[0, -0.6, 0]}>
        <B p={[0, 0.8, 0]} s={[1.1, 1.6, 0.75]} c="#f1f6f7" r={0.3} cast />
        <B p={[0, 1.35, 0.38]} s={[0.85, 0.54, 0.02]} c="#08171f" e="#38bdf8" ei={0.9} />
        <B p={[0, 1.05, 0.52]} s={[0.95, 0.06, 0.45]} c="#cdd9dc" />
        <mesh ref={scan} position={[0, 1.25, 0.52]}>
          <boxGeometry args={[0.85, 0.02, 0.04]} />
          <meshStandardMaterial color="#9fe3ff" emissive="#38bdf8" emissiveIntensity={0.6} />
        </mesh>
        <Sign text="OCR INGESTION" sub="TESSERACT + GEMINI VISION FALLBACK" w={0.95} h={0.38} p={[0, 1.62, 0.42]} size={0.46} font="system-ui, sans-serif" bg="#08171f" color="#e9f8fc" accent="#38bdf8" />
      </group>

      {/* Patient Waiting */}
      <Npc position={PATIENT} yaw={Math.PI / 2} outfit={{ Purple: '#4a8c7a', White: '#f0ece2', LightBlue: '#58606c', Hair: '#2a2420' }} />
      <Papers />

      {/* Doctor Workspace */}
      <DoctorWorkspace />

      {/* Architectural Plants */}
      <Plant p={[-14, 0, -140]} s={1.6} c="#3a7550" />
      <Plant p={[14, 0, -146]} s={1.6} c="#3a7550" />
      <Plant p={[-14, 0, -195]} s={1.5} c="#3a7550" />
      <Plant p={[14, 0, -192]} s={1.6} c="#3a7550" />
      <SandProp name="snake-plant" position={[-5.9, 0, -155.5]} />

      {/* Corridor Signage */}
      <Sign text="Clinical Intelligence Hub" sub="FOLLOW THE ILLUMINATED BLUE WAYFINDING LINE" w={6.2} h={0.95} p={[10, 4.6, -154]} rot={[0, -Math.PI / 2 + 0.05, 0]} size={0.34} font="system-ui, sans-serif" bg="#0c1e28" color="#e9f8fc" accent="#38bdf8" />
      <B p={[0, 0.03, -165]} s={[0.4, 0.02, 60]} c="#38bdf8" e="#38bdf8" ei={0.8} />

      {/* Nurse Receptionist */}
      <Npc position={[-11.4, 0, -184]} yaw={Math.PI / 2} outfit={{ Purple: '#f4f9fa', White: '#f4f9fa', LightBlue: '#38bdf8', Hair: '#1f1a16' }} />

      <Medicines />
      <Portals />

      <GlowLight position={[0, 4, -150]} color="#dff3ff" intensity={5} distance={26} />
      <GlowLight position={[0, 4, -180]} color="#dff3ff" intensity={5} distance={26} />
      <GlowLight position={[3.6, 2.5, -165]} color="#8fd8ff" intensity={6} distance={12} />
      <GlowLight position={[9.2, 2.8, -170]} color="#7dd3fc" intensity={7} distance={14} />
    </group>
  );
}
