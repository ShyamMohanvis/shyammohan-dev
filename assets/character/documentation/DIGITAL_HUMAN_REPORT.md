# Digital human: from the FaceBuilder head to a rigged, animated web character

2026-11-04. Source face: the preserved neutral-mouth FaceBuilder head (read-only, hashed). Nothing was re-fitted; no landmark optimisation was repeated.
**The candidate is `public/models/shyam_character_next.glb` (3.1 MB). It is not wired in, and it is not photoreal.** Stages and scripts: [`PRODUCTION_LOG.md`](PRODUCTION_LOG.md); one command rebuilds everything: `scripts/character/build_character_chain.sh`.

## Phase results

| Phase | Result | Evidence |
| --- | --- | --- |
| 1 Face | **Done, with limits.** Real eyes: globes with procedural iris/pupil, cornea dome, carved openings with lid thickness resting on the globe, caruncles, upper and lower lashes. Texture colour corrected from measurements. Chin smear replaced. Skin shader with SSS, varying roughness, pore and grain bump. | `renders/final_v05/final_face_*.png`, `final_eyes_glasses.png`, `vs_photos/` |
| 2 Hair, glasses | **Done, approximate.** ~14k curly Cycles strands rooted below a hairline measured on the front photo; top and fringe length cut by a third after the first blend showed the hair a third too tall. Black squarish-round acetate glasses (lens ~58 x 42 mm outer, heavy top rim, ~130 mm wide) sized from photo 20251230_170035, depth set from the nose bridge. | `final_idle_*`, `vs_photos/` |
| 3 QC renders | Front, left and right 45 degrees, left and right profile, face close-up, eyes with glasses: rendered. Compared with the photographs on the identical camera. | `renders/final_v05/` |
| 4 Body, outfit | **Done, generic.** MPFB2 male body; slate-grey blazer (open V, notch lapels, buttons, hip flaps, breast welt, lapel pin), light-blue shirt (panel, collar, cuffs), black trousers and belt, black leather shoes with soles, silver watch on the left wrist. | `sheet_full_body.jpg` |
| 5 Rig, animation | MPFB default rig, 163 bones including face bones; skin weights from MPFB, copied to the head by nearest vertex. Face controls as shape keys: eyeBlinkLeft/Right, mouthSmileLeft/Right, browInnerUp. Clips: Idle (with blink), Idle_Neutral, Walk, Run, Wave, Interact (presentation), Point, Celebrate. | Blender contact sheets `renders/anim_qc/`; browser test below |
| 6 Web export | GLB with 163 bones, 8 clips, morph targets, 2048 head albedo. Validated by gltf-transform (no errors). | below |

## What was measured, and what it changed

- Skin colour: render versus front photo at 38 matching skin points showed the render **too dark and slightly too red** (not the green-yellow I first reported; that was cheek shading). Linear gains 1.238 / 1.346 / 1.154 applied.
- Scale: interpupillary and outer-canthal estimates of the head size agree within 0.8% (0.1063 m per model unit); the head was then scaled by 0.96 to sit on the body (head height 227 mm).
- Hair: first blend against the photo: render hair top 305 px against 225 px; fixed.
- Pipeline bugs found only by checking outputs: MPFB stores its body-shape targets as shape keys (the stored mesh was up to 11 cm from the rigged body, which put clothing inside the shoulders); two new shape keys defaulted to 1.0 (permanent smile and raised brows); baked-world parts were lifted twice by the rig's 22 mm offset in the glTF (glasses and eyes 2 cm too high); renaming bones orphaned 224 animation curves (arms, head and neck stayed still in the browser until remapped).

## Portfolio test (honest scope)

- `Character.jsx` now reads `?avatar=next` and loads `shyam_character_next.glb` instead of `shyam_avatar.glb`; without the parameter nothing changes.
- In the real site (`/?avatar=next`): the file downloads (HTTP 200) and the page logs no errors. **I could not get the site's camera to frame the character** (after "Enter my world" and scrolling the canvas stays dark in this browser pane for the current avatar too), so I could not watch it walk inside the scene.
- Instead a temporary page (since deleted) loaded the same file with the same loader the site uses (GLTFLoader + meshopt) and drove each clip: 8 clips found, 163 bones, bones `UpperArmL/R, LowerArmL/R, WristL/R, Head, Neck` that `Character.jsx` looks up all present, morph targets present at weight 0. Every clip moved the wrists (half-cycle displacement: Walk 13 cm, Celebrate 8 cm, Wave 7 cm, Run 5 cm, Interact 2 cm; Idle and Point are subtle or held by design). Wave and Celebrate were checked by eye (right arm raised; both arms up); Walk and Run are checked in Blender sheets, not by eye in the browser.
- `Point` and `Celebrate` are extra clips; the portfolio's own pointing and celebrating are procedural arm aiming on top of the clips and use the renamed bones.

## File name conflict: please decide

You asked for `public/models/shyam_character.glb`. In this repository that file is the **stock Quaternius "Adventurer" used by the supporting cast** (`Npc.jsx`), while Shyam himself is `shyam_avatar.glb` (see `docs/AVATAR.md`). Overwriting it would swap every NPC for this model, so I did not. Options: point `AVATAR_URL` at the new file (then `shyam_avatar.glb` stays as the fallback), or move the NPC model first and take the requested name.

## Known weaknesses (not hidden)

- **Not photoreal.** Eyes and glasses read well at close range; skin, hair and clothing do not pass as photographs.
- Face: eyes have no tear film or refraction in the web version (clear-coat only); no teeth, tongue or mouth cavity, so the mouth cannot open (the jaw bone only stretches the lips); ears are the generic FaceBuilder ears; the texture's detail is limited by the source photos.
- Hair: random curl field, not a copy of your curl pattern; the web version is 3.1k flat ribbons (56k triangles), opaque, with no strand shading.
- Body: a generic MPFB male (about 1.74 m), not your measured proportions or height; hands are the base mesh; body skin is one colour.
- Clothing: shells with solidify, not tailored patterns; lapels and pocket flaps are projected patches with visible seams; the blazer hem is slightly ragged; trousers read slim; the shoes are lofted lasts and a sliver of foot skin shows at the instep.
- Animation: forward-kinematics clips with no foot planting, so feet slide a little; Run and Walk are plausible silhouettes, not mocap-grade.
- Cost: about 172,000 triangles (hair 56k, outfit 50k, head 35k, body 18k, eyes 8k, glasses 5k) and 163 bones on one skeleton; frame rate was not measured.

## Decisions for you

1. Is the face and hair recognisably you (and is the hair volume right)?
2. How to ship it: swap `AVATAR_URL`, or free the `shyam_character.glb` name first.
3. Do you want me to spend the next effort on teeth and mouth interior, a hair pass against specific photos, or the shoes and tailoring?
