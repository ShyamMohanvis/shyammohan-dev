import { detectTier } from './device';
import { useSyncExternalStore } from 'react';

// `story` is a mutable, per-frame object read inside the render loop. Nothing
// here triggers React renders; the scene and the HUD both read from it.
export const story = {
  target: 0, // raw scroll progress (written by ScrollTrigger)
  jump: null, // direct chapter selection, consumed by Director
  snapCam: false,
  acceleration: 0,
  turnRate: 0,
  progress: 0, // damped progress (written by the Director, read by everything)
  speed: 0, // world units / second, smoothed
  dir: -1, // -1 walking forward along the path, +1 walking back
  entered: false,
  introStart: null,
  intro: 0, // 0..1 cinematic dolly-in once the world is ready
  pointer: { x: 0, y: 0 },
  pos: { x: 0, y: 0, z: 0 },
  yaw: Math.PI,
  focus: null, // Vector3 the character looks/points at while a panel is open
  focusW: 0,
  gesture: null, // { type: 'wave' | 'nod', t0, dur }
  time: 0,
  scene: 0, // current scene index
  seq: 0, // 0..1 progress through the scene's stand stretch
  autoGesture: null, // gesture scripted by the scene ('point' | 'present' | 'celebrate' | 'wave')
  autoFocus: null, // Vector3 the scene wants the character to point at
  faceUntil: 0, // while story.time < faceUntil the character faces the camera
  panelP: 0, // progress at which the current panel opened
  panelOpener: null,
  tier: typeof window !== 'undefined' ? detectTier() : 'high',
};

let ui = { chapter: 0, beat: 0, step: 0, panel: null, entered: false, ready: false, lite: false };
const listeners = new Set();

export const getUI = () => ui;
const subscribe = (fn) => {
  listeners.add(fn);
  return () => listeners.delete(fn);
};

export function setUI(patch) {
  const next = { ...ui, ...patch };
  if (Object.keys(patch).every((k) => Object.is(ui[k], next[k]))) return;
  ui = next;
  listeners.forEach((fn) => fn());
}

export const useUI = (selector = (s) => s) => useSyncExternalStore(subscribe, () => selector(ui), () => selector(ui));

// Opens a detail panel and points the character at the clicked object.
export function openPanel(panel, worldPos) {
  if (!ui.panel) story.panelOpener = document.activeElement;
  if (worldPos) {
    story.focus = { x: worldPos.x, y: worldPos.y, z: worldPos.z };
  } else story.focus = null;
  story.gesture = { type: 'nod', t0: story.time, dur: 1.4 };
  story.panelP = story.progress;
  setUI({ panel });
}

export function closePanel() {
  story.focus = null;
  setUI({ panel: null });
}

// Used when switching from the lite version back into the 3D world.
export function resetStory() {
  Object.assign(story, { target: 0, jump: null, snapCam: false, progress: 0, speed: 0, acceleration: 0, turnRate: 0, dir: -1, entered: false, introStart: null, intro: 0, focus: null, focusW: 0, gesture: null, faceUntil: 0, scene: 0, seq: 0, autoGesture: null, autoFocus: null });
  Object.assign(story.pos, { x: 0, y: 0, z: 0 });
  story.yaw = Math.PI;
  setUI({ chapter: 0, beat: 0, step: 0, panel: null, entered: false, ready: false });
}
