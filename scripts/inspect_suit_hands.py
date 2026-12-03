import bpy
import numpy as np

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="assets-src/chars/suit.glb")

body = bpy.data.objects["Suit_Body"]
print("Suit_Body materials:", [m.name for m in body.data.materials if m])

# Check vertices with Skin material
skin_mat_idx = None
for i, m in enumerate(body.data.materials):
    if m and m.name == "Skin":
        skin_mat_idx = i
        break

if skin_mat_idx is not None:
    skin_verts = [v.co[:] for p in body.data.polygons if p.material_index == skin_mat_idx for v in (body.data.vertices[i] for i in p.vertices)]
    skin_verts = np.array(skin_verts)
    print(f"Skin vertices count: {len(skin_verts)}")
    print(f"X: {skin_verts[:,0].min():.3f}..{skin_verts[:,0].max():.3f}")
    print(f"Y: {skin_verts[:,1].min():.3f}..{skin_verts[:,1].max():.3f}")
    print(f"Z: {skin_verts[:,2].min():.3f}..{skin_verts[:,2].max():.3f}")

