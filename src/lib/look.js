import { Color } from 'three';
import { lerp, smoothstep } from './world';

// The cinematic look, in one place.
//
// GLOBAL fixes the rendering baseline: one tone-mapping curve for every tier (the renderer applies it
// on the low tier, the post-processing chain on the high tier, never both) and the dark charcoal /
// warm-gold / cool-blue identity. GRADES then give each scene its own grade (exposure, contrast,
// saturation, vignette, bloom, grain) and its character lighting (rim colour and strength). They are
// anchored at the same progress values as the atmosphere PALETTES and blended the same way, so a
// scene's palette, light and grade always move together.
export const GLOBAL = {
  // 'AGX' | 'ACES'. AgX keeps skin tones and bright surfaces readable (highlights retain texture) where ACES clips and
  // shifts toward orange; `?tone=aces` swaps the curve back for an A/B comparison without touching code.
  tone: typeof window !== 'undefined' && new URLSearchParams(window.location.search).get('tone') === 'aces' ? 'ACES' : 'AGX',
  baseExposure: 1,
  grain: 0.03,
  vignetteOffset: 0.32,
};

// at: progress anchors, identical to PALETTES (src/lib/world.js).
export const GRADES = [
  // 0 · Arrival: golden hour on the terrace
  { at: 0.035, exposure: 1.05, contrast: 0.025, saturation: 0.035, vignette: 0.23, bloom: 0.20, threshold: 0.89, rim: '#b9ceff', rimI: 0.95, fillI: 1.36 },
  // 1 · Achievement chamber: prestige, deep black and gold
  { at: 0.145, exposure: 1.08, contrast: 0.065, saturation: 0.02, vignette: 0.33, bloom: 0.31, threshold: 0.84, rim: '#ffd7a0', rimI: 1.15, fillI: 1.45 },
  // 2 · MediBridge: clean clinical white, no clipping
  { at: 0.31, exposure: 0.94, contrast: 0.02, saturation: -0.03, vignette: 0.2, bloom: 0.12, threshold: 0.95, rim: '#cfe6ff', rimI: 0.5, fillI: 0.85 },
  // 3 · CivicLens: city dusk
  { at: 0.49, exposure: 1.06, contrast: 0.05, saturation: 0.04, vignette: 0.27, bloom: 0.24, threshold: 0.88, rim: '#a3bbff', rimI: 0.95, fillI: 1.28 },
  // 4 · DigiMARG: sunset road
  { at: 0.66, exposure: 0.98, contrast: 0.08, saturation: 0.1, vignette: 0.32, bloom: 0.22, threshold: 0.9, rim: '#ffd9a8', rimI: 0.6, fillI: 0.95 },
  // 5 · NamasteStay: warm hospitality, tame the saturated carpet
  { at: 0.81, exposure: 1.0, contrast: 0.06, saturation: -0.06, vignette: 0.34, bloom: 0.16, threshold: 0.9, rim: '#ffe0b4', rimI: 0.6, fillI: 1.0 },
  // 6 · Final destination: sunrise ambition
  { at: 0.94, exposure: 1.07, contrast: 0.055, saturation: 0.035, vignette: 0.29, bloom: 0.25, threshold: 0.88, rim: '#bcd2ff', rimI: 1.08, fillI: 1.33 },
];

const parsed = GRADES.map((g) => ({ ...g, rimColor: new Color(g.rim) }));

export function newGrade() {
  return { exposure: 1, contrast: 0, saturation: 0, vignette: 0.4, bloom: 0.2, threshold: 0.9, rimI: 0.8, fillI: 1, rimColor: new Color('#ffffff') };
}

// Blends the grade for story progress `p` into `out` (same blend rule as the atmosphere palettes).
export function blendGrade(p, out) {
  let i = 0;
  while (i < parsed.length - 2 && p > parsed[i + 1].at) i++;
  const a = parsed[i];
  const b = parsed[i + 1];
  const mid = (a.at + b.at) / 2;
  const t = smoothstep(mid - 0.04, mid + 0.04, p);
  for (const k of ['exposure', 'contrast', 'saturation', 'vignette', 'bloom', 'threshold', 'rimI', 'fillI']) out[k] = lerp(a[k], b[k], t);
  out.rimColor.lerpColors(a.rimColor, b.rimColor, t);
  return out;
}
