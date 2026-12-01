# FaceBuilder comparison experiment: readiness and the one decision needed

Written 2026-11-04. **Status: ready to run; not started.** FaceBuilder is not installed in any Blender, nothing of KeenTools has been
executed, and the 15-day trial has not started. One thing is missing: your explicit acceptance of the KeenTools licence agreement
(section 3), which I will not give on your behalf.

## 1. Compatibility with Blender 5.2.3 (evidence, no installation)

| Check | Result |
| --- | --- |
| Add-on pack 2026.3.1 (482,828 bytes, SHA-256 `2dd4d9fd...e451`) | Downloaded for reading only; CRC ok; no native binaries inside |
| Pack declares Blender support | `supported_blender_versions` lists 5.0, 5.1 and 5.2; manifest has `blender_version_min = "2.80.0"` and no maximum |
| Core library 2026.3.1 for Windows (116,162,830 bytes, SHA-256 `ca7bb07a...783b`) | Downloaded, **not extracted or executed**; size matches the CDN header; zip CRC ok |
| Python build for Blender 5.2.3 (Python 3.13.13) | The core ships `pykeentools.cp313-win_amd64.pyd`, and the add-on's supported-Python list includes 3.13 |
| Pack and core versions match | Both 2026.3.1 (the add-on requires them to match) |
| Local face detection | The core bundles `onnxruntime.dll`; privacy policy says images are processed locally |
| Still unverified | An actual run on this machine. One open upstream issue (a native hang on Linux with Blender 4.5.13 and 5.2.2); nothing found for Windows |

## 2. How the single attempt would run

Automated alignment through the add-on's own code path (what its "pick face / Auto Align" button does): load each selected photograph as
a keyframe with the phone's real focal length (3.21 mm, 25 mm equivalent), then `detect_faces`, `detect_face_pose` and
`add_preset_pins_and_solve` per photo, solve, build the texture, export mesh and texture. **No hand-placed pins**, because I cannot drive
Blender's GUI. A human-refined pin fit normally beats pure auto-alignment, so a weak result would say something about the automated path
as much as about FaceBuilder. Photos: the un-mirrored copies of `153113, 153107, 153200, 153208, 153140, 152914, 153042, 152830, 153124`.

Comparison: render the FaceBuilder head from the same photo cameras, same lighting, same crops as v05, then judge resemblance on nose,
mouth, chin, jaw, ears and eyes from the side-by-side images, not from landmark error. Then pick one head and continue.

## 3. The licence agreement (read from the PDF, "Last updated: 20 August, 2026")

What it says that matters to you:

- **Binding on use:** by clicking "I agree" or "accessing, executing or otherwise using" the software.
- **Trial (2.2.3):** "active for the first 15 days of using a plugin". Commercial use is allowed for Trial, Free and the paid plans without royalties,
  and publishing the output to third parties is allowed (2.1.3). Freelancer plans are for private individuals only.
- **Restrictions (2.4):** no reverse engineering or modification, no derivative works, no sharing the software. Scripted or headless use is
  **not mentioned**. A non-binding vendor page says the Core Library "can only be used with Blender add-ons"; my run would go through the
  add-on's own loader inside Blender.
- **Your promises (13):** you warrant you own or have consent for any photo of an identifiable person (these are your own face), and that your use complies with likeness and data law.
- **Risk allocation:** software is "AS-IS" (7, 8), no refunds (9), you indemnify KeenTools for claims from your content (10), no class actions (11),
  and KeenTools can change prices, terms and the EULA at any time (12).
- **Privacy policy (same date):** images are processed locally and KeenTools "does not receive" file contents; it does collect account data, a one-way
  hardware ID hash to enforce the licence, usage data and licence keys.

## 4. What I need from you

One sentence, in chat: that you accept the KeenTools EULA (and want me to run the trial attempt). Then I will install the pack and core into
a **private profile on D:** (not your desktop Blender), tick the add-on's licence-accepted option, run the single attempt, and report. If you
would rather not have scripted use, the alternative is that you run Auto Align in the GUI yourself and I take the saved `.blend` from there.

Nothing about the existing v03, v04 or v05 files changes either way.
