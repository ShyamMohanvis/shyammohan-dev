import { useEffect, useMemo, useRef } from 'react';
import { useFrame, useThree } from '@react-three/fiber';
import { AdditiveBlending, BackSide, Color, Fog, Vector3 } from 'three';
import { story } from '../lib/store';
import { PALETTES, lerp, mulberry32, smoothstep } from '../lib/world';
import { GLOBAL, blendGrade, newGrade } from '../lib/look';

const pal = PALETTES.map((p) => ({
  ...p,
  top: new Color(p.top),
  horizon: new Color(p.horizon),
  fog: new Color(p.fog),
  sun: new Color(p.sun),
  hemiSky: new Color(p.hemiSky),
  hemiGround: new Color(p.hemiGround),
  sunDir: new Vector3(...p.sunDir).normalize(),
}));

const SKY_VERT = /* glsl */ `
  varying vec3 vDir;
  void main() {
    vDir = normalize(position);
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
  }
`;
const SKY_FRAG = /* glsl */ `
  uniform vec3 uTop; uniform vec3 uHorizon; uniform vec3 uFog; uniform vec3 uSun; uniform vec3 uSunDir;
  uniform float uHaze;
  varying vec3 vDir;
  void main() {
    vec3 dir = normalize(vDir);
    float h = dir.y;
    vec3 c = mix(uFog, uHorizon, smoothstep(-0.02, 0.14, h));
    c = mix(c, uTop, smoothstep(0.08, 0.75, h));
    float s = max(dot(dir, uSunDir), 0.0);
    float bands = sin(h * 36.0 + dir.x * 3.5 + sin(dir.z * 7.0)) * 0.5 + 0.5;
    float veil = smoothstep(0.52, 0.98, bands) * smoothstep(0.02, 0.15, h) * (1.0 - smoothstep(0.24, 0.55, h));
    c = mix(c, mix(uHorizon, uSun, s * 0.45), veil * uHaze * 0.22);
    c += uSun * (pow(s, 6.0) * 0.14 + pow(s, 64.0) * 0.34 + pow(s, 900.0) * 1.45);
    gl_FragColor = vec4(c, 1.0);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }
`;

const cur = {
  top: new Color(), horizon: new Color(), fog: new Color(), sun: new Color(),
  hemiSky: new Color(), hemiGround: new Color(), sunDir: new Vector3(),
  near: 10, far: 100, sunI: 1, hemiI: 1, stars: 0, haze: 0,
};
const hazeAt = [0.85, 0, 0, 0.7, 0.55, 0, 1];

function blend(p) {
  let i = 0;
  while (i < pal.length - 2 && p > pal[i + 1].at) i++;
  const a = pal[i];
  const b = pal[i + 1];
  const mid = (a.at + b.at) / 2;
  const t = smoothstep(mid - 0.04, mid + 0.04, p);
  cur.top.lerpColors(a.top, b.top, t);
  cur.horizon.lerpColors(a.horizon, b.horizon, t);
  cur.fog.lerpColors(a.fog, b.fog, t);
  cur.sun.lerpColors(a.sun, b.sun, t);
  cur.hemiSky.lerpColors(a.hemiSky, b.hemiSky, t);
  cur.hemiGround.lerpColors(a.hemiGround, b.hemiGround, t);
  cur.sunDir.lerpVectors(a.sunDir, b.sunDir, t).normalize();
  cur.near = lerp(a.near, b.near, t);
  cur.far = lerp(a.far, b.far, t);
  cur.sunI = lerp(a.sunI, b.sunI, t);
  cur.hemiI = lerp(a.hemiI, b.hemiI, t);
  cur.stars = lerp(a.stars, b.stars, t);
  cur.haze = lerp(hazeAt[i], hazeAt[i + 1], t);
}

export default function Atmosphere() {
  const { scene, gl } = useThree();
  const sky = useRef();
  const stars = useRef();
  const sun = useRef();
  const fill = useRef();
  const rim = useRef();
  const hemi = useRef();
  const grade = useMemo(newGrade, []);
  const high = story.tier === 'high';

  const skyUniforms = useMemo(
    () => ({
      uTop: { value: new Color() }, uHorizon: { value: new Color() }, uFog: { value: new Color() },
      uSun: { value: new Color() }, uSunDir: { value: new Vector3() }, uHaze: { value: 0 },
    }),
    [],
  );

  const starPositions = useMemo(() => {
    const rng = mulberry32(7);
    const n = high ? 850 : 450;
    const arr = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {
      const u = rng() * 2 - 1;
      const a = rng() * Math.PI * 2;
      const r = Math.sqrt(1 - u * u);
      arr[i * 3] = Math.cos(a) * r * 330;
      arr[i * 3 + 1] = Math.abs(u) * 330 * 0.9 + 20;
      arr[i * 3 + 2] = Math.sin(a) * r * 330;
    }
    return arr;
  }, [high]);

  useEffect(() => {
    scene.fog = new Fog('#000000', 10, 100);
    const light = sun.current;
    const f = fill.current;
    const r = rim.current;
    if (light && f && r) {
      scene.add(light.target, f.target, r.target);
    }
    return () => {
      scene.fog = null;
      if (light && f && r) {
        scene.remove(light.target, f.target, r.target);
      }
    };
  }, [scene]);

  useFrame((state) => {
    blend(story.progress);
    blendGrade(story.progress, grade);
    const intro = story.entered ? 1 : story.intro;
    gl.toneMappingExposure = lerp(0.85, 1.05, intro) * grade.exposure * GLOBAL.baseExposure;

    if (scene.fog) {
      scene.fog.color.copy(cur.fog);
      scene.fog.near = cur.near;
      scene.fog.far = cur.far;
    }

    skyUniforms.uTop.value.copy(cur.top);
    skyUniforms.uHorizon.value.copy(cur.horizon);
    skyUniforms.uFog.value.copy(cur.fog);
    skyUniforms.uSun.value.copy(cur.sun);
    skyUniforms.uSunDir.value.copy(cur.sunDir);
    skyUniforms.uHaze.value = cur.haze;

    if (sky.current) {
      sky.current.position.copy(state.camera.position);
    }

    if (stars.current) {
      stars.current.position.copy(state.camera.position);
      stars.current.material.opacity = cur.stars;
      stars.current.visible = cur.stars > 0.02;
    }

    if (hemi.current) {
      hemi.current.color.copy(cur.hemiSky);
      hemi.current.groundColor.copy(cur.hemiGround);
      hemi.current.intensity = cur.hemiI;
    }

    if (fill.current) {
      const across = Math.max(-3, Math.min(3, state.camera.position.x - story.pos.x));
      const facing = Math.sign(state.camera.position.z - story.pos.z) || 1;
      fill.current.position.set(story.pos.x + across - 1.5, story.pos.y + 4, story.pos.z + facing * 4);
      fill.current.target.position.set(story.pos.x, story.pos.y + 1.25, story.pos.z);
      fill.current.target.updateMatrixWorld();
      fill.current.color.copy(cur.sun).lerp(cur.hemiSky, 0.62);
      fill.current.intensity = 1.05 * grade.fillI;
    }

    if (rim.current) {
      rim.current.position.set(story.pos.x - 3.2, story.pos.y + 4.2, story.pos.z - 4.5);
      rim.current.target.position.set(story.pos.x, story.pos.y + 1.1, story.pos.z);
      rim.current.target.updateMatrixWorld();
      rim.current.color.copy(grade.rimColor);
      rim.current.intensity = grade.rimI;
    }

    if (sun.current) {
      const l = sun.current;
      l.color.copy(cur.sun);
      l.intensity = cur.sunI;
      l.position.copy(story.pos).addScaledVector(cur.sunDir, 55);
      l.position.y = Math.max(l.position.y, story.pos.y + 14);
      l.target.position.copy(story.pos);
      l.target.updateMatrixWorld();
    }
  });

  return (
    <>
      <mesh ref={sky} renderOrder={-10} frustumCulled={false}>
        <sphereGeometry args={[450, 32, 16]} />
        <shaderMaterial
          vertexShader={SKY_VERT}
          fragmentShader={SKY_FRAG}
          uniforms={skyUniforms}
          side={BackSide}
          depthWrite={false}
          fog={false}
        />
      </mesh>
      <points ref={stars} frustumCulled={false} renderOrder={-9}>
        <bufferGeometry>
          <bufferAttribute attach="attributes-position" args={[starPositions, 3]} />
        </bufferGeometry>
        <pointsMaterial color="#dfe8ff" size={1.6} sizeAttenuation={false} transparent depthWrite={false} blending={AdditiveBlending} fog={false} />
      </points>
      <hemisphereLight ref={hemi} />
      <directionalLight ref={fill} intensity={1.15} />
      <directionalLight ref={rim} intensity={0.8} />
      <directionalLight
        ref={sun}
        castShadow={high}
        shadow-mapSize={[1024, 1024]}
        shadow-camera-left={-18}
        shadow-camera-right={18}
        shadow-camera-top={18}
        shadow-camera-bottom={-18}
        shadow-camera-near={1}
        shadow-camera-far={90}
        shadow-bias={-0.0004}
        shadow-normalBias={0.026}
      />
    </>
  );
}
