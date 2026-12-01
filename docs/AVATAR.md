# Shyam's avatar

`public/models/shyam_avatar.glb` is the portfolio owner's character. It replaces the stock Quaternius
"Adventurer" for the lead character; the supporting cast still uses the stock model.

## How it was made

1. **Skeleton, clips and skin weights come from the stock character.** The 62-bone Quaternius rig and its
   animation clips (`Idle`, `Idle_Neutral`, `Walk`, `Run`, `Run_Back`, `Wave`, `Interact`) are reused unchanged, so
   every existing behaviour in `Character.jsx` (walking by scroll speed, pointing, celebrating, head tracking)
   works with no new animation. Skin weights were transferred from the stock meshes to the new geometry
   (nearest surface), then limited to four bones per vertex.
2. **The geometry is new**, built in Blender with scripts (`scripts/avatar/`): a lofted skull with a nose,
   brow, cheekbones, lips and chin pushed out where the photo shows them; ears; a neck; a blazer with a V front,
   lapels, collar and buttons; a shirt with collar, placket and cuffs; trousers; formal black shoes with soles;
   five-fingered hands that follow the rig's finger bones; a watch on the right wrist and a red thread on the left
   (as in the photo); round-ish black glasses frames sized from the photo; and curly black hair.
3. **The face is projected from the photo.** The front of the head is UV-mapped straight onto a crop of the
   reference photo, with the edges of the crop blended into a skin tone sampled from the same photo, so there is
   no visible seam. The rest of the head, the neck and the ears use that flat tone. This is what carries the
   likeness: eyes, eyebrows, nose shading, lips, moustache and beard.
4. **Colours are sampled from the photo** (blazer, shirt, trousers, skin, hair); the blazer was lifted slightly
   (`#464d55` against the photo's `#3b4148`) so it does not disappear into the dark sets.
5. The character is rotated 180 degrees about its centre line before export so its front matches the stock
   model's (the heading logic in `Character.jsx` assumes it), then `scripts/optimize-model.mjs` prunes the clips,
   resamples the animation and meshopt-compresses it.

## What you get

26,682 triangles, 14 meshes and materials, 62 bones, a 1024x1024 face texture (35 KB JPEG), about 1.0 MB in
total. The stock character is 597 KB and about 10,000 triangles.

## Where it falls short of "premium" (be honest about these)

- **It is a stylised likeness, not a scan.** The face is the photo's pixels on a procedurally modelled head. It
  reads as him from the front and at three-quarters, but the photo's lighting is baked in, the glasses and
  shadows are painted on flat, and from the side the geometry (not the photo) has to carry the face, which is
  simple. It has not been checked by the person it depicts beyond screenshots.
- **T-pose, not A-pose.** The stock skeleton's rest pose is a T-pose and its clips are authored against it, so the
  model is built in a T-pose too. Changing the rest pose would break every clip.
- **Hair is one bumpy shell**, not strands or cards. It reads as voluminous curly hair at game distance only.
- **Hands and fingers are rigid tubes** weighted to the finger bones; they bend at the finger joints but have no
  knuckle detail. Ears are flattened ellipsoids. There are no lenses in the glasses.
- **Textures are 1024, base colour only**: no normal, roughness or ambient-occlusion maps, and the fabric has no
  weave. The 2K PBR target in the brief was not met.
- **Topology is lofted rings**, fine for this skeleton but not production edge flow around the eyes and mouth.
  There is no facial rig, so no expressions.
- **No cloth simulation**: the blazer hem follows the hips and legs through skin weights only.
- Verified in the browser at 1920x1080 and 1440x810 on the achievement stage and the final scene, plus a walk,
  run and wave pose check in Blender. Frame rate was not measured.

## Privacy

The face texture is derived from the owner's own photo and is embedded in the public GLB. The photo itself is not
in the repository (set `AVATAR_PHOTO` to rebuild; see `scripts/avatar/README.md`). `assets-src/` and
`scripts/avatar/_work/` are git-ignored.

## Credits

Skeleton, animation clips and the weights the new meshes inherit: Quaternius, "Ultimate Animated Character Pack"
(CC0 1.0, via Poly Pizza). Everything else was built for this site.
