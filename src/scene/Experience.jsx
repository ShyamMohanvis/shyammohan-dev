import { Suspense, lazy, useEffect, useState } from 'react';
import { Canvas } from '@react-three/fiber';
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
import Auditorium from './sets/Auditorium';
import Clinic from './sets/Clinic';
import CivicCity from './sets/CivicCity';
import Terminal from './sets/Terminal';
import Hotel from './sets/Hotel';
import Penthouse from './sets/Penthouse';

// Post-processing (grade, bloom, vignette, grain) is loaded on demand for capable devices
const Grade = lazy(() => import('./Grade'));

function ReadySignal() {
  useEffect(() => {
    setUI({ ready: true });
  }, []);
  return null;
}

// Procedural studio reflections (no HDR download): mirrors gold, glass and polished floors
function Reflections() {
  return (
    <Environment resolution={128} frames={1} environmentIntensity={0.55}>
      <Lightformer form="rect" intensity={2.4} position={[0, 6, -6]} scale={[14, 3, 1]} color="#ffe8cc" />
      <Lightformer form="rect" intensity={1.4} position={[-8, 3, 2]} scale={[6, 4, 1]} color="#b9d0ff" />
      <Lightformer form="rect" intensity={1.2} position={[8, 3, 2]} scale={[6, 4, 1]} color="#ffcf9a" />
      <Lightformer form="ring" intensity={1.6} position={[0, 8, 0]} scale={6} color="#ffffff" />
    </Environment>
  );
}

export default function Experience({ onFail }) {
  const low = story.tier === 'low';
  const [quality, setQuality] = useState(1);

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
      shadows={!low}
      dpr={low ? [0.75, 1.0] : [0.85, 1.35]}
      camera={{ fov: 38, near: 0.2, far: 450, position: [-3, 1, 5] }}
      gl={{
        antialias: !low,
        powerPreference: 'high-performance',
        alpha: false,
        toneMapping: GLOBAL.tone === 'AGX' ? AgXToneMapping : ACESFilmicToneMapping,
      }}
      onCreated={({ gl, scene, camera }) => {
        window.__camera = camera;
        window.__gl = gl;
        window.__story = story;
        window.__scene = scene;
        gl.domElement.addEventListener('webglcontextlost', (e) => {
          e.preventDefault();
          onFail?.('WebGL context lost');
        });
      }}
    >
      <AdaptiveDpr pixelated={false} />
      <PerformanceMonitor onDecline={() => setQuality(0)} onIncline={() => setQuality(1)} flipflops={2} />
      <Director />
      <CameraRig />
      <Suspense fallback={null}>
        <Reflections />
        <Atmosphere />
        <LightPool />
        <Character />
        <Zone {...ZONES.intro} margin={90}><Rooftop /></Zone>
        <Zone {...ZONES.achievement} margin={40}><Auditorium /></Zone>
        <Zone {...ZONES.medibridge} margin={40}><Clinic /></Zone>
        <Zone {...ZONES.civic} margin={60}><CivicCity /></Zone>
        <Zone {...ZONES.digimarg} margin={60}><Terminal /></Zone>
        <Zone {...ZONES.namaste} margin={40}><Hotel /></Zone>
        <Zone {...ZONES.final} margin={50}><Penthouse /></Zone>
        <ReadySignal />
      </Suspense>
      {!low && (
        <Suspense fallback={null}>
          <Grade quality={quality} />
        </Suspense>
      )}
    </Canvas>
  );
}
