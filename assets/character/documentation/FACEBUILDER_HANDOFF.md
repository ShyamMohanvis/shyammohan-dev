# FaceBuilder route: what only you can do, and what I do next

Updated 2026-11-04 after the 35 photographs arrived (see [`REFERENCE_SELECTION.md`](REFERENCE_SELECTION.md)). Facts
about KeenTools and MPFB2 were read from their own sites that day; anything marked **unverified** is general practice
or my own judgement, not a vendor statement.

Nothing in this project is a reconstructed face yet. The only face on the character today is the earlier photo
projection (`docs/AVATAR.md`). It will be replaced only after the fitted head passes the comparison in section 5.

## 1. Your steps (I cannot do these: they involve a licence, your face and your judgement)

1. **Photos: received.** Do not install FaceBuilder until you are ready to fit, because its 15-day trial starts the
   first time Blender launches with KeenTools installed. Fit from the **un-mirrored copies** in
   `assets/character/references/selected_references/` (every original is a mirror view from the selfie camera; the
   copies are flipped to true orientation and keep the EXIF focal length, 3.21 mm / 25 mm equivalent).
2. **Choose how to license FaceBuilder.** From keentools.io/buy (prices exclude tax; the page shows only "$",
   no currency code):

   | Plan | Price shown | Notes |
   | --- | --- | --- |
   | Free trial | none | "15 days after first launch, with no restrictions or limitations." No limits on export, texture size or photo count are stated. |
   | Freelancer, monthly | $19.99 / month | Individuals only, one machine (node-locked). |
   | Freelancer, annual | $15.99 / month, billed $191.88 per year | Same terms. |
   | Studio, annual | $699 / year | For companies, floating licence. |

   After a subscription ends, saved projects still open but "you will not be able to make any adjustments in your
   model with FaceBuilder". The site says all subscriptions can be used for commercial work and that results
   "belong to you". The binding text is the EULA (`link.keentools.io/eula`), which I could not read: **read it
   before the head goes on a public site.** Whether the trial carries the same commercial terms is not stated.
3. **Install it yourself.** Download the "KeenTools Blender Pack" ZIP from
   `keentools.io/download/facebuilder-for-blender` and do not unzip it. In Blender 4.2 or newer: Preferences,
   Get Extensions, Install from Disk, select the ZIP, unfold "KeenTools extension", accept the licence agreement,
   press Install Online (this fetches the core library). A paid licence key is pasted into the add-on's licence
   field and activated there. I will not accept licence terms or enter keys for you.
4. **Check that it runs on Blender 5.2.3.** KeenTools states "Blender 2.80 and newer" and mentions 4.2 and 4.1 in
   its install notes; it does not mention 5.x. I downloaded the vendor's 0.48 MB pack for reading only (not installed, no trial started): its manifest declares `blender_version_min = "2.80.0"` and no maximum, so 5.2.3 is not excluded, but that is not proof it runs. The only 5.2 report I found is an open Linux hang (KeenTools GitHub issue 361, FaceBuilder 2026.3.1 on Blender 4.5.13 and 5.2.2). If a FaceBuilder tab shows
   in the 3D viewport sidebar and "Add new head" works, you are fine. If it does not, install a Blender 4.5 LTS
   portable build beside this one: a head saved in an older Blender opens in 5.2. (That is a large download; I have
   not measured it.)
5. **Open Blender the same way as before** (with the MCP bridge's online mode) so I can reconnect. It is closed
   right now, which is why I could only test MPFB2 headless. Restart it once after installing FaceBuilder.
6. **Fit the head (about 20-30 minutes, my estimate; KeenTools gives no time).** Add a new head, load the photos,
   let the AI auto-align give a first set of pins, then drag pins (eye corners, nose tip and nostril wings, mouth
   corners, chin, jaw and ear roots, brows) until the head matches in every view. Suggested set: the two
   `face_front_neutral`, the three `face_left_34`, one or two `face_left_profile` and the `face_right_side` files.
   Use the glasses-free photos for the face and keep the earbud shots for the profile only. Create the texture.
   The official written guide returned HTTP 403 for me, so follow FaceBuilder's own on-screen guidance where it
   differs from this. **Unverified:** how well FaceBuilder corrects the strong wide-angle distortion of 25 mm selfies.
7. **Save** as `assets/character/blender_source/facebuilder_shyam.blend` and tell me it is done. Do not decimate or
   retopologise it. I will take it from there.

## 2. Photographs: what you gave and what is still missing

You supplied 35 originals (24 face shots on 2026-01-05, 11 blazer shots on 2025-12-30). They cover the front, the
subject's left three-quarter and left profile, and his right side from about 60 degrees, plus nine front-facing
blazer shots. **Still missing**, in order of how much it hurts the result:

| Missing | Why it matters |
| --- | --- |
| Shoes (top, side, sole) and trouser hem | No original shows below mid-thigh; the shoes would be invented |
| Body side and back views, blazer back and vents | Back and side silhouette and the blazer's back are unseen |
| Back and top of the head | Hair volume at the back is a guess |
| A true right three-quarter (about 45-55 deg) | The right side is only seen from 60 degrees and beyond |
| Both ears without the earbud, close up | The left ear is hidden by the earbud in most shots |

If someone else can shoot with the rear 3x lens from about 2 m, perspective distortion drops a lot (**unverified**
for this phone). Name new files `16_...jpg` and drop them in `references/original_photos/` (do not overwrite the
existing ones).

## 3. How the head and the body will be joined (my plan, not a documented workflow)

The two tools do not combine directly. FaceBuilder says it cannot take a custom head model, and MPFB2 documents a
fixed-topology base mesh and no import path for an outside head. So:

- **Plan A (recommended).** Treat the FaceBuilder head as the *likeness source*. Fit the MPFB2 head to it
  (nearest-surface shrinkwrap with smoothing, then sculpt corrections at ears, nose and lips) and bake the
  FaceBuilder texture onto the MPFB2 UV layout in Cycles. This keeps MPFB2's body, UVs, rig and face shape keys
  (the `faceunits01` pack has 54 ARKit units, 0.2 MB, CC0). Cost: some of FaceBuilder's detail is lost in the
  transfer and needs review against the photos.
- **Plan B.** Use FaceBuilder's own head and its 51 ARKit blendshapes, and stitch it to an MPFB2 neck. Cleaner
  face, but the seam at the neck and a second set of face shapes are real risks.

I will start with Plan A and say plainly if it fails the comparison.

## 4. What I do while you do the above

| Step | State |
| --- | --- |
| MPFB2 add-on 2.0.18 (45.9 MB, GPL-3.0-or-later) | Hash-verified. **Tested headless on Blender 5.2.3: installs, enables, builds a default human** (19,158 vertices including helper geometry, 152 vertex groups, 9 macro shape keys, 1.66 m, one UV map). The headless install went into the desktop app's redirected profile, so it is **not yet in your Blender**; I will install it through the bridge when Blender is open. |
| MPFB2 asset pack `makehuman_system_assets` (280,737,770 bytes, CC0) | **Downloaded and verified** from the faster official mirror: 517 entries, zip CRC check passed, SHA-256 `b542127a8e25547c7c29c19f2d1d2adb9a664c80396ecd694095dbc8028a0107` (MakeHuman publishes no checksum, so this proves the file is intact, not its origin). Not yet installed into any Blender. Skins, eyes, eyebrows, eyelashes and teeth are in it. |
| Rigify + finger bones, facial shapes, 11 animations | After the head is joined. Rigify needs a Blender restart. |
| Clothing as separate meshes, hair, accessories | Built to the originals: slate-grey blazer, light-blue shirt, near-black trousers, black round glasses, watch on the left wrist, thread on the right. Shoes are unverified. |
| Cycles portraits A-F, MASTER `.blend`, WEB `.glb` | Last; the web file is promoted only after section 5. |

## 5. Quality gate

I render the head in the same poses and light as your photos and compare landmark proportions (the reference
numbers are in `source/landmarks_reference_01.json`; MediaPipe landmarks exist for the new photos too) and
side-by-side images. If the likeness, the topology or the size budget fails, `public/models/shyam_character.glb` is
not replaced. Before any promotion the stock model has to be copied to its own name for the supporting cast
(`AUDIT.md` section 6).

## 6. Licences to record

| Item | Licence |
| --- | --- |
| MPFB2 add-on | GPL-3.0-or-later |
| MPFB2 core assets (base mesh, targets, skins, `makehuman_system_assets`, `faceunits01`) | CC0; no credit needed |
| MPFB2 packs marked CC-BY (for example hair02/03, shirts02/03, shoes02/03, glasses02) | Credit the author; I will use them only if CC0 packs fall short and will list them |
| KeenTools FaceBuilder output | "Belongs to you" per KeenTools' site; EULA unread, see section 1 |

## 7. Privacy

A photographic face texture baked into a public GLB is public. Decide that before the character ships. The
photos in `references/` stay out of git (`.gitignore` ignores everything in `assets/character/` except
`documentation/`).
