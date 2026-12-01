# Character v2: art direction and body-asset evaluation

2026-11-04. Status: **evaluation only. Nothing has been downloaded, built or exported for v2 yet.** The first prototype stays as it is (`shyam_character_next.glb`, `shyam_human_v05a_rigged.blend`, the FaceBuilder masters, textures and clips are preserved and untouched).

## 1. Why the prototype is rejected (my own assessment, matching yours)

- Body: MPFB2's generic default male. Proportions are average, hands and feet are base-mesh quality, the skin is one flat colour, the pose is rigid.
- Clothing: shells cut from the body surface and solidified, with projected patches for lapels. That is the "plastic over a mannequin" look: no seams, no collar roll, no sleeve construction, no folds.
- Head: a FaceBuilder head scaled onto a different body, joined under a collar; the neck/ear/hairline relationships were never authored, only placed.
- Presentation: judged mostly under dark or grey lighting.

Nothing below tries to patch those. The body and the garments are replaced.

## 2. Body base-mesh evaluation

Requirements: realistic anatomy and proportions, natural shoulders and neck, real hands and feet, clean quad topology with UVs, a licence that allows a public portfolio, obtainable without purchase or account, compatible with joining the FaceBuilder head.

| Candidate | Licence (verified?) | Obtainable free | Fit to the brief | Verdict |
| --- | --- | --- | --- | --- |
| **Blender Studio "Human Base Meshes" v1.4.1** (realistic male full body; neutral hand, foot, head, teeth + gums + tongue, eyeball; credited to community artist dan2) | **CC0** on blender.org's own download page; the CC0 legal text and any exception for the "community contributions" are not stated on the pages I read | Yes: `human-base-meshes-bundle-v1.4.1.zip`, 50,643,039 bytes (about 48 MiB), from Blender's own download server | Anatomy from scan averages, clean quad topology, UVs (UDIM-ready), multires for the realistic assets, separate teeth/gums/tongue (solves the missing mouth interior) and an eyeball. **Not stated:** polycount, pose, whether rigged (the forum thread says "I would not add a rig"), ears/torso as separate parts. A forum comment says the male realistic figure may need improvement | **Recommended, subject to inspection** |
| MPFB2 / MakeHuman (current) | CC0 assets | Already installed | The thing being replaced | Rejected |
| itch.io "male base mesh" (orange-juice-games), CC0 GLB with rig | CC0 per a search listing; page not read | Free | Quality, topology and hands unknown; likely game-prototype grade | Not evaluated; only if the primary fails inspection |
| BlendSwap "Generic Male Basemesh (rigged)" | CC0-style per listing | Free | Older; the uploader says topology was not fixed | Rejected |
| MetaHuman / Character Creator / Daz / Mixamo | Licence ties use to a specific engine or needs a paid plan or an account | No | Quality would be right, access is not | Out of scope (no purchases, no accounts) |
| Paid realistic bases and garments (Superhive, CGTrader, TurboSquid, RenderHub) | Royalty-free but paid | No | Would meet the bar | Out of scope without your approval to buy |

Honest limit stated up front: a free base mesh gives **anatomy**, not a finished digital human. Skin micro-detail, a MetaHuman-grade face, groomed hair and tailored garments would normally come from paid or scanned assets. What I can promise is a real step up in anatomy, hands, feet and mouth, and garments built as garments (below). If the inspected mesh does not clear the gates in section 5, I will report that instead of building another mannequin.

## 3. Pipeline for v2 (nothing existing is overwritten)

1. Download the bundle (needs your yes, below), unzip into its own new folder, inspect in Blender: object list, polycounts, pose, UVs, topology around hands, feet, neck, ears; check for scripts or drivers inside the `.blend` before trusting it. Record the licence file or text found inside it.
2. Body: take the realistic male full body at a game-usable level (decimate the multires or use the base level), pose to a relaxed A-stance, fix proportions to a believable adult man (about 1.72 to 1.75 m, shoulder width and neck from the photos), shape the neck and trapezius so the FaceBuilder head joins naturally.
3. Head: keep the FaceBuilder identity; cut the head at a natural neck line, join to the new neck with matched edge loops (bridge, then relax), blend skin colour across the seam in one shared material, rework ear shapes and hairline against the photos, re-use the eyes and lids already built. Use the pack's teeth, gums and tongue for a real mouth interior, with the lips opened by a jaw morph.
4. Garments as garments: each piece is a set of flat pattern panels (blazer: front, side panel, back, sleeve top/under, collar, lapel facing, pocket flaps; shirt: front, back, sleeves, collar stand, collar, cuffs; trousers: front/back legs, waistband). Panels are sewn together and draped on the posed body with Blender's cloth solver (sewing springs, collision with the body, shrunk to fit, then relaxed) so seams, ease, sleeve pitch and folds come from the simulation, not from extrusion. Then: solidify for real fabric thickness, hand-placed top-stitch and seam geometry or normal maps, individual button meshes with thread, buttonholes, lining visible at the lapel roll, collar roll, a breast welt and flap pockets. Shoes are modelled as shoes (last, sole, welt, heel, laces, toe cap) over the new feet. Watch: case, bezel, crown, bracelet links.
5. Materials: wool twill for the blazer (target `#4e5a62` base, sheen, a procedural weave normal map, slight colour variation), light-blue shirt cotton with fine weave, black wool trousers, leather with a proper roughness and creasing map, brushed steel for the watch. Skin: the corrected FaceBuilder albedo for the head, a matched body albedo, subsurface scattering, roughness and a pore normal map generated from the albedo.
6. Rig and animation: Rigify (or the existing 163-bone rig re-fitted) on the new body, weights transferred and hand-checked at shoulders, elbows, wrists, hips and knees; the eight existing clips re-targeted by the same FK solver, with the foot sliding fixed (plant the stance foot using the clip's stride length).
7. Presentation renders (before any GLB, before any portfolio work), neutral bright studio, three-point lighting on a light grey sweep, no dark environment: full-body front, three-quarter, side and back; face close-up; clothing close-up. Same cameras for the old and the new character.
8. Quality gate (section 5), then export `public/models/shyam_character_v2.glb` and `assets/character/blender_source/shyam_master_v2.blend`, then test in the real portfolio: idle, walk, run, wave, point, celebrate, camera framing, real browser rendering.

## 4. Look targets

- Blazer slate grey `#4e5a62` (about linear 0.076, 0.102, 0.122), light-blue shirt (about `#a9c0e2` in daylight, from the black-frames photo), black trousers, black leather shoes, silver watch on the left wrist, small dark lapel pin, black squarish-round glasses already sized from the photo.
- Proportions: head about 1/7.5 of stature, shoulder width about 2.5 heads for an average adult male, natural neck, hands a realistic size (about 0.75 of face length).
- Lighting for every review render: key softbox at 45 degrees, fill at about 30% of the key on the opposite side, rim light from behind, light neutral backdrop, exposure set so skin and fabric read at normal brightness.

## 5. Quality gate (a replacement only ships if it wins)

Side-by-side, same cameras, old versus new, scored on: facial presentation, body proportions, clothing, materials, hair, hands, shoes, overall realism. New must be visibly better on every row, and none may regress. Hard fails: visible mannequin shape, plastic cloth, broken or fused fingers, shoes that intersect the feet, a visible neck seam, an oversized head. If the inspected base mesh fails the anatomy rows (hands, neck, shoulders, feet) in step 1, the stop rule applies: report the limitation, keep the prototype.

## 6. What I will not do

Buy assets, create accounts, run any downloaded script, or claim photorealism. The result will be called what it is (stylised or realistic stylised), judged from renders.
