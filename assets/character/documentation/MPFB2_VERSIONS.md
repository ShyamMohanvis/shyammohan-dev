# MPFB2 versions: preserved

Written 2026-11-04. Every file below is read-only and listed with its SHA-256 in `blender_source/PRESERVED_SHA256.txt`
(renders: `renders/PRESERVED_RENDERS_SHA256.txt`). Nothing in these folders will be overwritten by later work: new work uses new names.

| Version | What it is | Source file (in `blender_source/PRESERVED/`) | Status |
| --- | --- | --- | --- |
| v03 | MPFB2 head fitted to landmarks; bald clay render | `head_fit_v03.blend`, `fit_v03.npz` | Preserved, superseded |
| v04 pass 1 | First eyes, brows, hair, glasses on a photo-baked head | `head_fit_v04_pass1.blend` | Preserved |
| v04 pass 2 | Darker hair, re-lit, ear-clear | `head_fit_v04_pass2.blend` | Preserved |
| v04 | Final v04 (face-width and silhouette refit, 4096 albedo) | `head_fit_v04.blend`, `head_albedo_v04.png`, `fit_v04.npz` | Preserved, superseded |
| v05 | Working candidate: hand-set eyes and ears, best-view texture, looser hair, resized glasses | `head_fit_v05.blend`, `head_albedo_v05.png`, `fit_v05.npz` | **Current candidate, not approved** |
| scripts | The pipeline that made all of the above | `scripts_character_2026-11-04.zip` | Snapshot of `scripts/character/` |

Renders: `renders/PRESERVED/` (v03 set, v04 and v05 comparison sheets and full-size renders). Intermediate fits and bakes: `blender_source/_work/` (git-ignored, not locked).

Reopening a blend needs nothing special; MPFB2 is only needed to edit the macro shapes again. To rebuild from the photos, use `scripts/character/` in the order in
`HEAD_V04_REPORT.md` section 9 and `run_v05.sh`.

If you later promote a FaceBuilder-based head, it gets its own names (`head_fb_...`); none of the files above changes.
