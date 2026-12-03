import { Suspense, lazy, useEffect, useState } from 'react';
import { Canvas, useThree } from '@react-three/fiber';
import { AdaptiveDpr, Environment, Lightformer, PerformanceMonitor } from '@react-three/drei';
import { ACESFilmicToneMapping, AgXToneMapping } from 'three';
import { story, setUI } from '../lib/store';
import { ZONES } from '../lib/world';
import { GLOBAL } from '../lib/look';
import Director from './Director';
import CameraRig from './CameraRig';
import Atmosphere from './Atmosphere';
import Character from './Character';
import { LightPool } from './lights';
import Zone from './Zone';
import Rooftop from './sets/Rooftop';
const Auditorium = lazy(() => import('./sets/Auditorium'));
const Clinic = lazy(() => import('./sets/Clinic'));
const CivicCity = lazy(() => import('./sets/CivicCity'));
const Terminal = lazy(() => import('./sets/Terminal'));
const Hotel = lazy(() => import('./sets/Hotel'));
const Penthouse = lazy(() => import('./sets/Penthouse'));

// Post-processing (grade, bloom, vignette, grain) is loaded on demand for capable devices
const Grade = lazy(() => import('./Grade'));

function ReadySignal() {
  useEffect(() => {
    // Let the loaded world render before removing the entry screen.
    let next;
    const first = requestAnimationFrame(() => {
      next = requestAnimationFrame(() => setUI({ ready: true }));
    });
    return () => {
      cancelAnimationFrame(first);
      cancelAnimationFrame(next);
    };
  }, []);
  return null;
}

// Procedural studio reflections (no HDR download): mirrors gold, glass and polished floors
function Reflections({ low }) {
  return (
    <Environment resolution={low ? 64 : 128} frames={1} environmentIntensity={0.47}>
      <Lightformer form="rect" intensity={2.4} position={[0, 6, -6]} scale={[14, 3, 1]} color="#ffe8cc" />
      <Lightformer form="rect" intensity={1.4} position={[-8, 3, 2]} scale={[6, 4, 1]} color="#b9d0ff" />
      <Lightformer form="rect" intensity={1.2} position={[8, 3, 2]} scale={[6, 4, 1]} color="#ffcf9a" />
      <Lightformer form="ring" intensity={1.6} position={[0, 8, 0]} scale={6} color="#ffffff" />
    </Environment>
  );
}

function ContextRecovery({ onFail }) {
  const canvas = useThree((state) => state.gl.domElement);
  useEffect(() => {
    const lost = (event) => {
      event.preventDefault();
      onFail();
    };
    canvas.addEventListener('webglcontextlost', lost);
    return () => canvas.removeEventListener('webglcontextlost', lost);
  }, [canvas, onFail]);
  return null;
}

export default function Experience({ onFail }) {
  const low = story.tier === 'low';
  const high = story.tier === 'high';
  const [quality, setQuality] = useState(high);
  const fullQuality = high && quality;

  useEffect(() => {
    const onMove = (e) => {
      story.pointer.x = (e.clientX / window.innerWidth) * 2 - 1;
      story.pointer.y = -((e.clientY / window.innerHeight) * 2 - 1);
    };
    window.addEventListener('pointermove', onMove, { passive: true });
    return () => window.removeEventListener('pointermove', onMove);
  }, []);

  return (
    <Canvas
      className="stage"
      shadows={fullQuality ? 'percentage' : false}
      dpr={fullQuality ? [0.85, 1.35] : low ? [0.7, 1] : [0.8, 1.05]}
      camera={{ fov: 38, near: 0.2, far: 450, position: [-3, 1, 5] }}
      gl={{
        antialias: high,
        powerPreference: high ? 'high-performance' : 'default',
        alpha: false,
        toneMapping: GLOBAL.tone === 'AGX' ? AgXToneMapping : ACESFilmicToneMapping,
      }}
      onCreated={({ gl, scene, camera }) => {
        if (import.meta.env.DEV) Object.assign(window, { __camera: camera, __gl: gl, __story: story, __scene: scene });
      }}
    >
      <AdaptiveDpr pixelated={false} />
      <ContextRecovery onFail={onFail} />
      {fullQuality && <PerformanceMonitor onDecline={() => setQuality(false)} />}
      <Director />
      <CameraRig />
      <Suspense fallback={null}>
        <Reflections low={low} />
        <Atmosphere />
        <LightPool />
        <Character />
        <Zone {...ZONES.intro} margin={90} arrival><Rooftop /></Zone>
        <Zone {...ZONES.achievement} margin={40}><Auditorium /></Zone>
        <Zone {...ZONES.medibridge} margin={40}><Clinic /></Zone>
        <Zone {...ZONES.civic} margin={60}><CivicCity /></Zone>
        <Zone {...ZONES.digimarg} margin={60}><Terminal /></Zone>
        <Zone {...ZONES.namaste} margin={40}><Hotel /></Zone>
        <Zone {...ZONES.final} margin={50}><Penthouse /></Zone>
        <ReadySignal />
      </Suspense>
      {fullQuality && (
        <Suspense fallback={null}>
          <Grade />
        </Suspense>
      )}
    </Canvas>
  );
}
