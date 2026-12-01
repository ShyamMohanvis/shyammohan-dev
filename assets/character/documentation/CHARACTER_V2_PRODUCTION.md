# Character v2: production notes (2026-11-04)

Rebuild of Shyam's portfolio character after the first prototype (MPFB2 body, shell clothing) was rejected. Nothing from the earlier work was deleted or overwritten:
the FaceBuilder masters, textures, `shyam_human_v05a_rigged.blend`, `public/models/shyam_character_next.glb` and the stock NPC (`public/models/shyam_character.glb`) are untouched.

## Deliverables

| File | What |
| --- | --- |
| `assets/character/blender_source/shyam_master_v2.blend` | Master file: body, head, eyes, hair curves, glasses, outfit parts (joined per garment), rig, 8 clips (git-ignored, local) |
| `public/models/shyam_character_v2.glb` | Web build, meshopt-compressed, 8 clips, load it with `?avatar=v2` (nothing else in the site switches to it) |
| `assets/character/blender_source/v2/*.blend` | One file per stage (body, head conform, UV, skin, eyes, hair, shaped body, blazer, outfit, rig, animated) |
| `scripts/character/v2_*.py` | Every stage as a headless Blender script (run order below) |
| `assets/character/renders/v2_final/` | Old vs new comparison renders, same bright studio and cameras |

## Pipeline (run order)

1. `v2_prepare_body.py`: Blender Studio "Human Base Meshes" v1.4.1 male (CC0 per the README inside the file; credit Blender Studio / Dan Ulrich), multires level 1, 1.72 m. Licence notes in `HBM_EVALUATION.md`.
2. `v2_head_conform.py`: thin-plate warp of the new head onto the FaceBuilder reconstruction (MediaPipe landmarks raycast on both heads, oval / eye-interior / inner-lip points and outliers rejected, 60 zero-motion skull pins). Face-front surface distance to FaceBuilder: median 0.2 mm, p90 4.7 mm.
3. `v2_head_uv.py` + `v2_head_albedo.py`: single-tile UV (one frontal face island), FaceBuilder photo texture transferred texel by texel (nearest surface point, distance / normal / skin-colour / ear-plane weights), 0.26 mm per texel at 2048.
4. `v2_head_material.py`, `v2_eyes.py`, `v2_hair_glasses.py`: skin shader, eye globes + lashes in the lid apertures, curly hair and black acetate glasses re-targeted from the first build.
5. `v2_body_shape.py`: the base body is athletic, the photographs show a slim man, so shoulders, torso depth and limb girth are scaled (bideltoid 0.447 m).
6. `v2_blazer.py`, `v2_shirt_trousers.py`, `v2_shoes_watch.py`: tailored garment shells (ease + push-out relaxation, smooth pattern cuts), lapels folded over the roll line, collar, buttons, pockets, shirt, trousers, belt, lofted dress shoes, watch.
7. `v2_rig.py`, `v2_anim.py`: 25-bone skeleton with the same bone names as the first rig, heat-map skin weights on the body, weights transferred to the garments, the eight clips from the earlier FK clip generators.
8. `v2_export_web.py` + `optimize-human.mjs`: web materials, painted iris, hair ribbons, hidden body skin removed, decimated cloth, bone renames for `Character.jsx`.

## Numbers

- Web GLB: 1.9 MB, about 120k triangles (body 22k, blazer 27k, shirt 12k, trousers 15k, shoes 9k, hair 18k, eyes/glasses/watch 6k) against 37k triangles for the whole old scene.
- Clips: Idle, Idle_Neutral, Walk, Run, Wave, Interact, Point, Celebrate (all present and playing in the portfolio).

## Known limitations (be honest about these)

- Cloth is fitted, not simulated: no wrinkles or drape, no stitching geometry, lapel edges slightly wavy, the collar is a simplified stand + fall, the jacket is shown buttoned at one button with the fronts butted (no overlap).
- Fabric weave and skin pores exist only in the Blender renders (procedural bump); the GLB carries flat colours and the head albedo, so close-ups in the browser look flatter than the studio renders.
- Hair is flat ribbons in the GLB (curves in the master), less volumetric than the Cycles hair.
- Shoes are a lofted last with a welted sole, laces and a toe-cap seam; they are not detailed leather uppers.
- Fingers are not individually rigged (hand moves with the wrist), the web build has no blink or smile morphs, cornea and lashes are dropped for the web.
- Face likeness comes from the FaceBuilder geometry and the photo albedo; it has been judged by eye against the photographs, not measured.
- About 3x the triangles of the first candidate: fine on desktop GPUs, untested on phones (this machine only has software WebGL, so FPS numbers here are meaningless).
