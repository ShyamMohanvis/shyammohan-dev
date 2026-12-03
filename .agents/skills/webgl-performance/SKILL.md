---
name: webgl-performance
description: Diagnose and improve loading speed, frame rate, GPU/CPU use, memory, draw calls, texture usage, and fallback behavior in the portfolio's Three.js/WebGL experience.
---

# WebGL Performance and Reliability

## Baseline before tuning
Measure the current build before changing settings. Record browser/device, viewport, scene, loading time, steady-state FPS/frame time, draw calls, triangles, texture sizes, and console errors where tooling allows.

## Investigate in this order
1. Large assets and network transfer size.
2. Texture dimensions, duplicated textures, and unnecessary maps.
3. Mesh/triangle count and repeated geometry.
4. Draw calls, material count, transparent sorting, and shadow casters.
5. Postprocessing and shader compile cost.
6. React rerenders, per-frame allocations, and expensive JavaScript.
7. Memory leaks from listeners, textures, render targets, geometries, and materials.

## Rules
- Do not optimize by guesswork. Measure the bottleneck and report the evidence.
- Preserve visual quality where possible. Reduce redundant assets and passes before lowering global resolution or detail.
- Use texture compression and mesh compression only on copies; validate the runtime decoder and visual output.
- Meshopt compression reduces transfer size; it does not by itself reduce polygon count. Use simplification/LOD only when measured and visually acceptable.
- Use progressive/lazy loading and show meaningful loading states.
- Respect device pixel ratio but cap it on lower-powered devices when justified.
- Provide a quality tier/fallback for integrated GPUs, mobile devices, no-WebGL, and reduced-motion preferences.
- Avoid continuously rendering when the scene is static if the architecture supports demand rendering safely.

## Acceptance
Compare before/after measurements on the same browser/device/scene. Report any quality losses, new decoder/runtime requirements, and regressions. A smaller GLB is not sufficient proof of better runtime performance.
