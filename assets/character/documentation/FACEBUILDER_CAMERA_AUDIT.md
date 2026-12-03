# FaceBuilder camera consistency audit

Run 2026-11-04 by `scripts/character/camera_audit.py` (read-only). Originals and staged files were never modified by the audit; no KeenTools code was executed.
**Overall: PASS, with one required FaceBuilder setting (shared focal-length estimation) because of an unresolved digital-zoom question.**

## 1. The ten photographs that were staged (audited state)

Every original is `assets/character/references/original_photos/<name>.jpg`, stored 2048x1536 with EXIF Orientation "Rotated 90 CW" (displays as 1536x2048). All ten: Samsung **Galaxy S24 FE**,
firmware `S721BXXS8CYL1`, **focal length 3.21 mm**, **35mm-equivalent 25 mm**, f/2.4, **DigitalZoomRatio 1.2**, scene "Standard", frame 2048x1536.
Working resolution of every staged copy: **1536x2048, upright**.

| Original file | Staged as | Original resolution | Working resolution | Mirrored | Cropped / resized | EXIF changed in the audited copy | Decision |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `20260105_153113.jpg` | `T1_01_front` | 2048x1536 (rot. 90 CW) | 1536x2048 | Yes (flipped horizontally to true orientation) | No | Orientation 6->1; ExifImageWidth/Length 2048x1536->1536x2048; thumbnail not carried; **35mm focal 25->26 (my earlier edit)** | **Selected, primary** |
| `20260105_153200.jpg` | `T1_02_left34` | same | same | Yes | No | same | **Selected, primary** |
| `20260105_152914.jpg` | `T1_03_left_profile` | same | same | Yes | No | same | **Selected, primary** (earbud: no ear pins, not in texture) |
| `20260105_152830.jpg` | `T1_04_right_side` | same | same | Yes | No | same | **Selected, primary** |
| `20260105_153119.jpg` | `T1_05_right_profile` | same | same | Yes | No | same | **Selected, primary** (no landmark hints) |
| `20260105_153208.jpg` | `T2_06_left34_b` | same | same | Yes | No | same | **Selected, extra** |
| `20260105_153107.jpg` | `T2_07_front_b_check_exif` | same | same | Yes | No | same | **Selected, extra, flagged** (EXIF block lacks `ExifVersion`/`FlashPixVersion`) |
| `20260105_153140.jpg` | (dropped) | same | same | Yes | No | same | Excluded: redundant left three-quarter, earbud unchecked |
| `20260105_152839.jpg` | (dropped) | same | same | Yes | No | same | Excluded: detector hit the ear; redundant with `153119` |
| `20260105_153124.jpg` | (dropped) | same | same | Yes | No | same | Excluded: face only about 40 px between pupils |

**Correction made after this audit:** the audited copies carried `FocalLengthIn35mmFilm = 26`, a value I had chosen so that FaceBuilder's formula would match my own focal estimate.
That edit rested on an assumption (no digital zoom) that the audit shows is unproven, so it is **reverted**: the seven final copies keep the camera's own `FocalLength`, `FocalLengthIn35mmFilm`
and `DigitalZoomRatio` unchanged. In the final copies the only EXIF differences from the originals are `Orientation` (6 to 1, because the pixels are now upright), `ExifImageWidth/Length`
(to match the upright pixels) and the embedded EXIF thumbnail (not carried by the image library). GPS tags are preserved as written by the phone. The old set is in `facebuilder/superseded/`.

## 2. Checks

| # | Check | Result | Evidence |
| --- | --- | --- | --- |
| 1 | Same camera and lens | **PASS** | Make, model, firmware, focal length, 35mm-equivalent, f-number, digital zoom, scene type, white balance, metering and frame size identical in all ten (and in the final seven). The EXIF has no lens-name tag, so "same lens" rests on the phone having one front camera (inference) plus identical optical tags |
| 2 | Compatible actual focal lengths | **PASS (relative); absolute value unresolved** | Identical optics and zoom tag means one shared focal length is the right model. The absolute value is not known: see section 3 |
| 3 | Nothing cropped or resized by me | **PASS** | Each staged image has exactly the oriented original's shape (1536x2048) and differs from the mirrored original by 0.09 to 0.22 grey levels out of 255 (JPEG re-encode at quality 97); against the un-mirrored original the difference is 28 to 58 |
| 4 | Mirroring identified | **PASS (direct for one session, indirect for the other)** | Direct: the backpack label in the 2025-12-30 selfie reads reversed. Indirect: a permanent mark on the cheek sits on the image-left cheek in both that photo (un-mirrored) and the 2026-01-05 front photo (flipped), so both sessions had the same handedness. All originals are mirror views, so all staged copies are flipped back |
| 5 | EXIF changes documented and minimal | **PASS** | Section 1; final copies verified by the preflight |
| 6 | Originals preserved | **PASS** | 35 originals match their SHA-256 and are read-only |
| 7 | Add-on and Core versions match | **PASS** | Add-on manifest 2026.3.1, add-on `addon_version` 2026.3.1, add-on minimum core 2026.3.1, core `build_info.txt`: "Project version - 2026.3.1, Built 2026-08-27 16:02:21 UTC", core file `keentools-core-2026.3.1-windows.zip` |
| 8 | Bundled EULA is the one reviewed | **PASS** | The EULA inside the core is word-for-word identical to the PDF I read ("Last updated: 20 August, 2026") |
| 9 | Trial not activated, FaceBuilder not launched | **PASS** | No KeenTools code executed; none installed in the private profile |
| 10 | Photo selection | **PASS** | 5 primary plus 2 extras (within 4 to 8), covering front, left three-quarter, both profiles and the right side |

## 3. The digital-zoom finding (why check 2 is "relative only")

Every photo says `DigitalZoomRatio = 6/5`. If that is a real 1.2x crop, the effective focal length is about 1.2x the 25 mm: roughly 1775 px instead of 1479 px (30 mm instead of 25 mm equivalent).
FaceBuilder converts its focal field to pixels as `focal x long side / 36` and **does not read the zoom tag**, so it would start at 1422 px (25 mm).

I tried to settle it from the images: with a generic head, the median landmark reprojection error across the eight testable photos is 1.58% to 1.65% of face size for every focal length from 1275 to 1850 px, a
difference far below the noise, and the per-photo best-fit values scatter from 1225 to 1825 px (12% relative spread). **So the data cannot tell 1479 from 1775.** Therefore:

- The correct procedure is to let FaceBuilder estimate one shared focal length from your pins (and sanity-check that it falls in roughly 25 to 31 mm).
- My earlier MPFB2 heads (v03 to v05) assumed 1479 px. The data does not contradict that, and it does not confirm it either; nothing needs redoing now, but FaceBuilder's estimate will show whether the perspective in those heads was too strong.

## 4. What changed because of the audit

- The 26 mm-equivalent EXIF edit is reverted; focal tags in the staged photos are the camera's own.
- The staged set is 7 photos (was 10); `START_HERE` and the pin plan are updated; the preflight now enforces identical camera tags, unmodified focal tags and version agreement.
- First-pass audit output: `blender_source/_work/camera_audit_first_pass_10photos_exif26.json`; final: `camera_audit.json`.
