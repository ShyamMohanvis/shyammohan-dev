import { useEffect, useMemo, useRef } from 'react';
import { useFrame } from '@react-three/fiber';
import { Html, useGLTF } from '@react-three/drei';
import { AnimationMixer, Box3, CanvasTexture, Color, DoubleSide, LoopRepeat, Vector3 } from 'three';
import { SkeletonUtils } from 'three-stdlib';
import { aimBone, findBone } from './Character';
import { story, useUI } from '../lib/store';
import { FORMATION_ORIGIN, TEAM_MEMBERS } from '../data/team';
import { clamp, damp, formation, groundY, lerp, pathX, smoothstep, zAt } from '../lib/world';

const HEIGHT = 1.78;
const up = new Vector3(0, 1, 0);
// Scratch vectors for the celebration pose, reused every frame (aimBone does not keep them).
const sideDir = new Vector3();
const frontDir = new Vector3();
const armR = new Vector3();
const armL = new Vector3();
const camFwd = new Vector3();
const toMember = new Vector3();
// Teammates are revealed once they are out of sight; past this progress they are always shown.
const REVEAL_FROM = 0.078;
const REVEAL_BY = 0.1;

// Floating name label. It is a child of the character it names, so it follows that
// character everywhere; which label belongs to which person comes from the member object.
function CrewLabel({ member, y = 2.5 }) {
  const chapter = useUI((s) => s.chapter);
  const step = useUI((s) => s.step);
  const on = chapter === 1 && step >= 4;
  return (
    <Html center position={[0, y, 0]} zIndexRange={[18, 0]} style={{ pointerEvents: 'none' }}>
      {/* decorative: the team panel in the overlay carries the same names for assistive tech */}
      <div className={`crew${on ? ' is-in' : ''}`} data-member={member.id} aria-hidden="true" style={{ transitionDelay: `${member.delay}s` }}>
        <strong>
          {member.labelLines.map((line) => (
            <span key={line}>{line}</span>
          ))}
        </strong>
        <em>{member.role}</em>
      </div>
    </Html>
  );
}

// The scroll-driven main character is Shyam; this only adds his label.
export function LeadTag({ member }) {
  const g = useRef();
  useFrame(() => g.current?.position.copy(story.pos));
  return (
    <group ref={g}>
      <CrewLabel member={member} />
    </group>
  );
}

function blobTexture() {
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

// A teammate: own model, own idle, runs in from behind the camera, takes their formation
// spot, then joins the shared celebration. Position is a pure function of scroll progress.
export function CrewMember({ member }) {
  const group = useRef();
  const { scene, animations } = useGLTF(member.model);
  const blob = useMemo(blobTexture, []);
  const state = useRef({ yaw: 0, speed: 0, prev: new Vector3(), w: {}, celebrate: 0, revealed: false });

  const rig = useMemo(() => {
    const model = SkeletonUtils.clone(scene);
    // Measure the original loaded scene: a fresh clone has no valid skeleton pose yet.
    const box = new Box3().setFromObject(scene);
    const k = HEIGHT / box.getSize(new Vector3()).y;
    const mixer = new AnimationMixer(model);
    const actions = {};
    animations.forEach((clip) => {
      const a = mixer.clipAction(clip);
      a.setLoop(LoopRepeat, Infinity).play();
      a.setEffectiveWeight(clip.name === member.idle ? 1 : 0);
      a.time = Math.random() * clip.duration;
      actions[clip.name] = a;
    });
    return {
      model, mixer, actions, k, offsetY: -box.min.y * k,
      upperR: findBone(model, 'UpperArmR'), lowerR: findBone(model, 'LowerArmR'), wristR: findBone(model, 'WristR'),
      upperL: findBone(model, 'UpperArmL'), lowerL: findBone(model, 'LowerArmL'), wristL: findBone(model, 'WristL'),
    };
  }, [scene, animations, member.idle]);

  useEffect(() => {
    const own = [];
    rig.model.traverse((o) => {
      if (!o.isMesh) return;
      o.frustumCulled = false;
      if (o.name === 'Backpack') {
        o.visible = false;
        return;
      }
      o.castShadow = story.tier === 'high';
      o.material = o.material.clone();
      own.push(o.material);
      const hex = member.palette?.[o.material.name];
      if (hex) o.material.color = new Color(hex);
      o.material.roughness = 0.7;
      o.material.metalness = 0;
    });
    // The cloned materials belong to this member; free them when the stage set unmounts.
    return () => own.forEach((m) => m.dispose());
  }, [rig, member.palette]);

  useEffect(() => () => blob.dispose(), [blob]);

  useFrame(({ camera }, delta) => {
    const g = group.current;
    if (!g) return;
    const dt = Math.min(delta, 0.05);
    const st = state.current;
    const p = story.progress;
    const seq = story.scene === 1 ? story.seq : p > 0.22 ? 1 : 0;

    // Start behind the lead (and the camera), then run in to the formation spot.
    const sc = formation.scale;
    const lz = zAt(p);
    const lx = pathX(lz);
    const t = smoothstep(0.095, 0.125, p);
    const fx = FORMATION_ORIGIN[0] + member.position[0] * sc;
    const fz = FORMATION_ORIGIN[2] + member.position[2];
    const x = lerp(lx + member.follow[0] * sc, fx, t);
    const z = lerp(lz + member.follow[1], fz, t);
    const y = groundY(x, z);

    // Start well behind the camera and reveal each teammate only while they cannot be seen,
    // so nobody pops into the frame; they then run past and take their spot. A jump straight
    // past the arrival (p >= REVEAL_BY) always shows them.
    if (p < 0.07) st.revealed = false;
    else if (!st.revealed && p > REVEAL_FROM) {
      camera.getWorldDirection(camFwd);
      toMember.set(x, y, z).sub(camera.position);
      st.revealed = toMember.dot(camFwd) < -0.5 || p >= REVEAL_BY;
    }
    g.visible = st.revealed;

    const vx = (x - st.prev.x) / Math.max(dt, 1e-4);
    const vz = (z - st.prev.z) / Math.max(dt, 1e-4);
    st.prev.set(x, y, z);
    st.speed = damp(st.speed, Math.min(Math.hypot(vx, vz), 14), 8, dt);
    const targetYaw = st.speed > 0.35 ? Math.atan2(vx, vz) : 0;
    const d = Math.atan2(Math.sin(targetYaw - st.yaw), Math.cos(targetYaw - st.yaw));
    st.yaw += d * (1 - Math.exp(-7 * dt));

    // Shared celebration: arms up from 0.55, then a wave once the burst is over.
    const cel = smoothstep(0.55, 0.62, seq) * (1 - smoothstep(0.86, 0.9, seq));
    const wave = smoothstep(0.88, 0.93, seq);
    const moving = smoothstep(0.15, 0.7, st.speed);
    const run = smoothstep(2.8, 4.4, st.speed);
    const still = 1 - moving;
    const target = {
      [member.idle]: still * (1 - wave) * (1 - cel * 0.6),
      Walk: moving * (1 - run),
      Run: moving * run,
      Wave: still * Math.max(wave, cel * 0.35),
    };
    for (const [name, action] of Object.entries(rig.actions)) {
      st.w[name] = damp(st.w[name] ?? (name === member.idle ? 1 : 0), target[name] ?? 0, 9, dt);
      action.setEffectiveWeight(st.w[name]);
    }
    // Same stride scaling as Shyam (Character.jsx), so feet keep up with how fast they travel.
    if (rig.actions.Walk) rig.actions.Walk.setEffectiveTimeScale(clamp(st.speed / 1.7, 0.7, 1.4));
    if (rig.actions.Run) rig.actions.Run.setEffectiveTimeScale(clamp(st.speed / 4.4, 0.8, 1.6));
    if (rig.actions[member.idle]) rig.actions[member.idle].setEffectiveTimeScale(member.idleSpeed ?? 1);
    rig.mixer.update(dt);

    g.position.set(x, y + Math.abs(Math.sin(story.time * 6 + member.delay * 9)) * 0.07 * cel * still, z);
    g.rotation.y = st.yaw;
    g.updateMatrixWorld(true);

    st.celebrate = damp(st.celebrate, cel * still, 8, dt);
    if (st.celebrate > 0.01 && rig.upperR && rig.upperL) {
      const wob = Math.sin(story.time * 7 + member.delay * 7) * 0.12;
      sideDir.set(-1, 0, 0).applyQuaternion(g.quaternion);
      frontDir.set(0, 0, 1).applyQuaternion(g.quaternion);
      armR.copy(up).multiplyScalar(0.85).addScaledVector(sideDir, 0.5 + wob).addScaledVector(frontDir, 0.1).normalize();
      armL.copy(up).multiplyScalar(0.85).addScaledVector(sideDir, -(0.5 + wob)).addScaledVector(frontDir, 0.1).normalize();
      aimBone(rig.upperR, rig.lowerR, armR, st.celebrate);
      aimBone(rig.lowerR, rig.wristR, armR, st.celebrate);
      aimBone(rig.upperL, rig.lowerL, armL, st.celebrate);
      aimBone(rig.lowerL, rig.wristL, armL, st.celebrate);
    }
  });

  return (
    <group ref={group} visible={false}>
      <group scale={rig.k} position={[0, rig.offsetY, 0]}>
        <primitive object={rig.model} />
      </group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.03, 0]}>
        <planeGeometry args={[1.7, 1.7]} />
        <meshBasicMaterial map={blob} transparent depthWrite={false} side={DoubleSide} />
      </mesh>
      <CrewLabel member={member} />
    </group>
  );
}

// All four people, looked up by id. Shyam is the main character (scroll driven); the
// other three are rendered here.
export default function Crew() {
  return (
    <>
      {TEAM_MEMBERS.map((m) => (m.mainCharacter ? <LeadTag key={m.id} member={m} /> : <CrewMember key={m.id} member={m} />))}
    </>
  );
}
