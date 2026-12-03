# Visual direction and the look system

One art direction, one rendering baseline, one place to tune it.

## Direction

Premium cinematic adventure: deep charcoal and midnight blue shadows, soft warm-gold highlights, cool blue as the secondary light, warm ivory / champagne type, muted gold / amber / restrained electric-blue accents. Natural skin tones always: the hero must never go green, grey, orange or black because of the grade.

## Rendering baseline (what actually runs)

| Concern | Decision | Where |
| --- | --- | --- |
| Tone mapping | **AgX** on every tier (renderer on the low tier, post chain on the high tier, never both: `@react-three/postprocessing` switches the renderer's own tone mapping off while the composer is mounted). `?tone=aces` swaps back for A/B | `src/lib/look.js` (`GLOBAL.tone`), `src/scene/Experience.jsx`, `src/scene/Grade.jsx` |
| Colour space | three r187 defaults (sRGB output, linear lighting); procedural albedo maps sRGB, roughness / bump maps linear | `src/scene/surfaces.js`, `src/scene/kit.jsx` |
| Exposure | per-scene, with the cinematic fade-in from black kept (renderer exposure on low tier, `BrightnessContrast` on high tier) | `Atmosphere.jsx`, `Grade.jsx` |
| Grade | HueSaturation + BrightnessContrast + Vignette + soft-light grain after tone mapping; bloom before it (HDR) | `Grade.jsx` |
| Adaptive | high tier only; `PerformanceMonitor` drops bloom and grain first; phones never download the post-processing chunk | `Experience.jsx` |
| Quality tier override for QA | `?tier=high` / `?tier=low` | `src/lib/device.js` |

## Per-scene grades and palettes

`GRADES` (look.js) and `PALETTES` (world.js) share the same progress anchors and the same blend rule, so sky, fog, sun, hemisphere light, exposure, contrast, saturation, vignette, bloom and the character rim light always move together. Edit one row to retune a scene.

| Scene | Mood | Sky / sun | Grade | Rim light on the hero |
| --- | --- | --- | --- | --- |
| Arrival | golden hour | deep blue top, gold horizon, low warm sun | +contrast, +10% saturation, vignette 0.42 | cool blue |
| Achievement | prestige, black and gold | near-black house | exposure +10%, bloom 0.5 (low threshold, gold only), vignette 0.6 | gold |
| MediBridge | clean clinical | cool white | exposure -6%, no clipping, low bloom | pale blue |
| CivicLens | city dusk | amber horizon, cool shadows | +8% saturation | cool blue |
| DigiMARG | sunset road | sky blue to amber | +10% saturation | warm |
| NamasteStay | warm hospitality | champagne interior | -6% saturation (tames the carpet) | warm |
| Final | sunrise | deep blue to golden horizon | vignette 0.5 | cool blue |

## Hero lighting

`Atmosphere.jsx` now has three lights on the character: the sun (the only shadow caster), the existing camera-side fill (scaled by `fillI` per scene) and a new rim light from above and ahead-left (`rim` colour and `rimI` per scene) that separates the figure from dark sets and keeps skin and jacket readable.

## Materials

`src/scene/surfaces.js` generates small procedural PBR maps (albedo pattern, roughness, bump) for `wood`, `concrete`, `asphalt`, `carpet`, `marble`, `terrazzo`, `stage`, shared and tiled by metres. `B` in `kit.jsx` takes `surf`, `tile`, `bump`; `c` stays the base colour and `r` the average roughness. Applied to the main floor of every set. The skyline facade texture now has concrete spandrels, mullions, glass with a sky gradient, whole lit and dark floors and a roughness map.

## Tuning

- A scene's look: its row in `GRADES` and `PALETTES`.
- Global strength of grain / vignette: `GLOBAL` in `look.js`.
- Compare curves: `?tone=aces`; force a tier: `?tier=low`.
