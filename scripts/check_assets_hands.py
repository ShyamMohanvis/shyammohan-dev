import bpy
import os

print("=== Checking suit.glb ===")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="assets-src/chars/suit.glb")
for obj in bpy.data.objects:
    print(f"suit.glb obj: {obj.name}, type: {obj.type}")
    if obj.type == 'MESH':
        print(f"  verts: {len(obj.data.vertices)}, materials: {[m.name for m in obj.data.materials if m]}")

print("\n=== Checking v2_rigged.blend ===")
if os.path.exists("assets/character/blender_source/v2/v2_rigged.blend"):
    bpy.ops.wm.open_mainfile(filepath="assets/character/blender_source/v2/v2_rigged.blend")
    for obj in bpy.data.objects:
        print(f"v2 obj: {obj.name}, type: {obj.type}")
        if obj.type == 'MESH':
            print(f"  verts: {len(obj.data.vertices)}")

