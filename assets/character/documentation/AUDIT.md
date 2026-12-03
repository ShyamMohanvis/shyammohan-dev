# Photoreal digital human: environment audit

Date: 2026-11-03. Nothing was modelled for this brief yet. This document records what the machine can and
cannot do, so the next step is chosen honestly rather than faked.

## 1. Environment

| Item | Finding |
| --- | --- |
| Blender | 5.2.3 LTS at `C:\Program Files\Blender Foundation\Blender 5.2\blender.exe` (portable install, no admin). Python 3.13.13. |
| Cycles / GPU | Cycles enabled. NVIDIA GeForce RTX 3050 Laptop GPU, **4 GB VRAM**, CUDA and OptiX both detected. OptiX-denoised 384x384 / 32-sample smoke render: 4.4 s. CPU: i5-12450H, 8 cores. RAM 15.7 GB. Free disk: C 48.8 GB, D 134.9 GB. |
| 4 GB VRAM | Fine for portrait renders and a ~1-2M-triangle head; heavy hair and 8K texture sets will need care or CPU fallback. |
| HDRIs | 8 built in (`city, courtyard, forest, interior, night, studio, sunrise, sunset`). No downloaded studio HDRI. |
| Python tooling | System Python 3.14: mediapipe 0.10.35, opencv 4.13, numpy 2.4, scipy 1.17, onnxruntime 1.28, Pillow, torch 2.11 (**CPU build, no CUDA**), transformers 5.5. |
| Network | Measured **15-28 KB/s** to Cloudflare and extensions.blender.org. A 45 MB download is roughly 30-50 minutes; ~140 MB is roughly 2 hours. This governs what is practical. |

## 2. Add-ons and character tools

| Tool | Status |
| --- | --- |
| **KeenTools FaceBuilder** | **Not installed** (searched Blender's add-on, extension and user folders, Downloads, Documents, Desktop). Commercial software; cannot be bought, activated or bypassed from here. |
| **MPFB2** (MakeHuman plugin) | Not installed. Available free in the official catalogue: `mpfb` 2.0.18, 44.9 MB, GPL-3.0-or-later. It also needs separate asset packs, downloaded separately (not from inside Blender). Updated 2026-11-04: `makehuman_system_assets` (skins, eyes, eyebrows, eyelashes, teeth) is **267 MB**, CC0; the add-on's notes list fixes up to Blender 5.2. Add-on download started 2026-11-04. |
| **Rigify** | Bundled with Blender (0.6.10, human meta-rig available) but disabled. A non-persistent enable attempt during this audit left it half-registered in the running session; **restart Blender before using it**. |
| MCP bridge (`mcp` 1.0.3) | Installed and working; this is how scripts reach Blender. |
| Sculpting / grooming | Blender's own tools exist, but they are interactive. Scripted geometry cannot replace a sculptor's work on eyelids, lips, ears or hair clumps. |
| Hair | Blender hair curves and geometry-nodes hair exist; a groomed strand set that survives conversion to web hair cards is a manual, multi-hour task. |

## 3. Reference photographs

Only **one** photograph exists on the machine (searched the session upload folder, the project, Pictures,
Downloads and Desktop): `references/reference_01_front.jpg`, 1500x2000, 216 KB, copied read-only with matching
SHA-256. Near-frontal (MediaPipe: yaw 0.1, pitch 5.0, roll 2.3 degrees), glasses on, slight smile, flat front
light, cropped at the thighs.

Consequences: no side profile (nose depth, ear shape and jaw line cannot be measured, only guessed), no
back or three-quarter view, glasses covering the eye region, expression slightly non-neutral (eyes looking
down, smile blendshapes 0.40-0.51), legs, feet and shoes not shown.

MediaPipe face landmarker (Apache-2.0, 3.8 MB model fetched into `source/`) produced 478 landmarks, saved to
`source/landmarks_reference_01.json`, overlay in `renders/landmarks_overlay_reference_01.jpg`:
inter-pupil 112.7 px, face width 241.3 px, face height 287.3 px, face w/h 0.840, IPD/face width 0.467, nose
width/IPD 0.649, mouth width/IPD 0.824, eye line to chin 0.672 of face height.

## 4. Existing character assets (not touched)

`public/models/shyam_character.glb` (stock Quaternius Adventurer, **now used for the supporting cast**),
`public/models/shyam_avatar.glb` (my earlier procedural avatar), `public/models/team/*.glb`,
`assets-src/chars/{adventurer,business,casual,hoodie,suit}.glb`, `shyam_avatar.blend`, `shyam_avatar_raw.glb`.

## 5. Where each requirement stands

| Brief section | Can be done here | Needs |
| --- | --- | --- |
| 2. Face reconstruction from the photo | Landmark extraction and texture projection: done as far as one photo allows (landmarks saved). | **FaceBuilder licence plus a person placing pins in Blender** (and ideally 3+ photos). Without it I will not claim an accurate reconstruction. |
| 3. Full body, clothes, accessories | Body base and proportions via MPFB2; clothing as separate meshes; accessories. | MPFB2 + asset packs (about 3-5 h for the 267 MB system pack at the measured speed). Folds and stitching are sculpt work. |
| 4. Photoreal skin | SSS, roughness variation and procedural micro-normals in Cycles. | Real pore detail normally comes from licensed scan textures; I will not download or use any without a verified licence. |
| 5. Hair | Curl-generating geometry-nodes hair is possible. | Hours of manual grooming for strand quality; conversion to cards for the web. |
| 6. Cloth materials | Procedural fabric, stitch and leather materials. | Wrinkle detail by sculpt or simulation. |
| 7. Topology, UVs, master model | MPFB2 supplies production topology and UVs. | MPFB2. |
| 8. Rigging | Rigify human rig, weights, facial shape keys (MPFB2 includes expression targets). | Blender restart; new animation clips (see 9). |
| 9. Eleven animations | Locomotion, wave, point, present, inspect, celebrate can be keyed or retargeted from the existing clips. | "Not robotic" needs an animator's review; retargeting needs the rig mapped. |
| 10. Cycles renders (A-F) | Yes (GPU works). | A real face first, or the portrait renders will expose it. |
| 11. Master + web outputs | Yes, once a master exists. | Web size budget decisions (see below). |

**Honest summary:** with one photo, no FaceBuilder and a slow network, a photoreal likeness cannot be produced
today. The only face currently in the project is the earlier photo-projection, which is not photoreal.

## 6. Open decision: the web destination

The brief names `public/models/shyam_character.glb` as the final web file. That file is currently the stock
model that the **supporting cast** loads (`Npc.jsx`). Promoting a photoreal Shyam there would turn every NPC
into Shyam. Before promotion the stock model must be copied to a new name (for example `npc_character.glb`)
and `MODEL_URL` repointed. Until the replacement passes QC, the working character stays as it is.

A photoreal character will also be much heavier than the current 1.0 MB avatar. A realistic web budget is
roughly 3-6 MB and 30-60k triangles with 2K textures; a 4K skin set will not load acceptably on phones.

## 7. External assets and licences

| Asset | Licence | Used? |
| --- | --- | --- |
| Blender 5.2.3 | GPL-3.0-or-later | Yes |
| MediaPipe + `face_landmarker.task` | Apache-2.0 | Yes (landmarks only) |
| Quaternius Ultimate Animated Character Pack | CC0 1.0 | Yes (skeleton, clips, weights) |
| MPFB2 2.0.18 | GPL-3.0-or-later (add-on); core assets and `makehuman_system_assets` CC0; several optional packs CC-BY (credit required) | Downloading (add-on only) |
| KeenTools FaceBuilder | Commercial subscription (15-day trial); output "belongs to you" per KeenTools' site, EULA unread | Not installed, not used |

## 8. Decisions needed from the owner

1. Is FaceBuilder (or another licensed face-reconstruction tool) acceptable, and will you do the pin-fitting?
2. Can you supply more photographs (neutral expression, even light, left and right profiles, three-quarter
   views, ideally one without glasses)?
3. May MPFB2 and its asset packs be downloaded? (Corrected 2026-11-04: the system pack is 267 MB, about 3-5 hours here, not 140 MB.)
4. Confirm that the NPC cast may move to its own model file when the new Shyam is promoted.

## 9. Decision log

- **2026-11-04: owner chose the FaceBuilder route.** Steps only the owner can take (photos, licence, install, pin
  fitting) and the plan for joining the FaceBuilder head to the MPFB2 body are in
  [`FACEBUILDER_HANDOFF.md`](FACEBUILDER_HANDOFF.md).
- Findings that change the plan: KeenTools lists Blender "2.80 and newer" but never mentions 5.x; FaceBuilder cannot
  take a custom head and MPFB2 documents no external-head import, so the head has to be *transferred* onto the MPFB2
  head rather than swapped in; the written FaceBuilder guide was unreadable (HTTP 403) and its EULA was not read.
- Asset pack: started on the owner's go-ahead; one mirror ran at about 3 KB/s, the other (`files.makehumancommunity.org`)
  at about 280 KB/s, so the download moved there and resumes.
- **2026-11-04: 35 original photographs received** (not the "reference pack" the brief describes: no AI sheets inside).
  Audit, categories, selection and the discovery that every photo is a mirror view are in
  [`REFERENCE_SELECTION.md`](REFERENCE_SELECTION.md). Brief-versus-photo conflicts (glasses are black *round*, blazer is
  slate grey not charcoal, no shoe photo exists) are listed there. MPFB2 2.0.18 was verified headless on Blender 5.2.3
  but is not installed in the owner's Blender yet.
- **2026-11-04: first photo-driven head.** MPFB2 face modifiers fitted to landmarks and outlines of the owner's
  photographs (no FaceBuilder, no AI references). Source, renders, metrics and the open defects (mouth about 11% too
  wide, no hair/brows/texture) are in [`HEAD_RECONSTRUCTION_v03.md`](HEAD_RECONSTRUCTION_v03.md). The head does not pass
  inspection yet, so body, outfit, rig and export are not started. The system asset pack is downloaded and verified.
- FaceBuilder 2026.3.1's manifest has no upper Blender version, but 5.x support is not stated and a Linux hang on 5.2.2 is
  open upstream; running it would start the 15-day trial.
- **2026-11-04 (later): FaceBuilder compatibility evidence strengthened.** Reading the downloaded (not installed) 2026.3.1
  pack's own code: `supported_blender_versions` includes (5, 0), (5, 1), (5, 2) and its supported Python list includes 3.13
  (Blender 5.2.3 ships 3.13.13). Declared support, not proof; running it still starts the trial.
- **2026-11-04 (latest): v05 candidate and FaceBuilder readiness.** v03 and v04 are preserved read-only with hash manifests; v05 adds
  hand-set eye and ear modifiers, a best-view-detail texture, looser hair and resized glasses and is **not approved**
  ([`HEAD_V05_REPORT.md`](HEAD_V05_REPORT.md)). FaceBuilder: pack and core verified statically (add-on whitelists Blender 5.0-5.2; core ships
  `cp313-win_amd64`), EULA read in full, **not installed or run; trial not started; waiting for the owner's explicit EULA acceptance**
  ([`FACEBUILDER_EXPERIMENT.md`](FACEBUILDER_EXPERIMENT.md)).
- **2026-11-04 (latest): FaceBuilder preparation complete; waiting only for the owner's licence acceptance and trial start.**
  Packs staged and hash-checked, core's Python-3.13 binary statically verified (all imports resolve), 10 photographs staged in true orientation with
  EXIF set so FaceBuilder derives the measured 1479 px focal length, pin plan and guides written, post-trial toolkit dry-run on a stand-in project
  (silhouette overlap 0.9999 with the v05 baseline), MPFB2 versions preserved read-only with a scripts snapshot. See
  [`FACEBUILDER_START_HERE.md`](FACEBUILDER_START_HERE.md), [`FACEBUILDER_PIN_PLAN.md`](FACEBUILDER_PIN_PLAN.md),
  [`MPFB2_VERSIONS.md`](MPFB2_VERSIONS.md). No KeenTools code has been executed.
- **2026-11-04 (final audit): camera consistency PASS, one caveat.** All staged photos are the same Galaxy S24 FE front camera with identical optical tags,
  but every one carries `DigitalZoomRatio = 1.2`, so the true focal length (1479 px or about 1775 px) cannot be fixed from the EXIF or from image content. The earlier
  25 to 26 mm EXIF edit was reverted; the staged set is now 7 photos with the camera's own focal tags; FaceBuilder must estimate one shared focal length.
  Add-on and core versions match (2026.3.1; core `build_info.txt`). See [`FACEBUILDER_CAMERA_AUDIT.md`](FACEBUILDER_CAMERA_AUDIT.md).
- **2026-11-04: head v04 built** (photo-baked skin, eyes, brows, curly hair, glasses) and compared against the photos from identical
  cameras. **Not approved**: see [`HEAD_V04_REPORT.md`](HEAD_V04_REPORT.md) for the diagnosis, method comparison, defects and
  the approval-gate assessment. `head_fit_v03.blend` is unchanged (hash verified).
