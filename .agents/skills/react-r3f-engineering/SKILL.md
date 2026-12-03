---
name: react-r3f-engineering
description: Build and debug this portfolio's React, Three.js, React Three Fiber, Drei, and GSAP scene code. Use for 3D scenes, camera rigs, scroll storytelling, character integration, loaders, React components, or rendering bugs.
---

# React + Three.js + React Three Fiber Engineering

## Inspect versions first
- Read `package.json` and the lockfile before changing dependencies.
- Verify exact installed versions of React, `three`, `@react-three/fiber`, `@react-three/drei`, GSAP, and `@gsap/react`.
- Use Context7 and official docs for the installed versions. Do not paste APIs from a different major version.
- Do not upgrade dependencies as a side effect of implementing a feature.

## Architecture
- Keep React UI and the WebGL scene separated where practical. Avoid rerendering the entire Canvas because a UI label or scroll value changed.
- Keep high-frequency frame state in refs or Three.js objects, not React state.
- Use `useFrame` for per-frame animation and avoid allocations inside its callback.
- Use refs for imperative camera, light, transform, and animation control.
- Reuse loaded assets and geometries. Do not create duplicate GLTF instances or materials unnecessarily.
- Put Suspense and error/fallback boundaries around asset loading. Provide a non-WebGL or reduced-motion fallback.
- Clean up GSAP timelines, ScrollTriggers, event listeners, observers, and custom GPU resources on unmount.
- Do not create competing camera controllers or multiple ScrollTriggers that write the same camera/character properties.

## GLB integration checklist
1. Inspect the GLB before integrating: node hierarchy, mesh count, triangle count, materials, textures, skeleton, clips, morph targets, transforms, and bounds.
2. Confirm scale, forward direction, origin/pivot, floor contact, and camera framing.
3. Verify material color spaces, transparency, normal maps, roughness/metalness, and texture loading.
4. Verify animation clip names and skeleton binding in the actual scene—not only in a model viewer.
5. Test idle, locomotion, transitions, facial morphs (if present), and frame-rate stability.
6. Preserve the source GLB. Optimize a copy and compare visual quality before replacing anything.

## Visual debugging order
1. Is the object loaded and visible?
2. Is it inside the camera frustum and not clipped/occluded?
3. Are world scale, transforms, and origin correct?
4. Are normals, materials, color spaces, and lighting valid?
5. Is the animation mixer bound to the correct root/skeleton?
6. Only then adjust art direction or styling.

## Performance
- Avoid unnecessary real-time shadows, large transparent layers, excessive postprocessing, and high-poly assets without a measured reason.
- Use instancing for repeated objects where it is appropriate.
- Lazy-load non-critical scenes/assets and avoid loading every scene at startup.
- Profile draw calls, triangles, texture memory, shader compilation, frame time, and loading on a representative lower-powered device.
- Add quality tiers rather than globally lowering quality for all users.

## Acceptance
A 3D change is not complete until it has been inspected in the running portfolio at the intended camera position and at least one fallback/responsive path has been checked.
