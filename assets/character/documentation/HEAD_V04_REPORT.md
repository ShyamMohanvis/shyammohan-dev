# Head v04: photo-fitted head, photo-baked skin, eyes, brows, curly hair, glasses

Written 2026-11-04. **Verdict: not approved. The approval gate (section 7) is not passed, so body, outfit, rig and export
have not been started.** v04 is a large step up from v03 (a bald grey clay head) but it is still a stand-in, not a likeness
you should sign off. Nothing here is a scan, and no AI-generated reference was used for any measurement.

`head_fit_v03.blend` is unchanged (SHA-256 `498143b9...5125`, identical before and after). All 35 original photographs still match
their SHA-256 and are read-only. Earlier v04 passes are kept in `renders/iterations/v04_pass1` and `v04_pass2`.

## 1. What v04 is

- **Geometry:** the MPFB2 adult-male mesh with 172 face modifiers solved from your photos (v03 had 141; the 31 `asym`
  left/right modifiers were added). Camera model: pinhole, f = 1479 px (EXIF 25 mm equivalent). Ears, neck and temple
  asymmetry are frozen at 0 because nothing measures them.
- **Skin colour:** your photographs projected onto the head UV layout (4096 x 4096, face about 800 px across, finished with a light
  unsharp mask): per texel, the 3D point is projected into each usable photo through that photo's estimated camera, kept if it faces
  the camera and is not occluded, colour-matched to the frontal reference and blended. Ten photos contribute; the nine photos with the
  earbud in the visible ear are excluded. Hair-dark pixels above the brow line are dropped (the hair is a separate object).
- **Built on top:** subsurface skin shader, eyeballs with cornea, brow and lash strands placed from your photo landmarks, about 13,000
  procedural curly hair strands, round black glasses. The black neckline is a stand-in for the turtleneck in the photos.
- **Source:** `blender_source/head_fit_v04.blend` (texture packed inside). Texture: `textures/head_albedo_v04.png` plus
  `head_albedo_v04_coverage.png` (what the photos actually saw: 38.8% of head texels; the rest is filled).

## 2. Step 2: diagnosis of the differences you listed

| Difference | Measured | Cause found | What I did | Result |
| --- | --- | --- | --- | --- |
| Mouth about 11% too wide | mouth width / pupil distance, neutral frontals: photo 0.71-0.74, v03 0.80-0.83 | Not the model: sweeping `mouth-scale-horiz` showed the head *can* reach 0.74 at -0.6 and the frontal error improves, but the strong ridge prior plus the side views vetoed it | Extra weight on near-frontal photos, looser ridge and robust scale | **0.75-0.78**: about 5% wide, improved, not fixed |
| Nose about 6% too wide | photo 0.53, v03 0.56-0.57 | Not isolated | Same re-weighting | **0.55-0.57**: essentially unchanged |
| Lower face narrower | By eye in the pass-1 render: narrower. By MediaPipe's face-oval landmarks: the head was 3.7% *wider* | The oval landmarks sit **inside** the true outline, so that metric was biased. My second try, scanning the real silhouette against the wall, is also unreliable on frontal photos: lighting vignetting put the "boundary" 150-220 px away on two of three; the outlier filter discarded those, so the frontal outline is weakly constrained | Used the wall silhouette only in profile and three-quarter views; kept both frontal checks and reported them | By eye on the panels the jaw at mouth level is now about 5-10% narrower than yours; **not reliably measurable** |
| Jawline and chin | Visual | Round chin where yours is squarer | None beyond the above | **Not fixed** |
| Ear geometry | Visual | Nothing measures ears (MediaPipe has no ear landmarks) and the base-mesh ear is small and flat | Froze the ear modifiers, kept side hair off the ears so they show | Ears are now visible but **small and wrong in shape** |
| Hairline and forehead | Measured on the frontal photo: hairline 59 mm above the eye line (pixel row 585, brow row 748, pupil distance 289 px) | Landmark 10 (top of forehead) lands inside the hair, so it gave a hairline that was too low | Measure the first dark hair run above the brows on the photo instead | Forehead is now clear to the measured hairline; temple hairline is only approximate |

Generalisation check: the glasses photo (`170035`) was never used in the fit; solving its camera by robust PnP against the fitted head gives a
median landmark error of 4.0 px (0.74% of face size, 258 of 387 landmarks inliers), as good as the fitted views.

Full-fit numbers: mean landmark error 1.31% of face size (about 7 px on the 1536 x 2048 photos), 16 photos used, 2 of 172 modifiers at their
limit (right-eye corner and vertical position, which suggests a real asymmetry or a landmark bias there), mean proportion error 5.0% (v03: 6.3%).

## 3. Step 3: reconstruction methods compared

| | MPFB2 fitted head (this work) | KeenTools FaceBuilder | Manual sculpt + photo projection |
| --- | --- | --- | --- |
| Status | Built and rendered | **Not installed, not run.** Running it starts the 15-day trial | Not attempted |
| Blender 5.2.3 | Verified (runs here) | **Declared, not proven.** The 2026.3.1 pack's own code whitelists Blender 5.0, 5.1 and 5.2 and Python 3.13 (Blender 5.2.3 ships 3.13.13); its manifest has no upper version. One open upstream issue (a hang on Linux, Blender 4.5.13 and 5.2.2); nothing found for Windows | n/a |
| Cost | Free (GPL tools, CC0 assets) | 15-day trial, then $19.99/month or $15.99/month billed yearly (prices as shown on the vendor's page, tax excluded) | Free, but artist time |
| Strength | Rig-ready MPFB2 topology and shape keys; fully scripted; reproducible | Purpose-built multi-photo head with 3D-accurate geometry and texture baking | Full control of ears, chin and jaw |
| Weakness | Parametric base: ears, skull and chin are generic; some features hit modifier limits | Different topology from MPFB2 (shape would be transferred); 20-30 min of manual pin fitting; wide-angle selfie distortion handling unverified | Cannot be automated honestly; easy to drift back to a mannequin |
| Use | Keep as the body-compatible base | Worth a trial **now**, since declared support exists and the photos are ready; compare its head with this one | Use for targeted fixes (ears, chin) after either of the above |

My recommendation is a hybrid: keep the MPFB2 base and the photo-projection bake (it works with any head geometry), try FaceBuilder for facial
geometry, and sculpt the ears and chin by hand where both fall short. I did not start the trial; that is your call.

## 4. Step 4: surface realism implemented, with an honest read of each

| Item | Implemented | How it actually looks |
| --- | --- | --- |
| Skin shader | Principled BSDF on the baked albedo: subsurface weight 0.55 (radius 1 : 0.38 : 0.24 x 3.7 mm), roughness varied 0.36-0.62 by noise, small coat | Convincing warmth at the nose and lips in the macro render; softens the face at normal distance |
| Pores and micro-normal | Warped Voronoi (1750 per metre) plus fine grain as a bump | Subtle and plausible in the macro; invisible at full-face distance. A first version (1100 per metre, regular) looked like beads and was replaced |
| Roughness variation | Noise-driven | Present; not driven by real oil/dry zones |
| Eyes | Eyeballs 12.4 mm radius, iris fibres, limbal ring, pupil, glass cornea dome (IOR 1.376) | Macro shows catchlights and depth. In the comparisons the eyes read **too open and too light** against your hooded eyes, and a dark crescent under the right eye is a texture/eyelid mismatch |
| Eyelids | The base-mesh lids only | No wet line, caruncle or lid thickness; the weakest part of the face |
| Eyebrows | About 760 strands cast from your brow landmarks, over the baked brows | Right position; heavier and blockier than yours |
| Lashes | 76 strands on the upper lids | Barely visible at normal distance |
| Curly hair | About 13,000 strands (guides with clumped children, helical curls), direct-colour black, hairline measured from the photo, strands kept off the ears | The best element: dense black curls that read as hair in the 45 degree and profile views. Tighter and frizzier than your looser waves; not hand-groomed |
| Glasses | Round black acetate frames, glass lenses, sized to the black pair in photo `170035` | Aligns with that photo; the frames are rounder and slightly smaller than your rounded-square pair |

Not done: pore-level detail from photographs (the face texture is about 800 px wide, so fine detail cannot honestly come from the photos),
de-lighting (the photographs' lighting is baked into the albedo), and wet-line, caruncle and eyelid thickness modelling.

## 5. Step 5: the comparison set (`renders/`)

Identical camera for photo and reconstruction (the camera estimated for that photo), neutral three-sun studio, Cycles with OpenImageDenoise,
Standard view transform, exposure calibrated to your cheek brightness (-0.3 stops). Each sheet is photo | reconstruction | 50% blend.

| File | Photo | Notes |
| --- | --- | --- |
| `compare_v04_1_front.jpg` | `153113` | Front |
| `compare_v04_2_45deg.jpg` | `153200` | Subject's left, 52 degrees (no right three-quarter photo exists) |
| `compare_v04_3_profile.jpg` | `152914` | 63 degrees, the closest to a profile you have |
| `compare_v04_4_closeup.jpg` | `153113` | Same camera, cropped to the face |
| `compare_v04_5_glasses.jpg` | `170035` | Glasses on; a photo **not** used in the fit |
| `head_v04_*.png` | | Full 1536 x 2048 renders including `head_v04_macro.png` (camera moved in to about 16 cm) |

## 6. What improved, and by how much

v03 was a bald clay head. v04 has registered features, real skin tone, beard and brow detail, eyes, and a believable head of hair. In the blends
the eyes, nose, mouth, brows and (in profile) nose-lip-chin outlines line up closely. Mouth and nose proportions moved toward your photos
(mouth about 11% to 5% too wide). The hair, which was the biggest give-away, now looks like hair.

## 7. Step 6: approval gate

| Criterion | My assessment |
| --- | --- |
| Facial proportions visually convincing | **Partly.** Eyes, nose, mouth and profile are close. The chin and jaw are too round, the mouth and nose slightly wide, the ears wrong, the eyes too open |
| Recognisably consistent with the originals | **I cannot call this yet.** It reads as a person with your brows, nose, beard and hair, and the profile outlines register, but the face is softer, rounder and younger-looking than yours. Whether people who know you would recognise it is your judgement |
| Skin, eyes and hair convincingly realistic | **Hair: close. Skin: plausible up close, airbrushed at distance. Eyes: not yet** |

So the gate is **not passed**, and I am not claiming photorealism. Body modelling stays blocked.

## 8. Known defects and limits

- Ears wrong; chin and jaw too round; lower face slightly narrow; eyes too open; dark crescent under the right eye.
- Texture: photographs are projected with about 3 mm misregistration, so detail is averaged (blur on the cheeks and near the ears); lighting from the photos is baked in.
- Only 38.8% of head texels were seen by a photo; the back and top of the head are filled colour (hidden by hair).
- The hair is procedural, not groomed, and the neckline is a stand-in.
- The baked face texture is a photographic likeness: if any model built from it is published (for example a GLB on the site), that likeness is public.
  `assets/character/` is git-ignored except `documentation/`.
- This machine's Blender GUI was not used: everything ran headless in a private profile on D:, and I still cannot confirm MPFB2 in your own Blender.

## 9. Reproduce (all in `scripts/character/`)

1. `hl_setup_profile.py`, then `hl_dump_model.py` (model and modifier data), `hl_render_synth.py`, `detect_landmarks.py`, `hl_correspond.py` (landmark to surface map).
2. `detect_landmarks.py` on the un-mirrored photos, then `fit_head.py v04` (env: `INIT_TAG`, `FREEZE`, `FRONT_W`, `RIDGE`, `SIL_W`).
3. `hl_bake_texture.py`, `finish_texture.py`, `hl_build_v04.py` (scene, saves the .blend, renders), `compare_v04.py`.
4. Diagnostics: `proportions.py`, `jaw_check.py`, `probe_param.py`, `pose_extra.py`.

## 10. Next steps (none need a purchase)

1. Decide on the FaceBuilder trial (section 3).
2. Measure the ears from the bare-ear photos (`153200`, `153208` left; `152830`, `153124` right) and fit them.
3. Fit the eye opening and upper lids to the photos, and add real lid thickness, a wet line and a caruncle.
4. Flatten the wall's lighting gradient so the frontal silhouette scan works, then constrain jaw and chin properly.
5. Refine per-photo alignment before blending the texture (to remove the smear), and de-light the albedo.
6. Groom the hair against the photos.
