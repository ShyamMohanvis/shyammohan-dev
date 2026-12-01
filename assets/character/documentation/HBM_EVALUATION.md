# Blender Studio Human Base Meshes v1.4.1: inspected (2026-11-04)

Downloaded with permission: `human-base-meshes-bundle-v1.4.1.zip`, 50,643,039 bytes (matches the download server's listing), SHA-256 `811f43accbb31a88266d932f8f5563b2d13586fca0ba2693aad1f5fe582b3515`, from `download.blender.org/demo/asset-bundles/human-base-meshes/`. Stored under `assets-src/blender-studio-hbm/` (git-ignored). The zip has 29 entries, no unsafe paths: one `.blend` (49.4 MB), an asset-catalog text file and 25 preview PNGs. The `.blend` was opened with `--factory-startup --disable-autoexec`; nothing from it was executed.

## Licence: what the file itself says

- Embedded text `README`: "All provided assets are public domain under the CC0 license."
- Embedded text `License`: "The Rain Rig is released under the Creative Commons Attribution 4.0 license. The attribution is (c) Blender Foundation | cloud.blender.org". The bundle contains no rig and no "Rain Rig", so this looks like a leftover from another file. It contradicts the README. Worst case it is CC-BY 4.0, which still allows public use with credit, so **the credits will name Blender Studio and the artist of the realistic assets (Dan Ulrich)** regardless.
- Individual asset records carry author names (for example `Eye - Realistic`, `Foot - Realistic`, `Hand - Realistic`, `Jaw - Realistic`: Dan Ulrich).

## Contents (407 objects, 227 meshes)

No armatures, no actions, no materials, no embedded scripts (only the two text blocks above). Collections include Body Male/Female (Realistic, Stylized, Primitive variants), Head (Animation / Sculpting / Primitives), a realistic Skeleton (135 objects) and cameras.

| Object | Vertices / quads (base level) | Size | Notes |
| --- | --- | --- | --- |
| `GEO-body_male_realistic` | 10,582 / 10,570 | 1.69 m tall, 0.88 m arm span, 0.29 m deep | Multires 3 levels (level 2 = 169k vertices); UVs; closed volume; relaxed A-stance (arms about 30 degrees from vertical) |
| `GEO-body_male_realistic.eye.L/.R` | 546 each | 24 mm | Parented eyeballs |
| `Jaw - Realistic` | 5,294 | 75 x 102 x 58 mm | Inner-mouth scan data (the realistic teeth, gums and tongue set) |
| `Hand - Realistic`, `Foot - Realistic` | 831, 1,497 | | Scan-based, multires level 1 |
| `Eye - Realistic` | 946 | 34 mm | Eyeball with cornea |

Measurements on the male body: stature 1.69 m, shoulder-level (78% height) breadth 0.50 m including deltoids. Build is athletic and muscular, heavier than the person in the photographs.

## Verdict from clay renders (`renders/v2_eval/hbm_male_sheet_body.jpg`, `..._parts.jpg`)

Real anatomy: collarbones, trapezius, neck, ribcage and abdomen, glutes, calves; a sculpted hand with natural thumb and finger forms (fingers close together, so finger joints need posing); individual toes; a generic realistic head with ears and eyelid structure. This is a clear step above the MPFB2 body on every anatomy row.

Risks that remain, to be judged on renders rather than assumed: the athletic build needs reducing toward the photographed frame; the generic head is not Shyam, so identity must come from the FaceBuilder head (plan: landmark-driven warp of this head onto the FaceBuilder shape and a baked albedo, so the whole body is one mesh with no neck seam); there is no rig and no clothing.

Decision: **accepted as the v2 body base, conditional on the quality gate.**
