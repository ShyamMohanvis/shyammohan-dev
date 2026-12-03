---
name: blender-asset-pipeline
description: Create, inspect, repair, rig, texture, and export Blender assets for the GAMEIUM-independent cinematic developer portfolio. Use when working in Blender, with the Blender MCP server, on character models, environments, materials, lighting, or GLB export.
---

# Blender Asset Pipeline

## Safety first
- Work on a duplicate `.blend` file. Never use the only source file as the working copy.
- Save versioned outputs (`*_v01.blend`, `*_v02.blend`) and keep originals untouched.
- The Blender MCP server can execute generated Python inside Blender. Treat every destructive operation as high risk; inspect the script and target objects before running it.
- Do not delete, overwrite, apply modifiers destructively, or replace source textures without explicit approval.
- Do not commit private reference photographs, EXIF/GPS metadata, API keys, or local absolute paths.

## Character identity constraints
- Original user-provided photos are the identity reference. Do not alter facial identity to make a generic model look more attractive.
- AI-generated completion/reference boards are only estimates for unseen body areas, not factual identity references.
- Do not merge two complete heads. Separate the FaceBuilder identity head and body candidate, compare fit and proportions, then create a controlled test copy.
- Do not claim photorealism based on a mesh screenshot. Evaluate rendered views under neutral lighting and in the target scene.
- Unknown anatomy, clothing details, and rear views must remain explicitly estimated rather than asserted as real.

## Asset inspection
Record before editing:
- object and mesh count, vertices/faces/triangles
- dimensions and unit scale
- transforms, origins, forward axis, and ground contact
- normals, non-manifold geometry, topology, and modifiers
- UV maps, texture dimensions, image paths, and material slots
- armature, bone count, weights, animation actions, and shape keys

## Modeling and look development
- Work from large forms to small details. Fix silhouette, proportions, and garment fit before pores, stitches, or micro-detail.
- Use physically plausible roughness/metalness and appropriate skin/cloth response. Avoid plastic skin and uniform roughness.
- Test under neutral key/fill/rim lighting before the cinematic grade.
- Use reference cameras/views to compare front, three-quarter, profile, and full-body proportions.
- Avoid adding details unsupported by references when they change identity or claimed real-world clothing/accessories.

## Export to GLB
- Apply/normalize transforms only in an export copy when the target pipeline requires it.
- Verify forward/up axis, units, origins, skeleton hierarchy, skinning, animation clips, and morph targets.
- Pack or correctly reference textures; check image color spaces and alpha handling.
- Export a new versioned GLB. Do not overwrite the accepted master model.
- Validate the GLB with `gltf-transform inspect` and `gltf-transform validate` where installed.
- Open the exported GLB in a separate viewer and in the actual R3F scene. Check material appearance and animation playback.

## Blender MCP
- Use the MCP server for targeted scene inspection, repeatable scripted operations, and batch setup—not as permission to rewrite the whole scene blindly.
- Before executing Python, state the target file, objects affected, expected changes, and backup path.
- After an operation, inspect the scene and save to a new versioned file.
