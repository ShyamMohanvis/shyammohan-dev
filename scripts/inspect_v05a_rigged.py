import bpy

bpy.ops.wm.open_mainfile(filepath="assets/character/blender_source/shyam_human_v05a_rigged.blend")
for ob in bpy.data.objects:
    if ob.type == 'MESH':
        print(f"v05a mesh: {ob.name}, verts: {len(ob.data.vertices)}")
    elif ob.type == 'ARMATURE':
        print(f"v05a armature: {ob.name}, bones: {len(ob.data.bones)}")
        for b in ob.data.bones:
            if "wrist" in b.name.lower() or "hand" in b.name.lower():
                print(f"  bone: {b.name}, head: {b.head[:]}")

