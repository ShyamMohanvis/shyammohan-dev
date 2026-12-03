import bpy
import math
import os
import numpy as np
from mathutils import Vector

# Read factory settings to start completely clean
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

glb_path = os.path.abspath('assets-src/grab3d/original/businessman-rigged.glb')
print("Importing:", glb_path)
bpy.ops.import_scene.gltf(filepath=glb_path)

print("=== OBJECTS IN SCENE ===")
for o in bpy.data.objects:
    print(f"  Object: {o.name} ({o.type}), parent: {o.parent.name if o.parent else 'None'}")

# Armature and bones inspection
arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
if arm:
    print(f"\n=== ARMATURE: {arm.name} ===")
    print(f"Total bones: {len(arm.data.bones)}")
    for b in arm.data.bones:
        p_name = b.parent.name if b.parent else "None"
        print(f"  Bone: {b.name} (parent: {p_name}, head: {tuple(round(c, 3) for c in b.head)}, tail: {tuple(round(c, 3) for c in b.tail)})")

# Mesh inspection
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
total_verts = sum(len(m.data.vertices) for m in meshes)
total_polys = sum(len(m.data.polygons) for m in meshes)
print(f"\n=== MESHES ({len(meshes)} total, {total_verts} verts, {total_polys} polys) ===")
for m in meshes:
    V = np.array([(m.matrix_world @ v.co)[:] for v in m.data.vertices])
    print(f"  Mesh: {m.name}, verts: {len(m.data.vertices)}, polys: {len(m.data.polygons)}")
    print(f"    Bounds X: {V[:,0].min():.3f}..{V[:,0].max():.3f}")
    print(f"    Bounds Y: {V[:,1].min():.3f}..{V[:,1].max():.3f}")
    print(f"    Bounds Z: {V[:,2].min():.3f}..{V[:,2].max():.3f}")
    print(f"    Materials: {[mat.name for mat in m.data.materials if mat]}")

# Animation actions inspection
print(f"\n=== ANIMATIONS ({len(bpy.data.actions)} total) ===")
for act in bpy.data.actions:
    print(f"  Action: {act.name}, frame_range: {act.frame_range[:]}")

# Save inspection blend
out_blend = os.path.abspath('assets/character/blender_source/_work/grab3d_inspect.blend')
os.makedirs(os.path.dirname(out_blend), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
print("Saved inspection blend to", out_blend)

