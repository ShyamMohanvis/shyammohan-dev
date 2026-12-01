import { useEffect, useMemo, useRef } from 'react';
import { useFrame } from '@react-three/fiber';
import { useGLTF } from '@react-three/drei';
import { AnimationMixer, Box3, CanvasTexture, DoubleSide, Euler, LoopRepeat, Quaternion, Vector3 } from 'three';
import { story } from '../lib/store';
import { clamp, damp, smoothstep } from '../lib/world';

// The supporting cast (Npc.jsx) still uses the stock Quaternius "Adventurer" (CC0, poly.pizza),
// recoloured there; pruned and meshopt-compressed.
export const MODEL_URL = `${import.meta.env.BASE_URL}models/shyam_character.glb`;
// Shyam himself: custom geometry and materials, with the face projected from his photo, bound to
// the same skeleton and animation clips as the stock character (see docs/AVATAR.md).
// `?avatar=next` loads the first photoreal-pipeline candidate (models/shyam_character_next.glb) and `?avatar=v2` the rebuilt character
// (models/shyam_character_v2.glb) for testing; everyone else gets the avatar above.
const avatarParam = typeof window !== 'undefined' ? new URLSearchParams(window.location.search).get('avatar') : null;
const AVATAR_FILES = {
  hybrid: 'shyam_grab3d_hybrid_candidate',
  next: 'shyam_character_next',
  v2: 'shyam_character_v2',
  final: 'shyam_final_candidate',
  meshy: 'shyam_meshy_candidate',
  grab3d: 'grab3d_businessman_rigged',
};
export const AVATAR_URL = `${import.meta.env.BASE_URL}models/${AVATAR_FILES[avatarParam] || 'grab3d_businessman_rigged'}.glb`;
const HEIGHT = 1.78;

const q1 = new Quaternion();
const q2 = new Quaternion();
const q3 = new Quaternion();
const v1 = new Vector3();
const v2 = new Vector3();
const v3 = new Vector3();
const up = new Vector3(0, 1, 0);
const euler = new Euler();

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
  const { scene, animations } = useGLTF(AVATAR_URL);
  const high = story.tier === 'high';
  const blob = useMemo(makeBlobTexture, []);

  const rig = useMemo(() => {
    const box = new Box3().setFromObject(scene);
    const size = box.getSize(new Vector3());
    const scale = HEIGHT / size.y;
    const mixer = new AnimationMixer(scene);
    const actions = {};
    const weights = {};
    animations.forEach((clip) => {
      const a = mixer.clipAction(clip);
      a.setLoop(LoopRepeat, Infinity);
      a.play();
      a.setEffectiveWeight(clip.name === 'Idle' ? 1 : 0);
      actions[clip.name] = a;
      weights[clip.name] = clip.name === 'Idle' ? 1 : 0;
    });
    return {
      mixer, actions, weights, scale, offsetY: -box.min.y * scale,
      upperR: findBone(scene, ['UpperArmR', 'RightArm', 'ArmR']), lowerR: findBone(scene, ['LowerArmR', 'RightForeArm', 'ForeArmR']), wristR: findBone(scene, ['WristR', 'RightHand', 'HandR']),
      upperL: findBone(scene, ['UpperArmL', 'LeftArm', 'ArmL']), lowerL: findBone(scene, ['LowerArmL', 'LeftForeArm', 'ForeArmL']), wristL: findBone(scene, ['WristL', 'LeftHand', 'HandL']),
      head: findBone(scene, ['Head', 'head']), neck: findBone(scene, ['Neck', 'neck']),
      lookW: 0, armW: 0, celebrateW: 0,
    };
  }, [scene, animations]);

  useEffect(() => {
    scene.traverse((o) => {
      if (!o.isMesh) return;
      o.castShadow = high;
      o.receiveShadow = high;
      o.frustumCulled = false;
      if (o.material) {
        o.material.side = DoubleSide;
      }
    });
  }, [scene, high]);

  useFrame((state, delta) => {
    const g = group.current;
    if (!g) return;
    const dt = Math.min(delta, 0.05);
    const { actions, weights } = rig;

    g.position.copy(story.pos);
    g.rotation.y = story.yaw;

    // Target blend weights: locomotion from real speed, gestures from the story.
    const v = story.speed;
    const moving = smoothstep(0.15, 0.7, v);
    const run = smoothstep(2.8, 4.4, v);
    const auto = story.autoGesture;
    const wave = Math.max(gestureWeight('wave'), auto === 'wave' ? 1 : 0);
    const present = Math.max(gestureWeight('present'), gestureWeight('nod') * 0.6, auto === 'present' ? 1 : 0);
    const celebrate = Math.max(gestureWeight('celebrate'), auto === 'celebrate' ? 1 : 0);
    const still = 1 - moving;
    const isPenthouse = story.chapter === 'Penthouse' || story.progress > 0.96;
    const penthouseWeight = isPenthouse && still > 0.5 ? 1 : 0;

    const target = {
      Idle: still * (1 - Math.max(wave, present)) * (1 - celebrate * 0.5) * (1 - penthouseWeight),
      Penthouse: still * penthouseWeight,
      Idle_Neutral: 0,
      Walk: moving * (1 - run),
      walk: moving * (1 - run),
      Run: moving * run,
      run: moving * run,
      Wave: still * Math.max(wave, celebrate * 0.7),
      Interact: still * present * (1 - wave),
    };
    for (const name of Object.keys(actions)) {
      weights[name] = damp(weights[name], target[name] ?? 0, 9, dt);
      actions[name].setEffectiveWeight(weights[name]);
    }
    if (actions.Walk) actions.Walk.setEffectiveTimeScale(clamp(v / 1.7, 0.7, 1.4));
    if (actions.walk) actions.walk.setEffectiveTimeScale(clamp(v / 1.7, 0.7, 1.4));
    if (actions.Run) actions.Run.setEffectiveTimeScale(clamp(v / 4.4, 0.8, 1.6));
    if (actions.run) actions.run.setEffectiveTimeScale(clamp(v / 4.4, 0.8, 1.6));
    if (actions.Penthouse) actions.Penthouse.setEffectiveTimeScale(0.85);

    rig.mixer.update(dt);

    // ---- procedural layers on top of the clips -------------------------------
    g.updateMatrixWorld(true);
    const fwd = v3.set(0, 0, 1).applyQuaternion(g.quaternion);
    const pointTarget = story.focus && story.focusW > 0.2 ? story.focus : auto === 'point' ? story.autoFocus : null;
    if (pointTarget) rig.pointAt = (rig.pointAt || new Vector3()).copy(pointTarget);
    const pointing = pointTarget && still > 0.7 ? (story.focus ? story.focusW : 1) : 0;
    rig.armW = damp(rig.armW, pointing, 7, dt);
    if (rig.armW > 0.01 && rig.upperR && rig.lowerR && rig.pointAt) {
      rig.upperR.getWorldPosition(v1);
      const dir = new Vector3().copy(rig.pointAt).sub(v1).normalize();
      aimBone(rig.upperR, rig.lowerR, dir, rig.armW);
      aimBone(rig.lowerR, rig.wristR, dir, rig.armW);
    }

    rig.celebrateW = damp(rig.celebrateW, celebrate * still, 8, dt);
    if (rig.celebrateW > 0.01) {
      const wob = Math.sin(story.time * 7) * 0.12;
      const out = new Vector3(-1, 0, 0).applyQuaternion(g.quaternion);
      const dirR = new Vector3().copy(up).multiplyScalar(0.85).addScaledVector(out, 0.5 + wob).addScaledVector(fwd, 0.1).normalize();
      const dirL = new Vector3().copy(up).multiplyScalar(0.85).addScaledVector(out, -(0.5 + wob)).addScaledVector(fwd, 0.1).normalize();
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
          const dir = new Vector3().copy(lookTarget).sub(v1).normalize();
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
      <group scale={rig.scale} position={[0, rig.offsetY, 0]}>
        <primitive object={scene} />
      </group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.03, 0]}>
        <planeGeometry args={[1.8, 1.8]} />
        <meshBasicMaterial map={blob} transparent depthWrite={false} side={DoubleSide} />
      </mesh>
    </group>
  );
}

useGLTF.preload(AVATAR_URL);
useGLTF.preload(MODEL_URL);
