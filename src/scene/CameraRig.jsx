import { useMemo } from 'react';
import { useFrame } from '@react-three/fiber';
import { Vector3 } from 'three';
import { story } from '../lib/store';
import { clamp, damp, formation, framingShift, isShortScreen, lerp, shiftWithin, smoothstep, teamShotDolly } from '../lib/world';
import { SHOTS } from './shots';

// Hero establishing shot: Medium three-quarter close-up framing Shyam's face,
// blazer, and silhouette directly against the sunrise/terrace atmosphere.
const INTRO_START = { pos: [0.85, 1.35, 3.2], look: [0.0, 1.28, 0], fov: 32 };
const ease = (t) => 1 - Math.pow(1 - t, 3);

// Space kept between the character and the story card, and how close to the left edge he may drift.
const CARD_CLEARANCE_PX = 60;
const LEFT_EDGE_NDC = 0.86;
// Largest sideways view shift (share of the screen width) the framing guard may use.
const MAX_SHIFT = 0.42;
// Portrait: the story card is a bottom sheet, so keep the feet above it and the head
// below the fixed header, and never shift the view more than this share of the height.
const SHEET_CLEARANCE_PX = 20;
const HEADER_PX = 72;
const MAX_SHIFT_Y = 0.28;
const PORTRAIT_EDGE_NDC = 0.72; // how far from the centre he may stray sideways in portrait

function sample(p, out) {
  let i = 1;
  while (i < SHOTS.length - 1 && p > SHOTS[i].p) i++;
  const a = SHOTS[i - 1];
  const b = SHOTS[i];
  const t = smoothstep(a.p, b.p, p);
  out.pos.set(lerp(a.pos[0], b.pos[0], t), lerp(a.pos[1], b.pos[1], t), lerp(a.pos[2], b.pos[2], t));
  out.look.set(lerp(a.look[0], b.look[0], t), lerp(a.look[1], b.look[1], t), lerp(a.look[2], b.look[2], t));
  out.fov = lerp(a.fov, b.fov, t);
  out.w = lerp(a.w ?? 0, b.w ?? 0, t);
}

export default function CameraRig() {
  const s = useMemo(
    () => ({
      pos: new Vector3(),
      look: new Vector3(),
      fov: 34,
      w: 0,
      lookCur: new Vector3(),
      started: false,
      dir: new Vector3(),
      subject: new Vector3(),
      head: new Vector3(),
      cardEl: null,
      cardAt: -1,
      cardLeft: 0,
      cardTop: 0,
    }),
    [],
  );

  useFrame((state, delta) => {
    const dt = Math.min(delta, 0.25);
    const cam = state.camera;
    sample(story.progress, s);

    // Cinematic dolly-in before the visitor enters.
    if (!story.entered || (story.scene === 0 && story.intro < 1)) {
      const t = ease(story.intro);
      s.pos.set(lerp(INTRO_START.pos[0], s.pos.x, t), lerp(INTRO_START.pos[1], s.pos.y, t), lerp(INTRO_START.pos[2], s.pos.z, t));
      s.look.set(lerp(INTRO_START.look[0], s.look.x, t), lerp(INTRO_START.look[1], s.look.y, t), lerp(INTRO_START.look[2], s.look.z, t));
      s.fov = lerp(INTRO_START.fov, s.fov, t);
    }

    // Portrait screens: pull back and widen so the character and set both fit.
    const aspect = state.size.width / state.size.height;
    if (aspect < 0.85) {
      // Stronger pull-back on phones: full character (incl. feet) stays in frame
      // above the mobile nav bar instead of filling the screen.
      const k = 1 + (0.85 - aspect) * 1.25;
      s.dir.copy(s.pos).sub(s.look).multiplyScalar(k);
      s.pos.copy(s.look).add(s.dir);
      s.fov += 4 + (0.85 - aspect) * 10;
    }

    // Team shots move in on landscape screens.
    const short = isShortScreen(aspect, state.size.height);
    const closeIn = teamShotDolly(aspect, state.size.height);
    if (s.w > 0.1 && closeIn < 1) {
      s.dir.copy(s.pos).sub(s.look).multiplyScalar(lerp(1, closeIn, Math.min(s.w / 10, 1)));
      s.pos.copy(s.look).add(s.dir);
    }

    // Shots that must frame a width of world units (the team line) pull back until it fits.
    if (s.w > 0.1) {
      const need = (s.w * (0.35 + 0.65 * formation.scale)) / 2 / (Math.tan((s.fov * Math.PI) / 360) * aspect);
      s.dir.copy(s.pos).sub(s.look);
      const have = s.dir.length();
      if (have < need) s.pos.copy(s.look).addScaledVector(s.dir, need / have);
    }

    // Subtle breathing mouse parallax (reduced on mobile)
    s.pos.x += story.pointer.x * 0.22;
    s.pos.y += story.pointer.y * 0.12;

    if (story.focus && story.focusW > 0.01) s.look.lerp(story.focus, 0.3 * story.focusW);

    if (!s.started) {
      cam.position.copy(s.pos);
      s.lookCur.copy(s.look);
      s.started = true;
    }
    const k = story.snapCam ? 1000 : story.entered ? 6.5 : 24;
    cam.position.x = damp(cam.position.x, s.pos.x, k, dt);
    cam.position.y = damp(cam.position.y, s.pos.y, k, dt);
    cam.position.z = damp(cam.position.z, s.pos.z, k, dt);
    s.lookCur.x = damp(s.lookCur.x, s.look.x, k + 1, dt);
    s.lookCur.y = damp(s.lookCur.y, s.look.y, k + 1, dt);
    s.lookCur.z = damp(s.lookCur.z, s.look.z, k + 1, dt);
    cam.lookAt(s.lookCur);

    // Keep the character clear of the story card on the right
    const wide = aspect > 1.3 && state.size.width > 900;
    const cardShift = short && state.size.width >= 520 ? 0.18 : wide ? 0.09 : 0;
    const inProject = story.entered && story.scene >= 2 && story.scene <= 5;
    let wantShift = inProject ? cardShift : !story.entered && aspect >= 1.15 ? -0.22 : 0;

    const sideCard = state.size.width > 820 || (short && state.size.width >= 520);
    let wantShiftY = !story.entered && aspect < 0.85 ? 0.19
      : story.entered && story.scene === 1 ? (short ? -0.05 : -0.03)
      : story.entered && aspect < 0.85 ? 0.045 : 0;
    let minShift = -1;
    let minShiftY = -1;
    if (inProject) {
      const now = state.clock.elapsedTime;
      if (now - s.cardAt > 0.25) {
        s.cardAt = now;
        s.cardEl = s.cardEl || document.querySelector('.case');
        if (s.cardEl) {
          const box = s.cardEl.getBoundingClientRect();
          s.cardLeft = box.left;
          s.cardTop = box.top;
        }
      }
      cam.updateMatrixWorld();
      if (sideCard && s.cardLeft > 0) {
        s.subject.set(story.pos.x, story.pos.y + 1, story.pos.z).project(cam);
        if (s.subject.z < 1) {
          const ndcX = s.subject.x + 2 * (s.shift || 0);
          const limit = ((s.cardLeft - CARD_CLEARANCE_PX) / state.size.width) * 2 - 1;
          wantShift = clamp(framingShift(wantShift, ndcX, limit, LEFT_EDGE_NDC), -MAX_SHIFT, MAX_SHIFT);
          minShift = clamp((ndcX - limit) / 2, -MAX_SHIFT, MAX_SHIFT);
        }
      } else if (!sideCard && s.cardTop > 0) {
        s.subject.set(story.pos.x, story.pos.y, story.pos.z).project(cam); // feet
        s.head.set(story.pos.x, story.pos.y + 1.8, story.pos.z).project(cam);
        if (s.subject.z < 1 && s.head.z < 1) {
          const sy = s.shiftY || 0;
          const feetLimit = 1 - (2 * (s.cardTop - SHEET_CLEARANCE_PX)) / state.size.height;
          const headLimit = 1 - (2 * HEADER_PX) / state.size.height;
          const lowest = (feetLimit - (s.subject.y - 2 * sy)) / 2;
          const highest = (headLimit - (s.head.y - 2 * sy)) / 2;
          wantShiftY = clamp(shiftWithin(wantShiftY, lowest, highest), -MAX_SHIFT_Y, MAX_SHIFT_Y);
          minShiftY = clamp(lowest, -MAX_SHIFT_Y, MAX_SHIFT_Y);
          const ndcX = s.subject.x + 2 * (s.shift || 0);
          wantShift = clamp(framingShift(wantShift, ndcX, PORTRAIT_EDGE_NDC, PORTRAIT_EDGE_NDC), -MAX_SHIFT, MAX_SHIFT);
          minShift = clamp((ndcX - PORTRAIT_EDGE_NDC) / 2, -MAX_SHIFT, MAX_SHIFT);
        }
      }
    }
    const guarded = story.snapCam ? 1000 : inProject ? 7 : 3;
    s.shift = Math.max(damp(s.shift || 0, wantShift, guarded, dt), minShift);
    s.shiftY = Math.max(damp(s.shiftY || 0, wantShiftY, guarded, dt), minShiftY);
    if (Math.abs(s.shift) > 0.0005 || Math.abs(s.shiftY) > 0.0005 || s.shiftOn) {
      const w = state.size.width;
      const h = state.size.height;
      cam.setViewOffset(w, h, w * s.shift, h * s.shiftY, w, h);
      s.shiftOn = Math.abs(s.shift) > 0.0005 || Math.abs(s.shiftY) > 0.0005;
      if (!s.shiftOn) cam.clearViewOffset();
    }

    const fov = damp(cam.fov, s.fov - story.focusW * 3.5, story.snapCam ? 1000 : 4, dt);
    if (Math.abs(fov - cam.fov) > 0.01) {
      cam.fov = fov;
      cam.updateProjectionMatrix();
    }
  });

  return null;
}
