# FaceBuilder pin placement plan

Updated 2026-11-04. Pin advice here is general practice for pin-based head fitting (**unverified** against KeenTools' own guide, which I could not read). The photo roles,
yaw angles, occlusions and which photos have landmark hints come from my analysis of your photographs. Guide overlays: `assets/character/facebuilder/photos/guides/`
(numbered rings from MediaPipe, accurate to roughly 3-8 px: starting hints, always check against the image).

## The seven photos (all in true orientation: your left is on the image right)

| File | Tier | Yaw (deg) | Shows | Caveats |
| --- | --- | --- | --- | --- |
| `T1_01_front_153113` | 1 | 0 | Front, neutral, no glasses | Bluish wall light; the best frontal view |
| `T1_02_left34_153200` | 1 | 53 | Your left side, bare left ear | Hair over the temple; clear ear |
| `T1_03_left_profile_152914` | 1 | 63 | Left profile, sharpest | **Earbud in the left ear**: do not pin the ear here; leave out of the texture |
| `T1_04_right_side_152830` | 1 | about 60 | Your right side, bare ear, looking up | Chin raised; the jaw line is stretched |
| `T1_05_right_profile_153119` | 1 | about 80 | Right profile, bare ear, large | **No landmark hints** (the detector missed it): pin by hand |
| `T2_06_left34_b_153208` | 2 | 51 | Left side, bare ear | Faint smile (blendshape 0.12) |
| `T2_07_front_b_check_exif_153107` | 2 | 4 | Second front, neutral | Its EXIF block is missing `ExifVersion`/`FlashPixVersion`, so it was written by a different path than the others (optics tags identical): use it to confirm, not to define |

Left out on purpose: `153140` (a third, redundant left three-quarter; earbud not checked), `152839` (the detector hit the ear; redundant with `153119`), `153124` (face only about 40 px between the pupils).
There is **no right three-quarter at 45-55 degrees** and no back view.

## Order of work

1. **Front (`T1_01`)**: let Auto Align place the pins, then fix gross errors only: eye corners, mouth corners, nose tip.
2. **Left profile (`T1_03`)** and **right profile (`T1_05`)**: these set depth (nose projection, lip protrusion, chin). Spend the most care here.
3. **Left three-quarter (`T1_02`)** and **right side (`T1_04`)**: cheekbone, jaw angle, ear position.
4. Return to the front and check the width of the lower face against the real outline.
5. Only then add the `T2_` photos, each to confirm, not to redo.
6. After about four views, look at the estimated focal length (shared across views): it should sit near 25 to 31 mm; if not, find the pin that disagrees.

## What to pin in each kind of view (priority order)

| View | Pin these first | Then | Never |
| --- | --- | --- | --- |
| Front | Inner and outer eye corners (rings "eye in/out"), nose tip, alar wings, mouth corners, lip centres, chin | Brow ends, jaw line under the beard, nostril base | Hairline (covered by curls) |
| Three-quarter | Nose tip and bridge edge, near-side eye corners, mouth corner, cheekbone, jaw angle, ear front edge (the bare ears) | Far-side eye corner, chin | Ear on a photo with the earbud |
| Profile | Nose tip, bridge, subnasale, lip fronts, chin front, jaw angle, ear (only if bare), brow ridge | Neck line, forehead | Hair and the earbud |

## What to check before moving on (each view)

- The model's outline follows the photo at the nose, lips, chin and jaw (the places where v05 is weak: chin and jaw).
- Eye corners and mouth corners of the mesh sit on the image corners, not on the beard or the lid shadow.
- The ears' position along the head matches (height of the lobe against the mouth corner, top of the ear against the brow).
- Pins that fight each other (a pin you drag springs back) mean another view disagrees: go and look at that view.

## Facts about your face worth knowing while you pin

- Stubble beard along the jaw and chin: the skin boundary is slightly inside the dark stubble edge; pin to the skin line.
- Curly black hair covers the forehead edge, the temples and the tops of the ears, so those boundaries are guesses on any view.
- Your eyes are hooded with a heavy lash line and dark circles: the lid edge, not the shadow below it, is the pin target.
- The photographs are wide-angle selfies taken close, which exaggerates the nose and forehead: FaceBuilder models perspective, so do not "correct" a big nose by pinning it smaller.

## Defects I want FaceBuilder to settle (so look at these on purpose)

v05 (MPFB2 fit) is weakest at: the chin (round and short against yours), the jaw angle and lower-face width, the shape of the ears, and eyelid thickness. If the FaceBuilder head
gets those right, it should win even if its skin is softer.
