import { TEAM_MEMBERS } from '../data/team';

// Shared world math: story path, scene ranges, atmosphere palettes.
// The world is a sequence of seven sets laid end to end along -Z. Each set has a
// walking stretch and a "stand" stretch: while the visitor keeps scrolling through
// the stand stretch the character holds still and the set plays its story.

export const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
export const lerp = (a, b, t) => a + (b - a) * t;
export const smoothstep = (e0, e1, x) => {
  const t = clamp((x - e0) / (e1 - e0), 0, 1);
  return t * t * (3 - 2 * t);
};
export const damp = (cur, target, rate, dt) => lerp(cur, target, 1 - Math.exp(-rate * dt));

export function mulberry32(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// ---- Scenes -----------------------------------------------------------------
// `range`: share of total scroll progress. `stand`: sub-range where the
// character holds still and the set's sequence plays (progress, not scene-local).
export const SCENES = [
  { id: 'intro', index: 0, label: 'Arrival', range: [0, 0.07], stand: null, z0: 8, z1: -50 },
  { id: 'achievement', index: 1, label: 'Achievement', range: [0.07, 0.22], stand: [0.12, 0.205], z0: -48, z1: -124 },
  { id: 'medibridge', index: 2, label: 'Healthcare', range: [0.22, 0.4], stand: [0.27, 0.375], z0: -122, z1: -202 },
  { id: 'civic', index: 3, label: 'Civic city', range: [0.4, 0.58], stand: [0.45, 0.555], z0: -200, z1: -286 },
  { id: 'digimarg', index: 4, label: 'Transport', range: [0.58, 0.74], stand: [0.62, 0.715], z0: -284, z1: -364 },
  { id: 'namaste', index: 5, label: 'Hospitality', range: [0.74, 0.88], stand: [0.78, 0.855], z0: -362, z1: -438 },
  { id: 'final', index: 6, label: 'Next chapter', range: [0.88, 1], stand: [0.94, 1], z0: -436, z1: -506 },
];
export const CHAPTERS = SCENES;

export function chapterAt(p) {
  for (let i = SCENES.length - 1; i >= 0; i--) {
    if (p >= SCENES[i].range[0]) {
      const [a, b] = SCENES[i].range;
      return { index: i, local: clamp((p - a) / (b - a), 0, 1) };
    }
  }
  return { index: 0, local: 0 };
}

// 0..1 progress through the scene's stand stretch (0 before, 1 after).
export function sequenceAt(p, sceneIndex) {
  const stand = SCENES[sceneIndex].stand;
  if (!stand) return 0;
  return clamp((p - stand[0]) / (stand[1] - stand[0]), 0, 1);
}

// progress -> world z. Flat segments are the stands.
const Z_KEYS = [
  [0, 0],
  [0.02, -3],
  [0.07, -46],
  [0.12, -98],
  [0.205, -98],
  [0.22, -122],
  [0.27, -165],
  [0.375, -165],
  [0.4, -198],
  [0.45, -240],
  [0.555, -240],
  [0.58, -280],
  [0.62, -325],
  [0.715, -325],
  [0.74, -360],
  [0.78, -400],
  [0.855, -400],
  [0.88, -436],
  [0.94, -476],
  [1, -476],
];

export function zAt(p) {
  const q = clamp(p, 0, 1);
  for (let i = 1; i < Z_KEYS.length; i++) {
    if (q <= Z_KEYS[i][0]) {
      const [p0, z0] = Z_KEYS[i - 1];
      const [p1, z1] = Z_KEYS[i];
      return lerp(z0, z1, (q - p0) / (p1 - p0));
    }
  }
  return Z_KEYS[Z_KEYS.length - 1][1];
}

// On the achievement stage the lead character stands at the first spot of the team
// formation (left of centre). `formation.scale` narrows the spacing on portrait screens.
export const formation = { scale: 1 };
export function pathX(z) {
  const lead = TEAM_MEMBERS.find((m) => m.mainCharacter).position[0] * formation.scale;
  return lead * smoothstep(-90, -98, z) * (1 - smoothstep(-100, -122, z));
}

// Short landscape screens (phones turned sideways) leave only a thin band for the stage.
export const isShortScreen = (aspect, height) => height < 560 && aspect > 1.3;

// How close the team-photo camera sits, as a share of its authored distance (1 = as authored).
// Short screens move in a little; large 16:9-and-wider screens, where the overlay leaves plenty
// of room, move in more; tablets and in-between windows keep the authored framing so the
// name labels never clip at the sides.
export function teamShotDolly(aspect, height) {
  if (isShortScreen(aspect, height)) return 0.85;
  return lerp(1, 0.8, smoothstep(1.5, 1.8, aspect) * smoothstep(620, 760, height));
}

// Horizontal view shift (a share of the screen width; positive moves the picture left) that keeps
// a subject inside the band [-edge, limit] in normalised screen x, staying as near `base` as it
// can. `ndcX` is where the subject sits before any shift. Clearing the right-hand `limit` (the
// story card) wins over the left edge if both cannot be met.
export function framingShift(base, ndcX, limit, edge = 0.88) {
  return shiftWithin(base, (ndcX - limit) / 2, (ndcX + edge) / 2);
}

// The shift nearest `base` inside [minShift, maxShift]; if the two conflict the minimum wins,
// because it is the one that keeps the subject out from behind the story card.
export function shiftWithin(base, minShift, maxShift) {
  return minShift > maxShift ? minShift : clamp(base, minShift, maxShift);
}

export const STAGE_Y = 0.9;
export function groundY(x, z) {
  const deck = Math.abs(x) < 2.9 ? 0.06 * smoothstep(-54, -51, z) : 0;
  const stage = STAGE_Y * clamp((-90 - z) / 4, 0, 1) * clamp((z + 124) / 3, 0, 1);
  return deck + stage;
}

// ---- Atmosphere palettes ------------------------------------------------------
export const PALETTES = [
  // 0 · arrival: golden hour, warm sun low over the skyline, atmospheric blue in the shadows
  { at: 0.035, top: '#1b3158', horizon: '#f0a468', fog: '#5a6788', near: 40, far: 320, sun: '#ffbf80', sunI: 2.1, sunDir: [-0.5, 0.18, -1], hemiSky: '#6e86b6', hemiGround: '#3b3330', hemiI: 0.95, stars: 0.15 },
  // 1 · achievement chamber: near-black house, the stage does the lighting
  { at: 0.145, top: '#08080b', horizon: '#0c0b10', fog: '#0a090d', near: 30, far: 130, sun: '#ffd9a0', sunI: 0.15, sunDir: [0, 1, 0.2], hemiSky: '#5a4f58', hemiGround: '#1b1719', hemiI: 0.68, stars: 0 },
  // 2 · MediBridge: clean clinical white
  { at: 0.31, top: '#dfeaee', horizon: '#eef4f5', fog: '#dce8eb', near: 60, far: 200, sun: '#ffffff', sunI: 0.35, sunDir: [0, 1, 0.3], hemiSky: '#f2f8f9', hemiGround: '#b8c7cc', hemiI: 1.5, stars: 0 },
  // 3 · CivicLens: city dusk, amber street light against cool shadows
  { at: 0.49, top: '#18223f', horizon: '#e58d62', fog: '#3a4261', near: 30, far: 240, sun: '#ff9a68', sunI: 1.3, sunDir: [0.5, 0.12, -1], hemiSky: '#6b7aa6', hemiGround: '#2c2c36', hemiI: 0.95, stars: 0.3 },
  // 4 · DigiMARG: sunset amber over sky blue
  { at: 0.66, top: '#6fa3cf', horizon: '#f2c898', fog: '#cfdde6', near: 70, far: 320, sun: '#ffd7a6', sunI: 2.3, sunDir: [-0.5, 0.34, -0.65], hemiSky: '#bcd8ee', hemiGround: '#7a7a70', hemiI: 1.1, stars: 0 },
  // 5 · NamasteStay: warm interior daylight
  { at: 0.81, top: '#1a1410', horizon: '#2a1f18', fog: '#20180f', near: 40, far: 150, sun: '#ffd9a0', sunI: 0.3, sunDir: [0, 1, 0.2], hemiSky: '#cfae82', hemiGround: '#3a2c22', hemiI: 1.4, stars: 0 },
  // 6 · final destination: sunrise, golden light under a deep blue sky
  { at: 0.94, top: '#0a1530', horizon: '#e9a56e', fog: '#2b3a63', near: 60, far: 420, sun: '#ffc58a', sunI: 1.5, sunDir: [0.3, 0.2, -0.9], hemiSky: '#6a82b8', hemiGround: '#2a2418', hemiI: 1.6, stars: 0.5 },
];

// Zones are the z-extent of each scene (used to hide scenes that are out of range).
export const ZONES = Object.fromEntries(SCENES.map((s) => [s.id, { z0: s.z0, z1: s.z1 }]));
