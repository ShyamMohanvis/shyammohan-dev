import bpy

bpy.ops.wm.open_mainfile(filepath="assets-src/blender-studio-hbm/extracted/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend")
for name in ("Hand  - Realistic", "GEO-body_male_realistic"):
    ob = bpy.data.objects.get(name)
    if ob:
        print(f"Object {name}: verts={len(ob.data.vertices)}, polys={len(ob.data.polygons)}, bounds min={ob.bound_box[0]} max={ob.bound_box[6]}")

