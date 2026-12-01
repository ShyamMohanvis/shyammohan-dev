# Head v05: the best candidate so far (not approved)

Written 2026-11-04. **Verdict: v05 is the strongest head I have built, saved as the working candidate, but it does not pass the face
inspection gate, so body, outfit, rig, animation and GLB export have not started.** The FaceBuilder attempt is ready but waiting on your licence
decision (see `FACEBUILDER_EXPERIMENT.md`). Nothing here is a scan, and no AI-generated image was used for any measurement.

## 1. Preservation

`head_fit_v03.blend` and `head_fit_v04.blend` (and the v04 passes, textures and renders) are copied to `blender_source/PRESERVED/` and
`renders/PRESERVED/`, SHA-256 manifests are in `PRESERVED_SHA256.txt` and `PRESERVED_RENDERS_SHA256.txt`, and every file is read-only.
No existing Blender file was overwritten: v05 has its own names (`head_fit_v05.blend`, `head_albedo_v05.png`, `head_v05_*.png`, `fit_v05.npz`).
The 35 original photographs still match their hashes.

## 2. What changed from v04 (no new optimisation: every value below was chosen by eye against your photos)

| Area | Change | How I judged it |
| --- | --- | --- |
| Eyes (geometry) | Upper-lid height `-0.6`, eye-bag and eye-fold modifiers on the right eye and eye bags on the left set to 0, eyeballs moved 3 mm forward into the socket | Four then two variants rendered next to your photo. The aperture is closer to your hooded eyes and the crescent-shaped fold under the right eye is mostly gone |
| Eyes (look) | Iris darker (near black-brown), sclera greyer, lashes tripled (95 per eye, thicker) | Your photo crop: nearly black irises, greyer whites, heavier lash line |
| Ears | Flap `+0.9`, size `+0.5`, vertical size `+0.15`, wing `+0.3`, rounder `+0.6`, less pointed `-0.5` (both sides) | Three variants against your bare left ear (`153200`): the base ear was thin and half-hidden; this size matches, and the top is rounder like yours |
| Skin texture | Re-baked on the final geometry; high frequencies now come mostly from the best-aligned photo per texel, low frequencies from the blend | Less averaging blur on stubble and skin; still soft overall |
| Hair | Large slow wave added to the tight curl, front curls lift forward instead of falling over the forehead, hair kept off the ears | Looser, more like your waves, and the ears now show |
| Glasses | Rounded-square lenses, about 53 mm wide, 3 mm rims, resized twice against the glasses photo `170035` (not used in the fit) | Width and squarish shape now match; the rims are still rounder and thicker than yours |

## 3. Resemblance on the features you listed (judged from the renders, same camera and crop as the photo)

| Feature | v05 against your photos |
| --- | --- |
| Nose | Position, length and profile register well in all views; slightly wide and the tip a little pointed |
| Mouth | Close; about 5% wide in the frontal view; lips plausible |
| Chin | **Weak.** Rounder and shorter than yours |
| Jaw | **Weak and view-dependent.** The lower face looks fuller than yours in the glasses view and slightly narrow in the frontal view; the jaw angle is not yours |
| Ears | **Improved.** Present, ear-shaped, plausible size, round at the top; the shape is simplified and the texture on them is smeared |
| Eyes | **Improved, not there.** Aperture and darkness are closer; lids lack thickness, a wet line and the heavy lash line, so they still read as glassy |
| Skin | Plausible at close range (pores, subsurface at the nose and lips, a real cornea highlight in the macro); airbrushed at normal distance |
| Hair | Dense black curls that look like hair; looser than before but still tighter and less glossy than yours |

## 4. Approval gate

| Criterion | Assessment |
| --- | --- |
| Facial proportions visually convincing | **Partly**: nose, mouth, eyes and ears now convincing; chin and jaw are not |
| Recognisably consistent with the originals | **Cannot call it yet.** It reads as a person with your brows, nose, beard, ears and hair; the lower face is not yours. Your judgement counts here |
| Skin, eyes and hair convincingly realistic | **Hair close, eyes closer, skin not yet** |

The gate is **not passed**, and I am not claiming photorealism.

## 5. Files

`blender_source/head_fit_v05.blend` (texture packed), `textures/head_albedo_v05.png` (4096, face about 800 px), `renders/head_v05_*.png`
(front, left34, profile, glasses_front, macro), `renders/compare_v05_*.jpg` (photo | reconstruction | 50% blend for front, 45 degrees, profile,
close-up and glasses), scripts `make_v05.py` (derives `hl_build_v05.py`), `apply_mods_to_fit.py`, `finish_texture_v05.py`, `run_v05.sh`.

## 6. What would move it to approval

1. The FaceBuilder comparison (chin, jaw and ear geometry are exactly where a photogrammetric head should beat a parametric one).
2. Eyelid thickness, a wet line and caruncle, and a heavier lash line.
3. A sculpted chin and jaw if neither head gets them right.
4. De-lighting the albedo and aligning the photos before blending.
