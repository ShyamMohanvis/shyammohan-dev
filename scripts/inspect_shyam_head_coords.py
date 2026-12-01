import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="public/models/shyam_character_next.glb")

for obj_name in ["FBHead_mesh", "HairMesh", "Glasses", "Eyes"]:
    obj = bpy.data.objects.get(obj_name)
    if obj:
        bbox = [obj.matrix_world @ v.co for v in obj.data.vertices]
        min_z = min(v.z for v in bbox)
        max_z = max(v.z for v in bbox)
        min_y = min(v.y for v in bbox)
        max_y = max(v.y for v in bbox)
        min_x = min(v.x for v in bbox)
        max_x = max(v.x for v in bbox)
        print(f"Object: {obj_name}")
        print(f"  Z range: {min_z:.4f} to {max_z:.4f} (height: {max_z - min_z:.4f})")
        print(f"  Y range: {min_y:.4f} to {max_y:.4f} (depth: {max_y - min_y:.4f})")
        print(f"  X range: {min_x:.4f} to {max_x:.4f} (width: {max_x - min_x:.4f})")
        print(f"  Materials: {[m.name for m in obj.material_slots if m.material]}")
        print(f"  Parent: {obj.parent.name if obj.parent else 'None'}")
