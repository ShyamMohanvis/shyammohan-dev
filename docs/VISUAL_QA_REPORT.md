# Visual audit and QA report: cinematic overhaul, phase 1

Date: 2026-11-04. Real dev server, real browser pane (software WebGL only, so no FPS claims), every chapter visited, screenshots in `docs/visual-qa/` (`before_*`, `after_*`, `mobile_*`, `before_after_sheet.jpg`).

## Audit: what was there

- A well-structured R3F app (Director + CameraRig + Zone mounting, palette blending along one progress value, light pool, tiered quality, lazy post-processing). Nothing in the architecture needed rewriting.
- Rendering baseline: R3F default ACES, exposure ramped only for the intro, bloom + ACES composer mounted in the achievement scene only (the other six scenes had no grade, no vignette, no AO). Palettes existed but nothing tied grade, light and character readability to them.
- Visuals: every set is built from flat-colour box primitives; floors and walls had a single colour and roughness; facades were four-column windows of one dark colour. The hero read dark and flat against dark sets.
- UI: already strong (Fraunces display + Hanken Grotesk, layered dark panels, chapter / step indicators, lite version, reduced-motion and no-WebGL fallbacks). Left as is in this phase.

Weakest, in priority order: (1) no global look or per-scene grade, (2) flat materials on every surface, (3) hero separation from the sets, (4) sunset / sunrise moods not matching the brief (intro read as dusk, final as night), (5) saturated hotel carpet.

## What changed (phase 1)

1. `src/lib/look.js`: one central look config (global baseline + one grade per scene, blended along the story progress, same anchors as the atmosphere palettes).
2. `src/scene/Grade.jsx` replaces the achievement-only bloom: bloom, AgX tone mapping, hue / saturation, brightness / contrast, vignette, soft-light grain on the high tier for all seven scenes; `?tone=aces` for A/B; adaptive quality hooks kept; the chunk stays lazy (96 kB, never downloaded on phones).
3. `Atmosphere.jsx`: per-scene exposure for the renderer path, per-scene fill scaling and a new hero rim light (cool or gold per scene). Palettes retuned: golden-hour arrival, sunset DigiMARG, sunrise final, warmer achievement ambient, amber civic dusk.
4. `src/scene/surfaces.js` + `kit.jsx`: procedural PBR maps on the main floors (deck, stage, terrazzo clinic and terminal, asphalt street, marble and carpet hotel, wood penthouse); rebuilt facade texture with roughness map.
5. `?tier=high|low` QA override in `device.js`.

Before / after: see `docs/visual-qa/before_after_sheet.jpg`. The terrace now has golden light, a grained wood deck, concrete and windowed towers with lit and dark floors; the stage reads as polished lacquer with a gold edge; clinic and terminal floors are terrazzo; the street is asphalt; the hotel floor is veined marble and the carpet is muted and woven. AgX keeps the jacket and skin readable where ACES crushed them.

## Verification

- `npm test`: 31 / 31 pass. `npm run build`: passes (post-processing chunk 96 kB gzip 26 kB, r3f chunk 1.29 MB gzip 359 kB unchanged in size class).
- Browser: all seven scenes visited on the high tier, plus the arrival, achievement and MediBridge scenes at 375 x 812 on the low tier (title card, HUD, case card, name layout all intact). No console errors from the new code.
- Draw load (high tier, civic scene, software WebGL, cumulative counters over 158 animation frames): about 900 draw calls and 375k triangles per frame including the shadow pass and post passes, 683 geometries and 264 textures resident. These are counts, not performance: **no FPS was measured** (software rendering), so no 60 FPS claim is made.

## Not done yet (be clear about it)

- Environments are still box-primitive sets with better materials; no modelled hero assets, no vegetation or prop upgrade, no volumetric light shafts beyond the existing achievement beams, no depth of field or motion blur, no ambient-occlusion pass.
- Scene-specific content from the brief (clinic as a modern hospital, city potholes, bus terminal detail, hotel reception interiors, trophy reflections) is not rebuilt; only palettes, grade and surfaces moved.
- Camera work, loading screen, navigation and typography were audited and left unchanged; project storytelling copy was not touched (no features invented).
- Mobile: layout verified in the pane, but mobile FPS, GPU memory and texture memory are unmeasured, and the low tier has no post chain (no vignette / grain).
- The hero character is a separate task (Meshy-based rebuild, in its own session); this phase only improved how the existing avatar is lit.
