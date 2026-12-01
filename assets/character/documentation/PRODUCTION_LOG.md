# Digital-human production log (from the FaceBuilder base head)

Source of truth for the face: `blender_source/PRESERVED/shyam_facebuilder_v01_neutral_best.blend` (+ `_all7photos`, texture `_v02`), all read-only and hashed in `PRESERVED_SHA256_facebuilder.txt`.
Nothing here replaces `public/models/shyam_character.glb` (see DIGITAL_HUMAN_REPORT.md: that file is the stock NPC model, not Shyam). The candidate is `public/models/shyam_character_next.glb`.
The whole chain below rebuilds from the preserved head with `scripts/character/build_character_chain.sh`.

| Milestone | File | What it holds | Script |
| --- | --- | --- | --- |
| v02a | `blender_source/shyam_human_v02a_eyes.blend` (+ `.json` sidecar) | Real eyes: globes with procedural iris/pupil, cornea dome, carved lids with thickness, caruncles, lashes; physical skin shader; head scaled by measured 0.1063 m/unit | `hl_eyes_v02.py` |
| texture v03 | `textures/facebuilder/facebuilder_shyam_albedo_4096_v03.png` | Per-channel linear gains 1.238/1.346/1.154 measured against the front photo at 38 skin points, chin smear replaced | `fix_texture_v03.py`, `hl_tex_samples.py` |
| v02b | `blender_source/shyam_human_v02b_hair_glasses.blend` | ~14k curly Cycles hair strands (hairline measured on the front photo, top/fringe length tuned to the photo), black acetate glasses sized from photo 20251230_170035 | `hl_hair_glasses_v02.py` |
| v03a | `blender_source/shyam_human_v03a_body.blend` | MPFB2 male body (shape keys baked in) + default rig (163 bones incl. face), FaceBuilder head scaled x0.96 onto the eye bones, nearest-vertex skin weights | `hl_body_v03.py` |
| v04a | `blender_source/shyam_human_v04a_outfit.blend` | Slate-grey blazer (lapels, buttons, pockets, pin), light-blue shirt (panel, collar, cuffs), black trousers + belt, lofted leather shoes with soles, silver watch (left wrist), all cut from the body surface and skinned to the rig | `hl_outfit_v04.py` |
| v05a | `blender_source/shyam_human_v05a_rigged.blend` | Face shape keys (eyeBlinkL/R, mouthSmileL/R, browInnerUp) and 8 FK clips: Idle, Idle_Neutral, Walk, Run, Wave, Interact, Point, Celebrate | `hl_anim_v05.py` |
| web GLB | `public/models/shyam_character_next.glb` (raw: `exports/shyam_character_next_raw.glb`) | Skinned, 163 bones, 8 clips (+blink/morph merged into Idle), 2048 head albedo, painted iris texture, hair as flat ribbons | `hl_export_web_v06.py`, `optimize-human.mjs` |
| stills | `renders/final_v05/` | Cycles posed full-body and face stills; photo/render/blend sheets in `vs_photos/` | `hl_final_renders_v05.py`, `make_fb_sheets.py` |

Bugs found by measuring rather than looking (all fixed): the first colour read of the texture showed the render too dark and slightly too red, not green-yellow; MPFB stores its macro targets as shape keys so the stored body mesh was up to 11 cm away from the evaluated, rigged body; two newly added shape keys defaulted to 1.0; baked-world parts were offset by the rig's 22 mm lift in the glTF; bone renames orphaned 224 animation curves (arms, head and neck did not move until the paths were remapped).
