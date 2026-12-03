# Character: what was tested and what a real upgrade needs

## Requirement
A detailed stylised human with a better face and hair, a detailed jacket and trousers, realistic sneakers, better materials and proportions, and a natural victory animation, with a clearly documented licence.

## Candidates tested (all CC0, Quaternius, same rig and 24 clips)
| Model | Triangles | Result |
| --- | --- | --- |
| Hoodie Character (previous) | about 6,200 | Hoodie and shorts, simplest clothing |
| Casual Character | about 5,800 | Tee, jeans, sneakers; clean but plain |
| **Adventurer (adopted)** | about 10,200 | Jacket with inner layer, trousers with belts, boots; most clothing detail. Recoloured to amber/cream/navy, boots to cream so they read as sneakers. Backpack hidden. |

Each was rendered in the achievement scene at desktop size. The adopted model reads as a person in a jacket and trousers and is a clear step up from the hoodie in clothing detail, but it is **not** a step change in fidelity: same low-poly style, same face construction, no morph targets.

## Why no better free character was adopted
Free, clearly licensed, rigged characters that also share the 24-clip animation set and bone names were limited to this Quaternius family. Mixamo characters need an Adobe login to download and have redistribution limits; Ready Player Me was shut down in early 2026; models with other rigs would need bone remapping and new clips for walk, run, wave and celebrate.

## What a genuine upgrade needs
1. Pick or commission a higher-fidelity stylised human with a facial rig (visemes and expression morph targets), separate jacket, trouser and sneaker meshes, and PBR textures (base colour, normal, roughness).
2. Check the licence permits redistribution inside a deployed site and record it in `docs/ASSETS.md`.
3. Export a GLB with a Mixamo-compatible or Rigify skeleton, then retarget the same seven clips (idle, walk, run, wave, interact, run back, victory) in Blender (the Blender MCP in this workspace can drive that) and meshopt-compress with `npm run optimize:model`.
4. Update the bone names in `src/scene/Character.jsx` (`findBone` calls) and the colour map, test every scene, then swap `public/models/shyam_character.glb`.

The current model stays in place until that replacement is tested.
