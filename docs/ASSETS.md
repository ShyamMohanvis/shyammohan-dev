# Assets, sources and licences

## Character

The default lead uses `public/models/shyam_hero.glb` on desktop and `public/models/shyam_hero_mobile.glb` on the mobile profile. Both are simplified Meshopt and WebP exports of
`public/models/grab3d_businessman_rigged.glb`. Its source is the [Grab3D Businessman](https://grab3d.com/models/characters/businessman/),
listed as CC0 1.0. The local rig and Idle, Walk, Run, and Penthouse clips are preserved.
The original export remains accessible for comparison with `?avatar=grab3d`.

```bash
node scripts/assets/optimize-hero.mjs
```

### Supporting character

- **File:** `public/models/shyam_character.glb` (about 600 KB, meshopt-compressed).
- **Source:** "Adventurer" by **Quaternius**, from the Ultimate Animated Character Pack, via Poly Pizza (<https://poly.pizza/m/5EGWBMpuXq>), listed as **CC0 1.0**. Credit is given anyway.
- **What it has:** hair, eyebrows and eyes, a jacket over an inner layer, trousers with belts, boots, a humanoid skeleton and 24 clips. About 10,200 triangles (the backpack mesh is hidden at runtime).
- **Customisation (runtime, `OUTFIT` in `src/scene/Character.jsx`):** jacket amber, inner layer cream, trousers ink-navy, boots recoloured cream so they read as sneakers.
- **Limits:** still a stylised low-poly character: no facial morph targets (no expressions), no modelled laces or fabric detail. See `docs/CHARACTER_PLAN.md` for what was tested and what a real upgrade needs.
- **Animation:** seven clips are shipped (`Idle`, `Idle_Neutral`, `Walk`, `Run`, `Run_Back`, `Wave`, `Interact`), blended by travel speed. Pointing, celebrating, looking and nodding are procedural bone aiming.
- **Supporting cast:** the same model recoloured (`src/scene/Npc.jsx`).

### Shyam's own avatar (`public/models/shyam_avatar.glb`)

Custom geometry and materials with a face projected from the owner's photo, bound to the stock skeleton and
clips above. About 1.0 MB, 26.7k triangles. The stock `shyam_character.glb` is now used only by the supporting
cast. How it was built, and what it does not do, is in [`docs/AVATAR.md`](AVATAR.md).

### Achievement stage teammates (`public/models/team/`)

Three more characters from the same Quaternius Ultimate Animated Character Pack (CC0 1.0, via Poly Pizza; credit given anyway), each processed with `scripts/optimize-model.mjs` and recoloured at runtime from `src/data/team.js`:

| Person (id) | File | Source model | Outfit |
| --- | --- | --- | --- |
| Arpit (`arpit`) | `models/team/arpit.glb` | Casual (Casual2) | teal tee, navy jeans, light sneakers |
| Prakhar (`prakhar`) | `models/team/prakhar.glb` | Hoodie | slate-blue hoodie, charcoal trousers |
| Pranav (`pranav`) | `models/team/pranav.glb` | Business Man | navy suit, copper tie |

- **These are generic stylised characters, not likenesses.** No reference photos were supplied, so skin tone, hair and build are deliberately neutral choices. Names and roles come only from the verified achievement facts.
- Shyam keeps his own model (`shyam_character.glb`). All four are looked up by `id` from `TEAM_MEMBERS` in `src/data/team.js`; the 3D characters, floating labels, the credit panel and the Lite version all read that one array.
- Source GLBs live in `assets-src/chars/` (git-ignored); only the optimised files are shipped.
- **Processing:** `npm run optimize:model` prunes unused clips and meshopt-compresses. The original GLB is expected in `assets-src/chars/` (git-ignored).

## Project imagery (`public/shots/`)

Converted to WebP (max 1280 px wide) from the owner's own public repositories and earlier site:

| File | Origin |
| --- | --- |
| `civic-hero.webp` | earlier portfolio asset for Civic Lens AI |
| `namaste-1/3/4.webp` | screenshots in the NamasteStay README (shown on the lobby gallery wall and in the case file) |
| `digimarg-route.webp` | `public/busroute.png` in the DigiMARG repository (an illustration, labelled as a visual) |

`namaste-2`, `ocean-*` and `digimarg-bus` are no longer used and are not shipped.
**AI MediBridge has no screenshots on the site.** The only images in its repository are AI-generated UI reference mock-ups, not screenshots of the running product, so they are not shown.

## Fonts

Self-hosted via Fontsource: **Fraunces** (display) and **Hanken Grotesk** (interface), both SIL Open Font Licence.

## Everything else

Sets combine procedural geometry, PBR materials, canvas-painted signage, reflections, and two attributed Sand3D props. The Open Graph image is rendered by `scripts/make-og.mjs`.

## Sand3D asset ledger

The [potted snake plant](https://huggingface.co/datasets/Sandflow/sand3d-nature/blob/740f8e5971174df9652935adca632b113180302e/usda/0000/nature-22b4e35373d64e237fc7.usda) is by Sandflow under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). It is used for the rooftop, award stage, clinic, hotel, and contact area.

The [street bench](https://huggingface.co/datasets/Sandflow/sand3d-objaverse/blob/92dd5858c177734782734c20f20b2de522b229bf/usda/0009/objaverse-2eec0b2d47f94db38ea31e8c3d2aab07.usda) is Sandflow’s adaptation of [Bench – street furniture](https://sketchfab.com/3d-models/2eec0b2d47f94db38ea31e8c3d2aab07), by sinnervoncrawsz. Both contributions are CC BY 4.0. The bench is used in the civic streetscape and transit shelter.

| Output | Input SHA-256 | Output SHA-256 | Bytes | Output dimensions in meters | Triangles | Draw primitives |
|---|---|---|---:|---|---:|---:|
| `snake-plant.glb` | `d8bb5bab4988e292d25bc634f3fbc82288d899567cd1144530cf8d4dec03e56e` | `0bc44659fbb03cf6b091c94404aac32a68e103f7d95675b423d99ffe5ee81503` | 191,916 | 0.918 × 1.120 × 0.625 | 11,188 | 15 |
| `street-bench.glb` | `f8c8f47a5becc9c23ccba8f09716930bbea417e123470f1a5711ed2580c4c1a1` | `3367f3be7a86830951e1dcb66dc9b2e30857e5dcad480690837a68e44c48518e` | 22,212 | 3.863 × 0.910 × 1.363 | 4,156 | 3 |

Conversion uses Three.js USDLoader and GLTFExporter in Node. The converter accepts standalone USDA geometry, rejects external asset and texture dependencies, and normalizes the Z-up source to Y-up with the base centered at ground level. glTF Transform joins compatible meshes, simplifies the geometry, and applies Meshopt compression. Only the resulting GLBs ship with the website.

```bash
node scripts/assets/convert-sand3d.mjs snake-plant.usda public/models/sand3d/snake-plant.glb 1.12 snake-plant.json
node scripts/assets/convert-sand3d.mjs street-bench.usda public/models/sand3d/street-bench.glb 0.91 street-bench.json
```

The former `shyam_meshy_candidate.glb` was byte-identical to `shyam_final_candidate.glb`. Both query aliases now use the remaining copy.

## Content provenance and open items

- Résumé facts (education, internship, certifications, hackathon, LeetCode count) come from `resume.tex`.
- **AI MediBridge:** facts come from `docs/SYSTEM_DOCUMENTATION_AND_ARCHITECTURE.md` and `docs/KNOWN_LIMITATIONS.md` in the local repository. The repository is not on GitHub, so the case file has no GitHub link. The ₹160 vs ₹38 example is the documentation's own illustration, labelled as such.
- **Civic Lens AI:** `CIVIC_LENS_DOCUMENTATION.md` is a v2.0 *specification*. The public repository is the smaller hackathon build and its README says the classifier is a mock. The site tags every step as **Built**, **Demo data** or **Documented** and never presents specification targets (40–60% faster resolution, 70% fewer duplicates) as results.
- **DigiMARG:** bus positions, ETAs and seat values are shown as **DEMO / SIMULATED DATA**; the AI service is a local development server.
- **NamasteStay:** the repository has no AI features and no booking flow, so none are shown. The brief called it "AI-powered"; that is not supported by the code.
- The résumé phone number (`+91 639449683`) has nine digits and differs from the earlier site, so no phone number is published.
