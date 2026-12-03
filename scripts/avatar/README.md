# Avatar build scripts

These Blender scripts build `public/models/shyam_avatar.glb`. The full story, including what is and is
not accurate about the likeness, is in [`docs/AVATAR.md`](../../docs/AVATAR.md).

## What you need

- Blender 5.1 or newer (built with 5.2.3).
- The stock character, `assets-src/chars/adventurer.glb` (Quaternius, CC0), already imported into the
  scene as `CharacterArmature` (this supplies the skeleton, the animation clips and the skin weights).
- A front-facing reference photo. It is **not** in the repository; set `AVATAR_PHOTO` to its path.
  The default is `assets-src/avatar_reference.jpg`. The landmark numbers in `avatar_params.py` were measured
  on a 1500x2000 photo, so a different photo needs those numbers re-measured.

## Order

1. `python make_head_texture.py` (any Python with Pillow and numpy): writes `_work/head_albedo.png`.
2. In Blender, with the stock character imported and its root node centred (feet at z = 0), run in order
   (each file is `exec`-ed in the same session):
   `build_head.py`, `build_torso.py`, `build_legs.py`, `build_hands.py`, `build_hair_glasses.py`,
   `rig_all.py` (transfers skin weights from the stock meshes), `finalize_export.py` (merges by material,
   exports `assets-src/chars/shyam_avatar_raw.glb`).
3. `node scripts/optimize-model.mjs assets-src/chars/shyam_avatar_raw.glb public/models/shyam_avatar.glb`.

Notes that cost time once: the rig must be in POSE mode when exporting (REST flattens every clip to a
T-pose), Blender 5 needs an action slot assigned when switching actions, and the character is rotated 180
degrees about its centre line before export so its front matches the stock model's (`Character.jsx`'s
heading logic assumes it).
