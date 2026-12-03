# Head reconstruction v03: photo-fitted parametric head

Written 2026-11-04. **Status: geometry preview, does not yet pass visual inspection.** The body, outfit, hair, rig and
export steps have not been started, on purpose.

## 1. What this is, and what it is not

A **landmark-fitted MPFB2 parametric head**: the MPFB2 adult-male base mesh plus 141 face modifiers (head, forehead,
eyebrows, eyes, nose, mouth, chin, cheeks, ears, neck), solved so the head's landmarks and outline match your
original photographs through an estimated pinhole camera per photo.

- It is **not** FaceBuilder, not a scan and not photogrammetry. FaceBuilder has not been installed or run.
- It is **not** the MPFB2 default human: every face modifier value was solved from your photos
  (`blender_source/head_fit_v03_modifiers.json`). It is still built from MPFB2's base skull, ears and topology.
- It has **no photo texture, no hair, no eyebrows, no teeth**. Skin is a plain colour, so the renders say
  nothing about skin or hair likeness. The ears and the back of the skull are **not constrained by any
  measurement**: MediaPipe has no ear landmarks and the outline terms only cover the face side from eye line to chin.
- No AI-generated reference was used for any measurement.

## 2. Method (all scripts in `scripts/character/`)

1. **Photos.** 22 glasses-free face photos, flipped to true orientation (every original is a mirror view). MediaPipe
   Face Landmarker found landmarks in 20 (`153019` and `153119` gave none); zoomed-crop retries rescued four profiles.
2. **Camera.** Pinhole, f = 1479.2 px (EXIF 25 mm equivalent on a 1536x2048 frame), one pose per photo.
3. **Landmark-to-surface mapping.** The baseline MPFB2 head was rendered from 11 angles, MediaPipe was run on those
   renders, and each landmark was ray-cast onto the mesh (469 of 478 mapped; median disagreement between views
   1.3 mm). Each landmark is a barycentric surface point, so it stays linear in the mesh vertices.
4. **Linear face model.** Modifier target deltas read from MPFB2's own files (unit scale checked against MPFB2's
   loader: within 0.3 mm). 387 interior landmarks (face oval and eyebrows excluded: the oval is occlusion-dependent
   and the baseline has no brows).
5. **Joint fit** (`fit_head.py`): 141 modifier values plus 16 camera poses, robust soft-L1 loss, visibility
   weighting, left/right symmetry prior, light ridge prior. Outline terms: the facial silhouette against the plain wall
   (profile and three-quarter views) and the jaw outline (frontal views), warm-started from the landmark-only fit with
   outline samples more than 18 px off discarded (wall clutter such as the key holder and switch plate wrecked an
   un-filtered attempt: landmark error doubled and ear/neck modifiers saturated).
6. **Checks.** Renders of the fitted head from each photo's own estimated camera, composited against the photo.

Views dropped (4 of 20, leaving 16): `152839` (a false detection on the ear), `152958` and `152905` (marginal),
`152856` (auto-filtered, 6.2% error with the neutral head).

## 3. Measured results

| Check | Result |
| --- | --- |
| Mean landmark reprojection error | 2.32% -> 1.27% of face size (neutral head -> fitted) |
| Frontal / three-quarter views | 0.7-1.5% (about 4-9 px on a 1536x2048 photo) |
| Weakest views | `152830`, `153124`, 2.5-2.6% (extreme right-side shots, small faces) |
| Modifiers at their limit | 0 of 141 |
| Mean proportion error vs the neutral frontal photos | 6.3% |

Proportions relative to inter-pupil distance (photo vs fitted model), neutral frontal views 153113 / 153107:

| Feature | Photo | Model |
| --- | --- | --- |
| Eye width (right / left) | 0.44, 0.43 / 0.44, 0.44 | 0.44, 0.44 / 0.46, 0.47 |
| Nose width | 0.53 | 0.56-0.57 (+6%) |
| **Mouth width** | **0.71-0.74** | **0.80-0.83 (about +11%)** |
| Lip height | 0.28-0.34 | 0.28-0.30 |
| Nose length | 0.70-0.74 | 0.70-0.77 |

Loosening the regularisation (ridge 30 -> 12) did not change the mouth: 6.3% -> 6.4% (v04, not kept).

## 4. Honest visual assessment

In the overlays the eyes, nose, mouth line, head position and, after the outline terms, the nose-lip-chin profile
register well from the front through to the profile. **It still reads as a generic male head, not as you.**
Known defects:

- **Mouth about 11% too wide and the lower face narrower than yours** in frontal views. Not caused by the ridge
  prior. Suspects, not yet tested: the lip-corner landmarks mapped from a clay face, or the range of MPFB2's mouth modifiers.
- Nose slightly wide and its tip too pointed in some angles.
- `152830` (right side, looking up): the model nose overshoots; its outline samples were mostly wall clutter.
- No right three-quarter photo exists (the right side starts at about 60 degrees), so the right three-quarter
  render is a prediction, not a fit.
- The skull and ears are base-mesh shapes. No hair or brows, which carry much of the recognisability.

## 5. Files

| File | What |
| --- | --- |
| `blender_source/head_fit_v03.blend` | Blender 5.2 source: fitted head, eyes, materials, studio camera and lights, fitted modifier values as custom properties |
| `blender_source/head_fit_v03_modifiers.json` | The 141 solved modifier values |
| `renders/head_fit_v03_{front,left34,left_profile,right34,right_profile}.png` | 1024x1280 Cycles studio renders (clay-style skin, AgX) |
| `renders/head_fit_v03_preview_strip.jpg` | All five in one strip |
| `renders/head_fit_v03_vs_photos_A_front_34.jpg`, `..._B_profiles.jpg` | Rows: original photo, fitted head from that photo's camera, 55% blend |
| `blender_source/_work/` (git-ignored) | Intermediate numpy data, landmark detections, overlays, fit logs |
| `scripts/character/` | The whole pipeline, reproducible from the photos |

## 6. Where the 12 requested steps stand

| # | Step | State |
| --- | --- | --- |
| 1 | Verify originals and un-mirrored copies | Done. 35 originals match their SHA-256 and are read-only. **A bug was found and fixed:** my earlier un-mirrored copies were sideways (2048x1536); now all 18 are upright 1536x2048, EXIF intact, and each equals the mirrored original to within 0.4 grey levels |
| 2 | Best front / left three-quarter / right three-quarter | Front `153113` (yaw 0.4 deg, neutral, no glasses; backup `153107`). Left three-quarter `153200` (52.6 deg, bare ear, sharp). **Right three-quarter: none exists**; closest is `152830` at about 60 deg, looking up |
| 3 | MPFB2 in your desktop Blender | **Cannot confirm.** A Blender window is open (a recovered, unsaved `shyam_avatar` file) but its bridge port 9876 is closed. MPFB2 2.0.18 was installed only into private headless profiles |
| 4 | Asset pack | **Done.** 280,737,770 bytes, 517 entries, zip CRC check passed, SHA-256 `b542127a8e25547c7c29c19f2d1d2adb9a664c80396ecd694095dbc8028a0107` (MakeHuman publishes no checksum, so this proves integrity, not origin). Not yet installed into any Blender |
| 5 | FaceBuilder compatibility | **Undetermined.** The vendor's 0.48 MB pack was downloaded for reading only (not installed, no trial started): its manifest declares `blender_version_min = "2.80.0"` and no maximum, with no native binaries in it. No KeenTools page names Blender 5.x; the only 5.2 report is an open GitHub issue (361) about a Linux hang on 4.5.13 and 5.2.2. Only installing it can settle this, and that starts the trial |
| 6 | Reconstruction workflow | Established and run: photo-driven fit of the MPFB2 model (this report). FaceBuilder stays an optional upgrade |
| 7 | High-quality head preview | Rendered (clay-style; see sections 1 and 4 for what that means) |
| 8 | Compare with photos | Done: overlays, outline checks, proportion table, comparison sheets |
| 9 | Refine facial structure | **In progress; not passed** (section 4) |
| 10-12 | Body and outfit, hair/eyeglasses/skin/clothing materials, rig, animate, export | **Not started.** Blocked by the gate you set: the head must pass visual inspection first. The working portfolio character is untouched |

## 7. Next refinements (no purchases needed)

1. Fix the mouth and nose width: add explicit proportion priors from the neutral frontals, test the lip-corner
   landmarks, and let the asymmetry modifiers (`asym/*`) in.
2. Add the jaw and face-oval constraint properly for frontal views, using real silhouette extraction.
3. Bake the photographs onto the fitted head (multi-view projection) so likeness can be judged with skin, brows and
   beard, then model hair as a separate object.
4. Install the CC0 asset pack to get proper skin, eyes, brows, lashes and teeth.
5. If FaceBuilder runs on Blender 5.2.3 and you choose to use it, compare its head against this fit.

## 8. To confirm MPFB2 in your own Blender

In the Blender window that is open: Edit, Preferences, Get Extensions, the down-arrow menu, Install from Disk, pick
`C:\Users\SHYAM MOHAN\Tools\_downloads\mpfb-2.0.18\add-on-mpfb-v2.0.18.zip`. That window holds a recovered, unsaved
file, so save it first if you need it. To bring the bridge back I need Blender started with the MCP server running
(it ran earlier with `--online-mode`; why it is down now is **unverified**).
