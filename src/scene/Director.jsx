import { useRef } from 'react';
import { useFrame } from '@react-three/fiber';
import { Vector3 } from 'three';
import { story, getUI, setUI, closePanel, openPanel } from '../lib/store';
import { CHAPTER_COPY } from '../data/content';
import { STORIES } from '../data/stories';
import { SCENES, chapterAt, clamp, damp, formation, groundY, pathX, sequenceAt, smoothstep, zAt } from '../lib/world';
import { BEATS } from './shots';

const INTRO_SECONDS = 2.3;
const STORY_KEY = { 2: 'medibridge', 3: 'civic', 4: 'digimarg', 5: 'namaste' };
const angleDiff = (a, b) => Math.atan2(Math.sin(a - b), Math.cos(a - b));
const autoFocusVec = new Vector3();

// The single storytelling controller. Scroll writes `story.target`; this
// component damps it into `story.progress` and derives everything else:
// position, heading, speed, scene, sequence progress, gestures and the
// caption/step shown in the UI. Every other scene component only reads `story`.
export default function Director() {
  const lastHeading = useRef(Math.PI);

  useFrame((state, delta) => {
    const dt = Math.min(delta, 0.25);
    story.time += dt;

    if (story.introStart !== null && story.intro < 1) {
      story.intro = clamp((story.time - story.introStart) / INTRO_SECONDS, 0, 1);
    }

    // Narrower formation spacing on portrait screens so all four people fit in frame.
    formation.scale = state.size.width / state.size.height < 0.85 ? 0.58 : 1;

    const jump = story.jump;
    story.jump = null;
    story.snapCam = Boolean(jump);
    const target = jump?.progress ?? (story.entered ? story.target : 0);
    story.progress = jump || Math.abs(story.progress - target) < 0.00008
      ? target : damp(story.progress, target, 5.2, dt);

    const z = zAt(story.progress);
    const x = pathX(z);
    const y = groundY(x, z);
    const dx = x - story.pos.x;
    const dz = z - story.pos.z;
    const pace = jump ? 0 : Math.hypot(dx, dz) / Math.max(dt, 1e-4);
    const previousSpeed = story.speed;
    story.speed = jump ? 0 : damp(previousSpeed, Math.min(pace, 8), pace > previousSpeed ? 9 : 13, dt);
    const acceleration = (story.speed - previousSpeed) / Math.max(dt, 1e-4);
    story.acceleration = jump ? 0 : damp(story.acceleration, clamp(acceleration, -9, 9), 8, dt);
    if (Math.abs(dz) > 0.002 && !jump) story.dir = Math.sign(dz);
    story.pos.x = x;
    story.pos.y = y;
    story.pos.z = z;

    const { index, local } = chapterAt(story.progress);
    story.scene = index;
    story.seq = sequenceAt(story.progress, index);

    // Gesture and look target for this moment of the scene.
    const beats = BEATS[index];
    story.autoGesture = null;
    story.autoFocus = null;
    if (beats && story.entered) {
      let pick = beats[0];
      for (const b of beats) if (story.seq >= b.at) pick = b;
      story.autoGesture = pick.gesture;
      if (pick.focus) story.autoFocus = autoFocusVec.set(...pick.focus);
    }

    // Heading and turning.
    if (jump) lastHeading.current = Math.PI;
    else if (pace > 0.35) lastHeading.current = Math.atan2(dx, dz);
    const g = story.autoGesture;
    const toCamera = Math.atan2(state.camera.position.x - x, state.camera.position.z - z);
    const cameraFacing = index === 1 && story.seq > 0.01 || g === 'celebrate' || g === 'wave';
    const inProject = index >= 2 && index <= 5;
    const camAmount = cameraFacing ? 1 : inProject && pace < 0.4 ? 0.67 : 0;
    const finalFace = index === 6 && story.seq > 0.25 && story.speed < 0.4;
    if (pace > 0.9 && story.time < story.faceUntil) story.faceUntil = 0;
    const intro = !story.entered || story.time < story.faceUntil || finalFace;
    const base = lastHeading.current;
    const desired = intro ? 0 : base + angleDiff(toCamera, base) * camAmount;
    const turn = angleDiff(desired, story.yaw);
    const yawStep = clamp(turn * (1 - Math.exp(-8 * dt)), -5 * dt, 5 * dt);
    story.yaw += jump ? turn : yawStep;
    story.turnRate = jump ? 0 : damp(story.turnRate, yawStep / Math.max(dt, 1e-4), 10, dt);

    story.focusW = damp(story.focusW, story.focus ? 1 : 0, 5, dt);

    // Scene copy + case-card step.
    const copy = CHAPTER_COPY[index].beats;
    let beat = 0;
    for (let i = 0; i < copy.length; i++) if (local >= copy[i].at) beat = i;
    let step = 0;
    const steps = STORIES[STORY_KEY[index]]?.steps;
    if (steps) for (let i = 0; i < steps.length; i++) if (story.seq >= steps[i].at) step = i;
    if (index === 1) step = story.seq < 0.1 ? 0 : story.seq < 0.44 ? 1 : story.seq < 0.56 ? 2 : story.seq < 0.68 ? 3 : story.seq < 0.78 ? 4 : 5;

    const ui = getUI();
    if (ui.chapter !== index || ui.beat !== beat || ui.step !== step) setUI({ chapter: index, beat, step });
    if (jump?.panel) openPanel(jump.panel);
    else if (ui.panel && Math.abs(story.progress - story.panelP) > 0.04) closePanel();

    // Dip to warm black as the character walks through the door between two sets.
    let fade = 0;
    for (let i = 1; i < SCENES.length; i++) {
      const edge = SCENES[i].range[0] + 0.006;
      fade = Math.max(fade, 1 - smoothstep(0, 0.011, Math.abs(story.progress - edge)));
    }
    const pStr = story.progress.toFixed(3);
    const fStr = (story.entered ? fade : 0).toFixed(2);
    if (lastHeading.pStr !== pStr || lastHeading.fStr !== fStr) {
      lastHeading.pStr = pStr;
      lastHeading.fStr = fStr;
      const root = document.documentElement.style;
      root.setProperty('--p', pStr);
      root.setProperty('--fade', fStr);
    }
  }, -2);

  return null;
}
