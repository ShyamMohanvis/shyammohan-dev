# FaceBuilder: start here

Updated 2026-11-04 after the final camera audit ([`FACEBUILDER_CAMERA_AUDIT.md`](FACEBUILDER_CAMERA_AUDIT.md): **PASS**). **Nothing from KeenTools has been
installed or executed, and the trial has not started.** The trial starts by itself: the add-on runs a licence-and-trial check through the core library once the
core is installed, so install only when you are ready to carry straight on to the reconstruction.

`python scripts/character/facebuilder_preflight.py` re-checks everything (it currently prints READY).

## What is prepared

| Item | Where | State |
| --- | --- | --- |
| Add-on pack 2026.3.1 and Core 2026.3.1 (Windows) | `assets/character/facebuilder/install/` | Versions match (the core's own `build_info.txt` says 2026.3.1); hash-checked; local copies, so no 116 MB download during the trial |
| **7** photographs in true orientation | `assets/character/facebuilder/photos/` (`T1_` use first, `T2_` extras) | Same phone and lens; focal-length tags left exactly as the camera wrote them |
| Pin-guide overlays | `.../photos/guides/` | Numbered hints for the features to pin |
| Pin plan | [`FACEBUILDER_PIN_PLAN.md`](FACEBUILDER_PIN_PLAN.md) | Per-photo checklist |
| Output folder | `assets/character/facebuilder/output/` | Empty, writable |
| Post-trial toolkit | `scripts/character/fb_*.py`, `hl_build_fb.py`, `compare_fb.py` | Dry-run passed on a stand-in project |
| v05 baseline for comparison | `assets/character/renders/facebuilder_prep/v05_bare/` | 8 views, same cameras |
| All MPFB2 versions | `assets/character/blender_source/PRESERVED/` | Read-only, hashed ([`MPFB2_VERSIONS.md`](MPFB2_VERSIONS.md)) |

## The camera, and the one setting that matters most

All seven photographs come from one Galaxy S24 FE front camera: identical make, model, firmware, 3.21 mm focal length, 25 mm 35mm-equivalent, f/2.4, frame size and
orientation. But **every photo also carries `DigitalZoomRatio = 1.2`**: the pictures may be a 1.2x crop, which would make the real focal length about 1.2x longer than the 25 mm
suggests (FaceBuilder's focal field would then read about 31 mm instead of 25 mm). The image content cannot settle this (I tested: the fit quality is flat from 1275 to 1850 px),
and FaceBuilder does not read the zoom tag (it starts from 25 mm). So:

- The staged photos keep the original focal tags: I do **not** change EXIF to make them agree.
- Use FaceBuilder's **focal length estimation with one shared focal length for all views** (not a different focal per view), and not a fixed value.
- Plausibility band for the estimate: roughly **25 to 31 mm** in FaceBuilder's focal field. If it lands far outside, a pin is wrong: fix the pins, not the number.

## Do this, in order

**Before the clock starts (5 minutes)**
1. Save or discard the recovered `shyam_avatar` file that is open in your Blender; close Blender.
2. Read the licence agreement (<https://link.keentools.io/eula>; the core also bundles the identical text; summary in [`FACEBUILDER_EXPERIMENT.md`](FACEBUILDER_EXPERIMENT.md)).

**Install (about 10 minutes; this is where the trial starts)**

3. Open Blender 5.2.3. Edit, Preferences, Get Extensions, the drop-down arrow at the top right, Install from Disk, choose
   `D:\shyammohan-dev\assets\character\facebuilder\install\keentools_2026.3.1_for_blender.zip`.
4. Expand the **KeenTools** entry. **Tick the licence agreement yourself** (this is your acceptance), leave the licence key empty (trial),
   and for the core use **Install from disk** with `...\install\keentools-core-2026.3.1-windows.zip` (the offline route, not Download). Restart Blender if it asks.
5. In the 3D viewport press N: a **FaceBuilder** tab appears and shows the trial status.

**Reconstruct (the part that matters; about 1 to 2 hours, my estimate)**

6. Add a new head, then use the button whose tooltip is "Load reference images and align mesh to face" and select the five `T1_` photos first (then the two `T2_` ones).
   The add-on's message should show `35mm equiv.: 25.00mm`; set the focal length estimation as described above (one shared focal for all views).
7. For each view, use "Auto align mesh in current view" first, then refine pins by hand following the pin plan. Order: front, left profile, right profile, left three-quarter, right side, then `T2_`.
8. Turn "Use expressions" off if the option is offered (all seven photos are neutral).
9. Texture: open "Texture settings", choose the largest size offered (4096 if available), use these source views and **leave out `T1_03`** (earbud in the visible ear), then "Create Texture"
   and "Export texture to a file".
10. Optional, only if time remains: "Create ARKit blendshapes".

**Save and export before you stop (10 minutes)**

11. Save the project as `D:\shyammohan-dev\assets\character\facebuilder\output\facebuilder_shyam.blend`.
12. File, Export, Wavefront (.obj) (head only, with the texture) as `facebuilder_shyam_head.obj`; save the texture as `facebuilder_shyam_texture.png`; if you made blendshapes, use
    "Export geometry with all blendshapes" as `facebuilder_shyam_arkit.fbx`.
13. Tell me it is saved. I run `fb_export_check.py` (files exist, texture at least 2048 px, mesh complete, then lock them) and the toolkit: inspect the project, render FaceBuilder's
    head from the same photo cameras, and compare it with v05 on identical crops. Opening and exporting still work after the trial; only editing the model with FaceBuilder stops.

## Do not

- Do not click Update in the add-on mid-trial (pack and core versions must match).
- Do not pin by numbers; pin by eye against the photograph.
- Do not close Blender with unsaved work; save often under new names (`facebuilder_shyam_v1.blend`, `_v2`), then the final as the name above.
- The photographs' EXIF includes the GPS position where they were taken: keep the staged folder private.
