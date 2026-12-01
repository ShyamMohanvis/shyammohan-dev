# Assets, sources and licences

## Character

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

All sets are generated in code: geometry, PBR materials, canvas-painted signage and screens, procedural reflections (`drei` `Environment` with `Lightformer`s, no HDR download). The Open Graph image is rendered by `scripts/make-og.mjs`.

## Content provenance and open items

- Résumé facts (education, internship, certifications, hackathon, LeetCode count) come from `resume.tex`.
- **AI MediBridge:** facts come from `docs/SYSTEM_DOCUMENTATION_AND_ARCHITECTURE.md` and `docs/KNOWN_LIMITATIONS.md` in the local repository. The repository is not on GitHub, so the case file has no GitHub link. The ₹160 vs ₹38 example is the documentation's own illustration, labelled as such.
- **Civic Lens AI:** `CIVIC_LENS_DOCUMENTATION.md` is a v2.0 *specification*. The public repository is the smaller hackathon build and its README says the classifier is a mock. The site tags every step as **Built**, **Demo data** or **Documented** and never presents specification targets (40–60% faster resolution, 70% fewer duplicates) as results.
- **DigiMARG:** bus positions, ETAs and seat values are shown as **DEMO / SIMULATED DATA**; the AI service is a local development server.
- **NamasteStay:** the repository has no AI features and no booking flow, so none are shown. The brief called it "AI-powered"; that is not supported by the code.
- The résumé phone number (`+91 639449683`) has nine digits and differs from the earlier site, so no phone number is published.
