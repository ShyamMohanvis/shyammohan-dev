import { useEffect, useMemo, useRef } from 'react';
import { useFrame } from '@react-three/fiber';
import { useGLTF } from '@react-three/drei';
import { AnimationMixer, Box3, CanvasTexture, DoubleSide, Euler, LoopRepeat, Quaternion, Vector3 } from 'three';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import { story } from '../lib/store';
import { clamp, damp, smoothstep } from '../lib/world';

// The supporting cast (Npc.jsx) still uses the stock Quaternius "Adventurer" (CC0, poly.pizza),
// recoloured there; pruned and meshopt-compressed.
export const MODEL_URL = `${import.meta.env.BASE_URL}models/shyam_character.glb`;
const avatarParam = typeof window !== 'undefined' ? new URLSearchParams(window.location.search).get('avatar') : null;
const AVATAR_FILES = {
  hybrid: 'shyam_grab3d_hybrid_candidate',
  next: 'shyam_character_next',
  v2: 'shyam_character_v2',
  final: 'shyam_final_candidate',
  meshy: 'shyam_final_candidate',
  grab3d: 'grab3d_businessman_rigged',
};
const avatar = Object.hasOwn(AVATAR_FILES, avatarParam) ? AVATAR_FILES[avatarParam]
  : story.tier === 'low' ? 'shyam_hero_mobile' : 'shyam_hero';
export const AVATAR_URL = `${import.meta.env.BASE_URL}models/${avatar}.glb`;
const HEIGHT = 1.78;

const q1 = new Quaternion();
const q2 = new Quaternion();
const q3 = new Quaternion();
const v1 = new Vector3();
const v2 = new Vector3();
const v3 = new Vector3();
const up = new Vector3(0, 1, 0);
const euler = new Euler();
const aimDirection = new Vector3();
const side = new Vector3();
const armR = new Vector3();
const armL = new Vector3();
const footPosition = new Vector3();

function lowestFoot(contacts) {
  let height = Infinity;
  for (const bone of contacts) height = Math.min(height, bone.getWorldPosition(footPosition).y);
  return height;
}

// Rotates `bone` so the segment bone -> child points along `dir` (world space).
export function aimBone(bone, child, dir, weight) {
  if (!bone || !child || weight <= 0.001) return;
  bone.updateWorldMatrix(true, false);
  child.updateWorldMatrix(true, false);
  bone.getWorldPosition(v1);
  child.getWorldPosition(v2);
  v2.sub(v1).normalize();
  q1.setFromUnitVectors(v2, dir);
  bone.getWorldQuaternion(q2).premultiply(q1);
  bone.parent.getWorldQuaternion(q3).invert();
  q2.premultiply(q3);
  bone.quaternion.slerp(q2, weight);
  bone.updateMatrixWorld(true);
}

export const findBone = (root, names) => {
  const list = Array.isArray(names) ? names : [names];
  const targets = new Set(list.map((n) => n.replace(/[.:_]/g, '').toLowerCase()));
  let found = null;
  root.traverse((o) => {
    if (!found && o.isBone && targets.has(o.name.replace(/[.:_]/g, '').toLowerCase())) found = o;
  });
  return found;
};

function makeBlobTexture() {
  const c = document.createElement('canvas');
  c.width = c.height = 64;
  const g = c.getContext('2d');
  const grad = g.createRadialGradient(32, 32, 2, 32, 32, 32);
  grad.addColorStop(0, 'rgba(0,0,0,0.6)');
  grad.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = grad;
  g.fillRect(0, 0, 64, 64);
  return new CanvasTexture(c);
}

// Smooth 0..1 envelope for a timed gesture.
function gestureWeight(type) {
  const g = story.gesture;
  if (!g || g.type !== type) return 0;
  const t = story.time - g.t0;
  if (t < 0) return 0;
  const fadeOut = g.dur === Infinity ? 1 : 1 - smoothstep(g.dur - 0.5, g.dur, t);
  return smoothstep(0, 0.35, t) * fadeOut;
}

export default function Character() {
  const group = useRef();
  const body = useRef();
  const shadow = useRef();
  const source = useGLTF(AVATAR_URL);
  const { animations } = source;
  const scene = useMemo(() => clone(source.scene), [source.scene]);
  const high = story.tier === 'high';
  const blob = useMemo(makeBlobTexture, []);

  const rig = useMemo(() => {
    scene.updateMatrixWorld(true);
    const box = new Box3().setFromObject(scene);
    const size = box.getSize(new Vector3());
    const scale = HEIGHT / size.y;
    const offsetY = -box.min.y * scale;
    const contacts = ['LeftFoot', 'RightFoot', 'LeftToeBase', 'RightToeBase', 'FootL', 'FootR']
      .map((name) => findBone(scene, name)).filter(Boolean);
    const mixer = new AnimationMixer(scene);
    const names = new Map(animations.map((clip) => [clip.name.toLowerCase(), clip]));
    const action = (name) => {
      const clip = names.get(name);
      return clip && mixer.clipAction(clip).setLoop(LoopRepeat, Infinity);
    };
    const idle = action('idle') || action('idle_neutral') || mixer.clipAction(animations[0]);
    const walk = action('walk');
    const run = action('run');
    const penthouse = action('penthouse');
    const wave = action('wave');
    const present = action('interact');
    return {
      mixer, idle, walk, run, penthouse, wave, present, scale, offsetY, contacts,
      soleOffset: lowestFoot(contacts) * scale + offsetY, lift: 0,
      actions: [idle, walk, run, penthouse, wave, present].filter(Boolean),
      motion: 0, jog: 0, greeting: 0, presentation: 0, finale: 0, lean: 0, bank: 0,
      pointAt: new Vector3(),
      upperR: findBone(scene, ['UpperArmR', 'RightArm', 'ArmR']), lowerR: findBone(scene, ['LowerArmR', 'RightForeArm', 'ForeArmR']), wristR: findBone(scene, ['WristR', 'RightHand', 'HandR']),
      upperL: findBone(scene, ['UpperArmL', 'LeftArm', 'ArmL']), lowerL: findBone(scene, ['LowerArmL', 'LeftForeArm', 'ForeArmL']), wristL: findBone(scene, ['WristL', 'LeftHand', 'HandL']),
      head: findBone(scene, 'Head'),
      lookW: 0, armW: 0, celebrateW: 0,
    };
  }, [scene, animations]);

  useEffect(() => {
    for (const action of rig.actions) action.reset().setEffectiveWeight(action === rig.idle ? 1 : 0).play();
    scene.traverse((o) => {
      if (!o.isMesh) return;
      o.castShadow = high;
      o.receiveShadow = false;
      o.frustumCulled = false;
    });
    return () => rig.mixer.stopAllAction();
  }, [scene, high, rig]);

  useEffect(() => () => blob.dispose(), [blob]);

  useFrame((state, delta) => {
    const g = group.current;
    if (!g) return;
    const dt = Math.min(delta, 0.25);

    g.position.copy(story.pos);
    g.rotation.y = story.yaw;

    const v = story.speed;
    rig.motion = damp(rig.motion, smoothstep(0.1, 0.65, v), 12, dt);
    rig.jog = damp(rig.jog, smoothstep(3.4, 5.8, v), 9, dt);
    const auto = story.autoGesture;
    const wave = Math.max(gestureWeight('wave'), auto === 'wave' ? 1 : 0);
    const present = Math.max(gestureWeight('present'), gestureWeight('nod') * 0.6, auto === 'present' ? 1 : 0);
    const celebrate = Math.max(gestureWeight('celebrate'), auto === 'celebrate' ? 1 : 0);
    const moving = rig.walk || rig.run ? rig.motion : 0;
    const still = 1 - moving;
    const jog = !rig.run ? 0 : !rig.walk ? 1 : rig.jog;
    rig.greeting = damp(rig.greeting, wave, 11, dt);
    rig.presentation = damp(rig.presentation, present, 8, dt);
    rig.finale = damp(rig.finale, story.scene === 6 ? smoothstep(0.45, 0.8, story.seq) : 0, 6, dt);
    const waveWeight = rig.wave ? still * rig.greeting : 0;
    const presentWeight = rig.present ? (still - waveWeight) * rig.presentation : 0;
    const finaleWeight = rig.penthouse ? (still - waveWeight - presentWeight) * rig.finale : 0;
    rig.idle.setEffectiveWeight(still - waveWeight - presentWeight - finaleWeight);
    rig.wave?.setEffectiveWeight(waveWeight);
    rig.present?.setEffectiveWeight(presentWeight);
    rig.penthouse?.setEffectiveWeight(finaleWeight).setEffectiveTimeScale(0.85);

    // Keep both gaits at the same stride phase as their weights cross over.
    if (rig.walk && rig.run) {
      rig.run.time = rig.walk.time / rig.walk.getClip().duration * rig.run.getClip().duration;
    }
    const frequency = clamp(v / (1.55 + jog * 1.15), 0.68, 2.25);
    rig.walk?.setEffectiveWeight(moving * (1 - jog)).setEffectiveTimeScale(frequency * rig.walk.getClip().duration);
    rig.run?.setEffectiveWeight(moving * jog).setEffectiveTimeScale(frequency * rig.run.getClip().duration);
    rig.mixer.update(Math.min(dt, 0.08));

    // Posture follows acceleration and direction changes around a ground-level pivot.
    rig.lean = damp(rig.lean, (story.acceleration * 0.005 + jog * 0.06) * moving, 10, dt);
    rig.bank = damp(rig.bank, -story.turnRate * 0.025 * moving, 10, dt);
    body.current.rotation.set(rig.lean, 0, rig.bank);
    shadow.current.material.opacity = 0.87 - 0.18 * moving;
    shadow.current.scale.set(0.79 + 0.07 * moving, 0.62 + 0.12 * moving, 1);

    // ---- procedural layers on top of the clips -------------------------------
    g.updateMatrixWorld(true);
    if (rig.contacts.length) {
      const clearance = lowestFoot(rig.contacts) - story.pos.y - rig.lift;
      const correction = clamp(rig.soleOffset - clearance - 0.008, 0, 0.13);
      rig.lift = damp(rig.lift, correction, correction > rig.lift ? 28 : 18, dt);
      body.current.position.y = rig.lift;
      body.current.updateMatrixWorld(true);
    }
    const fwd = v3.set(0, 0, 1).applyQuaternion(g.quaternion);
    const pointTarget = story.focus && story.focusW > 0.2 ? story.focus : auto === 'point' ? story.autoFocus : null;
    if (pointTarget) rig.pointAt.copy(pointTarget);
    const pointing = pointTarget && still > 0.7 ? (story.focus ? story.focusW : 1) : 0;
    rig.armW = damp(rig.armW, pointing, 7, dt);
    if (rig.armW > 0.01 && rig.upperR && rig.lowerR) {
      rig.upperR.getWorldPosition(v1);
      const dir = aimDirection.copy(rig.pointAt).sub(v1).normalize();
      aimBone(rig.upperR, rig.lowerR, dir, rig.armW);
      aimBone(rig.lowerR, rig.wristR, dir, rig.armW);
    }

    rig.celebrateW = damp(rig.celebrateW, celebrate * still, 8, dt);
    const out = side.set(-1, 0, 0).applyQuaternion(g.quaternion);
    const handWave = !rig.wave ? rig.greeting * still * (1 - rig.celebrateW) * (1 - rig.armW) : 0;
    if (handWave > 0.01) {
      armR.copy(out).multiplyScalar(0.8).addScaledVector(up, 0.20).addScaledVector(fwd, 0.42).normalize();
      aimBone(rig.upperR, rig.lowerR, armR, handWave);
      armR.copy(up).addScaledVector(out, 0.18 + Math.sin(story.time * 10) * 0.26).addScaledVector(fwd, 0.32).normalize();
      aimBone(rig.lowerR, rig.wristR, armR, handWave);
    }

    if (rig.celebrateW > 0.01) {
      const wob = Math.sin(story.time * 7) * 0.12;
      const dirR = armR.copy(up).multiplyScalar(0.85).addScaledVector(out, 0.5 + wob).addScaledVector(fwd, 0.27).normalize();
      const dirL = armL.copy(up).multiplyScalar(0.85).addScaledVector(out, -(0.5 + wob)).addScaledVector(fwd, 0.27).normalize();
      aimBone(rig.upperR, rig.lowerR, dirR, rig.celebrateW);
      aimBone(rig.lowerR, rig.wristR, dirR, rig.celebrateW);
      aimBone(rig.upperL, rig.lowerL, dirL, rig.celebrateW);
      aimBone(rig.lowerL, rig.wristL, dirL, rig.celebrateW);
    }

    // Head: look at the camera in the intro and finale, at a clicked object during inspection,
    // and nod when something is selected.
    const { head } = rig;
    if (head) {
      let lookTarget = null;
      if (story.focus && story.focusW > 0.1) lookTarget = story.focus;
      else if (story.autoFocus) lookTarget = story.autoFocus;
      else if (!story.entered || story.time < story.faceUntil || story.progress > 0.975) lookTarget = state.camera.position;
      rig.lookW = damp(rig.lookW, lookTarget ? 1 : 0, 5, dt);
      const nod = gestureWeight('nod');
      if ((lookTarget && rig.lookW > 0.01) || nod > 0.01) {
        let yaw = 0;
        let pitch = 0;
        if (lookTarget) {
          head.getWorldPosition(v1);
          const dir = aimDirection.copy(lookTarget).sub(v1).normalize();
          const local = dir.applyQuaternion(q3.copy(g.quaternion).invert());
          yaw = clamp(Math.atan2(local.x, local.z), -1.0, 1.0) * rig.lookW * 0.85;
          pitch = clamp(Math.asin(clamp(local.y, -1, 1)), -0.4, 0.4) * rig.lookW * 0.85;
        }
        pitch += Math.sin(story.time * 9) * 0.16 * nod;
        euler.set(-pitch, yaw, 0, 'YXZ');
        q1.setFromEuler(euler);
        q2.copy(g.quaternion).multiply(q1).multiply(q3.copy(g.quaternion).invert());
        head.getWorldQuaternion(q1).premultiply(q2);
        head.parent.getWorldQuaternion(q3).invert();
        q1.premultiply(q3);
        head.quaternion.copy(q1);
        head.updateMatrixWorld(true);
      }
    }
  });

  return (
    <group ref={group}>
      <group ref={body}>
        <group scale={rig.scale} position={[0, rig.offsetY, 0]}>
          <primitive object={scene} />
        </group>
      </group>
      <mesh ref={shadow} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.028, 0]}>
        <planeGeometry args={[1.8, 1.8]} />
        <meshBasicMaterial map={blob} transparent depthWrite={false} side={DoubleSide} />
      </mesh>
    </group>
  );
}
