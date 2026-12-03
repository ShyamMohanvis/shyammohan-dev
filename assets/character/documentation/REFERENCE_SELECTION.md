# Reference selection report

Written 2026-11-04 from the 35 photographs in `Photos-1-001.zip` (SHA-256
`cd70688fd796ae9f1ac135d8510e8fb11f7b8d3490f97ad72d6f42f8915e385c`). The photos themselves stay local
(`assets/character/references/` is git-ignored); this report holds no image data.

**Rule followed:** the original photographs are the identity source. The one AI-generated sheet
(`references/generated_references/ai_reference_sheet_01.webp`) is secondary guidance and is **not** used for any
facial or body measurement. Originals are stored read-only in `references/original_photos/` with SHA-256 hashes in
`references/original_photos_SHA256.txt`.

## 1. What the pack is (and is not)

- 35 JPEGs, 1536x2048, all from one phone: Samsung Galaxy S24 FE, **front (selfie) camera**
  (f = 3.21 mm, **25 mm 35mm-equivalent**, a wide angle) except one mirror shot on the main camera.
  Two sessions: 2025-12-30 (blazer, 11 photos) and 2026-01-05 (face, 24 photos, brown corduroy jacket over a black
  turtleneck, not the formal outfit).
- The ZIP is not the `shyam_3d_reference_pack.zip` described in the brief: it contains **no AI sheets and no
  facial, clothing or accessory reference sheets**. The one AI sheet came as a chat image.
- **Every photo is a mirror view.** The backpack label in `20251230_170035` reads reversed, and the phone saves
  selfies as previewed. So the subject's own **left** is on the image **left**. Consequences: the watch is on his
  **left** wrist, the orange thread on his **right**, the chest pocket on his left (correct for a blazer), and the
  earbud sits in his **left** ear. Working copies flipped to true orientation are in `references/selected_references/`
  (names end `__unmirrored`). The earlier avatar was built from a single photo with no EXIF
  (`reference_01_front.jpg`); if that was also a selfie, that avatar is mirrored. It is being replaced anyway.
- **Lens distortion:** a 25 mm-equivalent lens at selfie distance exaggerates the nose and forehead and narrows the ears.
  A face reconstruction must model perspective (FaceBuilder reads focal length from EXIF; **unverified** that it
  corrects this well at 25 mm).
- **Texture limit:** the best frontal face is about 590 px wide (inter-pupil about 290 px). A photographic face
  texture cannot honestly exceed roughly 1K; pore-level detail will have to be procedural, not photographed.

## 2. Categories (counts and pose, from MediaPipe landmarks plus my review of every photo)

| Category | Count | Files |
| --- | --- | --- |
| Front face, no glasses, neutral | 3 | 153107, 153113 (neutral); 153221 (slight smile) |
| Front face, glasses | 3 | 152759, 152804 (clear frames); 170035 (black round frames, outdoors) |
| Subject's **left** side, three-quarter (47-58 deg) | 6 | 153132, 153140, 153150, 153154, 153200, 153208 |
| Subject's **left** profile (63-73 deg) | 6 | 152905, 152914, 152922, 153010, 153031, 153042 |
| Left, extreme / cropped | 2 | 152856, 152958 (face not detected by MediaPipe) |
| Subject's **right** side (60-80 deg) | 5 | 152830, 152839, 153019, 153119, 153124 |
| Full body to mid-thigh, front, blazer | 9 | 170907, 170912, 170922, 170932, 170938, 171000, 171006, 171014, 171020 |
| Mirror selfie in blazer (dim, reflection) | 1 | 133102 |
| Rear / back of body | **0** | none |
| Body side view | **0** | none |
| Feet, shoes, trouser hems | **0** | every body shot is cut at the thigh |
| True right three-quarter (about 45-55 deg) | **0** | right side starts at about 60 deg |

Ear checks: the earbud is in the left ear in the left-side shots (152856, 152905, 152914, 152922, 152958, 153010,
153031, 153042, 153132). Left-ear shots without it: 153200, 153208. The right ear is bare in every right-side shot.
153140, 153150 and 153154 were not checked closely.

## 3. Per-subject findings (originals only)

| Item | What the photos show |
| --- | --- |
| Hair | Black, curly, longer and voluminous on top with a loose curl fringe; shorter, tapered sides; ears mostly visible. Best views: 152914, 153010, 153119, 152839, 153200, 153107. |
| Face | Stubble beard and moustache, strong straight brows, medium-brown warm skin. The glasses cover the eye region in the formal photos, so brows and eyes come from the no-glasses set. |
| Glasses | **Two pairs.** Black *round* thick frames in the formal (2025-12-30) photos; *clear* thick square-round frames in the 2026-01-05 photos. |
| Blazer | Two-button, notch lapel, flap hip pockets, welt chest pocket on his left, a small dark lapel pin on the right lapel. Colour: slate grey with a blue-green cast, about `#4e5a62` in mid-light (lit `#57666d`-`#6e7a86`, shadow `#353f41`); **not** neutral charcoal. Sampled under auto white balance, so approximate. |
| Shirt | Light blue / periwinkle, white buttons, about `#a9b6ce` outdoors and `#cbd0ed` indoors. |
| Trousers | Near-black with a blue cast, a slight sheen (`#18191e`-`#111217`). |
| Watch | Silver steel bracelet, light dial, **left** wrist (170938, 171014, 171020 show it). Orange/red thread on the **right** wrist (170938). |
| Shoes | **Not in any original.** The AI sheet shows black derbies; that is unverified. |

## 4. Conflicts between the brief and the originals

| Brief says | Originals show | Decision |
| --- | --- | --- |
| Black **rectangular** eyeglasses | Black **round** frames (formal photos) and clear square frames (casual) | Follow the photos: black round for the formal outfit. Easy to change. |
| "Dark charcoal grey" blazer | Slate grey with blue-green cast, lighter than charcoal | Follow the photos. |
| Black formal leather shoes, soles, laces | No shoe photo exists | Build to the brief as plausible shoes and label them **unverified**; a shoe photo would fix it. |
| "Natural expression" | Casual shots smile; formal shots are neutral | Neutral base, smile as an expression target. |

## 5. AI sheet (secondary): what I compared

It agrees with the originals on black round glasses, curly hair, light-blue shirt, silver watch. It disagrees on
blazer colour (neutral charcoal), and its face is visibly smoother and more symmetric than any original, so it is
**not** used for identity. It may guide only what the originals lack (back of the head, blazer back and vents,
shoe shape), each flagged **unverified**. I did not measure it against the photos.

## 6. Selected references (true orientation, in `references/selected_references/`)

| Role | Files (original names) | Use |
| --- | --- | --- |
| Front neutral, no glasses | 153113, 153107 | Face shape, eyes, brows, skin texture |
| Front, glasses | 152759 (clear), 170035 (black round) | Glasses fit; outdoor light for colour check |
| Left three-quarter | 153200, 153208 (bare ear), 153140 | Cheek, nose, jaw, left ear |
| Left profile | 152914 (sharpest), 153042 | Profile line, hair silhouette |
| Right side | 152839, 153119, 152830, 153019 | Right ear, right profile, hair |
| Body front | 171006, 170922, 170932, 170938, 171020 | Proportions, blazer, hands, watch and thread |

## 7. Still missing (the user would need to photograph these)

Body side and back views, shoes (top, side, sole) and trouser hem, the blazer back and vents, back and top of the
head, a true right three-quarter (45-55 deg), and a close view of the ears without the earbud. If someone else can
shoot with the rear 3x lens from about 2 m, perspective distortion drops a lot (unverified for this phone).
