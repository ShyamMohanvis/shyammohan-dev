import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="public/models/grab3d_businessman_rigged.glb")
char1 = bpy.data.objects.get("char1")
arm = bpy.data.objects.get("Armature")

print("char1 scale:", char1.scale)
print("char1 matrix_world:", char1.matrix_world)
print("Armature scale:", arm.scale)
print("Armature matrix_world:", arm.matrix_world)

# Now check shyam_character_next.glb
bpy.ops.import_scene.gltf(filepath="public/models/shyam_character_next.glb")
fb = bpy.data.objects.get("FBHead_mesh")
print("FBHead_mesh scale:", fb.scale)
print("FBHead_mesh matrix_world:", fb.matrix_world)
print("FBHead_mesh bbox in world coords:")
for c in fb.bound_box:
    world_c = fb.matrix_world @ bpy.data.mathutils.Vector(c)
    print("  ", world_c)
