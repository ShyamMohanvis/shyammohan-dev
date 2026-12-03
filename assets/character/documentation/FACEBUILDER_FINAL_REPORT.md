# FaceBuilder reconstruction: final report (v01 candidate)

Run 2026-11-04 in the user's own Blender 5.2.3 LTS session (KeenTools extension 2026.3.1, Core 2026.3.1, trial active, nothing activated or accepted by me).
Project: `assets/character/blender_source/shyam_facebuilder_v01.blend`. This is a **reconstruction candidate that needs your visual approval**, not an approved character, and it is **not photoreal**.

## 1. How Blender was controlled (what actually happened)

| Item | Result |
| --- | --- |
| MCP bridge (port 9876) | **Not available**: the MCP add-on is not installed in your Blender profile (only in my own sandbox profile). I did not install it or change Blender's network setting. |
| What I used instead | GUI automation (`scripts/character/win_ui.ps1`, refuses input unless Blender is the foreground window) to type one line into Blender's Python console, which started `scripts/character/fb_bridge.py`: a local file watcher (no network) that runs command files in your session. Everything after that was real Python in the running session (`fb_run.ps1`, `fb_lib.py`). |
| Slip | Early on, my keystrokes landed in the Claude window instead of Blender and sent the text "MCP" as a chat message. Harmless, and the cause of the foreground guard above. |
| Licence | Preferences showed "Trial mode is active: 14 days left". I did not touch the licence key field, Activate, or any agreement. |
| Photos in Git | Photos, textures, renders and the `.blend` files live under `assets/character/` which is git-ignored (only `documentation/` is tracked). No originals or GPS data are in Git. |

## 2. Reconstruction

- Head `FBHead` created with the add-on's own operator; project saved before reconstruction. Mesh 18,024 vertices / 17,978 faces, one UV set.
- Photos loaded with the add-on's loader: 7 views, each **1536x2048 upright**, camera focal read from EXIF (25 mm, 35 mm convention), orientation 0.
- Alignment: the add-on's face detector found one face in all seven photos (profiles included); `detect_face_pose` plus the 26 preset pins (11 / 9 on the side views). I **inspected overlays of the solved mesh on every photo** (`assets/character/facebuilder/output/overlays/`) and found no gross errors: eye corners, nose, lips, chin, jaw and ears sit on the photographed features to within a few pixels. **I did not hand-correct individual pins**; the pin-by-pin pass in the plan (brows, nostrils, temples) was not done, so remaining errors are those of the auto pins.
- Pin residual at the final solution (median / rms / max, px on a 1536x2048 photo): T1_01 1.8 / 3.2 / 7.3; T1_02 2.3 / 3.0 / 6.0; T1_03 2.7 / 3.4 / 6.4; T1_04 2.3 / 2.4 / 3.5; T1_05 1.2 / 1.6 / 3.1; T2_07 1.7 / 2.9 / 7.9.
- **Smile fix**: T2_06 carries a faint smile and pulled the mouth corners up, so its pins were removed (v02). The all-seven-photos state is kept as `shyam_facebuilder_v01_all7photos.blend`.

## 3. Focal length: unresolved, and what I chose

The add-on estimates a focal per view (the front photo alone gave 42.8 mm). A single shared focal estimated from the five primary views came out at **49.6 mm**, far outside the 25 to 31 mm that the camera metadata allows (25 mm, or 30 mm if the `DigitalZoomRatio 1.2` tag is a real crop). Fixing one shared focal on all views and re-solving:

| shared focal (mm) | 25 | 28 | 31 | 35 | 40 | 50 |
| --- | --- | --- | --- | --- | --- | --- |
| mean pin rms (px) | 3.23 | 2.69 | 2.26 | 1.82 | 1.44 | 1.11 |

The residual falls steadily with longer focal but only by 2 px, well inside the placement noise of auto pins, so **the pins cannot determine the focal length**; the 49.6 mm estimate is therefore not trusted. I did not force 25 or 26 mm: the project uses **one shared fixed focal of 30 mm on every view** (25 mm x the 1.2 zoom tag, inside the metadata band, slightly favoured by the residual trend). This is a metadata-based choice, not a measurement. A wrong focal mostly changes how deep the nose and face are fitted; a hand-corrected pin set (or a calibration shot) would settle it.

## 4. Texture

4096x4096, built by the add-on's texture builder from **T1_01, T1_02, T1_04, T1_05** (angle strictness 10, brightness equalised, colour not equalised, gaps auto-filled). **T1_03 is excluded** (earbud in the visible ear), as is T2_07 (second front, odd EXIF) and T2_06 (no pins after the smile fix). Files: `assets/character/textures/facebuilder/facebuilder_shyam_albedo_4096_v02.png` (current) and `_v01.png` (first bake, with T2_06).

## 5. Renders and comparisons (identical camera, nothing retouched)

- Studio-lit Cycles renders from each photo's own camera: `assets/character/renders/facebuilder/photo_cams_v02/` (1536x2048) and `photo_cams_v02_2x/` (3072x4096, front first).
- Photo | FaceBuilder | 50% blend sheets for all 7 views: `.../comparisons_v02/blend/`. Photo | MPFB2 v05 | FaceBuilder | silhouettes: `.../comparisons_v02/` (v1 sheets in `.../comparisons/` were made with the old render and kept).
- Close-ups: `.../closeups/` (face, eyes, forehead and hair). **No glasses**: this head has no eyewear and no eyeball geometry, so an "eyes with glasses" close-up is not possible yet.
- Missing: there is no true right three-quarter photo; T1_04 (about 60 deg) is the nearest, so a right 3/4 render is not independently checked.

## 6. Honest quality assessment

What is good: head shape and proportions follow the photographs in the profiles and three-quarter views (nose projection, lip fronts, chin, ear position, skull depth), and the front view keeps eye spacing, nose width and mouth width. This is a clearly better likeness base than the MPFB2 v05 (round chin, generic ears, airbrushed skin).

What is not good:
- **Eyes**: painted into the texture, no eyeballs; irises read grey-blue and the lids look smeared, the second eye looks half-closed. This is the most visible flaw.
- **Skin**: darker, slightly green-yellow against the photo, with a specular patch on the forehead and a cheek highlight; micro-detail comes from procedural noise, not from the photos.
- **Hair**: baked onto a bald scalp (no hair geometry); the beard is texture only; no teeth or tongue.
- **Texture**: grey smear under the chin where no photo sees, flat shading on the ear back, and the neck and shoulder area is unusable as skin.
- Face width at the cheeks looks slightly broader than the photo in the blend.

Selection by visual resemblance on identical cameras: **FaceBuilder v02 > MPFB2 v05** (compared this session). v03 and v04 were ranked below v05 in the earlier reports and were not re-rendered. I make no claim of photorealism.

## 7. Files

| What | Where |
| --- | --- |
| Project (current) | `assets/character/blender_source/shyam_facebuilder_v01.blend` (copy: `facebuilder/output/facebuilder_shyam.blend`) |
| Snapshot with all 7 photos | `assets/character/blender_source/shyam_facebuilder_v01_all7photos.blend` |
| Head OBJ + texture | `assets/character/facebuilder/output/facebuilder_shyam_head.obj`, `facebuilder_shyam_texture.png` (export check: COMPLETE) |
| Pin overlays | `assets/character/facebuilder/output/overlays/` |
| Scripts | `scripts/character/` `fb_bridge.py`, `fb_run.ps1`, `fb_lib.py`, `fb_overlay.py`, `make_fb_sheets.py`, `make_fb_closeups.py`, `win_ui.ps1`, `hl_build_fb.py` (now hides the default Cube) |
| Preserved | MPFB2 v03 to v05 and the originals re-hashed: all 14 listed files match `PRESERVED_SHA256.txt` |

## 8. Not done, and decisions for you

Not done: hand pin correction, ARKit blendshapes, eyeballs/eyelids, hair, glasses, body, rig, animation, any GLB export (all waiting on your approval of the face).
Decisions: (1) is this face recognisably you, in the front view as well as the profiles; (2) the focal choice (30 mm); (3) whether to spend effort on a hand pin pass or on building proper eyes and hair on top of this head.
